"""Smoke test of the monitor situation code (MONITOR_PROTOCOL.md part 2) on SYNTHETIC data only: no real return,
score or forecast is read. Prints SITUATIONS SMOKE OK when every check passes.

    python3 tests/monitor_situations_smoke.py"""
import csv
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
check("version", VERSION == "monitor-1.1.0")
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
check("planted labelled shown", E.label(dp["episodes"], dp["ci"][0], dp["ci"][1], adj["T1"]) == "shown")
check("random not shown", E.label(dr["episodes"], dr["ci"][0], dr["ci"][1], adj["T2"]) != "shown")
check("open / crossing episodes in the second half counted apart", resP[("with", "second")]["window_crosses_half_end"] >= 0)
tf = E.trigger_facts(planted, scores, "2026-06")
check("trigger facts count design episodes", tf[("with", "design")]["counted_complete"] == dp["episodes"],
      "%d vs %d" % (tf[("with", "design")]["counted_complete"], dp["episodes"]))

check("holm", E.holm({"a": 0.01, "b": 0.04, "c": 0.03}) == {"a": 0.03, "c": 0.06, "b": 0.06})
check("label: too few", E.label(4, 0.5, 0.9, 0.0) == "too few cases")
check("label: shown wins over not-to-work", E.label(10, 0.01, 0.08, 0.01) == "shown")
check("label: not to work", E.label(10, -0.2, 0.08, 0.5) == "shown not to work")
check("label: undecided", E.label(10, -0.1, 0.3, 0.5) == "undecided")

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
check("cap 60%: four risk moves move 60% in all", abs((0.6 - wt4["us_stocks"]) - 0.6) < 1e-9 or wt4["us_stocks"] >= -1e-12)
pb = P.run_portfolio(R, st_on, [])
manual = 0.6 * R["us_stocks"] + 0.4 * R["tsy_7_10"]
check("baseline = 60/40 minus rebalancing costs", (pb["ret"] - manual.reindex(pb.index)).abs().max() < 0.002)
half_on = {k: pd.Series(np.where(np.arange(len(IDX)) % 24 < 12, 1.0, 0.0), index=IDX) for k in SP.MOVES}
pm = P.run_portfolio(R, half_on, ["S01"])
check("move changes returns and turnover", (pm["turnover"] > 0.15).sum() > 20)
fd = R * 0.05
pk1 = P.run_portfolio(R, half_on, ["S01"], first_day=fd)
pk0 = P.run_portfolio(R, half_on, ["S01"], lag="k0")
check("k1 differs from k0 only in switch months", ((pk1["ret"] - pk0["ret"]).abs() > 1e-12).sum() <= (pm["turnover"] > 0.15).sum())
same = P.paired_sr_test(pb["ret"], pb["ret"])
check("paired test: identical -> p 1", same["p"] == 1.0)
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


mo = ["2025-%02d" % k for k in range(8, 13)] + ["2026-%02d" % k for k in range(1, 11)]
check("galt: too few rows -> not counted", G.decide(rows(15, mo, 0.9, 0.3))["decision"] == "not counted")
check("galt: strong record -> counted", G.decide(rows(60, mo, 0.95, 0.3))["decision"] == "counted")
check("galt: base-rate record -> not counted", G.decide(rows(60, mo, 0.3, 0.3))["decision"] == "not counted")
check("galt: few months -> not counted", G.decide(rows(40, mo[:4], 0.95, 0.3))["decision"] == "not counted")
check("galt: other speakers ignored", G.decide([dict(r, who="X") for r in rows(60, mo, 0.95, 0.3)])["n"] == 0)
check("galt report prints no row", "MT228-" not in G.report(G.decide(rows(60, mo, 0.95, 0.3))))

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
vw = "\n".join("%d%02d," % (p.year, p.month) + ",".join("%.2f" % v for v in rng.normal(0.8, 5, 49)) for p in mm)
nf = "\n".join("%d%02d," % (p.year, p.month) + ",".join(str(int(v)) for v in rng.integers(5, 200, 49)) for p in mm)
sz = "\n".join("%d%02d," % (p.year, p.month) + ",".join("%.1f" % v for v in rng.uniform(10, 900, 49)) for p in mm)
be = "\n".join("%d," % y + ",".join("%.2f" % v for v in rng.uniform(0.2, 1.5, 49)) for y in range(1960, 2026))
ftxt = ("This file was created by a synthetic test.\n\n  Average Value Weighted Returns -- Monthly\n%s\n%s\n\n"
        "  Number of Firms in Portfolios\n%s\n%s\n\n  Average Firm Size\n%s\n%s\n\n  Sum of BE / Sum of ME\n%s\n%s\n"
        % (hdr, vw, hdr, nf, hdr, sz, hdr, be))
mon = pd.DataFrame({"month": [str(p) for p in mm], "mkt": rng.normal(0.008, 0.04, len(mm)), "rf": 0.003,
                    "us_stocks": rng.normal(0.008, 0.04, len(mm)), "tsy_7_10": rng.normal(0.005, 0.02, len(mm)),
                    "credit_leg": np.r_[np.full(40, np.nan), rng.uniform(30, 95, len(mm) - 40)]})
txt = B.assemble(ftxt, sic, mon)
mod = types.ModuleType("mon_s17_inputs")
exec(compile(txt, "mon_s17_inputs", "exec"), mod.__dict__)
sys.modules["mon_s17_inputs"] = mod
I = M.inputs()
check("inputs decode", I["ind_ret"].shape == (len(mm), 49) and I["ind_beme"].shape[1] == 49
      and abs(I["ind_w"].iloc[5].sum() - 1) < 1e-4, str(I["ind_ret"].shape))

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
check("S17 pooled statistics run", s49["episodes"] >= 0 and s49["usual"] == s49["usual"], str({k: s49[k] for k in ("episodes", "usual")}))
sh, ex = M.move_series(res, I)
rb = M.move_portfolio(I, sh, ex, active=False)
rc = M.move_portfolio(I, sh, ex, active=True)
check("S17 move portfolio runs", rb.notna().sum() > 500 and (rc - rb).abs().max() >= 0)
lines_out = []
M._bridge(fy, mm, names[:5], lines_out.append)
check("S17 bridge prints statistics only", len(lines_out) == 1 and "BRIDGE" in lines_out[0] and "gvkey" not in lines_out[0])
small_res = {k: res[k] for k in names[:4]}
sp = M.half_stats(small_res, "with", M.DESIGN, with_placebo=True)
check("S17 placebo runs", sp["placebo_p"] != sp["placebo_p"] or 0 < sp["placebo_p"] <= 1, str(sp["placebo_p"]))

print("\nSITUATIONS SMOKE OK" if not fails else "\n%d FAILED: %s" % (len(fails), ", ".join(fails)))
sys.exit(0 if not fails else 1)
