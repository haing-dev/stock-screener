"""gm_site_export_v1: the DESCRIPTIVE export of the frozen books' monthly k = 1 net returns for the password site
(gm/CHANGES.md "Site export (descriptive, after the spent holdout)", registered 2026-12-01 BEFORE this code), on the PC.
The holdout ran once (2026-11-29) and is spent; this job needs its marker to EXIST and never writes one. No verdict.

1. STOP at once if lib\\FREEZE_2026-11-28.json is not the registered freeze record, or the holdout's marker
   work\\holdout_done_<freeze sha256>.txt does not exist (nothing to export), or results\\gm_holdout_v1.txt does not hold
   the registered report lines.
2. Checks (else STOP, nothing after 2010 read): as the holdout job (gm code and data = engine_ref.json; lib pins
   holdout.py and site_export.py; the freeze items: configs, engine, lib files, trial digest, the A2 / Core v1 / B2 /
   post-B2 reports, LOCK_v2, LOCK_CARD_v1, free inputs).
3. Sealed design part: free arm vs reference; A1 panel rebuilt (registered id); the A2-final book as run; BASE k = 1;
   the four pods alone; the four card rules = the B2 report; holdout.card4_r1 on the sealed view = b2_batch.
4. SITE EXPORT UNLOCK (site_export.SiteUnlock: freeze sha256 registered AND marker present with the registered report
   lines). Gates (PASS / FAIL and counts only): holdout panel = A1 panel on the design months; unsealed = sealed on the
   design months (book, BASE, four cards, four pods); window E = 2026-09; vendor gates; REPRODUCTION: the holdout
   report recomputed = the marker body = the report file, line by line.
5. Export: the spliced frame (design rows sealed, holdout rows unsealed), 8-decimal SERIES lines, parsed back = source;
   the holdout report lines recomputed FROM THE PARSED EXPORT = the report; A2 BOOK / POD / P4 and B2 card POD lines
   from the parsed export = the A2 / B2 reports. Any FAIL -> STOP, no SERIES line.
6. Prints SERIES HEADER, one SERIES line per month 1975-01..E, SERIES SHA, SITE EXPORT JOB DONE.
Nothing is written anywhere (no marker, no lib, no work file except what gm_engine.ensure_free_inputs rewrites as in every
job). Needs what gm_holdout_v1 needed + lib\\site_export.py + results\\gm_holdout_v1.txt + the marker."""
import os
import sys

sys.dont_write_bytecode = True          # importing the lib modules writes no __pycache__
sys.path[:0] = [os.path.join(os.getcwd(), "lib"), os.path.join(os.getcwd(), "pylib")]

import hashlib  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
import zipfile  # noqa: E402

T0 = time.time()
WORK = os.environ.get("BBG_WORK", os.path.join(os.getcwd(), "work"))
FREE = os.path.join(WORK, "free")
LIB = os.path.join(os.getcwd(), "lib")
print("=== gm_site_export_v1 ===")

LIB_SHA = {"holdout.py": "c5c9e6bccbb87ed9df2bd636d1972bf18700753023602cb8e6fa4d1cd768bae8",
           "site_export.py": "fa29e3fdca1cf89ffe369f99438b26439a10ae83de1739b7a23d978d747f6351"}
CARD_ZIP = os.path.join(FREE, "gm_card_inputs.zip")      # LOCK_CARD_v1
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


RES_DIR = os.environ.get("RESULTS_DIR", os.path.join(os.getcwd(), "results"))

