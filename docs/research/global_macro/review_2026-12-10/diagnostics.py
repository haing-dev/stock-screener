"""Quant book review 2026-12-10: the cells as run (compute kernel; cells start in a folder beside the repo, so the
repo is ../stock-screener). Cell 2 failed on a column name and is kept as run; cell 3 is its corrected form. Cell 7
re-runs Q14 with the bond groups as registered (cell 6 had let three untraded spread columns into the 10-year group;
REVIEW.md quotes cell 7 for Q14). Registered list: REGISTRATION.md (Q1-Q15). Descriptive only."""
# ===== cell 1 =====
import pandas as pd, numpy as np, os, json
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 200)
B = "../stock-screener/gm/site_data/"
S = pd.read_csv(B + "series.csv"); S["month"] = pd.PeriodIndex(S["month"], freq="M"); S = S.set_index("month")
P = pd.read_csv(B + "positions.csv"); P["month"] = pd.PeriodIndex(P["month"], freq="M"); P = P.set_index("month")
D = pd.read_csv(B + "rules_detail.csv.gz"); D["month"] = pd.PeriodIndex(D["month"], freq="M")
MK = pd.read_csv(B + "rules_markets.csv")
ERAS = {"1975-89": ("1975-01", "1989-12"), "1990-2010": ("1990-01", "2010-12"), "2011-26": ("2011-01", "2026-09"), "all": ("1975-01", "2026-09")}
def sr(x):
    x = x.dropna(); return np.nan if len(x) < 12 or x.std() == 0 else x.mean() / x.std() * np.sqrt(12)
def dd(x):
    c = (1 + x.fillna(0)).cumprod(); return (c / c.cummax() - 1).min()
def uw(x):
    c = (1 + x.fillna(0)).cumprod(); u = (c < c.cummax()); n = m = 0
    for v in u: n = n + 1 if v else 0; m = max(m, n)
    return m
cols = ["book", "base", "trend", "carry", "econ", "value"]
print("series rows", len(S), S.index.min(), S.index.max(), "| non-missing:", S[cols].notna().sum().to_dict())
print("\nQ1 record by era (excess of cash; mean %/yr, vol %, Sharpe, worst fall %, longest months below high)")
rows = []
for e, (a, b) in ERAS.items():
    for c in cols:
        x = S.loc[a:b, c].dropna()
        rows.append((e, c, len(x), round(x.mean() * 1200, 2), round(x.std() * np.sqrt(12) * 100, 2), round(sr(x), 2), round(dd(x) * 100, 1), uw(x)))
Q1 = pd.DataFrame(rows, columns=["era", "line", "n", "mean", "vol", "SR", "maxfall", "underwater"])
print(Q1.pivot(index="line", columns="era", values="SR").loc[cols, list(ERAS)].to_string())
print(Q1[Q1.line == "book"].to_string(index=False))
print("\nQ1b Sharpe by 5-year block")
blk = {}
for y in range(1975, 2026, 5):
    a, b = "%d-01" % y, "%d-12" % (y + 4)
    blk["%d-%02d" % (y, (y + 4) % 100)] = {c: round(sr(S.loc[a:b, c]), 2) for c in cols}
print(pd.DataFrame(blk).to_string())
print("\nQ2 risk delivered vs 10% target")
x = S["book"]
rv = x.rolling(12).std() * np.sqrt(12)
for e, (a, b) in ERAS.items():
    r = rv.loc[a:b].dropna(); xx = x.loc[a:b]
    print("  %-9s vol %.1f%% | trailing-12m vol: median %.1f%%, share >15%% %.2f, share <6.7%% %.2f | skew %.2f, excess kurt %.2f" % (
        e, xx.std() * np.sqrt(12) * 100, r.median() * 100, (r > 0.15).mean(), (r < 0.067).mean(), xx.skew(), xx.kurt()))
w = x.nsmallest(10)
print("  ten worst months:", "; ".join("%s %.1f%%" % (k, v * 100) for k, v in w.items()))
for c in ["trend", "carry", "econ", "value"]:
    y = S[c].dropna(); wm = y.idxmin()
    print("  %-6s alone: vol %.1f%%, worst month %s %.1f%% = %.1f x its monthly std; months < -3 std: %d of %d" % (
        c, y.std() * np.sqrt(12) * 100, wm, y.min() * 100, y.min() / y.std(), int((y < -3 * y.std()).sum()), len(y)))
print("\nQ3 dependence on stocks (spx = US market excess return)")
for e, (a, b) in ERAS.items():
    j = S.loc[a:b, ["book", "spx"]].dropna()
    dn, up = j[j.spx < 0], j[j.spx >= 0]
    beta = lambda q: np.polyfit(q.spx, q.book, 1)[0]
    w20 = j.nsmallest(20, "spx")
    print("  %-9s corr %.2f beta %.2f | down-months beta %.2f (n %d), up-months beta %.2f | mean book in S&P's 20 worst months %.2f%% (S&P %.1f%%), positive in %d of 20" % (
        e, j.corr().iloc[0, 1], beta(j), beta(dn), len(dn), beta(up), w20.book.mean() * 100, w20.spx.mean() * 100, int((w20.book > 0).sum())))
for c in ["trend", "carry", "econ", "value"]:
    out = []
    for e, (a, b) in ERAS.items():
        j = S.loc[a:b, [c, "spx"]].dropna(); out.append("%s %.2f" % (e, j.corr().iloc[0, 1]))
    print("  %-6s corr with S&P: %s" % (c, " | ".join(out)))
