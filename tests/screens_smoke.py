"""Smoke test of the investor screens (screens/): the frozen Kantesaria rules on real SEC samples, the screen logic on
planted rows, the as-filed replay, the sealed record and the site build. No network.

  python3 tests/screens_smoke.py              run the checks
  python3 tests/screens_smoke.py --demo DIR   also build an UNENCRYPTED preview site with 1,500 invented companies
"""
import gzip
import json
import os
import random
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["Y10"] = "0.02"

from qs.extract import CompanyData          # noqa: E402
from qs.pit import facts_as_of              # noqa: E402
from qs.portal import Sealer                # noqa: E402
from screens import fin, kan, run, site, ver, verx     # noqa: E402

fin.DIR = tempfile.mkdtemp()                 # the financial rows of v_pil (screens/fin.py): never the real cache here

SAMPLES = os.path.join(ROOT, "tests", "real_samples")
SIC = {"msft": 7372, "aapl": 3571, "ma": 7389, "mco": 7320, "spgi": 7320, "fico": 7372, "adp": 7374, "cost": 5399,
       "ko": 2080, "hsy": 2060, "jnj": 2834, "intc": 3674, "lrcx": 3559, "odfl": 4213, "pool": 5090, "tjx": 5651,
       "dhi": 1531, "tol": 1531, "ggg": 3561, "fls": 3561, "ait": 5080, "fix": 1700, "rrc": 1311, "veev": 7372,
       "alab": 3674, "allo": 2836}
MC = {"msft": 3.6e12, "aapl": 3.5e12, "ma": 4.9e11, "mco": 8.8e10, "spgi": 1.6e11, "fico": 4.2e10, "adp": 1.1e11,
      "cost": 4.2e11, "ko": 3.0e11, "hsy": 3.6e10, "jnj": 4.0e11, "intc": 1.2e11, "lrcx": 1.3e11, "odfl": 3.6e10,
      "pool": 1.2e10, "tjx": 1.5e11, "dhi": 4.5e10, "tol": 1.3e10, "ggg": 1.4e10, "fls": 8e9, "ait": 9e9, "fix": 2.5e10,
      "rrc": 9e9, "veev": 4.5e10, "alab": 2.5e10, "allo": 4e9}
FACTS, CIK = {}, {}
for i, nm in enumerate(sorted(SIC)):
    with gzip.open(os.path.join(SAMPLES, "%s_companyfacts_subset.json.gz" % nm), "rt") as f:
        sub = json.load(f)
    c = int(sub.get("cik") or (900000 + i))
    FACTS[c], CIK[nm] = sub, c

# ---------------------------------------------------------------------------------- 1. industries and helpers
assert kan.exclusion(6022) == (True, "Banks") and kan.exclusion(6331) == (True, "Insurance")
assert kan.exclusion(2836)[0] is True and kan.exclusion(2836)[1].startswith("Health care")
assert kan.exclusion(7372) == (False, None) and kan.exclusion(4953) == (False, None)       # software, waste: in
assert kan.exclusion(4911) == (False, "Utilities") and kan.exclusion(1311) == (False, "Energy")
assert kan.exclusion(3571)[1].startswith("Technology hardware") and kan.exclusion(3674) == (False, None)
assert kan.exclusion(None) == (True, "Industry code unknown")
assert kan.sector_of(7372) == "Software and IT services" and kan.sector_of(99999) == "Other"
assert kan._median([3, None, 1, 2]) == 2 and kan._median([1, 2, 3, 4]) == 2.5 and kan._median([None]) is None
pr = kan._pct_rank([10, None, 30, 20, 20])
assert pr[0] == 0 and pr[2] == 1 and abs(pr[3] - 0.5) < 1e-9 and pr[3] == pr[4] and 1 not in pr
assert abs(kan._cagr(200, 100, 5) - (2 ** 0.2 - 1)) < 1e-12 and kan._cagr(-5, 100, 5) == -1.0 and kan._cagr(5, 0, 5) is None
print("industries, medians, percentile ranks, growth: OK")

# ---------------------------------------------------------------------------------- 2. measures on real filings
M = {}
for nm, c in CIK.items():
    M[nm] = kan.measures(CompanyData(facts_as_of(FACTS[c], "2026-12-09")), "2026-12-09")
ma = M["ma"]
assert ma["yrs"] >= 15 and ma["loss"] == 0 and 0.10 < ma["g_rev"] < 0.25 and 0.10 < ma["g_eps"] < 0.35, ma
assert ma["d_opm"] is not None and 0 < ma["capex"] < 0.05 and ma["fcf"] > 1e10 and ma["acq"] is not None, ma
assert M["intc"]["loss"] >= 1 and M["intc"]["g_eps"] == -1.0, M["intc"]                     # loss years, EPS gone
assert M["alab"]["yrs"] < 10 and M["alab"]["loss"] is None, M["alab"]                       # a short record
assert M["msft"]["capex"] > 0.15, M["msft"]                                                 # heavy capital spending
old = kan.measures(CompanyData(facts_as_of(FACTS[CIK["ma"]], "2021-03-01")), "2021-03-01")  # point in time
assert old["fy"] == 2020 and old["fy"] < ma["fy"] and old["g_rev"] != ma["g_rev"], old
stale = kan.measures(CompanyData(facts_as_of(FACTS[CIK["ma"]], "2021-03-01")), "2026-12-09")
assert stale["stale"] and stale["yrs"] == 0
print("measures on real SEC samples (Mastercard %d years, sales +%.1f%%, EPS +%.1f%% a year; point in time 2021 = FY%d): OK"
      % (ma["yrs"], 100 * ma["g_rev"], 100 * ma["g_eps"], old["fy"]))

# ---------------------------------------------------------------------------------- 3. the screen on planted rows
def planted(i, **kw):
    m = {"fy": 2025, "fy_end": "2025-12-31", "yrs": 12, "loss": 0, "g_rev": 0.05 + 0.001 * i, "g_eps": 0.05 + 0.001 * i,
         "d_opm": 0.01, "capex": 0.10 - 0.0005 * i, "fcf": 5e8, "acq": 0.1, "acq_prev": 0.1, "stale": False, "notes": []}
    m.update(kw)
    return {"cik": str(1000 + i), "tk": "T%d" % i, "nm": "Test %d" % i, "sic": 7372, "mc": 1e10, "px": 50.0, "m": m}


rows = [planted(i) for i in range(100)]
rows[99]["sic"] = 6022                                   # a bank with the best numbers: house-excluded
rows[98]["m"]["loss"] = 1                                # one loss year
rows[97]["m"]["acq"], rows[97]["m"]["acq_prev"] = 0.9, 0.8   # a serial acquirer
rows[96]["m"]["acq"], rows[96]["m"]["acq_prev"] = 0.9, 0.1   # one large deal: passes A5
rows[95]["m"]["fcf"] = 1e8                               # cash yield 1%: below the 2% bond
rows[94]["m"]["g_eps"] = None                            # a missing measure fails
rows[93]["sic"] = 2834                                   # pharma
med = kan.screen(rows, 0.02)
by = {r["tk"]: r for r in rows}
assert by["T99"]["house"] and not by["T99"]["pass"]
assert by["T98"]["fails"] == ["B2"] and by["T97"]["fails"] == ["A5"] and by["T95"]["fails"] == ["P1"]
assert by["T96"]["pass"] and by["T94"]["fails"] == ["B3"] and by["T93"]["fails"] == ["AX"]
assert by["T10"]["fails"] == ["B3", "B6"], by["T10"]["fails"]         # below the median on growth and capital
ps = sorted((r for r in rows if r["pass"]), key=lambda r: r["rank"])
assert [r["rank"] for r in ps] == list(range(1, len(ps) + 1)) and 40 <= len(ps) <= 50, len(ps)
assert all(a["third"] <= b["third"] for a, b in zip(ps, ps[1:]))
assert min(r["q"] for r in ps if r["third"] == 0) >= max(r["q"] for r in ps if r["third"] == 2)
ctx = {"y10": 0.02, "med": med}
row = run.company_row(by["T96"], kan, ctx)
assert len(row["f"]) == len(kan.RULES) and set(row["f"]) == {"1"} and row["rank"] == by["T96"]["rank"]
assert len(row["v"]) == len(kan.RULES) == len(row["d"]) and row["v"][0] == "12 yrs" and row["v"][6] == "Allowed"
assert row["d"][1] == "No loss-making year in the last 10." and "10-year Treasury yields 2.00%" in row["d"][5], row["d"]
bad = run.company_row(by["T94"], kan, ctx)                 # EPS growth missing: the cell and the sentence say so
assert bad["f"][2] == "0" and "n/a" in bad["v"][2] and "cannot be measured" in bad["d"][2], (bad["v"], bad["d"][2])
assert run.company_row(by["T93"], kan, ctx)["v"][6].startswith("Health care")
assert "\u2212" in kan.pts(-0.012) and kan.spc(0.05, 0) == "+5%" and kan.pc(None) == "n/a"
print("screen on planted rows (%d pass; house, loss, acquirer, yield, missing, industry each caught): OK" % len(ps))

# ---------------------------------------------------------------------------------- 4. picks, replay, record, site
tmp = tempfile.mkdtemp()
RET = os.path.join(tmp, "returns")
os.makedirs(RET)
SCANS = ["2026-06-30", "2026-07-15", "2026-09-30", "2026-10-15", "2026-11-30"]


def panel_for(d):
    comp = {}
    for nm, c in CIK.items():
        mc = MC[nm] * (0.12 if nm in ("ma", "veev") else 1.0)           # two names made cheap enough to pass
        comp[str(c)] = {"tk": nm.upper(), "nm": FACTS[c].get("entityName") or nm, "sic": str(SIC[nm]), "sym": nm.upper(),
                        "px": 100.0, "mc": mc, "adv": 5e7}
    comp["777"] = {"tk": "PENNY", "nm": "Penny Co", "sic": "7372", "sym": "PENNY", "px": 2.0, "mc": 9e9, "adv": 5e7}
    comp["778"] = {"tk": "THIN", "nm": "Thin Co", "sic": "7372", "sym": "THIN", "px": 50.0, "mc": 9e9, "adv": 1e5}
    return {"ym": d, "d": d, "e": d, "companies": comp}


def wj(path, obj):
    with gzip.open(path, "wt") as f:
        json.dump(obj, f)


for s in SCANS[:-1]:
    wj(os.path.join(RET, "%s.json.gz" % s), {str(c): [0.10 if nm in ("ma", "veev") else 0.01, "ok"] for nm, c in CIK.items()})
wj(os.path.join(RET, "index.json.gz"), {s: {"SPY": 0.02, "IWM": 0.0} for s in SCANS[:-1]})
PN = types.SimpleNamespace(months=lambda: list(SCANS), load=panel_for,
                           load_mark=lambda: {"day": "2026-12-08", "closes": {"MA": 110.0, "MSFT": 900.0}})
P = types.SimpleNamespace(RETURNS=RET)
run._triage = lambda: (PN, P)
run.load_facts = lambda cik: FACTS.get(int(cik))
run.OUT = os.path.join(tmp, "out")
outs = run.picks(today="2026-12-09")
assert list(outs)[0] == "kan" and os.path.exists(os.path.join(run.OUT, "kan.json.gz"))
out = outs["kan"]
tk = {c["t"]: c for c in out["companies"]}
assert "PENNY" not in tk and "THIN" not in tk and out["n_universe"] == len(CIK)       # price and volume floors
assert out["scan"] == "2026-11-30" and out["price_day"] == "2026-12-08" and out["y10"] == 0.02
assert abs(tk["MA"]["px"] - 110.0) < 1e-9 and abs(tk["MSFT"]["px"] - 100.0) < 1e-9    # mark applied; a 9x jump is not
passed = sorted(c["t"] for c in out["companies"] if c["rank"])
assert "MA" in passed and all(set(tk[t]["f"]) == {"1"} for t in passed), passed
assert all(len(c["v"]) == len(kan.RULES) == len(c["d"]) for c in out["companies"])
assert "straight years of reported sales and profit" in tk["MA"]["d"][0] and tk["MA"]["v"][0].endswith("yrs")
assert out["first_formation"] == "2026-12-31" and out["top_n"] == 10 and out["orders"] == [["gap", "cash-yield gap"]]
assert tk["JNJ"]["ex"].startswith("Health care") and tk["ALLO"]["house"] and tk["AAPL"]["ex"].startswith("Technology")
assert out["n_pass"] == len(passed) and out["n_eligible"] == sum(1 for c in out["companies"] if not c["house"])
q = out["replay"]["quarters"]
assert [x["from"] for x in q] == ["2026-06-30", "2026-09-30"] and q[0]["complete"] and q[0]["to"] == "2026-09-30"
assert abs(q[0]["spy"] - (1.02 ** 2 - 1)) < 1e-4 and abs(q[0]["univ"] - q[1]["univ"]) < 0.02
assert q[0]["n"] >= 1 and q[0]["picks"] > q[0]["univ"], q[0]                         # the planted 10% names
assert q[1]["through"] == "2026-11-30" and q[1]["to"] is None and not q[1]["complete"]
print("picks from the triage cache layout (%s pass), mark prices, replay of 2 quarter-ends: OK" % ", ".join(passed))

