"""Smoke test of the situations RUNNER (macro/monitor/situations/inputs.py + runner.py; MONITOR_PROTOCOL.md 2.22 M1)
on an INVENTED raw store: no real return, score or forecast is read. Prints RUNNER SMOKE OK when every check passes.

    python3 tests/monitor_runner_smoke.py"""
import gzip
import io
import json
import os
import shutil
import sys
import tempfile
import zipfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from macro.monitor import registry as MR  # noqa: E402
from macro.monitor.situations import engine as E, inputs as IN, portfolio as P, runner as RU, spec as SP  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + name + (" (%s)" % detail if detail else ""))
    if not cond:
        fails.append(name)


rng = np.random.default_rng(7)
TMP = tempfile.mkdtemp(prefix="mon_runner_")
RAW = os.path.join(TMP, "raw")
OUT = os.path.join(TMP, "out")
for d in ("", "situations", "situations/french", "out", "monitor", "research"):
    os.makedirs(os.path.join(RAW, d), exist_ok=True)
MM = pd.period_range("1926-07", "2025-12", freq="M")
BD = pd.bdate_range("1960-01-04", "2025-12-31")
NAMES = ["Agric", "Food", "Soda", "Beer", "Smoke", "Toys", "Fun", "Books", "Hshld", "Clths", "Hlth", "MedEq", "Drugs",
         "Chems", "Rubbr", "Txtls", "BldMt", "Cnstr", "Steel", "FabPr", "Mach", "ElcEq", "Autos", "Aero", "Ships",
         "Guns", "Gold", "Mines", "Coal", "Oil", "Util", "Telcm", "PerSv", "BusSv", "Hardw", "Softw", "Chips", "LabEq",
         "Paper", "Boxes", "Trans", "Whlsl", "Rtail", "Meals", "Banks", "Insur", "RlEst", "Fin", "Other"]


def wcsv(name, idx, vals, sub=""):
    with open(os.path.join(RAW, sub, name), "w") as f:
        f.write("date,value\n")
        for d, v in zip(idx, vals):
            if v == v:
                f.write("%s,%.6f\n" % (d, v))


def mdates(per):
    return [str(p.to_timestamp().date()) for p in per]


# ---------------------------------------------------------------- invented raw store
ff = {str(p): {"Mkt-RF": float(rng.normal(0.006, 0.045)), "SMB": 0.0, "HML": 0.0, "RF": 0.003} for p in MM}
json.dump(ff, open(os.path.join(RAW, "FR_FF.json"), "w"))
ind = {str(p): {n: float(rng.normal(0.008, 0.06)) for n in NAMES} for p in MM}
json.dump(ind, open(os.path.join(RAW, "FR_IND.json"), "w"))
ETF_START = {"SPY": "1993-01", "IWM": "2000-05", "XLK": "1998-12", "XLF": "1998-12", "XLE": "1998-12", "XLV": "1998-12",
             "XLY": "1998-12", "XLP": "1998-12", "XLI": "1998-12", "XLB": "1998-12", "XLU": "1998-12", "XLRE": "2015-10",
             "XLC": "2018-06", "KBE": "2005-11", "TLT": "2002-07", "IEF": "2002-07", "SHY": "2002-07", "HYG": "2007-04",
             "VWEHX": "1980-01", "GLD": "2004-11", "DBC": "2006-02", "EFA": "2001-08", "EEM": "2003-04",
             "DX-Y.NYB": "1971-01"}
for sym, st in ETF_START.items():
    nm = sym.replace("-", "_").replace(".", "_")
    days = BD[BD >= pd.Timestamp(st + "-05")]
    lv = 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(days))))
    dfd = pd.Series(lv, index=days)
    wcsv("D_%s.csv" % nm, [str(d.date()) for d in days], lv, "situations")
    me = dfd.groupby(days.to_period("M")).last()                 # Yahoo monthly bar dated the 1st, close of the month
    if sym == "VWEHX":                                           # monthly file from 1985 only, daily from 1980 (S5)
        me = me[me.index >= pd.Period("1985-01", "M")]
    wcsv("Y_%s.csv" % nm, mdates(me.index), me.values, "situations")
