"""gm_repairs_v1: DESCRIPTIVE weakness-check repairs R05, R17, R18, R21, R27, R33 (gm/CHANGES.md "Weakness-check repairs,
PC job gm_repairs_v1", registered 2026-12-02 BEFORE this code; TESTING_PROTOCOL 7.14 item 8), on the PC. No label,
verdict, rule or config change; no trial row. The holdout ran once (2026-11-29) and is SPENT: this job needs its marker to
EXIST and never writes one.

1. STOP at once if lib\\FREEZE_2026-11-28.json is not the registered freeze record, the holdout marker does not exist,
   results\\gm_holdout_v1.txt does not hold the registered report lines, or a pinned lib file differs (LIB_SHA).
2. Checks (as gm_site_export_v1): gm code and gm\\data = engine_ref.json; freeze items; A2 and Core v1 reports; LOCK_v2;
   free inputs. Sealed part: free arm vs reference; A1 panel rebuilt (registered id); A2-final book as run (A2 report).
3. REPRODUCTION gates (STOP on any difference, before any item line): the three S3 lines and five S4 lines of
   gm_core_v1 (core_v1 books; the S4 rebuild run as gm_core_v1 step 3), the three 'BOOK | challenger | k1 | costs x1'
   lines of gm_a2_v1; after REPAIRS UNLOCK: holdout panel = A1 panel (design months), unsealed = sealed (A2-final book
   and challenger, net k = 1 to 2010-11), window E = 2026-09, the six CRITERION lines of the holdout report (C1 0.3734).
4. Items, every number line prefixed with its id: R05, R33, R21, R27, R17, R18 (aggregates over >= 60 months only; no
   per-market return value; no Bloomberg or LSEG value; R18 prints dates and counts only).
Nothing is written anywhere (no marker, no lib, no work file except what gm_engine.ensure_free_inputs rewrites in every
job). Needs what gm_site_export_v1 needed (except the card inputs) + lib\\repairs.py, lib\\core_v1.py,
lib\\rebuild_s4.py, results\\gm_core_v1.txt."""
import os
import sys

sys.dont_write_bytecode = True          # importing the lib modules writes no __pycache__
sys.path[:0] = [os.path.join(os.getcwd(), "lib"), os.path.join(os.getcwd(), "pylib")]

import contextlib  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

import pandas as pd  # noqa: E402

T0 = time.time()
WORK = os.environ.get("BBG_WORK", os.path.join(os.getcwd(), "work"))
FREE = os.path.join(WORK, "free")
LIB = os.path.join(os.getcwd(), "lib")
RES_DIR = os.environ.get("RESULTS_DIR", os.path.join(os.getcwd(), "results"))
print("=== gm_repairs_v1 ===")

LIB_SHA = {"holdout.py": "c5c9e6bccbb87ed9df2bd636d1972bf18700753023602cb8e6fa4d1cd768bae8",
           "site_export.py": "fa29e3fdca1cf89ffe369f99438b26439a10ae83de1739b7a23d978d747f6351",
           "core_v1.py": "ee01320501fd1ec1f1fcc8b89dca91000e7644f728ed67cbb9e4ac674b04549e",
           "rebuild_s4.py": "4f191fea1dfac0ae4f67ddd3974c92dd79969f6fa5414ef107de70d5315ed17d",
           "repairs.py": "d7a675ca28a0ebdc4e09bbfe94090e630d566b539de2fea570538dc3323918f3"}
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
        stop("reproduction failed: %s (no item printed)" % label)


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
    import core_v1 as CV
    fb = CV.forbidden_imports(os.path.join(LIB, "rebuild_s4.py"))
    print("%s rebuild_s4.py imports none of %s | found: %s" % ("PASS" if not fb else "FAIL", ", ".join(CV.FORBIDDEN),
                                                              ", ".join(fb) or "none"))
    if fb:
        stop("the rebuild imports the engine or the job's libraries (not independent)")
    import postb2 as PS
    import b2_batch as B2
    import diag_a2 as DG
    import a2_batch as A2
    import a1_panel as A1
    import bbgdata
    import bbg_panel
    import gm_engine as GE
    from gm import config as CF
    print("%s | %s | %s | %s | %s | %s | %s | %s | %s | %s | engine %s | %s" % (
        RP.VERSION, SE.VERSION, HO.VERSION, CV.VERSION, DG.VERSION, A2.VERSION, A1.VERSION, bbgdata.VERSION,
        bbg_panel.VERSION, GE.VERSION, CF.ENGINE_VERSION, ", ".join("%s %s" % kv for kv in GE.lib_versions().items())))
    ref = json.load(open(os.path.join(LIB, "engine_ref.json"), encoding="utf-8"))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("setup failed: %s" % frames(e))

