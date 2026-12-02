"""Smoke test of the weakness-check repairs job (tools/bbgq/lib/repairs.py, job tools/bbgq/jobs/gm_repairs_v1.py;
gm/CHANGES.md "Weakness-check repairs, PC job gm_repairs_v1", registered 2026-12-02) on MOCK panels and SYNTHETIC data
only: the mock loader set of tests/holdout_smoke.py (invented returns to 2016-12), invented raw files for R18. The marker
body in the temporary work dir is the real, already-public holdout report block (tools/bbgq/results/gm_holdout_v1.txt).
Nothing here reads a real market value.

Checks:
  unlock        RepairsUnlock needs the registered freeze record AND the marker with the registered report lines; no
                marker, a changed marker, a changed freeze record refuse; it never writes a marker; holdout.Unlock still
                refuses; repairs paths refuse without the token (also with a SiteUnlock)
  formats       the S3 / S4 / S4 REPORTED / A2 challenger / CRITERION lines re-formed from the committed reports' own
                numbers equal the committed lines (the reproduction gates compare like with like)
  R05           core_books on the mock: s3_detail = gm.stats.tail_test, margins, breaches, deciding months by hand;
                garch_t = tools/power/power_3_3.garch_t; s3_synth fail flags = gm.stats.tail_test per replication
  R33           s4_abs differences and common-month Sharpes by hand
  R18           missing ranges, Yahoo day >= 20 rule, stamps text, 'file absent', EIA daily form, around()
  R27           r27_variants groups; drop_markets removes the columns, the book holds none of them, other columns'
                positions exist; the unsealed book runs on the dropped panel
  R17           decompose on the mock (sealed and holdout runs): positions and family split = the engine's, terms add to
                net, Sharpe contributions add to the book's Sharpe; scaler by era; corr(s(t), r(t+1)) by hand
  job           STOP paths in a PC layout (no freeze record, a changed one, no marker, a changed repairs.py, no holdout
                report, no A2 report); LIB_SHA pins the repo files; no .pyc; no item line printed
python3 tests/gm_repairs_smoke.py      (also run from tests/run_tests.py)
"""
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

import numpy as np
import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [REPO, os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "lseg"),
                os.path.join(REPO, "tools", "power"), HERE]

import core_v1 as CV  # noqa: E402
import diag_a2 as DG  # noqa: E402
import holdout as HO  # noqa: E402
import holdout_smoke as HS  # noqa: E402
import repairs as RP  # noqa: E402
import site_export as SE  # noqa: E402
from gm import config as CF  # noqa: E402
from gm import execution as EX  # noqa: E402
from gm import seal as SL  # noqa: E402
from gm import stats as ST  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
RESULTS = os.path.join(REPO, "tools", "bbgq", "results")
REPORT = os.path.join(RESULTS, "gm_holdout_v1.txt")
NUM = r"(-?\d+(?:\.\d+)?)"


def write_marker(work, body, sha=None):
    os.makedirs(work, exist_ok=True)
    with open(HO.marker_path(work), "w", encoding="utf-8") as f:
        f.write("holdout run (one time) | job gm_holdout_v1 | %s | freeze sha256 %s | report lines sha256 %s | lines %d "
                "| written test\n" % (HO.VERSION, HO.FREEZE_SHA, sha or HO.lines_sha(body), len(body)))
        for x in body:
            f.write(x + "\n")


