"""Test of Pilecki's screen on the financial rows (V04_REGISTRATION A22 items 5 and 6; screens/fin.py, screens/run.py
1.4.0): invented companies (real SEC samples stand in for the facts of invented banks), no network, no return.

  python3 tests/screens_fin_smoke.py              the checks
  python3 tests/screens_fin_smoke.py --mutants    also each planted fault in a fresh copy: the checks must fail on it
                                                  (a pattern found zero times or more than once is a test error)
"""
import copy
import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["Y10"] = "0.02"

from qs.config import load_config            # noqa: E402
from qs.extract import CompanyData           # noqa: E402
from qs.metrics import compute               # noqa: E402
from qs.pit import facts_as_of               # noqa: E402
from screens import base, fin, kan, run, ver, verx     # noqa: E402
from triage import panel as PN               # noqa: E402

fin.DIR = tempfile.mkdtemp()
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise AssertionError(what)


SAMPLES = os.path.join(ROOT, "tests", "real_samples")
FACTS = {}
for i, nm in enumerate(("ma", "v", "spgi", "mco", "adp", "ko", "cost", "msft")):
    with gzip.open(os.path.join(SAMPLES, "%s_companyfacts_subset.json.gz" % nm), "rt") as f:
        FACTS[nm] = json.load(f)
SPEC = {s["key"]: s for s in json.load(open(os.path.join(ROOT, "screens", "data", "verified.json")))["screens"]}
PIL = ver.Screen(SPEC["v_pil"], need_sha=True)

# ------------------------------------------------------------------------- 1. the field (version 3: 6324 out)
for sic, inside in ((5999, False), (6000, True), (6022, True), (6323, True), (6324, False), (6325, True), (6411, True),
                    (6412, False), (6709, False), (6710, True), (6726, True), (6727, False), (6770, False)):
    ok((PIL.sector_fail(sic) is None) == inside, "field at %d" % sic)
ok(PIL.sector_fail(6324) == "Outside financial companies", "health plans: outside the field")
ok(ver.broad_sector(6324) == "Health care" and all(ver.broad_sector(s) == "Financials" for s in (6000, 6323, 6325, 6411,
   6412, 6499, 6700, 6726, 6770, 6799)) and ver.broad_sector(6798) == "Real estate", "broad sectors")
ok(all(ver.broad_sector(s) == "Financials" for a, b, _l in PIL.ranges for s in range(a, b + 1)), "the field lies in Financials")
ok(PIL.RULES == ["sector", "ep", "bp", "c04q", "p03"] and PIL.crit == [("ep", 1), ("bp", 1), ("c04q", -1), ("p03", -1)],
   "rules and sides of v_pil")
ok([m.KEY for m in run.SCREENS if m.KEY in fin.KEYS] == ["v_pil"] and fin.KEYS == ("v_pil",), "fin is for v_pil only")
for sic, grp in ((6022, "banks and lending 6000-6199"), (6211, "brokers, exchanges, asset managers 6200-6299"),
                 (6331, "insurance 6300-6411 without 6324"), (6411, "insurance 6300-6411 without 6324"),
                 (6324, "health plans 6324"), (6500, None), (6726, "holding companies of the field 6710-6726"),
                 (6770, "blank-check companies 6770"), (6799, "rest of 6700-6799"), (6712, "holding companies of the field 6710-6726")):
    ok(fin.group_of(sic) == grp, "group of %d" % sic)
print("field without health plans, groups: OK")

# ------------------------------------------------------------------------- 2. value inputs = compute's
cfg = load_config()
KEYS = ("dei_shares", "dei_shares_date", "diluted_shares_latest", "diluted_shares_date", "diluted_shares_filed",
        "public_float", "public_float_date", "dei_shares_near_float", "dei_shares_near_float_date", "eps_shares",
        "eps_shares_date", "eps_shares_filed", "bs_cash_and_sti", "bs_lt_investments", "bs_minority_interest", "bs_preferred")
from datetime import date            # noqa: E402
n_eq = 0
for nm, fs in FACTS.items():
    for d in ("2023-06-30", "2026-11-30"):
        cd = CompanyData(facts_as_of(fs, d))
        res, _why = compute(CompanyData(facts_as_of(fs, d)), cfg, date.fromisoformat(d))
        vi = fin.value_inputs(cd)
        ok(res is not None, "compute on %s" % nm)
        m = res[0]
        for k in KEYS:
            ok(vi[k] == m.get(k), "value input %s of %s at %s: %r vs %r" % (k, nm, d, vi[k], m.get(k)))
        ok(vi["bs_debt"] == m["bs_debt"] or m.get("bs_debt_source", "").startswith("FY"), "debt of %s" % nm)
        n_eq += 1
# the samples carry no cover-page count, public float or EPS: those calls on invented company data
class _F:
    def __init__(self, v, end=None, filed=None):
        self.val, self.end, self.extra, self.filed = v, end, {"filed": filed}, filed


