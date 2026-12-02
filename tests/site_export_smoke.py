"""Smoke test of the site export (tools/bbgq/lib/site_export.py, job tools/bbgq/jobs/gm_site_export_v1.py; gm/CHANGES.md
"Site export (descriptive, after the spent holdout)") on SYNTHETIC panels only: the mock loader set and invented card
inputs of tests/holdout_smoke.py (data to 2016-12, invented). The marker body in the temporary work dir is the real,
already-public holdout report block (tools/bbgq/results/gm_holdout_v1.txt). Nothing here reads a real value after 2010.

Checks:
  unlock        SiteUnlock needs the registered freeze record AND the marker with the registered report lines: no marker,
                a changed marker body, a changed freeze record refuse; it never writes a marker; holdout.Unlock still
                refuses (MarkerExists); site paths refuse without the token; the marker is unchanged
  still sealed  after a SiteUnlock: gm.book.run, run_k1, a1_panel.free_inputs, card_inputs, the B2 view end at 2010-12;
                no module seal constant changed
  export        pods unsealed = sealed to 2010-11; splice (design rows sealed, holdout rows unsealed; 2010-12 from the
                sealed run); 8-decimal lines parse back within 5e-9; period labels; a changed value fails export_equal
  gates         the holdout report recomputed from the parsed export = holdout.report on the run (mock window); a
                changed book month fails it; design checks pass on reference lines formed from the source and fail on a
                changed line; vendor gate (spx, card markets)
  job           STOP paths in a PC layout (no freeze record, changed record, no marker, changed site_export.py, missing
                holdout report); LIB_SHA pins the repo files; no .pyc
python3 tests/site_export_smoke.py      (also run from tests/run_tests.py)
"""
import io
import contextlib
import json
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
sys.path[:0] = [REPO, os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "lseg"), HERE]

import a1_panel as A1  # noqa: E402
import a2_batch as A2  # noqa: E402
import b2_batch as B2  # noqa: E402
import card_inputs as CIN  # noqa: E402
import diag_a2 as DG  # noqa: E402
import diag_preb as DP  # noqa: E402
import gm_engine as GE  # noqa: E402
import holdout as HO  # noqa: E402
import holdout_smoke as HS  # noqa: E402
import site_export as SE  # noqa: E402
from gm import book as B  # noqa: E402
from gm import config as CF  # noqa: E402
from gm import execution as EX  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
REPORT = os.path.join(REPO, "tools", "bbgq", "results", "gm_holdout_v1.txt")


def write_marker(work, body, sha=None):
    os.makedirs(work, exist_ok=True)
    with open(HO.marker_path(work), "w", encoding="utf-8") as f:
        f.write("holdout run (one time) | job gm_holdout_v1 | %s | freeze sha256 %s | report lines sha256 %s | lines %d "
                "| written test\n" % (HO.VERSION, HO.FREEZE_SHA, sha or HO.lines_sha(body), len(body)))
        for x in body:
            f.write(x + "\n")