# the size cut-off is counted on the eligible side: the N largest outside the house exclusions, plus the larger excluded ones
_n = kan.N_ELIGIBLE
kan.N_ELIGIBLE = 3
_u = run.universe({str(i): {"tk": t, "nm": t, "sic": sic, "sym": t, "px": 50.0, "mc": mc, "adv": 5e7} for i, (t, sic, mc) in enumerate(
    [("A", "7372", 100e9), ("B", "6021", 90e9), ("C", "3674", 80e9), ("D", "6798", 70e9), ("E", "5812", 60e9),
     ("F", "7372", 50e9), ("G", "6022", 40e9), ("H", "", 95e9)])})
assert [r["tk"] for r in _u] == ["A", "H", "B", "C", "D", "E"], [r["tk"] for r in _u]     # H: unknown industry, not counted
kan.N_ELIGIBLE = _n
print("universe: the N largest eligible companies, larger excluded ones kept for the look-up: OK")

rd = os.path.join(tmp, "rec")
rec1 = run.record({"kan": out}, "pw-one", rd)["kan"]
assert rec1["snapshots"] == [{"scan": "2026-11-30", "n": len(passed)}] and rec1["changes"] is None and rec1["formations"] == []
assert "lists" in out["replay"] and out["replay"]["lists"] == {}                       # no quarter-end of the live record yet
# the next scan is the quarter-end 2026-12-31: its list (accounts as filed by that day) is the first formation
SCANS.append("2026-12-31")
wj(os.path.join(RET, "2026-11-30.json.gz"), {str(c): [0.01, "ok"] for nm, c in CIK.items()})
wj(os.path.join(RET, "index.json.gz"), {s: {"SPY": 0.02, "IWM": 0.0} for s in SCANS[:-1]})
out2 = run.picks(today="2027-01-05")["kan"]
q2 = out2["replay"]["quarters"]
assert q2[-1]["from"] == "2026-12-31" and q2[-1]["live"] and q2[-1]["picks"] is None and q2[-1]["n"] >= 1, q2[-1]
assert not q2[0]["live"] and q2[1]["complete"] and q2[1]["to"] == "2026-12-31"
formed = [x["t"] for x in out2["replay"]["lists"]["2026-12-31"]["picks"]]
assert "MA" in formed and len(formed) == q2[-1]["n"]
out2["companies"] = [c for c in out2["companies"] if c["t"] != "MA"]                  # the list as shown lost a name
rec2 = run.record({"kan": out2}, "pw-one", rd)["kan"]
assert [x["scan"] for x in rec2["snapshots"]] == ["2026-11-30", "2026-12-31"] and rec2["changes"]["dropped"] == ["MA"]
assert rec2["formations"] == [{"scan": "2026-12-31", "sealed": "2027-01-05", "n": len(formed)}]
with open(os.path.join(rd, "ledger.bin"), "rb") as f:
    blob = f.read()
led = Sealer("pw-one", os.path.join(run.DATA, "site_salt.json")).open(blob)
assert b"MA" not in blob[:2000] and led["v"] == 3 and len(led["screens"]["kan"]["snapshots"]) == 2
assert [x["t"] for x in led["screens"]["kan"]["formations"][0]["picks"]] == formed    # as of the quarter-end, not as shown
out3 = json.loads(json.dumps(out2))
out3["asof"] = "2027-02-01"
out3["replay"]["lists"]["2026-12-31"]["picks"] = out3["replay"]["lists"]["2026-12-31"]["picks"][:1]   # later data differs
rec3 = run.record({"kan": out3}, "pw-one", rd)["kan"]
with open(os.path.join(rd, "ledger.bin"), "rb") as f:
    assert f.read() == blob                                                           # sealed once, never rewritten
assert rec3["formations"] == rec2["formations"] and rec3["snapshots"] == rec2["snapshots"]
# a second screen joins later: it gets its own part of the ledger and its own first formation; the first is untouched
other = dict(json.loads(json.dumps(out3)), key="zzz", recipe="other_v1", recipe_sha="0" * 64, first_formation="2027-03-31")
both = run.record({"kan": out3, "zzz": other}, "pw-one", rd)
assert both["kan"]["formations"] == rec2["formations"] and both["zzz"]["formations"] == [] and len(both["zzz"]["snapshots"]) == 1
rec4 = run.record({"kan": out3}, "new-password", rd, old=["pw-one"])["kan"]            # a new site password, old one known
assert rec4["formations"] == rec2["formations"] and rec4["snapshots"] == rec2["snapshots"]
with open(os.path.join(rd, "ledger.bin"), "rb") as f:
    led4 = Sealer("new-password", os.path.join(run.DATA, "site_salt.json")).open(f.read())
assert [x["t"] for x in led4["screens"]["kan"]["formations"][0]["picks"]] == formed and "zzz" in led4["screens"]
assert not any(f.startswith("ledger_before_") for f in os.listdir(rd))
rec5 = run.record({"kan": out2}, "another-password", rd)["kan"]                        # a password nobody can bridge
assert len(rec5["snapshots"]) == 1 and any(f.startswith("ledger_before_") for f in os.listdir(rd))
# a ledger written by screens-1.0.x (one screen at the top level) is carried into the per-screen layout
rd2 = os.path.join(tmp, "rec_old")
os.makedirs(rd2)
old_led = {"v": 2, "screen": kan.RECIPE, "recipe_sha": kan.RECIPE_SHA, "formations": [],
           "snapshots": [{"scan": "2026-11-13", "written": "2026-11-16", "engine": "kan-live-1.0.0", "y10": 0.04,
                          "picks": [{"c": "1", "t": "OLD", "px": 10.0, "rank": 1}]}]}
with open(os.path.join(rd2, "ledger.bin"), "wb") as f:
    f.write(Sealer("pw-one", os.path.join(run.DATA, "site_salt.json")).seal(old_led))
mig = run.record({"kan": out}, "pw-one", rd2)["kan"]
assert [x["scan"] for x in mig["snapshots"]] == ["2026-11-13", "2026-11-30"] and mig["changes"]["dropped"] == ["OLD"]
st = run.status()
assert "pass all rules" in st and "(live record)" in st and not any(t in st for t in ("MSFT", "Mastercard", "VEEV"))
print("sealed record: snapshots, changes, first formation sealed as of the quarter-end, never rewritten, a second "
      "screen added beside it, unreadable without the password, carried over to a new password and from the old "
      "layout, status text without names: OK")

data = run.site_data({"kan": out}, {"kan": rec2})
assert data["order"][:2] == ["kan", "nyg"] and data["screens"]["nyg"].get("live") is None and data["screens"]["nyg"]["pending"]
cols = data["screens"]["kan"]["live"]["cols"]
assert [c["id"] for c in cols] == kan.RULES and cols[5]["phone"] and cols[0]["grp"] == "Business" and cols[5]["h"] == "Cash yield"
assert data["screens"]["kan"]["record"] == rec2
assert "lists" not in data["screens"]["kan"]["live"]["replay"] and len(data["screens"]["kan"]["live"]["replay"]["quarters"]) == 2
for k in ("kan", "nyg"):
    h = data["screens"][k]["history"]
    assert h["years"] == list(range(2010, 2026)) and len(h["series"]["broad"]["y"]) == 16 and h["roll"]["broad_mkt"]["n"] == 133
    ids = [r["id"] for r in data["screens"][k]["rules"]]
    assert len(ids) == len(set(ids)) and all(r["source"] in ("his words", "our reading") for r in data["screens"][k]["rules"])
assert [r["id"] for r in data["screens"]["kan"]["rules"]] == kan.RULES
sd = os.path.join(tmp, "site")
try:
    site.build(data, "", out_dir=sd)
    raise AssertionError("an unencrypted build must be refused")
except SystemExit:
    pass
site.build(data, "pw-one", out_dir=sd, log=lambda *a: None)
info = json.load(open(os.path.join(sd, "data", "keyinfo.json")))
assert info["plain"] is False and info["cipher"] == "AES-256-GCM"
with open(os.path.join(sd, "data", "data.bin"), "rb") as f:
    blob = f.read()
assert b"Mastercard" not in blob and b"MASTERCARD" not in blob
back = Sealer("pw-one", os.path.join(run.DATA, "site_salt.json")).open(blob)
assert back["screens"]["kan"]["live"]["n_pass"] == out["n_pass"]
for fn in ("index.html", "app.js", "style.css", "wrangler.jsonc", "_headers", "robots.txt", "fonts/ibm-plex-sans-latin-400-normal.woff2"):
    assert os.path.exists(os.path.join(sd, fn)), fn
assert '"investor-screens"' in open(os.path.join(sd, "wrangler.jsonc")).read()
print("site: refused without a password; encrypted build opens with it; no company name readable in the file: OK")


# ---------------------------------------------------------------------------------- 4b. says-and-does screens (A20)
import hashlib                                             # noqa: E402
import subprocess                                          # noqa: E402
SPEC = json.load(open(os.path.join(ROOT, "screens", "data", "verified.json"), encoding="utf-8"))
CRITJ = json.load(open(os.path.join(ROOT, "screens", "data", "criteria.json"), encoding="utf-8"))
SPECX = json.load(open(os.path.join(ROOT, "screens", "data", "verified_x.json"), encoding="utf-8"))
for tool in ("make_spec.py", "make_text.py"):                  # the three files are exactly what their tables give
    assert subprocess.run([sys.executable, os.path.join(ROOT, "tools", "equity", "verified", tool)],
                          capture_output=True).returncode == 0, tool
assert [x["key"] for x in SPEC["screens"]] == ["v_nyg", "v_rob", "v_zla", "v_kan", "v_hoh", "v_pil"]
assert [x["key"] for x in SPECX["screens"]] == ["v_blo", "v_grb", "v_dav"]
ALLV = [ver.Screen(x) for x in SPEC["screens"]]
for x, sc in zip(SPEC["screens"], ALLV):
    assert x["sha"] == ver.spec_hash(x) == sc.RECIPE_SHA and len(x["criteria"]) >= 3 and set(x["class"]) == {m for m, _ in x["criteria"]}
    assert all(m in ver.MEAS and d in "+-" for m, d in x["criteria"]) and set(x["class"].values()) <= {"A", "B"}
    e = CRITJ["screens"][x["key"]]                         # page texts: one rule text per rule id, in order
    assert [r["id"] for r in e["rules"]] == sc.RULES and all(r["why"] and r["plain"] and r["src"] for r in e["rules"]), x["key"]
    assert e["sub"] == "says and does" and (not x["live"] or x["key"] in CRITJ["order"])
    assert not (x["live"] and e.get("pending")) and (x["live"] or not x.get("not_live") or e["pending"])