gsp = 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(BD))))
wcsv("D__GSPC.csv", [str(d.date()) for d in BD], gsp, "research")
MY = pd.period_range("1953-04", "2025-12", freq="M")
for sid, lvl in (("GS20", 6.0), ("GS30", 6.5), ("GS10", 5.5), ("GS2", 4.5), ("GS1", 4.0), ("TB3MS", 4.0),
                 ("WTISPLC", 40.0), ("TWEXMMTH", 100.0)):
    y = np.clip(lvl + np.cumsum(rng.normal(0, 0.15, len(MY))), 0.2, None)
    if sid == "GS10":
        y[(MY >= pd.Period("1980-01", "M")) & (MY <= pd.Period("1984-12", "M"))] = 5.0     # flat: par return = y / 12
    if sid == "GS20":
        y[(MY >= pd.Period("1987-01", "M")) & (MY <= pd.Period("1993-09", "M"))] = np.nan   # GS30 fills (2.5)
    if sid == "GS2":
        y[MY < pd.Period("1976-06", "M")] = np.nan
    wcsv(sid + ".csv", mdates(MY), y, "situations")
for sid, lvl in (("DGS1", 4.0), ("DGS2", 4.5), ("DGS10", 5.5), ("DGS30", 6.0), ("DCOILWTICO", 40.0), ("DTWEXBGS", 100.0)):
    days = BD[BD >= pd.Timestamp("1976-06-01" if sid == "DGS2" else "1986-01-02" if sid == "DCOILWTICO"
                                 else "2006-01-02" if sid == "DTWEXBGS" else "1962-01-02")]
    y = np.clip(lvl + np.cumsum(rng.normal(0, 0.03, len(days))), 0.2, None)
    wcsv(sid + ".csv", [str(d.date()) for d in days], y, "situations")
gold = 35 * np.exp(np.cumsum(rng.normal(0.004, 0.04, len(MM))))
wcsv("GOLD.csv", mdates(MM), gold)
LB = BD[BD >= pd.Timestamp("1968-04-01")]                       # LBMA gold PM, daily (S2)
wcsv("LBMA_GOLD_PM.csv", [str(d.date()) for d in LB], 38 * np.exp(np.cumsum(rng.normal(0.0002, 0.01, len(LB)))),
     "situations")
wcsv("AQR_COMMOD.csv", mdates(MM[MM >= pd.Period("1960-01", "M")]),
     rng.normal(0.004, 0.04, int((MM >= pd.Period("1960-01", "M")).sum())))
for cc in IN.COUNTRIES:
    wcsv("IRLTLT01%sM156N.csv" % cc, mdates(MY[MY >= pd.Period("1960-01", "M")]),
         np.clip(7 + np.cumsum(rng.normal(0, 0.2, int((MY >= pd.Period("1960-01", "M")).sum()))), 0.1, None), "situations")
    if cc in ("GB", "DE", "JP"):                                 # index series (registered first choice)
        wcsv("CPALTT01%sM661N.csv" % cc, mdates(MY[MY >= pd.Period("1955-01", "M")]),
             50 * np.exp(np.cumsum(rng.normal(0.003, 0.003, int((MY >= pd.Period("1955-01", "M")).sum())))), "situations")
# Canada: FRED growth-rate copy ends 2010-12, OECD growth rate from 2005 fills after it; Australia: OECD quarterly only (S3)
CAF = MY[(MY >= pd.Period("1956-01", "M")) & (MY <= pd.Period("2010-12", "M"))]
wcsv("CPALTT01CAM659N.csv", mdates(CAF), 3 + np.cumsum(rng.normal(0, 0.2, len(CAF))), "research")
CAO = MY[MY >= pd.Period("2005-01", "M")]
wcsv("OECD_CPI_GY_CA.csv", mdates(CAO), 2 + np.cumsum(rng.normal(0, 0.2, len(CAO))), "situations")
QY = pd.period_range("1955Q1", "2025Q4", freq="Q")
wcsv("OECD_CPI_GY_AU_Q.csv", [str(q.to_timestamp().date()) for q in QY], 4 + np.cumsum(rng.normal(0, 0.3, len(QY))),
     "situations")