# ---- 2. checks against the freeze record (as the site export job; the card inputs are not needed and not read)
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
    A2_PATH, CORE_PATH = os.path.join(RES_DIR, "gm_a2_v1.txt"), os.path.join(RES_DIR, "gm_core_v1.txt")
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

# ---- 3. sealed design part and its reproduction gates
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
    from gm import stats as ST
    Rs, Ds, Ss, gs = SL.cut_inputs(SL.resolve(SL.DESIGN), a1["R"], free["D"], a1["S"], free["gspc"])
    days = EX.nyse_days(gspc=gs)
    J, CH = CF.A1_INCUMBENT, CF.A2_CHALLENGER
    bk_s = DG.as_run(Rs, Ds, Ss, days, J, facts, print)
    # gm_core_v1 S3 lines
    cb = RP.core_books(Rs, Ds, Ss, days, J)
    s3reg = {p: RP.s3_detail(cb["with3"], cb["without3"][p]) for p in CV.CORE}
    gate("gm_core_v1 S3 lines (trend, carry, value)", [RP.s3_line(p, s3reg[p]) for p in CV.CORE],
         RP.report_lines(CORE_PATH, "S3 | "))
    # gm_core_v1 S4 lines: the rebuild as gm_core_v1 step 3
    if [r for r in a1["admitted"] if r["kind"] == "dy"]:
        stop("A1 admitted a dividend-yield extension; interface v2 has no form for it")
    raw = CV.raw_from_engine(M, free, a1, store)
    rows_rc = CV.raw_check(raw, Ss)
    for r in rows_rc:
        print("%s raw inputs reproduce the engine's measure | %s | markets %d | max abs diff %.1e | missing pattern %d" % (
            "PASS" if r["pass"] else "FAIL", r["group"], r["n"], r["maxdiff"], r["missing"]))
    if not all(r["pass"] for r in rows_rc):
        stop("the raw inputs do not reproduce the engine's measures")
    inp = CV.rebuild_inputs(Rs, Ds, days, raw, {"config": J["name"], "config_hash": CF.cfg_hash(J),
                                                "panel_id": a1["panel_id"], "engine": CF.ENGINE_VERSION})
    import rebuild_s4 as RB
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        rb = RB.part_returns(inp, cut="2010-12-31")
    okr, why, nm = CV.validate_rebuild(rb)
    rbv = getattr(RB, "VERSION", "?")
    print("%s rebuild %s | %s | months in 1975-01..2010-12: %s" % ("PASS" if okr else "FAIL", rbv, why,
                                                                   ", ".join("%s %d" % kv for kv in nm.items())))
    if not okr:
        stop("the rebuild output breaks the interface (%s)" % why)
    MK = CV.masks()
    nets = {p: CV.alone(Rs, Ds, Ss, days, J, MK[p])["net"] for p in CV.CORE + CV.REBUILD_REPORTED}
    s4 = {p: RP.s4_abs(nets[p], rb[CV.REBUILD_KEY[p]]) for p in CV.CORE}
    s4r = {k: RP.s4_abs(nets[k], rb[k]) for k in CV.REBUILD_REPORTED}
    gate("gm_core_v1 S4 lines (trend, carry, value; carry_fx_v2, carry_energy reported)",
         [RP.s4_line(p, s4[p], CV.REBUILD_KEY[p], rbv) for p in CV.CORE] +
         [RP.s4_reported_line(k, s4r[k]) for k in CV.REBUILD_REPORTED],
         RP.report_lines(CORE_PATH, "S4 | ") + RP.report_lines(CORE_PATH, "S4 REPORTED | "))
    # gm_a2_v1 challenger lines
    ch_s = DG.book_k1(Rs, Ds, Ss, days, CH)
    gate("gm_a2_v1 'BOOK | challenger | k1 | costs x1' lines", RP.challenger_lines(ch_s["net"]),
         RP.report_lines(A2_PATH, "BOOK | challenger | k1 | costs x1 | "))
    print("sealed design part %.0fs" % (time.time() - t))