# the frozen state, pinned: the criteria hashes and the code that decides a list (the measure formulas, the sector map,
# the rank rule and the frozen modules they use). A change here is a new version: log it, count it, then update the pin.
# 2026-12-23, version 2 of the reading (A20 items 11-12): v_nyg, v_rob, v_kan and v_pil are version 2, v_hoh is new,
# v_zla is unchanged and keeps its hash of 2026-12-22. PIN_V1 holds the replaced hashes, which stay on record.
PIN_SPEC = {
             "v_nyg": "4951ba171b7bbfae488ab1aa0c0fb59d4bc20eaf13ef399bb19b47b587d4ffaa",
             "v_rob": "d0cba572701eda93e3261390f6756aeacefa0e56bc7e9c1bfaac0f8808eb75f5",
             "v_zla": "64cb0f5c1200cd09e185d88efa0069c14c6eeba79c9fd9fbfd955cac61dd462a",
             "v_kan": "ffceda220b5c0863053f04555216730a60514cdebe9d5796147ee37195bc4f5a",
             "v_hoh": "4955c0af980760b493523ff59a7c322c786944dce7066394900fa73ea323c490",
             # 2026-12-31 (A22 item 5): v_pil version 3, its field without health plans (SIC 6324), criteria unchanged
             "v_pil": "1e80c9419ba0bfe7e19676047cbb5bd5a07f1042a66f97a8074561d4460edc05"
            }
# 2026-12-30, reading round 3 (A22 items 2-3): two new screens, version 1, in screens/data/verified_x.json (screens/verx.py)
PIN_SPEC_X = {
             "v_blo": "877f01424aff3380d93b7f81f8478d67eca1ac706614ab0e4ce5d5ff92ea4cec",
             "v_grb": "741cad765e081900060767731b06af70ddb870663a01011846805d3c2dff6211",
             # 2027-01-01, reading round 4 (A23 item 2): one new screen, version 1, same file
             "v_dav": "fe4a6372ad72fadaa602edbece30b3f5e5297799b9dc62666dabd397d8d679ec"
            }
PIN_V1 = {
             "v_nyg": "63e72fdf825c89951d2597971aa87ff3275a1745b491023c06fe79d8a2835bf8",
             "v_rob": "313e149e6aad1e50a294572ea1074b873ae8720d8bfa7cf2cb703447ef39c3bf",
             "v_kan": "2c986cd373b522f23ebf7c466fbc6837fcc7d432ad02f389b3d93630f22853a3",
             "v_pil": "f91df4ad7b482c5e4dd0c735265a30776ad2fa49f0f12eb95c47558a2a9aabba"
            }
PIN_V2 = {                                                  # a third version keeps the second's hash on record
             "v_pil": "d6ebbf9f756eb6a8466132564b43bc4b663d3a237cdf81d2a2228b137b3562ac"
            }
PIN_CODE = {
             "screens/ver.py": "12554130cccc510469f370ba31924c9153cf3ae7678717c372a8070a998849e4",
             # verx-live-1.0.0 (2026-12-30, A22): the forms roe, lev and sp (spec 10a) beside the pinned ver.py
             "screens/verx.py": "feb19101bff0abbbba3e1d709ea25501f1a9a916b38fead5ef0547c62f919ea2",
             "screens/kan.py": "11428a02dd6676ceb7e0c71d1087862397ff5784fe7390aee6448514141073f5",
             "screens/base.py": "9a039d83b7e19257195263d5e373fbdd2a202cdf0357c5f7b43031843ef41bf2"
            }
assert {x["key"]: x["sha"] for x in SPEC["screens"]} == PIN_SPEC
assert {x["key"]: x["sha"] for x in SPECX["screens"]} == PIN_SPEC_X
for x in SPEC["screens"]:                                  # a second version names the first: its hash, date and criteria
    if x["key"] in PIN_V2:                                 # a third version (v_pil): the second's hash, date, criteria, field
        e1, e2 = x["earlier"]
        assert x["v"] == 3 and e1["v"] == 1 and e2["v"] == 2 and e1["sha"] == PIN_V1[x["key"]] and e2["sha"] == PIN_V2[x["key"]]
        assert e2["frozen"] == "2026-12-23" and e1["frozen"] == "2026-12-22" and x["frozen"] == "2026-12-31" and e2["change"]
        assert e2["criteria"] == x["criteria"] == [["ep", "+"], ["bp", "+"], ["c04q", "-"], ["p03", "-"]]   # criteria frozen
        _old = dict(x["sector"], ranges=[[6000, 6411, ""], [6710, 6726, ""]])          # version 2's field, health plans in
        assert ver.spec_hash(dict(x, v=2, sector=_old)) == e2["sha"] and ver.spec_hash(dict(x, v=1, criteria=e1["criteria"],
                                                                                            sector=_old)) == e1["sha"]
        assert [r[:2] for r in x["sector"]["ranges"]] == [[6000, 6323], [6325, 6411], [6710, 6726]] and x["live"]
        assert "Third version" in CRITJ["screens"][x["key"]]["labels"][2] and CRITJ["screens"][x["key"]]["frozen"] == x["frozen"]
    elif x["key"] in PIN_V1:
        e1 = x["earlier"][0]
        assert x["v"] == 2 and e1["v"] == 1 and e1["sha"] == PIN_V1[x["key"]] and e1["frozen"] == "2026-12-22"
        assert ver.spec_hash(dict(x, v=1, criteria=e1["criteria"])) == e1["sha"]       # the first version's hash still follows
        assert e1["criteria"] != x["criteria"] and x["frozen"] == "2026-12-23" and e1["change"]
        assert "Second version" in CRITJ["screens"][x["key"]]["labels"][2] and CRITJ["screens"][x["key"]]["frozen"] == x["frozen"]
    else:
        assert x["v"] == 1 and "earlier" not in x and len(CRITJ["screens"][x["key"]]["labels"]) == 2
assert ver.RULE == "ver-live-1.0.0" and ver.ENGINE == "ver-live-1.1.0" and ALLV[0].VERSION == ver.ENGINE
hoh = [x for x in SPEC["screens"] if x["key"] == "v_hoh"][0]                     # a stated exclusion as the sector rule
assert hoh["sector"]["mode"] == "exclude" and ALLV[4].RULES[0] == "sector"
for sic, why in ((6022, "Banks"), (6311, "Insurance"), (6321, "Insurance"), (6331, "Insurance"), (6399, "Insurance"),
                 (3711, "Car industry"), (3714, "Car industry"), (3011, "Car industry"), (3751, "Car industry"),
                 (5311, "Retail"), (5500, "Retail"), (5961, "Retail"), (4512, "Airlines"), (4522, "Airlines"),
                 (4812, "Telephone carriers"), (4813, "Telephone carriers"), (4911, "Electric and gas utilities"),
                 (4931, "Electric and gas utilities"), (4991, "Electric and gas utilities"),
                 # what stays in: health plans, insurance brokers, truck bodies and motor homes, restaurants, air
                 # couriers and airports, gas pipelines, water, cable, software, brokers and asset managers
                 (6324, None), (6411, None), (3713, None), (3716, None), (5812, None), (4513, None), (4581, None),
                 (4922, None), (4941, None), (4841, None), (7372, None), (6211, None), (6282, None)):
    assert ALLV[4].sector_fail(sic) == why, (sic, ALLV[4].sector_fail(sic), why)
assert " or electric and gas utilities" in CRITJ["screens"]["v_hoh"]["rules"][0]["plain"]
for fn, want in PIN_CODE.items():
    with open(os.path.join(ROOT, fn), "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == want, "%s changed: a frozen screen's code (see the pin's comment)" % fn
nosha = {k: v for k, v in SPEC["screens"][0].items() if k != "sha"}
assert ver.Screen(nosha).RECIPE_SHA == SPEC["screens"][0]["sha"]             # built by hand: no hash to compare
try:
    ver.Screen(nosha, need_sha=True)
    raise AssertionError("a spec of the file without its hash must not load")
except ValueError:
    pass
badfile = os.path.join(tempfile.mkdtemp(), "verified.json")
with open(badfile, "w") as f:                                                  # one bad spec: skipped and reported, the rest load
    json.dump({"screens": [dict(SPEC["screens"][0], live=True, criteria=SPEC["screens"][0]["criteria"][:-1]),
                           dict(SPEC["screens"][1], live=True)]}, f)
got = ver.load(badfile)
assert [g.KEY for g in got] == ["v_rob"] and len(ver.SKIPPED) == 1 and ver.SKIPPED[0].startswith("v_nyg")
ver.load()
assert ver.SKIPPED == []
live_keys = [x["key"] for x in SPEC["screens"] if x["live"]]
assert [m.KEY for m in run.SCREENS] == ["kan"] + live_keys + ["v_blo", "v_grb", "v_dav"] and SPEC["screens"][5]["live"]     # Pilecki: on (A22 item 5)
bad = dict(SPEC["screens"][0], criteria=SPEC["screens"][0]["criteria"][:-1])
try:
    ver.Screen(bad)
    raise AssertionError("changed criteria must not load under the frozen hash")
except ValueError:
    pass
txt = json.dumps(CRITJ) + json.dumps(SPEC)                 # nothing of the purchase study's per-investor figures
assert "apart" not in txt and "level" not in txt and "eq_rev" not in txt
for sic, want in ((3674, "Information technology"), (3559, "Information technology"), (7372, "Information technology"),
                  (6022, "Financials"), (6331, "Financials"), (6324, "Health care"), (2834, "Health care"), (1311, "Energy"),
                  (4911, "Utilities"), (5812, "Consumer discretionary"), (1531, "Consumer discretionary"),
                  (2080, "Consumer staples"), (4213, "Industrials"), (3561, "Industrials"), (6798, "Real estate"),
                  (4841, "Communication services"), (2821, "Materials"), (9995, None), (None, None), ("", None)):
    assert ver.broad_sector(sic) == want, (sic, ver.broad_sector(sic), want)
assert len({x[2] for x in ver.BROAD}) == 11
# measures on real filings (two samples hold the full tag list)
A = {}
for nm in ("lrcx", "aapl26", "intc", "ma", "ko"):
    A[nm] = ver.account_measures(CompanyData(facts_as_of(FACTS[CIK[nm]] if nm in CIK else json.load(gzip.open(
        os.path.join(SAMPLES, "%s_companyfacts_subset.json.gz" % nm), "rt")), "2026-12-09")), "2026-12-09")
lr = A["lrcx"]
assert 0.3 < lr["roc"] < 5 and 0.1 < lr["fcfm"] < 0.4 and lr["c04q"] < 1 and lr["nd"] < 0 and lr["b01"] < 0, lr
assert lr["s01"] == 0 and 0 < lr["s02"] < 0.1 and 0 < lr["gr3"] < 0.3 and lr["dopm"] is not None and lr["equity"] > 1e10, lr
assert A["intc"]["s01"] >= 1 and A["intc"]["fcf_t"] < 0 and A["intc"]["c04q"] > 1, A["intc"]
assert A["ma"]["fcfm"] > 0.4 and A["ma"]["c04q"] < 1 and A["ko"]["b01"] > 1, (A["ma"], A["ko"])
# ver-live-1.1.0: sales growth of the last fiscal year and the operating margin of the last 12 months
assert abs(lr["opm"] - lr["op_t"] / lr["rev_t"]) < 1e-12 and 0.2 < lr["opm"] < 0.5 and 0.5 < A["ma"]["opm"] < 0.7, (lr["opm"], A["ma"]["opm"])
assert A["intc"]["opm"] < 0 and -0.2 < A["intc"]["sg"] < 0.2 and 0 < lr["sg"] < 0.6 and lr["sg"] != lr["gr3"], (A["intc"], lr["sg"])
cd1 = CompanyData(facts_as_of(FACTS[CIK["ma"]], "2026-12-09"))
cd2 = CompanyData(facts_as_of(FACTS[CIK["ko"]], "2026-12-09"))
m1, m2, m1b = ver.account_measures(cd1, "2026-12-09"), ver.account_measures(cd2, "2026-12-09"), ver.account_measures(cd1, "2026-12-09")
assert m1 == m1b and m1 is not m1b and m1["fcfm"] != m2["fcfm"]                       # the kept result is per company
old = ver.account_measures(CompanyData(facts_as_of(FACTS[CIK["ma"]], "2021-03-01")), "2021-03-01")
assert old["fy"] == 2020 and old["gr3"] != m1["gr3"]                                  # point in time
st_ = ver.account_measures(CompanyData(facts_as_of(FACTS[CIK["ma"]], "2021-03-01")), "2026-12-09")
assert st_["stale"] and all(st_[k] is None for k in ver.ACCOUNT_KEYS)                 # old accounts: nothing measured
nd_ = ver.account_measures(run.base.NoData(), "2026-12-09")
assert all(nd_[k] is None for k in ver.ACCOUNT_KEYS) and nd_["fy"] is None
print("says-and-does: frozen criteria match their hashes and their page texts, eleven sectors, measures on real "
      "filings (Lam Research return on capital %.0f%%, cash margin %.0f%%), point in time: OK" % (100 * lr["roc"], 100 * lr["fcfm"]))


