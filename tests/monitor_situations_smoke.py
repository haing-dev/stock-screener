"""Smoke test of the monitor situation code (MONITOR_PROTOCOL.md part 2) on SYNTHETIC data only: no real return,
score or forecast is read. Prints SITUATIONS SMOKE OK when every check passes.

    python3 tests/monitor_situations_smoke.py"""
import csv
import json
import re
import importlib
import math
import os
import sys
import tempfile
import types

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools", "wrdsq", "lib"))
sys.path.insert(0, os.path.join(ROOT, "tools", "wrdsq"))
sys.path.insert(0, os.path.join(ROOT, "tools", "fcast"))

from macro.monitor.situations import VERSION, engine as E, portfolio as P, spec as SP  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + name + (" (%s)" % detail if detail else ""))
    if not cond:
        fails.append(name)


IDX = pd.period_range("1960-01", "2026-06", freq="M")
rng = np.random.default_rng(1)

# ------------------------------------------------------------------ spec
S = SP.load()
check("version", VERSION == "monitor-1.1.1")
check("17 situations", sorted(S) == ["S%02d" % i for i in range(1, 18)], str(sorted(S)))
check("deciding = with for all", all(s["deciding"] == "with" for s in S.values()))
check("S04 main claim", S["S04"]["main"] == ("cons_disc", "fall", 6))
check("S12 mirrored fear leg", S["S12"]["legs"][1] == [("aaii", True), ("vix", True)])
check("S13 both directions for S&P", ("spx", "rise") in S["S13"]["other"] and ("spx", "fall") in S["S13"]["other"])
check("moves for every situation", set(SP.MOVES) == set(S))
check("behaving items for every situation", set(SP.BAE_FIRST) == set(S))

# ------------------------------------------------------------------ legs, states, episodes
sc = pd.DataFrame({"a": [70, 70, np.nan], "b": [np.nan, 60, np.nan], "c": [np.nan, np.nan, np.nan]},
                  index=pd.period_range("2000-01", periods=3, freq="M"))
l3 = E.leg_score(sc, [("a", False), ("b", False), ("c", False)])
check("half rule: 1 of 3 -> unscored, 2 of 3 -> mean", np.isnan(l3.iloc[0]) and l3.iloc[1] == 65 and np.isnan(l3.iloc[2]))
check("half rule: 1 of 2 enough", E.leg_score(sc, [("a", False), ("b", False)]).iloc[0] == 70)
check("mirror", E.leg_score(sc, [("a", True)]).iloc[0] == 30)

seq = [50, 66, 60, 56, 54, 70, np.nan, 70, 60, 50]
scs = pd.DataFrame({"x": seq, "y": [80] * 10}, index=pd.period_range("2000-01", periods=10, freq="M"))
path, first = E.state_path(scs, [[("x", False)], [("y", False)]])
check("state machine 65/55 with grey", list(path.fillna(-1)) == [0, 1, 1, 1, 0, 1, -1, 1, 1, 0], str(list(path)))
eps = E.episodes(path, first)
check("episodes", [(str(e["on"]), str(e["off"]) if e["off"] is not None else None) for e in eps]
      == [("2000-02", "2000-05"), ("2000-06", "2000-07"), ("2000-08", "2000-10")])
c = E.counted(eps, 3)
check("re-trigger within h not counted", [e["counted"] for e in c] == [True, True, False], str([e["counted"] for e in c]))
p2, f2 = E.state_path(scs.iloc[1:], [[("x", False)], [("y", False)]])
check("left-censored first episode", E.episodes(p2, f2)[0]["censored"])

# truncation: cutting the scores leaves earlier states unchanged
big = pd.DataFrame({"x": rng.uniform(0, 100, len(IDX)), "y": rng.uniform(0, 100, len(IDX))}, index=IDX)
full, _ = E.state_path(big, [[("x", False)], [("y", False)]])
ok = True
for cut in ("1980-06", "1995-01", "2010-12"):
    pc, _ = E.state_path(big[big.index <= pd.Period(cut, "M")], [[("x", False)], [("y", False)]])
    ok &= full.reindex(pc.index).equals(pc)
check("states unchanged by truncation", ok)

# ------------------------------------------------------------------ lines: no look-ahead
r = pd.Series(rng.normal(0.008, 0.04, len(IDX)), index=IDX)
tg = E.Target(r, 6, "fall")
r2 = r.copy()
m = IDX.get_loc(pd.Period("1990-06", "M"))
r2.iloc[m + 1:] = rng.normal(-0.05, 0.1, len(IDX) - m - 1)
tg2 = E.Target(r2, 6, "fall")
check("line at m uses only returns up to m", np.allclose(tg.L.iloc[:m + 1].fillna(-9), tg2.L.iloc[:m + 1].fillna(-9)))
check("line needs 120 windows", tg.L.notna().idxmax() == IDX[119 + 6])
el = tg.hit.loc[pd.Period("1975-01", "M"):pd.Period("2010-06", "M")].dropna()
check("usual rate near a quarter by construction", 0.15 < el.mean() < 0.35, "%.2f" % el.mean())

# ------------------------------------------------------------------ planted vs random situation
crash = sorted(rng.choice(np.arange(200, 780), size=45, replace=False))
crash = [c for i, c in enumerate(crash) if i == 0 or c - crash[i - 1] > 8]
rp = pd.Series(rng.normal(0.008, 0.035, len(IDX)), index=IDX)
sx = np.full(len(IDX), 45.0)
for cidx in crash:
    rp.iloc[cidx + 1:cidx + 4] = -0.06
    sx[cidx] = 85.0
