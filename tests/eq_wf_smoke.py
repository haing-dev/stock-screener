"""Smoke test for tools/equity/wrds/eq_wf.py (forward purchase study, V04_REGISTRATION A21, T007) on invented data.

1. eq_wf imports eq_rev and copies none of its functions; the registered constants are those of the spec.
2. pull(): resumable, one data set per quarter-end, server-side filter and aggregation on tfn.s34, the eq_ref data
   sets are reused, error text carries no filer number.
3. Hand cases: picker test (5-150 stocks, $100m, prior quarter filed, 8 earlier passing quarter-ends, not
   consecutive); NEW1 and exits (raw holdings without a price count as held); home sector from earlier quarters only;
   record from windows ended by q only (p + 14 months <= q, both sides of the boundary; good purchases in the future
   are not known); shrink formula; thirds; calendar portfolio by hand (months with < 20 positions left out and
   counted); monthly excess against a direct computation; the too-few rule; the section-8 rule.
4. Mutation check: the hand cases FAIL on copies of eq_wf with look-ahead planted (home sector reads q, record lag 11,
   q counted among the earlier quarters).
6. seal_check: an exempt module may import eq_rev only when declared (imports_exempt), when eq_rev has its own entry
   and when eq_rev's file has its registered hash (temporary copies of the exempt file, never the real one).
5. End to end on an invented market: report() runs, refuses while a pull is missing, finds a planted specialist edge,
   prints no filer number, investor name, CRSP line or company; picker states and records up to a cut date are the
   same when every input is cut at that date.

python3 tests/eq_wf_smoke.py   ->  WF SMOKE OK
"""
import ast
import importlib.util
import io
import os
import re
import sys
import tempfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "tools", "equity", "wrds")
sys.path.insert(0, LIB)
import eq_rev as R  # noqa: E402
import eq_wf as W  # noqa: E402

SRC = os.path.join(LIB, "eq_wf.py")
NCHECK = [0]


def ok(cond, msg):
    NCHECK[0] += 1
    assert cond, msg