# ---- 1. freeze record, marker (must exist), holdout report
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
        stop("the holdout has not been run: marker work\\%s not found; nothing to export" %
             os.path.basename(HO.marker_path(WORK)))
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
    blk = SE.report_block(os.path.join(RES_DIR, "gm_holdout_v1.txt")) if os.path.exists(
        os.path.join(RES_DIR, "gm_holdout_v1.txt")) else []
    okb = len(blk) == SE.REPORT_LINES_N and HO.lines_sha(blk) == SE.REPORT_LINES_SHA
    print("%s holdout report results\\gm_holdout_v1.txt | lines %d | sha256 %s | registered %s" % (
        "PASS" if okb else "FAIL", len(blk), HO.lines_sha(blk)[:16], SE.REPORT_LINES_SHA[:16]))
    if not okb:
        stop("results\\gm_holdout_v1.txt does not hold the registered holdout report lines")
    import postb2 as PS
    import b2_batch as B2
    import diag_preb as DP
    import card_inputs as CIN
    import diag_a2 as DG
    import a2_batch as A2
    import a1_panel as A1
    import bbgdata
    import bbg_panel
    import gm_engine as GE
    import lsegdata as LD
    import lseg_rules as LR
    from gm import config as CF
    print("%s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | engine %s | %s" % (
        SE.VERSION, HO.VERSION, PS.VERSION, B2.VERSION, DP.VERSION, CIN.VERSION, DG.VERSION, A2.VERSION, A1.VERSION,
        bbgdata.VERSION, bbg_panel.VERSION, GE.VERSION, LD.VERSION, LR.VERSION, CF.ENGINE_VERSION,
        ", ".join("%s %s" % kv for kv in GE.lib_versions().items())))
    ref = json.load(open(os.path.join(LIB, "engine_ref.json"), encoding="utf-8"))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("setup failed: %s" % frames(e))

# ---- 2. checks against the freeze record (as the holdout job)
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
    b2f, why = PS.b2_report_facts(os.path.join(RES_DIR, "gm_b2_v1.txt"))
    print("%s report gm_b2_v1.txt: %s" % ("PASS" if b2f else "FAIL", why))
    if not b2f:
        stop("the gm_b2_v1 report is not usable (%s)" % why)
    A2_LINES = open(os.path.join(RES_DIR, "gm_a2_v1.txt"), encoding="utf-8", errors="replace").read().splitlines()
    B2_LINES = open(os.path.join(RES_DIR, "gm_b2_v1.txt"), encoding="utf-8", errors="replace").read().splitlines()
    store = A1.Store(WORK)
    found["bbg_lock"] = store.lock_id
    if not os.path.exists(CARD_ZIP):
        stop("work\\free\\gm_card_inputs.zip not found (LOCK_CARD_v1)")
    with zipfile.ZipFile(CARD_ZIP) as z:
        card_files = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
    try:
        CI_ = CIN.Inputs(card_files)
    except CIN.CardInputsError as e:
        print("FAIL card inputs: %s" % type(e).__name__)
        stop("the card inputs zip is not LOCK_CARD_v1")
    found["card_lock"] = CI_.lock_id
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
    from gm import book as BK
    from gm import execution as EX
    from gm import seal as SL
    from gm import stats as ST
    R, D, S, gspc = SL.cut_inputs(SL.resolve(SL.DESIGN), a1["R"], free["D"], a1["S"], free["gspc"])
    days = EX.nyse_days(gspc=gspc)
    bk_s = DG.as_run(R, D, S, days, CF.A1_INCUMBENT, facts, print)
    sealed = {"judged": {"pos": bk_s["pos"], "net_k1": bk_s["net"],
                         "net_k0": DG._quiet(BK.run, R, cfg=CF.A1_INCUMBENT, daily=D, S=S)["net"]}}
    b1 = DG.book_k1(R, D, S, days, CF.BASE)
    sealed["BASE"] = {"pos": b1["pos"], "net_k1": b1["net"], "net_k0": DG._quiet(BK.run, R, cfg=CF.BASE, daily=D,
                                                                                   S=S)["net"]}
    pods_s = SE.pods_sealed(R, D, S, days, CF.A1_INCUMBENT)
    inp_s = HO.card_view_sealed(R, D, gspc, CI_, days)
    rules_s = DG._quiet(B2.card_rules, inp_s)
    card_s, badc = {}, []
    for n in HO.CARDS:
        r_ = B2.rule_run(rules_s[n], inp_s)
        f, _m = B2.f0_b2(rules_s[n], r_)
        sr = round(ST.sharpe(r_["net"]), 2)
        w = b2f[n]
        okf = (f["held"], f["episodes"]) == (w["held"], w["episodes"]) and abs(sr - w["sr"]) < 5e-3 and \
            len(r_["net"]) == w["months"]
        print("%s B2 AS RUN | %s | held months %d | episodes %d | months %d" % (
            "PASS" if okf else "FAIL", n, f["held"], f["episodes"], len(r_["net"])))
        badc += [] if okf else [n]
        card_s[n] = r_["net"]
    c4 = HO.card4_r1(inp_s)["net"]
    ok4 = HO.same(c4.loc[c4.index >= HO.DESIGN_START], card_s["card 4 R1"], HO.DESIGN_END)
    print("%s holdout.card4_r1 on the sealed view = b2_batch card 4 R1 | months %d | max abs diff %.1e | missing-pattern "
          "%d" % ("PASS" if ok4[0] else "FAIL", ok4[1], ok4[2], ok4[3]))
    if badc or not ok4[0]:
        stop("the card rules do not reproduce B2 (nothing after 2010 read)")
    print("sealed design part %.0fs" % (time.time() - t))
