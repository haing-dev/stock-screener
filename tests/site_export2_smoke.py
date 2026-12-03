"""Smoke test of the site export v2 job (tools/bbgq/lib/site_export2.py, job tools/bbgq/jobs/gm_site_export_v2.py, parser
tools/bbgq/site_positions_from_report.py; gm/CHANGES.md "Site v2: white paper, macro context, positions export" item 4,
registered 2026-12-03, commit 3563ad1) on MOCK panels only: the mock loader set of tests/holdout_smoke.py (invented
returns to 2016-12). The marker body in the temporary work dir is the real, already-public holdout report block. Nothing
here reads a real market value; the parser runs on a mock report only (gm/site_data/positions.csv is not written).

Checks:
  unlock      Export2Unlock needs the registered freeze record AND the marker with the registered report lines; refuses
              otherwise; never writes a marker; holdout.Unlock still refuses; run_open refuses without the token (None,
              a SiteUnlock, a RepairsUnlock)
  reference   BOOK_REF = the book column of gm/site_data/series.csv (621 months, sha pinned); book_gate PASS / FAIL
  mock run    structure gate (and its failures: sp_* position, unknown market, extra family, missing volatility);
              exposures, class totals, top six, class contributions by hand; part contributions = repairs.decompose;
              identities per month; splice rows; lines round trip; header = parser header; no per-market return field
  job tail    the job's export section on the mock objects: gates PASS, one POS line per month, POS SHA, DONE; a changed
              reference -> STOP before any POS line
  parser      mock report -> csv (columns, rows); refusals (STOP line, changed line vs POS SHA, gap, header, gates line)
  job         STOP paths in a PC layout (no freeze record, a changed one, no marker, a changed site_export2.py, no holdout
              report, no A2 report); LIB_SHA pins the repo files; no .pyc; no POS line
python3 tests/site_export2_smoke.py      (also run from tests/run_tests.py)
"""
import contextlib
import csv
import hashlib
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
                os.path.join(REPO, "tools", "bbgq"), HERE]

import diag_a2 as DG  # noqa: E402
import holdout as HO  # noqa: E402
import holdout_smoke as HS  # noqa: E402
import repairs as RP  # noqa: E402
import site_export as SE  # noqa: E402
import site_export2 as X2  # noqa: E402
import site_positions_from_report as SP  # noqa: E402
from gm import config as CF  # noqa: E402
from gm import execution as EX  # noqa: E402
from gm import seal as SL  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
RESULTS = os.path.join(REPO, "tools", "bbgq", "results")
REPORT = os.path.join(RESULTS, "gm_holdout_v1.txt")
SERIES = os.path.join(REPO, "gm", "site_data", "series.csv")
E_MOCK = P("2016-10")


def write_marker(work, body, sha=None):
    os.makedirs(work, exist_ok=True)
    with open(HO.marker_path(work), "w", encoding="utf-8") as f:
        f.write("holdout run (one time) | job gm_holdout_v1 | %s | freeze sha256 %s | report lines sha256 %s | lines %d "
                "| written test\n" % (HO.VERSION, HO.FREEZE_SHA, sha or HO.lines_sha(body), len(body)))
        for x in body:
            f.write(x + "\n")