# US 10-year note return from the detail file (r1 = the month's excess return)
b10 = D[D.market == "bd_us_10y"].set_index("month")["r1"]
for e, (a, b) in ERAS.items():
    j = pd.concat([S["book"], b10], axis=1).loc[a:b].dropna()
    if len(j) > 24:
        print("  %-9s book vs US 10y note: corr %.2f beta %.2f (n %d)" % (e, j.corr().iloc[0, 1], np.polyfit(j.r1, j.book, 1)[0], len(j)))
print("\nQ10 rolling 120-month Sharpe")
for c in cols:
    y = S[c]; r = (y.rolling(120).mean() / y.rolling(120).std() * np.sqrt(12)).dropna()
    below = r[r < 0.5]
    print("  %-6s start %.2f | max %.2f (%s) | end %.2f | first month below 0.5: %s | at 2010-12 %.2f, 2015-12 %.2f, 2020-12 %.2f" % (
        c, r.iloc[0], r.max(), r.idxmax(), r.iloc[-1], below.index[0] if len(below) else "never", r.get(pd.Period("2010-12", "M"), np.nan), r.get(pd.Period("2015-12", "M"), np.nan), r.get(pd.Period("2020-12", "M"), np.nan)))


# ===== cell 2 =====
D["cls"] = D.market.str[:2].replace({"st": "bd"})
print("detail rows", len(D), "| markets", D.market.nunique(), "| r1 present share by class:", D.groupby("cls").r1.apply(lambda s: round(s.notna().mean(), 2)).to_dict())
print("flags values:", D.flags.dropna().astype(str).value_counts().head(8).to_dict())
era_of = lambda m: "1975-89" if m <= pd.Period("1989-12", "M") else ("1990-2010" if m <= pd.Period("2010-12", "M") else "2011-26")
P["era"] = [era_of(m) for m in P.index]; D["era"] = [era_of(m) for m in D.month]
RULES = ["trend", "carry", "value", "econ"]; CLS = ["eq", "bd", "fx", "cm"]
print("\nQ5/Q7 in-book contribution %/yr by type of market and by rule, costs, by era (positions.csv)")
g = P.groupby("era")[["c_eq", "c_bd", "c_fx", "c_cm", "p_trend", "p_carry", "p_value", "p_econ", "costs", "caps"]].mean() * 1200
g["gross_c"] = g[["c_eq", "c_bd", "c_fx", "c_cm"]].sum(axis=1); g["gross_p"] = g[["p_trend", "p_carry", "p_value", "p_econ"]].sum(axis=1)
g["net_book"] = S.groupby([era_of(m) for m in S.index]).book.mean() * 1200
print(g.round(2).to_string())
print("  cost as share of before-cost return:", (g.costs / g.gross_c).round(2).to_dict())
print("  Sharpe of each class's in-book contribution by era:")
print(pd.DataFrame({e: {c: round(sr(P.loc[P.era == e, c]), 2) for c in ["c_eq", "c_bd", "c_fx", "c_cm", "p_trend", "p_carry", "p_value", "p_econ"]} for e in ["1975-89", "1990-2010", "2011-26"]}).to_string())
def enb(C):
    ev = np.linalg.eigvalsh(np.corrcoef(C.dropna().T.values)); ev = ev[ev > 0] / ev.sum(); return np.exp(-(ev * np.log(ev)).sum())
for e in ["1975-89", "1990-2010", "2011-26"]:
    q = P[P.era == e]
    a = q[["c_eq", "c_bd", "c_fx", "c_cm"]]; share = a.abs().div(a.abs().sum(axis=1), axis=0)
    volshare = (a.std() / a.std().sum()).round(2).to_dict()
    print("  %-9s effective bets: classes %.2f of 4, rules %.2f of 4 | months one class > half of |contribution|: %.2f | vol share by class %s | class corr eq-bd %.2f" % (
        e, enb(a), enb(q[["p_trend", "p_carry", "p_value", "p_econ"]]), (share.max(axis=1) > 0.5).mean(), volshare, a.corr().loc["c_eq", "c_bd"]))
print("\nQ5b gross exposure in risk units (sum |position x vol|) share by class and average, by era")
gx = D.assign(a=D.book.abs()).groupby(["era", "month", "cls"]).a.sum().unstack().fillna(0)
print((gx.groupby("era").mean()).round(3).to_string())
print("  net (signed) average by class:"); print(P.groupby("era")[["eq_net", "bd_net", "fx_net", "cm_net"]].mean().round(3).to_string())
print("  share of months net long:", P.groupby("era")[["eq_net", "bd_net", "fx_net", "cm_net"]].agg(lambda s: round((s > 0).mean(), 2)).to_dict())
D["ctry"] = D.market.map(MK.set_index("market").country)
us = D.assign(a=D.book.abs()).groupby(["era", "month"]).apply(lambda q: q.loc[q.ctry == "US", "a"].sum() / q.a.sum() if q.a.sum() > 0 else np.nan)
print("  US share of gross risk units by era:", us.groupby(level=0).mean().round(2).to_dict(), "| markets per class:", D.groupby("cls").market.nunique().to_dict(), "| US markets:", sorted(MK[MK.country == "US"].market))
print("\nQ6 one-way turnover a year in risk units by class (sum |change in position x vol| / 2 x 12) and ratio to average gross")
W = D.pivot(index="month", columns="market", values="book").fillna(0)
tv = W.diff().abs()
tvc = tv.T.groupby(lambda k: {"st": "bd"}.get(k[:2], k[:2])).sum().T
tvc["era"] = [era_of(m) for m in tvc.index]
t1 = tvc.groupby("era")[CLS].mean() * 12 / 2
print(t1.round(3).to_string()); print("  turnover / average gross (times a year):"); print((t1 / gx.groupby("era").mean()[CLS]).round(2).to_string())
print("\nQ7 correlation of the rules alone by era")
for e, (a, b) in ERAS.items():
    c = S.loc[a:b, RULES].corr()
    print("  %-9s trend-carry %.2f trend-econ %.2f trend-value %.2f carry-value %.2f carry-econ %.2f econ-value %.2f" % (e, c.loc["trend", "carry"], c.loc["trend", "econ"], c.loc["trend", "value"], c.loc["carry", "value"], c.loc["carry", "econ"], c.loc["econ", "value"]))