def vrow(i, sic, fcf, sh, dd, mc, **kw):
    m = {"fy": 2025, "fy_end": "2025-12-31", "stale": False, "notes": []}
    m.update({k: None for k in ver.ACCOUNT_KEYS})
    m.update(fcf_t=fcf, c04q=sh)
    m.update(kw)
    return {"cik": str(5000 + i), "tk": "V%d" % i, "nm": "Ver %d" % i, "sic": sic, "mc": mc, "px": 40.0, "dd": dd, "m": m}


TS = ver.Screen({"key": "t_one", "criteria": [["fcfy", "+"], ["c04q", "-"], ["p03", "-"], ["size", "+"]],
                 "sector": {"mode": "focus", "label": "technology and energy",
                            "ranges": [[3600, 3699, "Hardware"], [7370, 7379, "Software"], [1300, 1399, "Oil and gas"]]}})
assert TS.RULES == ["sector", "fcfy", "c04q", "p03", "size"] and TS.PORTFOLIO_N == 20 and TS.N_ELIGIBLE == 3000
# 40 technology companies: i-th has cash yield i%, share count falling with i, price further from the high with i, size rising
vr = [vrow(i, 7372, 1e8 * i * (1 + i), 1.2 - 0.01 * i, -0.01 * i, 1e10 * (1 + i)) for i in range(40)]
# 20 energy companies with far higher cash yields: places are taken inside the sector, so they do not push technology down
vr += [vrow(100 + i, 1311, 5e9 * (1 + i) * (1 + i / 20.0), 1.2 - 0.01 * i, -0.01 * i, 1e10 * (1 + i)) for i in range(20)]
vr += [vrow(200 + i, 4911, 1e9, 0.9, -0.3, 2e10) for i in range(5)]          # utilities: too few to rank, and outside the focus
vr.append(vrow(300, 6022, 9e9, 0.5, -0.9, 9e11))                             # a bank: outside the focus
vr.append(vrow(301, None, 9e9, 0.5, -0.9, 9e11))                             # unknown industry: outside the stock set
vr[39]["m"]["c04q"] = None                                                   # the best technology company loses a figure
vr[38]["dd"] = None
vctx = {}
vmed = TS.screen(vr, vctx)
vb = {r["tk"]: r for r in vr}
assert vb["V301"]["house"] and not vb["V301"]["pass"] and vb["V300"]["fails"][0] == "sector" and vb["V300"]["ex"] == "Outside technology and energy"
assert vb["V39"]["fails"] == ["c04q"] and vb["V39"]["q"] is None and vb["V38"]["fails"] == ["p03"]     # a missing figure fails
assert vb["V37"]["pass"] and vb["V37"]["rank"] == 1 or vb["V37"]["pass"], vb["V37"]["fails"]
assert abs(vb["V100"]["place"]["fcfy"] - 0.0) < 1e-9 and abs(vb["V119"]["place"]["fcfy"] - 1.0) < 1e-9   # ranked inside energy
assert vb["V5"]["fails"] == ["fcfy", "c04q", "p03", "size"] and not vb["V5"]["pass"]                 # the wrong side on all
assert vb["V200"]["place"] == {} and vb["V200"]["fails"] == ["sector", "fcfy", "c04q", "p03", "size"]   # five utilities: no place
vps = sorted((r for r in vr if r["pass"]), key=lambda r: r["rank"])
assert [r["rank"] for r in vps] == list(range(1, len(vps) + 1)) and all(a["q"] >= b["q"] for a, b in zip(vps, vps[1:]))
assert all(0.5 < r["q"] <= 1.0 for r in vps) and {r["bsec"] for r in vps} == {"Information technology", "Energy"}
want_q = 0.5 + sum(d * (vb["V30"]["place"][c] - 0.5) for c, d in TS.crit) / 4.0
assert abs(vb["V30"]["q"] - want_q) < 1e-12 and vb["V30"]["pass"]
assert vctx["diag"]["sectors"] == {"Energy": 20, "Financials": 1, "Information technology": 40, "Utilities": 5}
assert vctx["diag"]["no_place"]["fcfy"] == 6 and vctx["diag"]["portfolio"] == min(20, len(vps)) and sum(vctx["diag"]["pass_by_sector"].values()) == len(vps)
vrowp = run.company_row(vb["V30"], TS, dict(vctx, med=vmed))
assert vrowp["f"] == "11111" and len(vrowp["v"]) == 5 == len(vrowp["d"]) and vrowp["v"][0] == "Software and IT services"
assert "(" in vrowp["v"][1] and "higher than" in vrowp["d"][1] and "He looks for a high figure" in vrowp["d"][1], vrowp
assert "He looks for a low figure" in vrowp["d"][2] and vrowp["v"][2].startswith("\u2212") and isinstance(vrowp["fcfy"], float)
vbad = run.company_row(vb["V39"], TS, vctx)
assert vbad["v"][2] == "n/a" and "cannot be measured" in vbad["d"][2] and vbad["q"] is None
assert "too few" in run.company_row(vb["V200"], TS, vctx)["d"][1]
EX = ver.Screen({"key": "t_two", "criteria": [["size", "+"], ["fcfy", "+"], ["p03", "-"]],
                 "sector": {"mode": "exclude", "label": "energy", "ranges": [[1300, 1399, "Oil and gas"]]}})
EX.screen(vr, {})
assert vb["V119"]["fails"][0] == "sector" and vb["V119"]["ex"] == "Oil and gas" and vb["V30"]["f"]["sector"]
NS = ver.Screen({"key": "t_three", "criteria": [["size", "+"], ["fcfy", "+"], ["p03", "-"]]})
NS.screen(vr, {})
assert "sector" not in NS.RULES and vb["V119"]["pass"] and vb["V300"]["place"] == {}        # one bank: no place, no pass
SM = ver.Screen({"key": "t_four", "criteria": [["size", "-"], ["opm", "+"], ["sg", "+"]]})   # the low side of size; the two new figures
for i, r in enumerate(vr[:40]):
    r["m"]["opm"], r["m"]["sg"] = 0.01 * i, 0.4 - 0.01 * i
SM.screen(vr, {})
assert vb["V5"]["f"] == {"size": True, "opm": False, "sg": True} and vb["V30"]["f"] == {"size": False, "opm": True, "sg": False}
assert not any(r["pass"] for r in vr[:40]) and vb["V119"]["fails"] == ["size", "opm", "sg"]   # energy: no figure, no place
print("says-and-does screen on planted rows: places inside the sector, the stated side of the middle, a missing "
      "figure fails, focus and exclusion rules, match score and rank (%d pass): OK" % len(vps))

# the engine with a says-and-does screen beside the frozen one: picks, the first 20 as the paper portfolio, the record
_ms, _pn, _sc = ver.MIN_SECTOR, ver.Screen.PORTFOLIO_N, list(run.SCREENS)
ver.MIN_SECTOR = 3
ES = ver.Screen({"key": "v_test", "criteria": [["fcfm", "+"], ["size", "+"], ["c04q", "-"]]})
ES.PORTFOLIO_N = ES.TOP_N = 2
run.SCREENS = [kan, ES]
_pf = panel_for


def panel_dd(d):
    pan = _pf(d)
    for c in pan["companies"].values():
        c["sic"], c["dd"] = "7372", -0.20                  # one sector, so that places exist
    return pan


PN.load = panel_dd
o2 = run.picks(today="2027-01-05")
assert list(o2) == ["kan", "v_test"] and o2["kan"]["n_pass"] == out2["n_pass"]            # the frozen screen is untouched
ov = o2["v_test"]
vt = {c["t"]: c for c in ov["companies"]}
assert ov["rules"] == ["fcfm", "size", "c04q"] and ov["top_n"] == 2 and ov["n_eligible"] == len(CIK) and ov["diag"]["portfolio"] == 2
assert ov["n_pass"] >= 3 and sum(1 for c in ov["companies"] if c["rank"]) == ov["n_pass"], ov["n_pass"]
vq = ov["replay"]["quarters"]
assert all(x["n"] == 2 for x in vq) and vq[-1]["from"] == "2026-12-31" and vq[-1]["live"]   # the first 2 are held
lst = ov["replay"]["lists"]["2026-12-31"]["picks"]
assert len(lst) > 2 and [x["rank"] for x in lst] == list(range(1, len(lst) + 1))            # the whole list is sealed
rdv = os.path.join(tmp, "rec_v")
recv = run.record(o2, "pw-one", rdv)
assert recv["v_test"]["formations"] == [{"scan": "2026-12-31", "sealed": "2027-01-05", "n": len(lst)}] and recv["kan"]["formations"]
with open(os.path.join(rdv, "ledger.bin"), "rb") as f:
    ledv = Sealer("pw-one", os.path.join(run.DATA, "site_salt.json")).open(f.read())
assert ledv["screens"]["v_test"]["formations"][0]["held"] == 2 and "held" not in ledv["screens"]["kan"]["formations"][0]
o3 = json.loads(json.dumps(o2))                            # a later scan: the changes are those of the held part only
o3["v_test"]["scan"] = "2027-01-15"
for c in o3["v_test"]["companies"]:
    if c["rank"] == 1:
        c["rank"] = None                                   # the first drops out, so the third moves into the two held
    elif c["rank"]:
        c["rank"] -= 1
ch = run.record(o3, "pw-one", rdv)["v_test"]["changes"]
assert len(ch["new"]) == 1 and len(ch["dropped"]) == 1, ch
# the rules of a screen change (a second version under the same key): the earlier record stays apart in the ledger
o4 = json.loads(json.dumps(o3))
o4["v_test"]["recipe"], o4["v_test"]["recipe_sha"] = "says_and_does_v_test_v2", "f" * 64
r4 = run.record(o4, "pw-one", rdv)["v_test"]                  # the same scan day: still a new snapshot, no comparison
assert r4["changes"] is None and r4["formations"] == [] and [x["scan"] for x in r4["snapshots"]] == ["2027-01-15"], r4
assert r4["earlier"] == [{"recipe": "says_and_does_v_test_v1", "until": o4["v_test"]["asof"], "snapshots": 2, "formations": 1}], r4["earlier"]
with open(os.path.join(rdv, "ledger.bin"), "rb") as f:
    led5 = Sealer("pw-one", os.path.join(run.DATA, "site_salt.json")).open(f.read())
L5 = led5["screens"]["v_test"]
assert L5["recipe"] == "says_and_does_v_test_v2" and len(L5["snapshots"]) == 3 and L5["snapshots"][-1]["recipe_sha"] == "f" * 64
assert len(L5["formations"]) == 1 and L5["formations"][0]["recipe_sha"] == o2["v_test"]["recipe_sha"]      # kept, under its own rules
assert "earlier" not in led5["screens"]["kan"] and run.record(o4, "pw-one", rdv)["v_test"]["earlier"] == r4["earlier"]   # once only
o5 = json.loads(json.dumps(o4))
o5["v_test"]["scan"] = "2027-01-20"
for c in o5["v_test"]["companies"]:
    if c["rank"] == 1:
        c["rank"] = None
    elif c["rank"]:
        c["rank"] -= 1
