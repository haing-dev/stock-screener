"""Smoke test for tools/equity/wrds/eq_score.py (history scorecard v1) on invented data (no WRDS data).

1. Units: first flags (12-month look-back, 36-month spacing), placebo draws never return the flagged stock and stay in
   the cell, Holm step-down, the forward-return fill (a delisted stock takes its sector's return), equal-risk tail test.
2. End to end on an invented panel: T002 (reference book), T003 on a PLANTED pass panel that picks the stocks with the
   best next-36-month return (W1 must pass, Holm in the summary), T004 on a RANDOM pass panel (W1 must not pass); each
   step's output under 60,000 characters; no permno, gvkey, CUSIP or ticker printed.
3. Seal: the same run with extreme rows dated 2026 added to every dated input gives the same stored numbers (the 2026
   rows are cut on load and never read).

python3 tests/eq_score_smoke.py   ->  SCORE SMOKE OK
"""
import io
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools", "equity", "wrds"))
import eq_score as S  # noqa: E402

# faster settings for the mock (the registered numbers are in the module)
S.NPLACEBO, S.NRAND, S.NDRAW, S.NBOOT = 500, 60, 30, 1000
S.CURVE_N = [5, 10]

# ------------------------------------------------------------------------------------------------------ 1. units
E = pd.DataFrame({"permno": [1] * 30 + [2] * 30, "t": S.months(200901, 201106) * 2})
E["pass"] = False
E.loc[(E.permno == 1) & E.t.isin(S.months(200901, 200903) + S.months(201002, 201004) + S.months(201101, 201106)), "pass"] = True
E.loc[(E.permno == 2) & E.t.isin([201001, 201003]), "pass"] = True
F = S.first_flags(E, 1, 201001)
# stock 1: in 2009-01..03, out from 2009-04 -> 2010-02 has 2009-03 within 12 months before: not first; 2011-01 has
# 2010-04 within 12 months: not first. Stock 2: 2010-01 first (never before); 2010-03 has 2010-01 before: not first
assert list(map(tuple, F.values)) == [(2, 201001)], F
E2 = pd.DataFrame({"permno": [7] * 72, "t": S.months(200901, 201412)})
E2["pass"] = E2.t.isin([201001, 201201, 201401])
F2 = S.first_flags(E2, 1, 201001)
assert list(F2.t) == [201001, 201401], F2   # 2012-01 is a first flag but within 36 months of 2010-01: not counted
X = pd.DataFrame({"cell": ["a", "a", "b", "b", "b", "c"], "t": [1] * 6, "gsector": ["x"] * 6,
                  "code": np.array([1, 2, 4, 8, 16, 32], dtype=np.uint8)})
pl, lv = S.placebo(X, [0, 2, 5], [(["cell"], 1), (["t", "gsector"], 1), (["t"], 1)], 400, 1)
assert (pl[:, 0] == 2).all(), "cell of two: the other stock is always drawn"
assert set(np.unique(pl[:, 1])) == {8, 16}, "never the flagged stock, always its cell"
assert lv[2] == 1 and set(np.unique(pl[:, 2])) <= {1, 2, 4, 8, 16}, "cell of one: falls back to sector-month"
h = S._holm({"a": 0.01, "b": 0.02})
assert h == {"a": True, "b": True}, h
h = S._holm({"a": 0.013, "b": 0.02})
assert h == {"a": False, "b": False}, h
h = S._holm({"a": 0.001, "b": 0.03})
assert h == {"a": True, "b": False}, h
print("units (first flags, placebo cells, Holm): OK")

# -------------------------------------------------------------------------------------------- 2. invented panel
rng = np.random.default_rng(5)
N = 240
permnos = 90001 + np.arange(N)
gvk = ["%06d" % (700000 + i) for i in range(N)]
SECT = [("45", "4510", "451030", "45103010"), ("20", "2010", "201060", "20106010"), ("25", "2550", "255030", "25503010"),
        ("15", "1510", "151010", "15101010"), ("40", "4010", "401010", "40101010"), ("60", "6010", "601010", "60101010")]