for a, b in (("trend", "carry"), ("trend", "value"), ("trend", "econ"), ("carry", "value")):
    q = D[[a, b, "era"]].dropna(); q = q[(q[a] != 0) & (q[b] != 0)]
    print("  opposite signs %s vs %s: %s" % (a, b, q.groupby("era").apply(lambda z: round((np.sign(z[a]) != np.sign(z[b])).mean(), 2)).to_dict()))
net = D.groupby(["era", "month"]).apply(lambda q: q.book.abs().sum() / q[RULES].abs().sum().sum())
print("  book gross / sum of the rules' gross (1 = no netting):", net.groupby(level=0).mean().round(2).to_dict())
print("\nQ8 months the book lost more than 5.8%: contribution by class and rule (%), top holdings")
bad = S.index[S.book < -0.058]
for m in bad:
    r = P.loc[m]
    print("  %s book %.1f%% | eq %.1f bd %.1f fx %.1f cm %.1f | trend %.1f carry %.1f value %.1f econ %.1f | costs %.2f | prior-month top: %s" % (
        m, S.book[m] * 100, r.c_eq * 100, r.c_bd * 100, r.c_fx * 100, r.c_cm * 100, r.p_trend * 100, r.p_carry * 100, r.p_value * 100, r.p_econ * 100, r.costs * 100,
        ", ".join(str(P.loc[m - 1, "top%d" % i]) for i in (1, 2, 3))))
for m in ("2020-03", "1999-01", "1987-10"):
    mm = pd.Period(m, "M"); q = D[D.month == mm - 1].set_index("market")
    print("  %s econ positions entering (risk units), largest 6: %s | carry largest 4: %s" % (m, q.econ.abs().nlargest(6).index.map(lambda k: "%s %+.3f" % (k, q.econ[k])).tolist(), q.carry.abs().nlargest(4).index.map(lambda k: "%s %+.3f" % (k, q.carry[k])).tolist()))
    print("     book in-book that month: econ %.2f%% carry %.2f%% | econ alone %.1f%% carry alone %.1f%%; econ alone gross risk units entering %.2f vs its median %.2f" % (
        P.loc[mm, "p_econ"] * 100, P.loc[mm, "p_carry"] * 100, S.econ[mm] * 100, S.carry[mm] * 100, q.econ.abs().sum(), D.groupby("month").econ.apply(lambda s: s.abs().sum()).median()))
print("\nQ9 trend signal churn")
T = D.pivot(index="month", columns="market", values="s_trend")
sg = np.sign(T); ch = (sg != sg.shift(1)) & sg.notna() & sg.shift(1).notna()
print("  share of market-months the trend score changes sign (incl. to/from zero):", {e: round(ch[[era_of(m) == e for m in ch.index]].sum().sum() / sg[[era_of(m) == e for m in sg.index]].notna().sum().sum(), 3) for e in ["1975-89", "1990-2010", "2011-26"]})
vals = T.stack().round(4).value_counts(normalize=True).sort_index(); print("  distribution of the score:", {round(k, 2): round(v, 2) for k, v in vals.items()})
runs = []
for k in sg.columns:
    s = sg[k].dropna(); 
    if len(s) < 24: continue
    r = (s != s.shift()).cumsum(); runs += list(s.groupby(r).size())
print("  median months a sign is held: %.0f, mean %.1f" % (np.median(runs), np.mean(runs)))


# ===== cell 3 =====
D["cls"] = D.market.str[:2].replace({"st": "bd"})
print("flags values:", D["flags"].dropna().astype(str).value_counts().head(6).to_dict())
dirn = D.groupby("market").r1.apply(lambda s: s.dropna().abs().isin([0, 1]).mean())
print("markets whose r1 is mostly a direction only (masked):", dirn[dirn > 0.2].round(2).to_dict())
era_of = lambda m: "1975-89" if m <= pd.Period("1989-12", "M") else ("1990-2010" if m <= pd.Period("2010-12", "M") else "2011-26")
P["era"] = [era_of(m) for m in P.index]; D["era"] = [era_of(m) for m in D.month]
RULES = ["trend", "carry", "value", "econ"]; CLS = ["eq", "bd", "fx", "cm"]; E3 = ["1975-89", "1990-2010", "2011-26"]
print("\nQ5/Q7 in-book contribution %/yr by type of market and by rule, costs, by era (positions.csv)")
g = P.groupby("era")[["c_eq", "c_bd", "c_fx", "c_cm", "p_trend", "p_carry", "p_value", "p_econ", "costs", "caps"]].mean() * 1200
g["gross_c"] = g[["c_eq", "c_bd", "c_fx", "c_cm"]].sum(axis=1); g["gross_p"] = g[["p_trend", "p_carry", "p_value", "p_econ"]].sum(axis=1)
g["net_book"] = S.groupby([era_of(m) for m in S.index]).book.mean() * 1200
print(g.round(2).to_string())
print("  cost as share of before-cost return:", (g.costs / g.gross_c).round(2).to_dict())
print("  Sharpe of each in-book contribution by era:")
print(pd.DataFrame({e: {c: round(sr(P.loc[P.era == e, c]), 2) for c in ["c_eq", "c_bd", "c_fx", "c_cm", "p_trend", "p_carry", "p_value", "p_econ"]} for e in E3}).to_string())
def enb(C):
    ev = np.linalg.eigvalsh(np.corrcoef(C.dropna().T.values)); ev = ev[ev > 0] / ev.sum(); return np.exp(-(ev * np.log(ev)).sum())