class _CD:
    def __init__(self, dei=None, pf=None, eps=None, ni=None, near=None):
        self.currency, self.label_end = "USD", {2025: "2025-12-31"}
        self._dei, self._pf, self._eps, self._ni, self._near = dei, pf, eps, ni, near

    def dei_latest(self, k):
        v = {"EntityCommonStockSharesOutstanding": self._dei, "EntityPublicFloat": self._pf}[k]
        return None if v is None else {"val": v, "end": "2026-10-20" if k[6] == "C" else "2026-06-30", "unit": "USD" if k[6] == "P" else "shares"}

    def latest_diluted_shares(self):
        return _F(2.2e8, "2026-09-30", "2026-10-30")

    def dei_shares_near(self, d):
        return None if self._near is None else {"val": self._near, "end": "2026-07-25"}

    def latest_fy(self):
        return 2025

    def get(self, c, y):
        return {"eps_diluted": self._eps, "net_income": self._ni}[c]

    def fact(self, c, y):
        return _F(self._eps, "2025-12-31", "2026-02-20T00:00:00") if self._eps is not None else None

    def latest_bs_date(self):
        return None


v1 = fin.value_inputs(_CD(dei=2.1e8, pf=5e9, eps=4.0, ni=8.4e8, near=2.15e8))
ok(v1["dei_shares"] == 2.1e8 and v1["dei_shares_date"] == "2026-10-20" and v1["public_float"] == 5e9
   and v1["public_float_date"] == "2026-06-30" and v1["dei_shares_near_float"] == 2.15e8, "cover page and float %s" % v1)
ok(v1["eps_shares"] == 2.1e8 and v1["eps_shares_date"] == "2025-12-31" and v1["eps_shares_filed"] == "2026-02-20",
   "shares from net income / diluted EPS")
ok(v1["diluted_shares_latest"] == 2.2e8 and v1["diluted_shares_filed"] == "2026-10-30" and v1["bs_cash_and_sti"] is None,
   "diluted shares; no balance sheet, no cash")
for eps, ni in ((0.01, 8.4e8), (4.0, -1e8), (None, 8.4e8), (4.0, None)):
    ok(fin.value_inputs(_CD(eps=eps, ni=ni))["eps_shares"] is None, "EPS shares guarded (%s, %s)" % (eps, ni))
ok(fin.value_inputs(_CD(eps=0.011, ni=1.1e6))["eps_shares"] is not None, "EPS just above one cent")
print("value inputs equal qs.metrics.compute on %d company-dates: OK" % n_eq)

# ------------------------------------------------------------------------- 3. financial rows from the Triage cache
D = "2026-11-28"
GRID = ["2025-11-28", "2026-05-29", "2026-10-30", "2026-11-13", D]
# cik -> (sic, facts, ticker, price, volume, type, form)
CO = {101: (6022, "ma", "BKA", 540.0, 200000, "CS", "10-K"),      # a bank: everything right
      102: (6331, "v", "INSB", 330.0, 400000, "CS", "10-K"),      # an insurer
      103: (6324, "spgi", "HPLN", 480.0, 100000, "CS", "10-K"),   # a health plan: broad sector health care, not added
      104: (7372, "msft", "SOFT", 480.0, 100000, "CS", "10-K"),   # not financial: not added
      105: (6770, "mco", "SPAC", 10.0, 100000, "CS", "10-K"),     # a blank-check company: added (share count fails)
      106: (6211, "adp", "BRKR", 4.99, 9e6, "CS", "10-K"),        # a broker below $5
      107: (6035, "ko", "THIN", 60.0, 1000, "CS", "10-K"),        # a bank that trades too little
      108: (6726, "cost", "BDCX", 900.0, 100000, "CS", "20-F"),   # a fund filing 20-F: not a US company
      109: (6022, "ma", "PANL", 540.0, 200000, "CS", "10-K")}     # a bank already in the panel: never added again


def bars(day):
    k = GRID.index(day)
    return {t: [p * 0.9, p * (1.2, 0.95, 0.95, 0.975)[k] if day != D else p, v] for (_s, _f, t, p, v, _ty, _fm) in CO.values()}


SRC = types.SimpleNamespace(
    univ=lambda d: {c: {"tickers": [t], "type": ty, "ex": "XNYS", "name": "Invented %d" % c}
                    for c, (_s, _f, t, _p, _v, ty, _fm) in CO.items()} if d == D else {},
    grid_days=lambda: list(GRID), bars=bars, splits=lambda: {},
    info=lambda c, d: {"sic": str(CO[c][0]), "name": "Invented %d" % c, "latest_annual": {"form": CO[c][6]}},
    load_facts=lambda c: FACTS[CO[c][1]], cfg=cfg, PN=PN)
PANEL = {"109": {"tk": "PANL", "nm": "Invented 109", "sic": "6022", "sym": "PANL", "px": 540.0, "mc": 5e11, "adv": 1e8,
                 "dd": -0.05}}