except SystemExit:
    raise
except DG.AsRunMismatch:
    stop("the A2-final book does not reproduce the A2 report (nothing after 2010 read)")
except Exception as e:  # noqa: BLE001
    stop("sealed design part failed: %s" % frames(e))

# ---- 4. unlock, identities, reproduction of the holdout report
try:
    tok = SE.SiteUnlock(FREEZE, WORK, print)
except (HO.FreezeMismatch, SE.MarkerMissing, SE.MarkerMismatch) as e:
    stop("unlock refused: %s" % type(e).__name__)
try:
    t = time.time()
    h = HO.build(M, a1, tok)
    pid = HO.panel_identity(h, a1)
    for lab, ok, n, mx, nm in pid:
        print("%s HOLDOUT PANEL = A1 PANEL (1975-01..2010-12) | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
            "PASS" if ok else "FAIL", lab, n, mx, nm))
    if not all(r[1] for r in pid):
        stop("the holdout panel differs from the A1 panel on the design months")
    J, BA = CF.A1_INCUMBENT, CF.BASE
    bk = {"k1": HO.run(h, J, tok), "k0": HO.run(h, J, tok, "k0"), "d1": HO.run(h, J, tok, "k0", delay=1),
          "x2": HO.run(h, J, tok, cost_mult=2.0)}
    bb = {"k1": HO.run(h, BA, tok), "k0": HO.run(h, BA, tok, "k0")}
    ids = HO.book_identity({"pos": bk["k1"]["pos"], "net_k1": bk["k1"]["net"], "net_k0": bk["k0"]["net"]},
                           sealed["judged"], "judged book") + \
        HO.book_identity({"pos": bb["k1"]["pos"], "net_k1": bb["k1"]["net"], "net_k0": bb["k0"]["net"]},
                         sealed["BASE"], "BASE")
    pods_o = SE.pods_open(h, J, tok)
    for p in SE.PODS:
        ids.append(("pod %s alone net k = 1 (<= 2010-11)" % p,) + HO.same(pods_o[p], pods_s[p], HO.K1_CMP_END))
    ci_o = HO.card_inputs_open(card_files, tok)
    cv = HO.card_view(h, ci_o, tok)
    cn, held, rules_o = HO.card_nets(cv)
    for n in HO.CARDS:
        ids.append(("%s net (<= 2010-11)" % n,) + HO.same(cn[n], card_s[n], HO.K1_CMP_END, first=card_s[n].index[0]))
    for lab, ok, n, mx, nm in ids:
        print("%s UNSEALED = SEALED (design months) | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
            "PASS" if ok else "FAIL", lab, n, mx, nm))
    if not all(r[1] for r in ids):
        stop("the unsealed run differs from the sealed run on the design months")
    win = HO.window_end(h, bk["k1"]["net"])
    okw = not win["problems"] and win["E"] == SE.E_REG
    print("%s window rule | E = registered %s | months %d" % ("PASS" if okw else "FAIL", SE.E_REG, win.get("n", 0)))
    if not okw:
        stop("window: E is not %s or the rule stops (%s)" % (SE.E_REG, "; ".join(win["problems"]) or "-"))
    vg = SE.vendor_gate(a1, SE.card_markets(cv, rules_o))
    print("%s vendor gates | eq_us_spx and the four card rules' markets hold no A1 extension cell | problems %d" % (
        "PASS" if not vg else "FAIL", len(vg)))
    if vg:
        stop("vendor gate: %s" % "; ".join(vg))
    res = HO.compute(h, tok, bk, bb, cn, held, win, os.path.join(gm_dir, "trials.csv"), facts["book"]["k1"])
    lines = HO.report(res)
    lines.append("TRIAL ROW " + json.dumps(HO.trial_row(res, CF.ENGINE_VERSION), sort_keys=True))
    d1_ = SE.first_diff(lines, tok.body)
    d2_ = SE.first_diff(lines, blk)
    okr = d1_ is None and d2_ is None and HO.lines_sha(lines) == SE.REPORT_LINES_SHA
    print("%s REPRODUCTION | holdout report recomputed = marker body = results\\gm_holdout_v1.txt | lines %d | sha256 %s"
          " | first differing line: %s" % ("PASS" if okr else "FAIL", len(lines), HO.lines_sha(lines)[:16],
                                           "none" if okr else "%s / %s" % (d1_, d2_)))
    if not okr:
        stop("the recomputed holdout report differs from the spent report (no series printed)")
    rf = SE.cash(M, tok)
    print("holdout build, identities and reproduction %.0fs" % (time.time() - t))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("unlocked part failed: %s (no series printed)" % frames(e))