gics_of = [SECT[i % 4] if i < 204 else SECT[4 + i % 2] for i in range(N)]
MS = S.months(200701, 202606)
nm = len(MS)
mu = rng.normal(0.008, 0.006, size=(N, 1)) + np.cumsum(rng.normal(0, 0.0015, size=(N, nm)), axis=1)
ret = mu + rng.normal(0, 0.06, size=(N, nm))
ret[:, MS.index(202601):] = 5.0                         # SEAL: absurd 2026 returns, must never be read
lp = np.log(40.0) + np.cumsum(np.log1p(ret), axis=1)
prc = np.exp(lp)
alive = np.ones((N, nm), dtype=bool)
for i in (3, 47, 91):                                   # three delistings
    alive[i, MS.index(201806 + 10 * i % 5):] = False
rows = []
for i in range(N):
    for j, ym in enumerate(MS):
        if alive[i, j]:
            rows.append((permnos[i], permnos[i], ym, ret[i, j] if j else 0.0, max(prc[i, j], 6.0), 1e5 * (1 + i % 7),
                         1.0, "Y"))
msf = pd.DataFrame(rows, columns=["permno", "permco", "yyyymm", "ret", "prc", "shrout", "cfpr", "usincflg"])
dv = msf[["permno", "yyyymm"]].assign(mdv=5e6, nd=21)
link = pd.DataFrame({"gvkey": gvk, "permno": permnos, "linkprim": "P", "linkdt": "1990-01-01", "linkenddt": None})
gics = pd.DataFrame({"gvkey": gvk, "indfrom": "1990-01-01", "indthru": None, "gsector": [g[0] for g in gics_of],
                     "ggroup": [g[1] for g in gics_of], "gind": [g[2] for g in gics_of], "gsubind": [g[3] for g in gics_of],
                     "src": "co_hgic"})
fq, fx, fx2, fa = [], [], [], []
for i in range(N):
    base = 500.0 * (1 + i % 9)
    for y in range(2003, 2027):
        g = (1.0 + 0.02 * (i % 5)) ** (y - 2003)
        rev = base * g
        fa.append((gvk[i], "%d-12-31" % y, y, rev, 0.1 * rev / 100, 0.1 * rev / 100, 1.0, 0.12 * rev * (1 + 0.002 * (y - 2003)),
                   0.005 * rev))
        for qt in range(1, 5):
            dd = S.ym_end(y * 100 + 3 * qt)
            rdq = dd + pd.Timedelta(days=35)
            q_rev = rev / 4 * (1 + rng.normal(0, 0.03))
            fq.append((gvk[i], dd.strftime("%Y-%m-%d"), y, qt, rdq.strftime("%Y-%m-%d"), q_rev, 0.6 * q_rev,
                       0.12 * q_rev * (1 + rng.normal(0, 0.2)), 0.08 * q_rev, 0.15 * rev / 4 * qt, 2.0 * rev, 0.8 * rev,
                       0.1 * rev, 0.05 * rev, 0.3 * rev, 0.0, 0.0, 0.5 * rev, 0.3 * rev, 100.0, 1.0))
            fx.append((gvk[i], dd.strftime("%Y-%m-%d"), y, qt, 0.03 * rev / 4 * qt, 0.002 * rev, np.nan))
            fx2.append((gvk[i], dd.strftime("%Y-%m-%d"), y, qt, 0.005 * rev / 100))
refq = pd.DataFrame(fq, columns=["gvkey", "datadate", "fyearq", "fqtr", "rdq", "saleq", "cogsq", "oiadpq", "niq", "oancfy",
                                 "atq", "ceqq", "cheq", "dlcq", "dlttq", "pstkq", "mibq", "actq", "lctq", "cshoq", "ajexq"])