def fzip(name, sections):
    """sections: [(title, columns, index labels, 2-D values in percent)] -> French-style CSV in a zip."""
    s = io.StringIO()
    s.write("This file was created by an invented test.\n\n")
    for title, cols, keys, vals in sections:
        s.write("  %s\n,%s\n" % (title, ",".join(cols)))
        for k, row in zip(keys, vals):
            s.write("%s,%s\n" % (k, ",".join("%.4f" % v for v in row)))
        s.write("\n")
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr(name.replace(".zip", "").replace("_CSV", "") + ".csv", s.getvalue())
    open(os.path.join(RAW, "situations", "french", name), "wb").write(b.getvalue())


dkeys = [d.strftime("%Y%m%d") for d in BD]
mkeys = lambda per: ["%d%02d" % (p.year, p.month) for p in per]
fzip("F-F_Research_Data_Factors_daily_CSV.zip",
     [("", ["Mkt-RF", "SMB", "HML", "RF"], dkeys, np.c_[rng.normal(0.03, 1, (len(BD), 3)), np.full(len(BD), 0.015)])])
fzip("49_Industry_Portfolios_daily_CSV.zip",
     [("Average Value Weighted Returns -- Daily", NAMES, dkeys, rng.normal(0.03, 1.2, (len(BD), 49)))])
P6 = ["SMALL LoBM", "ME1 BM2", "SMALL HiBM", "BIG LoBM", "ME2 BM2", "BIG HiBM"]
fzip("6_Portfolios_2x3_CSV.zip", [("Average Value Weighted Returns -- Monthly", P6, mkeys(MM), rng.normal(1, 5, (len(MM), 6)))])
fzip("6_Portfolios_2x3_daily_CSV.zip", [("Average Value Weighted Returns -- Daily", P6, dkeys, rng.normal(0.04, 1, (len(BD), 6)))])
DV = pd.period_range("1990-07", "2025-12", freq="M")
fzip("Developed_ex_US_3_Factors_CSV.zip", [("", ["Mkt-RF", "SMB", "HML", "RF"], mkeys(DV),
                                            np.c_[rng.normal(0.5, 4.5, (len(DV), 3)), np.full(len(DV), 0.3)])])
DD = BD[BD >= pd.Timestamp("1990-07-02")]
fzip("Developed_ex_US_3_Factors_Daily_CSV.zip", [("", ["Mkt-RF", "SMB", "HML", "RF"], [d.strftime("%Y%m%d") for d in DD],
                                                  np.c_[rng.normal(0.02, 1, (len(DD), 3)), np.full(len(DD), 0.015)])])
EM = pd.period_range("1989-07", "2025-12", freq="M")
fzip("Emerging_5_Factors_CSV.zip", [("", ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "RF"], mkeys(EM),
                                     np.c_[rng.normal(0.6, 6, (len(EM), 5)), np.full(len(EM), 0.3)])])
CT = pd.period_range("1975-01", "2025-12", freq="M")
fzip("F-F_International_Countries_CSV.zip", [("Country market returns in US dollars",
                                              ["UK", "Germany", "Japan", "Canada", "Australia", "France", "Italy"],
                                              mkeys(CT), rng.normal(0.8, 5.5, (len(CT), 7)))])
lv = np.exp(np.cumsum(rng.normal(0.006, 0.03, 400)))
cm = {"version": "5.0.2", "months": [str(p) for p in pd.period_range("1992-01", periods=400, freq="M")],
      "derisk": {"backtest": {"curves": {"strategy": list(lv)}}}}