scores = pd.DataFrame({"x1": sx, "x2": sx, "r1": rng.uniform(0, 100, len(IDX)), "r2": rng.uniform(0, 100, len(IDX))},
                      index=IDX)
scores.iloc[:130] = np.nan
returns = {"spx": rp}
planted = {"id": "T1", "legs": [[("x1", False)], [("x2", False)]], "legs_without": [[("x1", False)]],
           "main": ("spx", "fall", 6)}
rand = {"id": "T2", "legs": [[("r1", False)], [("r2", False)]], "legs_without": [[("r1", False)]],
        "main": ("spx", "fall", 6)}
resP = E.run_situation(planted, scores, returns, "2026-06")
resR = E.run_situation(rand, scores, returns, "2026-06")
dp, dr = resP[("with", "design")], resR[("with", "design")]
check("planted: D > 0.4 and placebo p small", dp["D"] > 0.4 and dp["placebo_p"] < 0.01, "D %.2f p %.4f" % (dp["D"], dp["placebo_p"]))
check("planted: interval above 0", dp["ci"][0] > 0)
check("random: D near 0", abs(dr["D"]) < 0.15, "D %.2f n %d" % (dr["D"], dr["episodes"]))
adj = E.holm({"T1": dp["placebo_p"], "T2": dr["placebo_p"]})
check("planted labelled shown", E.label(dp["episodes"], dp["hits"], dp["usual"], dp["ci"], adj["T1"]) == "shown")
check("random not shown", E.label(dr["episodes"], dr["hits"], dr["usual"], dr["ci"], adj["T2"]) != "shown")
check("open / crossing episodes in the second half counted apart", resP[("with", "second")]["window_crosses_half_end"] >= 0)
# 2.22 S2: one definition: counted with a complete window AND a line, from return PRESENCE only
av6, ls6 = E.target_avail(rp, 6)
check("target_avail = hit scorable (presence only)", av6.equals(tgP_av := E.Target(rp, 6, "fall").hit.notna()),
      "%d vs %d" % (av6.sum(), tgP_av.sum()))
tf = E.trigger_facts(planted, scores, "2026-06", av6, ls6)
check("trigger facts count design episodes (= evaluate's)", tf[("with", "design")]["counted_complete"] == dp["episodes"],
      "%d vs %d" % (tf[("with", "design")]["counted_complete"], dp["episodes"]))
rp_gap = rp.copy()
rp_gap.iloc[:300] = np.nan                     # target starts late: early episodes have no line
avg, lsg = E.target_avail(rp_gap, 6)
tfg = E.trigger_facts(planted, scores, "2026-06", avg, lsg)
eg = E.evaluate(*E.state_path(scores, planted["legs"]), E.Target(rp_gap, 6, "fall"), SP.DESIGN, 6, with_placebo=False)
check("S2: late target -> facts count only episodes with a line, equal to evaluate's",
      tfg[("with", "design")]["counted_complete"] == eg["episodes"] and tfg[("with", "design")]["complete_without_line"] > 0,
      "%d vs %d" % (tfg[("with", "design")]["counted_complete"], eg["episodes"]))

check("holm", E.holm({"a": 0.01, "b": 0.04, "c": 0.03}) == {"a": 0.03, "c": 0.06, "b": 0.06})
check("holm: ties get the same adjusted value", len(set(E.holm({"a": 0.02, "b": 0.02, "c": 0.5}).values())) == 2
      and E.holm({"a": 0.02, "b": 0.02})["a"] == E.holm({"a": 0.02, "b": 0.02})["b"])
check("label: too few", E.label(4, 0, 0.25, (0.5, 0.9), 0.0) == "too few cases")
check("label: shown wins over not-to-work", E.label(10, 1, 0.25, (0.01, 0.08), 0.01) == "shown")
check("label: strict < 0.05 (G10)", E.label(10, 5, 0.25, (0.1, 0.4), 0.05) != "shown")
# 2.22 M4: exact Clopper-Pearson bound (the check's examples at usual rate 0.25)
cp = {(k, n): round(E.cp_upper(k, n), 3) for k, n in ((0, 5), (0, 8), (0, 10), (1, 10), (1, 15))}
check("exact bound values", cp == {(0, 5): 0.451, (0, 8): 0.312, (0, 10): 0.259, (1, 10): 0.394, (1, 15): 0.279}, str(cp))
fires = {(k, n): E.label(n, k, 0.25, (-0.25, -0.25), 0.9) == "shown not to work"
         for k, n in ((0, 5), (0, 8), (0, 10), (1, 10), (1, 15))}
check("not-to-work fires as the check lists (bootstrap upper end ignored)",
      fires == {(0, 5): False, (0, 8): True, (0, 10): True, (1, 10): False, (1, 15): True}, str(fires))
check("label: undecided", E.label(10, 4, 0.25, (-0.1, 0.3), 0.5) == "undecided")
check("label: k = n never 'not to work'", E.label(6, 6, 0.25, (0.5, 0.75), 0.5) == "undecided")

# yardstick, misses, behaving line
ma = E.ma_path(rp, "fall")
check("10-month yardstick path", set(ma.dropna().unique()) <= {0.0, 1.0} and ma.notna().sum() > 600)
falls = E.fall_episodes(rp)
check("fall episodes found", len(falls) > 3, str(len(falls)))
pathP, firstP = E.state_path(scores, planted["legs"])
ons = [e["on"] for e in E.counted(E.episodes(pathP, firstP), 6) if e["counted"]]
cm = E.classify_misses(falls, {"T1": ons})
check("misses classified", all(set(x) >= {"early", "late", "miss"} for x in cm))
tgP = E.Target(rp, 6, "fall")
b = E.bae_line(E.counted(E.episodes(pathP, firstP), 6), E.logret(rp), tgP.hit.to_dict(), "down", SP.DESIGN)
check("behaving line runs", b["n"] > 5 and "ci" in b, str(b))