r5 = run.record(o5, "pw-one", rdv)["v_test"]
assert r5["changes"]["since"] == "2027-01-15" and len(r5["snapshots"]) == 2 and len(r5["earlier"]) == 1, r5
# the list of 2026-12-31 was sealed under the first rules: it is live record for them, not for the second rules
assert run._quarters(o2["v_test"], recv["v_test"])[-1]["live"] and not run._quarters(o4["v_test"], r4)[-1]["live"]
assert run._quarters(o4["v_test"], None) == o4["v_test"]["replay"]["quarters"]            # no ledger: as the replay says
o6 = json.loads(json.dumps(o5))                            # a second change: each earlier entry counts its own rules only
o6["v_test"]["recipe"], o6["v_test"]["recipe_sha"], o6["v_test"]["scan"] = "says_and_does_v_test_v3", "e" * 64, "2027-01-25"
r6 = run.record(o6, "pw-one", rdv)["v_test"]
assert [(e["recipe"][-2:], e["snapshots"], e["formations"]) for e in r6["earlier"]] == [("v1", 2, 1), ("v2", 2, 0)], r6["earlier"]
assert len(r6["snapshots"]) == 1 and r6["changes"] is None
run.write_json(os.path.join(run.OUT, "record.json"), {"v_test": r6})          # the status text names the replaced rules
st6 = run.status().split("## v_test")[1]
assert "earlier rules says_and_does_v_test_v1, replaced" in st6 and "earlier rules says_and_does_v_test_v2, replaced" in st6, st6[-400:]
assert "(live record)" not in st6 and "snapshots 1" in st6          # the list sealed under the first rules is not theirs
os.remove(os.path.join(run.OUT, "record.json"))
# the path of 2026-12-23: a ledger written before screens-1.2.1 (snapshots without a recipe hash), then a change of
# the rules on the same scan day
rd3 = os.path.join(tmp, "rec_legacy")
os.makedirs(rd3)
leg = {"v": 3, "screens": {"v_test": {"recipe": "says_and_does_v_test_v1", "recipe_sha": "a" * 64, "formations": [], "snapshots": [
    {"scan": "2027-01-14", "written": "2027-01-14", "engine": "ver-live-1.0.0", "y10": 0.04, "picks": [{"c": "1", "t": "AAA", "px": 9.0, "rank": 1}]},
    {"scan": "2027-01-15", "written": "2027-01-15", "engine": "ver-live-1.0.0", "y10": 0.04, "picks": [{"c": "2", "t": "BBB", "px": 9.0, "rank": 1}]}]}}}
with open(os.path.join(rd3, "ledger.bin"), "wb") as f:
    f.write(Sealer("pw-one", os.path.join(run.DATA, "site_salt.json")).seal(leg))
o7 = {"v_test": json.loads(json.dumps(o4["v_test"]))}       # the second rules, scan 2027-01-15
r7 = run.record(o7, "pw-one", rd3)["v_test"]
assert r7["changes"] is None and [x["scan"] for x in r7["snapshots"]] == ["2027-01-15"], r7
assert [x["scan"] for x in r7["formations"]] == ["2026-12-31"]     # no list of that day was sealed before: the new rules form it
assert r7["earlier"] == [{"recipe": "says_and_does_v_test_v1", "until": o7["v_test"]["asof"], "snapshots": 2, "formations": 0}], r7["earlier"]
with open(os.path.join(rd3, "ledger.bin"), "rb") as f:
    led7 = Sealer("pw-one", os.path.join(run.DATA, "site_salt.json")).open(f.read())["screens"]["v_test"]
assert led7["snapshots"][:2] == leg["screens"]["v_test"]["snapshots"] and len(led7["snapshots"]) == 3      # the old ones untouched
assert led7["earlier"][0]["recipe_sha"] == "a" * 64 and led7["snapshots"][2]["recipe_sha"] == "f" * 64
assert led7["formations"][0]["recipe_sha"] == "f" * 64 and run._quarters(o7["v_test"], r7)[-1]["live"]
r8 = run.record(o7, "pw-one", rd3)["v_test"]                 # a second run the same day changes nothing
assert r8 == r7
os.environ["SCREENS_COUNTS_ONLY"] = "1"
assert "SPY" not in run.status() and "picks of" in run.status()
del os.environ["SCREENS_COUNTS_ONLY"]
assert "SPY" in run.status()
assert A["ma"]["roc"] is None and A["lrcx"]["roc"] is not None      # no net plant figure in the old sample: not measured
r0 = run.base_rows({"1": {"tk": "A", "nm": "A", "sic": "7372", "sym": "A", "px": 100.0, "mc": 1e10, "adv": 5e7, "dd": -0.20},
                    "2": {"tk": "B", "nm": "B", "sic": "7372", "sym": "B", "px": 100.0, "mc": 1e10, "adv": 5e7, "dd": -0.05}},
                   {"A": 110.0, "B": 120.0})
assert abs(r0[0]["dd"] - 0.0) < 1e-12 and abs(r0[1]["dd"] - (0.8 * 1.1 - 1)) < 1e-12       # a later close moves the fall too
stv = run.status()
assert "## v_test" in stv and "sectors: " in stv and "portfolio: 2" in stv and "; with every figure " in stv and not any(t in stv for t in ("MSFT", "Mastercard", "VEEV"))
CR = json.load(open(os.path.join(run.DATA, "criteria.json"), encoding="utf-8"))
ver.MIN_SECTOR, ver.Screen.PORTFOLIO_N, run.SCREENS, PN.load = _ms, _pn, _sc, _pf
print("engine with a says-and-does screen: picks, the first two held in the replay, the whole list sealed, the frozen "
      "screen unchanged, status without names: OK")

# ---------------------------------------------------------------------------------- 4c. reading round 3 (A22, 2026-12-30)
# (a) the desk system's pin holds: screens/ver.py is the engine ver-live-1.1.0 with its eighteen forms, byte for byte the
# file registered under "uses" in desks/registry.json (SYSTEM_REGISTRATION_v1 20.1, 20.9); the new forms are in verx.py
from desks import figures as DF                                                   # noqa: E402
DF.check_engine()                                                                 # raises on a changed engine
_REG = json.load(open(os.path.join(ROOT, "desks", "registry.json"), encoding="utf-8"))
_uses = {e["uses"]["screens/ver.py"] for e in _REG["entries"] if (e.get("uses") or {}).get("screens/ver.py")}
with open(os.path.join(ROOT, "screens", "ver.py"), "rb") as f:
    _vsha = hashlib.sha256(f.read()).hexdigest()
assert len(_uses) == 1 and _vsha in _uses and _vsha == PIN_CODE["screens/ver.py"], "screens/ver.py is not the registered file"
assert ver.ENGINE == "ver-live-1.1.0" and len(ver.MEAS) == 18 and not {"roe", "lev", "sp"} & set(ver.MEAS)
assert verx.ENGINE == "verx-live-1.0.0" and set(verx.MEAS) == set(ver.MEAS) | {"roe", "lev", "sp"}
assert all(verx.MEAS[k] == ver.MEAS[k] for k in ver.MEAS) and verx.ACCOUNT_KEYS[:len(ver.ACCOUNT_KEYS)] == ver.ACCOUNT_KEYS
assert [g.KEY for g in ver.load()] == live_keys and ver.SKIPPED == []                  # ver never reads the new specs
# (b) one rule for every says-and-does screen: verx.Screen runs ver.Screen's own code objects (only names differ)
for _n in ("__init__", "measures", "screen", "cells", "sentences"):
    assert getattr(verx.Screen, _n).__code__ is getattr(ver.Screen, _n).__code__, _n
for _n in ("exclusion", "sector_fail", "fields"):
    assert getattr(verx.Screen, _n) is getattr(ver.Screen, _n), _n
assert verx.fmt.__code__ is ver.fmt.__code__ and verx.load.__code__ is ver.load.__code__ and verx.value_of is not ver.value_of
for sp_ in SPEC["screens"]:                                      # a screen of ver's forms: same hash through both classes
    assert verx.Screen(sp_, need_sha=True).RECIPE_SHA == ver.Screen(sp_, need_sha=True).RECIPE_SHA == sp_["sha"]
# (c) old against new: the figures of ver (18 account keys, 18 measures) on every real sample at four dates, through
# ver and through verx, are those the code of 1.1.0 gave before this build (digest taken at commit 13b48f18); the lists
# of the six earlier screens through ver.Screen are as before; and through verx.Screen the lists and every cell and
# sentence are the same as through ver.Screen
OLD_KEYS = ("op_t", "ni_t", "fcf_t", "rev_t", "equity", "nd", "roc", "fcfm", "gr3", "g02", "dopm", "s01", "s02",
            "c01", "c04q", "b01", "sg", "opm")
OLD_MEAS = ("ey", "fcfy", "ep", "bp", "roc", "fcfm", "gr3", "sg", "opm", "g02", "dopm", "s01", "s02", "c01", "c04q",
            "b01", "p03", "size")
PIN_EQUIV = ("27867a79ed8da670d09cf59ca544a3ad226fb5429f087114ca0041284bdd91d4",       # figures
             "a8517d7bfbef49d5bb0a6ee668d42daa3d18894b00408c8d91160f8ff0e94a6a")       # lists of the six earlier screens
_names = sorted(f.split("_companyfacts")[0] for f in os.listdir(SAMPLES) if f.endswith("_companyfacts_subset.json.gz"))
_subs = {nm: json.load(gzip.open(os.path.join(SAMPLES, nm + "_companyfacts_subset.json.gz"), "rt")) for nm in _names}
erows, xrows, efigs, xfigs = [], [], [], []
for d in ("2021-03-01", "2023-06-30", "2025-03-31", "2026-12-09"):
    for i, nm in enumerate(_names):
        cdx = CompanyData(facts_as_of(_subs[nm], d))
        m, mx = ver.account_measures(cdx, d), verx.account_measures(cdx, d)
        mc = 1e9 * (3 + (int(hashlib.sha256(nm.encode()).hexdigest()[:6], 16) % 400))
        r = {"cik": "%s|%s" % (d, nm), "sic": 7372, "mc": mc, "dd": -0.003 * i, "m": m}
        rx = dict(r, m=mx)
        efigs.append([r["cik"], [m.get(k) for k in OLD_KEYS], [ver.value_of(c, r) for c in OLD_MEAS], m["notes"]])
        xfigs.append([r["cik"], [mx.get(k) for k in OLD_KEYS], [verx.value_of(c, rx) for c in OLD_MEAS], mx["notes"]])
        erows.append(r)
        xrows.append(rx)
escs = [ver.Screen(x, need_sha=True) for x in SPEC["screens"]]
xscs = [verx.Screen(x, need_sha=True) for x in SPEC["screens"]]
_ms = ver.MIN_SECTOR
ver.MIN_SECTOR = 3                                               # verx reads ver's constants at the time of the call
elists, xlists = [], []
for sc, sx in zip(escs, xscs):
    for S_, src, dst in ((sc, erows, elists), (sx, xrows, xlists)):
        rr = [dict(r) for r in src]
        S_.screen(rr, {})
        dst.append([S_.KEY, S_.RECIPE_SHA, [[r["cik"], r["pass"], r["rank"], r["fails"], None if r["q"] is None else round(r["q"], 12)]
                                            for r in rr], [S_.cells(r, {}) + S_.sentences(r, {}) for r in rr]])
ver.MIN_SECTOR = _ms
assert len(erows) == 152 and len(elists) == 6 and sum(1 for l in elists for x in l[2] if x[1]) > 0
assert hashlib.sha256(json.dumps(efigs, sort_keys=True, default=repr).encode()).hexdigest() == PIN_EQUIV[0], "an existing figure changed"
# 2026-12-31: v_pil version 3 changes only its hash here (every test row is SIC 7372, outside its field in versions 2
# and 3): with version 2's hash in its place the digest of the six lists is the one pinned on 2026-12-30
_el = [[l[0], PIN_V2.get(l[0], l[1]), l[2]] for l in elists]
assert hashlib.sha256(json.dumps(_el, sort_keys=True).encode()).hexdigest() == PIN_EQUIV[1], "an existing list changed"
assert xfigs == efigs and xlists == elists, "verx.Screen differs from ver.Screen on a screen of ver's forms"
# (d) the three new forms on real filings: roe = net income (12 months) / equity, lev = net debt / total assets,
# sp = sales (12 months) / (market value + net debt); total assets as filed at the latest balance sheet
n_roe = n_lev = n_sp = 0
for r in xrows:
    m = r["m"]
    if m["ni_t"] is not None and m["equity"] is not None and m["equity"] > 0:
        assert abs(m["roe"] - m["ni_t"] / m["equity"]) < 1e-12
        n_roe += 1
    else:
        assert m["roe"] is None, r["cik"]
    if m["nd"] is not None and m["assets"] is not None and m["assets"] > 0:
        assert abs(m["lev"] - m["nd"] / m["assets"]) < 1e-12, r["cik"]
        n_lev += 1
    else:
        assert m["lev"] is None, r["cik"]
    sp_ = verx.value_of("sp", r)
    if m["rev_t"] is not None and m["nd"] is not None and r["mc"] + m["nd"] > 0:
        assert abs(sp_ - m["rev_t"] / (r["mc"] + m["nd"])) < 1e-12
        n_sp += 1
    else:
        assert sp_ is None
    if m["stale"] or m["fy"] is None:
        assert m["assets"] is None and m["roe"] is None and m["lev"] is None