# ---- 5. export and its gates
try:
    E = win["E"]
    design = {"book": sealed["judged"]["net_k1"], "base": sealed["BASE"]["net_k1"]}
    hold = {"book": bk["k1"]["net"], "base": bb["k1"]["net"]}
    for p in SE.PODS:
        design[p], hold[p] = pods_s[p], pods_o[p]
    for n, c in SE.CARD_COL.items():
        design[c], hold[c] = card_s[n], cn[n]
    df = SE.assemble(design, hold, h["R"]["eq_us_spx"], rf, E)
    sl = SE.series_lines(df, E)
    px, per = SE.parse_lines(sl)
    eq = SE.export_equal(df, px)
    nd, nh = per.count("design"), per.count("holdout")
    print("%s EXPORT = SOURCE | months %d (design %d, holdout %d, live %d) | cells %d | max abs diff %.1e | "
          "missing-pattern %d" % ("PASS" if eq[0] else "FAIL", len(per), nd, nh, per.count("live"), eq[1], eq[2], eq[3]))
    hl = SE.holdout_lines(px, res)
    d3_ = SE.first_diff(hl, blk)
    print("%s EXPORT STATISTICS (holdout) | the holdout report recomputed from the parsed export = the report | lines %d "
          "| first differing line: %s" % ("PASS" if d3_ is None else "FAIL", len(hl), "none" if d3_ is None else d3_))
    dc = SE.design_checks(px, A2_LINES, B2_LINES, {n: card_s[n].index for n in HO.CARDS})
    for lab, ok in dc:
        print("%s EXPORT STATISTICS (design) | %s" % ("PASS" if ok else "FAIL", lab))
    okx = eq[0] and d3_ is None and all(ok for _l, ok in dc) and nd == 432 and nh == 189
    if not okx:
        stop("the export does not reproduce the registered statistics (no series printed)")
    print("PASS SITE EXPORT GATES | all")
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("export failed: %s (no series printed)" % frames(e))

# ---- 6. the series (print exception of the entry item 2)
print("--- SITE EXPORT (descriptive, gm/CHANGES.md 'Site export'): monthly net returns in excess of cash, k = 1, costs x1; "
      "design rows = sealed design runs, holdout rows = the holdout runs; no verdict")
print(SE.HEADER)
for x in sl:
    print(x)
print("SERIES SHA %s | lines %d" % (SE.lines_sha(sl), len(sl)))
print("SITE EXPORT JOB DONE")
print("=== END === %.0fs" % (time.time() - T0))