for e in E3:
    q = P[P.era == e]
    a = q[["c_eq", "c_bd", "c_fx", "c_cm"]]; share = a.abs().div(a.abs().sum(axis=1), axis=0)
    print("  %-9s effective bets: classes %.2f of 4, rules %.2f of 4 | months one class > half of |contribution|: %.2f | vol share by class %s | corr eq-bd %.2f" % (
        e, enb(a), enb(q[["p_trend", "p_carry", "p_value", "p_econ"]]), (share.max(axis=1) > 0.5).mean(), (a.std() / a.std().sum()).round(2).to_dict(), a.corr().loc["c_eq", "c_bd"]))
print("\nQ5b gross exposure in risk units (sum |position x vol|) by class, by era")
gx = D.assign(a=D.book.abs()).groupby(["era", "month", "cls"]).a.sum().unstack().fillna(0)
gxm = gx.groupby(level=0).mean(); print(gxm.round(3).to_string())
print("  net (signed) average by class:"); print(P.groupby("era")[["eq_net", "bd_net", "fx_net", "cm_net"]].mean().round(3).to_string())
print("  share of months net long:", {c: P.groupby("era")[c].apply(lambda s: round((s > 0).mean(), 2)).to_dict() for c in ["eq_net", "bd_net", "fx_net", "cm_net"]})
D["ctry"] = D.market.map(MK.set_index("market").country)
tot = D.assign(a=D.book.abs()).groupby(["era", "month"]).a.sum(); usg = D[D.ctry == "US"].assign(a=lambda q: q.book.abs()).groupby(["era", "month"]).a.sum()
print("  US share of gross risk units by era:", (usg / tot).groupby(level=0).mean().round(2).to_dict(), "| markets per class:", D.groupby("cls").market.nunique().to_dict(), "| US markets:", sorted(MK[MK.country == "US"].market))
print("\nQ6 one-way turnover a year in risk units by class and ratio to average gross")
W = D.pivot(index="month", columns="market", values="book").fillna(0)
tv = W.diff().abs(); cl = pd.Series({k: {"st": "bd"}.get(k[:2], k[:2]) for k in tv.columns})
tvc = pd.DataFrame({c: tv[cl.index[cl == c]].sum(axis=1) for c in CLS}); tvc["era"] = [era_of(m) for m in tvc.index]
t1 = tvc.groupby("era")[CLS].mean() * 12 / 2
print(t1.round(3).to_string()); print("  turnover / average gross (times a year):"); print((t1 / gxm[CLS]).round(2).to_string())
print("\nQ7 correlation of the rules alone by era")
for e, (a, b) in ERAS.items():
    c = S.loc[a:b, RULES].corr()
    print("  %-9s trend-carry %.2f trend-econ %.2f trend-value %.2f carry-value %.2f carry-econ %.2f econ-value %.2f" % (e, c.loc["trend", "carry"], c.loc["trend", "econ"], c.loc["trend", "value"], c.loc["carry", "value"], c.loc["carry", "econ"], c.loc["econ", "value"]))
for a, b in (("trend", "carry"), ("trend", "value"), ("trend", "econ"), ("carry", "value")):
    q = D[[a, b, "era"]].dropna(); q = q[(q[a] != 0) & (q[b] != 0)]
    print("  opposite signs %s vs %s: %s" % (a, b, {e: round((np.sign(q.loc[q.era == e, a]) != np.sign(q.loc[q.era == e, b])).mean(), 2) for e in E3}))
rg = D.assign(b=D.book.abs(), r=D[RULES].abs().sum(axis=1)).groupby(["era", "month"])[["b", "r"]].sum()
print("  book gross / sum of the rules' gross (1 = no netting):", (rg.b / rg.r).groupby(level=0).mean().round(2).to_dict())
print("\nQ8 months the book lost more than 5.8%: contribution by class and rule (%)")
for m in S.index[S.book < -0.058]:
    r = P.loc[m]
    print("  %s book %.1f%% | eq %.1f bd %.1f fx %.1f cm %.1f | trend %.1f carry %.1f value %.1f econ %.1f | costs %.2f | held: %s" % (
        m, S.book[m] * 100, r.c_eq * 100, r.c_bd * 100, r.c_fx * 100, r.c_cm * 100, r.p_trend * 100, r.p_carry * 100, r.p_value * 100, r.p_econ * 100, r.costs * 100,
        ", ".join(str(P.loc[m - 1, "top%d" % i]) for i in (1, 2, 3))))