got = fin.build(D, PANEL, SRC)
ok(set(got["cand"]) == {"101", "102", "105", "106", "107", "108"}, "candidates: financial, not in the panel %s" % sorted(got["cand"]))
ok("103" not in got["cand"] and "104" not in got["cand"] and "109" not in got["cand"], "health plan, software, panel left out")
ok(set(got["companies"]) == {"101", "102", "105", "106", "107"}, "US companies (is_us) %s" % sorted(got["companies"]))
ok(got["cand"]["108"] == ["holding companies of the field 6710-6726", "universe"], "20-F fund stops at the universe")
ok(got["companies"]["102"]["mc"] is None and got["cand"]["102"][1] == "us", "no share count: a US company without market value")
ok(got["cand"]["101"][1] == "mc", "the bank has a market value")
r1 = got["companies"]["101"]
ok(r1["px"] == 540.0 and r1["sic"] == "6022" and r1["tk"] == "BKA" and r1["sym"] == "BKA", "record of the bank")
_vi = fin.value_inputs(CompanyData(facts_as_of(FACTS["ma"], D)))
_sh = _vi["dei_shares"] if _vi["dei_shares"] else _vi["diluted_shares_latest"]
ok(r1["mc"] and _sh and abs(r1["mc"] / 540.0 - _sh) < 1, "market value = price x the share count value() picks")
ok(abs(r1["adv"] - 200000 * 540 * (0.95 + 0.975 + 1.0) / 3) < 1, "average traded value: the two scans before and the day (%s)" % r1["adv"])
ok(abs(r1["dd"] - (1 / 1.2 - 1)) < 1e-6, "fall from the 12-month high, set by the scan 365 days back (%s)" % r1["dd"])
# the floors are base_rows' own (MIN_PRICE, MIN_ADV), applied to the financial rows like to the panel
fl = {r["cik"] for r in run.base_rows(got["companies"])}
ok("106" not in fl and "107" not in fl, "both floors applied")
edge = {"1": dict(r1, px=5.0, adv=2e6), "2": dict(r1, px=4.999, adv=2e6), "3": dict(r1, px=5.0, adv=1999999.0),
        "4": dict(r1, mc=None)}
ok({r["cik"] for r in run.base_rows(edge)} == {"1"}, "floors at the edge: $5.00 and $2.0m in, below out, no market value out")
ok(run.MIN_PRICE == 5.0 and run.MIN_ADV == 2e6, "the floors of screens/run.py")
st = fin.stage_counts(got, fl, set(fl), {"101", "102"})
ok(st["banks and lending 6000-6199"] == {"universe": 2, "us": 2, "mc": sum(1 for c in ("101", "107") if got["companies"][c]["mc"]),
                                         "floors": 1, "v_pil universe": 1, "field": 1}, "stage counts of the banks %s" % st)
ok(st["health plans 6324"]["universe"] == 0 and st["holding companies of the field 6710-6726"]["universe"] == 1, "stage counts")
# kept once built, rebuilt for another version
p_ = fin.load_or_build(D, PANEL, SRC, log=lambda *a: None)
ok(os.path.exists(os.path.join(fin.DIR, D + ".json.gz")) and p_["companies"] == got["companies"], "kept")
SRC2 = types.SimpleNamespace(**dict(vars(SRC), univ=lambda d: {}))
ok(fin.load_or_build(D, PANEL, SRC2)["companies"] == got["companies"], "a kept file is read, not rebuilt")
shutil.copy(os.path.join(fin.DIR, D + ".json.gz"), os.path.join(fin.DIR, "2026-11-13.json.gz"))
ok(fin.load_or_build("2026-11-13", PANEL, SRC, log=lambda *a: None)["companies"] == {}, "a file of another day is not read")
os.remove(os.path.join(fin.DIR, D + ".json.gz"))
ok(fin.load_or_build("2026-10-30", PANEL, SRC, log=lambda *a: None)["companies"] == {}
   and not os.path.exists(os.path.join(fin.DIR, "2026-10-30.json.gz")), "nothing kept without that day's universe")
print("financial rows through the panel's own code (contexts_at, is_us, record), floors, stage counts: OK")

# ------------------------------------------------------------------------- 4. the screen: places inside Financials only
def vrow(i, sic, ni, eq, sh, dd, mc=1e10):
    m = {"fy": 2025, "fy_end": "2025-12-31", "stale": False, "notes": []}
    m.update({k: None for k in ver.ACCOUNT_KEYS})
    m.update(ni_t=ni, equity=eq, c04q=sh)
    return {"cik": str(7000 + i), "tk": "F%d" % i, "nm": "Fin %d" % i, "sic": sic, "mc": mc, "px": 40.0, "dd": dd, "m": m}