def run(check):
    tmp = tempfile.mkdtemp(prefix="gm_repairs_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _formats(check):
    """Re-form the committed lines from their own numbers with the repairs formatters."""
    core = os.path.join(RESULTS, "gm_core_v1.txt")
    s3 = RP.report_lines(core, "S3 | ")
    got = []
    for x in s3:
        m = re.match(r"S3 \| (\w+) \| .*n (\d+) \| max fall ([+-]\d+\.\d) pts, worst month ([+-]\d+\.\d) pts \| max drawdown "
                     r"without (-?\d+\.\d)%, with (-?\d+\.\d)% \| (PASS|FAIL)$", x)
        p, n, mdd, mwm, ddi, ddc, v = m.groups()
        tl = {"n": int(n), "dd_inc": float(ddi) / 100, "dd_cha": float(ddc) / 100, "pass": v == "PASS",
              "wm_inc": -0.05, "wm_cha": -0.05 + float(mwm) / 100}
        got.append(RP.s3_line(p, tl))
    check("formats: the three committed S3 lines re-formed from their own numbers by repairs.s3_line are identical",
          len(s3) == 3 and got == s3, [a for a, b in zip(got, s3) if a != b][:1])
    s4 = RP.report_lines(core, "S4 | ") + RP.report_lines(core, "S4 REPORTED | ")
    got = []
    for x in s4:
        nums = re.findall(r"(-?\d+\.\d+) \((\d+)\)", x)
        (es, ne), (em, _), (rs, nr), (rm, _), (cc, nc) = nums
        rel = re.search(r"relative difference Sharpe (\d+\.\d+), mean (\d+\.\d+)", x).groups()
        common = int(re.search(r"common months (\d+)", x).group(1))
        s = {"eng_sr": float(es), "n_eng": int(ne), "eng_mean": float(em) / 100, "rb_sr": float(rs), "n_rb": int(nr),
             "rb_mean": float(rm) / 100, "rel_sr": float(rel[0]), "rel_mean": float(rel[1]), "n_common": common,
             "corr": float(cc), "pass": x.endswith("| PASS")}
        if x.startswith("S4 REPORTED"):
            got.append(RP.s4_reported_line(x.split(" | ")[1], s))
        else:
            m = re.match(r"S4 \| (\w+) \(rebuild key (\w+), ([^)]+)\)", x)
            got.append(RP.s4_line(m.group(1), s, m.group(2), m.group(3)))
    check("formats: the five committed S4 / S4 REPORTED lines re-formed by repairs.s4_line / s4_reported_line are "
          "identical", len(s4) == 5 and got == s4, [a for a, b in zip(got, s4) if a != b][:1])
    a2 = RP.report_lines(os.path.join(RESULTS, "gm_a2_v1.txt"), "BOOK | challenger | k1 | costs x1 | ")
    pat = r"BOOK \| challenger \| k1 \| costs x1 \| [0-9-]+ \| \d+ \| -?\d+\.\d{3} \| -?\d+\.\d{2} \| \d+\.\d{2} \| " \
          r"-?\d+\.\d \| -?\d+\.\d{2} \| -?\d+\.\d{2}$"
    x = pd.Series(np.random.default_rng(3).normal(0.01, 0.03, 432), index=pd.period_range("1975-01", "2010-12",
                                                                                           freq="M"))
    cl = RP.challenger_lines(x)
    check("formats: repairs.challenger_lines has the committed A2 challenger lines' shape (3 eras, same decimals)",
          len(a2) == 3 and all(re.match(pat, y) for y in a2) and all(re.match(pat, y) for y in cl) and
          [y.split(" | ")[4] for y in cl] == [y.split(" | ")[4] for y in a2], (a2, cl))
    blk = SE.report_block(REPORT)
    cr = [y for y in blk if y.startswith("CRITERION ")]
    # a series whose criteria are known: the format path of criterion_lines = holdout.report's CRITERION lines
    idx = pd.period_range("2011-01", "2026-09", freq="M")
    rng = np.random.default_rng(4)
    net = pd.Series(rng.normal(0.003, 0.02, len(idx)), index=idx)
    spx = pd.Series(rng.normal(0.005, 0.04, len(idx)), index=idx)
    mine = RP.criterion_lines(net, spx, P("2026-09"))
    c = HO.criteria(net, spx)
    ref = ["CRITERION %s | %s | %s | bar %s | %s" % (k, lab, HO.fmt_crit(k, c["value"][k], precise=True), bar,
                                                      "PASS" if c["pass"][k] else "FAIL") for k, lab, bar in HO.CRIT]
    check("formats: criterion_lines = holdout's CRITERION form (6 lines; same labels and bars as the committed lines)",
          mine == ref and [y.split(" | ")[:2] for y in mine] == [y.split(" | ")[:2] for y in cr] and
          [y.split(" | ")[3] for y in mine] == [y.split(" | ")[3] for y in cr], (mine, cr))


def _r18(check, tmp):
    rd = os.path.join(tmp, "research")
    os.makedirs(rd)
    open(os.path.join(rd, "Y_HG_F.csv"), "w").write("date,value\n2000-08-01,1\n2000-09-01,2\n2000-10-30,3\n"
                                                     "2000-12-01,4\nbad,5\n2001-01-01,x\n")
    open(os.path.join(rd, "S_hg_f.csv"), "w").write("Date,Close\n2000-09-29,1\n2000-11-30,2\n")
    Pm = types.SimpleNamespace(RD=rd, RAW=os.path.join(tmp, "raw"),
                               COMMOD={"cm_copper": ("CPER", "HG=F", "hg.f", "Copper"),
                                       "cm_wti": ("USO", "CL=F", "cl.f", "x")},
                               EIA_ROOT={"cm_wti": "cl"})
    src = RP.commodity_sources(Pm, "cm_copper")
    ms = list(pd.period_range("2000-09", "2000-12", freq="M"))
    txt = {lab: RP.stamps(p, k, ms) for lab, p, k in src}
    check("R18 stamps: Yahoo day >= 20 belongs to the next month (2000-10-30 -> 2000-11), non-numeric rows dropped, "
          "stooq by date, absent ETF file", [s[0] for s in src] == ["Y_CPER.csv", "Y_HG_F.csv", "S_hg_f.csv"] and
          txt["Y_HG_F.csv"] == "2000-09: 2000-09-01; 2000-10: none; 2000-11: 2000-10-30; 2000-12: 2000-12-01" and
          txt["S_hg_f.csv"] == "2000-09: 2000-09-29; 2000-10: none; 2000-11: 2000-11-30; 2000-12: none" and
          txt["Y_CPER.csv"] == "file absent", txt)
    srcw = RP.commodity_sources(Pm, "cm_wti")
    check("R18 sources: energy reads EIA contracts 1 and 2 first; a non-COMMOD market has no raw bar file",
          [s[0] for s in srcw][:2] == ["eia_cl1.xls", "eia_cl2.xls"] and srcw[0][2] == "eia" and
          RP.commodity_sources(Pm, "cm_aqr_ew")[0][1] is None and RP.stamps(None, None, ms) == "no raw bar file")
    # EIA daily form on an invented workbook (openpyxl): last day and row count per month
    try:
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Data 1"
        ws.append(["Back to Contents"])
        ws.append(["Sourcekey", "x"])
        ws.append(["Date", "Price"])
        for d, v in (("2000-09-05", 1.0), ("2000-09-28", 2.0), ("2000-11-02", 3.0), ("2000-11-03", None)):
            ws.append([pd.Timestamp(d).to_pydatetime(), v])
        p = os.path.join(rd, "eia_cl1.xls")
        wb.save(p)
        e = RP.stamps(p, "eia", ms[:3])
        check("R18 stamps: EIA daily file -> last day and row count per month (empty value rows dropped)",
              e == "2000-09: last 2000-09-28 (2 rows); 2000-10: none; 2000-11: last 2000-11-02 (1 rows)", e)
    except ImportError:
        check("R18 stamps EIA (openpyxl missing: skipped)", True)
    x = pd.Series(1.0, index=pd.period_range("1995-01", "2016-12", freq="M"))
    x[x.index < P("2000-03")] = np.nan
    for m in ("2000-10", "2000-11", "2004-02", "2010-12", "2012-05", "2012-06", "2012-07", "2016-11", "2016-12"):
        x[P(m)] = np.nan
    f, md, mt = RP.missing_design(x, later_value=True)
    y = pd.Series(1.0, index=pd.period_range("1995-01", "2010-12", freq="M"))
    y[y.index > P("2000-12")] = np.nan
    y[P("1998-05")] = np.nan
    fy, iy, ty = RP.missing_design(y)
    check("R18 trailing run (CHECK_REPAIRS_V1 item 2): a market ending by rule in 2000-12 has 1 interior gap and a "
          "trailing run 2001-01..2010-12 counted apart", fy == P("1995-01") and iy == [P("1998-05")] and len(ty) == 120
          and ty[0] == P("2001-01") and ty[-1] == P("2010-12"), (iy, len(ty)))
    lv, mh = RP.missing_window(x, f, "2011-01", "2016-12")
    rd_ = RP.ranges(md)
    ms2, cut = RP.around(P("2001-01"), P("2001-12"))
    check("R18 missing months: interior ranges from the first value to 2010-12 (a missing 2010-12 counts); holdout "
          "months up to the last value in the window (trailing gap not counted); around() caps long ranges",
          f == P("2000-03") and RP.fmt_ranges(rd_) == "2000-10..2000-11, 2004-02, 2010-12" and
          [n for _a, _b, n in rd_] == [2, 1, 1] and lv == P("2016-10") and
          RP.fmt_ranges(RP.ranges(mh)) == "2012-05..2012-07" and cut and len(ms2) == 6 and ms2[0] == P("2000-12") and
          ms2[-1] == P("2001-12") and RP.fmt_ranges([]) == "none", (f, rd_, lv, mh))


def _run(check, tmp):
    blk = SE.report_block(REPORT)
    work = os.path.join(tmp, "work")
    os.makedirs(work)
    log = []
    res = []
    for kind in ("none", "body", "head"):
        if kind == "body":
            write_marker(work, blk[:-1] + [blk[-1] + " "])
        if kind == "head":
            write_marker(work, blk, sha="0" * 64)
        try:
            RP.RepairsUnlock(HS.FREEZE, work, log.append)
            res.append(False)
        except (SE.MarkerMissing, SE.MarkerMismatch) as e:
            res.append(type(e).__name__)
    write_marker(work, blk)
    before = open(HO.marker_path(work), "rb").read()
    badf = os.path.join(tmp, "freeze_changed.json")
    open(badf, "wb").write(open(HS.FREEZE, "rb").read() + b" ")
    try:
        RP.RepairsUnlock(badf, work, log.append)
        r2 = False
    except HO.FreezeMismatch:
        r2 = True
    check("repairs unlock refuses: no marker (MarkerMissing), changed body / header (MarkerMismatch), changed freeze "
          "record; nothing logged", res == ["MarkerMissing", "MarkerMismatch", "MarkerMismatch"] and r2 and not log,
          (res, r2, log))
    msgs = []
    tok = RP.RepairsUnlock(HS.FREEZE, work, msgs.append)
    try:
        tok.mark(["x"])
        wm = False
    except RP.RepairsLocked:
        wm = True
    try:
        HO.Unlock(HS.FREEZE, work, lambda z: None)
        hl = False
    except HO.MarkerExists:
        hl = True
    stok = SE.SiteUnlock(HS.FREEZE, work, lambda z: None)
    lk = []
    for t_ in (None, stok, type("F", (), {"freeze_sha": HO.FREEZE_SHA})()):
        try:
            RP.run_open({}, CF.A1_INCUMBENT, t_)
            lk.append(False)
        except RP.RepairsLocked:
            lk.append(True)
    check("repairs unlock: one REPAIRS UNLOCK line; never writes a marker; holdout.Unlock still refuses; marker file "
          "unchanged; run_open refuses without the token (None, a SiteUnlock, an object with the sha)",
          len(msgs) == 1 and msgs[0].startswith("REPAIRS UNLOCK | %s" % RP.VERSION) and wm and hl and all(lk) and
          isinstance(tok, HO.Unlock) and open(HO.marker_path(work), "rb").read() == before, (msgs, wm, hl, lk))

    _formats(check)

    # ---- the mock panels
    M = HS.mock_M()
    a1 = HS.a1_mock(M)
    Ds, gs = HS.free_sealed(M)
    Rs, Ds, Ss, gs = SL.cut_inputs(SL.resolve(SL.DESIGN), a1["R"], Ds, a1["S"], gs)
    days = EX.nyse_days(gspc=gs)
    J = CF.A1_INCUMBENT

    # ---- R05 on the mock
    cb = RP.core_books(Rs, Ds, Ss, days, J)
    Mk = CV.masks()
    w3 = CV.run_parts(Rs, Ds, Ss, days, J, {p: Mk[p] for p in CV.CORE})["net"]
    tl = RP.s3_detail(cb["with3"], cb["without3"]["trend"])
    ref = ST.tail_test(CV._cut(cb["without3"]["trend"]), CV._cut(cb["with3"]))
    j = pd.concat([CV._cut(cb["without3"]["trend"]).rename("wo"), CV._cut(cb["with3"]).rename("w")], axis=1).dropna()
    c = (1 + j["w"]).cumprod()
    tr = (c / c.cummax() - 1).idxmin()
    check("R05 mock: core_books with3 = core_v1.run_parts of the three parts; s3_detail = gm.stats.tail_test; margins; "
          "breach flags; worst months and max-fall trough by hand; s3_line = core_v1's S3 form",
          ST.cut(w3, "1975-01", "2010-12").equals(ST.cut(cb["with3"], "1975-01", "2010-12")) and
          all(abs(tl[k] - ref[k]) < 1e-15 for k in ("dd_inc", "dd_cha", "wm_inc", "wm_cha")) and tl["n"] == ref["n"] and
          tl["pass"] == ref["pass"] and abs(tl["m_dd"] - (ref["dd_cha"] - ref["dd_inc"]) * 100) < 1e-12 and
          tl["breach_dd"] == (ref["dd_cha"] < ref["dd_inc"] - 0.02) and
          tl["breach_wm"] == (ref["wm_cha"] < ref["wm_inc"] - 0.01) and tl["pass"] == (not (tl["breach_dd"] or
                                                                                          tl["breach_wm"])) and
          tl["wm_month_with"] == j["w"].idxmin() and tl["wm_month_without"] == j["wo"].idxmin() and
          tl["dd_with"][1] == tr and tl["dd_with"][0] <= tr and
          RP.s3_line("trend", tl).startswith("S3 | trend | Core book with vs without the part (both as run), n %d | "
                                             "%s" % (tl["n"], CV.margins(tl))), (tl, ref))
    w2 = CV.run_parts(Rs, Ds, Ss, days, J, {"trend": Mk["trend"], "carry": Mk["carry"]})["net"]
    ca = CV.alone(Rs, Ds, Ss, days, J, Mk["carry"])["net"]
    check("R05 mock: Value-out books: with2 = trend + carry equal-risk book; without trend = carry alone (= core_v1.alone"
          " of carry)", ST.cut(w2, "1975-01", "2010-12").equals(ST.cut(cb["with2"], "1975-01", "2010-12")) and
          np.allclose(ST.cut(ca, "1975-01", "2010-12").values, ST.cut(cb["without2"]["trend"], "1975-01",
                                                                          "2010-12").values, atol=1e-15, rtol=0))
    import power_3_3 as PW
    g1 = RP.garch_t(np.random.default_rng(11), (4, 3), 50, ar=0.1)
    g2 = PW.garch_t(np.random.default_rng(11), (4, 3), 50, ar=0.1)
    w, wo = RP.synth_books(1.19, (0.75, 0.01), T=432, reps=30, cell_id=0)
    f = RP.s3_synth(1.19, (0.75, 0.01), T=432, reps=30, cell_id=0)
    flags = [not ST.tail_test(pd.Series(wo[i]), pd.Series(w[i]))["pass"] for i in range(30)]
    check("R05 synthetic: garch_t = tools/power/power_3_3.garch_t (same draws); GEN = power_3_3.GEN; books at 10%% vol; "
          "fail share = share of replications failing gm.stats.tail_test (%.3f)" % f[0],
          np.array_equal(g1, g2) and RP.GEN == PW.GEN and abs(w.std(axis=1, ddof=1).mean() - RP.MV) < 1e-12 and
          abs(f[0] - np.mean(flags)) < 1e-12 and f == RP.s3_synth(1.19, (0.75, 0.01), T=432, reps=30, cell_id=0),
          (f, np.mean(flags)))
    rows = RP.synth_rows(reps=20, T=120)
    check("R05 synthetic cells: five registered cells, each in 3-part and 2-part form (last other removed)",
          len(rows) == 5 and rows[0]["others3"] == (0.75, 0.01) and rows[0]["others2"] == (0.75,) and
          rows[1]["tested"] == 0.75 and all(0 <= r["f3"][0] <= 1 and 0 <= r["f2"][0] <= 1 for r in rows))

    # ---- R33
    idx = pd.period_range("1975-01", "2010-12", freq="M")
    rng = np.random.default_rng(8)
    eng = pd.Series(rng.normal(0.005, 0.03, len(idx)), index=idx)
    rb = (eng + rng.normal(0, 0.003, len(idx))).copy()
    rb.iloc[:10] = np.nan
    s = RP.s4_abs(eng, rb)
    jj = pd.concat([eng, rb], axis=1).dropna()
    check("R33: s4_abs differences (rebuild minus engine) and common-month Sharpes by hand",
          abs(s["d_sr"] - (ST.sharpe(rb.dropna()) - ST.sharpe(eng))) < 1e-12 and
          abs(s["d_mean"] - (rb.dropna().mean() - eng.mean()) * 1200) < 1e-9 and s["n_common"] == 422 and
          abs(s["c_eng_sr"] - ST.sharpe(jj.iloc[:, 0])) < 1e-12 and abs(s["c_rb_sr"] - ST.sharpe(jj.iloc[:, 1])) < 1e-12)

    _r18(check, tmp)

    # ---- R27 and R17 on the unsealed mock panel
    h = HO.build(M, a1, tok)
    v = RP.r27_variants(list(h["R"].columns))
    named = [m for _g, _l, ms in RP.R27_GROUPS for m in ms]
    check("R27 groups: 21 named markets in six groups, no repeat; variants ALL NAMED, + COMMODITIES, then each group "
          "(only markets present in the panel)", len(named) == 21 and len(set(named)) == 21 and
          [x[0] for x in v][:2] == ["ALL NAMED", "ALL NAMED + COMMODITIES"] and len(v) == 8 and
          set(v[0][1]) == set(named) & set(h["R"].columns) and
          set(v[1][1]) == set(v[0][1]) | {c for c in h["R"].columns if c.startswith("cm_")}, v[:2])
    g, rm = RP.drop_markets(h, v[1][1])
    bk_g = RP.run_open(g, J, tok)
    bk_h = RP.run_open(h, J, tok)
    held = [c for c in bk_g["pos"].columns if bk_g["pos"][c].fillna(0).ne(0).any()]
    check("R27 drop_markets: the columns leave R and the daily panel (h unchanged); the re-run holds none of them and "
          "still holds others; net exists after 2010", set(rm) <= set(h["R"].columns) and
          not set(rm) & set(g["R"].columns) and not set(rm) & set(g["D"].columns) and len(held) > 0 and
          not set(held) & set(rm) and bk_g["net"].loc[P("2011-01"):P("2016-10")].notna().all() and
          set(rm) <= set(h["R"].columns), (rm, held))
    bk_s = DG.book_k1(Rs, Ds, Ss, days, J)
    for lab, R_, D_, S_, bk in (("sealed", Rs, Ds, Ss, bk_s), ("holdout", h["R"], h["D"], h["S"], bk_h)):
        dc = RP.decompose(R_, J, D_, S_, bk)
        a, b = ("1975-01", "2010-12") if lab == "sealed" else ("2011-01", "2016-10")
        r = RP.decomp_rows(dc, a, b)
        x = RP.mcut(dc["net"], a, b)
        tot = sum(dc["contrib"][f].reindex(x.index).fillna(0) for f in RP.FAMS) + dc["caps"].reindex(x.index) - \
            dc["costs"].reindex(x.index)
        check("R17 %s mock: positions re-formed from total x scaler = the engine's (%.1e), family split x scaler x "
              "shrink = fam_pos (%.1e), terms add to net (%.1e); Sharpe contributions add to the book's Sharpe" % (
                  lab, dc["pos_diff"][0], dc["fam_diff"][0], dc["ident"]),
              dc["pos_diff"][0] <= 1e-10 and dc["pos_diff"][1] == 0 and dc["fam_diff"][0] <= 1e-10 and
              dc["fam_diff"][1] == 0 and dc["ident"] <= 1e-12 and float((tot - x).abs().max()) < 1e-12 and
              abs(r["sum_sc"] - r["sr"]) < 1e-9 and [z[0] for z in r["rows"]] == list(RP.FAMS) + ["caps", "costs"] and
              r["corr"].shape == (4, 4), (dc["pos_diff"], dc["fam_diff"], dc["ident"], r["sum_sc"], r["sr"]))
    sx = dc["s"]
    c_, n_ = RP.scaler_corr(sx, dc["net"], "2011-01", "2016-10")
    xs = pd.concat([sx.shift(1), dc["net"]], axis=1).dropna().loc[P("2011-01"):P("2016-10")]
    er = RP.scaler_rows(sx, None, RP.ERAS_ALL, P("2016-10"))
    check("R17 scaler: corr(s(t), net(t+1)) by hand; era means over decision months; s = book_vol / trailing 36-month "
          "vol of the unscaled book (positive)", abs(c_ - xs.iloc[:, 0].corr(xs.iloc[:, 1])) < 1e-12 and
          n_ == len(xs) and [e[0] for e in er] == ["1975-89", "1990-2010", "2011-15", "2016-20", "2021-01..2016-10"] and
          abs(er[2][2] - sx.loc[P("2011-01"):P("2015-12")].dropna().mean()) < 1e-12 and (sx.dropna() > 0).all())
    try:
        RP.decompose(Rs, CF.A2_CHALLENGER, Ds, Ss, bk_s)
        gr = False
    except ValueError:
        gr = True
    check("R17: decompose refuses a grid config (it covers the A2-final book's code path only)", gr)

    # ---- the job's item sections (everything after its reproduction gates) on the mock objects
    job = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_repairs_v1.py")
    src = open(job, encoding="utf-8").read()
    k = src.index('print("--- WEAKNESS-CHECK REPAIRS')
    head = src[:src.index("# ---- 1. freeze record")]
    import a1_panel as A1
    import a2_batch as A2
    MK = CV.masks()
    nets = {p: CV.alone(Rs, Ds, Ss, days, J, MK[p])["net"] for p in CV.CORE + CV.REBUILD_REPORTED}
    rng = np.random.default_rng(12)
    rbk = {CV.REBUILD_KEY.get(p, p): nets[p] + rng.normal(0, 0.001, len(nets[p])) for p in nets}
    ch_s = DG.book_k1(Rs, Ds, Ss, days, CF.A2_CHALLENGER)
    ns = {"__name__": "jobtail", "RP": RP, "CV": CV, "HO": HO, "SE": SE, "ST": ST, "DG": DG, "A2": A2, "A1": A1,
          "CF": CF, "pd": pd, "np": np, "J": J, "CH": CF.A2_CHALLENGER, "Rs": Rs, "Ds": Ds, "Ss": Ss, "days": days,
          "cb": cb, "s3reg": {p: RP.s3_detail(cb["with3"], cb["without3"][p]) for p in CV.CORE},
          "s4": {p: RP.s4_abs(nets[p], rbk[CV.REBUILD_KEY[p]]) for p in CV.CORE},
          "s4r": {q: RP.s4_abs(nets[q], rbk[q]) for q in CV.REBUILD_REPORTED},
          "bk_s": bk_s, "ch_s": ch_s, "bk_h": bk_h, "ch_h": RP.run_open(h, CF.A2_CHALLENGER, tok), "h": h, "tok": tok,
          "E": P("2016-10"), "free": A1.free_inputs(M), "M": M, "T0": 0.0}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(head, job, "exec"), ns)       # the job's imports and helpers (frames, stop, ...)
    ns["E"] = P("2016-10")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(src[k:], job, "exec"), ns)
    out = buf.getvalue().splitlines()
    body = [x for x in out[1:] if x not in ("REPAIRS JOB DONE",) and not x.startswith("=== END")]
    ids = sorted({x.split(" ")[0] for x in body})
    check("repairs job item sections run on the mock (mock window 2011-01..2016-10): no 'NOT COMPLETED', every line "
          "starts with an item id, all six items present, R17 CHECK PASS on both windows, R05 has 3 registered + 2 "
          "Value-out lines and 5 synthetic cells, R27 has 8 variants, REPAIRS JOB DONE",
          not any("NOT COMPLETED" in x for x in out) and ids == ["R05", "R17", "R18", "R21", "R27", "R33"] and
          sum(x.startswith("R17 CHECK") and x.endswith("PASS") for x in out) == 2 and
          sum(x.startswith("R05 | registered form") for x in out) == 3 and
          sum(x.startswith("R05 | Value-out form") and x.endswith("(descriptive, no verdict)") and "S3 PASS" not in x
              and "S3 FAIL" not in x for x in out) == 2 and
          sum(x.startswith("R05 | registered form") and (x.endswith("S3 PASS") or x.endswith("S3 FAIL"))
              for x in out) == 3 and
          sum(x.startswith("R05 SYNTH | ") and "true Sharpe" in x for x in out) == 5 and
          sum(x.startswith("R27 | ") and "markets removed" in x for x in out) == 8 and "REPAIRS JOB DONE" in out,
          [x for x in out if "NOT COMPLETED" in x] or ids)
    check("repairs job item sections: no number with more than 4 decimals except dates; R18 prints no return value",
          not any(re.search(r"\d\.\d{5,}", x) for x in body) and
          not any(re.search(r"-?\d+\.\d+", x) for x in body if x.startswith("R18")), [x for x in body if
                                                                                     re.search(r"\d\.\d{5,}", x)][:2])

    # ---- the job in a PC layout: STOP paths
    job = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_repairs_v1.py")
    src = open(job, encoding="utf-8").read()
    pins = dict(re.findall(r'"([a-z_0-9]+\.py)": "([0-9a-f]{64})"', src))
    lib0 = os.path.join(REPO, "tools", "bbgq", "lib")
    check("repairs job: LIB_SHA pins the repo holdout.py, site_export.py, core_v1.py, rebuild_s4.py and repairs.py",
          sorted(pins) == ["core_v1.py", "holdout.py", "rebuild_s4.py", "repairs.py", "site_export.py"] and
          all(pins[n] == HO.file_sha(os.path.join(lib0, n)) for n in pins), pins)
    pc = os.path.join(tmp, "pc")
    lib = os.path.join(pc, "lib")
    shutil.copytree(os.path.join(REPO, "gm"), os.path.join(lib, "gm"), ignore=shutil.ignore_patterns("__pycache__",
                                                                                                    "site_data"))
    for fn in os.listdir(lib0):
        if fn.endswith(".py"):
            shutil.copy(os.path.join(lib0, fn), lib)
    for fn in ("lsegdata.py", "lseg_rules.py"):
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
    open(os.path.join(lib, HO.FREEZE_NAME), "ab").write(b"\n")
    o2 = job_run()
    shutil.copy(HS.FREEZE, lib)
    o3 = job_run()
    write_marker(pw, blk)
    rp = os.path.join(lib, "repairs.py")
    keep = open(rp, "rb").read()
    open(rp, "ab").write(b"\n# changed\n")
    o4 = job_run()
    open(rp, "wb").write(keep)
    o5 = job_run()
    shutil.copy(REPORT, os.path.join(pc, "results", "gm_holdout_v1.txt"))
    o6 = job_run()
    outs = (o1, o2, o3, o4, o5, o6)
    check("repairs job STOPs: no freeze record; a changed one; no marker; a changed repairs.py (its pin); no holdout "
          "report; with both, the pins and the report pass and it stops at the A2 report (nothing read); no unlock, "
          "no item line anywhere",
          "STOP: lib\\%s not found" % HO.FREEZE_NAME in o1 and "STOP: the freeze record is not the registered one" in o2
          and "STOP: the holdout has not been run" in o3 and "FAIL lib repairs.py" in o4 and
          "STOP: lib file differs" in o4 and "does not hold the registered holdout report lines" in o5 and
          "PASS lib repairs.py" in o6 and "PASS holdout report" in o6 and "PASS rebuild_s4.py imports none" in o6 and
          "STOP: the gm_a2_v1 report is not usable" in o6 and
          not any(("REPAIRS UNLOCK" in o) or re.search(r"^R(05|17|18|21|27|33) ", o, re.M) for o in outs),
          [o[-300:] for o in outs])
    pyc = [os.path.join(dp, fn) for dp, _d, fs in os.walk(lib) for fn in fs if fn.endswith(".pyc")]
    check("repairs job: no .pyc written in lib; the marker in the PC work dir is unchanged by the job",
          not pyc and SE.read_marker(HO.marker_path(pw))[1] == blk, pyc[:3])


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | %s" % (detail,)))
        if not cond:
            fails.append(name)
    run(check)
    print("GM REPAIRS SMOKE %s" % ("OK" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
