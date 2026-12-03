"""Smoke test of the weakness-check repairs part 2 job (tools/bbgq/lib/repairs2.py, job tools/bbgq/jobs/gm_repairs_v2.py;
gm/CHANGES.md "Weakness-check repairs, part 2: PC job gm_repairs_v2", registered 2026-12-03) on MOCK panels, a MOCK LSEG
store and SYNTHETIC prices only (the mock loader set of tests/holdout_smoke.py, extended with Yahoo monthly / daily
commodity files, a US CPI input and a mock lsegdata store). The two CPI files are the real public FRED / ALFRED files of
branch macro-data 264d0a2 (read from git; CPI is not market data). Nothing here reads a real market value.

Checks:
  R13   the engine's cost and net reproduced bit for bit from the positions as run (sealed and holdout mock runs); era
        multipliers; HOP table with the EM premium ratio; form nets and mean costs by hand
  R18   fill plan (match rate, decision, interior gaps, fillable months) by hand; the loader swap is restored; the filled
        holdout panel differs only in the filled commodity returns, equal to the level ratios; gained / still-missing
  R09   card-inputs break rule on a synthetic base change and on the real files (break 1988-01 only); find_cpi sha check;
        the CPI swap touches the United States only, signals change and returns do not
  R10   LSEG c1 returns rolled on TR.ExpiryDate identity (and on the exchange rules where it is missing) = the synthetic
        truth; identity counts; lsegdata.Panel read of the mock store; statistics and the 'doubtful' reading by hand
  job   the item sections on the mock objects (all five ids, formats, no >4-decimal number, no return value in R18 /
        R10 lines), NOT COMPLETED paths (no CPI files, LSEG lock not v5, ALL after R09 missing), STOP paths in a PC
        layout, LIB_SHA pins = the repo files, no .pyc
python3 tests/gm_repairs2_smoke.py      (also run from tests/run_tests.py)
"""
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [REPO, os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "lseg"),
                os.path.join(REPO, "tools", "power"), HERE]

import b1_curve as BC  # noqa: E402
import b1_curve_smoke as B1S  # noqa: E402
import diag_a2 as DG  # noqa: E402
import holdout as HO  # noqa: E402
import holdout_smoke as HS  # noqa: E402
import lseg_rules as LR  # noqa: E402
import lsegdata as LD  # noqa: E402
import repairs as RP  # noqa: E402
import repairs2 as RP2  # noqa: E402
import site_export as SE  # noqa: E402
from gm import book as B  # noqa: E402
from gm import config as CF  # noqa: E402
from gm import execution as EX  # noqa: E402
from gm import seal as SL  # noqa: E402
from gm import stats as ST  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
RESULTS = os.path.join(REPO, "tools", "bbgq", "results")
REPORT = os.path.join(RESULTS, "gm_holdout_v1.txt")
E_MOCK = P("2016-10")
GAPS_HG = ("2003-06", "2012-03")
GAP_GC = "2004-02"


def write_marker(work, body):
    os.makedirs(work, exist_ok=True)
    with open(HO.marker_path(work), "w", encoding="utf-8") as f:
        f.write("holdout run (one time) | job gm_holdout_v1 | %s | freeze sha256 %s | report lines sha256 %s | lines %d "
                "| written test\n" % (HO.VERSION, HO.FREEZE_SHA, HO.lines_sha(body), len(body)))
        for x in body:
            f.write(x + "\n")


def git_bytes(path):
    return subprocess.check_output(["git", "-C", REPO, "show", "%s:%s" % (RP2.CPI_COMMIT, path)])


# =====================================================================================================================
# synthetic LSEG futures (HG with TR.ExpiryDate on c1 / c2; PL without) and the mock store
# =====================================================================================================================
def synth_root(root, seed, cal, drop_exp=()):
    """c1 / c2 month-end prices of the contracts the base rule calendar says they hold; TR.ExpiryDate = the held
    contract's last trading day (dropped in drop_exp months); truth = month-t return of the contract c1 holds at t."""
    rng = np.random.default_rng(seed)
    g = pd.period_range("1973-01", "2011-06", freq="M")
    S = pd.Series(np.exp(np.cumsum(rng.normal(0.002, 0.05, len(g)))), index=g)
    basis, noise = {}, {}

    def price(dl, p):
        if dl not in basis:
            basis[dl] = rng.normal(0, 0.05)
        if (dl, p) not in noise:
            noise[(dl, p)] = rng.normal(0, 0.01)
        return float(S[p] * np.exp(basis[dl] + noise[(dl, p)]))
    px, ex, held = {1: {}, 2: {}}, {1: {}, 2: {}}, {}
    for p in pd.period_range("1974-06", "2010-12", freq="M"):
        day = LD.trading_day(p.to_timestamp(how="end").date(), "US")
        for n in (1, 2):
            hh = cal.held(root, n, pd.Timestamp(day))
            dl = hh[1][:7]
            px[n][p] = price(dl, p)
            if not (n == 1 and str(p) in drop_exp):
                ex[n][p] = float(hh[2].year * 10000 + hh[2].month * 100 + hh[2].day)
            held[(n, p)] = dl
    truth = {}
    for p in pd.period_range("1975-01", "2010-12", freq="M"):
        dl = held[(1, p)]
        assert dl in (held[(1, p - 1)], held[(2, p - 1)])
        truth[p] = price(dl, p) / price(dl, p - 1) - 1
    return px, ex, pd.Series(truth)