with gzip.open(os.path.join(RAW, "out", "compass.json.gz"), "wt") as f:
    json.dump(cm, f)

# invented board scores: S01 and S10 legs scored with persistent paths; every other indicator unscored (grey)
G = pd.period_range("1950-01", "2025-12", freq="M")
SC = pd.DataFrame(np.nan, index=G, columns=[i["id"] for i in MR.INDICATORS])
S = SP.load()
for sid in ("S01", "S10"):                 # one common persistent path per situation (mirrors flipped) + noise
    z = np.zeros(len(G))
    for t in range(1, len(G)):
        z[t] = 0.95 * z[t - 1] + rng.normal(0, 1)
    z = z / z.std()
    for lg in S[sid]["legs"]:
        for c, mir in lg:
            sc = np.clip(50 + 25 * (-z if mir else z) + rng.normal(0, 4, len(G)), 0, 100).round()
            sc[:120] = np.nan
            SC[c] = sc

# ---------------------------------------------------------------- 1. inputs, splices, facts (no outcome)
inp, sc_out, meta = RU.build_inputs(RAW, OUT, last="2025-12", scores=SC, log=lambda *a: None)
T, Mn, FD = inp.targets, inp.menu, inp.first_day
check("all registered targets built", set(T.columns) == set(SP.TARGETS.values()) - {"industry"} | {"commod"}
      or set(T.columns) >= {"spx", "tech", "small", "banks", "cons_disc", "energy", "tsy_long", "hy", "gold", "oil",
                             "dollar", "non_us", "em", "commod"}, str(list(T.columns)))
check("menu = the 2.13 list", set(Mn.columns) == {"us_stocks", "small", "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI",
                                                 "XLB", "XLU", "XLRE", "XLC", "non_us", "em", "tsy_1_3", "tsy_7_10",
                                                 "tsy_20", "tbills", "gold", "commod"}, str(list(Mn.columns)))
check("fund first month = first full month after the first trading day", inp.fund_start["us_stocks"] == "1993-02"
      and inp.fund_start["tsy_7_10"] == "2002-08" and inp.fund_start["XLRE"] == "2015-11", str(inp.fund_start))
iwm = IN.Src(RAW).etf_m("IWM").reindex(T.index)
p6 = IN.first_table(IN.french_tables(IN.Src(RAW).french_file("p6_m")), "M").iloc[:, :3].mean(axis=1) / 100
pre = T.index < pd.Period("2000-06", "M")
check("splice: IWM where it trades, French small average before (2.5)",
      np.allclose(T.loc[~pre & iwm.notna(), "small"], iwm[~pre & iwm.notna()])
      and np.allclose(T.loc[pre & (T.index >= pd.Period("1960-01", "M")), "small"],
                      p6.reindex(T.index[pre & (T.index >= pd.Period("1960-01", "M"))])))
flat = (Mn.index >= pd.Period("1980-02", "M")) & (Mn.index <= pd.Period("1984-12", "M"))
check("par bond: constant yield -> monthly return = yield / 12", np.allclose(Mn.loc[flat, "tsy_7_10"], 0.05 / 12))
check("par bond 20 years: GS30 fills where GS20 is missing", T.loc[pd.Period("1990-01", "M"), "tsy_long"] ==
      T.loc[pd.Period("1990-01", "M"), "tsy_long"])
fdd = IN.first_table(IN.french_tables(IN.Src(RAW).french_file("ff_d")), "D") / 100
m1 = pd.Period("1985-03", "M")
d1 = fdd[fdd.index.to_period("M") == m1].iloc[0]
check("first day before SPY = French daily market on the first trading day", abs(FD.at[m1, "us_stocks"] - (d1["Mkt-RF"] + d1["RF"])) < 1e-12)
spyd = IN.Src(RAW).etf_d("SPY")
m2 = pd.Period("2001-07", "M")
a_, b_ = spyd[spyd.index.to_period("M") == m2 - 1].iloc[-1], spyd[spyd.index.to_period("M") == m2].iloc[0]
check("first day with SPY = SPY close-to-close from the last day of the month", abs(FD.at[m2, "us_stocks"] - (b_ / a_ - 1)) < 1e-12)
check("first day: T-bills = RF / 21; gold before GLD missing (tallied)", abs(FD.at[m2, "tbills"] - Mn.at[m2, "tbills"] / 21) < 1e-15
      and np.isnan(FD.at[pd.Period("1990-01", "M"), "gold"]))