except SystemExit:
    raise
except DG.AsRunMismatch:
    stop("the A2-final book does not reproduce the A2 report (nothing after 2010 read)")
except Exception as e:  # noqa: BLE001
    stop("sealed design part failed: %s" % frames(e))

# ---- 4. unlock, identities, holdout reproduction gate
try:
    tok = RP.RepairsUnlock(FREEZE, WORK, print)
except (HO.FreezeMismatch, SE.MarkerMissing, SE.MarkerMismatch) as e:
    stop("unlock refused: %s" % type(e).__name__)
try:
    t = time.time()
    h = HO.build(M, a1, tok)
    pid = HO.panel_identity(h, a1)
    for lab, ok, n, mx, nm_ in pid:
        print("%s HOLDOUT PANEL = A1 PANEL (1975-01..2010-12) | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
            "PASS" if ok else "FAIL", lab, n, mx, nm_))
    if not all(r[1] for r in pid):
        stop("the holdout panel differs from the A1 panel on the design months")
    bk_h = RP.run_open(h, J, tok)
    ch_h = RP.run_open(h, CH, tok)
    ids = [("A2-final book net k = 1 (<= 2010-11)",) + HO.same(bk_h["net"], bk_s["net"], HO.K1_CMP_END),
           ("A2 challenger net k = 1 (<= 2010-11)",) + HO.same(ch_h["net"], ch_s["net"], HO.K1_CMP_END)]
    for lab, ok, n, mx, nm_ in ids:
        print("%s UNSEALED = SEALED (design months) | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
            "PASS" if ok else "FAIL", lab, n, mx, nm_))
    if not all(r[1] for r in ids):
        stop("the unsealed runs differ from the sealed runs on the design months")
    win = HO.window_end(h, bk_h["net"])
    okw = not win["problems"] and win["E"] == RP.E_REG
    print("%s window rule | E = registered %s | months %d" % ("PASS" if okw else "FAIL", RP.E_REG, win.get("n", 0)))
    if not okw:
        stop("window: E is not %s or the rule stops" % RP.E_REG)
    E = win["E"]
    spx = h["R"]["eq_us_spx"]
    gate("gm_holdout_v1 CRITERION lines of the A2-final book (k = 1, net, 2011-01..%s)" % E,
         RP.criterion_lines(bk_h["net"], spx, E), [x for x in blk if x.startswith("CRITERION ")])
    late = [k for k, v in a1["added"].items() if pd.Period(str(v[1]), "M") > HO.DESIGN_END]
    print("%s A1 extension cells all end <= 2010-12 (holdout months of the panel are free data) | late %d" % (
        "PASS" if not late else "FAIL", len(late)))
    if late:
        stop("an A1 extension cell lies after 2010-12")
    print("PASS REPRODUCTION GATES | all | %.0fs" % (time.time() - t))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("unlocked part failed: %s (no item printed)" % frames(e))

print("--- WEAKNESS-CHECK REPAIRS (descriptive; gm/CHANGES.md 'Weakness-check repairs, PC job gm_repairs_v1'; TESTING_PROTOCOL"
      " 7.14 item 8): no label, verdict, rule or config changes; registered labels and figures stand")
W_H = ("2011-01", str(E))


def item_fail(iid, e):
    print("%s | NOT COMPLETED: %s" % (iid, frames(e)))