def run(check):
    tmp = tempfile.mkdtemp(prefix="site_export2_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _unlock(check, tmp, blk):
    work = os.path.join(tmp, "work")
    os.makedirs(work)
    log, res = [], []
    for kind in ("none", "body", "head"):
        if kind == "body":
            write_marker(work, blk[:-1] + [blk[-1] + " "])
        if kind == "head":
            write_marker(work, blk, sha="0" * 64)
        try:
            X2.Export2Unlock(HS.FREEZE, work, log.append)
            res.append(False)
        except (SE.MarkerMissing, SE.MarkerMismatch) as e:
            res.append(type(e).__name__)
    write_marker(work, blk)
    before = open(HO.marker_path(work), "rb").read()
    badf = os.path.join(tmp, "freeze_changed.json")
    open(badf, "wb").write(open(HS.FREEZE, "rb").read() + b" ")
    try:
        X2.Export2Unlock(badf, work, log.append)
        r2 = False
    except HO.FreezeMismatch:
        r2 = True
    check("site export v2 unlock refuses: no marker (MarkerMissing), changed body / header (MarkerMismatch), changed "
          "freeze record; nothing logged", res == ["MarkerMissing", "MarkerMismatch", "MarkerMismatch"] and r2 and
          not log, (res, r2, log))
    msgs = []
    tok = X2.Export2Unlock(HS.FREEZE, work, msgs.append)
    try:
        tok.mark(["x"])
        wm = False
    except X2.Export2Locked:
        wm = True
    try:
        HO.Unlock(HS.FREEZE, work, lambda z: None)
        hl = False
    except HO.MarkerExists:
        hl = True
    lk = []
    for t_ in (None, SE.SiteUnlock(HS.FREEZE, work, lambda z: None), RP.RepairsUnlock(HS.FREEZE, work, lambda z: None),
               type("F", (), {"freeze_sha": HO.FREEZE_SHA})()):
        try:
            X2.run_open({}, CF.A1_INCUMBENT, t_)
            lk.append(False)
        except X2.Export2Locked:
            lk.append(True)
    check("site export v2 unlock: one SITE EXPORT V2 UNLOCK line; never writes a marker; holdout.Unlock still refuses; "
          "marker unchanged; run_open refuses without the token (None, a SiteUnlock, a RepairsUnlock, an object with "
          "the sha); the token is a holdout.Unlock",
          len(msgs) == 1 and msgs[0].startswith("SITE EXPORT V2 UNLOCK | %s" % X2.VERSION) and wm and hl and all(lk) and
          isinstance(tok, HO.Unlock) and open(HO.marker_path(work), "rb").read() == before, (msgs, wm, hl, lk))
    return tok


def _reference(check):
    ref = X2.book_reference()
    rows = list(csv.DictReader(open(SERIES, encoding="utf-8")))[:X2.N_MONTHS]
    want = pd.Series([float(r["book"]) for r in rows], index=pd.PeriodIndex([r["month"] for r in rows], freq="M"))
    fsha = HO.file_sha(SERIES)
    check("BOOK_REF = gm/site_data/series.csv book column, 1975-01..2026-09 (621 months, none missing; the csv sha256 is "
          "the recorded one, or its first 621 book values are unchanged), pinned sha256",
          len(ref) == X2.N_MONTHS and ref.index[0] == X2.START and ref.index[-1] == X2.E_REG and
          ref.notna().all() and list(ref.index) == list(want.index) and (ref.values == want.values).all() and
          (fsha == X2.SERIES_CSV_SHA or len(rows) == X2.N_MONTHS) and
          hashlib.sha256(X2.BOOK_REF.encode("utf-8")).hexdigest() == X2.BOOK_REF_SHA, fsha)
    x = ref + 4.9e-9
    y = ref.copy()
    y.iloc[100] += 6e-9
    z = ref.copy()
    z.iloc[5] = np.nan
    check("book_gate: within 5e-9 PASS; 6e-9 off in one month FAIL; a missing month FAIL; a short series FAIL",
          X2.book_gate(x, ref)[0] and not X2.book_gate(y, ref)[0] and not X2.book_gate(z, ref)[0] and
          X2.book_gate(z, ref)[3] == 1 and not X2.book_gate(ref.iloc[:-1], ref)[0])


def _structure(check, bk, J):
    ok0 = X2.structure_problems(bk, J) == []
    b1 = dict(bk, pos=bk["pos"].assign(sp_us_2s10s=0.0), fam_pos={f: v.assign(sp_us_2s10s=0.0)
                                                                   for f, v in bk["fam_pos"].items()})
    ok1 = X2.structure_problems(b1, J) == []
    b2 = dict(b1, pos=b1["pos"].assign(sp_us_2s10s=0.0))
    b2["pos"].iloc[-3, -1] = 0.1
    b3 = dict(b1, fam_pos=dict(b1["fam_pos"]))
    b3["fam_pos"]["trend"] = b1["fam_pos"]["trend"].copy()
    b3["fam_pos"]["trend"].iloc[-3, -1] = 0.1
    b4 = dict(bk, pos=bk["pos"].assign(xx_new=0.0))
    b5 = dict(bk, fam_pos=dict(bk["fam_pos"], xsmom=bk["fam_pos"]["trend"]))
    v6 = bk["vol"].copy()
    c = bk["pos"].columns[0]
    t = bk["pos"][c].dropna()
    t = t[t != 0].index[-1]
    v6.loc[t, c] = np.nan
    b6 = dict(bk, vol=v6)
    check("structure gate: the mock book PASS; an empty sp_* column PASS; FAIL on an sp_* position, an sp_* family "
          "position, a market outside the classes, a fifth family (xsmom), a held market without volatility, a delay",
          ok0 and ok1 and X2.structure_problems(b2, J) and X2.structure_problems(b3, J) and
          X2.structure_problems(b4, J) and X2.structure_problems(b5, J) and
          any("volatility" in p for p in X2.structure_problems(b6, J)) and
          X2.structure_problems(bk, dict(J, delay_months=1)))
    check("class_of / part_of: eq_ -> eq; bd_, st_ -> bd; fx_ -> fx; cm_ -> cm; sp_ -> other; econ_* -> econ; xsmom none",
          [X2.class_of(k) for k in ("eq_us_spx", "bd_us_10y", "st_de_2y", "fx_jpy", "cm_gold", "sp_de_2s10s", "zz")] ==
          ["eq", "bd", "bd", "fx", "cm", "other", None] and X2.part_of("econ_inflation") == "econ" and
          X2.part_of("xsmom") is None and X2.part_of("value") == "value")


def _by_hand(check, lab, bk, dc, fr, tops):
    pos, vol = bk["pos"], bk["vol"].reindex(index=bk["pos"].index, columns=bk["pos"].columns)
    held = pos.dropna(how="all").index
    ts = [held[30], held[len(held) // 2], held[-2]]
    bad = []
    for t in ts:
        for c, _pre in X2.CLASSES:
            cols = [k for k in pos.columns if X2.class_of(k) == c]
            for p in X2.PARTS:
                s = 0.0
                for f, v in bk["fam_pos"].items():
                    if (("econ" if f.startswith("econ") else f) == p):
                        for k in cols:
                            a, b = v.at[t, k], vol.at[t, k]
                            s += 0.0 if (a != a or b != b) else a * b
                if abs(s - fr.at[t, "%s_%s" % (c, p)]) > 1e-14:
                    bad.append((t, c, p))
            s = sum(0.0 if (pos.at[t, k] != pos.at[t, k] or vol.at[t, k] != vol.at[t, k]) else pos.at[t, k] * vol.at[t, k]
                    for k in cols)
            if abs(s - fr.at[t, "%s_net" % c]) > 1e-14:
                bad.append((t, c, "net"))
            g = sum(0.0 if (pos.at[t - 1, k] != pos.at[t - 1, k] or bk["R_earn"].at[t, k] != bk["R_earn"].at[t, k])
                    else pos.at[t - 1, k] * bk["R_earn"].at[t, k] for k in cols)
            if abs(g - fr.at[t, "c_%s" % c]) > 1e-14:
                bad.append((t, c, "contribution"))
        rv = {k: pos.at[t, k] * vol.at[t, k] for k in pos.columns if pos.at[t, k] == pos.at[t, k] and
              vol.at[t, k] == vol.at[t, k] and pos.at[t, k] * vol.at[t, k] != 0}
        want = sorted(rv, key=lambda k: (-abs(rv[k]), k))[:6]
        if [k for k, _v in tops[t]] != want or any(abs(v - rv[k]) > 1e-15 for k, v in tops[t]):
            bad.append((t, "tops"))
        for p in X2.PARTS:
            if abs(fr.at[t, "p_%s" % p] - dc["contrib"][p].at[t]) > 1e-15:
                bad.append((t, p, "part"))
        if abs(fr.at[t, "caps"] - dc["caps"].at[t]) > 1e-15 or abs(fr.at[t, "costs"] - (bk["gross"].at[t] -
                                                                                         bk["net"].at[t])) > 1e-15:
            bad.append((t, "caps/costs"))
    ic = X2.identity_checks(fr)
    check("%s mock run: exposures class x part = sum fam_pos x vol, class totals = sum pos x vol, class contributions = "
          "sum pos(t-1) x R_earn(t), top six by |pos x vol| (ties by key), parts = repairs.decompose, costs = gross - "
          "net: by hand in 3 months; identities per month (classes = gross, parts + caps - costs = net) within 1e-10" %
          lab, not bad and X2.identities_ok(ic), (bad[:4], ic))


def _run(check, tmp):
    blk = SE.report_block(REPORT)
    tok = _unlock(check, tmp, blk)
    _reference(check)

    M = HS.mock_M()
    a1 = HS.a1_mock(M)
    Ds, gs = HS.free_sealed(M)
    Rs, Ds, Ss, gs = SL.cut_inputs(SL.resolve(SL.DESIGN), a1["R"], Ds, a1["S"], gs)
    days = EX.nyse_days(gspc=gs)
    J = CF.A1_INCUMBENT
    bk_s = DG.book_k1(Rs, Ds, Ss, days, J)
    _structure(check, bk_s, J)
    dc_s = RP.decompose(Rs, J, Ds, Ss, bk_s)
    fd = X2.month_frame(bk_s, dc_s)
    _by_hand(check, "sealed", bk_s, dc_s, fd[0], fd[1])
    h = HO.build(M, a1, tok)
    bk_h = X2.run_open(h, J, tok)
    dc_h = RP.decompose(h["R"], J, h["D"], h["S"], bk_h)
    fh = X2.month_frame(bk_h, dc_h)
    _by_hand(check, "holdout", bk_h, dc_h, fh[0], fh[1])
    frm, tops = X2.splice(fd, fh, E_MOCK)
    rows_ok = frm.loc[:X2.DESIGN_END].equals(fd[0].loc[X2.START:X2.DESIGN_END]) and \
        frm.loc[P("2011-01"):].equals(fh[0].loc[P("2011-01"):E_MOCK]) and frm.index[0] == X2.START and \
        frm.index[-1] == E_MOCK and tops[P("2010-12")] == fd[1][P("2010-12")] and tops[P("2011-01")] == fh[1][P("2011-01")]
    ids = HO.same(bk_h["pos"], bk_s["pos"], HO.DESIGN_END)
    check("splice: rows <= 2010-12 from the sealed run, 2011-01..E from the holdout run (tops too); the mock's unsealed "
          "positions = sealed to 2010-12; identities hold on the spliced frame", rows_ok and ids[0] and
          X2.identities_ok(X2.identity_checks(frm)), ids)

    sl = X2.pos_lines(frm, tops, E_MOCK)
    px, ptops, per = X2.parse_lines(sl)
    eq = X2.export_equal(frm, tops, px, ptops)
    f0 = sl[0].split(" | ")
    allowed = re.compile(r"^(POS|\d{4}-\d{2}|design|holdout|live|-?\d+\.\d{4}|-?\d+\.\d{6}|"
                         r"(eq|bd|st|fx|cm)_[a-z0-9_]+:[+-]\d+\.\d{4}|)$")
    check("POS lines: one per month 1975-01..E; 3 + %d fields; numbers 4 decimals (exposures) / 6 (contributions); "
          "top fields 'market:+value' of eq / bd / st / fx / cm markets only; no '-0.0000'; parsed back = source; "
          "period labels by rule" % len(X2.FIELDS),
          len(sl) == len(frm) and all(len(x.split(" | ")) == 3 + len(X2.FIELDS) for x in sl) and
          all(allowed.match(v) for x in sl for v in x.split(" | ")) and
          not any(v in ("-0.0000", "-0.000000") or v.endswith(":-0.0000") for x in sl for v in x.split(" | ")) and
          eq[0] and per.count("design") == 432 and per.count("holdout") == 70 and f0[1] == "1975-01", (eq, f0[:5]))
    check("header: the lib's POS HEADER = the parser's; it states the timing (SET at month-end t / EARNED in month t by "
          "the positions SET at month-end t-1); field names = the parser's; no per-market return or contribution field",
          X2.HEADER == SP.HEADER and X2.FIELDS == SP.FIELDS and "SET at the close of month-end t" in X2.HEADER and
          "EARNED in month t" in X2.HEADER and "month-end t-1" in X2.HEADER and
          all(k in X2.EXPO + X2.TOTALS + X2.TOPS + X2.CCON + X2.PCON + ("caps", "costs") for k in X2.FIELDS) and
          all(not k.startswith(("r_", "ret")) for k in X2.FIELDS))

    # ---- the job's export section on the mock objects (month counts of the mock window)
    job = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_site_export_v2.py")
    src = open(job, encoding="utf-8").read()
    head = src[:src.index("# ---- 1. freeze record")]
    k = src.index("# ---- 5. the export and its gates")
    proxy = types.SimpleNamespace(**{n: getattr(X2, n) for n in dir(X2) if not n.startswith("__")})
    proxy.N_MONTHS, proxy.N_DESIGN, proxy.N_HOLDOUT = len(frm), 432, 70
    ref_ok = frm["net"].round(8)

    def tail(ref, **over):
        ns = {"__name__": "jobtail", "X2": proxy, "bk_s": bk_s, "dc_s": dc_s, "bk_h": bk_h, "dc_h": dc_h, "E": E_MOCK,
              "ref_book": ref, "pd": pd, "RP": RP, "J": J, "Rs": Rs, "Ds": Ds, "Ss": Ss, "h": h, "a1": a1}
        ns.update(over)
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(head, job, "exec"), ns)
        ns["T0"] = 0.0
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                exec(compile(src[k:], job, "exec"), ns)
            except SystemExit:
                pass
        return buf.getvalue().splitlines()
    out = tail(ref_ok)
    pl = [x for x in out if x.startswith("POS | ")]
    shl = [x for x in out if x.startswith("POS SHA | ")]
    check("job export section on the mock: MONTHLY IDENTITIES, BOOK NET = series.csv book (mock reference), EXPORT = "
          "SOURCE all PASS; POS HEADER; one POS line per month; POS SHA of the POS lines; SITE EXPORT V2 JOB DONE",
          any(x.startswith("PASS MONTHLY IDENTITIES") for x in out) and
          any(x.startswith("PASS BOOK NET = gm/site_data/series.csv book") for x in out) and
          any(x.startswith("PASS EXPORT = SOURCE") for x in out) and "PASS SITE EXPORT V2 GATES | all" in out and
          X2.HEADER in out and pl == sl and shl == ["POS SHA | %s" % X2.lines_sha(sl)] and
          "SITE EXPORT V2 JOB DONE" in out and not any(x.startswith("STOP") for x in out), out[:6])
    bad_ref = ref_ok.copy()
    bad_ref.iloc[200] += 1e-6
    out2 = tail(bad_ref)
    check("job export section: a reference 1e-6 off in one month -> FAIL BOOK NET line, STOP, no POS line, no POS SHA",
          any(x.startswith("FAIL BOOK NET") for x in out2) and any(x.startswith("STOP: the export gates fail") for x in out2)
          and not any(x.startswith(("POS | ", "POS SHA", "POS HEADER")) for x in out2) and
          "SITE EXPORT V2 JOB DONE" not in out2, out2[-3:])

    # ---- addendum gates (CHECK_SITE_EXPORT_V2): single-market class months, split by rule
    sm = [x for x in out if x.startswith("SINGLE-MARKET CLASS MONTHS | ")]
    sg = [x for x in out if "SINGLE-MARKET CLASS MONTHS GATE" in x]
    sr = [x for x in out if "SPLIT BY RULE" in x]
    hns = {"X2": proxy, "pd": pd, "RP": RP}
    exec(compile(head[head.index("def single_market_months"):], job, "exec"), hns)
    # by hand: one earning market in a class in a month = exactly one non-zero pos(t-1) with an earned return
    smm = hns["single_market_months"](bk_s, X2.START, X2.DESIGN_END)
    posm, REm = bk_s["pos"], bk_s["R_earn"].reindex(index=bk_s["pos"].index, columns=bk_s["pos"].columns)
    hand = {}
    for c, _pre in X2.CLASSES:
        cols = [k for k in posm.columns if X2.class_of(k) == c]
        hand[c] = []
        for i in range(1, len(posm.index)):
            t = posm.index[i]
            if not (X2.START <= t <= X2.DESIGN_END):
                continue
            live = [k for k in cols if posm.iat[i - 1, posm.columns.get_loc(k)] == posm.iat[i - 1, posm.columns.get_loc(k)]
                    and posm.iat[i - 1, posm.columns.get_loc(k)] != 0 and REm.at[t, k] == REm.at[t, k]]
            if len(live) == 1:
                hand[c].append((t, live[0]))
    check("single-market class months = by hand on the sealed mock run (one non-zero position set at t-1 with an earned "
          "return); the job prints one line per class and the gate line; SPLIT BY RULE lines for both runs",
          smm == hand and len(sm) == 4 and len(sg) == 1 and len(sr) == 2 and sr[0].startswith("PASS SPLIT BY RULE | sealed")
          and "PASS SPLIT BY RULE | holdout" in sr[1] and sg[0].startswith("PASS"), (sg, sr, {c: len(v) for c, v in smm.items()}))
    # a holdout month with one earning currency -> STOP; a single-market design month inside an A1 return extension -> STOP
    fxc = [k for k in bk_h["pos"].columns if X2.class_of(k) == "fx"]
    ph = bk_h["pos"].copy()
    ph.loc[P("2013-05"), fxc[1:]] = 0.0
    out_l = tail(ref_ok, bk_h=dict(bk_h, pos=ph))
    one = [(c, t, m) for c, v in smm.items() for t, m in v]
    if one:
        c1, t1, m1 = one[len(one) // 2]
        a1x = dict(a1, added={**a1["added"], ("R", m1): (str(t1 - 2), str(t1), 3)})
    else:                                   # no single-market month in the mock: plant one (commodities, one market)
        cmc = [k for k in bk_s["pos"].columns if X2.class_of(k) == "cm"]
        ps = bk_s["pos"].copy()
        ps.loc[P("1990-03"), cmc[1:]] = 0.0
        a1x = dict(a1, added={**a1["added"], ("R", cmc[0]): ("1990-01", "1990-06", 6)})
    out_e = tail(ref_ok, a1=a1x) if one else tail(ref_ok, a1=a1x, bk_s=dict(bk_s, pos=ps))
    check("single-market gate: a holdout month with one earning currency -> FAIL + STOP, no POS line; a single-market "
          "design month inside an A1 return extension of that market -> FAIL + STOP, no POS line",
          all(any(x.startswith("FAIL SINGLE-MARKET CLASS MONTHS GATE") for x in o) and
              any(x.startswith("STOP: the export gates fail") for x in o) and
              not any(x.startswith(("POS | ", "POS SHA", "POS HEADER")) for x in o) for o in (out_l, out_e)) and
          "after 2010-12: 1" in [x for x in out_l if "GATE" in x and "SINGLE" in x][0] and
          "after 2010-12: 0" in [x for x in out_e if "GATE" in x and "SINGLE" in x][0],
          ([x for x in out_l if "SINGLE" in x][-1:], [x for x in out_e if "SINGLE" in x][-1:]))
    # split gate: family positions lagged one month more (a wrong lag in the parts) must fail where nothing was capped
    dcb = dict(dc_s, contrib={p: v.shift(1).fillna(0.0).where(dc_s["gross"].notna())
                              for p, v in dc_s["contrib"].items()})
    dcb["caps"] = dc_s["gross"] - sum(dcb["contrib"].values())
    mfb = X2.month_frame(bk_s, dcb)[0]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        okb = hns["split_gate"]("x", Rs, Ds, Ss, J, bk_s, mfb, True)
        oks0 = hns["split_gate"]("x", Rs, Ds, Ss, J, bk_s, fd[0], True)
    mfc = fd[0].copy()
    mfc["eq_trend"] = mfc["eq_trend"] + mfc["bd_trend"]          # a market grouped into the wrong class
    with contextlib.redirect_stdout(buf):
        okc = hns["split_gate"]("x", Rs, Ds, Ss, J, bk_s, mfc, True)
    check("split gate: PASS on the mock; FAIL when the parts' contributions are lagged one month more (the identity "
          "gates still hold there: caps absorbs it) and when a part exposure is grouped into another class",
          oks0 and not okb and not okc and X2.identities_ok(X2.identity_checks(mfb)), buf.getvalue().splitlines()[:3])

    # ---- the parser on a mock report
    SP.N_ROWS, SP.LAST = len(sl), str(E_MOCK)          # the mock window; the defaults are checked below
    rep = os.path.join(tmp, "gm_site_export_v2.txt")
    outcsv = os.path.join(tmp, "positions.csv")

    def write(lines):
        open(rep, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    write(["=== gm_site_export_v2 ==="] + out + ["=== END === 1s"])
    with contextlib.redirect_stdout(io.StringIO()):
        r0 = SP.main(["x", rep, outcsv])
    rows = list(csv.reader(open(outcsv, encoding="utf-8")))
    m = dict(zip(rows[0], rows[201]))
    check("parser: mock report -> csv with month, period and the 36 fields; one row per month; values = the POS line "
          "strings; top as 'market:value'",
          r0 == 0 and rows[0] == ["month", "period"] + list(SP.FIELDS) and len(rows) == 1 + len(sl) and
          rows[1][:2] == ["1975-01", "design"] and m["month"] == sl[200].split(" | ")[1] and
          [m[f] for f in SP.FIELDS] == sl[200].split(" | ")[3:] and ":" in m["top1"] and
          len(SP.FIELDS) == 36, rows[0][:5])
    refusals = []
    for mod in ("stop", "sha", "gap", "header", "gates", "num", "short", "dup", "default"):
        L = ["=== gm_site_export_v2 ==="] + list(out)
        if mod == "stop":
            L.append("STOP: x")
        elif mod == "sha":
            i = L.index(sl[10])
            L[i] = L[i].replace(" | design | ", " | design | 0", 1)
        elif mod == "gap":
            L.remove(sl[50])
            j = [i for i, x in enumerate(L) if x.startswith("POS SHA | ")][0]
            L[j] = "POS SHA | %s" % X2.lines_sha([x for x in L if x.startswith("POS | ")])
        elif mod == "header":
            L[L.index(X2.HEADER)] = X2.HEADER.replace("month-end t-1", "month-end t")
        elif mod == "gates":
            L.remove("PASS SITE EXPORT V2 GATES | all")
        elif mod == "short":                     # the report ends early, with a consistent POS SHA
            for x in sl[-5:]:
                L.remove(x)
            j = [i for i, x in enumerate(L) if x.startswith("POS SHA | ")][0]
            L[j] = "POS SHA | %s" % X2.lines_sha([x for x in L if x.startswith("POS | ")])
        elif mod == "dup":                       # one market twice in a row's top six
            i = L.index(sl[300])
            p = sl[300].split(" | ")
            t0 = 3 + list(X2.FIELDS).index("top1")
            p[t0 + 1] = p[t0]
            L[i] = " | ".join(p)
            j = [i for i, x in enumerate(L) if x.startswith("POS SHA | ")][0]
            L[j] = "POS SHA | %s" % X2.lines_sha([x for x in L if x.startswith("POS | ")])
        elif mod == "default":                   # the registered 621 months to 2026-09: the mock window is refused
            SP.N_ROWS, SP.LAST = 621, "2026-09"
        elif mod == "num":
            i = L.index(sl[60])
            p = sl[60].split(" | ")
            p[5] = "abc"
            L[i] = " | ".join(p)
            j = [i for i, x in enumerate(L) if x.startswith("POS SHA | ")][0]
            L[j] = "POS SHA | %s" % X2.lines_sha([x for x in L if x.startswith("POS | ")])
        write(L)
        if os.path.exists(outcsv):
            os.remove(outcsv)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = SP.main(["x", rep, outcsv])
        refusals.append(rc == 1 and buf.getvalue().startswith("REFUSED") and not os.path.exists(outcsv))
    check("parser refuses (nothing written): a STOP line; a changed POS line (POS SHA); a missing month; a changed "
          "header; no gates line; a non-numeric field; a report that ends early with a consistent SHA; a market twice "
          "in one top six; with the registered defaults (621 months to 2026-09) the shorter mock window",
          all(refusals) and (SP.N_ROWS, SP.LAST) == (621, "2026-09"), refusals)

    # ---- the job in a PC layout: STOP paths
    pins = dict(re.findall(r'"([a-z_0-9]+\.py)": "([0-9a-f]{64})"', src))
    lib0 = os.path.join(REPO, "tools", "bbgq", "lib")
    check("site export v2 job: LIB_SHA pins the repo holdout.py, site_export.py, repairs.py and site_export2.py",
          sorted(pins) == ["holdout.py", "repairs.py", "site_export.py", "site_export2.py"] and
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
    xp = os.path.join(lib, "site_export2.py")
    keep = open(xp, "rb").read()
    open(xp, "ab").write(b"\n# changed\n")
    o4 = job_run()
    open(xp, "wb").write(keep)
    o5 = job_run()
    shutil.copy(REPORT, os.path.join(pc, "results", "gm_holdout_v1.txt"))
    o6 = job_run()
    outs = (o1, o2, o3, o4, o5, o6)
    check("site export v2 job STOPs: no freeze record; a changed one; no marker; a changed site_export2.py (its pin); no "
          "holdout report; with both, the pins, the report and the book reference pass and it stops at the A2 report "
          "(nothing read); no unlock, no POS line anywhere",
          "STOP: lib\\%s not found" % HO.FREEZE_NAME in o1 and "STOP: the freeze record is not the registered one" in o2
          and "STOP: the holdout has not been run" in o3 and "FAIL lib site_export2.py" in o4 and
          "STOP: lib file differs" in o4 and "does not hold the registered holdout report lines" in o5 and
          "PASS lib site_export2.py" in o6 and "PASS holdout report" in o6 and "PASS book reference" in o6 and
          "STOP: the gm_a2_v1 report is not usable" in o6 and
          not any(("SITE EXPORT V2 UNLOCK" in o) or re.search(r"^POS ", o, re.M) for o in outs),
          [o[-300:] for o in outs])
    pyc = [os.path.join(dp, fn) for dp, _d, fs in os.walk(lib) for fn in fs if fn.endswith(".pyc")]
    check("site export v2 job: no .pyc written in lib; the marker in the PC work dir is unchanged by the job",
          not pyc and SE.read_marker(HO.marker_path(pw))[1] == blk, pyc[:3])


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | %s" % (detail,)))
        if not cond:
            fails.append(name)
    run(check)
    print("SITE EXPORT2 SMOKE %s" % ("OK" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