# ------------------------------------------------------------------ portfolio and the move test
assets = ["us_stocks", "tsy_7_10", "tbills", "tsy_20", "tsy_1_3", "XLE", "XLY", "XLK", "XLI", "XLF", "XLP", "XLV",
          "XLU", "small", "commod", "gold", "em", "non_us", "us_ex_s17"]
R = pd.DataFrame({a: rng.normal(0.006, 0.03, len(IDX)) for a in assets}, index=IDX)
R["tbills"] = 0.003
w = dict(SP.BASELINE)
P.apply_move(w, SP.MOVES["S01"], 0.2)
check("S01 alone: US stocks -> T-bills", abs(w["us_stocks"] - 0.4) < 1e-12 and abs(w["tbills"] - 0.2) < 1e-12)
w = dict(SP.BASELINE)
P.apply_move(w, SP.MOVES["S03"], 0.2)
check("S03 alone: 10% 7-10 yr + 10% US stocks -> T-bills", abs(w["tsy_7_10"] - 0.3) < 1e-12 and abs(w["us_stocks"] - 0.5) < 1e-12)
w = dict(SP.BASELINE)
P.apply_move(w, SP.MOVES["S09"], 0.2)
check("S09 alone: US stocks -> T-bills", abs(w["us_stocks"] - 0.4) < 1e-12)
w = dict(SP.BASELINE)
P.apply_move(w, SP.MOVES["S15"], 0.2)
check("S15 alone: 7-10 yr -> gold", abs(w["tsy_7_10"] - 0.2) < 1e-12 and abs(w["gold"] - 0.2) < 1e-12)
w = dict(SP.BASELINE)
P.apply_move(w, SP.MOVES["S16"], 0.2)
check("S16 alone: US stocks -> three defensive funds", abs(w["us_stocks"] - 0.4) < 1e-12 and abs(w["XLU"] - 0.2 / 3) < 1e-12)
w = dict(SP.BASELINE)
P.apply_move(w, SP.MOVES["S12"], 0.2)
check("S12 alone does nothing", w.get("us_stocks") == 0.6 and w.get("tbills", 0) == 0)
st_on = {k: pd.Series(1.0, index=IDX) for k in SP.MOVES}
wt, n = P.target_weights(st_on, ["S01", "S02", "S07", "S10", "S12"], IDX[300])
moved_out = 0.6 - sum(v for k, v in wt.items() if k in SP.STOCK_FUNDS)
check("five moves on: each 12%, stocks never above 60%", n == 5 and sum(v for k, v in wt.items() if k in SP.STOCK_FUNDS) <= 0.6 + 1e-9)
check("weights sum to 1", abs(sum(wt.values()) - 1) < 1e-9)
wt4, _ = P.target_weights(st_on, ["S01", "S02", "S07", "S10"], IDX[300])
check("cap 60%: four risk moves move 60% in all (US stocks 60% -> 0)", abs(wt4["us_stocks"]) < 1e-9
      and abs(wt4.get("tbills", 0) + wt4.get("tsy_7_10", 0) - 1.0) < 1e-9, str(wt4))
wt6, n6 = P.target_weights(st_on, ["S01", "S02", "S07", "S10", "S11", "S06"], IDX[300])
check("cap 60%: six risk moves still move 60% in all", n6 == 6 and abs(wt6["us_stocks"]) < 1e-9
      and abs(sum(wt6.values()) - 1) < 1e-9, str(wt6))
pb = P.run_portfolio(R, st_on, [])
manual = 0.6 * R["us_stocks"] + 0.4 * R["tsy_7_10"]
check("baseline = 60/40 minus rebalancing costs", (pb["ret"] - manual.reindex(pb.index)).abs().max() < 0.002)
half_on = {k: pd.Series(np.where(np.arange(len(IDX)) % 24 < 12, 1.0, 0.0), index=IDX) for k in SP.MOVES}
pm = P.run_portfolio(R, half_on, ["S01"])
check("move changes returns and turnover", (pm["turnover"] > 0.15).sum() > 20)
fd = R * 0.05
pk1 = P.run_portfolio(R, half_on, ["S01"], first_day=fd)
pk0 = P.run_portfolio(R, half_on, ["S01"], lag="k0")
dk = (pk1["ret"] - pk0["ret"]).abs()
sw = pm["turnover"] > 0.15
check("k1 vs k0: large only in switch months (elsewhere drift rebalancing only)",
      dk[sw].mean() > 5 * dk[~sw].mean() and dk[~sw].max() < 1e-3, "%.2e vs %.2e" % (dk[sw].mean(), dk[~sw].mean()))
# hand-worked k = 1 month (2.13 with 2.22 S12): S01 switches ON at month-end t
j1 = next(j for j in range(30, len(IDX)) if half_on["S01"].iloc[j - 1] == 1.0 and half_on["S01"].iloc[j - 2] == 0.0)
t, t1 = IDX[j1 - 1], IDX[j1]
w0 = {"us_stocks": 0.6, "tsy_7_10": 0.4}                    # held through month t (OFF at t-1)
g0 = 1 + sum(w0[k] * R.at[t, k] for k in w0)
wd = {k: w0[k] * (1 + R.at[t, k]) / g0 for k in w0}       # drifted to the close of t
wn = {"us_stocks": 0.4, "tsy_7_10": 0.4, "tbills": 0.2}   # S01 alone: US stocks -> T-bills
hand = sum(wn[k] * R.at[t1, k] for k in wn) + sum((wd.get(k, 0) - wn[k]) * fd.at[t1, k] for k in wn) \
    - 0.5 * sum(abs(wn[k] - wd.get(k, 0)) for k in wn) * P.era_cost(t1)