# ---- R05
try:
    print("R05 | S3 tail test of Core v1 (design months 1975-01..2010-12, A1 panel, k = 1, both books as run; margins "
          "with minus without in points, positive = better; bars: max fall not worse by > 2, worst month not worse by > 1)")

    def r05_line(form, p, tl, verdict):
        def d(x):
            return "-" if x is None else str(x)
        print("R05 | %s | %s | n %d (%s..%s) | max fall %+.1f pts, worst month %+.1f pts | max drawdown without %.1f%%, "
              "with %.1f%% | breach: %s | worst month: with %s, without %s | max fall peak..trough: with %s..%s, "
              "without %s..%s | %s" % (
                  form, p, tl["n"], d(tl["first"]), d(tl["last"]), tl["m_dd"], tl["m_wm"], tl["dd_inc"] * 100,
                  tl["dd_cha"] * 100, RP.s3_breach_words(tl), d(tl["wm_month_with"]), d(tl["wm_month_without"]),
                  d(tl["dd_with"][0]), d(tl["dd_with"][1]), d(tl["dd_without"][0]), d(tl["dd_without"][1]),
                  verdict(tl)))
    for p in CV.CORE:
        r05_line("registered form (with = trend + carry + value; without = the other two)", p, s3reg[p],
                 lambda tl: "S3 PASS" if tl["pass"] else "S3 FAIL")
    for p in ("trend", "carry"):   # CHECK_REPAIRS_V1 item 1: no verdict word on the unregistered form
        r05_line("Value-out form (with = trend + carry; without = %s alone)" % ("carry" if p == "trend" else "trend"),
                 p, RP.s3_detail(cb["with2"], cb["without2"][p]), lambda tl: "(descriptive, no verdict)")
    print("R05 SYNTH | synthetic data only: %d months, %d replications, seed %d, independent parts, GARCH(1,1)-t(5) "
          "AR(0.1) (tools/power/power_3_3.py GEN), each book scaled to 10%% by its full-sample volatility; share of "
          "replications in which S3 fails for the tested part" % (RP.SYNTH_T, RP.SYNTH_REPS, RP.SYNTH_SEED))
    for r in RP.synth_rows():
        print("R05 SYNTH | %s | tested part true Sharpe %.2f | 3-part form (others %s): fail %.3f (max fall %.3f, worst "
              "month %.3f) | 2-part form (other %s): fail %.3f (max fall %.3f, worst month %.3f)" % (
                  r["label"], r["tested"], ", ".join("%.2f" % x for x in r["others3"]), r["f3"][0], r["f3"][1],
                  r["f3"][2], ", ".join("%.2f" % x for x in r["others2"]), r["f2"][0], r["f2"][1], r["f2"][2]))
except Exception as e:  # noqa: BLE001
    item_fail("R05", e)

# ---- R33
try:
    print("R33 | S4 rebuild on an absolute footing (engine and rebuild series of the reproduced S4 lines; each over its "
          "own months in 1975-01..2010-12; differences rebuild minus engine; no pass mark applied)")
    for p, s in [(p, s4[p]) for p in CV.CORE] + [(k, s4r[k]) for k in CV.REBUILD_REPORTED]:
        big = s["n_eng"] >= RP.MIN_PRINT and s["n_rb"] >= RP.MIN_PRINT
        print("R33 | %s%s | engine Sharpe %s | rebuild Sharpe %s | Sharpe difference %s | mean difference %s | common "
              "months %d, correlation %s | on common months: engine %s, rebuild %s" % (
                  p, "" if p in CV.CORE else " (reported)", RP.cell(s["eng_sr"], s["n_eng"]),
                  RP.cell(s["rb_sr"], s["n_rb"]), ("%+.3f" % s["d_sr"]) if big else "n/a (< 60 months)",
                  ("%+.2f %%/yr" % s["d_mean"]) if big else "n/a (< 60 months)", s["n_common"],
                  RP.cell(s["corr"], s["n_common"], "%.3f"), RP.cell(s["c_eng_sr"], s["n_common"]),
                  RP.cell(s["c_rb_sr"], s["n_common"])))
except Exception as e:  # noqa: BLE001
    item_fail("R33", e)

# ---- R21
try:
    xi, xc = HO.cut(bk_h["net"], *W_H), HO.cut(ch_h["net"], *W_H)
    si, sc = HO.sharpe(xi), HO.sharpe(xc)
    di, dc_ = ST.sharpe(ST.cut(bk_s["net"], *RP.DESIGN)), ST.sharpe(ST.cut(ch_s["net"], *RP.DESIGN))
    print("R21 | A2 challenger %s vs A2-final book %s, k = 1, net, costs x1 | holdout %s..%s: challenger Sharpe %s, "
          "A2-final %s, difference challenger - A2-final %+.4f | design 1975-2010 (A2 report lines reproduced): "
          "challenger %.3f, A2-final %.3f | Sharpe only (descriptive; the holdout is spent)" % (
              CH["name"], J["name"], W_H[0], W_H[1], RP.cell(sc, len(xc), "%.4f"), RP.cell(si, len(xi), "%.4f"),
              sc - si, dc_, di))
except Exception as e:  # noqa: BLE001
    item_fail("R21", e)