eg = D.assign(a=D.econ.abs()).groupby("month").a.sum()
for m in ("2020-03", "1999-01", "1987-10"):
    mm = pd.Period(m, "M"); q = D[D.month == mm - 1].set_index("market")
    f = lambda col, n: ["%s %+.3f" % (k, q[col][k]) for k in q[col].abs().nlargest(n).index]
    print("  %s entering positions (risk units): econ %s | carry %s" % (m, f("econ", 6), f("carry", 4)))
    print("     in-book that month: econ %.2f%% carry %.2f%% trend %.2f%% | alone: econ %.1f%% carry %.1f%% trend %.1f%% | econ gross entering %.3f vs median %.3f, max %.3f" % (
        P.loc[mm, "p_econ"] * 100, P.loc[mm, "p_carry"] * 100, P.loc[mm, "p_trend"] * 100, S.econ[mm] * 100, S.carry[mm] * 100, S.trend[mm] * 100, eg[mm - 1], eg.median(), eg.max()))
print("\nQ9 trend signal churn")
T = D.pivot(index="month", columns="market", values="s_trend"); sg = np.sign(T)
ch = (sg != sg.shift(1)) & sg.notna() & sg.shift(1).notna()
er = pd.Series([era_of(m) for m in sg.index], index=sg.index)
print("  share of market-months the trend score changes sign:", {e: round(ch[er == e].sum().sum() / (sg.notna() & sg.shift(1).notna())[er == e].sum().sum(), 3) for e in E3})
vals = T.stack().round(2).value_counts(normalize=True).sort_index(); print("  distribution of the score:", {k: round(v, 2) for k, v in vals.items()})
runs = []
for k in sg.columns:
    s = sg[k].dropna()
    if len(s) >= 24: runs += list(s.groupby((s != s.shift()).cumsum()).size())
print("  months a sign is held: median %.0f, mean %.1f" % (np.median(runs), np.mean(runs)))


# ===== cell 4 =====
import sys, os, time, pickle, warnings
warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True
REPO = os.path.abspath("../stock-screener")
if REPO not in sys.path: sys.path.insert(0, REPO)
t0 = time.time()
from gm import panel as GP, daily as GD, signals as GS, execution as EX, config as CF, book as BK
print("RD", GP.RD, os.path.isdir(GP.RD), "| OUT", GP.OUT)
R, _src, _flag, _rf = GP.build()
print("panel", R.shape, R.index.min(), R.index.max(), "| %.0fs" % (time.time() - t0))
Dy = GD.build()
print("daily", None if Dy is None else Dy.shape, "| %.0fs" % (time.time() - t0))
Sg = {"E": GS.econ_scores(R), "C": GS.carry_values(R), "V": GS.value_values(R)}
cfg = CF.A1_INCUMBENT
days = EX.nyse_days(seal=None)
bk = EX.run_k1(R, cfg, Dy, Sg, days, seal=None)
print("keys", sorted(bk.keys()), "| %.0fs" % (time.time() - t0))
net = bk["net"].dropna()
ref = S["book"]
j = pd.concat([net.rename("cloud"), ref], axis=1).dropna()
print("months", len(net), net.index.min(), net.index.max(), "| corr with series.csv book: all %.4f, 1975-2010 %.4f, 2011+ %.4f | mean abs diff %.5f" % (
    j.corr().iloc[0, 1], j.loc[:"2010-12"].corr().iloc[0, 1], j.loc["2011-01":].corr().iloc[0, 1], (j.cloud - j.book).abs().mean()))
CACHE = os.path.join(os.environ.get("CS_WORKDIR", "/root/claude-science-work/claude-042486f3"), ".cache"); os.makedirs(CACHE, exist_ok=True)
pickle.dump({"R": R, "bk": {k: bk[k] for k in ("pos", "gross", "net", "vol", "cost", "turnover", "fam_pos", "blocks") if k in bk}}, open(os.path.join(CACHE, "gm_frozen_run.pkl"), "wb"))
print("saved")


# ===== cell 5 =====
cap_store = {}
_orig_finish = BK._finish
def _spy(R_, cost_mult, cfg_, T, R_earn, pos_fix, total, by_fam, blocks, active, vol, check=True):
    cap_store.update(dict(R=R_, R_earn=R_earn, total=total, by_fam=by_fam, active=active, vol=vol))
    return _orig_finish(R_, cost_mult, cfg_, T, R_earn, pos_fix, total, by_fam, blocks, active, vol, check)
BK._finish = _spy
try:
    bk2 = EX.run_k1(R, cfg, Dy, Sg, days, seal=None)
finally:
    BK._finish = _orig_finish