assert n_roe >= 60 and n_lev >= 60 and n_sp >= 60, (n_roe, n_lev, n_sp)
_cdl = CompanyData(facts_as_of(FACTS[CIK["lrcx"]], "2026-12-09"))
xl = verx.account_measures(_cdl, "2026-12-09")
assert xl["assets"] == _cdl.bs_at("assets", _cdl.latest_bs_date()).val and xl["assets"] > xl["equity"] > 0
assert 0.2 < xl["roe"] < 1.0 and -0.5 < xl["lev"] < 0, (xl["roe"], xl["lev"])
assert all(verx.account_measures(run.base.NoData(), "2026-12-09")[k] is None for k in verx.ACCOUNT_KEYS)


# (e) every missing-value rule of section 10a, and the edges, on a stand-in company (the accounts side alone)
class _P:
    def __init__(self, v):
        self.val = v


class FakeCD:
    share_ratios = {}

    def __init__(self, ttm_, bs):
        self.t, self.b = ttm_, bs

    def ttm(self, c):
        return _P(self.t[c]) if self.t.get(c) is not None else None

    def bs_at(self, c, at):
        return _P(self.b[c]) if self.b.get(c) is not None else None

    def latest_bs_date(self):
        return "2026-09-30" if self.b else None

    def get(self, c, y):
        return None


_km, _ko = ver.kan.measures, ver.kan._opm
ver.kan.measures = lambda cd, asof: {"fy": 2025, "fy_end": "2025-12-31", "stale": False, "notes": [], "loss": 0,
                                     "g_eps": None, "capex": None}
ver.kan._opm = lambda cd, y: (None, None)


def fm(ttm_=None, **bs):
    t_ = {"revenue": 1000.0, "operating_income": 200.0, "net_income": 100.0}
    t_.update(ttm_ or {})
    b = {"equity": 500.0, "assets": 2000.0, "cash": 100.0, "debt_combined": 400.0}
    b.update(bs)
    return verx.account_measures(FakeCD({k: v for k, v in t_.items() if v is not None},
                                        {k: v for k, v in b.items() if v is not None}), "2026-12-09")


spr = lambda m, mc: verx.value_of("sp", {"m": m, "mc": mc})                                                    # noqa: E731
eyr = lambda m, mc: verx.value_of("ey", {"m": m, "mc": mc})                                                    # noqa: E731
f0 = fm()
assert f0["nd"] == 300.0 and f0["assets"] == 2000.0 and abs(f0["roe"] - 0.2) < 1e-12 and abs(f0["lev"] - 0.15) < 1e-12
assert fm(equity=0.0)["roe"] is None and fm(equity=-50.0)["roe"] is None and fm(equity=None)["roe"] is None   # equity <= 0
assert fm({"net_income": None})["roe"] is None and abs(fm({"net_income": -40.0})["roe"] + 0.08) < 1e-12        # a loss counts
assert fm(assets=None)["lev"] is None and fm(assets=0.0)["lev"] is None and fm(assets=-5.0)["lev"] is None     # no assets
assert fm(cash=None, debt_combined=None)["lev"] is None and fm(cash=None, debt_combined=None)["nd"] is None    # no net debt
assert abs(fm(cash=900.0)["lev"] + 0.25) < 1e-12                                                               # net cash: below 0
assert abs(fm(debt_combined=None)["lev"] + 0.05) < 1e-12 and "no debt found" in fm(debt_combined=None)["notes"][0]  # as in ey
assert fm(assets=None)["roe"] == 0.2 and fm(equity=None)["lev"] == 0.15                                        # each on its own
assert abs(fm({"net_income": -600.0})["roe"] + 1.2) < 1e-12                       # a loss larger than equity: -1.2, not missing


class DatedCD(FakeCD):
    """balance sheets at two dates: the latest (2026-09-30) and an older one (2026-06-30) that has total assets"""

    def __init__(self, ttm_, latest, older):
        FakeCD.__init__(self, ttm_, latest)
        self.old = older

    def bs_at(self, c, at):
        src = self.b if at == "2026-09-30" else self.old if at == "2026-06-30" else {}
        return _P(src[c]) if src.get(c) is not None else None

    def latest_bs_date(self):
        return "2026-09-30"

    def latest_instant(self, c):
        for at in ("2026-09-30", "2026-06-30"):
            p_ = self.bs_at(c, at)
            if p_ is not None and p_.val:
                return p_
        return None


_tt = {"revenue": 1000.0, "operating_income": 200.0, "net_income": 100.0}
_old = {"equity": 450.0, "assets": 1900.0, "cash": 50.0, "debt_combined": 300.0}
for _a in (None, 0.0):                    # total assets missing / zero at the latest balance sheet: lev missing,
    _lat = {k: v for k, v in {"equity": 500.0, "assets": _a, "cash": 100.0, "debt_combined": 400.0}.items() if v is not None}
    _dm = verx.account_measures(DatedCD(_tt, _lat, _old), "2026-12-09")      # although the older one has a figure
    assert _dm["lev"] is None and _dm["assets"] == _a and _dm["nd"] == 300.0 and abs(_dm["roe"] - 0.2) < 1e-12, _dm
_dm = verx.account_measures(DatedCD(_tt, {"equity": 500.0, "assets": 2000.0, "cash": 100.0, "debt_combined": 400.0}, _old), "2026-12-09")
assert _dm["assets"] == 2000.0 and abs(_dm["lev"] - 0.15) < 1e-12
assert abs(spr(f0, 700.0) - 1.0) < 1e-12 and abs(spr(fm(cash=500.0), 1100.0) - 1.0) < 1e-12
assert spr(fm(cash=1000.0), 600.0) is None and spr(fm(cash=1000.0), 500.0) is None                              # sum <= 0
assert abs(spr(fm(cash=1000.0), 600.5) - 2000.0) < 1e-6                                                     # just above 0
assert spr(fm({"revenue": None}), 700.0) is None and spr(fm(cash=None, debt_combined=None), 700.0) is None
assert spr(f0, None) is None and spr(f0, 0) is None
assert spr(fm({"revenue": 0.0}), 700.0) == 0.0 and abs(spr(fm({"revenue": -70.0}), 700.0) + 0.07) < 1e-12        # 0, negative
# ey (old engine): a sum of market value and net debt of exactly zero is missing, just above it is not
assert eyr(fm(cash=1000.0), 600.0) is None and eyr(fm(cash=1000.0), 600.0 + 1e-6) is not None
assert verx.value_of("roe", {"m": f0, "mc": 1.0}) == f0["roe"] and verx.value_of("lev", {"m": f0, "mc": 1.0}) == f0["lev"]
ver.kan.measures, ver.kan._opm = _km, _ko
# units a user sees: roe and lev in per cent, sp as a multiple, the sign of a negative figure kept
assert all(verx.fmt(c, None) == "n/a" for c in ("roe", "lev", "sp"))
assert verx.fmt("sp", 1.5) == "1.50x" and verx.fmt("sp", -0.07) == "\u22120.07x" and verx.fmt("roe", 0.2) == "20.0%"
assert verx.fmt("roe", -0.08) == "\u22128.0%" and verx.fmt("lev", -0.25) == "\u221225.0%" and verx.fmt("lev", 0.15) == "15.0%"
assert verx.fmt("ey", 0.05) == ver.fmt("ey", 0.05) and verx.fmt("c04q", 0.97) == ver.fmt("c04q", 0.97)

# (f) the two new screens: criteria, sides and classes as registered (A22 item 3), version 1 of 2026-12-30, no
# sector rule, live, after the six earlier ones; one page text per rule, in order; the texts as briefed (pinned)
REG = {"v_blo": ("Chris Bloomstran", "Semper Augustus",
                 [("ep", "+", "B"), ("bp", "+", "B"), ("sp", "+", "B"), ("roe", "+", "B"), ("lev", "-", "B"), ("c04q", "-", "B")]),
       "v_grb": ("Joel Greenblatt", "Gotham",
                 [("ey", "+", "A"), ("fcfy", "+", "B"), ("ep", "+", "B"), ("roe", "+", "A"), ("roc", "+", "A"),
                  ("lev", "-", "A"), ("c04q", "-", "A")])}
XS = {}
for k, (inv, firm, crit) in REG.items():
    x = [s for s in SPECX["screens"] if s["key"] == k][0]
    assert (x["investor"], x["firm"], x["v"], x["frozen"], x["live"], x["sector"]) == (inv, firm, 1, "2026-12-30", True, None)
    assert x["criteria"] == [[m, d] for m, d, _c in crit] and x["class"] == {m: c for m, _d, c in crit}, k
    assert x["sha"] == ver.spec_hash(x) and "earlier" not in x
    XS[k] = sc = verx.Screen(x, need_sha=True)
    assert sc.RULES == [m for m, _d, _c in crit] and sc.VERSION == "verx-live-1.0.0" and sc.FIRST_FORMATION == "2026-12-31"
    e = CRITJ["screens"][k]
    assert [r["id"] for r in e["rules"]] == sc.RULES and e["frozen"] == "2026-12-30" and "30 December 2026" in e["labels"][1]
    assert e["first_formation"] == "2026-12-31" and "pending" not in e and len(e["labels"]) == 2 and e["sub"] == "says and does"
    for r in e["rules"]:
        assert r["src"] == {"A": "He said it by 2016; his purchases from 2018 on show it",
                            "B": "He says it; his purchases of 2010-2025 show it"}[x["class"][r["id"]]], (k, r["id"])
    try:
        ver.Screen(x)
        raise AssertionError("ver.Screen must not take a measure it has no form for")
    except ValueError:
        pass
# reading round 4 (A23 item 2): v_dav, version 1 of 2027-01-01, the same way (criteria, sides and classes as registered)
REG_DAV = ("Chris Davis", "Davis Advisors", [("ep", "+", "B"), ("roe", "+", "B"), ("gr3", "+", "B"), ("c04q", "-", "B"),
                                             ("p03", "-", "B")])
x = [s for s in SPECX["screens"] if s["key"] == "v_dav"][0]
assert (x["investor"], x["firm"], x["v"], x["frozen"], x["live"], x["sector"]) == REG_DAV[:2] + (1, "2027-01-01", True, None)
assert x["criteria"] == [[m, d] for m, d, _c in REG_DAV[2]] and x["class"] == {m: c for m, _d, c in REG_DAV[2]}
assert x["sha"] == ver.spec_hash(x) and "earlier" not in x and SPECX["frozen"] == "2027-01-01"
XS["v_dav"] = sc = verx.Screen(x, need_sha=True)
assert sc.RULES == ["ep", "roe", "gr3", "c04q", "p03"] and sc.VERSION == "verx-live-1.0.0" and sc.FIRST_FORMATION == "2026-12-31"
e = CRITJ["screens"]["v_dav"]
assert [r["id"] for r in e["rules"]] == sc.RULES and e["frozen"] == "2027-01-01" and "1 January 2027" in e["labels"][1]
assert e["first_formation"] == "2026-12-31" and "pending" not in e and len(e["labels"]) == 2 and e["sub"] == "says and does"
assert all(r["src"] == "He says it; his purchases of 2010-2025 show it" for r in e["rules"]) and e["label"] == "Davis"
assert [r["title"] for r in e["rules"]] == ["Cheap on profit", "Earns well on its equity", "Growing sales",
                                            "Share count held down", "Out of favour"]