# ---- runner check corrections (monitor-1.1.2, CHECK_RUNNER)
y20 = IN.on_grid(IN.Src(RAW).monthly("GS20", carry=0), T.index)
y30 = IN.on_grid(IN.Src(RAW).monthly("GS30", carry=0), T.index)
r30, r20 = IN.par_monthly(y30, 20), IN.par_monthly(y20, 20)
j1, j2, j3 = pd.Period("1987-01", "M"), pd.Period("1993-10", "M"), pd.Period("1993-11", "M")
check("M2: splice months priced from ONE series (1987-01 and 1993-10 = GS30 return, 1993-11 = GS20 return)",
      abs(T.at[j1, "tsy_long"] - r30[j1]) < 1e-15 and abs(T.at[j2, "tsy_long"] - r30[j2]) < 1e-15
      and abs(T.at[j3, "tsy_long"] - r20[j3]) < 1e-15 and np.isnan(r20[j2]),
      "%s %s %s" % (T.at[j1, "tsy_long"], T.at[j2, "tsy_long"], T.at[j3, "tsy_long"]))
mixed = IN.par_price(y20[j2 + 0] / 100, y30[j2 - 1] / 100, 20 - 1 / 12) - 1 + y30[j2 - 1] / 1200 if y20[j2] == y20[j2] else None
check("M2: the old mixed-series value is not used at 1993-10", mixed is None or abs(mixed - T.at[j2, "tsy_long"]) > 1e-9)
vd = IN.Src(RAW).etf_d("VWEHX")
vme = vd.groupby(vd.index.to_period("M")).last()
vy = IN.Src(RAW).etf_m("VWEHX").reindex(T.index)
p82, p86 = pd.Period("1982-06", "M"), pd.Period("1986-06", "M")
check("S5: hy before the monthly file = VWEHX daily month-end to month-end; monthly file after",
      abs(T.at[p82, "hy"] - (vme[p82] / vme[p82 - 1] - 1)) < 1e-12 and abs(T.at[p86, "hy"] - vy[p86]) < 1e-15
      and T["hy"].first_valid_index() == pd.Period("1980-02", "M"), str(T["hy"].first_valid_index()))
lb = IN.Src(RAW).series("LBMA_GOLD_PM")
lme = lb.groupby(lb.index.to_period("M")).last()
gav = IN.on_grid(IN.Src(RAW).monthly("GOLD", carry=0), T.index)
p90, p60 = pd.Period("1990-05", "M"), pd.Period("1960-05", "M")
check("S2: gold = LBMA month-end PM where it has a return, the monthly-average file before",
      abs(T.at[p90, "gold"] - (lme[p90] / lme[p90 - 1] - 1)) < 1e-12 and abs(T.at[p60, "gold"] - (gav[p60] / gav[p60 - 1] - 1)) < 1e-12)
p76a, p76b = pd.Period("1976-06", "M"), pd.Period("1976-07", "M")
check("S6: tsy_1_3 has a return at 1976-06 (GS1-priced) and the GS2 return from 1976-07",
      Mn.at[p76a, "tsy_1_3"] == Mn.at[p76a, "tsy_1_3"] and abs(Mn.at[p76b, "tsy_1_3"] - IN.par_monthly(
          IN.on_grid(IN.Src(RAW).monthly("GS2", carry=0), T.index), 2)[p76b]) < 1e-15)