def run(check):
    tmp = tempfile.mkdtemp(prefix="site_export_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _run(check, tmp):
    blk = SE.report_block(REPORT)
    check("site export: the repo holdout report block = the registered 101 lines (sha256 4f6e71dc...)",
          len(blk) == SE.REPORT_LINES_N and HO.lines_sha(blk) == SE.REPORT_LINES_SHA, (len(blk),))
    work = os.path.join(tmp, "work")
    os.makedirs(work)
    ref = []
    try:
        SE.SiteUnlock(HS.FREEZE, work, ref.append)
        r0 = False
    except SE.MarkerMissing:
        r0 = True
    write_marker(work, blk[:-1] + [blk[-1] + " "])
    try:
        SE.SiteUnlock(HS.FREEZE, work, ref.append)
        r1 = False
    except SE.MarkerMismatch:
        r1 = True
    write_marker(work, blk, sha="0" * 64)
    try:
        SE.SiteUnlock(HS.FREEZE, work, ref.append)
        r1b = False
    except SE.MarkerMismatch:
        r1b = True
    write_marker(work, blk)
    marker_before = open(HO.marker_path(work), "rb").read()
    badf = os.path.join(tmp, "freeze_changed.json")
    open(badf, "wb").write(open(HS.FREEZE, "rb").read() + b" ")
    try:
        SE.SiteUnlock(badf, work, ref.append)
        r2 = False
    except HO.FreezeMismatch:
        r2 = True
    check("site unlock refuses: no marker (MarkerMissing), a changed marker body or header sha (MarkerMismatch), a "
          "changed freeze record (FreezeMismatch); nothing logged", r0 and r1 and r1b and r2 and not ref,
          (r0, r1, r1b, r2, ref))
    msgs = []
    tok = SE.SiteUnlock(HS.FREEZE, work, msgs.append)
    try:
        tok.mark(["x"])
        wm = False
    except SE.SiteLocked:
        wm = True
    try:
        HO.Unlock(HS.FREEZE, work, lambda z: None)
        hl = False
    except HO.MarkerExists:
        hl = True
    check("site unlock: opens with the registered record and marker, one logged line; never writes a marker; "
          "holdout.Unlock still refuses (the holdout stays one time); the marker file is unchanged",
          len(msgs) == 1 and msgs[0].startswith("SITE EXPORT UNLOCK | %s" % SE.VERSION) and wm and hl and
          isinstance(tok, HO.Unlock) and open(HO.marker_path(work), "rb").read() == marker_before)
    M = HS.mock_M()
    a1 = HS.a1_mock(M)
    files = HS.card_files()
    locked = []
    fake = type("F", (), {"freeze_sha": HO.FREEZE_SHA})()
    for fn, args in ((SE.cash, (M, None)), (SE.pods_open, ({}, CF.A1_INCUMBENT, None)), (SE.cash, (M, fake))):
        try:
            fn(*args)
            locked.append(False)
        except SE.SiteLocked:
            locked.append(True)
    try:
        HO.build(M, a1, fake)
        locked.append(False)
    except HO.HoldoutLocked:
        locked.append(True)
    check("site export: cash / pods_open refuse without SiteUnlock (also an object carrying the sha); holdout paths "
          "still refuse without a token", all(locked), locked)

    # ---- still sealed for every other caller
    seals = (CF.SEAL_END, str(CIN.SEAL.date()), str(B2.SEAL.date()), str(DP.SEAL.date()), A1.SEAL)
    with GE.Cut(M, "2099-12-31"):
        Rf = M["P"].build()[0]
        Sf = A1.signals(M, Rf)
    Df = M["DL"].build()
    gf = M["DL"].yahoo_daily("^GSPC")
    bkd = B.run(Rf, cfg=CF.A1_INCUMBENT, daily=Df, S=Sf)
    k1d = EX.run_k1(Rf, CF.A1_INCUMBENT, Df, Sf)
    fi = A1.free_inputs(M)
    with HS.LockPatch(files):
        ci_sealed = CIN.Inputs(files)
    view = B2.card_inputs_view(Rf, Df, gf, ci_sealed, pd.DataFrame(index=Rf.index), pd.Series(dtype=float),
                               pd.Series(dtype=float))
    check("site export: after a SiteUnlock, gm.book.run, run_k1, a1_panel.free_inputs, card_inputs and the B2 view "
          "still end at 2010-12 (inputs reach 2016); module seals unchanged",
          Rf.index.max() > P("2015-12") and bkd["net"].index.max() == P("2010-12") and
          k1d["net"].index.max() == P("2010-12") and fi["R"].index.max() == P("2010-12") and
          ci_sealed.m("GS10").last_valid_index() <= P("2011-01") and view["R"].index.max() == P("2010-12") and
          seals == ("2010-12-31",) * 5)

    # ---- the export on the mock
    h = HO.build(M, a1, tok)
    Ds, gs = HS.free_sealed(M)
    days = EX.nyse_days(gspc=gs)
    J = CF.A1_INCUMBENT
    sk = DG.book_k1(a1["R"], Ds, a1["S"], days, J)
    sb = DG.book_k1(a1["R"], Ds, a1["S"], days, CF.BASE)
    ps = SE.pods_sealed(a1["R"], Ds, a1["S"], days, J)
    po = SE.pods_open(h, J, tok)
    pid = [HO.same(po[p], ps[p], HO.K1_CMP_END) for p in SE.PODS]
    check("site export pods: unsealed = sealed to 2010-11 for the four pods; returns after 2010 exist",
          all(r[0] for r in pid) and all(po[p].loc[P("2011-01"):P("2016-11")].notna().any() for p in SE.PODS),
          [r[1:] for r in pid])
    with HS.LockPatch(files):
        ci_o = HO.card_inputs_open(files, tok)
        ci_s = CIN.Inputs(files)
    inp_s = HO.card_view_sealed(a1["R"], Ds, gs, ci_s, days)
    rs = B2.card_rules(inp_s)
    card_s = {n: B2.rule_run(rs[n], inp_s)["net"] for n in HO.CARDS}
    cv = HO.card_view(h, ci_o, tok)
    cn, held, ro = HO.card_nets(cv)
    bk = {"k1": HO.run(h, J, tok), "k0": HO.run(h, J, tok, "k0"), "d1": HO.run(h, J, tok, "k0", delay=1),
          "x2": HO.run(h, J, tok, cost_mult=2.0)}
    bb = {"k1": HO.run(h, CF.BASE, tok), "k0": HO.run(h, CF.BASE, tok, "k0")}
    E = P("2016-11")
    winf = {"E": E, "n": 71, "cover": 17, "base": 17, "early": [], "problems": []}
    with contextlib.redirect_stdout(io.StringIO()):
        res = HO.compute(h, tok, bk, bb, cn, held, winf, os.path.join(REPO, "gm", "trials.csv"), 1.439)
    rf = SE.cash(M, tok)
    design = {"book": sk["net"], "base": sb["net"]}
    hold = {"book": bk["k1"]["net"], "base": bb["k1"]["net"]}
    for p in SE.PODS:
        design[p], hold[p] = ps[p], po[p]
    for n, c in SE.CARD_COL.items():
        design[c], hold[c] = card_s[n], cn[n]
    df = SE.assemble(design, hold, h["R"]["eq_us_spx"], rf, E)
    sl = SE.series_lines(df, E)
    px, per = SE.parse_lines(sl)
    eq = SE.export_equal(df, px)
    d12 = df.at[P("2010-12"), "book"]
    check("site export splice: months 1975-01..E; design rows = the sealed runs (2010-12 = the sealed k = 1 value, not "
          "the unsealed one), holdout rows = the unsealed runs; spx and cash one series each; labels design / holdout",
          df.index[0] == P("1975-01") and df.index[-1] == E and abs(d12 - sk["net"][P("2010-12")]) < 1e-15 and
          abs(d12 - bk["k1"]["net"][P("2010-12")]) > 1e-9 and
          abs(df.at[P("2013-04"), "trend"] - po["trend"][P("2013-04")]) < 1e-15 and
          abs(df.at[P("1999-04"), "c3r2"] - card_s["card 3 R2"][P("1999-04")]) < 1e-15 and
          abs(df.at[P("2014-05"), "c4r1"] - cn["card 4 R1"][P("2014-05")]) < 1e-15 and
          abs(df.at[P("2012-02"), "spx"] - h["R"].at[P("2012-02"), "eq_us_spx"]) < 1e-15 and
          per.count("design") == 432 and per.count("holdout") == 71 and SE.period_of("2026-10", "2026-09") == "live")
    px2 = px.copy()
    px2.iloc[300, 0] += 1e-8
    check("site export lines: 8 decimals parse back within 5e-9 with the same missing pattern; a 1e-8 change fails; "
          "no number with more than 8 decimals",
          eq[0] and eq[2] <= 5e-9 + 1e-12 and eq[3] == 0 and not SE.export_equal(df, px2)[0] and
          not re.search(r"\d\.\d{9,}", "\n".join(sl)) and sl[0].startswith("SERIES|1975-01|design|"), eq)

    # ---- gates
    ref_lines = HO.report(res)
    ref_lines.append("TRIAL ROW " + json.dumps(HO.trial_row(res, CF.ENGINE_VERSION), sort_keys=True))
    hl_ = SE.holdout_lines(px, res)
    px3 = px.copy()
    px3.at[P("2013-06"), "book"] += 0.002
    px4 = px.copy()
    px4.at[P("2012-03"), "c4r1"] += 0.002
    check("site export gate (holdout): the report recomputed from the parsed export = holdout.report on the run "
          "(mock window 2011-01..2016-11); a changed book month or card month differs",
          SE.first_diff(hl_, ref_lines) is None and SE.first_diff(SE.holdout_lines(px3, res), ref_lines) is not None
          and SE.first_diff(SE.holdout_lines(px4, res), ref_lines) is not None, SE.first_diff(hl_, ref_lines))
    # design reference lines formed from the SOURCE series in the reports' formats
    a2r = []
    for era, a, b in A2.ERAS:
        s = A2.bstats(sk["net"], a, b)
        a2r.append("BOOK | incumbent | k1 | costs x1 | %s | %d | %.3f | %.2f | %.2f | %.1f | %.2f | %.2f" % (
            era, s["n"], s["sr"], s["mean"] * 100, s["vol"] * 100, s["maxdd"] * 100, s["skew"], s["lo"]))
    for p in ("trend", "econ", "carry", "value"):
        a2r.append("POD | incumbent | %s | %s" % (p, " | ".join(A2.fmt_sr(ps[p], a, b) for _e, a, b in A2.ERAS)))
    w = A2.p4(sk["net"], a1["R"]["eq_us_spx"])
    a2r.append("P4 | incumbent | book %s | specific %s" % (A2.fmt_sr(sk["net"], A2.P4_FROM, A2.WIN[1]),
                                                           A2.fmt_sr(w, A2.P4_FROM, A2.WIN[1])))
    b2r = []
    for n in HO.CARDS:
        with contextlib.redirect_stdout(io.StringIO()):
            B2._stat_line("POD | %s | net, k = 1, costs x1, held size 0.10 / 0.40" % n, card_s[n], b2r.append)
    cidx = {n: card_s[n].index for n in HO.CARDS}
    dc = SE.design_checks(px, a2r, b2r, cidx)
    a2bad = [x + "0" if x.startswith("BOOK") and "| 1975-89 |" in x else x for x in a2r]
    dcb = SE.design_checks(px, a2bad, [x.replace("| months", "| months 1 |") if "card 2 R1" in x else x for x in b2r],
                           cidx)
    check("site export gate (design): A2 BOOK x3, POD x4, P4 and the four B2 card POD lines from the parsed export = "
          "lines formed from the source; a changed A2 book line and a changed B2 card line FAIL",
          len(dc) == 12 and all(ok for _l, ok in dc) and
          [lab for lab, ok in dcb if not ok] == ["A2 BOOK incumbent k1 costs x1 1975-89", "B2 POD card 2 R1"],
          [(lab, ok) for lab, ok in dc if not ok] + [x for x in dcb if not x[1]])
    mk = SE.card_markets(cv, ro)
    a1x = dict(a1, added={**a1["added"], ("R", "eq_us_spx"): ("1975-01", "1980-01", 61),
                          ("R", "bd_us_10y"): ("1975-01", "1980-01", 61)})
    vg = SE.vendor_gate(a1x, mk)
    check("site export vendor gate: the mock A1 cells (cm_wti, cm_natgas) touch neither spx nor a card market; an A1 "
          "cell in eq_us_spx or in bd_us_10y is caught",
          SE.vendor_gate(a1, mk) == [] and mk["card 4 R1"] == {"eq_us_spx"} and
          any("eq_us_spx" in x for x in vg) and any("card 2 R1" in x for x in vg), (mk, vg))

    # ---- job STOP paths
    job = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_site_export_v1.py")
    src = open(job, encoding="utf-8").read()
    pins = dict(re.findall(r'"([a-z_]+\.py)": "([0-9a-f]{64})"', src))
    check("site export job: LIB_SHA pins the repo holdout.py and site_export.py",
          pins.get("holdout.py") == HO.file_sha(os.path.join(REPO, "tools", "bbgq", "lib", "holdout.py")) and
          pins.get("site_export.py") == HO.file_sha(os.path.join(REPO, "tools", "bbgq", "lib", "site_export.py")),
          pins)
    pc = os.path.join(tmp, "pc")
    lib = os.path.join(pc, "lib")
    shutil.copytree(os.path.join(REPO, "gm"), os.path.join(lib, "gm"), ignore=shutil.ignore_patterns("__pycache__",
                                                                                                    "site_data"))
    for f in os.listdir(os.path.join(REPO, "tools", "bbgq", "lib")):
        if f.endswith(".py"):
            shutil.copy(os.path.join(REPO, "tools", "bbgq", "lib", f), lib)
    for f in ("lsegdata.py", "lseg_rules.py"):
        shutil.copy(os.path.join(REPO, "tools", "lseg", f), lib)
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
    o4 = job_run()
    shutil.copy(REPORT, os.path.join(pc, "results", "gm_holdout_v1.txt"))
    o5 = job_run()
    sp = os.path.join(lib, "site_export.py")
    open(sp, "a").write("\n# changed\n")
    o6 = job_run()
    check("site export job STOPs: no freeze record; a changed one; no holdout marker ('nothing to export'); marker but "
          "no holdout report; with both, the pins and the report pass and it stops at the A2 report (nothing read); a "
          "changed site_export.py stops at its pin; no SERIES line anywhere",
          "STOP: lib\\%s not found" % HO.FREEZE_NAME in o1 and "STOP: the freeze record is not the registered one" in o2
          and "nothing to export" in o3 and "does not hold the registered holdout report lines" in o4 and
          "PASS lib site_export.py" in o5 and "PASS holdout report" in o5 and
          "STOP: the gm_a2_v1 report is not usable" in o5 and "SITE EXPORT UNLOCK" not in o5 and
          "FAIL lib site_export.py" in o6 and "STOP: lib file differs" in o6 and
          not any("SERIES|" in o for o in (o1, o2, o3, o4, o5, o6)),
          [o[-300:] for o in (o1, o2, o3, o4, o5, o6)])
    pyc = [os.path.join(dp, f) for dp, _d, fs in os.walk(lib) for f in fs if f.endswith(".pyc")]
    check("site export job: no .pyc written in lib", not pyc, pyc[:3])


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | %s" % (detail,)))
        if not cond:
            fails.append(name)
    run(check)
    print("SITE EXPORT SMOKE %s" % ("OK" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