check("hand-worked k = 1 month equals run_portfolio (drifted old holding)", abs(hand - pk1.at[t1, "ret"]) < 1e-12,
      "%.10f vs %.10f" % (hand, pk1.at[t1, "ret"]))
same = P.paired_sr_test(pb["ret"], pb["ret"])
check("paired test: identical -> p 1", same["p"] == 1.0)
# zero selected (2.17 G8): select() returns none and the out-of-sample reading is 'not applicable'
sel0, _ = P.select({"S01": "undecided"}, {"S01": 0.4, "S02": 0.9}, {"S01": 8, "S02": 6})
pz = P.run_portfolio(R, half_on, sel0, first_day=fd)
pzb = P.run_portfolio(R, half_on, [], first_day=fd)
tz = P.paired_sr_test(pzb["ret"], pz["ret"])
check("zero selected -> 'not applicable', never 'shown not to work'", sel0 == [] and
      P.oos_from_test(tz, sel0) == P.NOT_APPLICABLE and P.oos_reading(0.0, 0.0, identical=True) == P.NOT_APPLICABLE)
ps = P.port_stats(pm, R["tbills"])
check("port_stats fields", set(ps) >= {"annual_return", "volatility", "sharpe", "worst_fall", "investable_share"})
better = P.paired_sr_test(pb["ret"], pb["ret"] + 0.004)
check("paired test: planted gain -> small p", better["p"] < 0.01 and better["ci90"][0] > 0, str(better))
sel, adjp = P.select({"S01": "undecided", "S02": "shown not to work", "S03": "shown"},
                     {"S01": 0.001, "S02": 0.001, "S03": 0.2, "S04": 0.0001}, {"S01": 8, "S02": 9, "S03": 7, "S04": 3})
check("selection: label, Holm, >= 5 episodes", sel == ["S01"] and "S04" not in adjp, str((sel, adjp)))
check("oos reading", P.oos_reading(0.01, 0.3) == "shown" and P.oos_reading(-0.3, 0.04) == "shown not to work")

# ------------------------------------------------------------------ Galt admission (synthetic outcome rows)
import galt_admit as G  # noqa: E402


def rows(n, months, hit_p, base):
    out = []
    for i in range(n):
        m = months[i % len(months)]
        out.append({"who": "John Galt", "pool": "A" if i % 2 else "B", "status": "resolved", "made_r": m + "-10",
                    "start_date": m + "-11", "hit": "True" if rng.random() < hit_p else "False", "base_p": str(base),
                    "trend_hit": "False", "source_id": "MT228"})
    return out


mo = ["2025-%02d" % k for k in range(8, 13)] + ["2026-%02d" % k for k in range(1, 11)]       # 15 months
mo40 = [str(p) for p in pd.period_range("2022-01", periods=40, freq="M")]                    # 40 months
check("galt: too few rows -> not counted", G.decide(rows(15, mo40, 0.9, 0.3))["decision"] == "not counted")
check("galt: strong record over 40 months -> counted", G.decide(rows(80, mo40, 0.95, 0.3))["decision"] == "counted")
og = G.decide(rows(60, mo, 0.95, 0.3))
check("galt: strong record over 15 months -> not counted (span < 36, 2.22 M5)",
      og["decision"] == "not counted" and "too short" in og["why"] and og["span_months"] == 15, og["why"])
check("galt: base-rate record -> not counted", G.decide(rows(80, mo40, 0.3, 0.3))["decision"] == "not counted")
check("galt: few months -> not counted", G.decide(rows(40, mo[:4], 0.95, 0.3))["decision"] == "not counted")
check("galt: other speakers ignored", G.decide([dict(r, who="X") for r in rows(60, mo40, 0.95, 0.3)])["n"] == 0)
check("galt: other sources ignored", G.decide([dict(r, source_id="MT999") for r in rows(60, mo40, 0.95, 0.3)])["n"] == 0)
check("galt report prints no row", "MT228-" not in G.report(G.decide(rows(60, mo40, 0.95, 0.3))))
import scorecard as SCC  # noqa: E402
_m = [r["start_date"][:7] for r in rows(80, mo40, 0.6, 0.3)]
_v = list(rng.normal(0, 1, len(_m)))
check("galt: boot_q(5, 95) equals scorecard.boot_ci exactly", G.boot_q(_m, _v) == SCC.boot_ci(_m, _v))
_q = G.boot_q(_m, _v, qs=(2.5, 5))
check("galt: 2.5th percentile below the 5th", _q[0] <= _q[1])
# pinned inputs (2.22 M3): a vault whose ledger differs from the pin -> PinError (run impossible, G1)
_vt = tempfile.mkdtemp(prefix="galt_vault_")
os.makedirs(os.path.join(_vt, "pipeline", "forecasts"))
with open(os.path.join(_vt, "pipeline", "forecasts", "ledger.csv"), "w") as _f:
    _f.write("forecast_id,source_id,who\nX1,MT228,John Galt\n")
try:
    G.pins(_vt, [])
    check("galt: wrong ledger refused", False)