rows = [vrow(i, 6022 if i % 2 else 6331, 1e8 * (i + 1), 1e9 * (i + 1), 1.10 - 0.01 * i, -0.01 * i) for i in range(20)]
rows += [vrow(100 + i, 7372, 9e9, 9e10, 0.5, -0.9) for i in range(15)]        # technology: far cheaper, never ranked with banks
rows += [vrow(200 + i, 6324, 1e7, 1e8, 1.3, 0.0) for i in range(12)]          # health plans: health care, outside the field
rows.append(vrow(300, 6770, 5e9, 5e10, None, -0.5))                           # a blank-check company: ranked, share count missing
miss = {k: vrow(400 + j, 6022, 3e9, 3e10, 0.5, -0.5) for j, k in enumerate(("ep", "bp", "c04q", "p03"))}
miss["ep"]["m"]["ni_t"] = None
miss["bp"]["m"]["equity"] = None
miss["c04q"]["m"]["c04q"] = None
miss["p03"]["dd"] = None
rows += list(miss.values())
ctx = {}
PIL.screen(rows, ctx)
by = {r["tk"]: r for r in rows}
for k, r in miss.items():
    ok(r["fails"] == [k] and not r["pass"] and r["q"] is None, "missing %s fails only that rule %s" % (k, r["fails"]))
fins = [r for r in rows if r["bsec"] == "Financials"]
ok(len(fins) == 25 and all(r["place"].get("ep") is not None for r in fins if r["m"]["ni_t"] is not None), "places in Financials")
ok(by["F0"]["place"]["ep"] == 0.0 and by["F0"]["place"]["bp"] == 0.0, "the lowest profit yield of the financial companies")
ok(by["F100"]["place"]["ep"] == 0.5 and by["F100"]["fails"][0] == "sector", "technology ranked among technology only")
ok(all(by["F%d" % (200 + i)]["bsec"] == "Health care" and by["F%d" % (200 + i)]["fails"][0] == "sector" for i in range(12)),
   "health plans: health care, outside the field")
ok(abs(by["F19"]["place"]["ep"] - base.pct_rank([r["val"]["ep"] for r in fins])[fins.index(by["F19"])]) < 1e-12,
   "the place is the rank among the financial companies")
ok(by["F300"]["fails"] == ["sector", "c04q"] and by["F300"]["place"].get("ep") is not None, "blank-check: ranked, outside the field %s %s" % (by["F300"]["fails"], by["F300"]["place"]))
ok(ctx["diag"]["sectors"]["Financials"] == 25 and ctx["diag"]["sector_rule_pass"] == 24, "diag counts %s" % ctx["diag"])
print("v_pil on planted rows: places inside the financial sector, each missing figure fails, health plans out: OK")

# ------------------------------------------------------------------------- 5. nothing reaches another screen
CIKS = {"ma": 2001, "v": 2002, "spgi": 2003, "mco": 2004, "adp": 2005, "ko": 2006, "cost": 2007, "msft": 2008}
SICS = {"ma": "7389", "v": "7389", "spgi": "7320", "mco": "7320", "adp": "7374", "ko": "2080", "cost": "5399", "msft": "7372"}
panel = {str(c): {"tk": nm.upper(), "nm": nm, "sic": SICS[nm], "sym": nm.upper(), "px": 100.0, "mc": 1e11 + c, "adv": 5e7,
                  "dd": -0.1} for nm, c in CIKS.items()}
extra_recs = {"3001": {"tk": "BKX", "nm": "Bank X", "sic": "6022", "sym": "BKX", "px": 50.0, "mc": 2e10, "adv": 9e6, "dd": -0.3},
              "3002": {"tk": "INX", "nm": "Ins X", "sic": "6331", "sym": "INX", "px": 50.0, "mc": 3e10, "adv": 9e6, "dd": -0.2},
              "3003": {"tk": "LOW", "nm": "Low X", "sic": "6022", "sym": "LOW", "px": 4.0, "mc": 3e10, "adv": 9e6, "dd": -0.2},
              str(CIKS["ma"]): {"tk": "DUP", "nm": "dup", "sic": "6022", "sym": "DUP", "px": 9.0, "mc": 1.0, "adv": 9e6, "dd": 0}}
FBY = {c: FACTS[nm] for nm, c in CIKS.items()}
FBY.update({3001: FACTS["ma"], 3002: FACTS["v"], 3003: FACTS["ko"]})
facts = lambda c: FBY.get(int(c))            # noqa: E731
mods = [kan] + ver.load() + verx.load()
ok([m.KEY for m in mods] == ["kan", "v_nyg", "v_rob", "v_zla", "v_kan", "v_hoh", "v_pil", "v_blo", "v_grb"], "nine screens")
dump = lambda res, k: json.dumps([res[k][0], res[k][1]], sort_keys=True, default=repr)     # noqa: E731
a = run.compute(copy.deepcopy(panel), None, "2026-11-30", 0.02, mods, facts=facts)
b = run.compute(copy.deepcopy(panel), None, "2026-11-30", 0.02, mods, facts=facts, extra={"v_pil": copy.deepcopy(extra_recs)})
for m in mods:
    if m.KEY != "v_pil":
        ok(dump(a, m.KEY) == dump(b, m.KEY), "%s unchanged by the financial rows" % m.KEY)