def mock_lseg(wd, synth):
    """A mock lsegdata store (b1_curve_smoke.write_store) with HP:<root>c1 / c2 CLOSE and RD:<root>c1 / c2
    TR.EXPIRYDATE monthly series (calendar month-end labels). -> lock id."""
    cat, rows = [], []
    for root, (px, ex, _t) in synth.items():
        for kind, d in (("px", px), ("ex", ex)):
            for n, s in d.items():
                if not s:
                    continue
                fn, fld = ("HP", "CLOSE") if kind == "px" else ("RD", "TR.EXPIRYDATE")
                sid = "%s:%sc%d|%s" % (fn, root, n, fld)
                cat.append({"file": "L4b", "fn": fn, "code": "%sc%d" % (root, n), "field": fld, "per": "M",
                            "status": "ok", "series_id": sid, "duplicate_of": "", "untouched": 0})
                for p, v in s.items():
                    d_ = p.to_timestamp(how="end").normalize()
                    rows.append((sid, "M", d_, d_, float(v), 0))
    long = pd.DataFrame(rows, columns=["sid", "per", "obs", "key", "value", "hol"])
    long["obs"] = pd.to_datetime(long["obs"]).astype("datetime64[ns]")
    long["key"] = pd.to_datetime(long["key"]).astype("datetime64[ns]")
    long["hol"] = long["hol"].astype("int8")
    B1S.write_store(wd, pd.DataFrame(cat), long)
    lid, _why = BC.lseg_lock_of(wd)
    return lid


# =====================================================================================================================
# the mock gm loaders, extended (Yahoo monthly / daily commodity files, cm_platinum, a US CPI input)
# =====================================================================================================================
def ext_mock(hg_truth):
    M = HS.mock_M()
    Pm, DLm, Gm = M["P"], M["DL"], M["G"]
    grid = pd.period_range("1960-01", HS.END, freq="M")
    rng = np.random.default_rng(77)
    # copper: level whose design returns are the LSEG truth plus a little noise; gaps in the Yahoo monthly file
    r = pd.Series(rng.normal(0.004, 0.05, len(grid)), index=grid)
    r.loc[hg_truth.index] = hg_truth.values + rng.normal(0, 0.001, len(hg_truth))
    r[r.index < P("1975-01")] = np.nan
    lv_hg = (1 + r.fillna(0)).cumprod().where(r.index >= P("1974-12"))
    lv_gc = pd.Series(np.exp(np.cumsum(rng.normal(0.003, 0.04, len(grid)))), index=grid).where(grid >= P("1990-01"))
    y_hg, y_gc = lv_hg.copy(), lv_gc.copy()
    for m in GAPS_HG:
        y_hg[P(m)] = np.nan
    y_gc[P(GAP_GC)] = np.nan
    y_cper = lv_hg.where(grid >= P("2011-08"))
    ymon = {"Y:HG=F": y_hg, "Y:GC=F": y_gc, "Y:CPER": y_cper}
    orig_csv = Pm._csv
    Pm._csv = lambda name: ymon[name].copy() if name in ymon else orig_csv(name)
    Pm.Y = lambda sym: Pm._csv("Y:" + sym)
    Pm.COMMOD = {"cm_gold": (None, "GC=F", "gc.f", None), "cm_copper": ("CPER", "HG=F", "hg.f", None)}
    pl = pd.Series(rng.normal(0.002, 0.05, len(grid)), index=grid).where(grid >= P("1975-01"))
    orig_build = Pm.build

    def build2():
        R, a, b, rf = orig_build()
        R = R.copy()
        R["cm_gold"] = Pm.Y("GC=F").pct_change(fill_method=None).reindex(R.index)
        R["cm_copper"] = Pm.Y("HG=F").pct_change(fill_method=None).reindex(R.index)
        R["cm_platinum"] = pl.reindex(R.index)
        return R, a, b, rf
    Pm.build = build2
    # daily files: HG=F month-ends = the level (match 100%), GC=F 3% off (match 0%)
    days = pd.bdate_range("1975-01-01", "2016-12-30")
    dmon = days.to_period("M")
    noise = pd.Series(rng.normal(0, 0.01, len(days)), index=days)
    last = pd.Series(days, index=days).groupby(dmon).transform("max") == pd.Series(days, index=days)
    d_hg = pd.Series(lv_hg.reindex(dmon).to_numpy(), index=days) * np.where(last, 1.0, np.exp(noise))
    d_gc = pd.Series(lv_gc.reindex(dmon).to_numpy(), index=days) * 1.03
    dd = {"HG=F": d_hg.dropna(), "GC=F": d_gc.dropna()}
    orig_d = DLm._daily_csv

    def dcsv(name):
        if name in dd:
            return dd[name].copy()
        try:
            return orig_d(name)
        except KeyError:
            return pd.Series(dtype=float)
    DLm._daily_csv = dcsv
    DLm.yahoo_daily = lambda sym: DLm._daily_csv(sym)
    # US CPI input of the value signal (currencies only, so the cross-sectional rank moves)
    Gm.FX_MACRO = {"EZ": "DE"}
    Gm.cpi_yoy = lambda cc: pd.Series(3.0 if cc == "US" else 2.0, index=grid)
    orig_vv = Gm.value_values

    def vv(R):
        V = orig_vv(R).copy()
        gap = (Gm.cpi_yoy("US") - Gm.cpi_yoy("JP")).reindex(V.index) / 100
        for c, w in (("fx_jpy", 1.0), ("fx_gbp", -0.5)):
            if c in V:
                V[c] = V[c] + w * gap * np.array([(p - P("1960-01")).n for p in V.index]) / 600.0   # point in time
        return V
    Gm.value_values = vv
    return M, {"lv_hg": lv_hg, "y_hg": y_hg, "pl": pl}