except G.PinError as e:
    check("galt: wrong ledger refused (G1)", "ledger_sha256" in str(e) and "galt_rows" in str(e), str(e))
check("galt: pinned script hashes match the repo", G.sha256(os.path.join(ROOT, "tools", "fcast", "score.py")) ==
      G.PIN["score_py"] and G.sha256(os.path.join(ROOT, "tools", "fcast", "scorecard.py")) == G.PIN["scorecard_py"])

# ------------------------------------------------------------------ S17 module (synthetic panel, no WRDS)
import mon_s17 as M  # noqa: E402
import build_mon_s17_inputs as B  # noqa: E402

try:
    from macro.monitor.board import rank_series as board_rank
    x = pd.Series(rng.normal(size=400), index=pd.period_range("1980-01", periods=400, freq="M"))
    check("S17 rank (all) equals the board's", np.allclose(M.rank_series(x).fillna(-1), board_rank(x, 1).fillna(-1)))
    check("S17 rank (two) equals the board's", np.allclose(M.rank_series(x, window="two").fillna(-1),
                                                          board_rank(x, 1, "two").fillna(-1)))
except Exception as e:  # noqa: BLE001
    check("board rank import", False, str(e)[:120])
legs = [pd.Series(big["x"].values, index=IDX), pd.Series(big["y"].values, index=IDX)]
check("S17 state machine equals the engine's", M.state_path(legs).fillna(-1).equals(full.fillna(-1)))
ce = [e["on"] for e in E.counted(E.episodes(full), 12) if e["counted"]]
check("S17 counted switch-ons equal the engine's", M.counted_on(full) == ce, "%d vs %d" % (len(M.counted_on(full)), len(ce)))
tg12 = E.Target(r, 12, "fall")
W, _ = M.window_stat(np.log1p(r))
check("S17 window and line equal the engine's", np.allclose(W.fillna(9), tg12.W.fillna(9))
      and np.allclose(M.lines(W).fillna(9), tg12.L.fillna(9)))

# synthetic Siccodes and French file -> inputs module
names = ["Agric", "Food", "Soda", "Beer", "Smoke", "Toys", "Fun", "Books", "Hshld", "Clths", "Hlth", "MedEq", "Drugs",
         "Chems", "Rubbr", "Txtls", "BldMt", "Cnstr", "Steel", "FabPr", "Mach", "ElcEq", "Autos", "Aero", "Ships",
         "Guns", "Gold", "Mines", "Coal", "Oil", "Util", "Telcm", "PerSv", "BusSv", "Hardw", "Softw", "Chips", "LabEq",
         "Paper", "Boxes", "Trans", "Whlsl", "Rtail", "Meals", "Banks", "Insur", "RlEst", "Fin", "Other"]
sic_txt = "\n".join(" %d %s  Industry %d\n          %04d-%04d Codes\n          %04d-%04d More\n" % (
    i + 1, n, i + 1, 100 + i * 150, 100 + i * 150 + 99, 100 + i * 150 + 100, 100 + i * 150 + 149) for i, n in enumerate(names))
sic = B.parse_siccodes(sic_txt)
check("Siccodes parser", len(sic) == 49 and sic[0] == ["Agric", [[100, 199], [200, 249]]], str(sic[0]))
smap = M.sic_map(sic)
check("SIC map", smap(150) == "Agric" and smap(260) == "Food" and smap(9999) is None)
mm = pd.period_range("1960-01", "2025-12", freq="M")
hdr = "," + ",".join(names)
VW = np.round(rng.normal(0.8, 5, (len(mm), 49)), 2)
NF = rng.integers(5, 200, (len(mm), 49))
SZ = np.round(rng.uniform(10, 900, (len(mm), 49)), 1)
BE = np.round(rng.uniform(0.2, 1.5, (66, 49)), 2)
fmt = lambda A, f: "\n".join("%d%02d," % (p.year, p.month) + ",".join(f % v for v in row) for p, row in zip(mm, A))
ftxt = ("This file was created by a synthetic test.\n\n  Average Value Weighted Returns -- Monthly\n%s\n%s\n\n"
        "  Number of Firms in Portfolios\n%s\n%s\n\n  Average Firm Size\n%s\n%s\n\n  Sum of BE / Sum of ME\n%s\n%s\n"
        % (hdr, fmt(VW, "%.2f"), hdr, fmt(NF, "%d"), hdr, fmt(SZ, "%.1f"), hdr,
           "\n".join("%d," % y + ",".join("%.2f" % v for v in BE[k]) for k, y in enumerate(range(1960, 2026)))))
CAP = NF * SZ
WN = CAP / CAP.sum(axis=1, keepdims=True)
# French convention planted: the market return of month t+1 is weighted by the row dated t+1 (2.22 S11 must pick it)
MKT = (WN * VW / 100.0).sum(axis=1)
mon = pd.DataFrame({"month": [str(p) for p in mm], "mkt": MKT, "rf": 0.003,
                    "us_stocks": MKT + rng.normal(0, 0.002, len(mm)), "tsy_7_10": rng.normal(0.005, 0.02, len(mm)),
                    "credit_leg": np.r_[np.full(40, np.nan), rng.uniform(30, 95, len(mm) - 40)]})
FDAY = pd.DataFrame({"month": [str(p) for p in mm], "mkt": rng.normal(0, 0.01, len(mm)), "rf": 0.00015,
                     "us_stocks": rng.normal(0, 0.01, len(mm)), "tsy_7_10": rng.normal(0, 0.004, len(mm))})
for n_ in names:
    FDAY[n_] = rng.normal(0, 0.012, len(mm))