# ------------------------------------------------------------------------------- 1. imports, no copies, constants
tree = ast.parse(open(SRC).read())
mine = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
rev = {n.name for n in ast.parse(open(os.path.join(LIB, "eq_rev.py")).read()).body
       if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
shared = (mine & rev) - {"pull", "report", "build", "books", "_needed", "_clean"}
ok(not shared, "eq_wf redefines eq_rev functions: %s" % sorted(shared))
imps = {a.name for n in tree.body if isinstance(n, ast.Import) for a in n.names}
ok("eq_rev" in imps, "eq_wf must import eq_rev")
ok(W.VERSION == "eq_wf-1.0.0", "version")
ok((W.NMIN, W.NMAX, W.VMIN, W.NEARLIER) == (5, 150, 1e8, 8), "section 3 constants")
ok(W.W1 == 0.01 and W.START == 2 and W.HORIZONS == (3, 6, 12, 24, 36), "section 4 constants")
ok((W.SPEC_A, W.SPEC_B, W.REC_N, W.SHRINK, W.REC_LAG) == (0.5, 0.7, 8, 20, 14), "section 5 constants")
ok((W.MIN_POS, W.NW_LAGS, W.TOO_FEW_N, W.TOO_FEW_M, W.T_BAR) == (20, 6, 30, 10, 2.0), "sections 6-8 constants")
ok(W.P_ALL == (201112, 202409) and W.P_REC == (201312, 202409), "purchase quarter ranges")
print("1. imports eq_rev, no copied function, registered constants: OK")

# ---------------------------------------------------------------------------------------------------- 2. pull()
queries, store = [], {}


def mk_sql(fail_h=False):
    def sql(q):
        queries.append(q)
        if q.startswith("/* eqwf m"):
            ok("from tfn.s34" in q and "fdate = rdate" in q and "shares > 0" in q and "group by mgrno, cusip" in q,
               "s34 filtered and aggregated on the server")
            d = re.search(r"rdate = '(\d{4}-\d{2}-\d{2})'", q).group(1)
            ok(q.count("rdate = '") == 1, "one quarter-end per query")
            ok("usincflg = 'Y'" in q and "rk <= 3300" in q and "rk <= 2900" in q, "loose stock set on the server")
            ym = int(d[:4]) * 100 + int(d[5:7])
            return pd.DataFrame({"mgrno": [111111, 222222], "nall": [30, 3], "n_hi": [30, 3], "n_lo": [30, 3],
                                 "v_hi": [3e8 + ym, 1e9]})
        if q.startswith("/* eqwf h"):
            ok(q.count("rdate = '") == 1 and "mgrno in (111111)" in q, "holdings only of loose-pass filers")
            if fail_h:
                raise RuntimeError("relation error near mgrno 111111 permno 55555")
            return pd.DataFrame({"mgrno": [111111], "permno": [1], "sh": [1.0]})
        raise AssertionError("unexpected query: " + q[:60])
    return sql


def load_mem(n):
    if n not in store:
        raise KeyError(n)
    return store[n]


plines = []
for n in W.REUSE:
    store[n] = pd.DataFrame({"x": [1]})
W.pull(mk_sql(fail_h=True), lambda n, d: store.__setitem__(n, d), load_mem, lambda *a: plines.append(" ".join(map(str, a))),
       budget=10 ** 9)
txt = "\n".join(plines)
ok("FAILED" in txt and "111111" not in txt and "55555" not in txt, "error text masks numbers: " + txt[-300:])
ok("left for the next run" in txt, "incomplete pull says so")
nm = len([q for q in queries if q.startswith("/* eqwf m")])
ok(nm == len(R.quarter_ends(W.QM0, W.QM1)) == 61, "one wf_m per quarter-end 2009-12..2024-12")
queries.clear()
plines.clear()
W.pull(mk_sql(), lambda n, d: store.__setitem__(n, d), load_mem, lambda *a: plines.append(" ".join(map(str, a))),
       budget=10 ** 9)
ok(not [q for q in queries if q.startswith("/* eqwf m")], "wf_m not pulled twice")
ok(len([q for q in queries if q.startswith("/* eqwf h")]) == 60, "one wf_h per quarter-end 2009-12..2024-09")
ok("ALL PULLS COMPLETE" in "\n".join(plines), "complete")
queries.clear()
W.pull(mk_sql(), lambda n, d: store.__setitem__(n, d), load_mem, lambda *a: None, budget=10 ** 9)
ok(not queries, "resumable: nothing pulled again")
del store["ref_msf"]
plines.clear()
W.pull(mk_sql(), lambda n, d: store.__setitem__(n, d), load_mem, lambda *a: plines.append(" ".join(map(str, a))))
ok(not queries and "stored eq_ref data sets missing: ref_msf" in "\n".join(plines), "reused data sets are not pulled")
print("2. pull(): server-side s34 queries per quarter-end, resumable, reuse of eq_ref sets, masked errors: OK")

# ----------------------------------------------------------------------------------------------- 3. hand cases
Q = R.quarter_ends(200912, 201312)          # 17 quarter-ends
SECS4 = ["10", "20", "45", "35"]


def mkE(nst=200):
    rows = []
    for q in Q:
        for i in range(nst):
            rows.append((1000 + i, q, 10.0, SECS4[i % 4]))
    return pd.DataFrame(rows, columns=["permno", "t", "prc", "gsector"])


def holdings(mg, q, stocks, val=2.5e7, sh=None):
    return [(mg, q, s_, (val / 10.0) if sh is None else sh) for s_ in stocks]


def hand_picker(Wm):
    E0 = mkE()
    H, M = [], []
    base = list(range(1000, 1010))                              # 10 stocks x $25m = $250m
    for k, q in enumerate(Q[:10]):                              # A: passes Q0..Q9
        H += holdings(1, q, base)
        M.append((1, q, 10))
    for k, q in enumerate(Q[:10]):                              # B: fails at Q4 (4 stocks), passes the rest
        H += holdings(2, q, base[:4] if k == 4 else base)
        M.append((2, q, 10))
    for k, q in enumerate(Q[:10]):                              # C: 151 stocks at Q8, $99m at Q9
        if k == 8:
            H += holdings(3, q, list(range(1000, 1151)), val=1e6)
        elif k == 9:
            H += holdings(3, q, base, val=9.9e6)
        else:
            H += holdings(3, q, base)
        M.append((3, q, 10))
    for k, q in enumerate(Q[:11]):                              # D: no filing at Q9
        if k == 9:
            continue
        H += holdings(4, q, base)
        M.append((4, q, 10))
    for k, q in enumerate(Q[:11]):                              # E: filed at Q9 with no stock-set holding
        if k != 9:
            H += holdings(5, q, base)
        M.append((5, q, 3))
    H = pd.DataFrame(H, columns=["mgrno", "q", "permno", "sh"])
    M = pd.DataFrame(M, columns=["mgrno", "q", "nall"])
    bk, mq, filed, held = Wm.books(H, M, E0)
    pk = Wm.picker_table(mq, filed).set_index(["mgrno", "q"])
    pick = lambda m, k: bool(pk.picker.get((m, Q[k]), False))  # noqa: E731
    ok(not pick(1, 7) and pick(1, 8) and pick(1, 9), "A: picker from the 9th passing quarter (8 earlier)")
    ok(not pick(2, 4) and not pick(2, 8) and pick(2, 9), "B: 8 earlier passing quarter-ends, not consecutive")
    ok(not pick(3, 8) and not pick(3, 9), "C: 151 stocks / $99m fail")
    ok(not pick(4, 10), "D: no filing the quarter before")
    ok(pick(5, 10), "E: a filing without stock-set holdings counts as filed")
    ok(int(pk.k_before.get((2, Q[9]))) == 8, "B: 8 earlier passing")
    return True


def hand_new1_exit(Wm):
    E0 = mkE()
    base = list(range(1000, 1010))
    H = []
    for q in Q[:8]:
        H += holdings(1, q, base)
    q7, q8 = Q[7], Q[8]
    H += holdings(1, q7, [1100], val=2e7)                       # s5: 1%+ at q7, gone at q8 -> exit
    H += holdings(1, q7, [1101], val=1e6)                       # s6: below 1% at q7, gone -> no exit
    H += holdings(1, q7, [1102], val=2e7)                       # s7: 1%+ at q7, at q8 only as a raw row -> no exit
    H += holdings(1, q7, [1103], sh=np.nan)                     # s3: raw row only at q7 -> not new at q8
    H += holdings(1, q8, base)
    H += holdings(1, q8, [1104], val=2e7)                       # s1: new, 1%+ -> NEW1
    H += holdings(1, q8, [1105], val=1e6)                       # s2: new, below 1% -> no
    H += holdings(1, q8, [1103], val=2e7)                       # s3
    H += holdings(1, q8, [1102], sh=np.nan)
    H = pd.DataFrame(H, columns=["mgrno", "q", "permno", "sh"])
    M = pd.DataFrame([(1, q, 10) for q in Q[:9]], columns=["mgrno", "q", "nall"])
    bk, mq, filed, held = Wm.books(H, M, E0)
    pk = Wm.picker_table(mq, filed)
    pu = Wm.purchases(pk, bk, held)
    ex = Wm.exits(pk, bk, held, E0)
    ok(set(pu.permno) == {1104} and set(pu.q) == {q8}, "NEW1: only s1 (%s)" % sorted(pu.permno))
    ok(set(ex.permno) == {1100} and set(ex.q) == {q8} and set(ex.q0) == {q7}, "exits: only s5 (%s)" % sorted(ex.permno))
    w = bk[(bk.q == q8)].set_index("permno").w
    ok(abs(w.sum() - 1) < 1e-12 and abs(w[1104] - 2e7 / (2.5e8 + 2e7 + 1e6 + 2e7)) < 1e-12, "weights of the book")
    return True


def hand_home(Wm):
    """diversified for 9 quarters (25% in each of 4 sectors), then 100% in sector 45 from Q9"""
    E0 = mkE()
    div = list(range(1000, 1012))                               # 12 stocks over the 4 sectors
    conc = [1000 + i for i in range(200) if SECS4[i % 4] == "45"][:12]
    H, M = [], []
    for k, q in enumerate(Q):
        H += holdings(1, q, conc if k >= 9 else div)
        M.append((1, q, 12))
    H = pd.DataFrame(H, columns=["mgrno", "q", "permno", "sh"])
    M = pd.DataFrame(M, columns=["mgrno", "q", "nall"])
    bk, mq, filed, held = Wm.books(H, M, E0)
    pk = Wm.home_table(Wm.picker_table(mq, filed), bk).set_index(["mgrno", "q"])
    sh = lambda k: float(pk.home_share.get((1, Q[k])))  # noqa: E731
    ok(abs(sh(9) - 0.25) < 1e-12 and not pk.spec.get((1, Q[9])), "turns concentrated AT q: not a specialist at q")
    exp = {10: (7 * 0.25 + 1) / 8, 11: (6 * 0.25 + 2) / 8, 12: (5 * 0.25 + 3) / 8, 13: (4 * 0.25 + 4) / 8}
    for k, v in exp.items():
        ok(abs(sh(k) - v) < 1e-12, "home share at Q%d %.4f vs %.4f" % (k, sh(k), v))
    ok(not pk.spec.get((1, Q[11])) and pk.spec.get((1, Q[12])) and pk.home.get((1, Q[12])) == "45", "spec from Q12")
    ok(not pk.spec70.get((1, Q[13])) and pk.spec70.get((1, Q[14])), "70% line from Q14 ((3x.25+5)/8 = .72)")
    return True


def hand_record(Wm):
    """record from windows ended by q only; shrink; thirds"""
    qs = R.quarter_ends(201112, 201712)
    rows = []
    for m in range(1, 7):
        for q in qs:
            rows.append((m, q, True, m == 6))                  # m 6 is a specialist (own class)
    pk = pd.DataFrame(rows, columns=["mgrno", "q", "picker", "spec"])
    ev = []
    for m in range(1, 6):
        for p_ in qs[:10]:                                       # 10 purchases each, 2011-12 .. 2014-03
            ev.append((m, p_, 0.01 * m, False))
    for p_ in qs[12:22]:                                         # m 6: good purchases that lie in the future
        ev.append((6, p_, 0.50, True))
    ev = pd.DataFrame(ev, columns=["mgrno", "q", "x", "cls"])
    rec = Wm.record_table(pk, ev).set_index(["mgrno", "q"])
    p8 = qs[7]                                                   # the 8th purchase of m 1..5
    q_in, q_out = R.ym_add(p8, 15), R.ym_add(p8, 12)              # first quarter-end with p + 14 <= q, and the one before
    ok(R.ym_add(p8, 14) <= q_in and R.ym_add(p8, 14) > q_out, "boundary set-up")
    ok(int(rec.n.get((1, q_out))) == 7 and not rec.has_rec.get((1, q_out)), "p + 14 > q: purchase not known yet")
    ok(int(rec.n.get((1, q_in))) == 8 and rec.has_rec.get((1, q_in)), "p + 14 <= q: known")
    # shrink at q_in for m 3: n 8, r .03, g = mean of the known non-specialist purchases (8 each of m 1..5) = .03
    r_ = rec.loc[(3, q_in)]
    g = np.mean([0.01 * m for m in range(1, 6)])
    ok(abs(r_.g - g) < 1e-12 and abs(r_.s - (8 * 0.03 + 20 * g) / 28) < 1e-12, "shrink formula")
    late = R.ym_add(qs[9], 15)
    ok(abs(rec.loc[(5, late)].s - (10 * 0.05 + 20 * g) / 30) < 1e-12, "shrink with n 10")
    th = rec.xs(late, level="q")
    ok(list(th.loc[[1, 2, 3, 4, 5]].rgroup) == ["bottom", "mid", "mid", "top", "top"], "thirds on s")
    first6 = R.ym_add(qs[19], 15)                                # m 6 known only once 8 windows have ended
    before = R.ym_add(qs[19], 12)
    ok(not rec.has_rec.get((6, before), False) and pd.isna(rec.rgroup.get((6, before))), "future winner not R-top early")
    ok(rec.has_rec.get((6, first6), False) if first6 <= qs[-1] else True, "known after p + 14")
    # class pool: m 6 (specialist) uses only specialist purchases
    if first6 <= qs[-1]:
        ok(abs(rec.loc[(6, first6)].g - 0.50) < 1e-12, "g of the specialist class")
    return True


for f in (hand_picker, hand_new1_exit, hand_home, hand_record):
    f(W)
print("3a. picker test, NEW1 and exits, home sector from earlier quarters, record boundary, shrink, thirds: OK")

# calendar by hand
lg = []
for m_ in range(1, 15):
    ym = R.ym_add(201512, m_)
    for e_ in range(25 if m_ < 14 else 5):
        lg.append((e_, ym, 0.001 * m_ + (0.01 if e_ % 2 else -0.01)))
lg = pd.DataFrame(lg, columns=["ev", "ym", "x"])
s, dropped = W.calendar(lg)
ok(dropped == 1 and len(s) == 13 and s.npos.eq(25).all(), "month with 5 positions left out and counted")
exp_mean = np.mean([0.001 * m_ + (12 * 0.01 - 13 * 0.01) / 25 for m_ in range(1, 14)])
st = W.cal_stats(s)
ok(abs(st["ann"] - 12 * exp_mean) < 1e-12 and st["n"] == 13 and st["npos"] == 25, "calendar mean by hand")
ok(abs(st["t"] - s.x.mean() / R.nw_se(s.x.to_numpy(), 6)) < 1e-12, "t from eq_rev nw_se, 6 lags")
h1, h2 = W.halves(s)
ok(len(h1) == 7 and len(h2) == 6 and h1.ym.max() < h2.ym.min(), "halves of the months")
d = W.diff_series(s, s.assign(x=s.x - 0.002))
ok(np.allclose(d.x, 0.002), "difference month by month")
# too few
mk = lambda n, m: pd.DataFrame({"mgrno": np.arange(n) % m, "q": 201512})  # noqa: E731
ok(W.too_few(mk(29, 10)) and W.too_few(mk(30, 9)) and not W.too_few(mk(30, 10)), "too-few rule (30, 10)")
# section 8
C = lambda a, t, h1_, h2_: dict(ann=a, t=t, h1=h1_, h2=h2_)  # noqa: E731
good, flat = C(0.03, 2.4, 0.02, 0.04), C(0.01, 0.8, 0.01, 0.01)
ok(W.reading(good, flat)[0] == "A" and W.reading(good, flat)[2] == {"S-own": 0.40, "R-top": 0.0}, "edge for one")
ok(W.reading(flat, good)[2] == {"S-own": 0.0, "R-top": 0.40}, "edge for the other")
ok(W.reading(good, good)[2] == {"S-own": 0.20, "R-top": 0.20} and W.reading(good, good)[1]["purchases"] == 0.40, "both")
ok(W.reading(flat, flat)[0] == "B" and W.reading(flat, flat)[1] == {"figures": 0.70, "judgment": 0.10,
                                                                     "sector drivers": 0.10, "purchases": 0.10}, "none")
ok(W.reading(C(0.05, 3.0, 0.08, -0.01), None)[0] == "B", "t >= 2 but one half negative: not shown; too few: not shown")
ok(not W.edge_shown(C(0.05, 1.99, 0.05, 0.05)) and W.edge_shown(C(0.05, 2.0, 0.05, 0.05)), "t bar 2.0 inclusive")
# raw holding keys and the best-tenth share
ks = W.hkey([999999, 999999, 1, 1], [202512, 200912, 202512, 202512], [999999, 999999, 10001, 10002])
ok(len(set(ks.tolist())) == 4 and ks.max() < 2 ** 63 - 1, "holding keys distinct, no overflow")
hk = np.unique(W.hkey([5, 5], [201003, 201006], [77, 78]))
ok(list(W.is_held(hk, [5, 5, 5, 6], [201003, 201006, 201006, 201003], [77, 78, 77, 77])) == [True, True, False, False],
   "is_held")
ok(abs(W.top_tenth_share(np.arange(1, 21)) - (20 + 19) / 210) < 1e-12 and np.isnan(W.top_tenth_share([-1, 0.5])),
   "best tenth share (undefined when the sum is not positive)")
print("3b. calendar portfolio by hand, halves, differences, too-few rule, section-8 rule: OK")

# ---------------------------------------------------------------------------------------- 4. mutation check
MUTANTS = [("home sector reads q", "rolling(NEARLIER, min_periods=NEARLIER).mean().shift(1)",
            "rolling(NEARLIER, min_periods=NEARLIER).mean()", hand_home),
           ("record lag 11 months", "REC_N, SHRINK, REC_LAG = 8, 20, 14", "REC_N, SHRINK, REC_LAG = 8, 20, 11",
            hand_record),
           ("q among the earlier quarters", 'p["k_before"] = p.groupby("mgrno").cumcount()',
            'p["k_before"] = p.groupby("mgrno").cumcount() + 1', hand_picker),
           ("held-before read at q", "return b[~is_held(held, b.mgrno, qprev, b.permno)]",
            "return b[~is_held(held, b.mgrno, b.q, b.permno)]", hand_new1_exit)]
src = open(SRC).read()
tmp = tempfile.mkdtemp(prefix="wfmut_")
for k, (what, a, b, check) in enumerate(MUTANTS):
    ok(src.count(a) == 1, "mutation anchor not found once: " + what)
    path = os.path.join(tmp, "eq_wf_mut%d.py" % k)
    with open(path, "w") as f_:
        f_.write(src.replace(a, b))
    spec = importlib.util.spec_from_file_location("eq_wf_mut%d" % k, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    try:
        check(mod)
        caught = False
    except AssertionError:
        caught = True
    ok(caught, "the hand cases did not catch the planted look-ahead: " + what)
print("4. hand cases fail on %d copies with planted look-ahead: OK" % len(MUTANTS))

# ------------------------------------------------------------------------------------------ 5. end to end
rng = np.random.default_rng(20261224)
SECT = ["45", "20", "25", "35"]
NS = 100
N = NS * len(SECT)
MONTHS = R.months(200701, 202601)
T_ = len(MONTHS)
mi = {m: i for i, m in enumerate(MONTHS)}
permno = 70001 + 7 * np.arange(N)
sector = np.array([SECT[i % len(SECT)] for i in range(N)])
ret = 0.006 + 0.07 * rng.normal(0, 1, (N, T_))
ret[:, 0] = 0.0
px = 30.0 * np.exp(rng.normal(0, 0.4, N))[:, None] * np.cumprod(1 + ret, axis=1)
shr = np.exp(rng.normal(11.0, 1.0, N))
cl = np.concatenate([np.zeros((N, 1)), np.cumsum(np.log1p(ret), axis=1)], axis=1)
rows = []
for j, ym in enumerate(MONTHS):
    for i in range(N):
        rows.append((permno[i], permno[i], ym, ret[i, j], px[i, j], shr[i], 1.0, "Y"))
msf = pd.DataFrame(rows, columns=["permno", "permco", "yyyymm", "ret", "prc", "shrout", "cfpr", "usincflg"])
dvf = msf[["permno", "yyyymm"]].assign(mdv=5e6, nd=21)
gv = ["%06d" % (3000 + i) for i in range(N)]
link = pd.DataFrame({"gvkey": gv, "permno": permno, "linkprim": "P", "linkdt": pd.Timestamp("1990-01-01"),
                     "linkenddt": pd.NaT})
gics = pd.DataFrame({"gvkey": gv, "indfrom": pd.Timestamp("1990-01-01"), "indthru": pd.NaT, "gsector": sector,
                     "src": "co_hgic"})
ff = pd.DataFrame({"date": [R.ym_end(m) for m in MONTHS], "mktrf": 0.005, "smb": 0.0, "hml": 0.0, "rmw": 0.0,
                   "cma": 0.0, "rf": 0.001, "umd": 0.0})
QE = R.quarter_ends(200912, 202412)


def fwd(i, q):
    """the stock's own 12-month return from the filing start (invented market: known to the simulation only)"""
    j = mi[q]
    return cl[i, j + 15] - cl[i, j + 3] if j + 15 <= T_ - 1 else 0.0


MGR = []          # (mgrno, kind, first quarter)
for k in range(14):
    MGR.append((900101 + 13 * k, "spec", 200912 if k < 10 else 201206))
for k in range(20):
    MGR.append((900501 + 13 * k, "gen", 200912))
MGR.append((10678, "gen", 200912))                       # a roster filer number (eq_rev INVESTORS): roster line
MGR.append((955001, "big", 200912))                      # 200 stocks: never passes
HOLD = {}
S45 = [i for i in range(N) if sector[i] == "45"]
N45 = [i for i in range(N) if sector[i] != "45"]
for mg, kind, q0 in MGR:
    r_ = np.random.default_rng(mg)
    held = []
    for q in QE:
        if q < q0:
            continue
        if kind == "spec":
            pool = S45 if r_.random() < 0.9 else N45
        else:
            pool = list(range(N))
        if kind == "big":
            held = list(range(200))
        elif not held:
            held = list(r_.choice(pool, 20, replace=False))
        else:
            held = held[3:]
            cand = [i for i in pool if i not in held]
            if kind == "spec":                           # planted skill: the 3 best of 12 drawn candidates
                draw = list(r_.choice(cand, 12, replace=False))
                draw.sort(key=lambda i: -fwd(i, q))
                held += draw[:3]
            else:
                held += list(r_.choice(cand, 3, replace=False))
        HOLD[(mg, q)] = list(held)


def wf_sets(cut=None):
    """the wf_m / wf_h data sets as the server would return them (optionally only quarter-ends up to cut)"""
    S = {}
    for q in QE:
        j = mi[q]
        rows_m = []
        for mg, kind, q0 in MGR:
            h = HOLD.get((mg, q))
            if h is None or (cut and q > cut):
                continue
            v = sum(8e6 for _ in h)
            rows_m.append((mg, len(h) + 1, len(h), len(h), v))
        S["wf_m_%d" % q] = pd.DataFrame(rows_m, columns=["mgrno", "nall", "n_hi", "n_lo", "v_hi"])
    for q in R.quarter_ends(W.QH0, W.QH1):
        j = mi[q]
        nb = [S.get("wf_m_%d" % x) for x in (R.ym_add(q, -3), q, R.ym_add(q, 3)) if ("wf_m_%d" % x) in S]
        ids = set()
        for m_ in nb:
            ids |= set(m_.mgrno[W.loose_pass(m_).to_numpy()])
        rows_h = []
        for mg in sorted(ids):
            h = HOLD.get((mg, q))
            if h is None or (cut and q > cut):
                continue
            for i in h:
                rows_h.append((mg, permno[i], 8e6 / px[i, j]))
        S["wf_h_%d" % q] = pd.DataFrame(rows_h, columns=["mgrno", "permno", "sh"])
    return S


def roundtrip(df):
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return pd.read_csv(buf)


BASE = {"ref_msf": msf, "ref_link": link, "ref_gics": gics, "ref_ff": ff}
for y in range(R.CFG["y0"] + 1, R.CFG["y1"] + 1):
    BASE["ref_dv_%d" % y] = dvf[dvf.yyyymm // 100 == y]


def make_load(cut=None, drop=None):
    S = dict(BASE)
    S.update(wf_sets(cut))
    if cut:
        end = R.ym_end(cut)
        for n in list(BASE):
            d = S[n]
            if "yyyymm" in d.columns:
                S[n] = d[d.yyyymm <= cut]
            elif "date" in d.columns:
                S[n] = d[pd.to_datetime(d.date) <= end]
    cache = {}

    def load(n):
        if drop and n == drop:
            raise KeyError(n)
        if n not in cache:
            cache[n] = roundtrip(S[n])
        return cache[n].copy()
    return load


lines = []
res = W.report(make_load(drop="wf_h_201806"), None, lambda *a: lines.append(" ".join(map(str, a))))
ok(res is None and "PULLS INCOMPLETE" in "\n".join(lines), "refuses while a pull is missing")
lines.clear()
res = W.report(make_load(), None, lambda *a: lines.append(" ".join(map(str, a))))
txt = "\n".join(lines)
ok(res is not None and "report: done" in txt, txt[-800:])
ok(W.VERSION in lines[0] and re.search(r"sha256 of this file: [0-9a-f]{64}", lines[0]), "version and own sha256 on top")
ok("rows dated later dropped unread" in txt and not re.search(r"\(0 rows dated later", txt), "seal cut at 2025-12")
ok("exact passes outside the loose test (should be 0): 0" in txt, "loose test is a superset")
for mg, _, _ in MGR:
    ok(str(mg) not in txt, "a filer number in the output")
for p_ in permno:
    ok(str(p_) not in txt, "a CRSP line in the output")
for r_ in R.INVESTORS:
    ok(r_["name"] not in txt and r_["name"].split()[-1] not in txt, "an investor name in the output")
ok("COMPANY" not in txt and "gvkey" not in txt.lower(), "no company")
sown = [x for x in lines if x.startswith("  S-own:")][0]
ok("SHOWN" in sown, "planted specialist edge found: " + sown)
ok("CASE A" in txt and res["case"] == "A", "section 8 case A on the planted market")
allp = [x for x in lines if x.startswith("5.1 All ") and " ann " in x][0]
ok("too few" not in allp, "All has a calendar line")
ok([x for x in lines if x.startswith("5.5 Hindsight roster")][0].find("too few") >= 0, "a roster of one filer: too few")
for key in ("EVENT TABLES", "CALENDAR PORTFOLIOS", "DIFFERENCES", "tacit fitting: Hindsight roster minus R-top",
            "Exits All", "S70-own", "R-top minus R-bottom", "S-own (50%) minus G (non-specialists)", "Limits:"):
    ok(key in txt, "report block missing: " + key)
print("5a. report end to end: refuses without pulls, planted edge -> case A, no filer / line / name printed: OK")

# monthly excess against a direct computation
B5, _ = W.load_wf(make_load(), lambda *a: None)
E5, rets5 = W.panel(B5, lambda *a: None)
mon = W.Monthly(E5, rets5)
rows5 = np.array([10, 500, 1500, len(E5) - 1], dtype=float)
X, YM = mon.matrix(rows5, W.START)
for k, row in enumerate(rows5.astype(int)):
    mem = np.flatnonzero(E5.gid.to_numpy() == E5.gid.iat[row])
    t0 = int(E5.ti.iat[row]) + W.START
    if t0 + 12 > rets5.T - 1:
        ok(np.isnan(X[k]).all(), "a window past 2025-12 gives no figure")
        continue
    for j in range(12):
        T = t0 + 1 + j
        rr = rets5.R[E5.pidx.to_numpy()[mem].astype(int), T]
        own = rets5.R[int(E5.pidx.iat[row]), T]
        exp = own - (rr.sum() - own) / (len(mem) - 1)
        ok(abs(X[k, j] - exp) < 1e-10 and YM[k, j] == rets5.M[T], "monthly excess by hand")
print("5b. monthly excess = stock minus mean of the other stocks of its matched group, month by month: OK")

# no look-ahead: states up to a cut date are the same with every input cut at that date
CUT = 201806


def states(load):
    r_, miss = W.build(load, lambda *a: None)
    assert not miss, miss
    pk = r_["pk"][["mgrno", "q", "picker", "home", "home_share", "spec", "spec70"]]
    rc = r_["rec"][["mgrno", "q", "n", "r", "g", "s", "rgroup"]]
    pu = r_["pu"][["mgrno", "q", "permno", "spec", "rgroup"]]
    return pk[pk.q <= CUT], rc[rc.q <= CUT], pu[pu.q <= CUT]


full = states(make_load())
cut_ = states(make_load(cut=CUT, drop=None))
for a_, b_, nm_ in zip(full, cut_, ("picker states", "records", "purchases and groups")):
    a_ = a_.sort_values(list(a_.columns[:3])).reset_index(drop=True)
    b_ = b_.sort_values(list(b_.columns[:3])).reset_index(drop=True)
    ok(len(a_) == len(b_) and len(a_) > 0, "%s: row counts %d vs %d" % (nm_, len(a_), len(b_)))
    pd.testing.assert_frame_equal(a_, b_, check_dtype=False, check_exact=False, rtol=1e-12, atol=1e-12)
ok(int((full[1].n >= 8).sum()) > 0, "records exist before the cut")
print("5c. no look-ahead: picker states, records and purchase groups to %d unchanged when inputs end there: OK" % CUT)


# ------------------------------------------------------------------- 6. seal_check: declared import of eq_rev
import json  # noqa: E402
import shutil  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "tools", "equity"))
import seal_check as SC  # noqa: E402
JOBS = os.path.join(HERE, "..", "tools", "wrdsq", "jobs")
real_exempt = SC.EXEMPT
base_ex = json.load(open(real_exempt))
wf_txt = open(SRC, encoding="utf-8").read()


def trial(declare=True, drop_rev=False, rev_text=None):
    """a temporary exempt file with a trial eq_wf entry and a temporary lib folder; returns (ok, messages) per job"""
    d = tempfile.mkdtemp(prefix="wfseal_")
    ex = json.loads(json.dumps(base_ex))
    if drop_rev:
        ex["jobs"] = [e for e in ex["jobs"] if e["module"] != "eq_rev"]
    ent = {"registered_job": "forward_purchase_study", "module": "eq_wf", "code_sha256": SC.code_hash(wf_txt),
           "names": [{"pattern": "eq_wf_pull_v\\d+[a-z]?", "functions": {"pull": "sql, save, load, out, budget=\\d+"}},
                     {"pattern": "eq_wf_v\\d+[a-z]?", "functions": {"report": "load, save, out"}}]}
    if declare:
        ent["imports_exempt"] = ["eq_rev"]
    ex["jobs"].append(ent)
    path = os.path.join(d, "seal_exempt.json")
    json.dump(ex, open(path, "w"))
    lib = os.path.join(d, "lib")
    os.makedirs(lib)
    shutil.copy(SRC, lib)
    rev_src = open(os.path.join(LIB, "eq_rev.py"), encoding="utf-8").read()
    open(os.path.join(lib, "eq_rev.py"), "w", encoding="utf-8").write(rev_text if rev_text is not None else rev_src)
    SC.EXEMPT = path
    try:
        return [SC.check_job(os.path.join(JOBS, j), [lib])[:2] for j in ("eq_wf_pull_v1.json", "eq_wf_v1.json")]
    finally:
        SC.EXEMPT = real_exempt


for okj, msgs in trial():
    ok(okj, "declared import of eq_rev with its registered hash must pass: %s" % msgs)
for okj, msgs in trial(declare=False):
    ok(not okj and any("exempt module imports eq_rev (not allowed)" in m for m in msgs), "undeclared: refused")
rev_mod = open(os.path.join(LIB, "eq_rev.py"), encoding="utf-8").read() + "\nX_PLANTED = 1\n"
for okj, msgs in trial(rev_text=rev_mod):
    ok(not okj and any("does not match its registered" in m for m in msgs), "eq_rev file changed: refused %s" % msgs)
for okj, msgs in trial(drop_rev=True):
    ok(not okj and any("has no entry of its own" in m for m in msgs), "eq_rev without its own entry: refused %s" % msgs)
ok(SC.EXEMPT == real_exempt, "the real exempt file path is restored")
okr, msr = SC.check_job(os.path.join(JOBS, "eq_rev_v1.json"), SC.DEFAULT_LIBS)[:2]
ok(okr, "eq_rev_v1 still passes under the real exempt file")
print("6. seal_check: declared import of an exempt module with a matching hash passes; undeclared, changed file or "
      "no own entry refused: OK")

print("checks: %d" % NCHECK[0])
print("WF SMOKE OK")