c = cap_store; Rm = c["R"]; RE = c["R_earn"] if c["R_earn"] is not None else Rm; RE = RE.reindex(index=Rm.index, columns=Rm.columns)
total, vol, active = c["total"], c["vol"], c["active"]
raw = (total.shift(1) * Rm.fillna(0)).sum(axis=1).where(active)
s = (0.10 / (raw.rolling(36, min_periods=24).std() * np.sqrt(12))).shift(1)
p0 = total.mul(s, axis=0); capm = (0.10 * 0.10 * 3) / vol
p1 = p0.clip(lower=-capm, upper=capm); g = p1.abs().sum(axis=1); gf = (5.0 / g).clip(upper=1); p2 = p1.mul(gf, axis=0)
print("rebuild check: max |p2 - engine pos| = %.2e" % (p2 - bk2["pos"]).abs().max().max())
ok = active & s.notna()
st = {"before caps": (p0.shift(1) * RE).sum(axis=1, min_count=1).where(ok), "after market caps": (p1.shift(1) * RE).sum(axis=1, min_count=1).where(ok), "final": (p2.shift(1) * RE).sum(axis=1, min_count=1).where(ok)}
era3 = {"1975-89": ("1975-01", "1989-12"), "1990-2010": ("1990-01", "2010-12"), "2011-26": ("2011-01", "2026-09")}
clsof = lambda k: {"st": "bd"}.get(k[:2], k[:2])
print("\nQ11 where the risk target is lost")
for e, (a, b) in era3.items():
    atcap = ((p0.abs() > capm) & (p0 != 0)).loc[a:b].sum().sum() / (p0 != 0).loc[a:b].sum().sum()
    gb = (g.loc[a:b] > 5.0)
    vv = {k: v.loc[a:b].std() * np.sqrt(12) * 100 for k, v in st.items()}
    gn = p2.abs().loc[a:b].T.groupby(clsof).sum().T.mean()
    print("  %-9s scaler mean %.2f median %.2f | market-months at the cap %.3f | gross cap binds in %.2f of months, mean scale-down when binding %.2f | gross notional mean %.2f (max %.2f): %s" % (
        e, s.loc[a:b].mean(), s.loc[a:b].median(), atcap, gb.mean(), gf.loc[a:b][gb].mean() if gb.any() else 1.0, p2.abs().sum(axis=1).loc[a:b].mean(), p2.abs().sum(axis=1).loc[a:b].max(), gn.round(2).to_dict()))
    print("            volatility %%/yr: before caps %.1f | after market caps %.1f | final %.1f | raw unscaled book x mean scaler %.1f" % (vv["before caps"], vv["after market caps"], vv["final"], raw.loc[a:b].std() * np.sqrt(12) * 100 * s.loc[a:b].mean()))
rawv = raw.rolling(36, min_periods=24).std() * np.sqrt(12)
print("  unscaled book: trailing 36m vol at 2010-12 %.4f, 2015-12 %.4f, 2020-12 %.4f, 2026-09 %.4f | realised vol of raw by era: %s" % (rawv["2010-12"], rawv["2015-12"], rawv["2020-12"], rawv["2026-09"], {e: round(raw.loc[a:b].std() * np.sqrt(12), 4) for e, (a, b) in era3.items()}))
top = p2.abs().loc["2011-01":"2026-09"].mean().nlargest(8); print("  largest average notional 2011-26:", {k: round(v, 2) for k, v in top.items()})
print("  share of gross notional in 2y/5y notes (st_ and bd_*_2y, _5y):", {e: round((p2.abs()[[k for k in p2.columns if k.startswith("st_") or k.endswith("_2y") or k.endswith("_5y")]].sum(axis=1) / p2.abs().sum(axis=1)).loc[a:b].mean(), 2) for e, (a, b) in era3.items()})

print("\nQ12 risk read from the positions held (covariance) vs from past P&L")
cols = list(p2.columns); idx = Rm.index
pred = pd.Series(np.nan, index=idx)
Xall = Rm[cols]
for i in range(60, len(idx)):
    w = p2.iloc[i].fillna(0).values
    if not np.any(w): continue
    win = Xall.iloc[i - 59:i + 1]
    C = win.corr(min_periods=24).fillna(0).values.copy(); np.fill_diagonal(C, 1.0)
    C = 0.5 * C + 0.5 * np.eye(len(cols))
    d = vol.iloc[i].reindex(cols).fillna(0).values
    x = w * d
    pred.iloc[i] = np.sqrt(max(x @ C @ x, 0))
net = bk2["net"]; grs = bk2["gross"]
z = (grs / (pred.shift(1) / np.sqrt(12))); z0 = grs / (0.10 / np.sqrt(12))
for e, (a, b) in era3.items():
    pe = pred.loc[a:b].dropna(); ze = z.loc[a:b].dropna(); z0e = z0.loc[a:b].dropna()
    print("  %-9s predicted vol %%: mean %.1f median %.1f p10 %.1f p90 %.1f | realised/predicted: std of z %.2f (1 = calibrated), kurt %.1f, min %.1f | engine's method (always 10%%): std %.2f, kurt %.1f, min %.1f" % (
        e, pe.mean() * 100, pe.median() * 100, pe.quantile(0.1) * 100, pe.quantile(0.9) * 100, ze.std(), ze.kurt(), ze.min(), z0e.std(), z0e.kurt(), z0e.min()))
fw = grs.rolling(12).std().shift(-12) * np.sqrt(12)
jj = pd.concat([pred.rename("p"), fw.rename("f")], axis=1).loc["1975-01":"2025-09"].dropna()
q = pd.qcut(jj.p, 5, labels=False)
print("  next-12-month realised vol by fifth of the prediction (low to high): %s | rank corr %.2f" % ([round(jj.f[q == k].mean() * 100, 1) for k in range(5)], jj.corr(method="spearman").iloc[0, 1]))
for e, (a, b) in era3.items():
    j2 = jj.loc[a:b]
    if len(j2) > 30: print("     %-9s rank corr prediction vs next-12m realised %.2f" % (e, j2.corr(method="spearman").iloc[0, 1]))
print("  entering the ten worst months (predicted vol %, return in predicted monthly std):", "; ".join("%s %.1f%% %.1f" % (m, pred[m - 1] * 100, z[m]) for m in grs.loc["1975-01":"2026-09"].nsmallest(10).index))
print("  share of months with |z| > 3: positions-based %.3f, engine's %.3f (normal: 0.003)" % ((z.loc["1975-01":"2026-09"].abs() > 3).mean(), (z0.loc["1975-01":"2026-09"].abs() > 3).mean()))

print("\nQ13 what is traded (one-way notional turnover a year and cost by family; before netting across families)")
ow = pd.Series({k: BK.cost_bp(k)[0] / 1e4 for k in cols}); fam = bk2["fam_pos"]
grp = {}
for f, v in fam.items():
    key = "econ" if f.startswith("econ") else f.split("_")[0]
    grp[key] = grp.get(key, 0) + v.reindex(columns=cols).fillna(0)