hd = pd.DataFrame({"a": [0.01, 0.02, 0.03, 0.04], "b": [0.0, np.nan, 0.01, 0.0]},
                  index=pd.DatetimeIndex(["1995-12-29", "1996-01-01", "1996-01-02", "1996-01-03"]))
fdh = IN.first_day_from_returns(hd, {pd.Period("1996-01", "M"): pd.Timestamp("1996-01-02"),
                                     pd.Period("1995-12", "M"): pd.Timestamp("1995-12-01")})
check("S4: a holiday row before the NYSE first day is compounded into the first-day return",
      abs(fdh.at[pd.Period("1996-01", "M"), "a"] - (1.02 * 1.03 - 1)) < 1e-15 and np.isnan(fdh.at[pd.Period("1996-01", "M"), "b"])
      and pd.Period("1995-12", "M") not in fdh.index)
ind_d = IN.first_day_from_returns(IN.Src(RAW).ftab("ind49_d", "D"), inp.first_days)
pN = pd.Period("1990-03", "M")
check("N1: sector first-day stand-in = mean of the industries with data (like board.proxy)",
      abs(FD.at[pN, "XLK"] - ind_d.loc[pN, ["Chips", "Hardw", "Softw"]].mean()) < 1e-15)
fs, fr = inp.foreign()
cpi_ca, src_ca = inp.foreign_cpi("CA")
cpi_au, src_au = inp.foreign_cpi("AU")
oca = IN.on_grid(IN.Src(RAW).monthly("OECD_CPI_GY_CA", lag=1), T.index)
fca = IN.on_grid(IN.Src(RAW).monthly("CPALTT01CAM659N", lag=1), T.index)
pc1, pc2 = pd.Period("2008-06", "M"), pd.Period("2015-06", "M")
check("S3: FRED growth rate where it has a value, the OECD equivalent after it; sources printed",
      cpi_ca[pc1] == fca[pc1] and cpi_ca[pc2] == oca[pc2] and "FRED CPALTT01CAM659N" in src_ca and "OECD" in src_ca, src_ca)
qa = IN.Src(RAW).series("OECD_CPI_GY_AU_Q")
check("S3: Australia quarterly OECD growth rate, quarter's last month + 1 month delay, carried 3 months",
      cpi_au[pd.Period("2000-04", "M")] == qa[pd.Timestamp("2000-01-01")] and cpi_au[pd.Period("2000-06", "M")] == qa[
          pd.Timestamp("2000-01-01")] and cpi_au[pd.Period("2000-07", "M")] == qa[pd.Timestamp("2000-04-01")]
      and "quarterly" in src_au, src_au)
check("foreign scores for 5 countries x 4 indicators", fs.shape[1] == 20 and all(fs[c].notna().sum() > 100 for c in fs.columns),
      str({c: int(fs[c].notna().sum()) for c in fs.columns[:4]}))
check("country returns found (layout: one column per country)", set(fr.columns) == set(IN.COUNTRIES) and fr.notna().sum().min() > 500)
check("non-US developed before 1990-07 = equal-weighted countries", abs(T.at[pd.Period("1985-01", "M"), "non_us"] -
      IN.Inputs(IN.Src(RAW), last="2025-12").intl_countries().loc[pd.Period("1985-01", "M")].mean()) < 1e-12)
for f_ in ("scores.csv.gz", "targets.csv", "menu.csv", "menu_first.csv", "fund_start.json", "foreign_scores.csv",
           "foreign_returns.csv", "compass_line.csv", "s17_monthly.csv", "s17_first_day.csv", "runner_facts.md", "manifest.json"):
    check("written: " + f_, os.path.exists(os.path.join(OUT, f_)))
facts_txt = open(os.path.join(OUT, "runner_facts.md")).read()
check("runner facts: foreign coverage per country (S3)", "## Foreign scores per country" in facts_txt
      and "| AU | OECD growth over 1 year (quarterly)" in facts_txt, facts_txt.split("## Foreign scores per country")[-1][:300])