fqx = pd.DataFrame(fx, columns=["gvkey", "datadate", "fyearq", "fqtr", "capxy", "stkcoq", "stkcoy"])
fqx2 = pd.DataFrame(fx2, columns=["gvkey", "datadate", "fyearq", "fqtr", "dvpsxq"])
funda = pd.DataFrame(fa, columns=["gvkey", "datadate", "fyear", "revt", "epsfx", "epspx", "ajex", "oiadp", "stkco"])
cus = ["C%07d" % i for i in range(N)]
names = pd.DataFrame({"permno": permnos, "cusip": cus, "namedt": "1990-01-01", "nend": "2099-12-31"})
ib, ib2 = [], []
for j, ym in enumerate(MS):
    st = (S.ym_end(ym) - pd.Timedelta(days=10)).strftime("%Y-%m-%d")
    fpe = "%d-12-31" % (ym // 100)
    for i in range(N):
        e = 2.0 + 0.002 * j + 0.1 * (i % 5) + rng.normal(0, 0.05)
        ib.append(("TK%03d" % i, cus[i], st, e, 6, "USD"))
        ib2.append(("TK%03d" % i, cus[i], st, "1", fpe, e, 6, "USD"))
        ib2.append(("TK%03d" % i, cus[i], st, "2", "%d-12-31" % (ym // 100 + 1), e * 1.08, 5, "USD"))
        ib2.append(("TK%03d" % i, cus[i], st, "0", None, 8.0, 4, "USD"))
ibes = pd.DataFrame(ib, columns=["ticker", "cusip", "statpers", "meanest", "numest", "curcode"])
ibes2 = pd.DataFrame(ib2, columns=["ticker", "cusip", "statpers", "fpi", "fpedats", "meanest", "numest", "curcode"])
ff = pd.DataFrame({"date": [S.ym_end(m).strftime("%Y-%m-%d") for m in MS], "mktrf": 0.01, "smb": 0.0, "hml": 0.0,
                   "rmw": 0.0, "cma": 0.0, "rf": 0.001, "umd": 0.0})
series = pd.DataFrame({"ym": S.months(201001, 202606)})
series["book"] = rng.normal(0.01, 0.045, size=len(series))
series["secm"] = series.book - rng.normal(0.001, 0.01, size=len(series))
t10 = pd.DataFrame({"date": [S.ym_end(m).strftime("%Y-%m-%d") for m in MS if m >= 200806], "y10": 3.0, "src": "x"})
cp = []
for ym in S.quarter_ends(200912, 202606):
    for k in range(4):
        cp.append((14460, ym, permnos[(ym // 3 + 7 * k) % 204], 0.12, k + 1))
        cp.append((43485, ym, permnos[(ym // 3 + 11 * k) % N], 0.03, k + 1))
conv = pd.DataFrame(cp, columns=["mgrno", "yyyymm", "permno", "w", "rank"])

store = {"ref_msf": msf, "ref_link": link, "ref_fq": refq, "ref_gics": gics, "ref_ibes": ibes, "ref_names": names,
         "ref_ff": ff, "ref_series": series, "eq_conv_panel": conv, "rc_funda": funda, "rc_fqx": fqx, "rc_fqx2": fqx2,
         "rc_t10": t10, "rc_ibes2": ibes2, "rc_ibes2u": ibes2[ibes2.fpi != "0"].drop(columns=["curcode"])}
for y in range(S.CFG["y0"] + 1, S.CFG["y1"] + 2):
    store["ref_dv_%d" % y] = dv[dv.yyyymm // 100 == y]


def make_load(st):
    def load(n):
        """as on WRDS: data sets stored as CSV and read back (keys and dates come back as numbers / text)"""
        if n not in st:
            raise KeyError(n)
        buf = io.StringIO()
        st[n].to_csv(buf, index=False)
        buf.seek(0)
        return pd.read_csv(buf)
    return load


def quiet(*a):
    pass


# the stored pass panels (as eq_recall writes them): the recipe's eligible set at each quarter-end with cells
D0, miss = S.load_inputs(make_load(store), "T002", quiet)
assert not miss, miss
u, _, _, _, _ = S.build_panel(D0, quiet)
qe = S.quarter_ends(S.Q0, S.Q1)
pi = {p: i for i, p in enumerate(permnos)}
mi = {m: j for j, m in enumerate(MS)}


def fut36(p, t):
    i, j = pi[p], mi[t]
    if j + 36 >= nm:
        return np.nan
    r = ret[i, j + 1:j + 37][alive[i, j + 1:j + 37]]
    return float(np.prod(1 + r) - 1)


def pass_panel(house, kind):
    e = u[u.yyyymm.isin(qe) & u.in_univ & u.gsector.notna()].copy()
    if house:
        e = e[~e.excluded]
    e = e.rename(columns={"yyyymm": "t"})
    e = S.add_cells(e).rename(columns={"t": "yyyymm"})
    if kind == "planted":
        f = np.array([fut36(p, t) for p, t in zip(e.permno, e.yyyymm)])
        e["f36"] = f
        pr = e.groupby(["yyyymm", "gsector"]).f36.rank(pct=True)
        late = e.yyyymm > 202212                       # no 36-month future: a random fifth
        e["dec"] = np.where(late, rng.random(len(e)) < 0.2, pr > 0.8)
    else:
        e["dec"] = np.random.default_rng(99).random(len(e)) < 0.2
    out_ = e[["permno", "yyyymm", "cell", "dec"]].copy()
    out_["ref"] = False
    for c in ("B1", "B2", "B3", "B5", "B6", "P1", "A1", "A2", "A3", "A4", "A5", "P4"):
        out_["f_" + c] = out_.dec | (np.random.default_rng(len(c)).random(len(out_)) < 0.9)
    out_["dec_strict"] = out_.dec
    return out_


store["rc_pass_kantesaria_v2"] = pass_panel(True, "planted")
store["rc_pass_nygren_v1"] = pass_panel(False, "random")
# SEAL: rows dated 2026 in every dated input (absurd values); none may be read
store["rc_pass_kantesaria_v2"] = pd.concat([store["rc_pass_kantesaria_v2"], store["rc_pass_kantesaria_v2"].iloc[:50].assign(
    yyyymm=202603, dec=True)], ignore_index=True)
store["ref_fq"] = pd.concat([refq, refq.iloc[:20].assign(datadate="2026-03-31", rdq="2026-04-30", oiadpq=1e9)],
                            ignore_index=True)
store["eq_conv_panel"] = pd.concat([conv, conv.iloc[:10].assign(yyyymm=202603)], ignore_index=True)

ID_TOKENS = set(str(p) for p in permnos) | set(g.lstrip("0") for g in gvk) | set(gvk) | set(cus) | set(
    "TK%03d" % i for i in range(N))


def run_all(st):
    saved, texts = {}, {}
    ld = make_load(st)

    def save(n, df):
        saved[n] = df
        st[n] = df
    for pod in ("T002", "T003", "T004"):
        lines = []
        S.run_pod(ld, save, lambda *a: lines.append(" ".join(str(x) for x in a)), pod=pod)
        texts[pod] = "\n".join(lines)
    lines = []
    S.summary(ld, save, lambda *a: lines.append(" ".join(str(x) for x in a)))
    texts["summary"] = "\n".join(lines)
    return saved, texts


st1 = dict(store)
saved, texts = run_all(st1)
for k, t in texts.items():
    assert len(t) < 60000, (k, len(t))
    toks = set(re.findall(r"[A-Za-z0-9]+", t))
    bad = toks & ID_TOKENS
    assert not bad, (k, sorted(bad)[:5])
    assert "Traceback" not in t
for pod in ("T002", "T003", "T004"):
    assert "done" in texts[pod], texts[pod][-2000:]


def res(pod):
    d = saved["hs_res_" + pod]
    v = {}
    for k, x in zip(d.key, d.val):
        try:
            v[k] = float(x)
        except ValueError:
            v[k] = x
    return v


r3, r4, r2 = res("T003"), res("T004"), res("T002")
assert r3["w1_n"] >= 100 and r3["w1_p"] <= 0.01 and r3["w1_nhr"] > 0.3, r3
assert r4["w1_n"] >= 100 and r4["w1_p"] > 0.025, r4
assert r2["w1_n"] >= 100 and np.isfinite(r2["w1_p"]), r2
summ = texts["summary"]
assert re.search(r"T003: W1 p [0-9.]+ \(n \d+, eras ok\) -> passes", summ), summ
assert re.search(r"T004: W1 p [0-9.]+ \(n \d+, eras \w+\) -> not passed", summ), summ
assert "T003 labels earned on history: W1" in summ and "class: Incubator" in summ, summ
assert "no verdict, no class" in summ
assert "C2 describes what holding few names" in texts["T003"] and "check B: not applicable to a fixed screen" in texts["T003"]
assert "R2: not applicable" in texts["T002"] and "C1 for the book itself = T001" in texts["T002"]
assert "concentration sound at N = 10" in texts["T003"] and "concentration sound at N = 50" in texts["T004"]
assert "S2 (EPS shortfall re-test) NOT IMPLEMENTED" in texts["T004"]
for pod in ("T003", "T004"):
    assert "agreement of the recomputed decisive flags" in texts[pod]
print("end to end: T002, T003 planted W1 PASS (p %.4f, n %d), T004 random W1 not passed (p %.3f); outputs %s chars; "
      "no identifiers: OK" % (r3["w1_p"], r3["w1_n"], r4["w1_p"], ", ".join("%s %d" % (k, len(t)) for k, t in texts.items())))

# ------------------------------------------------------------------------------------------------- 3. seal
clean = {}
for k, df in store.items():
    d = df.copy()
    for col in ("yyyymm", "ym"):
        if col in d:
            d = d[pd.to_numeric(d[col]) <= 202512]
    for col in ("datadate", "statpers", "date"):
        if col in d:
            d = d[pd.to_datetime(d[col]) <= pd.Timestamp("2025-12-31")]
    clean[k] = d
assert len(clean["ref_msf"]) < len(store["ref_msf"])
saved2, texts2 = run_all(dict(clean))
for pod in ("T002", "T003", "T004"):
    a, b = saved["hs_res_" + pod], saved2["hs_res_" + pod]
    assert a.equals(b), (pod, a.compare(b) if a.shape == b.shape else (a.shape, b.shape))
    ta = re.sub(r"\(\d+ rows dated later dropped unread\)", "", texts[pod])
    tb = re.sub(r"\(\d+ rows dated later dropped unread\)", "", texts2[pod])
    ta, tb = re.sub(r"done \d+ s|panel built \d+ s", "", ta), re.sub(r"done \d+ s|panel built \d+ s", "", tb)
    assert ta == tb, pod
assert re.search(r"\((\d+) rows dated later dropped unread\)", texts["T003"]).group(1) != "0"
print("seal: rows dated 2026 cut on load; results identical without them: OK")
# 1.0.2: an era clearly below its placebo must fail the era rule (1.0.1 missed it: np.False_ is not False)
rng_ = np.random.default_rng(7)
n_ = 120
codes_ = np.zeros(n_, dtype=np.int64)
codes_[:60] = S.BITS["win"]                      # first era: all winners or nothing
codes_[60:] = S.BITS["lose"]                     # second era: all losers
plac_ = rng_.choice(np.array([0, S.BITS["win"], S.BITS["lose"]], dtype=np.int64), size=(500, n_))
eras_ = np.array([201201] * 60 + [201701] * 60)
r_ = S.wtest(codes_, plac_, eras_)
assert r_["eras_ok"] is False and any(e[5] is False for e in r_["eras"]), r_["eras"]
print("1.0.2: an era below its placebo fails the era rule: OK")

# ---------------------------------------------------------------------------- 1.1.0 (A15): recent(), the last 5 years
rec = {}
for pod in ("T003", "T004"):
    lines = []
    S.recent(make_load(dict(st1)), lambda *a: lines.append(" ".join(str(x) for x in a)), pod=pod)
    rec[pod] = "\n".join(lines)
    assert "done" in rec[pod] and "nothing stored" in rec[pod], rec[pod][-1500:]
    assert len(rec[pod]) < 60000 and "Traceback" not in rec[pod]
    assert not (set(re.findall(r"[A-Za-z0-9]+", rec[pod])) & ID_TOKENS), pod
    assert "formation at the 202012 close, months 202101..202512" in rec[pod]
    assert re.search(r"review dates 20 \(quarter-ends 202012\.\.202509\)", rec[pod]), rec[pod][:1500]
    assert "NOT an out-of-sample test" in rec[pod]
    gap = float(re.search(r"largest monthly gap to the fresh start after its first quarter ([0-9.]+)", rec[pod]).group(1))
    assert gap < 1e-3, (pod, gap)         # the stored full run and the fresh start agree after the first quarter
    assert len(re.findall(r"^(?:broad form: all passers|investor form: N = \d+, ranked|sector-matched universe).*100 -> ",
                          rec[pod], flags=re.M)) == 3, rec[pod]
a3 = float(re.search(r"the screen is ahead of (\d+)% of them", rec["T003"]).group(1))
a4 = float(re.search(r"the screen is ahead of (\d+)% of them", rec["T004"]).group(1))
assert a3 >= 95, a3                       # planted screen (best next-36-month returns) beats the random portfolios
assert "H = 36 months" in rec["T003"] and re.search(r"H = 12 months \(flags 202012\.\.202412\): n \d+", rec["T004"])
p4 = float(re.search(r"H = 36 months .*; p ([0-9.]+)", rec["T004"]).group(1))
assert p4 > 0.05, p4                      # random screen: no winner-picking in the window
try:
    S.recent(make_load(dict(store)), lambda *a: None, pod="T002")
except Exception as e_:  # noqa: BLE001
    raise AssertionError("recent on the book must return quietly: %r" % e_)
print("1.1.0 recent(): 5-year fresh start runs; planted screen ahead of %.0f%% of random portfolios (random screen %.0f%%), "
      "random screen's 36-month flags p %.3f; outputs %d / %d chars: OK" % (a3, a4, p4, len(rec["T003"]), len(rec["T004"])))

# ------------------------------------------------------------------- 1.2.0 (A16): audit(), the whole record re-read
import json as _json
aud = {}
for pod in ("T003", "T004"):
    lines = []
    S.audit(make_load(dict(st1)), lambda *a: lines.append(" ".join(str(x) for x in a)), pod=pod)
    txt = "\n".join(lines)
    assert "done" in txt and "nothing stored" in txt and "Traceback" not in txt, txt[-1500:]
    assert len(txt) < 60000, len(txt)
    assert not (set(re.findall(r"[A-Za-z0-9]+", txt.split("\nJSON ")[0])) & ID_TOKENS), pod
    j = _json.loads([l for l in lines if l.startswith("\nJSON ") or l.startswith("JSON ")][0].split("JSON ", 1)[1])
    aud[pod] = j
    assert j["years"] == list(range(2010, 2026)), j["years"]
    assert set(j["series"]) >= {"broad", "inv", "secm", "vw", "ew"}, sorted(j["series"])
    assert all(len(v["y"]) == 16 for v in j["series"].values())
    hsx = st1["hs_series_" + pod]
    w = float(np.prod(1 + hsx.net.to_numpy(float)))
    assert abs(j["series"]["broad"]["end"] - 100 * w) < 0.06, (j["series"]["broad"]["end"], 100 * w)   # = the stored run
    assert j["roll"]["broad_secm"]["n"] == 133 and 1 <= j["roll"]["broad_secm"]["last_place"] <= 133
    assert set(j["split"]["broad_secm"]) >= {"before", "inside"}
    assert j["split"]["broad_secm"]["before"][2] == 132 and j["split"]["broad_secm"]["inside"][2] == 60
b_, t_, r2_ = S.ols_nw(np.arange(50.0) * 0.5 + 2.0, np.arange(50.0).reshape(-1, 1))
assert abs(b_[0] - 2.0) < 1e-8 and abs(b_[1] - 0.5) < 1e-8 and r2_ > 0.999999, (b_, r2_)
assert aud["T003"]["roll"]["broad_secm"]["ahead"] >= 0.9, aud["T003"]["roll"]["broad_secm"]     # planted screen
assert aud["T003"]["years_ahead"]["broad_secm"][0] >= 13, aud["T003"]["years_ahead"]
if "broad_secm_all" in aud["T003"]["alpha"]:
    assert aud["T003"]["alpha"]["broad_secm_all"]["t"] > 2, aud["T003"]["alpha"]["broad_secm_all"]
    assert abs(aud["T004"]["alpha"]["broad_secm_all"]["t"]) < 3.5, aud["T004"]["alpha"]["broad_secm_all"]
print("1.2.0 audit(): 16 calendar years, 133 rolling windows, splits and factor alpha run; broad form = the stored run; "
      "planted screen ahead in %.0f%% of windows (random screen %.0f%%): OK" % (
          100 * aud["T003"]["roll"]["broad_secm"]["ahead"], 100 * aud["T004"]["roll"]["broad_secm"]["ahead"]))
print("SCORE SMOKE OK")