print("  families:", sorted(grp))
for e, (a, b) in era3.items():
    line = []
    for f, v in grp.items():
        tr = v.diff().abs().loc[a:b]
        line.append("%s turn %.1f cost %.2f%%" % (f, tr.sum(axis=1).mean() * 12 / 2, (tr * ow).sum(axis=1).mean() * 1200))
    bt = p2.diff().abs().loc[a:b]
    print("  %-9s %s | book after netting: turn %.1f, trade cost %.2f%%/yr, total cost incl. rolls and borrow %.2f%%/yr" % (e, " | ".join(line), bt.sum(axis=1).mean() * 12 / 2, (bt * ow).sum(axis=1).mean() * 1200, bk2["cost"].loc[a:b].mean() * 1200))
    byc = (bt * ow).T.groupby(clsof).sum().T.mean() * 1200
    print("            trade cost by class %%/yr: %s | turnover by class: %s" % (byc.round(2).to_dict(), (bt.T.groupby(clsof).sum().T.mean() * 6).round(2).to_dict()))
cfg312 = CF.variant(cfg, name="diag-trend-3-12", trend=dict(cfg["trend"], horizons=(3, 12)))
b3 = EX.run_k1(R, cfg312, Dy, Sg, days, seal=None)
for e, (a, b) in era3.items():
    print("  %-9s Trend with the 1-month reading removed (costs only): book turnover %.1f -> %.1f a year, cost %.2f -> %.2f %%/yr" % (
        e, bk2["turnover"].loc[a:b].mean() * 6, b3["turnover"].loc[a:b].mean() * 6, bk2["cost"].loc[a:b].mean() * 1200, b3["cost"].loc[a:b].mean() * 1200))


# ===== cell 6 =====
def peer(k):
    if k.startswith("eq_"): return "eq"
    if k.startswith("fx_"): return "fx"
    if k.startswith("cm_"): return "cm"
    if k.startswith("st_") and k.endswith("_2y") or k == "bd_us_2y": return "n2"
    if k.endswith("_5y"): return "n5"
    return "b10"
pg = pd.Series({k: peer(k) for k in cols}); print("peer groups:", pg.value_counts().to_dict(), "| n2:", list(pg.index[pg == "n2"]), "| n5:", list(pg.index[pg == "n5"]))
V = vol.reindex(columns=cols)
rel = pd.DataFrame(index=V.index, columns=cols, dtype=float)
for gname in pg.unique():
    cc = list(pg.index[pg == gname]); med = V[cc].median(axis=1)
    rel[cc] = V[cc].div(med, axis=0)
held = p2.abs() > 0
pinned = (rel < 0.5) & held
contrib = (p2.shift(1) * RE)            # per-market gross contribution, month t
onew = pd.Series({k: BK.cost_bp(k)[0] / 1e4 for k in cols}); rolls = pd.Series({k: BK.cost_bp(k)[1] for k in cols})
mcost = (p2.diff().abs() * onew + p2.abs() * onew * 2 * rolls / 12).shift(1)   # cost charged against month t (lag 1)
print("\nQ14 pinned markets (sizing vol below half the peer-group median, with a position)")
for e, (a, b) in era3.items():
    pm = pinned.loc[a:b]; sh = pm.sum() / held.loc[a:b].sum().replace(0, np.nan)
    top = sh.dropna().nlargest(7)
    pn = (p2.abs().where(pinned)).sum(axis=1).loc[a:b].mean(); tot = p2.abs().sum(axis=1).loc[a:b].mean()
    pc = contrib.where(pinned.shift(1).fillna(False)).sum(axis=1).loc[a:b]; pk = mcost.where(pinned.shift(1).fillna(False)).sum(axis=1).loc[a:b]
    print("  %-9s share of held market-months pinned %.3f | notional in them %.2f of %.2f | gross P&L %.2f%%/yr, own costs %.2f%%/yr | most often: %s" % (
        e, pm.sum().sum() / held.loc[a:b].sum().sum(), pn, tot, pc.mean() * 1200, pk.mean() * 1200, {k: round(v, 2) for k, v in top.items()}))
worst10 = bk2["gross"].loc["1975-01":"2026-09"].nsmallest(10).index
for m in worst10:
    pinm = pinned.loc[m - 1]; cm_ = contrib.loc[m]
    big = cm_.nsmallest(3)
    print("  %s book %.1f%% | from pinned markets %.2f%% (%s) | three largest losers: %s" % (m, bk2["gross"][m] * 100, cm_[pinm].sum() * 100, ",".join(pinm.index[pinm][:6]), ", ".join("%s %.2f%% (vol/peer %.2f, notional %.2f)" % (k, v * 100, rel.loc[m - 1, k], p2.loc[m - 1, k]) for k, v in big.items())))
zz = (RE / (V.shift(1) / np.sqrt(12))).where(held.shift(1).fillna(False)).loc["1975-01":"2026-09"]
st_ = zz.stack(); wl = (st_ * np.sign(p2.shift(1).stack().reindex(st_.index))).nsmallest(15)
print("  15 largest one-month losses of a held market in units of its own sizing vol (signed by the position):")
print("   ", "; ".join("%s %s %.1f (vol/peer %.2f, loss %.2f%% of capital)" % (m, k, v, rel.loc[m - 1, k], contrib.loc[m, k] * 100) for (m, k), v in wl.items()))
print("  share of those 15 that were pinned (vol/peer < 0.5): %.2f; share with vol/peer < 0.75: %.2f | base rate among held market-months: <0.5 %.3f, <0.75 %.3f" % (
    np.mean([rel.loc[m - 1, k] < 0.5 for (m, k) in wl.index]), np.mean([rel.loc[m - 1, k] < 0.75 for (m, k) in wl.index]), ((rel < 0.5) & held).sum().sum() / held.sum().sum(), ((rel < 0.75) & held).sum().sum() / held.sum().sum()))