check("runner facts: splice table, line starts, tally; no outcome", "## Splice table" in facts_txt and "| spx | SPY |" in facts_txt
      and "## First month with a line" in facts_txt and "hit" not in facts_txt.lower().replace("with a line", ""))
s17m = pd.read_csv(os.path.join(OUT, "s17_monthly.csv"))
s17f = pd.read_csv(os.path.join(OUT, "s17_first_day.csv"))
check("S17 MONTHLY_CSV / FIRST_DAY_CSV columns", list(s17m.columns) == ["month", "mkt", "rf", "us_stocks", "tsy_7_10", "credit_leg"]
      and list(s17f.columns[:5]) == ["month", "mkt", "rf", "us_stocks", "tsy_7_10"] and s17f.shape[1] == 54
      and s17m["credit_leg"].notna().sum() > 400)
check("nothing beyond the inputs was computed", not os.path.exists(os.path.join(OUT, "history.json")))

# ---------------------------------------------------------------- 2. truncation (2.22 M1 a)
from macro.monitor import board as BB  # noqa: E402
_orig = BB.compute
BB.compute = lambda raw, cut=None, asof=None: {"scores": SC if cut is None else SC[SC.index <= pd.Period(cut, "M")]}
logs = []
ok = RU.truncation(RAW, "2025-12", cuts=("1990-12-31", "2005-06-30", "2018-06-30"), log=logs.append)
check("truncation: series before each cut month unchanged (incl. rf and the S17 inputs, S1)", ok, "; ".join(logs)[:400])
s01c = [c for lg in S["S01"]["legs"][:1] for c, _ in lg]     # a cut board that differs in the credit leg's months
SCb = SC.copy()
SCb.loc[SCb.index >= pd.Period("2000-01", "M"), s01c[0]] = 0.0
BB.compute = lambda raw, cut=None, asof=None: {"scores": SC if cut is None else SCb[SCb.index <= pd.Period(cut, "M")]}
logs2 = []
ok2 = RU.truncation(RAW, "2025-12", cuts=("2005-06-30",), log=logs2.append)
check("truncation: a cut board with a different credit leg is caught in s17_monthly", not ok2 and "s17_monthly" in " ".join(logs2),
      " ".join(logs2)[:300])
BB.compute = _orig

# ---------------------------------------------------------------- 3. hand-worked k = 1 month (2.22 M1 c)
h_, r_ = RU.explain_month(Mn, FD, "2003-05", log=lambda *a: None)
check("explain-month: hand formula = run_portfolio", abs(h_ - r_) < 1e-12, "%.10f vs %.10f" % (h_, r_))

# ---------------------------------------------------------------- 4. CLI guard: outcomes only with the flag
try:
    RU.main(["--raw", RAW, "--out", OUT, "--skip-build", "--step", "history", "--galt", "not-counted"])
    check("CLI: --step without --run-outcomes refused", False)
except SystemExit as e:
    check("CLI: --step without --run-outcomes refused", "run-outcomes" in str(e))
check("CLI: still no outcome file", not os.path.exists(os.path.join(OUT, "history.json")))

# ---------------------------------------------------------------- 5. trigger facts and the outcome steps on INVENTED data
RU.facts(OUT, "not-counted", log=lambda *a: None)
tf = open(os.path.join(OUT, "trigger_facts.md")).read()
check("trigger facts written (S15, S16 dropped when Galt not counted)", "| S01 | with | design |" in tf and "| S15 |" not in tf)
H = RU.history(OUT, "not-counted", log=lambda *a: None)
check("history: main read-outs for every admitted situation", sorted(H["situations"]) == ["S%02d" % i for i in range(1, 15)])
x1 = H["situations"]["S01"]["main"]["with|design"]
check("history: S01 has episodes and a placebo", x1["episodes"] >= 5 and x1["placebo_p"] == x1["placebo_p"], str(x1["episodes"]))
check("history: move test at k = 1 with k = 0, one-month delay and 2x costs beside",
      H["moves"]["S01"].get("family") and {"k1_x1", "k0_x1", "m1_x1", "k1_x2"} <= set(H["moves"]["S01"]))
