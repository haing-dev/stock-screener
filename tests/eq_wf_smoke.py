"""Smoke test for tools/equity/wrds/eq_wf.py (forward purchase study, V04_REGISTRATION A21, T007) on invented data.

1. eq_wf imports eq_rev and copies none of its functions; the registered constants are those of the spec.
2. pull(): resumable, one data set per quarter-end, server-side filter and aggregation on tfn.s34, the eq_ref data
   sets are reused, error text carries no filer number.
3. Hand cases: picker test (5-150 stocks, $100m, prior quarter filed, 8 earlier passing quarter-ends, not
   consecutive); NEW1 and exits (raw holdings without a price count as held); home sector from earlier quarters only;
   record from windows ended by q only (p + 14 months <= q, both sides of the boundary; good purchases in the future
   are not known); shrink formula; thirds; calendar portfolio by hand (months with < 20 positions left out and
   counted); monthly excess against a direct computation; the too-few rule; the section-8 rule.
4. (now part 7) Mutation check: the hand cases FAIL on copies of eq_wf with a planted fault (look-ahead, timing,
   boundaries, constants, the two SQL texts, the loose superset, the interval, the too-few bars, T_BAR, MIN_MONTHS).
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
ok(W.VERSION == "eq_wf-1.0.3", "version")


def hand_pins(Wm):
    ok((Wm.NMIN, Wm.NMAX, Wm.VMIN, Wm.NEARLIER) == (5, 150, 1e8, 8), "section 3 constants")
    ok(Wm.W1 == 0.01 and Wm.START == 2 and Wm.HORIZONS == (3, 6, 12, 24, 36), "section 4 constants")
    ok((Wm.SPEC_A, Wm.SPEC_B, Wm.REC_N, Wm.SHRINK, Wm.REC_LAG) == (0.5, 0.7, 8, 20, 14), "section 5 constants")
    ok((Wm.MIN_POS, Wm.NW_LAGS, Wm.TOO_FEW_N, Wm.TOO_FEW_M, Wm.T_BAR) == (20, 6, 30, 10, 2.0), "sections 6-8")
    ok(Wm.MIN_MONTHS == 60, "spec amendment 1: 60 kept months")
    ok(Wm.P_ALL == (201112, 202409) and Wm.P_REC == (201312, 202409), "purchase quarter ranges")
    ok((Wm.HALF1_END, Wm.HALF2_START) == (201812, 201903), "event-table halves")
    ok((Wm.QM0, Wm.QM1, Wm.QH0, Wm.QH1) == (200912, 202412, 200912, 202409), "quarter-ends pulled")
    return True


hand_pins(W)
print("1. imports eq_rev, no copied function, registered constants: OK")

# ---------------------------------------------------------------------------------------------------- 2. pull()
queries, store = [], {}


def mk_sql(fail_h=False):
    def sql(q):
        queries.append(q)
        if q.startswith("/* eqwf m"):
            ok("from tfn.s34" in q and "where fdate = rdate and rdate = '" in q and "shares > 0" in q and "group by mgrno, cusip" in q,
               "s34 filtered and aggregated on the server")
            d = re.search(r"rdate = '(\d{4}-\d{2}-\d{2})'", q).group(1)
            ok(q.count("rdate = '") == 1, "one quarter-end per query")
            ok("usincflg = 'Y'" in q and "rk <= 3300" in q and "rk <= 2900" in q, "loose stock set on the server")
            ym = int(d[:4]) * 100 + int(d[5:7])
            return pd.DataFrame({"mgrno": [111111, 222222], "nall": [30, 3], "n_hi": [30, 3], "n_lo": [30, 3],
                                 "v_hi": [3e8 + ym, 1e9]})
        if q.startswith("/* eqwf h"):
            ok(q.count("rdate = '") == 1 and "mgrno in (111111)" in q, "holdings only of loose-pass filers")
            ok("where fdate = rdate and rdate = '" in q and "shares > 0" in q and "group by mgrno, cusip" in q,
               "h query: first filed version, filtered and aggregated on the server")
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
ce = W._clean(RuntimeError("bad value for mgrno 110 cusip G1151C10 near 7"))
ok("110" not in ce and "G1151C10" not in ce and "1151" not in ce and not re.search(r"\d", ce.split(":", 1)[1]),
   "error text masks every digit run and CUSIP-like tokens: " + ce)


def hand_sql(Wm):
    """both queries read the first filed version of one quarter-end (run through pull with a mock sql)"""
    st, qs_ = {n: pd.DataFrame({"x": [1]}) for n in Wm.REUSE}, []

    def sq(q):
        qs_.append(q)
        if q.startswith("/* eqwf m"):
            return pd.DataFrame({"mgrno": [7], "nall": [9], "n_hi": [9], "n_lo": [9], "v_hi": [2e8]})
        return pd.DataFrame({"mgrno": [7], "permno": [1], "sh": [1.0]})

    def ld(n):
        if n not in st:
            raise KeyError(n)
        return st[n]
    Wm.pull(sq, lambda n, d: st.__setitem__(n, d), ld, lambda *a: None, budget=10 ** 9)
    for q in qs_:
        ok(q.count("where fdate = rdate and rdate = '") == 1 and "shares > 0" in q, "first filed version: " + q[:20])
    ok(len(qs_) == 121, "121 queries")
    hq = [q for q in qs_ if q.startswith("/* eqwf h")][0]
    mq_ = [q for q in qs_ if q.startswith("/* eqwf m")][0]
    ok("sum(case when fp.permno is not null then j.sh end)" in hq and "sum(j.sh)" not in hq,
       "h query: shares only on date-valid first-line matches, raw rows left empty")
    ok("px >= 1.0" in mq_ and "rk <= 3300" in mq_, "m query: $1 price floor and rank band")
    return True


hand_sql(W)


def hand_loose(Wm):
    """the loose server test is a superset of the exact one: on the constants and on invented filers"""
    ok(Wm.LOOSE_V <= Wm.VMIN and Wm.NLO_MAX >= Wm.NMAX + 50, "loose bars outside the exact ones (value, count)")
    ok(Wm.LOOSE_RANK_HI >= R.CFG["top_b"] >= Wm.LOOSE_RANK_LO, "rank bands around the 3,000 stock set")
    m = pd.DataFrame({"n_hi": [150, 150, 151, 151, 5, 4, 160], "n_lo": [150, 150, 151, 200, 5, 4, 201],
                      "v_hi": [1e8, 1.02e8, 1.5e8, 1.5e8, 1e8, 1e9, 1e9]})
    ok(list(Wm.loose_pass(m)) == [True, True, True, True, True, False, False],
       "invented filers at $100m / $102m and 150 / 151 / 200 names pass loosely: %s" % list(Wm.loose_pass(m)))
    return True


hand_loose(W)

# pull keeps only the wf_m sets in memory on a resumed run
import gc  # noqa: E402
import weakref  # noqa: E402
alive, peak = weakref.WeakSet(), [0]


def ld_track(n):
    if n not in store:
        raise KeyError(n)
    gc.collect()
    peak[0] = max(peak[0], len(alive))
    d_ = store[n].copy()
    if not n.startswith("wf_m_"):
        alive.add(d_)
    return d_


W.pull(mk_sql(), lambda n, d: None, ld_track, lambda *a: None, budget=10 ** 9)
ok(peak[0] <= 1, "resumed pull holds at most the set being tested, not every stored set (peak %d)" % peak[0])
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


def hand_positions(Wm):
    """a month with exactly 20 positions is kept, one with 19 is left out and counted"""
    lg_ = []
    for m_, npos in ((1, 20), (2, 19), (3, 25)):
        for e_ in range(npos):
            lg_.append((e_, R.ym_add(201512, m_), 0.01))
    s_, dr = Wm.calendar(pd.DataFrame(lg_, columns=["ev", "ym", "x"]))
    ok(dr == 1 and list(s_.npos) == [20, 25], "20 kept, 19 left out (%s, %d)" % (list(s_.npos), dr))
    return True


def hand_toofew(Wm):
    mk = lambda n, m: pd.DataFrame({"mgrno": np.arange(n) % m, "q": 201512})  # noqa: E731
    ok(Wm.too_few(mk(29, 10)) and Wm.too_few(mk(30, 9)) and not Wm.too_few(mk(30, 10)), "too-few rule (30, 10)")
    ln = []
    Wm.ev_line("5.5 Hindsight roster", mk(12, 3), "p", ln.append)
    ok(ln == ["%-34s too few" % "5.5 Hindsight roster"], "a too-few line prints no counts: %s" % ln)
    return True


def hand_section8(Wm):
    C = lambda a, t, h1_, h2_, n=120: dict(ann=a, t=t, h1=h1_, h2=h2_, n=n)  # noqa: E731
    good, flat = C(0.03, 2.4, 0.02, 0.04), C(0.01, 0.8, 0.01, 0.01)
    ok(Wm.reading(good, flat)[0] == "A" and Wm.reading(good, flat)[2] == {"S-own": 0.40, "R-top": 0.0}, "one")
    ok(Wm.reading(flat, good)[2] == {"S-own": 0.0, "R-top": 0.40}, "edge for the other")
    ok(Wm.reading(good, good)[2] == {"S-own": 0.20, "R-top": 0.20} and Wm.reading(good, good)[1]["purchases"] == 0.40,
       "both")
    ok("ONE finding, not two" in Wm.reading(good, good)[3], "both shown = one finding")
    ok(Wm.reading(flat, flat)[0] == "B" and Wm.reading(flat, flat)[1] == {
        "figures": 0.70, "judgment": 0.10, "sector drivers": 0.10, "purchases": 0.10}, "none")
    ok(Wm.reading(C(0.05, 3.0, 0.08, -0.01), None)[0] == "B", "t >= 2 but one half negative; too few: not shown")
    ok(not Wm.edge_shown(C(0.05, 1.99, 0.05, 0.05)) and Wm.edge_shown(C(0.05, 2.0, 0.05, 0.05)), "t bar 2.0 inclusive")
    ok(not Wm.edge_shown(C(0.05, 3.0, 0.05, 0.05, n=59)) and Wm.edge_shown(C(0.05, 3.0, 0.05, 0.05, n=60)),
       "60 kept months needed")
    return True


def hand_interval(Wm):
    """the 90% interval resamples purchase quarters: with a strong quarter effect it is far wider than by manager"""
    rg = np.random.default_rng(5)
    rows_ = []
    for k, q in enumerate(R.quarter_ends(201112, 202109)):
        eff = rg.normal(0, 0.2)
        for m_ in range(25):
            rows_.append((q, m_, eff + rg.normal(0, 0.02)))
    ev_ = pd.DataFrame(rows_, columns=["q", "mgrno", "x"])
    for h in Wm.HORIZONS:
        ev_["xp%d" % h] = ev_.x
    ev_["plp12"] = 0.6
    r_ = Wm.event_stats(ev_, "p")
    lo_q, hi_q = R.boot_q(ev_.x.to_numpy(), ev_.q.to_numpy())
    lo_m, hi_m = R.boot_q(ev_.x.to_numpy(), ev_.mgrno.to_numpy())
    ok(abs(r_["lo"] - lo_q) < 1e-12 and abs(r_["hi"] - hi_q) < 1e-12, "interval = eq_rev boot_q by purchase quarter")
    ok((hi_q - lo_q) > 3 * (hi_m - lo_m), "interval by quarter much wider than by manager")
    return True


def hand_spec(Wm):
    """50% inclusive for a specialist, 70% for the second line (shares built over 8 earlier passing quarters)"""
    res_ = {}
    for w45 in (0.5, 0.47, 0.68, 0.75):
        qs_ = R.quarter_ends(201003, 201206)                     # 10 quarter-ends
        p_ = pd.DataFrame({"mgrno": 1, "q": qs_})
        bk_ = pd.concat([pd.DataFrame({"mgrno": 1, "q": qs_, "gsector": "45", "w": w45}),
                         pd.DataFrame({"mgrno": 1, "q": qs_, "gsector": "20", "w": (1 - w45) / 2}),
                         pd.DataFrame({"mgrno": 1, "q": qs_, "gsector": "35", "w": (1 - w45) / 2})])
        h_ = Wm.home_table(p_, bk_).set_index("q")
        ok(h_.home.loc[qs_[9]] == "45", "home sector")
        res_[w45] = (bool(h_.spec.loc[qs_[9]]), bool(h_.spec70.loc[qs_[9]]))
    ok(res_ == {0.5: (True, False), 0.47: (False, False), 0.68: (True, False), 0.75: (True, True)},
       "specialist 50%% / 70%% lines: %s" % res_)
    return True


def hand_new1_exact(Wm):
    """NEW1 at exactly 1% of a $100m book (both inclusive); 0.9% is not"""
    E0 = mkE()
    base = list(range(1000, 1010))
    H = []
    for q in Q[:8]:
        H += holdings(1, q, base)
    H += holdings(1, Q[8], base, val=9.66e6)
    H += holdings(1, Q[8], [1100], val=1e6)
    H += holdings(1, Q[8], [1101], val=1.5e6)
    H += holdings(1, Q[8], [1102], val=0.9e6)
    H = pd.DataFrame(H, columns=["mgrno", "q", "permno", "sh"])
    M = pd.DataFrame([(1, q, 10) for q in Q[:9]], columns=["mgrno", "q", "nall"])
    bk, mq, filed, held = Wm.books(H, M, E0)
    ok(bool(mq.set_index("q").passes.loc[Q[8]]) and mq.set_index("q").v.loc[Q[8]] == 1e8, "$100m inclusive")
    pu_ = Wm.purchases(Wm.picker_table(mq, filed), bk, held)
    ok(set(pu_.permno) == {1100, 1101}, "NEW1 at 1%% inclusive: %s" % sorted(pu_.permno))
    return True


def hand_groups(Wm):
    """quarter ranges of the lines: 5.1 / 5.2 / 5.5 and exits of All from 2011-12, 5.3 / 5.4 / R-top exits from
    2013-12, all to 2024-09"""
    qq = [201109, 201112, 201309, 201312, 202409, 202412]
    d_ = pd.DataFrame({"q": qq, "mgrno": 1, "spec": True, "spec70": True, "home": "45", "gsector": "45",
                       "rgroup": "top", "roster": True})
    G_ = {lab: sorted(ev_.q) for lab, ev_, _ in Wm.groups_of(d_, d_)}
    for lab in ("5.1 All", "5.2 S-own (50%)", "5.2 S70-own (70%)", "5.5 Hindsight roster", "5.6 Exits All",
                "5.6 Exits S-own"):
        ok(G_[lab] == [201112, 201309, 201312, 202409], "%s range %s" % (lab, G_[lab]))
    for lab in ("5.3 R-top", "5.4 S-own and R-top", "5.6 Exits R-top"):
        ok(G_[lab] == [201312, 202409], "%s range %s" % (lab, G_[lab]))
    # membership: a specialist's purchase outside its home sector is S-other, never S-own; G holds no specialist
    m_ = pd.DataFrame({"q": 201512, "mgrno": [1, 2, 3, 4, 5], "spec": [True, True, False, True, True],
                       "spec70": [True, False, False, True, False], "home": ["45", "45", "20", "20", "35"],
                       "gsector": ["45", "20", "20", "20", "35"], "rgroup": ["top", "mid", "bottom", "top", "mid"],
                       "roster": [True, False, False, True, False]})
    H_ = {lab: sorted(ev_.mgrno) for lab, ev_, _ in Wm.groups_of(m_, m_)}
    ok(H_["5.2 S-own (50%)"] == [1, 4, 5] and H_["5.2 S-other"] == [2] and H_["5.2 G (non-specialists)"] == [3],
       "S-own (50%% flag, home sector) / S-other / G membership: %s" % {k: H_[k] for k in H_ if k.startswith("5.2")})
    ok(H_["5.2 S70-own (70%)"] == [1, 4] and H_["5.4 S-own and R-top"] == [1, 4] and H_["5.5 Hindsight roster"] == [1, 4]
       and H_["5.3 R-top"] == [1, 4] and H_["5.3 R-bottom"] == [3], "other memberships")
    ok(H_["5.6 Exits S-own"] == [1, 4, 5] and H_["5.6 Exits R-top"] == [1, 4], "exit memberships")
    return True


def hand_thirds(Wm):
    """thirds are ranked on the SHRUNK record s, not on the raw mean r (a short good record falls behind a long one)"""
    qs_ = R.quarter_ends(201112, 201712)
    pk_ = pd.DataFrame([(m, q, True, False) for m in (1, 2, 3) for q in qs_], columns=["mgrno", "q", "picker", "spec"])
    ev_ = []
    for p_ in qs_[:8]:
        ev_.append((1, p_, 0.30, False))                         # A: 8 purchases, r .30
        ev_.append((3, p_, -0.60, False))                        # C: 8 purchases, r -.60
    for p_ in qs_[:8]:
        for k in range(12):
            ev_.append((2, p_, 0.28, False))                     # B: 96 purchases, r .28
    rec = Wm.record_table(pk_, pd.DataFrame(ev_, columns=["mgrno", "q", "x", "cls"])).set_index(["mgrno", "q"])
    q_ = R.ym_add(qs_[7], 15)
    a_, b_ = rec.loc[(1, q_)], rec.loc[(2, q_)]
    ok(a_.r > b_.r and a_.s < b_.s, "set-up: A ahead on r, behind on s")
    ok(rec.rgroup.loc[(2, q_)] == "top" and rec.rgroup.loc[(1, q_)] == "mid" and rec.rgroup.loc[(3, q_)] == "bottom",
       "thirds on s: %s" % [rec.rgroup.loc[(m, q_)] for m in (1, 2, 3)])
    return True


def hand_exit_bar(Wm):
    """an exit needs >= 1% of the earlier book: 1.5% and 2% are exits, 0.9% is not"""
    E0 = mkE()
    base = list(range(1000, 1010))
    H = []
    for q in Q[:7]:
        H += holdings(1, q, base)
    H += holdings(1, Q[7], base, val=9.56e6)
    H += holdings(1, Q[7], [1100], val=1.5e6)
    H += holdings(1, Q[7], [1101], val=2e6)
    H += holdings(1, Q[7], [1102], val=0.9e6)
    H += holdings(1, Q[8], base)
    H = pd.DataFrame(H, columns=["mgrno", "q", "permno", "sh"])
    M = pd.DataFrame([(1, q, 10) for q in Q[:9]], columns=["mgrno", "q", "nall"])
    bk, mq, filed, held = Wm.books(H, M, E0)
    ex_ = Wm.exits(Wm.picker_table(mq, filed), bk, held, E0)
    ok(set(ex_.permno) == {1100, 1101}, "exit bar 1%%: %s" % sorted(ex_.permno))
    return True


def hand_beat(Wm):
    """beat = place inside the matched group above 0.5"""
    ev_ = pd.DataFrame({"q": np.repeat(R.quarter_ends(201112, 201512), 4), "mgrno": np.tile([1, 2, 3, 4], 17)})
    for h in Wm.HORIZONS:
        ev_["xp%d" % h] = 0.01
    ev_["plp12"] = np.where(np.arange(len(ev_)) % 2 == 0, 0.45, 0.55)
    ok(abs(Wm.event_stats(ev_, "p")["beat"] - 0.5) < 1e-12, "beat at 0.5 (places 0.45 / 0.55)")
    return True


def hand_candidates(Wm):
    """section 8 reads the 50% S-own line and R-top, never the 70% line"""
    C_ = {"5.2 S-own (50%)": "a", "5.2 S70-own (70%)": "b", "5.3 R-top": "c", "5.3 R-mid": "d"}
    ok(Wm.candidate_lines(C_) == ("a", "c"), "candidate lines: %s" % (Wm.candidate_lines(C_),))
    return True


def hand_record_input(Wm):
    """the record reads the 12-month excess from the filing start"""
    pu_ = pd.DataFrame({"spec": [True, False], **{"xp%d" % h: [0.01 * h, -0.01 * h] for h in Wm.HORIZONS}})
    ri = Wm.record_input(pu_)
    ok(list(ri.x) == [0.12, -0.12] and list(ri.cls) == [True, False], "record input = 12-month excess, class")
    return True


def hand_hidden(Wm):
    """X1: no too-few sector follows by subtraction from the S-own line"""
    def ev_of(spec):                                             # spec: {code: (purchases, pickers)}
        rows_, mg = [], 0
        for code, (n, k) in spec.items():
            for i in range(n):
                rows_.append((code, 100 * mg + i % k))
            mg += 1
        return pd.DataFrame(rows_, columns=["home", "mgrno"])
    codes = sorted(R.SECTOR_NAMES)
    # (i) as the invented market: one sector of one purchase, one big sector -> the big one is hidden too
    ok(Wm.hidden_sectors(ev_of({"45": (1784, 14), "20": (1, 1)})) == {"45", "20"}, "one tiny + one big: both hidden")
    # (ii) two natural too-few sectors pool to 22 purchases: the smallest printed sector joins
    e2 = ev_of({"10": (10, 5), "15": (12, 6), "20": (40, 12), "45": (100, 20), "35": (40, 12)})
    H2 = Wm.hidden_sectors(e2)
    ok(H2 == {"10", "15", "35"}, "two too-few sectors pooled under 30: the smallest printed (tie by name) joins: %s"
       % sorted(H2))
    # two too-few sectors that pool to 31 purchases but only 8 pickers: also pooled too few
    e2b = ev_of({"10": (16, 4), "15": (15, 4), "45": (100, 20), "35": (60, 15)})
    ok(Wm.hidden_sectors(e2b) == {"10", "15", "35"}, "pooled pickers under 10: a printed sector joins")
    # (iii) no too-few sector: nothing hidden
    ok(Wm.hidden_sectors(ev_of({"45": (100, 20), "35": (40, 12)})) == set(), "nothing hidden")
    # arithmetic check on (ii): S-own minus printed sectors never gives fewer than 30 purchases / 10 pickers
    for e_ in (e2, e2b, ev_of({"45": (1784, 14), "20": (1, 1)})):
        H_ = Wm.hidden_sectors(e_)
        rest = e_[e_.home.isin(H_)]
        ok(not H_ or not Wm.too_few(rest) or H_ == {c for c in codes if (e_.home == c).any()},
           "hidden pool clears the bars unless every sector with purchases is hidden")
    # printing: every hidden sector prints "too few" on both lines; the count line has no sector names
    ln = []
    X_ = np.zeros((len(e2), 12))
    YM_ = np.tile(np.arange(201601, 201613), (len(e2), 1))
    cnt, H_ = Wm.sector_lines(e2.assign(q=201512, xp3=0.0, xp6=0.0, xp12=0.0, xp24=0.0, xp36=0.0, plp12=0.6),
                              X_, YM_, ln.append)
    for c in ("10", "15", "35"):                                # 35 Health care before 20 Industrials by name
        lab = "  %s %s" % (c, R.SECTOR_NAMES[c])
        ok(["%-34s too few" % lab, "%-34s too few" % (lab + " (cal.)")] == [x for x in ln if x.startswith(lab)],
           "hidden sector %s: too few on both lines" % c)
    lab0 = "  55 Utilities"
    ok([x for x in ln if x.startswith(lab0)] == ["%-34s too few" % lab0, "%-34s too few" % (lab0 + " (cal.)")],
       "a sector with no purchase prints the same too-few lines")
    last = ln[-1]
    ok(last.startswith("sector lines shown as too few: %d of 11 (" % (11 - 2)), "count line: " + last)
    ok(sum(cnt.values()) == len(e2), "counts add up")
    return True


def hand_roster(Wm):
    ids = Wm.roster_ids()
    want = {int(m) for r_ in R.INVESTORS if r_["group"] == "roster" for m in r_["mgrnos"]}
    ok(ids == want and len(ids) == 18 and 8350 not in ids, "roster filer numbers, no control group")
    return True


for f in (hand_positions, hand_toofew, hand_section8, hand_interval, hand_spec, hand_new1_exact, hand_groups,
          hand_thirds, hand_exit_bar, hand_beat, hand_roster, hand_candidates, hand_record_input, hand_hidden):
    f(W)
# raw holding keys and the best-tenth share
ks = W.hkey([999999, 999999, 1, 1], [202512, 200912, 202512, 202512], [999999, 999999, 10001, 10002])
ok(len(set(ks.tolist())) == 4 and ks.max() < 2 ** 63 - 1, "holding keys distinct, no overflow")
hk = np.unique(W.hkey([5, 5], [201003, 201006], [77, 78]))
ok(list(W.is_held(hk, [5, 5, 5, 6], [201003, 201006, 201006, 201003], [77, 78, 77, 77])) == [True, True, False, False],
   "is_held")
ok(abs(W.top_tenth_share(np.arange(1, 21)) - (20 + 19) / 210) < 1e-12 and np.isnan(W.top_tenth_share([-1, 0.5])),
   "best tenth share (undefined when the sum is not positive)")
print("3b. calendar portfolio by hand, halves, differences, too-few rule, section-8 rule: OK")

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
ok("loose passes inside the margins: n_lo 151-200: 60; v_hi from $95m to under $100m: 0" in txt, "grey zones printed")
ok("exact passes near the boundaries: more than 140 stocks 0; book under $110m 0" in txt, "near-boundary counts")
ok("purchases with no own return in at least one of their 12 months (sector fill used): 0; exits: 0" in txt,
   "sector-fill counts printed")
ok("too few (" not in txt, "too-few lines print no counts")
ok("S-OWN (50%) BY HOME SECTOR (described only" in txt, "sector split heading")
sx = [x for x in lines if x.startswith("  45 Information technology")]
ok(sx == ["%-34s too few" % "  45 Information technology", "%-34s too few" % "  45 Information technology (cal.)"],
   "X1 on the invented market: the one printed sector is hidden with the one-purchase sector: %s" % sx)
ok(res["hidden"] and all(res["sector_counts"][c] > 0 for c in res["hidden"]) and len(res["hidden"]) == 2, "hidden set")
sec_block = txt[txt.index("S-OWN (50%) BY HOME SECTOR"):txt.index("DIFFERENCES")]
ok(not re.search(r"\d+\s+\d+\s+\d+\s+[+-]", sec_block), "no sector line prints figures here")
ok(sum(res["sector_counts"].values()) == res["n_sown"] > 0, "sector counts add up to S-own: %s vs %d" % (
    res["sector_counts"], res["n_sown"]))
ok("exact passes that used the count margin (n_lo 151-200): 0; filer-quarters just outside it (n_lo 201-250): 0" in txt,
   "count-margin use printed")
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


REV_TXT = open(os.path.join(LIB, "eq_rev.py"), encoding="utf-8").read()
REV_PIN = {"code_sha256": SC.code_hash(REV_TXT), "input_sha256": SC.input_hash(REV_TXT)}


def trial(imports="pin", drop_rev=False, rev_text=None, rev_chain=False, tweak=None):
    """a temporary exempt file with a trial eq_wf entry and a temporary lib folder; returns (ok, messages) per job.
    imports: "pin" (the right dict), None (no key), or any value to put under imports_exempt"""
    d = tempfile.mkdtemp(prefix="wfseal_")
    ex = json.loads(json.dumps(base_ex))
    if drop_rev:
        ex["jobs"] = [e for e in ex["jobs"] if e["module"] != "eq_rev"]
    if rev_chain:
        for e in ex["jobs"]:
            if e["module"] == "eq_rev":
                e["imports_exempt"] = {"eq_score": {"code_sha256": "x", "input_sha256": "y"}}
    ent = {"registered_job": "forward_purchase_study", "module": "eq_wf", "code_sha256": SC.code_hash(wf_txt),
           "names": [{"pattern": "eq_wf_pull_v\\d+[a-z]?", "functions": {"pull": "sql, save, load, out, budget=\\d+"}},
                     {"pattern": "eq_wf_v\\d+[a-z]?", "functions": {"report": "load, save, out"}}]}
    if imports == "pin":
        ent["imports_exempt"] = {"eq_rev": dict(REV_PIN)}
    elif imports is not None:
        ent["imports_exempt"] = imports
    ex["jobs"].append(ent)
    path = os.path.join(d, "seal_exempt.json")
    json.dump(ex, open(path, "w"))
    lib = os.path.join(d, "lib")
    os.makedirs(lib)
    shutil.copy(SRC, lib)
    open(os.path.join(lib, "eq_rev.py"), "w", encoding="utf-8").write(rev_text if rev_text is not None else REV_TXT)
    libs = tweak(lib, d) if tweak else [lib]
    SC.EXEMPT = path
    try:
        return [SC.check_job(os.path.join(JOBS, j), libs)[:2] for j in ("eq_wf_pull_v1.json", "eq_wf_v1.json")]
    finally:
        SC.EXEMPT = real_exempt


def refused_with(res, text, what):
    for okj, msgs in res:
        ok(not okj and any(text in m for m in msgs), "%s: refused with '%s': %s" % (what, text, msgs))


ok(REV_PIN["code_sha256"].startswith("dcee55a9"), "eq_rev is the registered file (code hash dcee55a9...)")
for okj, msgs in trial():
    ok(okj, "pinned import of eq_rev with both hashes must pass: %s" % msgs)
refused_with(trial(imports=None), "exempt module imports eq_rev (not allowed)", "undeclared")
refused_with(trial(imports=["eq_rev"]), "imports_exempt must be a dict", "a list")
refused_with(trial(imports="eq_rev"), "imports_exempt must be a dict", "a string")
refused_with(trial(imports={"eq_rev": {"code_sha256": REV_PIN["code_sha256"]}}), "must give code_sha256 and input",
             "pin without the input hash")
refused_with(trial(imports={"eq_rev": dict(REV_PIN, code_sha256="0" * 64)}), "does not match the pinned",
             "wrong pinned code hash")
refused_with(trial(rev_text=REV_TXT + "\nX_PLANTED = 1\n"), "does not match its registered", "eq_rev code changed")
i0, i1 = REV_TXT.index("# >>> FROZEN INPUT"), REV_TXT.index("# <<< FROZEN INPUT")
blk = REV_TXT[i0:i1]
ok(blk.count("CONV_V2 = json.loads(") == 1, "eq_rev frozen block as expected")
changed = REV_TXT[:i0] + blk.replace('\\"Dev Kantesaria\\": [12, 31]', '\\"Dev Kantesaria\\": [13, 31]') + REV_TXT[i1:]
ok(changed != REV_TXT and SC.code_hash(changed) == REV_PIN["code_sha256"], "only the input block changed")
refused_with(trial(rev_text=changed), "input SHA-256", "eq_rev input block changed (code hash unchanged)")
planted = REV_TXT[:i1] + "import subprocess\n" + REV_TXT[i1:]
ok(SC.code_hash(planted) == REV_PIN["code_sha256"], "code inside the block leaves the code hash")
res = trial(rev_text=planted, imports={"eq_rev": {"code_sha256": REV_PIN["code_sha256"],
                                                  "input_sha256": SC.input_hash(planted)}})
for okj, msgs in res:
    ok(not okj and [m for m in msgs if m.startswith("exempt module imports eq_rev: ") and "SHA-256" not in m],
       "python inside eq_rev's frozen block refused even with its input hash pinned: %s" % msgs)
refused_with(trial(drop_rev=True), "has no entry of its own", "eq_rev without its own entry")
refused_with(trial(rev_chain=True), "chains are refused", "eq_rev with imports_exempt of its own")


def second_lib(name):
    def f(lib, d):
        lib2 = os.path.join(d, "lib2")
        os.makedirs(lib2)
        shutil.copy(os.path.join(lib, name + ".py"), lib2)
        return [lib, lib2]
    return f


def put_dir(name, init):
    def f(lib, d):
        os.makedirs(os.path.join(lib, name))
        if init:
            open(os.path.join(lib, name, "__init__.py"), "w").write("VERSION = 'fake'\n")
        return [lib]
    return f


def put_file(fname):
    def f(lib, d):
        open(os.path.join(lib, fname), "wb").write(b"\0")
        return [lib]
    return f


refused_with(trial(tweak=second_lib("eq_rev")), "eq_rev.py is in more than one lib folder", "second eq_rev.py")
refused_with(trial(tweak=second_lib("eq_wf")), "eq_wf.py is in more than one lib folder", "second eq_wf.py")
refused_with(trial(tweak=put_dir("eq_rev", True)), "a directory of that name", "package eq_rev/")
refused_with(trial(tweak=put_dir("eq_wf", False)), "a directory of that name", "directory eq_wf/ without __init__")
for fn in ("eq_rev.pyc", "eq_rev.pyd", "eq_rev.so", "eq_rev.cpython-312-x86_64-linux-gnu.so", "eq_wf.cp312-win_amd64.pyd",
           "eq_wf.pyc"):
    refused_with(trial(tweak=put_file(fn)), "compiled file %s" % fn, "compiled " + fn)
for okj, msgs in trial(tweak=put_file("eq_revision_notes.txt")):
    ok(okj, "an unrelated file does not refuse: %s" % msgs)
ok(SC.EXEMPT == real_exempt, "the real exempt file path is restored")
okr, msr = SC.check_job(os.path.join(JOBS, "eq_rev_v1.json"), SC.DEFAULT_LIBS)[:2]
ok(okr, "eq_rev_v1 still passes under the real exempt file")
print("6. seal_check: pinned import of an exempt module passes; undeclared, list / string, missing or wrong pins, "
      "changed code or input block, code in the block, no own entry, chains, second copies, directories and compiled "
      "files of the module names refused: OK")


# ------------------------------------------------------------------- 7. report failure, timing, mutation check
def bad_load(n):
    d_ = make_load()(n)
    if n == "ref_msf":
        d_ = d_.drop(columns=["prc"])
    return d_


fl, raised = [], None
try:
    W.report(bad_load, None, fl.append)
except RuntimeError as e:
    raised = str(e)
ok(raised == "REPORT FAILED" and fl and fl[-1].startswith("REPORT FAILED: ") and not re.search(r"\d", fl[-1]),
   "an error prints only its cleaned text and the job fails: %s / %s" % (raised, fl[-1:]))


def hand_timing(Wm):
    """purchases follow months q+3 .. q+14 from the row of q; exits the same months from the row of q - 1; the
    windows of add_outcomes equal a direct product over those months (all own returns present on this market)"""
    E_, rets_ = Wm.panel(B5, lambda *a: None)
    mon_ = Wm.Monthly(E_, rets_)
    gid, pidx = E_.gid.to_numpy(), E_.pidx.to_numpy().astype(int)

    def direct(row, ym_from, k):
        mem = np.flatnonzero(gid == gid[row])
        a_, b_ = rets_.mi[ym_from], rets_.mi[ym_from] + k
        grow = np.prod(1 + rets_.R[pidx[mem], a_:b_], axis=1) - 1
        own = grow[mem == row][0]
        return own - (grow.sum() - own) / (len(mem) - 1)
    for q in (201203, 201809, 202306):
        q0 = R.ym_add(q, -3)
        rp = int(np.flatnonzero((E_.t == q).to_numpy())[5])
        perm = int(E_.permno.iat[rp])
        re_ = np.flatnonzero(((E_.t == q0) & (E_.permno == perm)).to_numpy())
        ok(len(re_) == 1, "exit row")
        re_ = int(re_[0])
        _, YMp = mon_.matrix([rp], Wm.follow_start("p"))
        _, YMe = mon_.matrix([re_], Wm.follow_start("e"))
        want = [R.ym_add(q, k) for k in range(3, 15)]
        ok(list(YMp[0]) == want, "purchase months q+3..q+14: %s" % list(YMp[0][:2]))
        ok(list(YMe[0]) == want, "exit months q+3..q+14 from the row of q-1: %s" % list(YMe[0][:2]))
        for h in (3, 12):
            ok(abs(E_["xp%d" % h].iat[rp] - direct(rp, R.ym_add(q, 3), h)) < 1e-10, "xp%d = months q+3.." % h)
            ok(abs(E_["xe%d" % h].iat[re_] - direct(re_, R.ym_add(q, 3), h)) < 1e-10, "xe%d = months q+3.." % h)
    return True


hand_timing(W)

MUTANTS = [
    ("home sector reads q", "rolling(NEARLIER, min_periods=NEARLIER).mean().shift(1)",
     "rolling(NEARLIER, min_periods=NEARLIER).mean()", hand_home),
    ("record lag 11 months", "REC_N, SHRINK, REC_LAG = 8, 20, 14", "REC_N, SHRINK, REC_LAG = 8, 20, 11", hand_record),
    ("q among the earlier quarters", 'p["k_before"] = p.groupby("mgrno").cumcount()',
     'p["k_before"] = p.groupby("mgrno").cumcount() + 1', hand_picker),
    ("held-before read at q", "return b[~is_held(held, b.mgrno, qprev, b.permno)]",
     "return b[~is_held(held, b.mgrno, b.q, b.permno)]", hand_new1_exit),
    ("following from the quarter-end (START 0)", 'START = R.OUTC["12f"][0]', "START = 0", hand_timing),
    ("following from 1 month", 'START = R.OUTC["12f"][0]', "START = 1", hand_timing),
    ("12-month outcome from the quarter-end", 'win = {"p%d" % h: (follow_start("p"), h)', 'win = {"p%d" % h: (0, h)',
     hand_timing),
    ("exit windows 3 months early", '{"e%d" % h: (follow_start("e"), h)', '{"e%d" % h: (follow_start("p"), h)',
     hand_timing),
    ("exit months 3 months early", 'return START if kind == "p" else START + 3', 'return START', hand_timing),
    ("> 20 positions", "keep = g.npos >= MIN_POS", "keep = g.npos > MIN_POS", hand_positions),
    ("record lines from 2011-12 (groups)", "pa, pr = inr(pu, P_ALL), inr(pu, P_REC)",
     "pa, pr = inr(pu, P_ALL), inr(pu, P_ALL)", hand_groups),
    ("record lines from 2011-12 (constant)", "P_REC = (201312, 202409)", "P_REC = (201112, 202409)", hand_groups),
    ("specialist at 45%", "SPEC_A, SPEC_B = 0.50, 0.70", "SPEC_A, SPEC_B = 0.45, 0.70", hand_spec),
    ("70% line at 65%", "SPEC_A, SPEC_B = 0.50, 0.70", "SPEC_A, SPEC_B = 0.50, 0.65", hand_spec),
    ("NEW1 at 2%", "W1 = R.NEW1_W", "W1 = 0.02", hand_new1_exact),
    ("first event half to 2019-12", "HALF1_END, HALF2_START = 201812, 201903",
     "HALF1_END, HALF2_START = 201912, 201903", hand_pins),
    ("h query without fdate = rdate", "where fdate = rdate and rdate = '%(d)s' and shares > 0 and mgrno in",
     "where rdate = '%(d)s' and shares > 0 and mgrno in", hand_sql),
    ("m query without fdate = rdate", "where fdate = rdate and rdate = '%(d)s' and shares > 0 group by",
     "where rdate = '%(d)s' and shares > 0 group by", hand_sql),
    ("loose value above $100m", "LOOSE_RANK_HI, LOOSE_RANK_LO, LOOSE_V = 3300, 2900, 0.95e8",
     "LOOSE_RANK_HI, LOOSE_RANK_LO, LOOSE_V = 3300, 2900, 1.05e8", hand_loose),
    ("loose count limit below 150", "NLO_MAX = 200", "NLO_MAX = 140", hand_loose),
    ("loose count limit 150 (no margin)", "NLO_MAX = 200", "NLO_MAX = 150", hand_loose),
    ("interval by manager", "lo, hi = R.boot_q(xv, qv)", "lo, hi = R.boot_q(xv, ev.mgrno.to_numpy()[ok])",
     hand_interval),
    ("too-few purchases 29", "TOO_FEW_N, TOO_FEW_M = 30, 10", "TOO_FEW_N, TOO_FEW_M = 29, 10", hand_toofew),
    ("too-few pickers 9", "TOO_FEW_N, TOO_FEW_M = 30, 10", "TOO_FEW_N, TOO_FEW_M = 30, 9", hand_toofew),
    ("t bar 1.9", "T_BAR = 2.0", "T_BAR = 1.9", hand_section8),
    ("60 months -> 59", "MIN_MONTHS = 60", "MIN_MONTHS = 59", hand_section8),
    ("no minimum of months", 'if c.get("n", 0) < MIN_MONTHS:', 'if False:', hand_section8),
    ("S-own without the home-sector condition",
     'own = lambda d, col: d[d[col].fillna(False).astype(bool) & (d.gsector.astype(str) == d.home.astype(str))]',
     'own = lambda d, col: d[d[col].fillna(False).astype(bool)]', hand_groups),
    ("thirds on raw r", 'rk = t[t.has_rec].groupby("q").s.rank(method="first")',
     'rk = t[t.has_rec].groupby("q").r.rank(method="first")', hand_thirds),
    ("exit bar 3%", "b = b[b.w >= W1]  # exit bar", "b = b[b.w >= 3 * W1]  # exit bar", hand_exit_bar),
    ("roster reads the control group", 'if r_["group"] == "roster" for m in r_["mgrnos"]}',
     'if r_["group"] == "control" for m in r_["mgrnos"]}', hand_roster),
    ("G includes specialists", '("5.2 G (non-specialists)", pa[~pa.spec.fillna(False).astype(bool)], "p")',
     '("5.2 G (non-specialists)", pa, "p")', hand_groups),
    ("beat at 0.4", "beat=float((pl > 0.5).mean())", "beat=float((pl > 0.4).mean())", hand_beat),
    ("h query gives shares to raw rows", "sum(case when fp.permno is not null then j.sh end)::float8 as sh",
     "sum(j.sh)::float8 as sh", hand_sql),
    ("m query without the $1 floor", "where rk <= %(rhi)d and px >= %(pmin)s", "where rk <= %(rhi)d", hand_sql),
    ("hide only the natural too-few sectors", "while H and too_few(ev[home.isin(H)]):", "while False:", hand_hidden),
    ("S-own on the 70% flag", '("5.2 S-own (50%)", own(pa, "spec"), "p")', '("5.2 S-own (50%)", own(pa, "spec70"), "p")',
     hand_groups),
    ("section 8 reads the 70% line", 'return C.get("5.2 S-own (50%)"), C.get("5.3 R-top")',
     'return C.get("5.2 S70-own (70%)"), C.get("5.3 R-top")', hand_candidates),
    ("record from the 6-month outcome", 'return pu.assign(x=pu["xp%d" % OUT_H], cls=pu.spec)',
     'return pu.assign(x=pu["xp6"], cls=pu.spec)', hand_record_input),
]
src = open(SRC).read()
tmp = tempfile.mkdtemp(prefix="wfmut_")
caught_n = 0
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
    caught_n += caught
    if not caught:
        print("   NOT CAUGHT: " + what)
ok(caught_n == len(MUTANTS), "mutants caught %d of %d" % (caught_n, len(MUTANTS)))
print("7. report failure cleaned; timing q+3..q+14; mutants caught %d of %d: OK" % (caught_n, len(MUTANTS)))

print("checks: %d" % NCHECK[0])
print("WF SMOKE OK")
