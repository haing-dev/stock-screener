"""Smoke test of congress/ on invented trades and a tiny legislators/SIC store (no network)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = tempfile.mkdtemp()
os.environ["CONGRESS_DIR"] = d
import importlib
import congress.run as R
importlib.reload(R)
os.makedirs(R.STORE)
people = {"A1": {"name": "Ann Alpha", "first": "Ann", "last": "Alpha", "nick": "", "chamber": "house", "state": "CA",
                 "district": 11, "party": "Democrat",
                 "seats": [{"code": "HSAS", "name": "Armed Services", "title": "Ranking Member", "party_side": "minority"}]},
          "B1": {"name": "Bob Beta", "first": "Bob", "last": "Beta", "nick": "", "chamber": "senate", "state": "TX",
                 "district": None, "party": "Republican",
                 "seats": [{"code": "SSBK", "name": "Banking", "title": "", "party_side": "majority"},
                           {"code": "SSAS", "name": "Armed Services", "title": "", "party_side": "majority"}]}}
sic = {"LMT": {"sic": 3760, "desc": "GUIDED MISSILES & SPACE VEHICLES"}, "JPM": {"sic": 6021, "desc": "NATIONAL COMMERCIAL BANKS"},
       "AAPL": {"sic": 3571, "desc": "ELECTRONIC COMPUTERS"}}
t = lambda m, ch, st, tk, ty, lo, hi, d1, d2: {"member": m, "member_slug": m.lower().replace(" ", "-"), "chamber": ch, "state": st,
    "ticker": tk, "asset": tk, "type": ty, "amount_low": lo, "amount_high": hi, "amount_range": "$%d - $%d" % (lo, hi),
    "transaction_date": d1, "disclosure_date": d2, "perf_pct": 3.0}
import datetime as dt
td = dt.date.today()
a, b = (td - dt.timedelta(days=10)).isoformat(), (td - dt.timedelta(days=2)).isoformat()
trades = [t("Ann Alpha", "house", "CA11", "LMT", "purchase", 1001, 15000, a, b),
          t("Ann Alpha", "house", "CA11", "AAPL", "purchase", 15001, 50000, a, b),
          t("Bob Beta", "senate", "TX", "LMT", "purchase", 50001, 100000, a, b),
          t("Bob Beta", "senate", "TX", "JPM", "sale", 1001, 15000, a, b),
          t("Cy Gone", "house", "NY03", "LMT", "sale", 1001, 15000, a, b)]
json.dump(people, open(os.path.join(R.STORE, "legislators.json"), "w"))
json.dump(sic, open(os.path.join(R.STORE, "sic.json"), "w"))
json.dump(trades, open(os.path.join(R.STORE, "trades.json"), "w"))
assert R.main("report") == 0
js = json.load(open(os.path.join(R.OUT, "report.json")))
rel = {(r["member"], r["ticker"]) for r in js["relevant_trades"]}
assert rel == {("Ann Alpha", "LMT"), ("Bob Beta", "LMT"), ("Bob Beta", "JPM")}, rel
assert js["clusters_30d"] == [["LMT", ["Ann Alpha", "Bob Beta"]]], js["clusters_30d"]
assert js["unmatched_members"] == ["Cy Gone"]
pos = {(p["member"], p["ticker"]): p["est_net_usd"] for p in js["positions"]}
assert pos[("Bob Beta", "JPM")] == -8000 and pos[("Ann Alpha", "AAPL")] == 32500, pos
md = open(os.path.join(R.OUT, "report.md")).read()
assert "Bargo" in md.split("\n")[2] and "Ranking Member" in md
assert R.trade_key(trades[0]) != R.trade_key(trades[2])
print("CONGRESS SMOKE OK")