try:
    ver.Screen(x)
    raise AssertionError("ver.Screen must not take v_dav (roe is a form of verx)")
except ValueError:
    pass
assert CRITJ["order"][-4:] == ["v_pil", "v_blo", "v_grb", "v_dav"]
assert [m.KEY for m in run.SCREENS][-3:] == ["v_blo", "v_grb", "v_dav"]
assert [g.KEY for g in verx.load()] == ["v_blo", "v_grb", "v_dav"] and verx.SKIPPED == []
PIN_TEXT_DAV = "c4b4d42fa4420b781f1a2fccfbc91a2abdc8085eec13160210bacfe556adc6d4"
assert hashlib.sha256(json.dumps(CRITJ["screens"]["v_dav"], sort_keys=True).encode()).hexdigest() == PIN_TEXT_DAV, \
    "the page texts of v_dav changed"
# two checks added after the independent check of 2027-01-01 (its planted defects of these two kinds passed every test):
# every screen that runs has its own short name on the artifact page, and a screen named in filers.json sits on the
# entry of its own investor (the investor of its spec)
import re as _re                                              # noqa: E402
_eng = open(os.path.join(ROOT, "screens", "artifact", "engine.js"), encoding="utf-8").read()
_short = set(_re.findall(r"([A-Za-z_]\w*)\s*:\s*\"", _re.search(r"const SHORT = \{(.*?)\};", _eng, _re.S).group(1)))
_running = [m.KEY for m in run.SCREENS]
assert not [k for k in _running if k not in _short], "running screens without a short name: %s" % [k for k in _running if k not in _short]
assert not (_short - set(_running) - {"nyg"}), "short names of screens that do not exist: %s" % sorted(_short - set(_running) - {"nyg"})
_who = {x_["key"]: x_["investor"] for x_ in SPEC["screens"] + SPECX["screens"]}
_who["kan"] = _who["v_kan"]
for _k, _e in json.load(open(os.path.join(ROOT, "screens", "data", "filers.json"), encoding="utf-8"))["investors"].items():
    for _s in _e.get("screens") or []:
        assert _who.get(_s) == _e["investor"], "filers.json: %s sits on the entry of %s, its spec names %s" % (_s, _e["investor"], _who.get(_s))
assert [r["title"] for r in CRITJ["screens"]["v_blo"]["rules"]][2:5] == ["Cheap on sales", "Earns well on its equity",
                                                                          "Less debt against its assets"]
PIN_TEXT = "6076be81503733b59b85d03b4dc0017ba3750080daa296bb7442524a1a1b28c7"
assert hashlib.sha256(json.dumps([CRITJ["screens"]["v_blo"], CRITJ["screens"]["v_grb"]], sort_keys=True).encode()
                      ).hexdigest() == PIN_TEXT, "the page texts of v_blo / v_grb changed"
# (g) both screens on planted rows: places inside the sector, the stated side of each rule, a missing figure fails;
# every cell and sentence a user sees, for every rule of both screens (unit, sign, place rounded and not inverted)
SB, SG, SD = XS["v_blo"], XS["v_grb"], XS["v_dav"]
_ms = ver.MIN_SECTOR
ver.MIN_SECTOR = 3


def nrow(i, **kw):
    m = {"fy": 2025, "fy_end": "2025-12-31", "stale": False, "notes": []}
    m.update({k: None for k in verx.ACCOUNT_KEYS})
    # company i: cheaper, more profitable, less indebted and buying back more as i rises
    m.update(op_t=10.0 * (1 + i), ni_t=8.0 * (1 + i), fcf_t=6.0 * (1 + i), rev_t=50.0 * (1 + i), equity=500.0 + 10 * i,
             nd=100.0 - 10 * i, roc=0.05 + 0.01 * i, c04q=1.1 - 0.01 * i, assets=2000.0)
    m["roe"], m["lev"] = m["ni_t"] / m["equity"], m["nd"] / m["assets"]
    m.update(kw)
    return {"cik": str(7000 + i), "tk": "N%d" % i, "nm": "New %d" % i, "sic": 3561, "mc": 1000.0, "px": 30.0, "dd": -0.1, "m": m}


nr = [nrow(i) for i in range(20)]
nr[19]["m"]["lev"] = None                      # the best company: total assets missing -> lev missing -> fails
nr[18]["m"]["roe"] = None                      # equity not positive -> roe missing -> fails
nr[17]["m"]["nd"] = 5000.0                     # far more net debt: sp and lev on the wrong side, ey too
nr[17]["m"]["lev"] = 2.5
nb = {r["tk"]: r for r in nr}
SB.screen(nr, {})
assert nb["N19"]["fails"] == ["lev"] and nb["N18"]["fails"] == ["roe"] and "sp" in nb["N17"]["fails"] and "lev" in nb["N17"]["fails"]
assert nb["N16"]["pass"] and not nb["N3"]["pass"] and set(nb["N3"]["fails"]) == set(SB.RULES)
assert nb["N16"]["place"]["sp"] > 0.5 and nb["N16"]["place"]["lev"] < 0.5
SG.screen(nr, {})
assert nb["N19"]["fails"] == ["lev"] and nb["N18"]["fails"] == ["roe"] and "ey" in nb["N17"]["fails"] and nb["N16"]["pass"]
psg = sorted((r for r in nr if r["pass"]), key=lambda r: r["rank"])
assert [r["tk"] for r in psg][:1] == ["N16"] and all(a["q"] >= b["q"] for a, b in zip(psg, psg[1:]))


def _cr(i, roe, lev, sp_rev, sh):
    """a row whose figures are set so that each place is known: 7 companies, places k/6"""
    m = {"fy": 2025, "fy_end": "2025-12-31", "stale": False, "notes": []}
    m.update({k: None for k in verx.ACCOUNT_KEYS})
    m.update(op_t=20.0 * i - 30, ni_t=10.0 * i - 25, fcf_t=5.0 * i, rev_t=sp_rev, equity=100.0 + i, nd=0.0, roc=0.1 * i,
             c04q=sh, assets=1000.0, roe=roe, lev=lev, gr3=0.02 * i)
    # gr3 and dd for v_dav (A23): C4 is 5th of 7 on sales growth (8.0%) and 3rd lowest from its high (-20.0%)
    return {"cik": str(8000 + i), "tk": "C%d" % i, "nm": "Cell %d" % i, "sic": 3561, "mc": 100.0, "px": 10.0, "dd": -0.05 * i,
            "m": m}


# company C4 is 5th of 7 on every rising figure (place 4/6 = 0.667: shown 67, not 66), and lev -0.30 is 2nd lowest
cr = [_cr(i, -0.05 + 0.05 * i, -0.4 + 0.15 * (6 - i) if i != 4 else -0.30, -7.0 + 7.0 * i, 1.03 - 0.01 * i) for i in range(7)]
cb = {r["tk"]: r for r in cr}
for S_, key in ((SB, "v_blo"), (SG, "v_grb"), (SD, "v_dav")):
    S_.screen(cr, {})
    c4 = cb["C4"]
    row = run.company_row(c4, S_, {"med": {}})
    assert len(row["v"]) == len(S_.RULES) == len(row["d"]) and row["f"] == "".join("1" if c4["f"][k] else "0" for k in S_.RULES)
    # R6: every cell and sentence written out as text (company C4: net profit 15, book 104, sales 21, market value 100,
    # net debt 0, operating earnings 50, free cash 20, return on capital 40%, net debt / assets -30%, share count 0.99)
    S_TXT = {
        "ep": ("15.0% (67)", "Net profit against market value: 15.0%, higher than 67% of industrials companies. He looks for a high figure."),
        "bp": ("1.04x (67)", "Book value against market value: 1.04x, higher than 67% of industrials companies. He looks for a high figure."),
        "sp": ("0.21x (67)", "Sales against the whole value of the company: 0.21x, higher than 67% of industrials companies. He looks for a high figure."),
        "roe": ("15.0% (67)", "Net profit against shareholders' equity: 15.0%, higher than 67% of industrials companies. He looks for a high figure."),
        "lev": ("\u221230.0% (17)", "Net debt against total assets: \u221230.0%, higher than 17% of industrials companies. He looks for a low figure."),
        "c04q": ("\u22121.0% (33)", "Share count against three years ago: \u22121.0%, higher than 33% of industrials companies. He looks for a low figure."),
        "ey": ("50.0% (67)", "Operating earnings against the whole value of the company: 50.0%, higher than 67% of industrials companies. He looks for a high figure."),
        "fcfy": ("20.0% (67)", "Free cash flow against market value: 20.0%, higher than 67% of industrials companies. He looks for a high figure."),
        "roc": ("40.0% (67)", "Operating earnings against the capital at work: 40.0%, higher than 67% of industrials companies. He looks for a high figure."),
        "gr3": ("8.0% (67)", "Sales growth a year over three years: 8.0%, higher than 67% of industrials companies. He looks for a high figure."),
        "p03": ("\u221220.0% (33)", "Price against its 12-month high: \u221220.0%, higher than 33% of industrials companies. He looks for a low figure."),
    }
    assert row["v"] == [S_TXT[r_][0] for r_ in S_.RULES], (key, row["v"])
    assert row["d"] == [S_TXT[r_][1] for r_ in S_.RULES], (key, row["d"])
    assert row["f"] == {"v_blo": "111111", "v_grb": "1111111", "v_dav": "11111"}[key], row["f"]
    if key == "v_blo":
        neg = run.company_row(cb["C0"], S_, {"med": {}})          # negative sales: a negative multiple, sign kept
        assert neg["v"][2] == "\u22120.07x (0)" and neg["v"][3] == "\u22125.0% (0)", neg["v"]
    gone = dict(c4, val=dict(c4["val"], roe=None), place={k: v for k, v in c4["place"].items() if k != "roe"})
    g_ = run.company_row(gone, S_, {"med": {}})
    j = S_.RULES.index("roe")
    assert g_["v"][j] == "n/a" and g_["d"][j] == "Net profit against shareholders' equity cannot be measured from its filings."
# v_dav on planted rows: a missing sales growth fails that rule only, a price above the others' on its high fails p03 only
_pd = [_cr(i, -0.05 + 0.05 * i, -0.4 + 0.15 * (6 - i) if i != 4 else -0.30, -7.0 + 7.0 * i, 1.03 - 0.01 * i) for i in range(7)]
_pd[5]["m"]["gr3"] = None
_pd[6]["dd"] = 0.5
SD.screen(_pd, {})
assert _pd[5]["fails"] == ["gr3"] and _pd[6]["fails"] == ["p03"] and _pd[4]["pass"] and not _pd[5]["pass"], \
    [(r["tk"], r["fails"]) for r in _pd]
assert set(_pd[0]["fails"]) >= {"ep", "roe", "gr3"} and "c04q" in _pd[0]["fails"]
ver.MIN_SECTOR = _ms
print("reading round 3 (a-g): desk pin of screens/ver.py holds, verx runs ver's own screen code (same lists, cells and "
      "hashes on 152 company-dates), roe / lev / sp on real filings (%d / %d / %d measured), every missing-value rule, "
      "v_blo, v_grb and v_dav as registered, every cell and sentence: OK" % (n_roe, n_lev, n_sp))

