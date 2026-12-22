"""Smoke test for tools/equity/wrds/eq_rev.py (purchase study, V04_REGISTRATION A19) on invented data (no WRDS data).

1. The engine parts copied from eq_recall / eq_ref / eq_score are identical to their sources.
2. Hand-checked pieces: quarter index, matched-group draws (never the stock itself), window returns with the sector
   fill, excess over the other stocks of the group, the quarter bootstrap, the family-balanced score, look-alikes,
   recall and lift.
3. pull() with a mock sql: three data sets, the frozen filer list, resumable.
4. Books on an invented market: every planned new position and addition is found, a share split is not an addition
   (real CRSP factor direction, checked on permno 14593), two filers of one investor are summed, a filing gap starts no
   new position, a foreign-incorporated holding is in the book but has no measures.
5. No look-ahead: measures, places and book flags up to a cut date are the same when every input is cut at that date.
6. report() end to end: planted effects are found (a skilled quality buyer, a random buyer, a quality premium in the
   whole stock set, style against selection), counts and shares only, no identifier in the text; positions() stores
   the named rows and prints none of them; the seal drops rows dated after 2025-12.
7. The job files pass tools/equity/seal_check.py; a job with another export, function, argument list or name does not.
8. (1.0.1, the cases of the independent check) M1 the count of looks adds the control pool; M2 a sector of 51 to 54
   stocks is one matched group; S1 a holding without a quarter-end price for one quarter is not a new position
   afterwards and its spell stays open; S2 a filer number that starts beside another: no flag in that quarter; S3 a
   weighted family with no measure present counts as zero (the recorded reading); S4 the place while held.

python3 tests/eq_rev_smoke.py   ->  REV SMOKE OK
"""
import ast
import io
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "tools", "equity", "wrds")
sys.path.insert(0, LIB)
import eq_rev as V  # noqa: E402


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


