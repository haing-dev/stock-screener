"""gm_site_export_v3: the DESCRIPTIVE per-market export of the A2-final book for the site v3 (gm/CHANGES.md "Site v3: one
block per rule, per-market decisions and the metrics behind them", item 3, registered 2026-12-03 BEFORE this code), on
the PC. Same unlock approach, pins and gates as gm_site_export_v2 (which stay in force); lib site_export3. The holdout ran
once (2026-11-29) and is SPENT: this job needs its marker to EXIST and never writes one. No verdict.

1. STOP at once if lib\\FREEZE_2026-11-28.json is not the registered freeze record, the holdout marker does not exist,
   results\\gm_holdout_v1.txt does not hold the registered report lines, or a pinned lib file differs (LIB_SHA).
2. Checks (as gm_site_export_v2): gm code and gm\\data = engine_ref.json; freeze items; A2, Core v1 reports; free inputs.
   Sealed part: free arm vs reference; A1 panel rebuilt (registered id); the A2-final book as run (A2 report); its
   structure and the R17 replication; the export's code path (site_export3.config_problems).
3. SITE EXPORT V3 UNLOCK (site_export3.Export3Unlock = site_export.SiteUnlock's checks). Gates as v2: holdout panel = A1
   panel on the design months; unsealed = sealed; window E = 2026-09; the six CRITERION lines; A1 cells end <= 2010-12.
4. Export gates of v2 (identities, book net = series.csv, export = source, single-market class months, split by rule),
   then the NEW gates of item 3: the rebuilt v2 frame has the registered POS SHA (same state as the v2 run); per month
   the printed per-market positions x vol summed by type = the v2 frame's {class}_{rule} and {class}_net (1e-10); trend
   score re-formed from the three readings = the engine's (1e-12); econ score re-formed from the theme readings and the
   sign table = the engine's (1e-9); carry and value scores re-formed from the measures with the engine's rule = the
   engine's (1e-9); sign agreement per rule (printed, not a gate); masked cells per market and no number in a masked
   field; MK lines parsed back = source; the scores re-formed from the PRINTED fields alone (readings, ranks k/n, signs
   of the measures, theme readings) = the printed scores, lines the printed numbers cannot decide counted apart. Any FAIL -> STOP before the first MK line.
5. Prints MKT HEADER + one MKT line per printed market, MK HEADER (with the timing), one MK line per printed month and
   market 1975-01..E, MK SHA, the wall time, SITE EXPORT V3 JOB DONE.
Readings derived from an A1 extension cell print their direction only (vendor rule, site_export3 docstring). No
per-market contribution and no return series other than the three trend readings is printed. Nothing is written
anywhere (no marker, no lib, no work file except what gm_engine.ensure_free_inputs rewrites as in every job). Needs what
gm_site_export_v2 needed + lib\\site_export3.py."""
import os
import sys

sys.dont_write_bytecode = True          # importing the lib modules writes no __pycache__
sys.path[:0] = [os.path.join(os.getcwd(), "lib"), os.path.join(os.getcwd(), "pylib")]

import hashlib  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

import pandas as pd  # noqa: E402

T0 = time.time()
WORK = os.environ.get("BBG_WORK", os.path.join(os.getcwd(), "work"))
FREE = os.path.join(WORK, "free")
LIB = os.path.join(os.getcwd(), "lib")
RES_DIR = os.environ.get("RESULTS_DIR", os.path.join(os.getcwd(), "results"))
print("=== gm_site_export_v3 ===")

LIB_SHA = {"holdout.py": "c5c9e6bccbb87ed9df2bd636d1972bf18700753023602cb8e6fa4d1cd768bae8",
           "site_export.py": "fa29e3fdca1cf89ffe369f99438b26439a10ae83de1739b7a23d978d747f6351",
           "repairs.py": "d7a675ca28a0ebdc4e09bbfe94090e630d566b539de2fea570538dc3323918f3",
           "site_export2.py": "2ce921b3a63c7d86d6bf8da5e6a3275eb15482ad54026f31f2f9d803a75c5b9a",
           "site_export3.py": "a76673a2e094defc7ac3a478949dea221080fe5a5dc3585eaa04d7889219fc4b"}
REPORTS = ("gm_a2_v1.txt", "gm_core_v1.txt", "gm_b2_v1.txt", "gm_postb2_v1.txt")