# ---- R27
try:
    full_h, full_d = HO.sharpe(HO.cut(bk_h["net"], *W_H)), ST.sharpe(ST.cut(bk_s["net"], *RP.DESIGN))
    print("R27 | the A2-final book (k = 1, net, costs x1) re-run without markets whose inputs end or switch inside the "
          "window (columns removed from the panel and the daily panel; other markets' scores unchanged; ranks, class sizing and "
          "scalers re-formed over the remaining markets as coded); full book: "
          "holdout %.4f, design 1975-2010 %.3f" % (full_h, full_d))
    sealed = {"R": Rs, "D": Ds, "S": Ss}
    for lab, cols in RP.r27_variants(list(h["R"].columns)):
        g, rm = RP.drop_markets(h, cols)
        xh = HO.cut(RP.run_open(g, J, tok)["net"], *W_H)
        gd, _rm = RP.drop_markets(sealed, cols)
        xd = ST.cut(DG.book_k1(gd["R"], gd["D"], Ss, days, J)["net"], *RP.DESIGN)
        sh, sd_ = HO.sharpe(xh), ST.sharpe(xd)
        print("R27 | %s | markets removed %d (%s) | holdout Sharpe %s vs full %.4f, difference %s | design Sharpe %s vs "
              "full %.3f, difference %s" % (
                  lab, len(rm), ", ".join(rm) or "none", RP.cell(sh, len(xh), "%.4f"), full_h,
                  ("%+.4f" % (sh - full_h)) if len(xh) >= RP.MIN_PRINT else "n/a", RP.cell(sd_, len(xd), "%.3f"),
                  full_d, ("%+.3f" % (sd_ - full_d)) if len(xd) >= RP.MIN_PRINT else "n/a"))
except Exception as e:  # noqa: BLE001
    item_fail("R27", e)

# ---- R17
try:
    print("R17 | within-book decomposition of the A2-final book (k = 1, net, costs x1): contribution_f(t) = sum over "
          "markets of fam_pos_f(t-1) x R_earn(t); caps = gross - sum of contributions (per-market and gross caps clip "
          "markets unevenly; fam_pos carries one shrink factor per month); costs = gross - net; Sharpe contribution = "
          "mean x 12 / (sd of the book's net x sqrt 12), the terms add to the book's Sharpe")
    dcs = {"design": (RP.decompose(Rs, J, Ds, Ss, bk_s), RP.DESIGN),
           "holdout": (RP.decompose(h["R"], J, h["D"], h["S"], bk_h), W_H)}
    for wl, (dc, (a, b)) in dcs.items():
        okc = dc["pos_diff"][0] <= 1e-10 and dc["pos_diff"][1] == 0 and dc["fam_diff"][0] <= 1e-10 and \
            dc["fam_diff"][1] == 0 and dc["ident"] <= 1e-12
        print("R17 CHECK | %s | positions re-formed from total x scaler = the engine's: max abs diff %.1e, missing "
              "pattern %d | family positions = the engine's fam_pos: max abs diff %.1e, missing pattern %d | sum of "
              "terms - net: max abs %.1e | %s" % (wl, dc["pos_diff"][0], dc["pos_diff"][1], dc["fam_diff"][0],
                                                  dc["fam_diff"][1], dc["ident"], "PASS" if okc else "FAIL"))
        if not okc:
            print("R17 | %s | decomposition not printed: the replicated scaler or family split does not match the "
                  "engine (residual above)" % wl)
            continue
        r = RP.decomp_rows(dc, a, b)
        if r["n"] < RP.MIN_PRINT:
            print("R17 | %s | n %d < 60: not printed" % (wl, r["n"]))
            continue
        print("R17 | %s %s..%s | months %d | book net Sharpe %.4f | sum of Sharpe contributions %.4f" % (
            wl, a, b, r["n"], r["sr"], r["sum_sc"]))
        for lab, m, scn, own in r["rows"]:
            print("R17 | %s | %s | mean %+.2f %%/yr | Sharpe contribution %+.3f%s" % (
                wl, lab, m, scn, "" if own != own else " | own Sharpe %.2f" % own))
        C = r["corr"]
        print("R17 | %s | correlations of the contributions | %s" % (wl, " | ".join(
            "%s-%s %+.2f" % (x, y, C.at[x, y]) for i, x in enumerate(C.columns) for y in C.columns[i + 1:])))
    s_all = dcs["holdout"][0]["s"]      # the holdout run's scaler (its design months = the sealed run's: positions gated)
    for lab, n, mn, md in RP.scaler_rows(s_all, None, RP.ERAS_ALL, E):
        print("R17 SCALER | book scaler s (decision months) | %s | months %d | mean %s | median %s" % (
            lab, n, ("%.3f" % mn) if n >= RP.MIN_PRINT else "n/a", ("%.3f" % md) if n >= RP.MIN_PRINT else "n/a"))
    for wl, (dc, (a, b)) in dcs.items():
        c, n = RP.scaler_corr(dc["s"], dc["net"], a, b)
        print("R17 SCALER | %s | corr(s(t), book net return of month t+1) | %s" % (wl, RP.cell(c, n)))