# ------------------------------------------------------------------------------------------- 1. copies are identical
def nodes(path):
    src = open(path).read()
    return {n.name: ast.dump(n) for n in ast.parse(src).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


mine = nodes(os.path.join(LIB, "eq_rev.py"))
COPIES = {"eq_recall.py": ["ym_add", "ym_end", "keynorm", "cusip8", "quarterly_table", "recall_quarter_measures",
                           "recall_quarter_measures2", "annual_table", "price_direction", "_ibes_match"],
          "eq_ref.py": ["account_measures"],
          "eq_score.py": ["months", "quarter_ends", "nw_se", "_cut_date", "_cut_ym", "ibes_revision", "Rets"]}
for f, names in COPIES.items():
    src = nodes(os.path.join(LIB, f))
    for n in names:
        assert mine[n] == src[n], "copy of %s differs from %s" % (n, f)
import eq_recall as RC  # noqa: E402
assert V.FUNDA_COLS == RC.FUNDA_COLS and V.FQX_COLS == RC.FQX_COLS and V.FQX2_COLS == RC.FQX2_COLS
assert V.FUNDA2_COLS == RC.FUNDA2_COLS and V.ANN_LAG_DAYS == RC.ANN_LAG_DAYS and V.ANN_STALE_DAYS == RC.ANN_STALE_DAYS
assert V.COM == RC.COM and V.SEC_YEARS == RC.SEC_YEARS
for k in ("y0", "y1", "stale_days", "q_lag_days", "ibes_tol_days"):
    assert V.CFG[k] == RC.CFG[k], k
assert len(V.KEYS) == 37 and len(set(V.KEYS)) == 37
print("copied engine parts identical to eq_recall 1.2.1 / eq_ref 1.1.0 / eq_score 1.2.0: OK")

# --------------------------------------------------------------------------------------------- 2. hand-checked pieces
assert V.qi_of(201003) + 1 == V.qi_of(201006) and V.qi_of(201012) + 1 == V.qi_of(201103)
gid = np.array([0, 0, 0, 1, 1, 2])
G = V.Groups(gid)
assert sorted(G.members(1)) == [0, 1, 2] and list(G.members(5)) == [5]
rng = np.random.default_rng(3)
dr, alone = G.draw(np.array([0, 1, 3, 5]), 4000, rng)
assert not (dr[:, 0] == 0).any() and set(np.unique(dr[:, 0])) == {1, 2}          # never the stock itself
assert set(np.unique(dr[:, 1])) == {0, 2} and (dr[:, 2] == 4).all() and (dr[:, 3] == 5).all()
assert list(alone) == [False, False, False, True]
assert abs((dr[:, 0] == 1).mean() - 0.5) < 0.03                                  # uniform over the others


class FakeRets:
    """two lines, six months; line 1 has no return in months 3 and 4 (sector fill 10% a month there)"""
    L = np.log1p(np.array([[0.01, 0.02, 0.03, 0.04, 0.05, 0.06], [0.10, 0.10, 0.0, 0.0, 0.10, 0.10]]))
    has = np.array([[True] * 6, [True, True, False, False, True, True]])
    CL = np.concatenate([np.zeros((2, 1)), np.cumsum(np.where(has, L, 0.0), axis=1)], axis=1)
    LS = {"all": np.log1p(np.full((1, 6), 0.10))}


w = V.window_returns(FakeRets, np.array([0, 1]), 0, 1, 4)           # months 2, 3, 4 (positions)
assert close(w[0], 1.03 * 1.04 * 1.05 - 1) and close(w[1], 1.10 ** 3 - 1), w
lo, hi = V.boot_q([0.1, 0.1, 0.2, 0.2, 0.3, 0.3, 0.4, 0.4], [1, 1, 2, 2, 3, 3, 4, 4], n=500, seed=1)
lo2, hi2 = V.boot_q([0.1, 0.1, 0.2, 0.2, 0.3, 0.3, 0.4, 0.4], [1, 1, 2, 2, 3, 3, 4, 4], n=500, seed=1)
assert lo == lo2 and hi == hi2 and 0.1 <= lo < 0.25 < hi <= 0.4
assert np.isnan(V.boot_q([0.1, 0.2], [1, 2])[0])                     # fewer than four quarters: no interval
# score: value family has two weighted measures, quality one; a missing r is left out of its family's mean
T = pd.DataFrame({"r_" + k: np.nan for k in V.KEYS}, index=range(3))
T["r_ey"], T["r_bp"], T["r_roe"] = [0.4, 0.4, np.nan], [0.2, np.nan, np.nan], [0.1, 0.1, 0.1]
a = {k: 0.0 for k in V.SCORE_KEYS}
a.update(ey=0.5, bp=-0.5, roe=0.2)
sc = V.score_rows(T, a)
assert close(sc[0], ((0.5 * 0.4 - 0.5 * 0.2) / 2 + 0.2 * 0.1) / 2), sc
assert close(sc[1], (0.5 * 0.4 + 0.2 * 0.1) / 2), sc
assert np.isnan(sc[2])                                               # 1 of 3 weighted measures present: no score
assert V.score_rows(T, dict(a, bp=0.0, roe=0.0)) is None             # fewer than two weights
# S3 (recorded reading): a weighted family with no measure present counts as zero and stays in the divisor
T3 = pd.DataFrame({"r_" + k: np.nan for k in V.KEYS}, index=range(2))
T3["r_ey"], T3["r_bp"], T3["r_roe"], T3["r_n1"] = [0.4, 0.4], [0.2, 0.2], [0.1, 0.1], [0.3, np.nan]
a3 = dict(a, n1=0.3)
inf = {}
sc3 = V.score_rows(T3, a3, inf)
assert close(sc3[0], ((0.5 * 0.4 - 0.5 * 0.2) / 2 + 0.2 * 0.1 + 0.3 * 0.3) / 3), sc3
assert close(sc3[1], ((0.5 * 0.4 - 0.5 * 0.2) / 2 + 0.2 * 0.1 + 0.0) / 3), sc3
assert list(inf["famiss"]) == [False, True]
# M2: when any cell of a sector and date is small, the whole sector at that date is one matched group


def groups_of(sizes):
    d_ = pd.concat([pd.DataFrame({"t": 201003, "gsector": sec_, "permno": 1000 * j_ + np.arange(n_),
                                  "mcap_co": 1.0 + np.arange(n_)}) for j_, (sec_, n_) in enumerate(sizes.items())],
                   ignore_index=True)
    return V.add_groups(d_)


for n_ in (8, 40, 50, 51, 52, 53, 54):
    d_ = groups_of({"50": n_})
    assert d_.grp.nunique() == 1 and (d_.grp == "201003|50").all() and d_.cell.nunique() == min(5, n_), n_
for n_ in (55, 80):
    d_ = groups_of({"50": n_})
    assert d_.grp.nunique() == 5 and (d_.grp == d_.cell).all() and d_.groupby("grp").size().min() >= 11, n_
d_ = groups_of({"50": 52, "45": 80})                                 # sectors are judged one by one
assert d_[d_.gsector == "50"].grp.nunique() == 1 and d_[d_.gsector == "45"].grp.nunique() == 5
assert set(d_[d_.gsector == "50"].gid) & set(d_[d_.gsector == "45"].gid) == set()
# look-alikes: top fifth inside the cell; small cells fall back to the sector
n = 30
Ef = pd.DataFrame({"t": 201003, "gsector": "45", "cell": ["201003|45|1"] * 20 + ["201003|45|2"] * 10})
scv = np.r_[np.arange(20.0), np.arange(10.0)]
look, base = V.lookalike(Ef, scv)
assert look[:20].sum() == 4 and list(np.flatnonzero(look[:20].to_numpy() == 1.0)) == [16, 17, 18, 19]
assert look[20:].sum() == 2 and close(base.iloc[0], 0.2) and close(base.iloc[25], 0.2)
Ef2 = pd.DataFrame({"t": 201003, "gsector": "45", "cell": ["201003|45|1"] * 20 + ["201003|45|2"] * 5})
look2, base2 = V.lookalike(Ef2, np.r_[np.arange(20.0), 100 + np.arange(5.0)])
assert look2[20:].sum() == 5 and close(base2.iloc[22], 9 / 25.0)     # 5-stock cell judged inside the sector: its
#                                                                     base = look-alikes among the sector's scored stocks
assert close(V.w_floor(1000), 0.10) and close(V.w_floor(20), 0.72 / np.sqrt(20)) and V.w_floor(52) == 0.10
Tw = pd.DataFrame({"r_" + k: np.nan for k in V.KEYS}, index=range(30))
Tw["r_roe"], Tw["r_ey"] = 0.14, 0.12                   # 30 purchases: floor 0.131 -> roe counts, ey does not
aw, raww = V.weights_from(Tw)
assert close(aw["roe"], 0.14) and aw["ey"] == 0.0 and close(raww["ey"], 0.12) and np.isnan(raww["bp"])
# look-alike outcome weighted by the sectors of the purchases: sector A look-alikes +10 pts, sector B -10 pts
Eo = pd.DataFrame({"t": [201712] * 4 + [201803] * 4 + [201806] * 4 + [201809] * 4, "gsector": ["45", "45", "20", "20"] * 4,
                   "x12L": [0.10, 0.10, -0.10, -0.10] * 4, "pl12L": [0.9, 0.9, 0.1, 0.1] * 4})
lo_ = V.look_outcome(Eo, pd.Series(1.0, index=Eo.index), 12, {"45": 0.75, "20": 0.25})
assert close(lo_["mean"], 0.75 * 0.10 - 0.25 * 0.10) and close(lo_["beat"], 0.75) and lo_["dates"] == 4
lo_ = V.look_outcome(Eo, pd.Series(1.0, index=Eo.index), 12, {"45": 1.0})
assert close(lo_["mean"], 0.10) and close(lo_["beat"], 1.0)
assert V.sector_shares(pd.DataFrame({"sec_m": ["45", "45", "20", None]})) == {"45": 2 / 3.0, "20": 1 / 3.0}
r = V.recall_of(np.arange(20), look, base, seed=1)
assert not r["measurable"] or close(r["recall"], 0.2)
r = V.recall_of(np.r_[[16, 17, 18, 19] * 4, [0, 1, 2, 3]], look, base, seed=1)
assert r["measurable"] and close(r["recall"], 0.8) and close(r["lift"], 4.0) and r["lo"] <= 4.0 <= r["hi"]
print("hand-checked draws, window returns, bootstrap, score, look-alikes, recall: OK")

# ----------------------------------------------------------------------------------------------------- 3. pull()
store, queries = {}, []


def mk_sql():
    def sql(q):
        queries.append(q)
        if "from tfn.s34 limit 1" in q:
            return pd.DataFrame(columns=["fdate", "mgrno", "rdate", "cusip", "shares", "prc"])
        if "from tfn.s34 where" in q:
            assert "fdate = rdate" in q and "shares > 0" in q and "'2009-12-31' and '2025-12-31'" in q
            assert "max(prc)::float8 as px34" in q and "10678" in q and "8350" in q and "group by mgrno, rdate, cusip" in q
            return pd.DataFrame({"mgrno": [10678], "rdate": ["2010-03-31"], "cusip": ["X"], "sh": [1.0], "px34": [2.0]})
        if "from crsp.msf_v2 limit 1" in q:
            return pd.DataFrame(columns=["permno", "yyyymm", "mthprc", "mthcumfacshr"])
        if "from crsp.msf_v2 where" in q:
            assert "mthcumfacshr::float8 as fac" in q and "between 200912 and 202512" in q and "securitysubtype = 'COM'" in q
            return pd.DataFrame({"permno": [1], "yyyymm": [201003], "px": [2.0], "fac": [1.0]})
        if "from crsp.stocknames_v2 limit 1" in q:
            return pd.DataFrame(columns=["permno", "ticker", "issuernm", "namedt", "nameenddt"])
        if "from crsp.stocknames_v2" in q:
            assert "issuernm as name" in q and "ticker as ticker" in q
            return pd.DataFrame({"permno": [1], "ticker": ["T"], "name": ["N"], "namedt": ["2000-01-01"], "nend": ["2099-12-31"]})
        raise AssertionError("unexpected query: " + q[:90])
    return sql


def load_mem(n):
    if n not in store:
        raise KeyError(n)
    return store[n]


plines = []
V.pull(mk_sql(), lambda n, d: store.__setitem__(n, d), load_mem, lambda *a: plines.append(" ".join(map(str, a))))
assert {"rev_s34", "rev_fac", "rev_names"} <= set(store) and "missing" in "\n".join(plines)
ids = [int(x) for x in re.search(r"mgrno in \(([\d,]+)\)", [q for q in queries if "from tfn.s34 where" in q][0]).group(1).split(",")]
assert ids == sorted({int(m) for r in V.INVESTORS for m in r["mgrnos"]}) and len(ids) == 24
for nme in V._needed():
    store.setdefault(nme, pd.DataFrame({"x": [1]}))
nq = len(queries)
plines.clear()
V.pull(mk_sql(), lambda n, d: store.__setitem__(n, d), load_mem, lambda *a: plines.append(" ".join(map(str, a))))
assert len(queries) == nq and "ALL PULLS COMPLETE" in "\n".join(plines)
print("pull(): three data sets, frozen filer list, resumable: OK")

# ------------------------------------------------------------------- 3b. books on four stocks (S1, S2, N9 of the check)
TQ = [201003, 201006, 201009, 201012, 201103, 201106, 201109, 201112]
TNAMES = pd.DataFrame({"permno": [1, 2, 3, 4], "cusip": ["AAAAAAAA", "BBBBBBBB", "CCCCCCCC", "DDDDDDDD"],
                       "namedt": pd.Timestamp("1990-01-01"), "nend": pd.Timestamp("2099-12-31")})


def tiny_books(rows, nofac=(), fac_of=None):
    fr_ = [(p_, q_, 10.0, (fac_of or {}).get((p_, q_), 1.0)) for p_ in (1, 2, 3, 4) for q_ in TQ if (p_, q_) not in nofac]
    D_ = {"s34": pd.DataFrame([(mg, V.ym_end(q_), cu, sh_, 10.0) for mg, q_, cu, sh_ in rows],
                              columns=["mgrno", "rdate", "cusip", "sh", "px34"]),
          "names": TNAMES, "fac": pd.DataFrame(fr_, columns=["permno", "yyyymm", "px", "fac"])}
    tl = []
    g_, cov_ = V.books(D_, lambda *a_: tl.append(" ".join(map(str, a_))))
    return g_, cov_, "\n".join(tl)


# S1: stock A (permno 1) is bought in 2010-06 and held to the end; CRSP has no price for it at 2010-12. Stock B is
# held from the first filing and sold after 2011-06.
rows_ = [(10678, q_, "BBBBBBBB", 100.0) for q_ in TQ if q_ <= 201106] + [(10678, q_, "AAAAAAAA", 50.0) for q_ in TQ if q_ >= 201006]
rows_ += [(10678, q_, "ZZZZZZZZ", 5.0) for q_ in TQ]                 # a holding CRSP does not know: filed every quarter
g_, cov_, tx_ = tiny_books(rows_, nofac={(1, 201012)})
ga_ = g_[g_.permno == 1].sort_values("ym")
assert list(ga_.ym) == [201006, 201009, 201103, 201106, 201109, 201112] and list(ga_.new) == [True] + [False] * 5, ga_
assert ga_.spell.nunique() == 2 and not ga_.closed.any()             # the price gap closes nothing: never sold
assert not ga_["add"].any() and "1 new-position flags dropped and 0 added" in tx_, tx_
gb_ = g_[g_.permno == 2]
assert not gb_.new.any() and gb_.closed.all() and gb_.x_ym.iloc[0] == 201106    # first filing: not new; sold: closed
assert (g_.last_qi == V.qi_of(201112)).all() and "share factor check not available" in tx_
# ... and a quarter with a 13F but no priced holding still counts as filed: B is new the quarter after
rows_ = [(10678, 201003, "ZZZZZZZZ", 5.0), (10678, 201006, "BBBBBBBB", 100.0), (10678, 201006, "ZZZZZZZZ", 5.0)]
g_, cov_, tx_ = tiny_books(rows_)
assert g_.new.sum() == 1 and "0 new-position flags dropped and 1 added" in tx_, tx_
# S2: Stahl's second number starts in 2010-12 with the same book (shares double) plus stock C, and stops after
# 2011-06; D is a real new position in 2011-03, C a real addition in 2011-09
rows_ = [(44850, q_, cu_, 100.0) for q_ in TQ for cu_ in ("AAAAAAAA", "BBBBBBBB")]
rows_ += [(49373, q_, cu_, 100.0) for q_ in (201012, 201103, 201106) for cu_ in ("AAAAAAAA", "BBBBBBBB", "CCCCCCCC")]
rows_ += [(44850, q_, "DDDDDDDD", 30.0) for q_ in TQ if q_ >= 201103]
rows_ += [(44850, 201109, "CCCCCCCC", 40.0), (44850, 201112, "CCCCCCCC", 80.0)]
g_, cov_, tx_ = tiny_books(rows_)
assert not g_[g_.ym == 201012].new.any() and not g_[g_.ym == 201012]["add"].any(), g_[g_.ym == 201012]
assert list(g_[g_.new].permno) == [4] and list(g_[g_.new].ym) == [201103]
assert list(g_[g_["add"]].permno) == [3] and list(g_[g_["add"]].ym) == [201112]
assert ("quarters in which a number starts: 1 (new / addition flags not counted there: 1 / 2)" in tx_
        and "quarters in which a number stops beside another: 1 (flags there, counted: 0 / 0" in tx_
        and "a filer number starts: Murray Stahl, 201012" in tx_ and "a filer number stops: Murray Stahl, 201109" in tx_), tx_
# N9: the share factor's direction is read from the data (the known 4:1 split); either convention gives no addition
for fb_, fa_, sgn_ in ((4.0, 1.0, "+1"), (1.0, 4.0, "-1")):
    TN2 = TNAMES.assign(permno=[14593, 2, 3, 4])
    fr_ = [(14593, q_, 10.0, fb_ if q_ <= 202006 else fa_) for q_ in (202003, 202006, 202009, 202012)]
    D_ = {"s34": pd.DataFrame([(10678, V.ym_end(q_), "AAAAAAAA", 100.0 * (4 if q_ >= 202009 else 1), 10.0)
                               for q_ in (202003, 202006, 202009, 202012)], columns=["mgrno", "rdate", "cusip", "sh", "px34"]),
          "names": TN2, "fac": pd.DataFrame(fr_, columns=["permno", "yyyymm", "px", "fac"])}
    tl_ = []
    g_, _ = V.books(D_, lambda *a_: tl_.append(" ".join(map(str, a_))))
    assert not g_["add"].any() and close(g_.shadj.max(), g_.shadj.min()) and ("direction check: " + sgn_) in "\n".join(tl_)
print("books on four stocks: price gap (S1), filer number starting and stopping (S2), share factor direction (N9): OK")

# ------------------------------------------------------------------------------------------ invented market and books
rng = np.random.default_rng(20261210)
SECT = ["45", "20", "25", "35"]
NS = 110
N = NS * len(SECT)
MONTHS = V.months(200701, 202601)                 # one month after the seal end: must be dropped unread
T_ = len(MONTHS)
mi = {m: i for i, m in enumerate(MONTHS)}
permno = 10001 + np.arange(N)
permno[7] = 14593                                 # the line the CRSP factor direction is read from (4:1 split 2020-08)
sector = np.array([SECT[i % len(SECT)] for i in range(N)])
qlt = rng.random(N)
grow = 0.02 + 0.10 * rng.random(N)
shr0 = np.exp(rng.normal(11.0, 1.2, N))           # thousands of shares
eps_m = rng.normal(0, 1, (N, T_))
ret = 0.004 + 0.012 * (qlt[:, None] - 0.5) + 0.06 * eps_m
ret[:, 0] = 0.0
px = 30.0 * np.exp(rng.normal(0, 0.4, N))[:, None] * np.cumprod(1 + ret, axis=1)
shr = np.repeat(shr0[:, None], T_, axis=1)
cfpr = np.ones((N, T_))
ksp = mi[202008]
px[7, ksp:] /= 4.0
shr[7, ksp:] *= 4.0
cfpr[7, :ksp] = 4.0                               # legacy direction: the factor is larger before the split
alive = np.ones((N, T_), dtype=bool)
alive[11, mi[201807]:] = False                    # taken over: last return 2018-06
alive[13, :mi[201505]] = False                    # listed in 2015-05
fwd12 = np.full((N, T_), np.nan)
cl = np.concatenate([np.zeros((N, 1)), np.cumsum(np.log1p(ret), axis=1)], axis=1)
for t in range(T_ - 12):
    fwd12[:, t] = np.expm1(cl[:, t + 13] - cl[:, t + 1])

rows = []
for j, ym in enumerate(MONTHS):
    for i in np.flatnonzero(alive[:, j]):
        rows.append((permno[i], permno[i], ym, ret[i, j], px[i, j], shr[i, j], cfpr[i, j], "Y"))
    rows.append((20001, 20001, ym, 0.01, 50.0, 500000.0, 1.0, "N"))          # foreign-incorporated common line
msf = pd.DataFrame(rows, columns=["permno", "permco", "yyyymm", "ret", "prc", "shrout", "cfpr", "usincflg"])
dvf = msf[["permno", "yyyymm"]].assign(mdv=5e6, nd=21)
gv = ["%06d" % (1000 + i) for i in range(N)]
link = pd.DataFrame({"gvkey": gv, "permno": permno, "linkprim": "P", "linkdt": pd.Timestamp("1990-01-01"),
                     "linkenddt": pd.NaT})
gics = pd.DataFrame({"gvkey": gv, "indfrom": pd.Timestamp("1990-01-01"), "indthru": pd.NaT, "gsector": sector,
                     "ggroup": [s + "10" for s in sector], "gind": [s + "1010" for s in sector],
                     "gsubind": [s + "101010" for s in sector], "src": "co_hgic"})
cus = ["C%07d" % i for i in range(N)]
names = pd.DataFrame({"permno": list(permno) + [20001], "cusip": cus + ["F0000001"], "namedt": pd.Timestamp("1990-01-01"),
                      "nend": pd.Timestamp("2099-12-31")})
cnames = pd.DataFrame({"permno": list(permno) + [20001], "ticker": ["TK%03d" % i for i in range(N)] + ["FRGN"],
                       "name": ["COMPANY %03d INC" % i for i in range(N)] + ["FOREIGN PLC"],
                       "namedt": pd.Timestamp("1990-01-01"), "nend": pd.Timestamp("2099-12-31")})
ff = pd.DataFrame({"date": [V.ym_end(m) for m in MONTHS], "mktrf": 0.005, "smb": 0.0, "hml": 0.0, "rmw": 0.0, "cma": 0.0,
                   "rf": 0.001, "umd": 0.0})

fa, fa2, fq, fx, fx2 = [], [], [], [], []
for i in range(N):
    marg = 0.04 + 0.26 * qlt[i]
    for y in range(1996, 2026):
        rev_ = 500.0 * (1 + grow[i]) ** (y - 1996) * (1 + rng.normal(0, 0.02))
        ni = marg * 0.6 * rev_
        oi = marg * rev_
        at = 1.2 * rev_
        csho = 100.0
        dd = pd.Timestamp(year=y, month=12, day=31)
        fa.append((gv[i], dd, y, rev_, ni, ni / csho, ni / csho, oi, 1.2 * oi, 0.05 * rev_, 1.1 * ni, 0.005 * rev_, 0.0, at,
                   0.1 * at, 0.2 * at, 0.02 * at, 0.08 * at, csho, csho, 1.0))
        fa2.append((gv[i], dd, y, 0.5 * at, 0.0, 0.25 * oi, 0.95 * oi))
        if y >= 2004:
            for qt in range(1, 5):
                dq = pd.Timestamp(year=y, month=3 * qt, day=1) + pd.offsets.MonthEnd(0)
                fq.append((gv[i], dq, y, qt, dq + pd.Timedelta(days=35), rev_ / 4, (1 - marg - 0.2) * rev_ / 4, oi / 4, ni / 4,
                           1.1 * ni / 4 * qt, at, 0.5 * at, 0.08 * at, 0.02 * at, 0.2 * at, 0.0, 0.0, 0.4 * at, 0.2 * at,
                           csho, 1.0))
                fx.append((gv[i], dq, y, qt, 0.05 * rev_ / 4 * qt, 1.2 * oi / 4, 0.1 * at, 0.005 * rev_ / 4, np.nan))
                fx2.append((gv[i], dq, y, qt, csho, 0.3 * at, 0.002 * ni / csho if i % 2 else np.nan))
funda = pd.DataFrame(fa, columns=["gvkey", "datadate", "fyear"] + V.FUNDA_COLS)
funda2 = pd.DataFrame(fa2, columns=["gvkey", "datadate", "fyear"] + V.FUNDA2_COLS)
refq = pd.DataFrame(fq, columns=["gvkey", "datadate", "fyearq", "fqtr", "rdq", "saleq", "cogsq", "oiadpq", "niq", "oancfy",
                                 "atq", "ceqq", "cheq", "dlcq", "dlttq", "pstkq", "mibq", "actq", "lctq", "cshoq", "ajexq"])
fqx = pd.DataFrame(fx, columns=["gvkey", "datadate", "fyearq", "fqtr"] + V.FQX_COLS)
fqx2 = pd.DataFrame(fx2, columns=["gvkey", "datadate", "fyearq", "fqtr"] + V.FQX2_COLS)

ib, ib2, ib2u, sec = [], [], [], []
for j, ym in enumerate(MONTHS):
    if ym < 200906:
        continue
    st = V.ym_end(ym) - pd.Timedelta(days=10)
    fpe = pd.Timestamp(year=ym // 100, month=12, day=31)
    e_adj = 0.05 * px[:, -1] * (1 + 0.5 * qlt) * (1 + 0.002 * j) * (1 + rng.normal(0, 0.03, N))   # today's share basis
    for i in np.flatnonzero(alive[:, j]):
        ib.append(("T%03d" % i, cus[i], st, e_adj[i], 6, "USD"))
        ib2.append(("T%03d" % i, cus[i], st, "1", fpe, e_adj[i], 3 + i % 9, "USD"))
        ib2.append(("T%03d" % i, cus[i], st, "2", fpe + pd.offsets.YearEnd(1), 1.1 * e_adj[i], 5, "USD"))
        ib2.append(("T%03d" % i, cus[i], st, "0", pd.NaT, 5.0 + 10 * grow[i] * 10, 4, "USD"))
        un = e_adj[i] * cfpr[i, j]                                    # per share at the time
        ib2u.append(("T%03d" % i, cus[i], st, "1", fpe, un, 3 + i % 9))
        ib2u.append(("T%03d" % i, cus[i], st, "2", fpe + pd.offsets.YearEnd(1), 1.1 * un, 5))
        if ym % 100 in (3, 6, 9, 12):
            sec.append((V.ym_end(ym), cus[i], 20 + int(200 * qlt[i])))
ibes = pd.DataFrame(ib, columns=["ticker", "cusip", "statpers", "meanest", "numest", "curcode"])
ibes2 = pd.DataFrame(ib2, columns=["ticker", "cusip", "statpers", "fpi", "fpedats", "meanest", "numest", "curcode"])
ibes2u = pd.DataFrame(ib2u, columns=["ticker", "cusip", "statpers", "fpi", "fpedats", "meanest", "numest"])
secf = pd.DataFrame(sec, columns=["rdate", "cusip", "nmgr"])

QE = [m for m in MONTHS if m % 100 in (3, 6, 9, 12) and 200912 <= m <= 202512]
facr = []
for ym in QE:
    j = mi[ym]
    for i in np.flatnonzero(alive[:, j]):
        facr.append((permno[i], ym, px[i, j], cfpr[i, j]))
    facr.append((20001, ym, 50.0, 1.0))
facf = pd.DataFrame(facr, columns=["permno", "yyyymm", "px", "fac"])

big = np.argsort(-(px[:, mi[201512]] * shr[:, mi[201512]]))[:300]       # the investors fish among the 300 largest
truth = {}


def simulate(name, filers, rule, q_from, q_to, seed, k=20, swap=3, extra=None):
    """filers: list of (mgrno, first quarter, last quarter, share of the book). Returns s34 rows; records the planned
    new positions and additions per investor"""
    r_ = np.random.default_rng(seed)
    held, out, n_new, n_add = [], [], 0, 0
    shares = {}
    qs = [q for q in QE if q_from <= q <= q_to]
    prev_filed = False
    for q in qs:
        j = mi[q]
        filed = any(a <= q <= b for _, a, b, _ in filers)
        cand = [i for i in big if alive[i, j] and alive[i, max(j - 3, 0)] and i not in held and i not in (7, 11, 13)]
        if rule == "quality":
            cand = [i for i in cand if qlt[i] > 0.7]
        elif rule == "skill":
            cand = [i for i in cand if qlt[i] > 0.7]
            f = np.array([fwd12[i, j] for i in cand])
            if np.isfinite(f).sum() > 10:
                cand = [c for c, v in zip(cand, f) if v >= np.nanmedian(f)]
        elif rule == "momentum":
            mom = np.array([px[i, j] / px[i, j - 12] for i in cand])
            cand = [c for c, v in zip(cand, mom) if v >= np.quantile(mom, 0.7)]
        if not held:
            pick = list(r_.choice(cand, k, replace=False))
            for i in pick:
                shares[i] = round(5e7 / px[i, j])
            held = pick
        else:
            drop = held[:swap]
            held = held[swap:]
            for i in drop:
                shares.pop(i)
            pick = list(r_.choice(cand, swap, replace=False))
            for i in pick:
                shares[i] = round(5e7 / px[i, j])
            held += pick
            if filed and prev_filed:
                n_new += swap
            up = held[0]                                               # the oldest holding is raised by half
            shares[up] = round(shares[up] * 1.5)
            if filed and prev_filed:
                n_add += 1
        book = dict(shares)
        for ex in (extra or []):
            if ex[1] <= q <= ex[2]:
                book[ex[0]] = ex[3] * (4 if (ex[0] == 7 and q >= 202009) else 1)
        for mg, a, b, part in filers:
            if a <= q <= b:
                for i, s_ in book.items():
                    if i == "F":
                        out.append((mg, V.ym_end(q), "F0000001", s_ * part, 50.0))
                    elif alive[i, j]:
                        out.append((mg, V.ym_end(q), cus[i], s_ * part, px[i, j]))
        prev_filed = filed
    truth[name] = (n_new, n_add)
    return out


s34 = []
s34 += simulate("William Harnisch", [(10678, 200912, 202512, 1.0)], "skill", 200912, 202512, 1)
s34 += simulate("Val Zlatev", [(7142, 202012, 202512, 1.0)], "random", 202012, 202512, 2)
s34 += simulate("Stan Druckenmiller", [(23704, 200912, 201012, 1.0), (13021, 201112, 202512, 1.0)], "momentum", 200912,
                202512, 3, swap=6)
s34 += simulate("Murray Stahl", [(44850, 200912, 202512, 0.5), (49373, 200912, 202512, 0.5)], "random", 200912, 202512, 4,
                extra=[(11, 201703, 201806, 700000)])
s34 += simulate("Bob Robotti", [(10247, 200912, 202512, 1.0)], "random", 200912, 202512, 5,
                extra=[(7, 201912, 202112, 400000), ("F", 201503, 201912, 300000), (13, 201506, 201712, 900000)])
s34 += simulate("Warren Buffett", [(8350, 200912, 202512, 1.0)], "random", 200912, 202512, 6)
s34 += simulate("Peter Keefe", [(5300, 200912, 202512, 1.0)], "random", 200912, 202512, 7)
s34 += simulate("Arnold Van Den Berg", [(15095, 200912, 202512, 1.0)], "quality", 200912, 202512, 8)
s34f = pd.DataFrame(s34, columns=["mgrno", "rdate", "cusip", "sh", "px34"])

wstore = {"ref_msf": msf, "ref_link": link, "ref_fq": refq, "ref_gics": gics, "ref_ibes": ibes, "ref_names": names,
          "ref_ff": ff, "rc_funda": funda, "rc_funda2": funda2, "rc_fqx": fqx, "rc_fqx2": fqx2, "rc_ibes2": ibes2,
          "rc_ibes2u": ibes2u, "rev_s34": s34f, "rev_fac": facf, "rev_names": cnames}
for y in V.SEC_YEARS:
    wstore["rc_s34sec_%d" % y] = secf[pd.to_datetime(secf.rdate).dt.year == y]
for y in range(V.CFG["y0"] + 1, V.CFG["y1"] + 1):
    wstore["ref_dv_%d" % y] = dvf[dvf.yyyymm // 100 == y]
assert set(V._needed()) == set(wstore)
_csv = {}


def roundtrip(df):
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return pd.read_csv(buf)


def load(n):
    """as on WRDS: data sets are stored as CSV and read back (keys and dates come back as numbers / text)"""
    if n not in _csv:
        _csv[n] = roundtrip(wstore[n])
    return _csv[n].copy()


DATECOLS = ("yyyymm", "datadate", "statpers", "date", "rdate")


def load_cut(cut):
    """every data set with the rows dated after the cut month removed (the look-ahead check)"""
    end = V.ym_end(cut)

    def f(n):
        d = load(n)
        for c in DATECOLS:
            if c in d.columns:
                d = d[(pd.to_numeric(d[c]) <= cut) if c == "yyyymm" else (pd.to_datetime(d[c]) <= end)]
        d = d.copy()
        if n in ("ref_ibes", "rc_ibes2"):      # an as-of file is on the share basis of its own date (split 2020-08)
            eps = (d.cusip == cus[7]) & ((d.fpi.astype(str) != "0") if "fpi" in d.columns else True)
            d.loc[eps, "meanest"] *= cfpr[7, mi[cut]]                 # per-share figures only (not the growth rate)
        return d
    return f


saved, lines = {}, []


def save(n, df):
    saved[n] = df


def out(*a):
    lines.append(" ".join(str(v) for v in a))


def quiet(*a):
    pass


# ----------------------------------------------------------------------------------------------- 4. books and flags
B = V.build(load, out)
assert B is not None
txt = "\n".join(lines)
assert "rows dated later dropped unread" in txt and re.search(r"\((\d+) rows dated later", txt).group(1) != "0"
assert "CRSP price factor direction check: -1" in txt, txt[:600]
assert "CRSP share factor direction check: +1" in txt and "0 new-position flags dropped and 0 added" in txt, txt[:900]
assert "quarters in which a number starts: 0 " in txt and "stops beside another: 0 " in txt
E, g, ev, cov = B["E"], B["g"], B["ev"], B["cov"]
assert int(E.t.max()) == 202512 and int(B["u"].yyyymm.max()) == 202512
c = cov.set_index("inv")
for nm, (n_new, n_add) in truth.items():
    assert int(c.loc[nm, "new"]) >= n_new, (nm, c.loc[nm, "new"], n_new)
    assert int(c.loc[nm, "add"]) == n_add, (nm, c.loc[nm, "add"], n_add)
# exact counts for the plain single-filer books (extras add their own new positions for Robotti)
for nm in ("William Harnisch", "Warren Buffett", "Peter Keefe", "Arnold Van Den Berg", "Val Zlatev", "Stan Druckenmiller"):
    assert int(c.loc[nm, "new"]) == truth[nm][0], (nm, c.loc[nm, "new"], truth[nm])
assert int(c.loc["Bob Robotti", "new"]) == truth["Bob Robotti"][0] + 3 and int(c.loc["Murray Stahl", "new"]) == truth["Murray Stahl"][0] + 1
# two filers summed: Stahl's weights are those of one whole book (20 or 21 equal positions)
st = g[(g.inv == "Murray Stahl") & (g.ym == 201512)]
assert len(st) == 20 and abs(st.w.sum() - 1) < 1e-9 and st.w.max() < 0.3
one = s34f[(s34f.mgrno == 44850) & (pd.to_datetime(s34f.rdate) == V.ym_end(201512))]
assert len(one) == 20 and close(g[(g.inv == "Murray Stahl") & (g.ym == 201512)].v.sum(), 2 * (one.sh * one.px34).sum(), 1e-3)
# filing gap: Druckenmiller's first family-office filing (2011-12) starts no new position; the quarter after does
dq = g[g.inv == "Stan Druckenmiller"]
assert not dq[dq.ym == 201112].new.any() and dq[dq.ym == 201203].new.sum() == 6
assert not dq[dq.ym.isin([201103, 201106, 201109])].shape[0]
# the split line: held 2019-12 .. 2021-12 with four times the shares after 2020-08: never an addition
sp = g[(g.inv == "Bob Robotti") & (g.permno == 14593)]
assert len(sp) == 9 and not sp["add"].any() and sp.new.sum() == 1 and sp.spell.nunique() == 1
assert abs(sp.shadj.max() / sp.shadj.min() - 1) < 1e-9
# the foreign line: in the book and a new position, but outside the stock set (no measures, no outcome)
fr = ev[(ev.inv == "Bob Robotti") & (ev.permno == 20001)]
assert len(fr) == 1 and bool(fr.new.iloc[0]) and not fr.has_m.iloc[0] and not fr.has_q.iloc[0]
# the newly listed line bought in its first quarter: no measures at the quarter-end before, outcome from q
ip = ev[(ev.inv == "Bob Robotti") & (ev.permno == permno[13])]
assert len(ip) == 1 and not ip.has_m.iloc[0] and ip.has_q.iloc[0] and np.isfinite(ip.x12.iloc[0])
# outcome figures: excess = own return minus the mean of the other stocks of the matched group
row = E[(E.t == 201503) & E.R12.notna()].iloc[5]
mates = E[(E.t == 201503) & (E.gid == row.gid) & (E.permno != row.permno)]
assert close(row.x12, row.R12 - mates.R12.mean(), 1e-9) and len(mates) >= V.MIN_GROUP
j0 = mi[201503]
i0 = int(np.flatnonzero(permno == row.permno)[0])
assert close(row.R12, np.prod(1 + ret[i0, j0 + 1:j0 + 13]) - 1, 1e-9)
assert close(E[(E.t == 201503) & (E.permno == row.permno)].R12f.iloc[0], np.prod(1 + ret[i0, j0 + 3:j0 + 15]) - 1, 1e-9)
assert E[E.t == 202503].R12.isna().all() and E[E.t == 202412].R12.notna().all() and E[E.t == 202412].R12f.isna().all()
assert E[E.t == 202212].R36.notna().all() and E[E.t == 202303].R36.isna().all()
# the taken-over line: after its last return the window takes the sector's equal-weight return
tk = E[(E.t == 201803) & (E.permno == permno[11])]
assert len(tk) == 1 and np.isfinite(tk.R12.iloc[0]) and not len(E[(E.t == 201809) & (E.permno == permno[11])])
# while held: Harnisch's closed spells run from q to the quarter-end after the last report
h1 = ev[(ev.inv == "William Harnisch") & ev.new & ev.closed & ev.has_q].iloc[0]
assert h1.mh == 3 * (V.qi_of(int(h1.end_ym)) - V.qi_of(int(h1.q))) and h1.end_ym == V.ym_add(int(h1.x_ym), 3)
i1 = int(np.flatnonzero(permno == h1.permno)[0])
assert close(h1.Rh, np.prod(1 + ret[i1, mi[int(h1.q)] + 1:mi[int(h1.end_ym)] + 1]) - 1, 1e-9)
# S4: the place while held = (rank inside the matched group of q - 0.5) / stocks in the group, from the window returns
nchk = 0
for _, hh in ev[(ev.inv == "William Harnisch") & ev.new & ev.closed & ev.has_q].head(40).iterrows():
    rq_ = E.iloc[int(hh.row_q)]
    mates = E[(E.gid == rq_.gid) & (E.permno != hh.permno)]
    j0_, j1_ = mi[int(hh.q)], mi[int(hh.end_ym)]
    im = [int(np.flatnonzero(permno == p_)[0]) for p_ in mates.permno]
    if not all(alive[i_, j0_ + 1:j1_ + 1].all() for i_ in im):
        continue
    Rm = np.array([np.prod(1 + ret[i_, j0_ + 1:j1_ + 1]) - 1 for i_ in im])
    assert close(hh.xh, hh.Rh - Rm.mean(), 1e-9) and close(hh.ph, ((Rm < hh.Rh).sum() + 0.5) / (len(Rm) + 1.0), 1e-12)
    nchk += 1
assert nchk >= 10 and "bh" not in ev.columns
print("books: new positions, additions, split, two filers, filing gap, foreign and new lines, outcomes: OK")

# --------------------------------------------------------------------------------------------- 5. no look-ahead
CUT = 201612
Bc = V.build(load_cut(CUT), quiet)
Ec, gc = Bc["E"], Bc["g"]
a_ = E[E.t <= CUT].sort_values(["t", "permno"]).reset_index(drop=True)
b_ = Ec[Ec.t <= CUT].sort_values(["t", "permno"]).reset_index(drop=True)
assert len(a_) == len(b_) and (a_.permno.values == b_.permno.values).all() and len(a_) > 10000
for k in V.KEYS:
    for pre in ("", "p_", "r_", "c_"):
        x_, y_ = a_[pre + k].to_numpy(float), b_[pre + k].to_numpy(float)
        assert np.allclose(x_, y_, rtol=1e-9, atol=1e-12, equal_nan=True), "look-ahead in %s%s" % (pre, k)
    assert a_[k].notna().mean() > 0.3, "measure %s is mostly missing in the mock (%.2f)" % (k, a_[k].notna().mean())
assert (a_.cell.values == b_.cell.values).all() and (a_.in_r3.values == b_.in_r3.values).all()
ga = g[g.ym <= CUT].sort_values(["inv", "ym", "permno"]).reset_index(drop=True)
gb = gc[gc.ym <= CUT].sort_values(["inv", "ym", "permno"]).reset_index(drop=True)
assert len(ga) == len(gb)
for col in ("new", "add", "conv_a", "conv_b"):
    assert (ga[col].values == gb[col].values).all(), col
assert np.allclose(ga.w.values, gb.w.values) and (ga["rank"].values == gb["rank"].values).all()
print("no look-ahead: measures, places, cells and book flags unchanged when every input is cut at %d: OK" % CUT)

# ------------------------------------------------------------------------------------------------ 6. report()
lines.clear()
V.report(load, save, out, part=1)
t1 = "\n".join(lines)
assert "## 3. Roster pooled" in t1 and "## 4. Control pooled" in t1 and "## 5. Count of looks" in t1 and "done" in t1
assert "PULLS INCOMPLETE" not in t1
m = re.search(r"window 12L stock-quarters\s+(\d+)\s+beat ([\d.]+)%  win ([\d.]+)%  lose ([\d.]+)%  mean excess ([+-][\d.]+)", t1)
assert m and abs(float(m.group(2)) - 50) < 1.0 and abs(float(m.group(3)) - 20) < 2.5 and abs(float(m.group(5))) < 0.2, m and m.groups()
assert abs(float(m.group(3)) - float(m.group(4))) < 0.3, m.groups()      # winners and losers are symmetric
cl_ = re.search(r"roster investors (\d+), roster pool (\d+), control pool (\d+) .*?0\.025 / (\d+) = ([\d.]+)", t1, re.S)
assert cl_ and int(cl_.group(4)) == 10 + int(cl_.group(1)) + int(cl_.group(2)) + int(cl_.group(3)), cl_ and cl_.groups()
assert int(cl_.group(3)) >= 1 and close(float(cl_.group(5)), round(0.025 / int(cl_.group(4)), 5), 1e-9)   # M1
U = V.universe_wd(E)
assert U["roe"] > 0.03 and U["opm"] > 0.03, U         # the planted quality premium shows in the whole stock set
lines.clear()
V.report(load, save, out, part=2)
t2 = "\n".join(lines)
assert "## William Harnisch" in t2 and "## Val Zlatev" in t2 and "## Paul Singer" in t2 and "## Nathaniel August" in t2
blk = t2.split("## William Harnisch")[1].split("## Val Zlatev")[0]
hd = re.search(r"HEADLINE \(spec 8\.2\): mean 12-month excess of the profile set from the quarter-end ([+-][\d.]+) pts, p ([\d.]+)", blk)
assert hd and float(hd.group(1)) > 8 and float(hd.group(2)) < 0.01, hd and hd.groups()      # the skilled buyer
roe = re.search(r"^roe\s+quali \|\s+(\d+) \|\s+([\d.]+)\s+([\d.]+) \|\s+([+-][\d.]+)", blk, re.M)
assert roe and float(roe.group(4)) > 0.15, roe and roe.groups()                             # he buys quality
assert "P weights (fit purchases" in blk and re.search(r"roe \+0\.\d\d", blk)
wh = re.search(r"NEW1: \d+ purchases.*?while held\s+(\d+)\s+([\d.]+)\s+([+-][\d.]+)\s+([+-][\d.]+)\s+([\d.]+)\s+([\d.]+) ", blk, re.S)
assert wh and float(wh.group(2)) > 60 and float(wh.group(5)) > float(wh.group(6)), wh and wh.groups()   # S4: win and lose shares
assert re.search(r"counts as the peer median: \d+% of the scored stock-quarters, \d+% of the look-alikes", blk)       # S3
lift = re.search(r"P score:.*?recall, check purchases\s+n (\d+): look-alikes ([\d.]+)%, base ([\d.]+)%, lift ([\d.]+)", blk, re.S)
assert lift and float(lift.group(4)) >= 2.0, lift and lift.groups()                         # the profile finds later buys
assert re.search(r"look-alike stocks in his sectors, 12 months: dates \d+, stocks per date \d+, mean excess \+", blk)
sel = re.search(r"check years, profile from the fit years\s+n\s+(\d+): purchases ([+-][\d.]+) pts = same-profile stocks "
                r"([+-][\d.]+) \(style\) \+ difference ([+-][\d.]+) \[([+-][\d.]+), ([+-][\d.]+)\]", blk)
assert sel and float(sel.group(4)) > 8 and float(sel.group(5)) > 0 and float(sel.group(3)) > 1, sel and sel.groups()
assert abs(float(sel.group(2)) - float(sel.group(3)) - float(sel.group(4))) < 0.11           # the split adds up
cs = re.search(r"pooled control, style and selection.*?check years, profile from the fit years\s+n\s+(\d+): purchases "
               r"([+-][\d.]+) pts = same-profile stocks ([+-][\d.]+) \(style\) \+ difference ([+-][\d.]+)", t1, re.S)
assert cs and abs(float(cs.group(4))) < 4, cs and cs.groups()          # buyers without skill: no selection part
zb = t2.split("## Val Zlatev")[1].split("## Paul Singer")[0]
assert "not checkable" in zb and "no 13F holding matched" in t2.split("## Paul Singer")[1]
lines.clear()
V.report(load, save, out, part=3)
t3 = "\n".join(lines)
rb = t3.split("## Bob Robotti")[1].split("## Glenn Greenberg")[0]
hd = re.search(r"HEADLINE \(spec 8\.2\): mean 12-month excess of the profile set from the quarter-end ([+-][\d.]+) pts, p ([\d.]+)", rb)
assert hd and abs(float(hd.group(1))) < 6 and float(hd.group(2)) > 0.01, hd and hd.groups()  # the random buyer
lift = re.search(r"P score:.*?recall, check purchases\s+n (\d+): look-alikes ([\d.]+)%, base ([\d.]+)%, lift ([\d.]+)", rb, re.S)
assert (lift is None) or float(lift.group(4)) < 2.0
lines.clear()
V.report(load, save, out, part=6)
assert "no investor in part 6" in "\n".join(lines)
allt = t1 + t2 + t3
for bad in ("COMPANY", "TK0", "TK1", "FRGN", "C0000", "F0000001", "14593", "20001"):
    assert bad not in allt, "identifier %r in the report" % bad
for tx in (t2, t3):                               # investor blocks hold no number that could be a line number
    assert not re.search(r"\b[12]\d{4}\b", tx[tx.index("=" * 20):]), re.search(r"\b[12]\d{4}\b", tx[tx.index("=" * 20):])
lines.clear()
V.positions(load, save, out)
P = saved["eq_rev_positions"]
ptxt = "\n".join(lines)
assert len(P) == len(ev) and "COMPANY" not in ptxt and "TK0" not in ptxt and "ALL DONE" in ptxt
assert P.company.notna().all() and {"investor", "company", "ticker", "purchase_quarter", "pe", "place_roe", "excess_12m_pts",
                                    "result_12m", "excess_while_held_pts", "place_while_held", "reports_break_off",
                                    "still_held_at_last_filing"} <= set(P.columns)
assert not (P.still_held_at_last_filing & P.reports_break_off).any()
dg = P[P.investor == "Stan Druckenmiller"]                           # his reports stop for three quarters in 2011
assert dg.reports_break_off.sum() >= 1 and (dg[dg.reports_break_off].last_reported_quarter_end == 201012).all()
assert (P[P.investor == "Bob Robotti"].company == "FOREIGN PLC").sum() == 1
assert set(P.result_12m.unique()) <= {"winner", "loser", "middle", ""}
x_ = P[(P.investor == "William Harnisch") & P.excess_12m_pts.notna()]
assert x_.excess_12m_pts.mean() > 8 and (x_.group == "roster").all()

# a missing stored data set stops the run before anything is computed
lines.clear()
V.report(lambda n: (_ for _ in ()).throw(KeyError(n)) if n == "rc_fqx2" else load(n), save, out, part=1)
assert "PULLS INCOMPLETE (rc_fqx2)" in "\n".join(lines)
print("report(): planted effects found, counts only, no identifier; positions() stored unprinted: OK")

# ----------------------------------------------------------------------- 6b. industries() (1.1.0, A20 item 4)
lines.clear()
V.industries(load, save, out, part=1)
ti = "\n".join(lines)
assert "## 0. The stock set" in ti and "## 1. Roster pooled" in ti and "## 2. Control pooled" in ti and "done" in ti, ti[:400]
assert "I1 sectors" in ti and "I2 industry groups" in ti and "I3 industries" in ti and "Q quartiles" in ti
assert not re.search(r"excess|beat|return of|outcome", ti), "industries() prints no return"
# every printed cell has at least MIN_CELL purchases; shares of the sectors add up to at most 100
blk = ti.split("## 1. Roster pooled")[1].split("## 2. Control pooled")[0]
rows = re.findall(r"^  (?:[A-Z][a-z ]+?)\s+(\d+)\s+([\d.]+)\s", blk.split("I2 industry groups")[0].split("I1 sectors")[1], re.M)
assert rows and all(int(n_) >= V.MIN_CELL for n_, _ in rows) and sum(float(s_) for _, s_ in rows) <= 100.5, rows
gr = re.findall(r"^  (\d{4}) .{36}\s+(\d+)\s+([\d.]+)", blk, re.M)
assert gr and all(int(n_) >= V.MIN_CELL for _, n_, _ in gr), gr[:5]
# the group shares are recomputed here from the events and the codes
Bi = V.build(load, quiet)
Gi = V.industry_codes(Bi)
ros = [r_["name"] for r_ in V.INVESTORS if r_["group"] == "roster"]
pp = []
for nm_ in ros:
    d_, ps_, _ = V.investor_events(Bi["ev"], nm_)
    pp.append(d_[d_[V.SETCOL[ps_]] & d_.has_m])
pp = pd.concat(pp, ignore_index=True).merge(Gi.rename(columns={"t": "tm"}), on=["permno", "tm"], how="left")
vc = pp.ggroup.value_counts()
for code, n_, sh in gr:
    assert int(n_) == int(vc[code]) and abs(float(sh) - 100.0 * vc[code] / len(pp)) < 0.06, (code, n_, sh)
qm = re.search(r"^  ep\s+(\d+) \|\s+([-\d.e+]+)\s+([-\d.e+]+)\s+([-\d.e+]+) \|", blk, re.M)
vv = pd.to_numeric(pp["ep"], errors="coerce").dropna()
assert qm and int(qm.group(1)) == len(vv) and abs(float(qm.group(3)) - vv.median()) <= 2e-4 * max(1.0, abs(vv.median())), qm and qm.groups()
lines.clear()
V.industries(load, save, out, part=2)
t2i = "\n".join(lines)
assert t2i.count("## ") == min(V.BLOCK, len(ros)) and "profile set" in t2i
lines.clear()
V.industries(lambda n: (_ for _ in ()).throw(KeyError(n)) if n == "rc_fqx2" else load(n), save, out, part=1)
assert "PULLS INCOMPLETE" in "\n".join(lines)
print("industries(): sections present, no return printed, cells of %d or more, group shares and a quartile recomputed: OK" % V.MIN_CELL)

# ------------------------------------------------------------------------------------- 7. the jobs pass the seal check
import json  # noqa: E402
import tempfile  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "tools", "equity"))
import seal_check  # noqa: E402
JOBS = os.path.join(HERE, "..", "tools", "wrdsq", "jobs")
for jn in ("eq_rev_pull_v1.json", "eq_rev_v1.json", "eq_ind_v1.json"):
    ok, msgs, extra = seal_check.check_job(os.path.join(JOBS, jn), [LIB])
    assert ok, (jn, msgs)
    assert extra.get("code_sha256") == seal_check.code_hash(open(os.path.join(LIB, "eq_rev.py")).read())
job = json.load(open(os.path.join(JOBS, "eq_rev_v1.json")))
assert [s_.get("do") for s_ in job["steps"]] == ["python"] * 6 + ["export"] and job["steps"][-1]["names"] == ["eq_rev_positions"]


def refused(j):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(j, f)
    ok_, msgs_, _ = seal_check.check_job(f.name, [LIB])
    os.unlink(f.name)
    return not ok_


assert refused(dict(job, steps=job["steps"][:-1] + [{"do": "export", "names": ["ref_msf"]}]))          # another data set
assert refused(dict(job, steps=[{"do": "python", "code": "import eq_rev\neq_rev.build(load, out)"}]))   # not registered
assert refused(dict(job, steps=[{"do": "python", "code": "import eq_rev\neq_rev.report(load, save, print, part=1)"}]))
assert refused(dict(job, steps=[{"do": "pull", "name": "x", "sql": "select 1"}]))
assert refused({"name": "eq_other_v1", "steps": [{"do": "python", "code": "import eq_rev\neq_rev.positions(load, save, out)"}]})
assert refused({"name": "eq_rev_pull_v1", "steps": [{"do": "export", "names": ["eq_rev_positions"]}]})   # pull job: no export
assert refused({"name": "eq_ind_v1", "steps": [{"do": "python", "code": "import eq_rev\neq_rev.positions(load, save, out)"}]})   # not for this name
assert refused({"name": "eq_ind_v1", "steps": [{"do": "export", "names": ["eq_rev_positions"]}]})          # no export
print("seal check: the three jobs pass; other exports, functions, arguments and job names are refused: OK")
print("REV SMOKE OK")