# =====================================================================================================================
def run(check):
    tmp = tempfile.mkdtemp(prefix="gm_repairs2_smoke_")
    old_lock = RP2.LSEG_LOCK
    try:
        _run(check, tmp)
    finally:
        RP2.LSEG_LOCK = old_lock
        shutil.rmtree(tmp, ignore_errors=True)


def _r13(check, bk_s, bk_h):
    for lab, bk in (("sealed", bk_s), ("holdout", bk_h)):
        g = RP2.cost_gate(bk)
        n0 = RP2.net_with(bk, "engine")[0]
        check("R13 %s mock: engine cost and net re-formed from the positions as run bit for bit (diff 0, missing 0); "
              "the re-run path at x 1 = the engine's net" % lab,
              g["cost"] == (0.0, 0) and g["net"] == (0.0, 0) and g["n"] > 0 and
              RP.max_abs_diff(n0, bk["net"]) == (0.0, 0), g)
    idx = pd.PeriodIndex([P(x) for x in ("1975-01", "1992-12", "1993-01", "2002-12", "2003-01", "2016-10")])
    ma, mc = RP2.era_mult(idx, "a"), RP2.era_mult(idx, "c")
    ow = RP2.one_way(["eq_us_spx", "eq_cn", "eq_de_dax", "fx_mxn", "fx_jpy", "bd_us_10y", "st_de_2y", "cm_wti",
                      "cm_aqr_ew", "sp_us_2s10s"], "b")
    check("R13 multipliers (x 6 to 1992-12, x 2 1993-01..2002-12, x 1 after; form c x 1) and the HOP table (equity "
          "6 bp, EM equity 6 x 5 / 2, currencies 3 bp, EM currency 3 x 8 / 2, bonds and short rates 1 bp, commodities "
          "10 bp, others keep ours)",
          list(ma) == [6.0, 6.0, 2.0, 2.0, 1.0, 1.0] and list(mc) == [1.0] * 6 and RP2.em_ratio("EQ") == 2.5 and
          RP2.em_ratio("FX") == 4.0 and np.allclose(ow.values * 1e4, [6, 15, 6, 12, 3, 1, 1, 10, 10, 3], atol=1e-12),
          (list(ma), list(ow * 1e4)))
    # form (a) and (b) nets by hand (numpy, per market)
    for form in ("a", "b"):
        bk = bk_s
        pos = bk["pos"]
        cols = list(pos.columns)
        o = np.array([(B.cost_bp(k)[0] if form == "a" else
                       (RP2.HOP_BP[RP2.cost_class(k)] * (2.5 if k in B.EM_EQ else 4.0 if k in B.EM_FX else 1.0)
                        if RP2.cost_class(k) else B.cost_bp(k)[0])) / 1e4 for k in cols])
        ro = np.array([B.cost_bp(k)[1] for k in cols], dtype=float)
        X = pos.to_numpy(dtype=float)
        tr = np.abs(np.diff(X, axis=0, prepend=np.nan))
        tc = np.nansum(tr * o, axis=1) + np.nansum(np.abs(X) * o * 2 * ro / 12, axis=1)
        em = [i for i, k in enumerate(cols) if k in B.EM_EQ]
        bo = np.nansum(np.abs(np.minimum(X[:, em], 0)) * 0.01 / 12, axis=1) if em else np.zeros(len(X))
        m = np.array([6.0 if p <= P("1992-12") else 2.0 if p <= P("2002-12") else 1.0 for p in pos.index])
        ch = m * np.concatenate([[np.nan], tc[:-1]]) + np.concatenate([[np.nan], bo[:-1]])
        hand = bk["gross"].to_numpy() - ch
        net, charge = RP2.net_with(bk, form)
        ok = np.allclose(net.to_numpy(), hand, atol=1e-14, rtol=0, equal_nan=True)
        n, v = RP2.cost_rows(charge, net, "1975-01", "1992-12")
        w = (pos.index >= P("1975-01")) & (pos.index <= P("1992-12")) & net.notna().to_numpy()
        check("R13 form (%s) net by hand (numpy over markets; multiplier by charge month; borrow x 1) and its mean cost "
              "1975-92 (%%/yr)" % form, ok and n == int(w.sum()) and abs(v - np.nanmean(ch[w]) * 1200) < 1e-10,
              (ok, n, v))
    base = RP2.window_stats(bk_s["net"], bk_h["net"], bk_h["net"] * 0 + 0.01, E_MOCK)
    check("R13 form (c) net >= form (b) net in every month before 2003 (x 1 vs x 6 / x 2) and equal after",
          bool((RP2.net_with(bk_s, "c")[0] - RP2.net_with(bk_s, "b")[0]).loc[:P("2002-12")].dropna().ge(-1e-15).all())
          and float((RP2.net_with(bk_s, "c")[0] - RP2.net_with(bk_s, "b")[0]).loc[P("2003-01"):].abs().max()) < 1e-15
          and base["d_n"] > 60)