pu = {r["cik"] for r in b["v_pil"][0]}
ok({"3001", "3002"} <= pu and "3003" not in pu and len(pu) == len(panel) + 2, "v_pil holds the panel plus the rows past the floors")
ok([r["tk"] for r in b["v_pil"][0] if r["cik"] == str(CIKS["ma"])] == ["MA"], "the panel's record wins over a duplicate")
ok([r["mc"] for r in b["v_pil"][0]] == sorted((r["mc"] for r in b["v_pil"][0]), reverse=True), "largest first, as base_rows")
ok({r["cik"] for r in a["v_pil"][0]} == set(panel), "without the rows v_pil holds the panel alone")
ok(run.compute(copy.deepcopy(panel), None, "2026-11-30", 0.02, mods[:1], facts=facts, extra={"v_pil": extra_recs})["kan"][0]
   == a["kan"][0], "extra for a screen not run: nothing")
print("the eight other screens: identical rows with and without the financial rows: OK")

# ------------------------------------------------------------------------- 6. first list (A22 item 6)
F = run.first_list_from
ok(F([], "2026-12-31") == "2026-12-24", "fresh ledger: the module's first formation")
ok(F(["2026-09-30"], "2026-12-31") == "2026-12-24", "only lists before the first formation sealed")
ok(F(["2026-12-31"], "2026-12-31") == "2027-03-24", "2026-12-31 sealed before: 2027-03-31")
ok(F(["2026-12-30", "2026-12-31"], "2026-12-31") == "2027-03-24", "a quarter-end on another day of the month")
ok(F(["2026-12-31", "2027-03-31"], "2026-12-31") == "2027-06-24", "two quarters sealed: the next")
ok(F(["2027-09-30"], "2026-12-31") == "2027-12-24" and F(["2027-12-31"], "2026-12-31") == "2028-03-24", "across the year")
ok(F(None, None) == "9999-99-24", "no first formation: never")


def out_for(key, scan, lists, asof, sha="s1"):
    return {"recipe": key + "_r", "recipe_sha": sha, "scan": scan, "asof": asof, "engine": "e", "y10": 0.04,
            "first_formation": "2026-12-31", "held": 20, "companies": [{"c": "1", "t": "A", "px": 1.0, "rank": 1}],
            "replay": {"lists": {d: {"y10": 0.04, "picks": [{"c": "1", "t": "A", "px": 1.0, "rank": 1}]} for d in lists}}}


def open_led(dir_):
    return run._open_ledger(os.path.join(dir_, "ledger.bin"), "pw", [], os.path.join(run.DATA, "site_salt.json"))[0]


L1 = tempfile.mkdtemp()                  # (a) fresh ledger, nothing sealed: all keys on the old path, 12-31 sealed
run.record({"kan": out_for("kan", "2026-12-15", ["2026-09-30"], "2026-12-20"),
            "v_pil": out_for("v_pil", "2026-12-15", [], "2026-12-20")}, "pw", L1)
led = open_led(L1)
ok("first_list_from" not in led["screens"]["v_pil"] and led["screens"]["kan"]["formations"] == [], "fresh: old path")
run.record({"kan": out_for("kan", "2026-12-31", ["2026-12-31"], "2027-01-05"),
            "v_pil": out_for("v_pil", "2026-12-31", ["2026-12-31"], "2027-01-05")}, "pw", L1)
led = open_led(L1)
ok([f["scan"] for f in led["screens"]["v_pil"]["formations"]] == ["2026-12-31"], "started before: first list 2026-12-31")
L2 = tempfile.mkdtemp()                  # (b) others sealed 12-31 in an earlier run: the new key starts at 2027-03-31
run.record({"kan": out_for("kan", "2026-12-31", ["2026-12-31"], "2027-01-05")}, "pw", L2)
run.record({"kan": out_for("kan", "2027-01-15", ["2026-12-31"], "2027-01-20"),
            "v_pil": out_for("v_pil", "2027-01-15", ["2026-12-31"], "2027-01-20")}, "pw", L2)
led = open_led(L2)
ok(led["screens"]["v_pil"]["first_list_from"] == "2027-03-24" and led["screens"]["v_pil"]["formations"] == [],
   "started after the lists of 2026-12-31 were sealed: no late 2026-12-31 list")
s2 = run.record({"v_pil": out_for("v_pil", "2027-03-31", ["2026-12-31", "2027-03-31"], "2027-04-05")}, "pw", L2)
led = open_led(L2)
ok([f["scan"] for f in led["screens"]["v_pil"]["formations"]] == ["2027-03-31"] and s2["v_pil"]["first_list_from"] == "2027-03-24",
   "first list 2027-03-31")