except Exception as e:  # noqa: BLE001
    item_fail("R17", e)

# ---- R18 (metadata only)
try:
    P = M["P"]
    Rf = free["R"]
    cms = sorted(c for c in Rf.columns if c.startswith("cm_"))
    print("R18 | missing monthly returns of the commodity markets of the FREE panel (no A1 cell; holdout months from the "
          "holdout panel, free data after 2010); metadata only: counts, months and raw bar dates, no value")
    tot = {"design": [0, 0, 0], "holdout": [0, 0, 0]}
    trail_tot = [0, 0]
    for k in cms:
        later = k in h["R"].columns and h["R"][k].loc[h["R"][k].index >= pd.Period(W_H[0], "M")].notna().any()
        f, md, mt = RP.missing_design(Rf[k], later_value=bool(later))
        if f is None:
            print("R18 | %s | no value in the free panel to 2010-12" % k)
            continue
        if mt:
            trail_tot[0] += len(mt)
            trail_tot[1] += 1
            print("R18 TRAIL | %s | no value after %s to 2010-12: %d months (%s), not counted as interior gaps" % (
                k, mt[0] - 1, len(mt), RP.fmt_ranges(RP.ranges(mt))))
        e_d = Rf[k].loc[(Rf[k].index >= f) & (Rf[k].index <= (mt[0] - 1 if mt else pd.Period(RP.DESIGN[1], "M")))]
        lv, mh = RP.missing_window(h["R"][k], f, W_H[0], W_H[1]) if k in h["R"].columns else (None, [])
        nh = 0 if lv is None else len(h["R"][k].loc[(h["R"][k].index >= pd.Period(W_H[0], "M")) &
                                                    (h["R"][k].index <= lv)])
        rd, rh = RP.ranges(md), RP.ranges(mh)
        for key, mm, n in (("design", md, len(e_d)), ("holdout", mh, nh)):
            tot[key][0] += len(mm)
            tot[key][1] += n
            tot[key][2] += 1 if mm else 0
        print("R18 | %s | first value %s | design %s..%s: missing %d of %d months: %s | holdout %s..%s: missing %d of %d "
              "months: %s" % (k, f, f, RP.DESIGN[1], len(md), len(e_d), RP.fmt_ranges(rd),
                              W_H[0], lv if lv is not None else "-", len(mh), nh, RP.fmt_ranges(rh)))
        src = RP.commodity_sources(P, k)
        for per, rs in (("design", rd), ("holdout", rh)):
            for a, b, n in rs:
                ms, cut_ = RP.around(a, b)
                print("R18 GAP | %s | %s | %s..%s (%d months) | raw bars by month %s..%s%s | %s" % (
                    k, per, a, b, n, a - 1, b, " (first and last 3)" if cut_ else "",
                    " || ".join("%s: %s" % (lab, RP.stamps(pth, kind, ms)) for lab, pth, kind in src)))
    for key in ("design", "holdout"):
        print("R18 TOTAL | %s | commodity markets %d | with an interior missing month %d | interior missing "
              "market-months %d of %d" % (key, len(cms), tot[key][2], tot[key][0], tot[key][1]))
    print("R18 TOTAL | design | with trailing runs after a market's last value: missing market-months %d of %d (%d "
          "markets with a trailing run)" % (tot["design"][0] + trail_tot[0], tot["design"][1] + trail_tot[0],
                                            trail_tot[1]))
except Exception as e:  # noqa: BLE001
    item_fail("R18", e)

print("REPAIRS JOB DONE")
print("=== END === %.0fs" % (time.time() - T0))