def frames(e):
    """Exception type and code frames only (no message text); numbers with 3+ decimals scrubbed anyway."""
    tb = traceback.extract_tb(e.__traceback__)[-6:]
    txt = "%s at %s" % (type(e).__name__, " <- ".join("%s:%d %s" % (os.path.basename(f.filename), f.lineno, f.name)
                                                       for f in reversed(tb)))
    import re as _re
    return _re.sub(r"-?\d+\.\d{3,}", "<num>", txt)


def stop(msg):
    print("STOP: " + msg)
    print("=== END === %.0fs" % (time.time() - T0))
    sys.exit(0)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def gate(label, got, want):
    """Reproduction gate: lists of lines equal character for character -> PASS line, else FAIL + STOP."""
    ok = list(got) == list(want) and len(want) > 0
    i = None
    if not ok:
        i = next((k for k, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
    print("%s REPRODUCTION | %s | lines %d | first differing line: %s" % ("PASS" if ok else "FAIL", label, len(want),
                                                                         "none" if ok else i))
    if not ok:
        stop("reproduction failed: %s (no MK line printed)" % label)


def r17_check(lab, dc):
    ok = dc["pos_diff"][0] <= 1e-10 and dc["pos_diff"][1] == 0 and dc["fam_diff"][0] <= 1e-10 and \
        dc["fam_diff"][1] == 0 and dc["ident"] <= 1e-12 and sorted(dc["contrib"]) == sorted(X2.PARTS)
    print("%s R17 REPLICATION | %s | positions re-formed from total x scaler = the engine's: max abs diff %.1e, missing "
          "pattern %d | family positions = the engine's fam_pos: max abs diff %.1e, missing pattern %d | sum of terms - "
          "net: max abs %.1e | parts %s" % ("PASS" if ok else "FAIL", lab, dc["pos_diff"][0], dc["pos_diff"][1],
                                            dc["fam_diff"][0], dc["fam_diff"][1], dc["ident"],
                                            ", ".join(sorted(dc["contrib"]))))
    if not ok:
        stop("the replicated scaler or family split does not match the engine (%s)" % lab)


def single_market_months(bk, first, last):
    """{class: [(month, market)]}: months first..last in which exactly ONE market of the class earns (a non-zero
    position set at t - 1 and an earned return in t), so c_<class> of that month is that market's own contribution."""
    pos = bk["pos"]
    RE = bk["R_earn"].reindex(index=pos.index, columns=pos.columns)
    live = pos.shift(1).fillna(0).ne(0) & RE.notna()
    out = {}
    for c, _pre in X2.CLASSES:
        cols = X2.cols_of(pos.columns, c)
        n = live[cols].sum(axis=1)
        out[c] = [(t, str(live.loc[t, cols].idxmax())) for t in n.index[(n == 1).values] if first <= t <= last]
    return out


def single_gate(bk_s, bk_h, E, added):
    """Addendum (1) of the Site v2 entry: single-market class months are printed (class, count, span, market keys) and
    allowed only in design months on free-data returns. -> True when none lies after 2010-12 and none lies inside an
    A1 return extension of its market (cells ("R", market), first..last plus one month)."""
    sm_s = single_market_months(bk_s, X2.START, X2.DESIGN_END)
    sm_h = single_market_months(bk_h, X2.DESIGN_END + 1, pd.Period(str(E), "M"))
    late, ext = sum(len(v) for v in sm_h.values()), 0
    for c, _pre in X2.CLASSES:
        rows = sm_s[c] + sm_h[c]
        for t, m in sm_s[c]:
            a = added.get(("R", m))
            if a is not None and pd.Period(str(a[0]), "M") <= t <= pd.Period(str(a[1]), "M") + 1:
                ext += 1
        print("SINGLE-MARKET CLASS MONTHS | %s | %d | %s | %s" % (
            c, len(rows), ("%s..%s" % (rows[0][0], rows[-1][0])) if rows else "-",
            ", ".join(sorted({m for _t, m in rows})) or "-"))
    ok = late == 0 and ext == 0
    print("%s SINGLE-MARKET CLASS MONTHS GATE | after 2010-12: %d | inside an A1 return extension of the market: %d | "
          "allowed: design months on free-data returns only" % ("PASS" if ok else "FAIL", late, ext))
    return ok


def split_gate(lab, R, D, S, cfg, bk, mf, need):
    """Addendum (2): where the engine's positions equal total x scaler (no cap bound, 1e-14), the caps term of the month
    they earn in is 0 and, in the decision month, each class total equals the sum of its four parts (1e-12). need: at
    least one such earning month must exist."""
    total, _by, s, _vol, _act = RP.book_scaler(R, cfg, D, S)
    pos = bk["pos"]
    dev = (pos - total.mul(s, axis=0).reindex(index=pos.index, columns=pos.columns)).abs().max(axis=1)
    unc = (dev < 1e-14) & pos.notna().any(axis=1)
    u_dec = unc.reindex(mf.index, fill_value=False)
    u_ern = (unc.astype(float).shift(1).fillna(0.0) > 0.5).reindex(mf.index, fill_value=False) & mf["gross"].notna()
    m1 = float(mf.loc[u_ern, "caps"].abs().max()) if u_ern.any() else 0.0
    m2 = 0.0
    if u_dec.any():
        for c, _pre in X2.CLASSES:
            d = mf.loc[u_dec, "%s_net" % c] - mf.loc[u_dec, ["%s_%s" % (c, p) for p in X2.PARTS]].sum(axis=1)
            m2 = max(m2, float(d.abs().max()))
    ok = m1 <= 1e-12 and m2 <= 1e-12 and (int(u_ern.sum()) > 0 or not need)
    print("%s SPLIT BY RULE | %s | months whose positions were not capped: decision %d, earning %d | max |caps| there "
          "%.1e | max |class total - sum of its four parts| there %.1e | tolerance 1e-12" % (
              "PASS" if ok else "FAIL", lab, int(u_dec.sum()), int(u_ern.sum()), m1, m2))
    return ok


# ---- 1. freeze record, marker (must exist), holdout report, lib pins
try:
    import holdout as HO
    FREEZE = os.path.join(LIB, HO.FREEZE_NAME)
    if not os.path.exists(FREEZE):
        stop("lib\\%s not found" % HO.FREEZE_NAME)
    fs = sha(FREEZE)
    print("%s freeze record lib\\%s | sha256 %s | registered %s" % ("PASS" if fs == HO.FREEZE_SHA else "FAIL",
                                                                   HO.FREEZE_NAME, fs[:16], HO.FREEZE_SHA[:16]))
    if fs != HO.FREEZE_SHA:
        stop("the freeze record is not the registered one (nothing read)")
    if not os.path.exists(HO.marker_path(WORK)):
        stop("the holdout has not been run: marker work\\%s not found" % os.path.basename(HO.marker_path(WORK)))
    print("PASS holdout marker work\\%s present (holdout spent)" % os.path.basename(HO.marker_path(WORK)))
    fr = json.load(open(FREEZE, encoding="utf-8"))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("freeze check failed: %s" % frames(e))

try:
    badl = []
    for n, want_sha in sorted(LIB_SHA.items()):
        p = os.path.join(LIB, n)
        got = sha(p) if os.path.exists(p) else "missing"
        print("%s lib %s | sha256 %s | registered %s" % ("PASS" if got == want_sha else "FAIL", n, got[:16],
                                                       want_sha[:16]))
        badl += [n] if got != want_sha else []
    if badl:
        stop("lib file differs from the registered build: %s" % ", ".join(badl))
    import site_export as SE
    hrep = os.path.join(RES_DIR, "gm_holdout_v1.txt")
    blk = SE.report_block(hrep) if os.path.exists(hrep) else []
    okb = len(blk) == SE.REPORT_LINES_N and HO.lines_sha(blk) == SE.REPORT_LINES_SHA
    print("%s holdout report results\\gm_holdout_v1.txt | lines %d | sha256 %s | registered %s" % (
        "PASS" if okb else "FAIL", len(blk), HO.lines_sha(blk)[:16], SE.REPORT_LINES_SHA[:16]))
    if not okb:
        stop("results\\gm_holdout_v1.txt does not hold the registered holdout report lines")
    import repairs as RP
    import site_export2 as X2
    import site_export3 as X3
    ref_book = X2.book_reference()
    print("PASS book reference | site_export2.BOOK_REF sha256 %s = pinned | months %d (%s..%s) | from "
          "gm/site_data/series.csv sha256 %s" % (X2.BOOK_REF_SHA[:16], len(ref_book), ref_book.index[0],
                                                 ref_book.index[-1], X2.SERIES_CSV_SHA[:16]))
    import postb2 as PS
    import b2_batch as B2
    import diag_a2 as DG
    import a2_batch as A2
    import a1_panel as A1
    import bbgdata
    import bbg_panel
    import gm_engine as GE
    from gm import config as CF
    print("%s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | engine %s | %s" % (
        X3.VERSION, X2.VERSION, RP.VERSION, SE.VERSION, HO.VERSION, DG.VERSION, A2.VERSION, A1.VERSION, bbgdata.VERSION,
        bbg_panel.VERSION, GE.VERSION, CF.ENGINE_VERSION, ", ".join("%s %s" % kv for kv in GE.lib_versions().items())))
    ref = json.load(open(os.path.join(LIB, "engine_ref.json"), encoding="utf-8"))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("setup failed: %s" % frames(e))

# ---- 2. checks against the freeze record (as gm_repairs_v1; the card inputs are not needed and not read)
found = {}
try:
    import gm
    gm_dir = os.path.dirname(os.path.abspath(gm.__file__))
    here = GE.gm_code_hashes(gm_dir)
    want = ref["code"]["gm_files_sha256"]
    bad = sorted(k for k in set(here) | set(want) if here.get(k) != want.get(k))
    print("%s gm code vs reference | %d files | differing or missing: %s" % ("PASS" if not bad else "FAIL", len(want),
                                                                            ", ".join(bad) or "none"))
    if bad:
        stop("the gm code on the PC is not the registered engine")
    gdh = GE.gm_data_hashes(gm_dir)
    okd = gdh == ref["code"].get("gm_data_sha256", {})
    print("%s gm\\data vs reference | %d files" % ("PASS" if okd else "FAIL", len(gdh)))
    if not okd:
        stop("lib\\gm\\data differs from the registered reference")
    found["gm_files"] = here
    found["engine_ref_sha"] = sha(os.path.join(LIB, "engine_ref.json"))
    found["engine"] = CF.ENGINE_VERSION
    found["cfg"] = {"BASE": CF.cfg_hash(CF.BASE), "CANDIDATE": CF.cfg_hash(CF.CANDIDATE),
                    "A1_INCUMBENT": CF.cfg_hash(CF.A1_INCUMBENT), "A2_CHALLENGER": CF.cfg_hash(CF.A2_CHALLENGER)}
    found["judged"] = CF.cfg_hash(CF.A1_INCUMBENT)
    if CF.A1_INCUMBENT["name"] != HO.FINAL_NAME:
        stop("A1_INCUMBENT is not %s" % HO.FINAL_NAME)
    for n in sorted(list(fr["lib_sha256_existing"]) + list(fr["lib_sha256_lseg_code_imported_not_read"])):
        p = os.path.join(LIB, n)
        found["lib:" + n] = sha(p) if os.path.exists(p) else "missing"
    dg, nrow, _lines = DG.trial_rows_digest(os.path.join(gm_dir, "trials.csv"))
    found["trial_digest"], found["trial_rows"] = dg, nrow
    for r in REPORTS:
        p = os.path.join(RES_DIR, r)
        found["report:" + r] = PS.lines_sha(p) if os.path.exists(p) else "missing"
    facts, why = DG.a2_facts(os.path.join(RES_DIR, "gm_a2_v1.txt"))
    print("%s A2 report gm_a2_v1.txt: %s" % ("PASS" if facts else "FAIL", why))
    if not facts:
        stop("the gm_a2_v1 report is not usable (%s)" % why)
    okk, why = B2.core_facts(os.path.join(RES_DIR, "gm_core_v1.txt"))
    print("%s report gm_core_v1.txt: %s" % ("PASS" if okk else "FAIL", why))
    if not okk:
        stop("the gm_core_v1 report is not usable (%s)" % why)
    store = A1.Store(WORK)
    found["bbg_lock"] = store.lock_id
    st = GE.ensure_free_inputs(FREE)
    if st["manifest"] is None:
        stop("work\\free\\gm_free_inputs.zip not found")
    same_, how = GE.inputs_match(st["manifest"], ref)
    digest = GE.original_digest(st["manifest"])
    print("%s free inputs | %d files | not matching the manifest %d | %s %s the reference | digest %s" % (
        "PASS" if (same_ and not st["bad"]) else "FAIL", len(st["manifest"]["files"]), len(st["bad"]), how,
        "match" if same_ else "DO NOT MATCH", digest[:16]))
    if st["bad"] or not same_:
        stop("free inputs differ from the reference")
    found["free_digest"] = digest
    mism = HO.check_freeze(fr, found)
    print("%s freeze items | %d checked | differing: %s" % ("PASS" if not mism else "FAIL", len(found),
                                                           ", ".join(x[0] for x in mism) or "none"))
    if mism:
        stop("%d item(s) differ from the freeze record (nothing after 2010 read)" % len(mism))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("checks failed: %s" % frames(e))

# ---- 3. sealed design part
try:
    t = time.time()
    M = GE.setup(FREE)
    free = A1.free_inputs(M)
    fr_rows = A1.check_free_vs_ref(free, ref)
    for r in fr_rows:
        print("%s free arm vs reference | %s | n %d | missing %d | max abs diff %.1e" % (
            "PASS" if r["pass"] else "FAIL", r["item"], r["n"], r["missing"], r["maxdiff"]))
    if not all(r["pass"] for r in fr_rows):
        stop("the free arm differs from the reference engine path")
    rows, _rep = A1.evaluate(store, free)
    a1 = A1.build(store, free, (1, 2, 3), rows, M, digest)
    A1.assert_extension_only(free, a1)
    ok = a1["panel_id"] == fr["data"]["a1_panel_id"]
    print("%s A1 PANEL ID %s | freeze record %s | extension cells %d groups" % (
        "PASS" if ok else "FAIL", a1["panel_id"], fr["data"]["a1_panel_id"], len(a1["added"])))
    if not ok:
        stop("the rebuilt A1 panel is not the frozen one")
    from gm import execution as EX
    from gm import seal as SL
    Rs, Ds, Ss, gs = SL.cut_inputs(SL.resolve(SL.DESIGN), a1["R"], free["D"], a1["S"], free["gspc"])
    days = EX.nyse_days(gspc=gs)
    J = CF.A1_INCUMBENT
    bk_s = DG.as_run(Rs, Ds, Ss, days, J, facts, print)
    sp = X2.structure_problems(bk_s, J)
    print("%s BOOK STRUCTURE | sealed run | markets %d in eq / bd+st / fx / cm (+ sp_* holding nothing) | families %s | "
          "problems %d" % ("PASS" if not sp else "FAIL", len(bk_s["pos"].columns), ", ".join(sorted(bk_s["fam_pos"])),
                           len(sp)))
    if sp:
        stop("book structure: %s" % "; ".join(sp))
    cp = X3.config_problems(J)
    print("%s EXPORT CODE PATH | %s | sign trend 1/3/12 without spot, averaged econ score, equal weights in a class, no "
          "grid / delay / scenario limit | problems %d" % ("PASS" if not cp else "FAIL", J["name"], len(cp)))
    if cp:
        stop("the config is not the code path of this export: %s" % "; ".join(cp))
    dc_s = RP.decompose(Rs, J, Ds, Ss, bk_s)
    r17_check("sealed design run", dc_s)
    print("sealed design part %.0fs" % (time.time() - t))
except SystemExit:
    raise
except DG.AsRunMismatch:
    stop("the A2-final book does not reproduce the A2 report (nothing after 2010 read)")
except Exception as e:  # noqa: BLE001
    stop("sealed design part failed: %s" % frames(e))

# ---- 4. unlock, identities, holdout reproduction gate
try:
    tok = X3.Export3Unlock(FREEZE, WORK, print)
except (HO.FreezeMismatch, SE.MarkerMissing, SE.MarkerMismatch) as e:
    stop("unlock refused: %s" % type(e).__name__)
except Exception as e:  # noqa: BLE001
    stop("unlock failed: %s" % frames(e))
try:
    t = time.time()
    h = HO.build(M, a1, tok)
    pid = HO.panel_identity(h, a1)
    for lab, ok, n, mx, nm_ in pid:
        print("%s HOLDOUT PANEL = A1 PANEL (1975-01..2010-12) | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
            "PASS" if ok else "FAIL", lab, n, mx, nm_))
    if not all(r[1] for r in pid):
        stop("the holdout panel differs from the A1 panel on the design months")
    bk_h = X3.run_open(h, J, tok)
    vs = bk_s["vol"].reindex(index=bk_s["pos"].index, columns=bk_s["pos"].columns)
    vh = bk_h["vol"].reindex(index=bk_h["pos"].index, columns=bk_h["pos"].columns)
    ids = [("A2-final book net k = 1 (<= 2010-11)",) + HO.same(bk_h["net"], bk_s["net"], HO.K1_CMP_END),
           ("A2-final book positions (<= 2010-12)",) + HO.same(bk_h["pos"], bk_s["pos"], HO.DESIGN_END),
           ("A2-final book position x volatility (<= 2010-12)",) + HO.same(bk_h["pos"] * vh, bk_s["pos"] * vs,
                                                                         HO.DESIGN_END)]
    for f in sorted(set(bk_s["fam_pos"]) | set(bk_h["fam_pos"])):
        a_, b_ = bk_h["fam_pos"].get(f), bk_s["fam_pos"].get(f)
        ids.append(("A2-final book family positions %s (<= 2010-12)" % f,) + (
            HO.same(a_, b_, HO.DESIGN_END) if a_ is not None and b_ is not None else (False, 0, float("inf"), -1)))
    for lab, ok, n, mx, nm_ in ids:
        print("%s UNSEALED = SEALED (design months) | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
            "PASS" if ok else "FAIL", lab, n, mx, nm_))
    if not all(r[1] for r in ids):
        stop("the unsealed run differs from the sealed run on the design months")
    sp = X2.structure_problems(bk_h, J)
    print("%s BOOK STRUCTURE | holdout run | problems %d" % ("PASS" if not sp else "FAIL", len(sp)))
    if sp:
        stop("book structure (holdout run): %s" % "; ".join(sp))
    win = HO.window_end(h, bk_h["net"])
    okw = not win["problems"] and win["E"] == X2.E_REG
    print("%s window rule | E = registered %s | months %d" % ("PASS" if okw else "FAIL", X2.E_REG, win.get("n", 0)))
    if not okw:
        stop("window: E is not %s or the rule stops" % X2.E_REG)
    E = win["E"]
    gate("gm_holdout_v1 CRITERION lines of the A2-final book (k = 1, net, 2011-01..%s)" % E,
         RP.criterion_lines(bk_h["net"], h["R"]["eq_us_spx"], E), [x for x in blk if x.startswith("CRITERION ")])
    late = [k for k, v in a1["added"].items() if pd.Period(str(v[1]), "M") > HO.DESIGN_END]
    print("%s A1 extension cells all end <= 2010-12 (holdout months of the panel are free data) | late %d" % (
        "PASS" if not late else "FAIL", len(late)))
    if late:
        stop("an A1 extension cell lies after 2010-12")
    dc_h = RP.decompose(h["R"], J, h["D"], h["S"], bk_h)
    r17_check("holdout run", dc_h)
    print("unlocked part %.0fs" % (time.time() - t))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("unlocked part failed: %s (no MK line printed)" % frames(e))