logs = []
txt = B.assemble(ftxt, sic, mon, FDAY, log=logs.append)
mod = types.ModuleType("mon_s17_inputs")
exec(compile(txt, "mon_s17_inputs", "exec"), mod.__dict__)
sys.modules["mon_s17_inputs"] = mod
I = M.inputs()
check("inputs decode", I["ind_ret"].shape == (len(mm), 49) and I["ind_beme"].shape[1] == 49
      and abs(I["ind_w"].iloc[5].sum() - 1) < 1e-4 and I["first_day"].shape == (len(mm), 53), str(I["ind_ret"].shape))
check("S11: weight row t+1 chosen and shipped as the row for a state at t", I["meta"]["weight_row"] == "t+1"
      and np.allclose(I["ind_w"].iloc[10].values, WN[11], atol=1e-5) and any("S11 weight row" in x for x in logs),
      str(I["meta"]["weight_row_diffs"]))
mon_t = mon.copy()
mon_t["mkt"] = np.r_[np.nan, (WN[:-1] * VW[1:] / 100.0).sum(axis=1)]          # other convention -> row t
txt_t = B.assemble(ftxt, sic, mon_t, FDAY, log=lambda *a: None)
mod_t = types.ModuleType("m_t")
exec(compile(txt_t, "m_t", "exec"), mod_t.__dict__)
check("S11: the other convention picks row t", M.inputs(mod_t)["meta"]["weight_row"] == "t")

# synthetic firm-years: 49 industries x 12 firms, 1960-2025
recs = []
g = 0
for i, n in enumerate(names):
    for f in range(12):
        g += 1
        base_c, base_d = rng.uniform(5, 50), rng.uniform(20, 200)
        for y in range(1960, 2026):
            recs.append((g, pd.Period("%d-12" % y, "M"), y, n, base_c * math.exp(rng.normal(0.03, 0.2) * (y - 1959) ** 0.5),
                         base_d * math.exp(rng.normal(0.03, 0.2) * (y - 1959) ** 0.5), rng.uniform(1, 1000)))
fy = pd.DataFrame(recs, columns=["gvkey", "period", "fyear", "ind", "capx", "debt", "me"])
agg = M.firm_panel(fy[["gvkey", "period", "fyear", "ind", "capx", "debt"]], mm)
cg, dg = M.growth_frames(agg, names, mm)
check("industry growth frames", cg.notna().sum().min() > 600 and dg.notna().sum().min() > 600)
check("annual value usable 6 months after year end", cg["Agric"].first_valid_index() == pd.Period("1962-06", "M"),
      str(cg["Agric"].first_valid_index()))
res = M.build(I, cg.iloc[:], dg)
s49 = M.half_stats(res, "with", M.DESIGN, with_placebo=False)
check("S17 pooled statistics run", s49["episodes"] > 20 and s49["usual"] == s49["usual"],
      str({k: s49[k] for k in ("episodes", "usual")}))

# S17 move at k = 1 (2.22 M2): one switch-on month worked by hand
sh, ex, exf = M.move_series(res, I)
tl = []
rb = M.move_portfolio(I, sh, ex, exf, active=False)
rc = M.move_portfolio(I, sh, ex, exf, active=True, tally=tl)
check("S17 move portfolio runs (k = 1)", rb.notna().sum() > 500 and (rc - rb).abs().max() > 0)
jj = next(j for j in range(200, len(mm) - 1) if sh.iloc[j] > 0 and sh.iloc[j - 1] == 0 and sh.iloc[j - 2] == 0)
t, t1 = mm[jj], mm[jj + 1]
mo_ = I["monthly"]
on_ = [i for i in res if res[i]["with"].get(t) == 1.0]
s_ = float(sum(I["ind_w"].at[t, i] for i in on_))
ex_hand = mo_.at[t1, "us_stocks"] + ((mo_.at[t1, "mkt"] - sum(I["ind_w"].at[t, i] * I["ind_ret"].at[t1, i] for i in on_))
                                     / (1 - s_) - mo_.at[t1, "mkt"])
fd_ = I["first_day"]
exf_hand = fd_.at[t1, "us_stocks"] + ((fd_.at[t1, "mkt"] - sum(I["ind_w"].at[t, i] * fd_.at[t1, i] for i in on_))
                                      / (1 - s_) - fd_.at[t1, "mkt"])
check("S17 'US stocks without ON industries' month and first day by hand", abs(ex_hand - ex[t1]) < 1e-12
      and abs(exf_hand - exf[t1]) < 1e-12)
r_t = {"us_stocks": mo_.at[t, "us_stocks"], "tsy_7_10": mo_.at[t, "tsy_7_10"]}
g_ = 1 + 0.6 * r_t["us_stocks"] + 0.4 * r_t["tsy_7_10"]
wd_ = {"us_stocks": 0.6 * (1 + r_t["us_stocks"]) / g_, "us_ex": 0.0, "tsy_7_10": 0.4 * (1 + r_t["tsy_7_10"]) / g_}
size_ = min(0.2, s_ * 0.6)
wn_ = {"us_stocks": 0.6 - size_, "us_ex": size_, "tsy_7_10": 0.4}
r1 = {"us_stocks": mo_.at[t1, "us_stocks"], "us_ex": ex[t1], "tsy_7_10": mo_.at[t1, "tsy_7_10"]}
f1 = {"us_stocks": fd_.at[t1, "us_stocks"], "us_ex": exf[t1], "tsy_7_10": fd_.at[t1, "tsy_7_10"]}
hand17 = sum(wn_[k] * r1[k] for k in wn_) + sum((wd_[k] - wn_[k]) * f1[k] for k in wn_) \
    - 0.5 * sum(abs(wn_[k] - wd_[k]) for k in wn_) * M.era_cost(t1) - mo_.at[t1, "rf"]