def _r09_units(check, tmp):
    # synthetic base change: FR = latest x 3 before 1988-01, latest from then on
    g = pd.period_range("1947-01", "2026-09", freq="M")
    lt = pd.Series(np.exp(np.cumsum(np.full(len(g), 0.003))), index=g)
    fr = (lt * np.where(g < P("1988-01"), 3.0, 1.0)).loc[P("1972-07"):]
    f = RP2.cpi_forms(fr, lt)
    yl = 100 * (lt / lt.shift(12) - 1)
    check("R09 card-inputs rule on a synthetic base change: one break 1988-01; as registered the 12 windows that hold it "
          "are ~ -65%%; the rule takes the latest-vintage yoy there (12 months) and where no first-release yoy exists "
          "(1948-01..1973-06, 306 months); elsewhere first release",
          f["breaks"] == [P("1988-01")] and f["n_break_window"] == 12 and f["n_no_fr"] == 306 and
          f["registered"][P("1988-06")] < -60 and abs(f["card_rule"][P("1988-06")] - yl[P("1988-06")]) < 1e-12 and
          abs(f["card_rule"][P("1995-03")] - f["registered"][P("1995-03")]) < 1e-12 and
          abs(f["card_rule"][P("1960-03")] - yl[P("1960-03")]) < 1e-12 and np.isnan(f["registered"][P("1960-03")]),
          (f["breaks"], f["n_break_window"], f["n_no_fr"]))
    d = os.path.join(tmp, "cpi")
    os.makedirs(d)
    for n in RP2.CPI_FILES:
        open(os.path.join(d, n), "wb").write(git_bytes("research/" + n))
    cdir, why = RP2.find_cpi([None, os.path.join(tmp, "nowhere"), d])
    fr_r, lt_r = RP2.read_level(os.path.join(d, "CPIAUCSL_FR.csv")), RP2.read_level(os.path.join(d, "CPIAUCSL.csv"))
    fr_ = RP2.cpi_forms(fr_r, lt_r)
    check("R09 real files (macro-data 264d0a2, sha256 pinned): found; the only first-release break is the 1988-01 base "
          "change (1967 = 100 -> 1982-84 = 100); as registered 1988-06 yoy < -50%%; with the card-inputs rule 0..10%%",
          cdir == d and why is None and fr_["breaks"] == [P("1988-01")] and fr_["registered"][P("1988-06")] < -50 and
          0 < fr_["card_rule"][P("1988-06")] < 10 and fr_["n_break_window"] == 12 and
          str(fr_r.index.min()) == "1972-07", (cdir, why, fr_["breaks"]))
    bad = os.path.join(tmp, "cpi_bad")
    shutil.copytree(d, bad)
    open(os.path.join(bad, "CPIAUCSL.csv"), "ab").write(b"\n")
    c2, w2 = RP2.find_cpi([bad])
    c3, w3 = RP2.find_cpi([os.path.join(tmp, "nowhere")])
    check("R09 find_cpi: a changed file is refused (reason names it); none found -> reason", c2 is None and
          "CPIAUCSL.csv differs" in w2 and c3 is None and "not found" in w3, (w2, w3))
    return d, fr_