run.record({"kan": out_for("kan", "2027-06-30", ["2027-06-30"], "2027-07-05"),
            "v_pil": out_for("v_pil", "2027-06-30", ["2027-06-30"], "2027-07-05")}, "pw", L2)
ok(open_led(L2)["screens"]["v_pil"]["first_list_from"] == "2027-03-24", "the kept date never moves")
L3 = tempfile.mkdtemp()                  # (c) a ledger with lists, 12-31 sealed in the same run as the new key enters
run.record({"kan": out_for("kan", "2026-09-30", ["2026-09-30"], "2026-10-05")}, "pw", L3)
ledk = open_led(L3)
ok(ledk["screens"]["kan"]["formations"] == [], "kan: nothing before its first formation (fixture)")
L3b = tempfile.mkdtemp()
run.record({"kan": dict(out_for("kan", "2026-09-30", ["2026-09-30"], "2026-10-05"), first_formation="2026-09-30")}, "pw", L3b)
run.record({"kan": out_for("kan", "2026-12-31", ["2026-12-31"], "2027-01-05"),
            "v_pil": out_for("v_pil", "2026-12-31", ["2026-12-31"], "2027-01-05")}, "pw", L3b)
led = open_led(L3b)
ok(led["screens"]["v_pil"]["first_list_from"] == "2026-12-24" and [f["scan"] for f in led["screens"]["v_pil"]["formations"]]
   == ["2026-12-31"], "sealed in the same run: the new key's first list is 2026-12-31")
# (d) a key already in the ledger takes the old path whatever the ledger holds
L4 = tempfile.mkdtemp()
run.record({"kan": out_for("kan", "2026-12-31", ["2026-12-31"], "2027-01-05"),
            "v_x": dict(out_for("v_x", "2026-12-15", [], "2027-01-05"))}, "pw", L4)
run.record({"v_x": out_for("v_x", "2027-01-15", ["2026-12-31"], "2027-01-20")}, "pw", L4)
led = open_led(L4)
ok("first_list_from" not in led["screens"]["v_x"] and [f["scan"] for f in led["screens"]["v_x"]["formations"]] == ["2026-12-31"],
   "a key in the ledger: the old path (late list sealed as main's code does)")
# the site shows the ledger's first formation
sd = run.site_data({"v_pil": dict(out_for("v_pil", "2027-03-31", [], "2027-04-05"), rules=PIL.RULES, replay=None)},
                   {"v_pil": dict(s2["v_pil"])})
ok(sd["screens"]["v_pil"]["first_formation"] == "2027-03-31" and sd["screens"]["v_pil"]["live"]["first_formation"] == "2027-03-31",
   "site: first formation from the ledger")
print("first list: fresh ledger, sealed before, sealed in the same run, kept, existing keys on the old path, site date: OK")

# ------------------------------------------------------------------------- 7. main's record() against this branch's
MAIN_REV = "121b31d7"
try:
    src = subprocess.run(["git", "-C", ROOT, "show", "%s:screens/run.py" % MAIN_REV], capture_output=True, text=True,
                         check=True).stdout
except Exception:  # noqa: BLE001
    src = None
if src:
    sys.path.insert(0, os.path.join(ROOT, "tools", "equity", "verified"))
    import ledger_compare as LC                       # noqa: E402
    pth = os.path.join(tempfile.mkdtemp(), "run_main.py")
    open(pth, "w").write(src)
    MR = LC.load_main(pth)
    keys8 = ["kan", "v_nyg", "v_rob", "v_zla", "v_kan", "v_hoh", "v_blo", "v_grb"]
    FX = tempfile.mkdtemp()                           # a ledger fixture built by MAIN's record(): two runs before 12-31
    MR.record({k: out_for(k, "2026-12-15", ["2026-09-30"], "2026-12-20") for k in keys8}, "pw", FX)
    MR.record({k: out_for(k, "2026-12-15", ["2026-09-30"], "2026-12-21") for k in keys8}, "pw", FX)
    for step, (scan, lists, asof) in enumerate((("2026-12-31", ["2026-09-30", "2026-12-31"], "2027-01-05"),
                                                ("2027-01-15", ["2026-12-31"], "2027-01-20"))):
        outs = {k: out_for(k, scan, lists, asof) for k in keys8}
        outs["v_pil"] = out_for("v_pil", scan, lists, asof, sha="p3")
        A_, B_ = tempfile.mkdtemp(), tempfile.mkdtemp()
        shutil.copy(os.path.join(FX, "ledger.bin"), A_)
        shutil.copy(os.path.join(FX, "ledger.bin"), B_)
        sa = MR.record(copy.deepcopy(outs), "pw", A_)
        sb = run.record(copy.deepcopy(outs), "pw", B_)
        la, lb = open_led(A_), open_led(B_)
        for k in keys8:
            ok(json.dumps(la["screens"][k], sort_keys=True) == json.dumps(lb["screens"][k], sort_keys=True),
               "step %d: %s sealed the same by main's and this branch's record()" % (step, k))
            ok(sa[k] == sb[k], "step %d: summary of %s the same" % (step, k))
        shutil.copy(os.path.join(B_, "ledger.bin"), FX)
    print("main's record() (%s) against this branch's on a ledger fixture built by main's code: the eight screens identical: OK"
          % MAIN_REV)