print("\nQ15 cost of holding per unit of risk (Sharpe units a year) = annual cost of the position / (|position| x sizing vol)")
riskpos = (p2.abs() * V)
cpr = (mcost.shift(-1) * 12) / riskpos.where(riskpos > 0)
for e, (a, b) in era3.items():
    med = cpr.loc[a:b].median()
    hi2 = med[med > 0.20].sort_values(ascending=False); hi1 = med[(med > 0.10) & (med <= 0.20)].sort_values(ascending=False)
    sel = list(med[med > 0.10].index)
    net_sel = (contrib[sel].sum(axis=1) - mcost[sel].sum(axis=1)).loc[a:b]; gr_sel = contrib[sel].sum(axis=1).loc[a:b]
    print("  %-9s median over markets %.3f | above 0.20: %s | 0.10-0.20: %s" % (e, med.median(), {k: round(v, 2) for k, v in hi2.items()}, {k: round(v, 2) for k, v in hi1.items()}))
    print("            markets above 0.10 together: gross %.2f%%/yr, costs %.2f%%/yr, net %.2f%%/yr | share of book notional %.2f | share of book cost %.2f" % (
        gr_sel.mean() * 1200, mcost[sel].sum(axis=1).loc[a:b].mean() * 1200, net_sel.mean() * 1200, (p2[sel].abs().sum(axis=1) / p2.abs().sum(axis=1)).loc[a:b].mean(), mcost[sel].sum(axis=1).loc[a:b].sum() / mcost.sum(axis=1).loc[a:b].sum()))
bycls_net = {}
for e, (a, b) in era3.items():
    nn = (contrib - mcost).loc[a:b]
    bycls_net[e] = (nn.T.groupby(lambda k: pg[k]).sum().T.mean() * 1200).round(2).to_dict()
print("  net contribution %/yr by peer group:", bycls_net)
print("  JGB 2y alone: gross / cost %/yr by era:", {e: (round(contrib["st_jp_2y"].loc[a:b].mean() * 1200, 2), round(mcost["st_jp_2y"].loc[a:b].mean() * 1200, 2)) for e, (a, b) in era3.items()})


# ===== cell 7 =====
extra = [k for k in cols if k[:3] not in ("eq_", "fx_", "cm_", "bd_", "st_")]
print("columns that are not markets of the book (left out of every peer group now):", extra)
mk = [k for k in cols if k not in extra]
def peer2(k):
    if k.startswith("eq_"): return "eq"
    if k.startswith("fx_"): return "fx"
    if k.startswith("cm_"): return "cm"
    if k.endswith("_2y"): return "n2"
    if k.endswith("_5y"): return "n5"
    return "b10"
pg2 = pd.Series({k: peer2(k) for k in mk}); print("groups:", {g_: list(pg2.index[pg2 == g_]) for g_ in ("n2", "n5", "b10")})
rel2 = pd.DataFrame(index=V.index, columns=mk, dtype=float)
for gname in pg2.unique():
    cc = list(pg2.index[pg2 == gname]); rel2[cc] = V[cc].div(V[cc].median(axis=1), axis=0)
held2 = held[mk]; pinned2 = (rel2 < 0.5) & held2
for e, (a, b) in era3.items():
    pm = pinned2.loc[a:b]; sh = (pm.sum() / held2.loc[a:b].sum().replace(0, np.nan)).dropna().nlargest(7)
    pc = contrib[mk].where(pinned2.shift(1).fillna(False)).sum(axis=1).loc[a:b]; pk = mcost[mk].where(pinned2.shift(1).fillna(False)).sum(axis=1).loc[a:b]
    print("  %-9s pinned share %.3f | notional in them %.2f of %.2f | gross %.2f%%/yr, own costs %.2f%%/yr | most often: %s" % (
        e, pm.sum().sum() / held2.loc[a:b].sum().sum(), p2[mk].abs().where(pinned2).sum(axis=1).loc[a:b].mean(), p2.abs().sum(axis=1).loc[a:b].mean(), pc.mean() * 1200, pk.mean() * 1200, {k: round(v, 2) for k, v in sh.items()}))
st2 = zz[mk].stack(); wl2 = (st2 * np.sign(p2[mk].shift(1).stack().reindex(st2.index))).nsmallest(15)
print("  15 largest single-market shocks: pinned (<0.5) %.2f, <0.75 %.2f | base rates %.3f, %.3f" % (
    np.mean([rel2.loc[m - 1, k] < 0.5 for (m, k) in wl2.index]), np.mean([rel2.loc[m - 1, k] < 0.75 for (m, k) in wl2.index]), pinned2.sum().sum() / held2.sum().sum(), ((rel2 < 0.75) & held2).sum().sum() / held2.sum().sum()))
print("  1999-01 fx_brl vol/peer %.2f | cm_aqr_ew share pinned 1990-2010 %.2f" % (rel2.loc[pd.Period("1998-12", "M"), "fx_brl"], (pinned2["cm_aqr_ew"].loc["1990-01":"2010-12"].sum() / held2["cm_aqr_ew"].loc["1990-01":"2010-12"].sum())))