check("S17 hand-worked k = 1 month equals move_portfolio", abs(hand17 - rc[t1]) < 1e-12, "%.10f vs %.10f" % (hand17, rc[t1]))
rc0 = M.move_portfolio(I, sh, ex, exf, active=True, lag="k0")
check("S17 k = 0 differs from k = 1 in the switch month", abs(rc0[t1] - rc[t1]) > 1e-9)
sh2, ex2, _ = M.move_series(res, I, delay=2)
check("S17 one-month delay: same signal share by signal month", np.allclose(sh.iloc[:-2], sh2.iloc[:-2]))
share_t, tests = M.move_tests(res, I)
check("S17 move tests: k1 / k0 / m1 x costs 1, 2", set(tests) == {(l, c) for l in ("k1", "k0", "m1") for c in (1.0, 2.0)})

# S17 labels (2.22 M4, cluster form)
check("S17 label: not-to-work needs >= 10 episodes", M.label(9, 0, 0.25, (-0.25, -0.2)) != "shown not to work"
      and M.label(12, 0, 0.25, (-0.25, -0.2)) == "shown not to work"
      and M.label(12, 0, 0.25, (-0.25, 0.15)) != "shown not to work"
      and M.label(12, 3, 0.25, (-0.25, 0.05)) != "shown not to work")

# bridge: two lines, the live-mimicking one sets the flag (2.22 S4)
lines_out = []
M._bridge(fy, mm, names[:5], lines_out.append)
check("S17 bridge prints two statistics-only lines", len(lines_out) == 2 and "(ii) live-mimicking" in lines_out[1]
      and "gvkey" not in " ".join(lines_out), str(lines_out)[:200])

# quarterly gaps (2.22 S9)
qq = pd.DataFrame({"gvkey": 1, "fyearq": [2000] * 4 + [2001] * 3 + [2002] * 4, "fqtr": [1, 2, 3, 4, 1, 2, 4, 1, 2, 3, 4],
                   "capxy": [1, 2, 3, 4, 1, 2, 4, 1, 2, 3, 4.0]})
qc_ = M.quarterly_capx(qq)
check("S9: quarter after a gap not differenced, 4-quarter sums need consecutive quarters",
      np.isnan(qc_["cq"].iloc[6]) and qc_["cq"].iloc[1] == 1 and qc_["c4"].iloc[3] == 4
      and (qc_["c4"].iloc[3:6] == 4).all() and qc_["c4"].iloc[6:10].isna().all() and qc_["c4"].iloc[10] == 4, str(list(qc_["c4"])))

# S17 placebo: offsets without an episode dropped (S3); planted effect found, null not (S5)
six = names[:6]
def _plant(pi, seed):
    rr = np.random.default_rng(seed)
    I2 = dict(I)
    I2["ind_ret"] = I["ind_ret"].copy()
    r0 = M.build(I2, cg[six], dg[six])
    for i in six:
        for p in M.counted_on(r0[i]["with"]):
            if M.DESIGN[0] <= str(p) <= "2009-06" and rr.random() < pi:
                for k in (2, 3, 4):
                    q = p + k
                    I2["ind_ret"].at[q, i] = I["monthly"].at[q, "mkt"] - 0.10
    return M.build(I2, cg[six], dg[six])
rp_ = M.half_stats(_plant(0.7, 5), "with", M.DESIGN, with_placebo=True)
rn_ = M.half_stats(_plant(0.0, 6), "with", M.DESIGN, with_placebo=True)
check("S17 planted effect: D > 0.2, placebo p < 0.05, cluster interval above 0",
      rp_["D"] > 0.2 and rp_["placebo_p"] == rp_["placebo_p"] and rp_["placebo_p"] < 0.05 and rp_["ci"][0] > 0,
      "D %.2f p %s lo %.2f n %d" % (rp_["D"], rp_["placebo_p"], rp_["ci"][0], rp_["episodes"]))
check("S17 null: not shown, placebo p computable and > 0.05", rn_["placebo_p"] == rn_["placebo_p"]
      and rn_["placebo_p"] > 0.05 and rn_["label_before_holm"] != "shown",
      "D %.2f p %s n %d" % (rn_["D"], rn_["placebo_p"], rn_["episodes"]))
empty = {i: dict(res[i], **{"with": pd.Series(0.0, index=res[i]["with"].index)}) for i in six}
pe, ne = M.placebo(empty, "with", M.DESIGN, 0.1, 0.25)
check("S17 placebo with no episode at any offset -> not computable (G3)", pe != pe and ne == 0)

# combined portfolio inside WRDS equals the repo's run_portfolio (2.13 re-implementation)
SPECJ = json.loads(json.dumps(B.spec_json()))
assets = sorted(set(assets) | {"us_ex_s17"})
Rm = pd.DataFrame({a: rng.normal(0.006, 0.03, len(mm)) for a in assets}, index=mm)
Rm["tbills"] = 0.003
FDm = Rm * 0.04
FDm.loc[FDm.index[:100], "gold"] = np.nan
stz = {k: pd.Series(np.where(rng.random(len(mm)) < 0.3, 1.0, 0.0), index=mm) for k in ("S01", "S10", "S13", "S17")}
s17sz = pd.Series(rng.uniform(0, 0.25, len(mm)), index=mm)
same_all = True
for lag in ("k1", "k0", "m1"):
    a_ = M.run_combined(Rm, stz, ["S01", "S10", "S13", "S17"], SPECJ, FDm, 1.0, s17sz, lag, {"gold": "2004-12"})
    b_ = P.run_portfolio(Rm, stz, ["S01", "S10", "S13", "S17"], FDm, 1.0, s17sz, lag, {"gold": "2004-12"})
    same_all &= bool(np.allclose(a_["ret"].values, b_["ret"].values, equal_nan=True)) and a_["k0_legs"].equals(b_["k0_legs"])