else:
    print("main's record(): git not available here, comparison skipped")

FINAL = True

# ------------------------------------------------------------------------- planted faults
FIN, RUN, SEC, MS = "screens/fin.py", "screens/run.py", "tools/equity/verified/sectors.py", "tools/equity/verified/make_spec.py"
MUTANTS = [
    (SEC, '[[6000, 6323, "Banks, lenders, brokers and insurers"], [6325, 6411,', '[[6000, 6324, "Banks, lenders, brokers and insurers"], [6325, 6411,', "field: health plans back in", True),
    (SEC, '[6325, 6411, "Banks, lenders, brokers and insurers"],', '[6326, 6411, "Banks, lenders, brokers and insurers"],', "field: 6325 out", True),
    (SEC, '[6710, 6726, "Financial holding companies"]]},', '[6710, 6727, "Financial holding companies"]]},', "field: 6727 in", True),
    (FIN, 'SECTOR = "Financials"', 'SECTOR = "Financial"', "candidates: wrong sector name", False),
    (FIN, 'if str(c) in have:\n            continue', 'if False:\n            continue', "panel companies added again", False),
    (FIN, 'if not info or not is_financial(sic):', 'if not info:', "every sector added", False),
    (FIN, 'or not src.PN.is_us(subs.get(c) or {}, sub.get(c), ctx):', ':', "is_us not applied", False),
    (FIN, 'm["dei_shares"] = dei["val"] if dei else None', 'm["dei_shares"] = None', "cover-page shares lost", False),
    (FIN, 'm["eps_shares"] = (ni_fy / eps) if (eps and ni_fy and eps > 0.01 and ni_fy > 0) else None',
     'm["eps_shares"] = (ni_fy / eps) if (eps and ni_fy) else None', "EPS shares without its guards", False),
    (FIN, 'm["bs_cash_and_sti"] = _cash(lambda c, _y=None: bs(c)) if bs_date else None', 'm["bs_cash_and_sti"] = bs("cash")', "cash: not compute's", False),
    (FIN, 'if x < d and (dd - date.fromisoformat(x)).days <= 400}', 'if x < d and (dd - date.fromisoformat(x)).days <= 300}', "a year of scans cut short", False),
    (FIN, 'cand[str(c)][1] = "mc" if rec.get("mc") else "us"', 'cand[str(c)][1] = "mc"', "stage: market value always", False),
    (FIN, 'if c in field:\n                    reached.append("field")', 'reached.append("field")', "stage: field not checked", False),
    (FIN, 'if src.univ(d) and src.bars(d):', 'if True:', "kept without that day's universe", False),
    (FIN, 'if hit and hit.get("v") == VERSION and hit.get("d") == d:', 'if hit:', "cache read for any day", False),
    (RUN, 'rows = base_rows(dict(add, **(companies or {})), closes) if add else allrows',
     'rows = base_rows(dict(companies or {}, **add), closes) if add else allrows', "a duplicate overrides the panel", False),
    (RUN, 'rows = base_rows(dict(add, **(companies or {})), closes) if add else allrows',
     'rows = allrows + base_rows(add, closes) if add else allrows', "rows unsorted and not deduplicated", False),
    (RUN, '        add = (extra or {}).get(m.KEY)\n', '        add = next(iter((extra or {}).values()), None)\n', "rows reach every screen", False),
    (RUN, '    later = sorted(s[:7] for s in sealed or () if s and s[:7] >= q)', '    later = sorted(s[:7] for s in sealed or () if s and s[:7] > q)', "first list: 12-31 sealed ignored", False),
    (RUN, 'y, m = int(later[-1][:4]), int(later[-1][5:7]) + 3', 'y, m = int(later[0][:4]), int(later[0][5:7]) + 3', "first list: from the earliest sealed", False),
    (RUN, 'q = "%04d-%02d" % (y + (m > 12), m - 12 if m > 12 else m)', 'q = "%04d-%02d" % (y, m - 12 if m > 12 else m)', "first list: year not carried", False),
    (RUN, '    sealed0 = sorted({f["scan"] for x in led["screens"].values() for f in x.get("formations") or []})\n',
     '', "first list: sealed state read during the loop", False, ('if key not in led["screens"] and sealed0:',
      'if key not in led["screens"] and sorted({f["scan"] for x in led["screens"].values() for f in x.get("formations") or []}):'),
     ('first_list_from(sealed0, out.get("first_formation"))',
      'first_list_from(sorted({f["scan"] for x in led["screens"].values() for f in x.get("formations") or []}), out.get("first_formation"))')),
    (RUN, 'live_from = L.get("first_list_from") or live_from[:8] + "24"', 'live_from = live_from[:8] + "24"', "kept date not used", False),
    (RUN, 'if key not in led["screens"] and sealed0:', 'if sealed0:', "existing keys take the new path", False),
    (RUN, 'if key not in led["screens"] and sealed0:', 'if key not in led["screens"]:', "fresh ledger takes the new path", False),
    (RUN, '                live["first_formation"] = s["first_formation"] = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)).isoformat()',
     '                live["first_formation"] = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)).isoformat()', "site: page date not set", False),
    (RUN, 'fl, {r["cik"] for r in rows}, {r["cik"] for r in rows if (r.get("f") or {}).get("sector")}),',
     'fl, {r["cik"] for r in rows}, {r["cik"] for r in rows}),', "status: field stage = universe", None),
]