# (h) the old engine at its edges (tests only): the sector floor, ties, LIVE_FROM, the record's cut-off day
_fl = [vrow(900 + i, 3561, 1e8 * (i + 1), 1.0, -0.1, 1e10) for i in range(ver.MIN_SECTOR)]
FL = ver.Screen({"key": "t_floor", "criteria": [["fcfy", "+"], ["size", "+"], ["p03", "-"]]})
FL.screen(_fl, {})
assert all("fcfy" in r["place"] for r in _fl)                                   # exactly MIN_SECTOR figures: ranked
_fl[0]["m"]["fcf_t"] = None
FL.screen(_fl, {})
assert all("fcfy" not in r["place"] for r in _fl) and all("size" in r["place"] for r in _fl)   # one fewer: no place
_tie = [vrow(950 + i, 3561, 1e8 * (i + 1), 1.0, -0.1, 1e10) for i in range(10)]
_tie[8]["cik"], _tie[9]["cik"] = "1000", "900"                                   # same q: the order of the cik as text
_tie[9]["m"]["fcf_t"] = _tie[8]["m"]["fcf_t"]
TI = ver.Screen({"key": "t_tie", "criteria": [["fcfy", "+"]]})
TI.screen(_tie, {})
assert _tie[8]["q"] == _tie[9]["q"] and _tie[8]["rank"] == 1 and _tie[9]["rank"] == 2, (_tie[8]["rank"], _tie[9]["rank"])
assert ver.LIVE_FROM == "2026-12-24" == verx.Screen.LIVE_FROM and ver.FIRST_FORMATION == "2026-12-31"
assert list(ov["replay"]["lists"]) == ["2026-12-31"] and [x["live"] for x in vq] == [False] * (len(vq) - 1) + [True]
_cut = {"recipe": "cut_v1", "recipe_sha": "c" * 64, "asof": "2027-01-05", "scan": "2026-12-31", "engine": "x", "y10": 0.04,
        "first_formation": "2026-12-31", "companies": [], "held": None,
        "replay": {"lists": {d_: {"y10": 0.04, "picks": [{"c": "1", "t": "A", "px": 1.0, "rank": 1}]}
                             for d_ in ("2026-09-30", "2026-12-23", "2026-12-24", "2026-12-31")}}}
_rc = run.record({"cut": _cut}, "pw-one", os.path.join(tmp, "rec_cut"))["cut"]
assert [f_["scan"] for f_ in _rc["formations"]] == ["2026-12-24", "2026-12-31"], _rc["formations"]
# (i) one record and replay pass of both new screens with the real engine, on the test panel (one sector, so that
# places exist), beside the frozen screen; and the status line's count "with every figure"
_ms, _sc = ver.MIN_SECTOR, list(run.SCREENS)
ver.MIN_SECTOR = 3
run.SCREENS = [kan, SB, SG, SD]
PN.load = panel_dd
ox = run.picks(today="2027-01-05")
assert list(ox) == ["kan", "v_blo", "v_grb", "v_dav"] and ox["kan"]["n_pass"] == out2["n_pass"]
for k in ("v_blo", "v_grb", "v_dav"):
    o = ox[k]
    assert o["engine"] == "verx-live-1.0.0" and o["rules"] == XS[k].RULES and o["recipe_sha"] == PIN_SPEC_X[k]
    assert o["n_eligible"] == len(CIK) and sum(1 for c in o["companies"] if c["rank"]) == o["n_pass"]
    assert any(c.get("roe") is not None for c in o["companies"]) and (k == "v_dav" or any(c.get("lev") is not None for c in o["companies"]))
    qx = o["replay"]["quarters"]
    assert qx[-1]["from"] == "2026-12-31" and qx[-1]["live"] and list(o["replay"]["lists"]) == ["2026-12-31"]
rx_ = run.record(ox, "pw-one", os.path.join(tmp, "rec_x"))
for k in ("v_blo", "v_grb", "v_dav"):
    assert rx_[k]["formations"] == [{"scan": "2026-12-31", "sealed": "2027-01-05",
                                     "n": len(ox[k]["replay"]["lists"]["2026-12-31"]["picks"])}] and len(rx_[k]["snapshots"]) == 1
run.write_json(os.path.join(run.OUT, "record.json"), rx_)
stx = run.status()
assert "## v_blo (verx-live-1.0.0, recipe says_and_does_v_blo_v1)" in stx and "## v_grb (verx-live-1.0.0" in stx
assert "## v_dav (verx-live-1.0.0, recipe says_and_does_v_dav_v1)" in stx
assert not any(t_ in stx for t_ in ("MSFT", "Mastercard", "VEEV"))
os.remove(os.path.join(run.OUT, "record.json"))
# "with every figure" on an invented output where "any figure" and "every figure" differ
_inv = {"engine": "x", "recipe": "r", "scan": "2026-11-30", "price_day": "2026-11-30", "asof": "2026-12-01", "y10": 0.04,
        "y10_day": "2026-11-30", "n_universe": 4, "n_eligible": 4, "n_pass": 0, "rule_pass": {}, "medians": {},
        "miss_keys": ["a", "b"], "replay": {"quarters": []},
        "companies": [{"house": False, "a": 1.0, "b": 2.0}, {"house": False, "a": 1.0, "b": None},
                      {"house": False, "a": None, "b": None}, {"house": False, "a": None, "b": 3.0},
                      {"house": True, "a": 1.0, "b": 1.0}]}
_m1 = types.SimpleNamespace(KEY="inv")
run.SCREENS = [_m1]
run.write_json(os.path.join(run.OUT, "inv.json.gz"), _inv)
_st = run.status()
assert "not measurable among the eligible: a 2, b 2; with every figure 1" in _st, _st[-300:]
os.remove(os.path.join(run.OUT, "inv.json.gz"))
ver.MIN_SECTOR, run.SCREENS, PN.load = _ms, _sc, _pf
# at start-up ([kan] + ver.load() + verx.load()) a spec skipped in either file shows exactly once in the status, and
# loading one file never clears the other's list: two lists, two objects
assert ver.SKIPPED is not verx.SKIPPED
_badv = os.path.join(tempfile.mkdtemp(), "verified.json")
with open(_badv, "w") as f:
    json.dump({"screens": [dict(SPEC["screens"][1], criteria=SPEC["screens"][1]["criteria"][:-1]), SPEC["screens"][0]]}, f)
_badx2 = os.path.join(tempfile.mkdtemp(), "verified_x.json")
with open(_badx2, "w") as f:
    json.dump({"screens": [SPECX["screens"][0], dict(SPECX["screens"][1], criteria=SPECX["screens"][1]["criteria"][:-1])]}, f)
run.SCREENS = [kan] + ver.load(_badv) + verx.load(_badx2)
assert [m.KEY for m in run.SCREENS] == ["kan", "v_nyg", "v_blo"] and len(ver.SKIPPED) == 1 and len(verx.SKIPPED) == 1
_st2 = run.status()
assert _st2.count("SCREEN SKIPPED - v_rob") == 1 and _st2.count("SCREEN SKIPPED - v_grb") == 1 and _st2.count("SCREEN SKIPPED") == 2
verx.load()                                                    # the other file's list stays as it was
assert len(ver.SKIPPED) == 1 and ver.SKIPPED[0].startswith("v_rob") and verx.SKIPPED == []
ver.load()
assert ver.SKIPPED == [] and verx.SKIPPED == []
_badx = os.path.join(tempfile.mkdtemp(), "verified_x.json")          # a bad spec of verx's file: skipped, shown
with open(_badx, "w") as f:
    json.dump({"screens": [dict(SPECX["screens"][0], criteria=SPECX["screens"][0]["criteria"][:-1]), SPECX["screens"][1]]}, f)
assert [g.KEY for g in verx.load(_badx)] == ["v_grb"] and verx.SKIPPED[0].startswith("v_blo")
run.SCREENS = []
assert "SCREEN SKIPPED - v_blo" in run.status()
verx.load()
run.SCREENS = _sc
assert verx.SKIPPED == []
print("old engine at its edges (sector floor, ties, LIVE_FROM, record cut-off day, ey at zero) and both new screens "
      "through picks, replay, record and status: OK")

# ---------------------------------------------------------------------------------- 5. preview site (optional)
if "--demo" in sys.argv:
    dest = sys.argv[sys.argv.index("--demo") + 1]
    rng = random.Random(7)
    A = ["North", "Harbor", "Summit", "Cedar", "Atlas", "Pioneer", "Granite", "Lakeside", "Meridian", "Sterling", "Beacon",
         "Crest", "Evergreen", "Falcon", "Keystone", "Liberty", "Monarch", "Orchard", "Prairie", "Redwood"]
    B = ["Data", "Payments", "Software", "Ratings", "Logistics", "Brands", "Foods", "Tools", "Systems", "Networks",
         "Analytics", "Supply", "Controls", "Media", "Holdings", "Services", "Retail", "Devices", "Energy", "Bank"]
    sics = [7372] * 14 + [7389] * 6 + [7320, 5399, 2080, 3561, 5090, 4213, 3674, 5651, 1531, 7374, 6282, 3559] * 3 + \
        [2834] * 6 + [6022] * 5 + [6331] * 4 + [1311] * 4 + [4911] * 3 + [3571] * 3 + [6798] * 3
    demo = []
    for i in range(1500):
        good = rng.random() < 0.16
        m = {"fy": 2025, "fy_end": "2025-12-31", "yrs": rng.choice([19, 19, 18, 15, 12, 8, 4]) if not good else 19,
             "loss": 0 if good or rng.random() < 0.6 else rng.choice([1, 2, 4]),
             "g_rev": rng.gauss(0.13, 0.04) if good else rng.gauss(0.07, 0.07),
             "g_eps": rng.gauss(0.19, 0.05) if good else rng.gauss(0.09, 0.12),
             "d_opm": rng.gauss(0.04, 0.03) if good else rng.gauss(0.0, 0.05),
             "capex": abs(rng.gauss(0.015, 0.008)) if good else abs(rng.gauss(0.05, 0.05)),
             "fcf": None, "acq": abs(rng.gauss(0.15, 0.2)), "acq_prev": abs(rng.gauss(0.15, 0.2)), "stale": False, "notes": []}
        mc = 10 ** rng.uniform(9.6, 12.3)
        m["fcf"] = mc * (rng.gauss(0.055, 0.02) if good else rng.gauss(0.035, 0.03))
        demo.append({"cik": str(100000 + i), "tk": "%s%s" % (rng.choice("ABCDEFGHJKLMNPRSTVW"), "".join(rng.choice("ABCDEFGHIKLMNOPRSTUVXY") for _ in range(rng.choice([2, 3])))),
                     "nm": "%s %s %s" % (rng.choice(A), rng.choice(B), rng.choice(["Inc", "Corp", "Co", "Group"])),
                     "sic": rng.choice(sics), "mc": mc, "px": round(rng.uniform(12, 600), 2), "m": m})
    medd = kan.screen(demo, 0.0412)
    dctx = {"y10": 0.0412, "med": medd}
    el = [r for r in demo if not r["house"]]
    dout = dict(out, scan="2026-11-30", price_day="2026-12-08", asof="2026-12-09", y10=0.0412, y10_day="2026-12-08",
                n_universe=len(demo), n_eligible=len(el), n_pass=sum(1 for r in demo if r["pass"]),
                rule_pass={k: sum(1 for r in el if r["f"][k]) for k in kan.RULES},
                medians={k: round(v, 4) for k, v in medd.items()}, companies=[run.company_row(r, kan, dctx) for r in demo])
    dout["replay"] = {"quarters": [
        {"from": "2024-12-31", "to": "2025-03-31", "through": "2025-03-31", "complete": True, "n": 31, "n_elig": 1180, "picks": -0.021, "univ": -0.048, "spy": -0.043},
        {"from": "2025-03-31", "to": "2025-06-30", "through": "2025-06-30", "complete": True, "n": 36, "n_elig": 1176, "picks": 0.094, "univ": 0.071, "spy": 0.108},
        {"from": "2025-06-30", "to": "2025-09-30", "through": "2025-09-30", "complete": True, "n": 33, "n_elig": 1183, "picks": 0.012, "univ": 0.062, "spy": 0.081},
        {"from": "2025-09-30", "to": "2025-12-31", "through": "2025-12-31", "complete": True, "n": 34, "n_elig": 1190, "picks": 0.031, "univ": 0.018, "spy": 0.026},
        {"from": "2026-09-30", "to": None, "through": "2026-11-30", "complete": False, "n": 29, "n_elig": 1187, "picks": 0.022, "univ": 0.015, "spy": 0.034}],
        "note": "invented numbers for the preview"}
    drec = {"changes": {"since": "2026-11-13", "new": ["NDS", "HPY"], "dropped": ["CRL"]},
            "snapshots": [{"scan": "2026-11-13", "n": 30}, {"scan": "2026-11-30", "n": 31}],
            "formations": []}
    site.build(run.site_data({"kan": dout}, {"kan": drec}), "", allow_plain=True, out_dir=dest)
    print("preview site (invented companies, UNENCRYPTED) -> %s" % dest)
print("SCREENS SMOKE OK")