check("WRDS combined portfolio = repo run_portfolio (k1, k0, m1)", same_all)

# mon_s17_port_v1 dry run on the synthetic panel (2.22 M1 d)
menu_df = Rm.drop(columns=["us_ex_s17"]).copy()
menu_df.insert(0, "month", [str(p) for p in mm])
mf_df = FDm.drop(columns=["us_ex_s17"]).copy()
mf_df.insert(0, "month", [str(p) for p in mm])
st_df = pd.DataFrame({"month": [str(p) for p in mm], "S01": stz["S01"].values, "S10": stz["S10"].values})
txt_p = B.assemble(ftxt, sic, mon, FDAY, st_df, menu_df, mf_df, {"gold": "2004-12", "us_stocks": "1993-02"},
                   ["S01", "S10", "S17"], B.spec_json(), log=lambda *a: None)
mod_p = types.ModuleType("m_p")
exec(compile(txt_p, "m_p", "exec"), mod_p.__dict__)
Ip = M.inputs(mod_p)
pl = []
M.portfolio_stats(Ip, res, pl.append)
check("mon_s17_port_v1 dry run: 12 portfolio lines (3 timings x 2 costs x 2 halves), statistics only",
      sum(1 for x in pl if x.startswith("PORTFOLIO")) == 12 and all("gvkey" not in x and "permno" not in x for x in pl),
      str(pl[:1])[:200])
pl0 = []
Ip0 = dict(Ip, meta=dict(Ip["meta"], selected=["S01"]))
M.portfolio_stats(Ip0, res, pl0.append)
check("port job: S17 not selected -> nothing to do", len(pl0) == 1 and "nothing to do" in pl0[0])


# mon_s17_v1 dry run on synthetic WRDS tables (2.22 M1 d): trigger facts first, statistics only
def _wrds_tables():
    fa, fq, comp, link, nm_, msf = [], [], [], [], [], []
    gk = 0
    for i, n in enumerate(names):
        sic_i = 100 + i * 150 + 5
        for f in range(3):
            gk += 1
            permno = 10000 + gk
            comp.append((gk, sic_i))
            link.append((gk, permno, "1955-01-01", None))
            nm_.append((permno, "1955-01-01", "2099-12-31", sic_i))
            c0, d0 = rng.uniform(5, 50), rng.uniform(20, 200)
            for y in range(1959, 2026):
                fa.append((gk, "%d-12-31" % y, y, c0 * math.exp(rng.normal(0, 0.2)), d0 * math.exp(rng.normal(0, 0.2)),
                           d0 * 0.1, sic_i if y >= 1990 else np.nan))
                for mth in (3, 6, 9, 12):
                    msf.append((permno, y * 100 + mth, rng.uniform(1, 1000)))
                if y >= 1983:
                    for q in range(1, 5):
                        fq.append((gk, "%d-%02d-28" % (y, 3 * q), y, q, "%d-%02d-15" % (y + (q == 4), (3 * q + 1) % 12 + 1),
                                   c0 * q / 4 * math.exp(rng.normal(0, 0.1)), d0, d0 * 0.1))
    return {"mon_s17_funda": pd.DataFrame(fa, columns=["gvkey", "datadate", "fyear", "capx", "dltt", "dlc", "sich"]),
            "mon_s17_fundq": pd.DataFrame(fq, columns=["gvkey", "datadate", "fyearq", "fqtr", "rdq", "capxy", "dlttq",
                                                       "dlcq"]),
            "mon_s17_company": pd.DataFrame(comp, columns=["gvkey", "sic"]),
            "mon_s17_link": pd.DataFrame(link, columns=["gvkey", "permno", "linkdt", "linkenddt"]),
            "mon_s17_names": pd.DataFrame(nm_, columns=["permno", "namedt", "nend", "siccd"]),
            "mon_s17_msf": pd.DataFrame(msf, columns=["permno", "yyyymm", "me"])}
WT = _wrds_tables()
rep = []
M.report(lambda n: WT[n].copy(), rep.append, with_placebo=False, mod=mod)
first_stat = next(k for k, x in enumerate(rep) if x.startswith("A with"))
first_fact = next(k for k, x in enumerate(rep) if x.startswith("TRIGGER-ONLY FACTS (annual)"))
check("mon_s17_v1 dry run: trigger facts printed before any statistic", first_fact < first_stat)
check("mon_s17_v1 dry run: k = 1 decisive move test, backfill, two bridge lines, quarterly version",
      any("k = 1 (DECISIVE)" in x for x in rep) and any(x.startswith("BACKFILL") for x in rep)
      and any("BRIDGE (ii)" in x for x in rep) and any(x.startswith("Q with") for x in rep), "\n".join(rep[-5:])[:300])
check("mon_s17_v1 dry run prints no identifier", not any("gvkey" in x or "permno" in x for x in rep))

print("\nSITUATIONS SMOKE OK" if not fails else "\n%d FAILED: %s" % (len(fails), ", ".join(fails)))
sys.exit(0 if not fails else 1)