def mutants():
    import re  # noqa: F401
    bad = 0
    for mu in MUTANTS:
        fn, old, new, label, via_spec = mu[:5]
        more = list(mu[5:])
        tmp = tempfile.mkdtemp()
        dst = os.path.join(tmp, "repo")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("cache", "node_modules", "__pycache__"), symlinks=True)
        err = None
        for f_, o_, n_ in [(fn, old, new)] + [(fn, a_, b_) for a_, b_ in more]:
            p_ = os.path.join(dst, f_)
            t_ = open(p_).read()
            if t_.count(o_) != 1:
                err = "pattern found %d times" % t_.count(o_)
                break
            open(p_, "w").write(t_.replace(o_, n_))
        if err:
            print("TEST ERROR  %-45s %s" % (label, err))
            bad += 1
            shutil.rmtree(tmp, ignore_errors=True)
            continue
        if via_spec:                           # a table: written through make_spec / make_text, as their data files
            for tool in ("make_spec.py", "make_text.py"):
                subprocess.run([sys.executable, os.path.join(dst, "tools", "equity", "verified", tool), "--write"],
                               capture_output=True)
        if via_spec is None:                   # a status-only line: the check runs on the picks below
            pass
        r_ = subprocess.run([sys.executable, os.path.join(dst, "tests", "screens_fin_smoke.py")], capture_output=True,
                            text=True, cwd=dst)
        caught = r_.returncode != 0
        if via_spec is None and not caught:
            caught = _status_check(dst) == 3
        print("%s  %s" % ("caught" if caught else "MISSED", label))
        bad += not caught
        shutil.rmtree(tmp, ignore_errors=True)
    print("planted faults: %d of %d caught" % (len(MUTANTS) - bad, len(MUTANTS)))
    return bad


def _status_check(dst):
    """the field stage of the status counts, through picks() on a copy (only for the status-only fault)"""
    code = r'''
import sys, os, json, tempfile, types
sys.path.insert(0, %r)
os.environ["Y10"] = "0.02"; os.environ["SCREENS_NO_REPLAY"] = "1"
from screens import fin, run
fin.DIR = tempfile.mkdtemp()
recs = {"3001": {"tk": "BKX", "nm": "B", "sic": "6022", "sym": "BKX", "px": 50.0, "mc": 2e10, "adv": 9e6, "dd": -0.3},
        "3002": {"tk": "SPC", "nm": "S", "sic": "6770", "sym": "SPC", "px": 10.0, "mc": 2e10, "adv": 9e6, "dd": -0.3}}
got = {"v": fin.VERSION, "d": "2026-11-30", "companies": recs, "cand": {"3001": ["banks and lending 6000-6199", "mc"],
       "3002": ["blank-check companies 6770", "mc"]}}
fin.extra = lambda d, comp, mods: ({m.KEY: recs for m in mods if m.KEY in fin.KEYS}, got)
run._triage = lambda: (types.SimpleNamespace(months=lambda: ["2026-11-30"], load=lambda d: {"d": d, "companies": {}},
                       load_mark=lambda: {}), None)
run.load_facts = lambda c: None
run.OUT = tempfile.mkdtemp()
outs = run.picks("2026-12-01")
st = outs["v_pil"]["fin"]["stages"]
fm = outs["v_pil"]["fin"]
if fm["field"] != 1 or set(fm["field_missing"]) != {"ep", "bp", "c04q", "p03"}:
    sys.exit(4)
sys.exit(0 if st["blank-check companies 6770"]["field"] == 0 and st["banks and lending 6000-6199"]["field"] == 1 else 3)
''' % dst
    r_ = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=dst)
    return r_.returncode


ok(_status_check(ROOT) == 0, "status counts through picks(): field stage")
print("SCREENS FIN SMOKE OK (%d checks)" % N[0])

if __name__ == "__main__" and "--mutants" in sys.argv:
    sys.exit(1 if mutants() else 0)