# ---- 5. the export and its gates
try:
    mf_s, mf_h = X2.month_frame(bk_s, dc_s), X2.month_frame(bk_h, dc_h)
    mf_s_v2, mf_h_v2 = mf_s[0], mf_h[0]
    frm, tops = X2.splice(mf_s, mf_h, E)
    ic = X2.identity_checks(frm)
    oki = X2.identities_ok(ic)
    print("%s MONTHLY IDENTITIES | months with a return %d | max |c_eq + c_bd + c_fx + c_cm - gross| %.1e | max |p_trend "
          "+ p_carry + p_value + p_econ + caps - costs - net| %.1e | tolerance %.0e | missing-pattern %d" % (
              "PASS" if oki else "FAIL", ic["class"][0], ic["class"][1], ic["parts"][1], X2.ID_TOL, ic["missing"]))
    bg = X2.book_gate(frm["net"], ref_book)
    okg = bg[0] and bg[1] == X2.N_MONTHS and len(frm) == X2.N_MONTHS
    print("%s BOOK NET = gm/site_data/series.csv book | months %d (1975-01..%s) | max abs diff %.1e | tolerance %.0e | "
          "missing-pattern %d" % ("PASS" if okg else "FAIL", bg[1], E, bg[2], X2.REF_TOL, bg[3]))
    sl = X2.pos_lines(frm, tops, E)
    px, ptops, per = X2.parse_lines(sl)
    eq = X2.export_equal(frm, tops, px, ptops)
    nd, nh = per.count("design"), per.count("holdout")
    print("%s EXPORT = SOURCE | months %d (design %d, holdout %d, live %d) | cells %d | max abs diff %.1e (4-decimal "
          "fields), %.1e (6-decimal fields) | mismatches %d" % ("PASS" if eq[0] else "FAIL", len(per), nd, nh,
                                                                per.count("live"), eq[1], eq[2], eq[3], eq[4]))
    oks = single_gate(bk_s, bk_h, E, a1["added"])
    okp = split_gate("sealed design run", Rs, Ds, Ss, J, bk_s, mf_s[0], True)
    okp = split_gate("holdout run", h["R"], h["D"], h["S"], J, bk_h, mf_h[0], False) and okp
    if not (oki and okg and eq[0] and nd == X2.N_DESIGN and nh == X2.N_HOLDOUT and oks and okp):
        stop("the export gates fail (no MK line printed)")
    print("PASS SITE EXPORT V2 GATES | all")
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("export failed: %s (no MK line printed)" % frames(e))