def _r10_units(check, synth, wd, roots):
    ser, lid = RP2.lseg_series(wd, {r: roots[r] for r in synth})
    rid = RP2.rule_identity(roots)
    ok = True
    det = {}
    for root, (px, ex, truth) in synth.items():
        r, cnt = RP2.c1_returns(ser[root]["px"], ser[root]["ex"], root, rid, "1975-01", "2010-12")
        j = pd.concat([r.rename("r"), truth.rename("t")], axis=1)
        det[root] = (cnt, float((j["r"] - j["t"]).abs().max()), len(r))
        ok = ok and len(r) == len(truth) and float((j["r"] - j["t"]).abs().max()) < 1e-12
    check("R10 c1 returns rolled on the contract identity = the synthetic truth (HG by TR.ExpiryDate with two months "
          "falling back to the exchange rules where c1's expiry is missing; PL by the rules alone); read through "
          "lsegdata.Panel (lock-checked, as-of 2010-12-31)",
          ok and det["HG"][0]["rule"] == 2 and det["HG"][0]["observed"] == 430 and det["PL"][0]["rule"] == 432 and
          det["PL"][0]["observed"] == 0 and lid == BC.lseg_lock_of(wd)[0], det)
    # a c1 path that skips a contract: unmatched; a missing c2 price at a roll: no price
    px, ex, truth = synth["HG"]
    s1 = pd.Series(px[1])
    s2 = pd.Series(px[2])
    e1, e2 = pd.Series(ex[1]), pd.Series(ex[2])
    rolls = [p for p in truth.index if e1.get(p) is not None and e1.get(p) == e2.get(p - 1)]
    s2b = s2.copy()
    s2b[rolls[0] - 1] = np.nan
    e1b = e1.copy()
    e1b[rolls[1]] = 20991231.0
    r, cnt = RP2.c1_returns({1: s1, 2: s2b}, {1: e1b, 2: e2}, "HG", rid, "1975-01", "2010-12")
    check("R10 identity counts: a missing c2 price at a roll -> 'no price'; an expiry that matches neither c1 nor c2 "
          "of the month before -> 'no contract match' (and the next month too)", cnt["no price"] == 1 and
          cnt["unmatched"] == 2 and len(r) == len(truth) - 3, cnt)
    rng = np.random.default_rng(5)
    idx = pd.period_range("1980-01", "2010-12", freq="M")
    a = pd.Series(rng.normal(0, 0.05, len(idx)), index=idx)
    b = a + rng.normal(0, 0.002, len(idx))
    s = RP2.r10_stats(a, b)
    s2_ = RP2.r10_stats(a, pd.Series(rng.normal(0, 0.05, len(idx)), index=idx))
    s3_ = RP2.r10_stats(a.iloc[:50], b.iloc[:50])
    check("R10 statistics by hand: correlation, mean absolute difference in points per month, 'doubtful' when "
          "correlation < 0.9 or difference > 1.0 point (only with >= 60 months)",
          s["n"] == len(idx) and abs(s["corr"] - a.corr(b)) < 1e-12 and abs(s["mad"] - (a - b).abs().mean() * 100) <
          1e-12 and not s["doubtful"] and s2_["doubtful"] and s3_["n"] == 50 and not s3_["doubtful"], (s, s2_))