check("history: outside checks per country and pooled", any(k.startswith("S10|pooled|") for k in H["outside"])
      and any(k.startswith("S10|GB|") for k in H["outside"]))
check("history: misses and behaving line", len(H["misses"]) > 0 and "design" in H["situations"]["S01"]["bae"])
s17 = {"design": {"episodes": 12, "hits": 0, "usual": 0.25, "ci": [-0.25, -0.2], "placebo_p": 0.6},
       "second": {"episodes": 3, "hits": 1, "usual": 0.25, "ci": [-0.25, 0.75], "placebo_p": None}, "move_p_design": 0.9}
json.dump(s17, open(os.path.join(TMP, "s17.json"), "w"))
sel = RU.select(OUT, "not-counted", os.path.join(TMP, "s17.json"), log=lambda *a: None)
check("select: S17 in the families; its label by the cluster rule", sel["labels"]["S17|design"] == "shown not to work"
      and "S17" in sel["move_p_holm"])
sel2 = RU.select(OUT, "not-counted", None, s17_missing=True, log=lambda *a: None)
check("select: S17 missing after 60 days -> p = 1 in the family", sel2["move_p_holm"].get("S17") == 1.0)
json.dump(dict(sel, selected=[]), open(os.path.join(OUT, "selected.json"), "w"))
RU.portfolio(OUT, "not-counted", log=lambda *a: None)
pt = open(os.path.join(OUT, "portfolio.md")).read()
check("portfolio: zero selected -> out-of-sample reading 'not applicable' (G8)", P.NOT_APPLICABLE in pt
      and "shown not to work" not in pt.split("second k = 1")[1].split("\n")[0])
check("portfolio: Macro Compass frozen line printed, labelled", "Macro Compass 5.0.2 (tuned on the whole history: not a test)" in pt)
json.dump(dict(sel, selected=["S01", "S17"]), open(os.path.join(OUT, "selected.json"), "w"))
RU.portfolio(OUT, "not-counted", log=lambda *a: None)
check("portfolio: S17 selected -> WRDS port inputs written, local lines labelled without S17",
      os.path.exists(os.path.join(OUT, "port_states.csv")) and "WITHOUT S17" in open(os.path.join(OUT, "portfolio.md")).read())

# ---------------------------------------------------------------- 6. board scores must equal board_history.json
from macro.monitor import board as BB  # noqa: E402
_orig = BB.compute
fl = SC + 0.3                                         # floats that round back to the stored whole numbers
BB.compute = lambda raw, cut=None, asof=None: {"scores": fl}
hm = [p for p in G if p >= pd.Period("1975-01", "M")]
hist = {"version": "monitor-test", "months": [str(p) for p in hm],
        "score": {c: [None if pd.isna(SC.at[p, c]) else int(SC.at[p, c]) for p in hm] for c in SC.columns}}
hp = os.path.join(TMP, "board_history.json")
json.dump(hist, open(hp, "w"))
s_, m_ = RU.board_scores(RAW, hp, log=lambda *a: None)
check("board scores: full grid kept, equal to board_history.json, hash recorded", m_["mismatches"] == 0
      and s_.index[0] == G[0] and len(m_["board_history_sha256"]) == 64)
hist["score"]["baa"][100] = (hist["score"]["baa"][100] or 0) + 7
json.dump(hist, open(hp, "w"))
try:
    RU.board_scores(RAW, hp, log=lambda *a: None)
    check("board scores: a differing cell stops the runner", False)
except SystemExit as e:
    check("board scores: a differing cell stops the runner", "differ" in str(e))
BB.compute = _orig

shutil.rmtree(TMP, ignore_errors=True)
print("\nRUNNER SMOKE OK" if not fails else "\n%d FAILED: %s" % (len(fails), ", ".join(fails)))
sys.exit(0 if not fails else 1)