# ---- 6. the per-market export of site v3 and its gates (gm/CHANGES.md 'Site v3' item 3)
try:
    t = time.time()
    v2sha = X2.lines_sha(sl)
    ok1 = v2sha == X3.V2_POS_SHA
    print("%s V2 FRAME = V2 RUN | POS SHA of the rebuilt v2 lines %s | registered %s" % (
        "PASS" if ok1 else "FAIL", v2sha[:16], X3.V2_POS_SHA[:16]))
    import contextlib
    import io
    with GE.Cut(M, A1.SEAL), contextlib.redirect_stdout(io.StringIO()):
        th_s = X3.econ_readings(M["G"].themes, Rs)
    th_s = SL.cut_inputs(SL.resolve(SL.DESIGN), th_s)
    th_h = X3.econ_readings_open(M, h, tok)
    from gm import book as GB
    from gm.bloomberg import ALT_COMMOD
    mf_s = X3.market_frame(GB, None, bk_s, Rs, J, Ds, Ss, a1["added"], th_s)
    mf_h = X3.market_frame(GB, None, bk_h, h["R"], J, h["D"], h["S"], a1["added"], th_h)
    oks = ok1
    for lab, mf, a_, b_, v2f in (("sealed design run", mf_s, X3.START, X3.DESIGN_END, mf_s_v2),
                                 ("holdout run", mf_h, X3.START, pd.Period(str(E), "M"), mf_h_v2)):
        dv = RP.max_abs_diff(mf["vol_fp"].reindex(index=mf["vol"].index, columns=mf["vol"].columns), mf["vol"])
        alt = sorted({k for bl in mf["blocks"].values() for cols in bl.values() for k in cols if k in ALT_COMMOD})
        ok = dv[0] == 0 and dv[1] == 0 and not alt
        print("%s SCORE SOURCE | %s | family_positions' volatility = the book's: max abs diff %.1e, missing pattern %d | "
              "alternative commodities in a block: %s" % ("PASS" if ok else "FAIL", lab, dv[0], dv[1],
                                                          ", ".join(alt) or "none"))
        g2 = X3.gate_sums(mf, v2f, a_, b_)
        print("%s PER-MARKET SUMS = V2 FRAME | %s | months %d | max |sum by type of printed rule / book position x vol - "
              "v2 {class}_{rule} / {class}_net| %.1e | months with lines where the v2 frame is empty %d | tolerance "
              "%.0e" % ("PASS" if g2[0] else "FAIL", lab, g2[1], g2[2], g2[3], X3.SUM_TOL))
        g3 = X3.gate_trend(mf, a_, b_)
        print("%s TREND SCORE = READINGS | %s | cells %d | max |mean of the signs of r1 r3 r12 - engine score| %.1e | max "
              "|gm.book.trend_signal - engine score| %.1e | engine score without readings %d | tolerance %.0e" % (
                  "PASS" if g3[0] else "FAIL", lab, g3[1], g3[2], g3[3], g3[4], X3.TREND_TOL))
        g4 = X3.gate_econ(mf, a_, b_)
        print("%s ECON SCORE = THEME READINGS | %s | cells %d | max |mean of sign x tanh(z / 2) - engine score| %.1e | "
              "max |S['E'] - engine score| %.1e | engine score without readings %d | tolerance %.0e" % (
                  "PASS" if g4[0] else "FAIL", lab, g4[1], g4[2], g4[3], g4[4], X3.ECON_TOL))
        g5 = X3.gate_carry_value(mf, a_, b_)
        print("%s CARRY / VALUE SCORE = MEASURES | %s | %s | tolerance %.0e" % (
            "PASS" if g5[0] else "FAIL", lab, " | ".join("%s: cells %d, max abs diff %.1e, engine score without "
                                                         "measure %d" % ((r_,) + v) for r_, v in sorted(g5[1].items())),
            X3.CV_TOL))
        for r_, (n_, sh_) in X3.sign_agreement(mf, a_, b_).items():
            print("SIGN AGREEMENT (not a gate) | %s | %s | market-months with both non-zero %d | same sign %.4f" % (
                lab, r_, n_, sh_))
        oks = oks and ok and g2[0] and g3[0] and g4[0] and g5[0]
    E_ = pd.Period(str(E), "M")
    rows = X3.splice(X3.long_rows(mf_s, X3.START, X3.DESIGN_END, lambda p: X2.period_of(p, E_)),
                     X3.long_rows(mf_h, X3.DESIGN_END + 1, E_, lambda p: X2.period_of(p, E_)))
    ml = X3.mk_lines(rows)
    pr = X3.parse_lines(ml)
    eq3 = X3.export_equal(rows, pr)
    months = sorted({x[0] for x in rows})
    okm = bool(rows) and months[0] >= X3.START and months[-1] == E_
    print("%s EXPORT = SOURCE (MK) | lines %d | months %d (%s..%s) | markets %d | cells %d | max abs diff %.1e "
          "(4-decimal fields), %.1e (6-decimal fields) | mismatches %d" % (
              "PASS" if eq3[0] and okm else "FAIL", len(ml), len(months), months[0] if months else "-",
              months[-1] if months else "-", len({x[2] for x in rows}), eq3[1], eq3[2], eq3[3], eq3[4]))
    pf = X3.printed_form(pr)
    okf = X3.printed_ok(pf)
    print("%s SCORES FROM THE PRINTED FIELDS | %s | tolerances %s" % (
        "PASS" if okf else "FAIL", " | ".join("%s: lines compared %d, differing %d, not decidable from the printed numbers "
                                              "%d" % ((r_,) + v) for r_, v in pf.items()),
        ", ".join("%s %.0e" % kv for kv in X3.PRINTED_TOL.items())))
    mc = X3.masked_counts(rows)
    for k_ in sorted(mc):
        print("MASKED | %s | months %d" % (k_, mc[k_]))
    gl_ = X3.gate_lines(pr, mf_s_v2, mf_h_v2, X3.START, E_)
    print("%s LINES = V2 FRAME (MK) | months %d | cells %d | max |sum of the printed book / rule fields by type of "
          "market - v2 {class}_net / {class}_{rule}| %.1e | failures %d | tolerance %.0e x lines summed" % (
              "PASS" if gl_[0] else "FAIL", gl_[1], gl_[2], gl_[3], gl_[4], X3.LINES_TOL))
    nrisk = X3.risk_masked(rows)
    print("%s NO MASKED RISK READING | lines with a masked risk reading %d" % ("PASS" if nrisk == 0 else "FAIL", nrisk))
    leaks = X3.masked_leaks(rows, pr)
    print("%s MASKED FIELDS PRINT A DIRECTION ONLY | markets with a masked reading %d | market-months %d | numbers in a "
          "masked field %d" % ("PASS" if leaks == 0 else "FAIL", len(mc), sum(mc.values()), leaks))
    has_e = {x[2] for x in rows if x[3]["s_econ"] == x[3]["s_econ"]}
    mrows = X3.market_table(sorted({x[2] for x in rows}, key=list(bk_h["pos"].columns).index), has_e)
    if not (oks and eq3[0] and okm and leaks == 0 and okf and gl_[0] and nrisk == 0):
        stop("the site export v3 gates fail (no MK line printed)")
    print("PASS SITE EXPORT V3 GATES | all | %.0fs" % (time.time() - t))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("site export v3 failed: %s (no MK line printed)" % frames(e))

# ---- 7. the lines (gm/CHANGES.md 'Site v3' item 3: per market, positions x vol, scores, the inputs behind them)
print("--- SITE EXPORT V3 (descriptive, gm/CHANGES.md 'Site v3: one block per rule, per-market decisions and the metrics "
      "behind them' item 3): the A2-final book as run, k = 1; design rows = the sealed design run, holdout rows = the "
      "holdout run; no verdict")
print(X3.MKT_HEADER)
for x in X3.mkt_lines(mrows):
    print(x)
print(X3.HEADER)
for x in ml:
    print(x)
print("MK SHA | %s" % X3.lines_sha(ml))
print("wall time %.0fs" % (time.time() - T0))
print("SITE EXPORT V3 JOB DONE")
print("=== END === %.0fs" % (time.time() - T0))