def _run(check, tmp):
    blk = SE.report_block(REPORT)
    work = os.path.join(tmp, "work")
    write_marker(work, blk)
    tok = RP.RepairsUnlock(HS.FREEZE, work, lambda z: None)
    roots = LD.roots_config()
    cal = LR.RuleCalendar(roots, "base")
    synth = {"HG": synth_root("HG", 31, cal, drop_exp=("1990-06",)), "PL": synth_root("PL", 32, cal)}
    synth["PL"] = (synth["PL"][0], {1: {}, 2: {}}, synth["PL"][2])          # no TR.ExpiryDate for platinum
    lid = mock_lseg(work, synth)

    M, ext = ext_mock(synth["HG"][2])
    a1 = HS.a1_mock(M)
    Ds, gs = HS.free_sealed(M)
    Rs, Ds, Ss, gs = SL.cut_inputs(SL.resolve(SL.DESIGN), a1["R"], Ds, a1["S"], gs)
    days = EX.nyse_days(gspc=gs)
    J = CF.A1_INCUMBENT
    lk = []
    for t_ in (None, SE.SiteUnlock.__new__(SE.SiteUnlock)):
        try:
            RP2.build_variant(M, a1, t_)
            lk.append(False)
        except RP.RepairsLocked:
            lk.append(True)
    check("repairs2 data paths refuse without the RepairsUnlock token (None, a SiteUnlock)", all(lk), lk)
    h = HO.build(M, a1, tok)
    bk_s = DG.book_k1(Rs, Ds, Ss, days, J)
    bk_h = RP.run_open(h, J, tok)
    vR, vD, vS = RP2.sealed_inputs(h)
    bk_v = DG.book_k1(vR, vD, vS, days, J)
    okv = HO.same(bk_v["net"], bk_s["net"], HO.DESIGN_END)
    check("variant path on the mock: the sealed run on the holdout panel cut at 2010-12-31 = the sealed book (net, "
          "<= 2010-12)", okv[0] and okv[1] > 400, okv)
    _r13(check, bk_s, bk_h)

    # ---- R18
    Pm, DLm = M["P"], M["DL"]
    y0 = Pm.Y
    plan, fills = RP2.fill_plan(Pm, DLm, E_MOCK)
    byk = {r["symbol"]: r for r in plan}
    hg, gc, cp = byk["HG=F"], byk["GC=F"], byk["CPER"]
    check("R18 fill plan: HG=F match rate 1.0 over every month with both -> FILL of its two interior gaps (design 1, "
          "holdout 1); GC=F 3%% off -> rate 0, UNFILLED; CPER no daily file; months before the first bar are not gaps",
          hg["fill"] and hg["rate"] == 1.0 and hg["fillable"] == [P(x) for x in GAPS_HG] and
          hg["by_win"] == {"design": 1, "holdout": 1, "later": 0} and not gc["fill"] and gc["rate"] == 0.0 and
          gc["interior"] == [P(GAP_GC)] and not cp["daily"] and not cp["fill"] and list(fills) == ["HG=F"] and
          [x["symbol"] for x in plan] == ["GC=F", "CPER", "HG=F"] and
          abs(float(fills["HG=F"][P(GAPS_HG[0])]) - float(ext["lv_hg"][P(GAPS_HG[0])])) < 1e-12, (hg, gc["rate"]))
    with RP2.patched(M, fills=fills):
        inside = Pm.Y("HG=F")
        inside_gc = Pm.Y("GC=F")
    check("R18 loader swap: inside, Y('HG=F') holds the daily last close in the gap months (other months and other "
          "symbols unchanged); restored on exit", Pm.Y is y0 and
          abs(inside[P(GAPS_HG[1])] - ext["lv_hg"][P(GAPS_HG[1])]) < 1e-12 and
          inside.drop([P(x) for x in GAPS_HG]).equals(ext["y_hg"].drop([P(x) for x in GAPS_HG])) and
          inside_gc.equals(Pm.Y("GC=F")))
    h18 = RP2.build_variant(M, a1, tok, fills=fills)
    chg, sig = RP2.panel_changes(h, h18)
    lv = ext["lv_hg"]
    want = {P(x): lv[P(x)] / lv[P(x) - 1] - 1 for x in GAPS_HG}
    want.update({P(x) + 1: lv[P(x) + 1] / lv[P(x)] - 1 for x in GAPS_HG})
    got_ok = all(abs(h18["R"].at[p, "cm_copper"] - v) < 1e-12 for p, v in want.items())
    f0 = h["R"]["cm_copper"].first_valid_index()
    check("R18 filled holdout panel: only cm_copper changes, in the 4 return months around the 2 gaps, to the level "
          "ratios; months gained design 2, holdout 2; interior missing (v1 counting) design 2 -> 0, holdout 2 -> 0; the "
          "returns change the signals computed from them", chg == {"cm_copper": 4} and got_ok and
          RP2.gained(h["R"], h18["R"], "cm_copper", E_MOCK) == {"design": 2, "holdout": 2} and
          RP2.still_missing(h["R"], "cm_copper", f0, E_MOCK) == (2, 2) and
          RP2.still_missing(h18["R"], "cm_copper", f0, E_MOCK) == (0, 0) and len(sig) > 0, (chg, sig))

    # ---- R09
    cdir, fr_ = _r09_units(check, tmp)
    Gm = M["G"]
    c0 = Gm.cpi_yoy
    with RP2.patched(M, cpi=fr_["card_rule"]):
        us, de, ez = Gm.cpi_yoy("US"), Gm.cpi_yoy("DE"), Gm.cpi_yoy("EZ")
    check("R09 CPI swap: inside, cpi_yoy('US') = the first-release form on the engine's grid; Germany and the euro area "
          "(FX_MACRO) unchanged; restored on exit", Gm.cpi_yoy is c0 and
          us.equals(fr_["card_rule"].reindex(us.index)) and abs(us[P("1990-05")] - fr_["card_rule"][P("1990-05")]) < 1e-12
          and
          (de == 2.0).all() and (ez == 2.0).all() and len(us) == len(de))
    h9 = RP2.build_variant(M, a1, tok, cpi=fr_["card_rule"])
    chg9, sig9 = RP2.panel_changes(h, h9)
    check("R09 holdout panel with the swap: returns unchanged, the value signal changes (mock: currencies read US CPI)",
          chg9 == {} and sig9 == ["V"], (chg9, sig9))

    # ---- R10
    _r10_units(check, synth, work, roots)

    # ---- the job's item sections on the mock objects
    job = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_repairs_v2.py")
    src = open(job, encoding="utf-8").read()
    k = src.index('print("--- WEAKNESS-CHECK REPAIRS PART 2')
    head = src[:src.index("# ---- 1. freeze record")]
    import a1_panel as A1
    free = A1.free_inputs(M)
    spx = h["R"]["eq_us_spx"]
    base = RP2.window_stats(bk_s["net"], bk_h["net"], spx, E_MOCK)
    base["E"] = E_MOCK
    facts = {"pods": {"econ": (0.5, 432)}}

    def tail(lib, lock):
        RP2.LSEG_LOCK = lock
        ns = {"__name__": "jobtail"}
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(head, job, "exec"), ns)
        ns.update({"RP": RP, "RP2": RP2, "HO": HO, "DG": DG, "CF": CF, "ST": ST, "pd": pd, "np": np, "J": J,
                   "h": h, "tok": tok, "days": days, "spx": spx, "E": E_MOCK, "base": base, "bk_s": bk_s, "bk_h": bk_h,
                   "free": free, "M": M, "a1": a1, "LIB": lib, "FREE": os.path.join(tmp, "nofree"), "WORK": work,
                   "facts": facts, "T0": 0.0})
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(compile(src[k:], job, "exec"), ns)
        return buf.getvalue().splitlines()
    out = tail(cdir, lid)
    body = [x for x in out[1:] if x != "REPAIRS2 JOB DONE" and not x.startswith("=== END")]
    ids = sorted({x.split(" ")[0] for x in body})
    items = [x for x in out if re.match(r"^(R13|R18|R09|ALL) \| .*design 1975-01\.\.2010-12 Sharpe", x)]
    check("repairs2 job item sections on the mock (window 2011-01..2016-10): no NOT COMPLETED; every line starts with an "
          "item id; all five ids; R13 4 book lines + TABLE + CHECK PASS; R18 3 FILE lines, CHECK PASS, 1 book line; R09 "
          "2 book lines + 2 CHECK PASS + 3 Economic trend lines; R10 lines for cm_copper (not doubtful) and cm_platinum "
          "(doubtful) + SUMMARY; one ALL line; REPAIRS2 JOB DONE",
          not any("NOT COMPLETED" in x for x in out) and ids == ["ALL", "R09", "R10", "R13", "R18"] and
          sum(x.startswith("R13 | ") and "Sharpe" in x for x in out) == 4 and
          any(x.startswith("R13 CHECK") and x.endswith("PASS") for x in out) and
          any(x.startswith("R13 TABLE") for x in out) and sum(x.startswith("R18 FILE") for x in out) == 3 and
          any(x.startswith("R18 CHECK") and x.endswith("PASS") for x in out) and
          sum(x.startswith("R09 CHECK") and x.endswith("PASS") for x in out) == 2 and
          sum(x.startswith("R09 | Economic trend alone") for x in out) == 3 and
          any(x.startswith("R10 | cm_copper (HG) | overlapping months 430") and x.endswith("doubtful: no")
              for x in out) and
          any(x.startswith("R10 | cm_platinum (PL)") and x.endswith("doubtful: yes") for x in out) and
          any(x.startswith("R10 SUMMARY") for x in out) and sum(x.startswith("ALL | ") for x in out) == 1 and
          len(items) == 8 and "REPAIRS2 JOB DONE" in out, [x for x in out if "NOT COMPLETED" in x] or ids)
    ref = [x for x in out if x.startswith("R13 | the A2-final book as run")][0]
    check("repairs2 book lines: registered 1.439 / 0.3734 beside, six criteria with their bars, 'bars met n of 6 "
          "(descriptive, no verdict)', no PASS / FAIL word; the reference line's differences are +0.000 / +0.0000",
          all("(registered 1.439;" in x and "(registered 0.3734;" in x and x.count("(bar ") == 6 and
              "(descriptive, no verdict)" in x and " PASS" not in x and " FAIL" not in x for x in items) and
          "minus the A2-final book as run +0.000" in ref and "minus the A2-final book +0.0000" in ref, items[:1])
    check("repairs2 job: no number with more than 4 decimals; R18 market / CLASS lines and R10 lines print no return "
          "value (R18: counts and dates; R10: correlation 3 decimals, difference 2 decimals)",
          not any(re.search(r"\d\.\d{5,}", x) for x in body) and
          not any(re.search(r"\d\.\d", x) for x in body if x.startswith(("R18 | cm_", "R18 CLASS"))) and
          all(set(len(d) for d in re.findall(r"\d\.(\d+)", x)) <= {1, 2, 3} for x in body if x.startswith("R10 |")),
          [x for x in body if re.search(r"\d\.\d{5,}", x)][:2])
    out2 = tail(os.path.join(tmp, "nolib"), "0" * 64)
    check("repairs2 job NOT COMPLETED paths: no CPI files -> R09 NOT COMPLETED (reason, no frames); LSEG store not "
          "LOCK_LSEG_v5 -> R10 NOT COMPLETED; ALL NOT COMPLETED (R09 not completed); R13 and R18 still print",
          any(x.startswith("R09 | NOT COMPLETED: CPIAUCSL_FR.csv and CPIAUCSL.csv") for x in out2) and
          any(x.startswith("R10 | NOT COMPLETED: the LSEG store is not LOCK_LSEG_v5") for x in out2) and
          any(x == "ALL | NOT COMPLETED: R09 not completed" for x in out2) and
          sum(x.startswith("R13 | ") and "Sharpe" in x for x in out2) == 4 and
          any(x.startswith("R18 | the A2-final book") for x in out2) and "REPAIRS2 JOB DONE" in out2,
          [x for x in out2 if "NOT COMPLETED" in x])

    # ---- the job in a PC layout: pins and STOP paths
    pins = dict(re.findall(r'"([a-z_0-9]+\.(?:py|csv))": "([0-9a-f]{64})"', src))
    lib0 = os.path.join(REPO, "tools", "bbgq", "lib")
    srcf = {n: os.path.join(REPO, "tools", "lseg", n) if n.startswith("lseg") else os.path.join(lib0, n) for n in pins}
    check("repairs2 job: LIB_SHA pins the repo holdout.py, site_export.py, core_v1.py, rebuild_s4.py, repairs.py, "
          "repairs2.py, b1_curve.py, lsegdata.py, lseg_rules.py, lseg_roots.csv; the LSEG pins = LOCK_LSEG_v5's code "
          "and config hashes", sorted(pins) == sorted(["b1_curve.py", "core_v1.py", "holdout.py", "lseg_roots.csv",
                                                       "lsegdata.py", "lseg_rules.py", "rebuild_s4.py", "repairs.py",
                                                       "repairs2.py", "site_export.py"]) and
          all(pins[n] == HO.file_sha(srcf[n]) for n in pins) and
          pins["lsegdata.py"] in open(os.path.join(REPO, "docs", "research", "lseg", "LOCK_LSEG_v5.json")).read() and
          pins["lseg_roots.csv"] in open(os.path.join(REPO, "docs", "research", "lseg", "LOCK_LSEG_v5.json")).read(),
          pins)
    pc = os.path.join(tmp, "pc")
    lib = os.path.join(pc, "lib")
    shutil.copytree(os.path.join(REPO, "gm"), os.path.join(lib, "gm"), ignore=shutil.ignore_patterns("__pycache__",
                                                                                                    "site_data"))
    for fn in os.listdir(lib0):
        if fn.endswith(".py"):
            shutil.copy(os.path.join(lib0, fn), lib)
    for fn in os.listdir(os.path.join(REPO, "tools", "lseg")):
        if fn in ("lsegdata.py", "lseg_rules.py") or (fn.startswith("lseg_") and fn.endswith(".csv")):
            shutil.copy(os.path.join(REPO, "tools", "lseg", fn), lib)
    shutil.copy(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), lib)
    pw = os.path.join(pc, "work")
    os.makedirs(pw)
    os.makedirs(os.path.join(pc, "results"))

    def job_run():
        env = dict(os.environ, BBG_WORK=pw, RESULTS_DIR=os.path.join(pc, "results"))
        env.pop("PYTHONPATH", None)
        r = subprocess.run([sys.executable, job], cwd=pc, capture_output=True, text=True, env=env, timeout=600)
        return r.stdout + r.stderr
    o1 = job_run()
    shutil.copy(HS.FREEZE, lib)
    o2 = job_run()
    write_marker(pw, blk)
    rp = os.path.join(lib, "repairs2.py")
    keep = open(rp, "rb").read()
    open(rp, "ab").write(b"\n# changed\n")
    o3 = job_run()
    open(rp, "wb").write(keep)
    os.remove(os.path.join(lib, "lseg_roots.csv"))
    o4 = job_run()
    shutil.copy(os.path.join(REPO, "tools", "lseg", "lseg_roots.csv"), lib)
    o5 = job_run()
    shutil.copy(REPORT, os.path.join(pc, "results", "gm_holdout_v1.txt"))
    o6 = job_run()
    outs = (o1, o2, o3, o4, o5, o6)
    check("repairs2 job STOPs: no freeze record; no marker; a changed repairs2.py (its pin); lseg_roots.csv missing; no "
          "holdout report; with all, the pins and the report pass and it stops at the A2 report; no unlock, no item line",
          "STOP: lib\\%s not found" % HO.FREEZE_NAME in o1 and "STOP: the holdout has not been run" in o2 and
          "FAIL lib repairs2.py" in o3 and "STOP: lib file differs" in o3 and "FAIL lib lseg_roots.csv" in o4 and
          "does not hold the registered holdout report lines" in o5 and "PASS lib repairs2.py" in o6 and
          "PASS lib lsegdata.py" in o6 and "PASS holdout report" in o6 and
          "STOP: the gm_a2_v1 report is not usable" in o6 and
          not any(("REPAIRS UNLOCK" in o) or re.search(r"^(R13|R18|R09|R10|ALL) ", o, re.M) for o in outs),
          [o[-300:] for o in outs])
    pyc = [os.path.join(dp, fn) for dp, _d, fs in os.walk(lib) for fn in fs if fn.endswith(".pyc")]
    check("repairs2 job: no .pyc written in lib; the marker in the PC work dir is unchanged by the job",
          not pyc and SE.read_marker(HO.marker_path(pw))[1] == blk, pyc[:3])


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | %s" % (detail,)))
        if not cond:
            fails.append(name)
    run(check)
    print("GM REPAIRS2 SMOKE %s" % ("OK" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
