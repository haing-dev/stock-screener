"""Smoke test of the post-B2 step (tools/bbgq/lib/postb2.py, job tools/bbgq/jobs/gm_postb2_v1.py; gm/CHANGES.md
"Post-B2: replication check (R) and sizing re-test (S)", 2026-11-28; TESTING_PROTOCOL 7.12) on synthetic panels,
invented card inputs and INVENTED fund-index series only (no Bloomberg, LSEG or FRED value; mocks of tests/b2_mocks.py).

Checks:
  overlay   factors by hand (cut absorbing, add persistent, cut before add, a new run resets, strict levels, s0); the
            daily trigger by hand; the overlay off = b2_batch's net and positions exactly for all ten rules; a by-hand
            overlay of one monthly rule; pairs scaled by one factor (hedge ratio kept); card 4's trigger reads the
            ^GSPC price return, not E14's carry part; versions x cells averaged
  tests     placebo identity map = the overlay item; placebo runs; paired difference (zero and a known shift)
  part R    index excess = PX change minus TB3MS(t-1) / 1200 on consecutive months; OLS / Newey-West = gm.stats on one
            regressor; a known linear index is explained (share near 1, alpha near 0); an as-of read with the 20-day
            delay ends at 2010-11; a target with status 'copy' or missing is not used
  seal      values after 2010 change nothing; truncation PASS at 2 dates and FAILS with the planted next-return trigger
  report    every registered line (R and S), verdict words, printing rule (no 5+ decimals; small groups count and
            sign), 55 trial rows (10 + 40 pod, 5 diag), the B2 report facts and the line-normalised sha
  job       PC layout: the lib pins + engine_ref + trial log pass; missing reports -> STOP before any store; a B2 report
            with other lines -> STOP; the real one PASSES; no Bloomberg store -> STOP; a changed postb2.py -> STOP
python3 tests/postb2_smoke.py      (also run from tests/run_tests.py)
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [REPO, os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "lseg"), HERE]

import b2_batch as B2  # noqa: E402
import b2_mocks as M  # noqa: E402
import b2_batch_smoke as BS  # noqa: E402
import postb2 as PS  # noqa: E402
from gm import stats as ST  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731


class MockPanel:
    """bbgdata.Panel semantics for one sheet: info(sid, per) -> catalog row; asof(date).series(sid, per) -> observations
    dated <= date and known (observation date + delay days <= date)."""

    def __init__(self, series, status, delay=20):
        self.s, self.st, self.delay = series, status, delay

    def info(self, sid, per=None):
        if sid not in self.st:
            raise KeyError(sid)
        return {"status": self.st[sid], "duplicate_of": ""}

    def asof(self, date):
        pan = self

        class A:
            def series(self, sid, per=None):
                s = pan.s[sid]
                known = s.index + pd.Timedelta(days=pan.delay) <= pd.Timestamp(date)
                return s[known & (s.index <= pd.Timestamp(date))]
        return A()


def run(check):
    tmp = tempfile.mkdtemp(prefix="postb2_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _run(check, tmp):
    s0 = PS.S0
    # ------------------------------------------------------------------------------------------------ factors by hand
    d = np.array([0, 1, 1, 1, 1, 1, 0, -1, -1, -1], float)
    pnl = np.array([0, 9, -0.5, -0.6, 5, 5, 0, 9, 0.5, 0.7]) * s0
    f, e, cu, ad = PS.factors(d, pnl, 1.0, False)
    # run 1: C(2) = -0.5, C(3) = -1.1 < -1 -> 0 from 3 (pnl[1] belongs to the month before the run: not counted)
    check("factors: cut at the first month the loss since entry exceeds L x s0, flat to the run's end; a new run starts "
          "at 1", list(f) == [0, 1, 1, 0, 0, 0, 0, 1, 1, 1] and (e, cu, ad) == (2, 1, 0), (list(f), e, cu, ad))
    f2, e2, cu2, ad2 = PS.factors(d, pnl, 1.0, True)
    # run 2 (dir -1): C(8) = 0.5, C(9) = 1.2 > 1 -> 2 from 9
    check("factors: add (2x) at the first month the gain exceeds G x s0 (G = L), persistent; cut checked first",
          list(f2) == [0, 1, 1, 0, 0, 0, 0, 1, 1, 2] and (cu2, ad2) == (1, 1), list(f2))
    d3 = np.array([1, 1, 1, 1, 1], float)
    p3 = np.array([0, 1.5, -1.0, -1.6, 9]) * s0
    f3, *_ = PS.factors(d3, p3, 1.0, True)
    check("factors: added then cut (C 1.5 -> 0.5 -> -1.1): 1, 2, 2, 0, 0 (a cut ends an added episode too)",
          list(f3) == [1, 2, 2, 0, 0], list(f3))
    f4, *_ = PS.factors(np.array([1, 1, 1], float), np.array([0, -1.0, 0]) * s0, 1.0, False)
    check("factors: the levels are strict (a loss of exactly L x s0 does not cut)", list(f4) == [1, 1, 1], list(f4))
    f5, *_ = PS.factors(np.array([1, 1, 1], float), np.array([0, 0, -2.0]) * s0, 1.0, False, plant="next_return")
    check("factors: the planted control reads next month's P&L (cut one month early)", list(f5) == [1, 0, 0], list(f5))
    check("s0 = 0.40 / sqrt(12)", abs(s0 - 0.40 / np.sqrt(12)) < 1e-15)
    fd, cd, ad_ = PS.daily_factors(0.5, np.array([0.1, -0.2, -0.2, -0.1, 0.3]), 1.0, False)
    # C after day 0 = 0.05, day 1 -0.05, day 2 -0.15 < -0.1155 -> 0 from day 3
    check("daily trigger: the state after day k's close sets day k + 1", list(fd) == [1, 1, 1, 0, 0] and cd == 1, list(fd))
    fd2, _c, ad2_ = PS.daily_factors(1.0, np.array([0.06, 0.07, -0.01, 0.0]), 1.0, True)
    check("daily trigger: add from the day after the gain exceeds G x s0", list(fd2) == [1, 1, 2, 2] and ad2_ == 1,
          list(fd2))
    # ------------------------------------------------------------------------------------------------ mocks
    m = M.inputs()
    b = BS.build(m)
    inp, rules = b["inp"], b["rules"]
    idn = PS.identity_off(rules, inp)
    check("identity (entry 13b): the overlay off gives every rule's B2 net series and positions exactly (difference 0)",
          all(v[0] for v in idn.values()) and len(idn) == 10, {k: v[1] for k, v in idn.items() if not v[0]})
    # by hand, card 2 R1, cell L1
    nm = "card 2 R1"
    ru = rules[nm]
    cellL1 = PS.CELLS[0]
    pos, info = PS.overlay_positions(nm, ru, inp, cells=(cellL1,))
    idx = inp["idx"]
    acc = None
    for u in ru["units"]:
        dd = u["dir"].reindex(idx).fillna(0.0)
        pu = B2.unit_positions(u, dd, inp["R"], "full")[u["market"]].reindex(idx).fillna(0.0)
        bb = pu.to_numpy()
        rr = np.nan_to_num(inp["R"][u["market"]].reindex(idx).to_numpy())
        pn = np.r_[0.0, bb[:-1] * rr[1:]]
        ff = np.zeros(len(idx))
        i = 0
        dv = dd.to_numpy()
        while i < len(idx):
            if dv[i] == 0:
                i += 1
                continue
            j = i
            while j + 1 < len(idx) and dv[j + 1] == dv[i]:
                j += 1
            C, st = 0.0, 1.0
            ff[i] = 1.0
            for s in range(i + 1, j + 1):
                if st > 0:
                    C += pn[s]
                    if C < -s0:
                        st = 0.0
                ff[s] = st
            i = j + 1
        x = pu * ff
        acc = x if acc is None else acc + x
    hand = acc / len(ru["versions"])
    check("overlay by hand (card 2 R1, cell L1): trade group = version, trigger on the panel return, cut flat to the "
          "run's end", np.allclose(pos["bd_us_10y"].to_numpy(), hand.to_numpy(), atol=1e-14) and info["cut"]["L1"] >= 1,
          (float(np.max(np.abs(pos["bd_us_10y"] - hand))), info["cut"]))
    # pairs: one factor on both legs
    nm3 = "card 3 R2"
    p3o, _i = PS.overlay_positions(nm3, rules[nm3], inp)
    p3b = B2.rule_positions(rules[nm3], inp)
    okp = True
    keys = PS.groups_of(nm3, rules[nm3])
    for c in PS.CELLS:
        pc, ic = PS.overlay_positions(nm3, rules[nm3], inp, cells=(c,))
        reb = {}
        for u, k in zip(rules[nm3]["units"], keys):
            pu = B2.unit_positions(u, u["dir"].reindex(idx).fillna(0.0), inp["R"], "full")
            for mk, pp in pu.items():
                reb[mk] = reb.get(mk, 0.0) + pp.reindex(idx).fillna(0.0) * ic["F"][c[0]][k]
        okp &= all(np.allclose(pc[mk].to_numpy(), (reb[mk] / len(rules[nm3]["versions"])).to_numpy(), atol=1e-14)
                   for mk in ("bd_us_2y", "bd_us_10y"))
    check("pairs (card 3 R2): one trade group per version holds both legs (factor on the pair, hedge kept: legs of "
          "opposite sign in every cell)", okp and len(set(keys)) == len(rules[nm3]["versions"]) and
          set(p3o.columns) == set(p3b.columns))
    k5 = PS.groups_of("card 1 R5", rules["card 1 R5"])
    check("card 1 R5 trade groups = (version, currency): stock and bond legs of one currency share a group",
          len(set(k5)) < len(k5) and all(len(k) == 2 for k in k5))
    # card 4: trigger on the price return, not on E14's carry part
    r41 = rules["card 4 R1"]
    a0 = PS.rule_run_ov("card 4 R1", r41, inp)
    inp2 = dict(inp, e=inp["e"] + 0.002)
    Pa, _ = PS.card4_positions(r41, inp)
    Pb, _ = PS.card4_positions(r41, inp2)
    r41b = dict(r41)
    r41b["lv"] = r41["lv"] * np.exp(np.cumsum(np.random.default_rng(2).normal(0, 0.01, len(r41["lv"]))))
    Pc, _ = PS.card4_positions(r41b, inp)
    check("card 4 trigger: E14's carry part does not move the overlay (price return only); the ^GSPC path does",
          np.array_equal(Pa.to_numpy(), Pb.to_numpy()) and not np.array_equal(Pa.to_numpy(), Pc.to_numpy()) and
          a0["net"].abs().sum() > 0)
    # ------------------------------------------------------------------------------------------------ placebo, paired
    nm1 = "card 1 R1"
    w1 = PS.rule_run_ov(nm1, rules[nm1], inp)["net"]
    Dd = pd.DataFrame({i: u["dir"].reindex(idx).fillna(0.0) for i, u in enumerate(rules[nm1]["units"])})
    idm = ST.move_rows(Dd, np.arange(len(w1)), str(w1.index[0] - 1))
    x = PS.rule_run_ov(nm1, rules[nm1], inp, dirs={i: idm[i] for i in Dd.columns})["net"]
    check("placebo: the identity map reproduces the overlay item (the overlay re-run on the moved directions)",
          np.allclose(x, w1))
    pl = PS.placebo_ov(nm1, rules[nm1], inp, w1, n=4)
    pl4 = PS.placebo_ov("card 4 R3", rules["card 4 R3"], inp, PS.rule_run_ov("card 4 R3", rules["card 4 R3"],
                                                                             inp)["net"], n=3)
    check("placebo: runs on monthly and daily rules, b2_batch's date maps", pl["n"] == 4 and pl4["n"] == 3)
    pz = PS.paired(w1, w1)
    pk = PS.paired(w1, w1 + 0.001)
    check("paired difference: zero on itself; a known shift of 0.1%/month gives a mean difference of 1.2%/yr",
          pz["dsr"] == 0 and abs(pz["dmean"]) < 1e-15 and abs(pk["dmean"] - 0.012) < 1e-12 and pk["dsr"] > 0)
    # ------------------------------------------------------------------------------------------------ part R
    tb3 = pd.Series(np.linspace(3, 8, 432), index=pd.period_range("1975-01", "2010-12", freq="M"))
    lv = pd.Series([100.0, 101.0, 103.0, 103.0], index=pd.PeriodIndex(["1990-01", "1990-02", "1990-03", "1990-05"],
                                                                         freq="M"))
    xe = PS.index_excess(lv, tb3)
    want = [101 / 100 - 1 - tb3[P("1990-01")] / 1200, 103 / 101 - 1 - tb3[P("1990-02")] / 1200]
    check("index excess: PX(t) / PX(t-1) - 1 - TB3MS(t-1) / 1200 on consecutive months only (a gap month gives none)",
          list(xe.index) == [P("1990-02"), P("1990-03")] and np.allclose(xe.to_numpy(), want))
    # 1.0.1 M2: a 6-level flat run drops its 5 zero-change months (dates printed); a 5-level run is kept
    ixs = pd.period_range("1981-01", periods=24, freq="M")
    vals = np.r_[np.linspace(100, 110, 6), [110.0] * 5, np.linspace(111, 118, 4), [118.0] * 4, np.linspace(119, 123, 5)]
    lvs = pd.Series(vals, index=ixs)
    sinfo = {}
    xs = PS.index_excess(lvs, tb3, sinfo)
    drop = [p_ for p_ in ixs[1:] if p_ not in xs.index]
    check("M2 (1.0.1): 6 equal levels (5 zero changes) drop 5 months, dated; 5 equal levels (4 zero changes) kept",
          sinfo["dropped"] == 5 and sinfo["zero"] == 9 and sinfo["runs"] == [(P("1981-07"), P("1981-11"))] and
          drop == list(pd.period_range("1981-07", "1981-11", freq="M")) and len(xs) == 23 - 5 and
          PS.stale_txt(sinfo) == "zero-change months 9 | stale runs (>= 6 equal levels) 1: 1981-07..1981-11 | months "
                                 "dropped 5", (sinfo, PS.stale_txt(sinfo)))
    Lc = []
    PS.replication({"E Index": ("empty", xs.iloc[0:0], "ok", sinfo)}, {"a1": pd.DataFrame({"x": xs * 0})}, Lc.append)
    check("C3 (1.0.1): an empty target series is NOT USED (no crash), with its stale clause",
          any(x_.startswith("R TARGET | E Index | empty (requested; identity unverified) | NOT USED: no index return | "
                            "zero-change months 9") for x_ in Lc), Lc[:3])
    rng = np.random.default_rng(8)
    yi = pd.Series(rng.normal(0, 0.03, 300), index=pd.period_range("1985-01", periods=300, freq="M"))
    xi = pd.Series(rng.normal(0, 0.03, 300), index=yi.index) + 0.3 * yi
    f1 = PS.ols_nw(yi, xi.to_frame("x"))
    check("OLS / Newey-West (6 lags): the intercept t = gm.stats.nw_alpha_t on one regressor",
          abs(f1["t"] - ST.nw_alpha_t(yi, xi, lags=6)) < 1e-9)
    bk = b["R"]["eq_us_spx"] * 0 + pd.Series(rng.normal(0.008, 0.03, len(b["R"])), index=b["R"].index)
    pods = {p: pd.Series(rng.normal(0.005, 0.03, len(b["R"])), index=b["R"].index) for p in PS.PODS}
    pods["value"] = pods["value"].where(pods["value"].index >= P("1982-04"))
    nets = {n: B2.rule_run(rules[n], inp)["net"] for n in PS.RULES}
    sets, filled = PS.explanatory_sets(bk, pods, inp["R1"]["eq_us_spx"], nets, book_k0=bk)
    check("sets: a1 book, a2 four pods, b + S&P, c + 4 Incubator rules, d + 10 rules; a pod month without a return "
          "enters as 0 (counted)", [list(sets[k].columns) for k in ("a1", "a2")] == [["book"], list(PS.PODS)] and
          sets["c"].shape[1] == 9 and sets["d"].shape[1] == 15 and filled["value"] == 87)
    ix = pd.period_range("1980-02", "2010-11", freq="M")
    yk = (0.7 * sets["b"]["trend"] + 0.4 * sets["b"]["eq_us_spx"]).reindex(ix) + \
        pd.Series(rng.normal(0, 0.002, len(ix)), index=ix)
    tg = {"X Index": ("known linear index", yk, "ok"), "Y Index": ("unusable", None, "status copy"),
          "Z Index": ("from 1987", yk[yk.index >= P("1987-01")], "ok")}
    L = []
    rr = PS.replication(tg, {k: v for k, v in sets.items() if k != "a1k0"}, L.append,
                        corr_with={"the A2-final book (k = 1)": bk})
    fb = rr["X Index"]["fits"]["b"]
    check("part R: a known linear index is explained by set b (R2 near 1, betas recovered, alpha near 0, share near 1)",
          fb["r2"] > 0.97 and abs(fb["betas"]["trend"] - 0.7) < 0.02 and abs(fb["betas"]["eq_us_spx"] - 0.4) < 0.02 and
          abs(fb["alpha"]) < 5e-4, (fb["r2"], fb["betas"], fb["alpha"]))
    txt = "\n".join(L)
    needR = ["--- PART R", "R TARGET | X Index", "R TARGET | Y Index | unusable (requested; identity unverified) | NOT "
             "USED: status copy", "R INDEX | X Index", "R FIT | X Index | set a1 A2-final book", "R FIT | X Index | set "
             "a2 four pods", "R FIT | X Index | set b", "R FIT | X Index | set c", "R FIT | X Index | set d",
             "R ERAS | X Index | set b", "R SUMMARY | X Index", "R LIMITS |", "R NOT AVAILABLE |"]
    check("part R report: every registered line", all(z in txt for z in needR), [z for z in needR if z not in txt])
    check("part R report: eras: 1980-02..1989-12 = 119 months printed as values; an index from 1987-01 has 36 months in "
          "1975-89: count and sign only", re.search(r"X Index \| set b .*1975-89 months 119, alpha -?\d+\.\d\d \(119\)",
                                                    txt) is not None and
          re.search(r"Z Index \| set b .*1975-89 months 36, alpha n 36, sign", txt) is not None)
    Lk = []
    PS.context_k0("X Index", yk, bk, b["R"]["eq_us_spx"], Lk.append)
    check("part R context: a1 at k = 0 line and the k = 0 correlations", Lk[0].startswith("R FIT | X Index | set a1 at "
                                                                                          "k = 0") and
          Lk[1].startswith("R INDEX K0 | X Index"))
    # as-of read with the 20-day delay
    days = pd.date_range("1999-11-30", "2010-12-31", freq="ME")
    sers = {"EHFI251 Index|PX_LAST": pd.Series(np.linspace(100, 150, len(days)), index=days),
            "EHFI253 Index|PX_LAST": pd.Series(np.linspace(100, 150, len(days)), index=days)}
    mp = MockPanel(sers, {"EHFI251 Index|PX_LAST": "ok", "EHFI253 Index|PX_LAST": "copy"})
    s1, w1_ = PS.index_series(mp, "EHFI251 Index")
    s2, w2_ = PS.index_series(mp, "EHFI253 Index")
    s3, w3_ = PS.index_series(mp, "HEDGGLMA Index")
    check("as-of read: with the 20-day delay the last month known on 2010-12-31 is 2010-11; status 'copy' and a missing "
          "row are not used", s1.index[-1] == P("2010-11") and s1.index[0] == P("1999-11") and s2 is None and
          w2_ == "status copy" and s3 is None and w3_ == "not in the store", (s1.index[-1], w2_, w3_))
    # ------------------------------------------------------------------------------------------------ seal, truncation
    ml = M.inputs(late=True)
    bl = BS.build(ml)
    same = all(np.allclose(PS.rule_run_ov(n, bl["rules"][n], bl["inp"])["net"],
                           PS.rule_run_ov(n, rules[n], inp)["net"]) for n in PS.RULES)
    check("seal: values planted after 2010-12 change no overlay return", same)

    def bc(plant):
        return lambda T: PS.build_cut(T, b["R"], b["D"], b["gspc"], m["ci"], b["fxv"], b["tb3"], b["eps"], plant=plant)
    sink = []
    ok, _r = B2.truncation(bc(None), ["1993-12-31", "2007-06-30"], sink.append, label="POSTB2 TRUNC")
    nst = int(re.search(r"stages (\d+)", sink[0]).group(1)) if sink else 0
    check("truncation (entry 14): every B2 rule stage and overlay stage at 2 cut dates, 0 differing cells (%d stages)"
          % nst, ok and nst > 100, sink)
    sink2 = []
    okc, _r = B2.truncation(bc("next_return"), ["2007-06-30"], sink2.append, label="POSTB2 TRUNC")
    check("truncation control: the trigger reading next month's return FAILS", not okc, sink2)
    sink3 = []
    okc3, r3 = B2.truncation(bc("next_return"), ["1984-12-31"], sink3.append, label="POSTB2 TRUNC")
    check("truncation control inside a card 4 R1 window (1984-12-31): the daily trigger reading day k + 2 FAILS on a "
          "card 4 stage", not okc3 and any(k.startswith("card 4") for k, _n in r3["1984-12-31"][0]), sink3)
    # ------------------------------------------------------------------------------------------------ report S
    LS = []
    res_s = PS.report_s(rules, inp, b["R"]["eq_us_spx"], out=LS.append, n_placebo=3,
                        trials_path=os.path.join(REPO, "tests", "data", "trials_postb2_shipped.csv"))
    ts = "\n".join(LS)
    needS = ["--- PART S"] + ["OVERLAY | %s + sizing overlay" % n for n in PS.RULES] + \
        ["WINDOW | %s + sizing overlay" % n for n in PS.RULES] + ["SECOND-LOOK VERDICT | %s + sizing overlay" % n
                                                                   for n in PS.RULES] + \
        ["selection inflation (7.8 item 2", "selection inflation with this run's pod rows added", "POSTB2 S SUMMARY |"]
    check("part S report: every registered line", all(z in ts for z in needS), [z for z in needS if z not in ts])
    judged = [n for n, v in res_s["items"].items() if "not judgeable" not in v["status"]]
    okj = all(all(("%s | %s + sizing overlay" % (k, n)) in ts for k in ("T1", "T2", "T3", "T4", "ERAS", "POD",
                                                                          "TUNED KNOBS")) for n in judged) and \
        all(all(("%s | %s + sizing overlay" % (k, n)) in ts for k in ("PAYOFF SHAPE", "CELLS")) and
            ts.count("CELL | %s + sizing overlay" % n) == 4 and "FIXED SIZE | %s |" % n in ts for n in PS.RULES)
    check("part S report: every judged item has T1-T4, eras, POD, knobs; every item payoff shape, fixed size, 4 CELL "
          "lines, CELLS (%d judged)"
          % len(judged), okj and len(judged) >= 3)
    nvs = [int(z) for z in re.findall(r"^OVERLAY \| .*? \| versions (\d+) ", ts, re.M)]
    check("versions: B2 versions x 4 cells averaged (OVERLAY lines sum to 62 x 4 = 248)", sum(nvs) == 248 and
          len(nvs) == 10, nvs)
    nj = [n for n, v in res_s["items"].items() if "not judgeable" in v["status"]]
    check("C5 (1.0.1): a not-judgeable item also prints ERAS, POD and TUNED KNOBS (%d on the mock)" % len(nj),
          all(all(("%s | %s + sizing overlay" % (k, n)) in ts for k in ("ERAS", "POD", "TUNED KNOBS")) for n in nj))
    check("C9 (1.0.1): every OVERLAY line states 2 units of rule risk while added",
          ts.count("an added group holds 2 units of rule risk (20% volatility at held size)") == 10)
    check("part S verdict words: '(second look)' only; the B2 verdict printed beside",
          all(v["status"] in ("Incubator (second look)", "Shelved (second look)", "not judgeable (second look)")
              for v in res_s["items"].values()) and ts.count("B2 verdict of") == 10)
    check("printing: no number with 5+ decimals (R and S)", not re.findall(r"\d\.\d{5,}", ts + txt),
          re.findall(r".{40}\d\.\d{5,}.{10}", ts + txt)[:3])
    small = re.findall(r"n (\d+), sign", ts + txt)
    check("printing: values under 60 months as count and sign only", all(int(z) < 60 for z in small))
    rr5 = {t: {"n": 300} for t in ("A", "B", "C", "D", "E")}
    rows = PS.trial_rows(rr5, res_s)
    fam = [r_["family"] for r_ in rows]
    check("trial rows: 55 (10 rule + overlay, 40 cell-alone 'pod' rows, 5 'diag' rows), second look in every note",
          len(rows) == 55 and fam.count("pod") == 50 and fam.count("diag") == 5 and
          all("SECOND LOOK" in r_["note"] for r_ in rows if r_["family"] == "pod") and
          len({r_["hash"] for r_ in rows}) == 55)
    check("trial rows: one row fewer per index not used", len(PS.trial_rows(dict(list(rr5.items())[:4]), res_s)) == 54)
    # ------------------------------------------------------------------------------------------------ B2 report facts
    rep = os.path.join(REPO, "tools", "bbgq", "results", "gm_b2_v1.txt")
    fct, why = PS.b2_report_facts(rep)
    check("B2 report facts: the real report gives F0 and POD lines for all ten rules and its line sha is registered",
          fct is not None and fct["card 4 R1"]["sr"] == 0.59 and fct["card 1 R1"]["held"] == 257 and
          PS.lines_sha(rep) == PS.B2_REPORT_LINES_SHA, why)
    lf = os.path.join(tmp, "lf.txt")
    open(lf, "w", newline="\n").write("\n".join(open(rep, encoding="utf-8").read().splitlines()) + "\n")
    check("line-normalised sha: the LF copy has the registered sha too", PS.lines_sha(lf) == PS.B2_REPORT_LINES_SHA)
    bad = os.path.join(tmp, "bad.txt")
    open(bad, "w").write(open(rep, encoding="utf-8").read().replace("card 4 R1 INCUBATOR", "card 4 R1 SHELVED"))
    check("B2 report facts: another B2 SUMMARY line -> not usable", PS.b2_report_facts(bad)[0] is None)
    # ------------------------------------------------------------------------------------------------ job
    loc = os.path.join(tmp, "local")
    lib = os.path.join(loc, "lib")
    os.makedirs(lib)
    shutil.copytree(os.path.join(REPO, "gm"), os.path.join(lib, "gm"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copy(os.path.join(REPO, "tests", "data", "trials_postb2_shipped.csv"), os.path.join(lib, "gm", "trials.csv"))
    bq = os.path.join(REPO, "tools", "bbgq")
    for rel in ("lib/gm_engine.py", "lib/bbg_panel.py", "lib/bbgdata.py", "lib/a1_panel.py", "lib/a2_batch.py",
                "lib/diag_a2.py", "lib/diag_preb.py", "lib/card_inputs.py", "lib/b2_batch.py", "lib/postb2.py",
                "live_sources.csv", "untouched_markets.csv", "engine_ref.json"):
        shutil.copy(os.path.join(bq, rel), os.path.join(lib, os.path.basename(rel)))
    for f_ in os.listdir(os.path.join(REPO, "tools", "lseg")):
        if f_ in ("lsegdata.py", "lseg_rules.py") or f_.endswith(".csv"):
            shutil.copy(os.path.join(REPO, "tools", "lseg", f_), os.path.join(lib, f_))
    # seal entry 2026-12-22 (gm/CHANGES.md, item 4): the PC lib keeps the lists the job ran with (lock v2 / v5);
    # the repo lists now hold the added Korea / London cocoa / RUB / EM-yield lines, so copy the frozen old lists
    for f_, frozen in (("untouched_markets.csv", "untouched_markets_lockv2.csv"),
                       ("lseg_untouched.csv", "lseg_untouched_lockv5.csv")):
        shutil.copy(os.path.join(REPO, "tests", "data", frozen), os.path.join(lib, f_))
    env = dict(os.environ, BBG_WORK=os.path.join(loc, "work"), PYTHONPATH="")
    env.pop("PYTHONDONTWRITEBYTECODE", None)
    job_src = open(os.path.join(bq, "jobs", "gm_postb2_v1.py"), encoding="utf-8").read()
    p_sha = hashlib.sha256(open(os.path.join(bq, "lib", "postb2.py"), "rb").read()).hexdigest()
    job_src = re.sub(r'"postb2.py": "[^"]*"', '"postb2.py": "%s"' % p_sha, job_src)   # the build note pins it
    job = os.path.join(tmp, "gm_postb2_v1.py")
    open(job, "w", encoding="utf-8").write(job_src)

    def go():
        q_ = subprocess.run([sys.executable, job], cwd=loc, env=env, capture_output=True, text=True, timeout=600)
        return q_.stdout + q_.stderr
    o0 = go()
    check("job (PC layout): gm code, engine_ref, config hashes, 12 lib files, 5 LSEG config lists and the trial-log "
          "digest PASS (19 'PASS lib' lines); no A2 report -> STOP before any store",
          "PASS gm code vs reference" in o0 and o0.count("PASS lib ") == 19 and
          "FAIL A2 report gm_a2_v1.txt: missing" in o0 and "lock id" not in o0, o0[-1500:])
    os.makedirs(os.path.join(loc, "results"))
    import diag_a2_smoke as DS
    open(os.path.join(loc, "results", "gm_a2_v1.txt"), "w").write(DS.a2_report_text())
    open(os.path.join(loc, "results", "gm_core_v1.txt"), "w").write(
        "CORE BOOK V1 EMPTY | no Core candidate passed\nCORE V1 JOB DONE\n")
    o1 = go()
    check("job: A2 and Core reports PASS, no B2 report -> STOP before any store",
          "PASS A2 report" in o1 and "PASS report gm_core_v1.txt" in o1 and "FAIL report gm_b2_v1.txt" in o1 and
          "lock id" not in o1, o1[-900:])
    open(os.path.join(loc, "results", "gm_b2_v1.txt"), "w").write(open(bad, encoding="utf-8").read())
    o2 = go()
    check("job: a B2 report with another summary -> STOP", "FAIL report gm_b2_v1.txt" in o2 and "lock id" not in o2,
          o2[-900:])
    shutil.copy(rep, os.path.join(loc, "results", "gm_b2_v1.txt"))
    o3 = go()
    check("job: the real B2 report PASSES (lines sha, summary, F0 and POD lines); no Bloomberg store -> STOP before any "
          "value is read", "PASS report gm_b2_v1.txt: ok" in o3 and "STOP: checks failed" in o3 and
          "LSEG store" not in o3, o3[-900:])
    with open(os.path.join(lib, "postb2.py"), "a") as f_:
        f_.write("\n# changed\n")
    o4 = go()
    check("job: a changed postb2.py stops it at the hash check", "FAIL lib postb2.py" in o4 and
          "STOP: lib file differs from the registered build: postb2.py" in o4, o4[-600:])
    check("job output: no number with 5+ decimals", not re.findall(r"\d\.\d{5,}", o0 + o1 + o2 + o3 + o4))
    pyc = [os.path.join(d_, x_) for d_, _s, fs in os.walk(lib) for x_ in fs if x_.endswith(".pyc")]
    check("job: no .pyc written under lib\\", not pyc, pyc[:3])


if __name__ == "__main__":
    fails = []

    def check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)[:900]))
        if not ok:
            fails.append(name)
    run(check)
    print("POSTB2 SMOKE " + ("PASSED" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
