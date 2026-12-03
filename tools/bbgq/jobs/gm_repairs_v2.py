"""gm_repairs_v2: DESCRIPTIVE data and cost re-runs R13, R18, R09, R10 and ALL (gm/CHANGES.md "Weakness-check repairs,
part 2: PC job gm_repairs_v2", registered 2026-12-03 BEFORE this code), on the PC. No engine version, config, label,
verdict or rule change; no trial row; no gm/ file edited. The holdout ran once (2026-11-29) and is SPENT: this job needs
its marker to EXIST and never writes one.

1-3. The gates of gm_repairs_v1, unchanged (same order, same lines): freeze record, marker present, holdout report lines,
   lib pins (LIB_SHA: v1's five + repairs2.py and the LSEG reader files R10 imports), gm code and gm\\data = engine_ref,
   freeze items, A2 and Core v1 reports, free inputs; free arm vs reference, A1 panel id, the A2-final book as run;
   REPRODUCTION of the gm_core_v1 S3 / S4 lines and the A2 challenger lines; after REPAIRS UNLOCK: holdout panel = A1
   panel, unsealed = sealed, window E = 2026-09, the six CRITERION lines.
   Added here (entry: "reproduction gates first, STOP before any item line"): the engine's own cost and net series
   reproduced from the positions as run (diff 0, design and holdout runs); the variant path (the sealed run on the
   holdout panel cut at 2010-12-31) = the sealed A2-final book; its design Sharpe prints 1.439 and holdout 0.3734.
4. Items, every number line prefixed with its id: R13, R18, R09, R10, ALL. Each book line: design 1975-01..2010-12 and
   holdout 2011-01..E Sharpe beside the registered 1.439 / 0.3734 and the six holdout criteria (values beside their
   registered bars; no verdict). An item that cannot be done with the data on the PC prints "<id> | NOT COMPLETED:
   <reason>" and the job continues.
Print rules as gm_repairs_v1: aggregates over >= 60 months; no per-market return value; no Bloomberg or LSEG value
(R10 prints correlations and mean absolute differences only, as registered); dates and counts are metadata. The R18 fill
and the R09 CPI swap replace gm.panel.Y / gm.signals.cpi_yoy inside this process only while holdout.build runs
(repairs2.patched; restored on exit). Nothing is written (no marker, no lib, no work file except what
gm_engine.ensure_free_inputs rewrites in every job). Needs what gm_repairs_v1 needed + lib\\repairs2.py, the LSEG store
work\\lseg\\ (LOCK_LSEG_v5) with lib\\lsegdata.py, lseg_rules.py, lseg_*.csv, b1_curve.py, and lib\\CPIAUCSL_FR.csv +
lib\\CPIAUCSL.csv (macro-data 264d0a2; build_engine ships them)."""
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
print("=== gm_repairs_v2 ===")

LIB_SHA = {"holdout.py": "c5c9e6bccbb87ed9df2bd636d1972bf18700753023602cb8e6fa4d1cd768bae8",
           "site_export.py": "fa29e3fdca1cf89ffe369f99438b26439a10ae83de1739b7a23d978d747f6351",
           "core_v1.py": "ee01320501fd1ec1f1fcc8b89dca91000e7644f728ed67cbb9e4ac674b04549e",
           "rebuild_s4.py": "4f191fea1dfac0ae4f67ddd3974c92dd79969f6fa5414ef107de70d5315ed17d",
           "repairs.py": "d7a675ca28a0ebdc4e09bbfe94090e630d566b539de2fea570538dc3323918f3",
           "repairs2.py": "2b802fe7f9108eefbd9e0ed0e2c4de4841340fb5ee0925517d02bb2ad0ddcf8f",
           "b1_curve.py": "2f5b859c359c9caad2a74356463d40c869050a5a0a1fe52a9a5414c4750ff526",
           "lsegdata.py": "0d1b500ddb2e931ab4069ac8fd6fed0c16778da85b2665d3fcafadfae16198de",
           "lseg_rules.py": "5686999172a22c76b7190f8df210c93ffc09a6737f32301df030080dccc42da9",
           "lseg_roots.csv": "7a8caf01fbc70108af78be145337b41ac7e0050fc3f326211c997dc1a9991ee3"}
REPORTS = ("gm_a2_v1.txt", "gm_core_v1.txt", "gm_b2_v1.txt", "gm_postb2_v1.txt")


class NotDone(Exception):
    """An item that cannot be done with the data on the PC (printed with its reason, no exception frames)."""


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
    import repairs2 as RP2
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
    print("%s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | engine %s | %s" % (
        RP2.VERSION, RP.VERSION, SE.VERSION, HO.VERSION, CV.VERSION, DG.VERSION, A2.VERSION, A1.VERSION,
        bbgdata.VERSION, bbg_panel.VERSION, GE.VERSION, CF.ENGINE_VERSION,
        ", ".join("%s %s" % kv for kv in GE.lib_versions().items())))
    ref = json.load(open(os.path.join(LIB, "engine_ref.json"), encoding="utf-8"))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("setup failed: %s" % frames(e))

# ---- 2. checks against the freeze record (as gm_repairs_v1)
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


def cost_gate_line(label, bk):
    g = RP2.cost_gate(bk)
    ok = g["cost"] == (0.0, 0) and g["net"] == (0.0, 0) and g["n"] > 0
    print("%s REPRODUCTION | engine cost and net re-formed from the positions as run (gm.book._finish formula) | %s | "
          "net months %d | cost: max abs diff %.1e, missing pattern %d | net: max abs diff %.1e, missing pattern %d" % (
              "PASS" if ok else "FAIL", label, g["n"], g["cost"][0], g["cost"][1], g["net"][0], g["net"][1]))
    if not ok:
        stop("the engine's cost series is not reproduced exactly (%s; no item printed)" % label)


# ---- 3. sealed design part and its reproduction gates (gm_repairs_v1, unchanged) + the cost gate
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
    cb = RP.core_books(Rs, Ds, Ss, days, J)
    s3reg = {p: RP.s3_detail(cb["with3"], cb["without3"][p]) for p in CV.CORE}
    gate("gm_core_v1 S3 lines (trend, carry, value)", [RP.s3_line(p, s3reg[p]) for p in CV.CORE],
         RP.report_lines(CORE_PATH, "S3 | "))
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
    ch_s = DG.book_k1(Rs, Ds, Ss, days, CH)
    gate("gm_a2_v1 'BOOK | challenger | k1 | costs x1' lines", RP.challenger_lines(ch_s["net"]),
         RP.report_lines(A2_PATH, "BOOK | challenger | k1 | costs x1 | "))
    cost_gate_line("A2-final book, sealed design run", bk_s)
    print("sealed design part %.0fs" % (time.time() - t))
except SystemExit:
    raise
except DG.AsRunMismatch:
    stop("the A2-final book does not reproduce the A2 report (nothing after 2010 read)")
except Exception as e:  # noqa: BLE001
    stop("sealed design part failed: %s" % frames(e))

# ---- 4. unlock, identities, holdout reproduction gate (gm_repairs_v1, unchanged) + the cost and variant-path gates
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
    # gm_repairs_v2 gates: costs (R13, ALL) and the variant path (R18, R09, ALL) reproduce the book as run
    cost_gate_line("A2-final book, unsealed holdout run", bk_h)
    vR, vD, vS = RP2.sealed_inputs(h)
    bk_v = DG.book_k1(vR, vD, vS, days, J)
    lab, okv, n, mx, nm_ = ("variant path: sealed run on the holdout panel cut at 2010-12-31 vs the sealed A2-final "
                            "book (net k = 1, <= 2010-12)",) + HO.same(bk_v["net"], bk_s["net"], HO.DESIGN_END)
    print("%s REPRODUCTION | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
        "PASS" if okv else "FAIL", lab, n, mx, nm_))
    if not okv:
        stop("the variant path does not reproduce the sealed A2-final book (no item printed)")
    base = RP2.window_stats(bk_s["net"], bk_h["net"], spx, E)
    base["E"] = E
    okb = ("%.3f" % base["d_sr"]) == RP2.REG_DESIGN and ("%.4f" % base["h_sr"]) == RP2.REG_HOLDOUT
    print("%s REPRODUCTION | A2-final book as run: design Sharpe %.3f (registered %s), holdout Sharpe %.4f (registered "
          "%s)" % ("PASS" if okb else "FAIL", base["d_sr"], RP2.REG_DESIGN, base["h_sr"], RP2.REG_HOLDOUT))
    if not okb:
        stop("the A2-final book's Sharpe does not print the registered figures")
    print("PASS REPRODUCTION GATES | all | %.0fs" % (time.time() - t))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("unlocked part failed: %s (no item printed)" % frames(e))

print("--- WEAKNESS-CHECK REPAIRS PART 2 (descriptive; gm/CHANGES.md 'Weakness-check repairs, part 2: PC job gm_repairs_v2'"
      "): no engine version, config, label, verdict or rule changes; registered labels and figures stand; every book "
      "line beside the registered 1.439 (design) / 0.3734 (holdout)")
W_H = ("2011-01", str(E))


def item_fail(iid, e):
    if isinstance(e, NotDone):
        print("%s | NOT COMPLETED: %s" % (iid, e))
    else:
        print("%s | NOT COMPLETED: %s" % (iid, frames(e)))


def costs_extra(dch, dnet, hch, hnet):
    cells = []
    for lab, a, b in RP2.COST_ERAS:
        n, v = RP2.cost_rows(dch, dnet, a, b)
        cells.append("%s %s" % (lab, ("%.2f" % v) if n >= RP2.MIN_PRINT else "n/a (%d months)" % n))
    n, v = RP2.cost_rows(hch, hnet, *W_H)
    cells.append("holdout %s" % (("%.2f" % v) if n >= RP2.MIN_PRINT else "n/a (%d months)" % n))
    return " | costs %%/yr (trading, rolls, EM borrow): %s" % ", ".join(cells)


# ---- R13 costs by era
try:
    from gm import book as B
    print("R13 | costs by era: Hurst, Ooi and Pedersen (2017) 'A Century of Evidence on Trend-Following Investing', "
          "Appendix B (x 6 before 1993, x 2 1993-2002, x 1 from 2003; one-way 2003-2013: equity indexes 6 bp, bonds and "
          "short rates 1 bp, commodities 10 bp, currencies 3 bp); net re-formed from the A2-final book's positions as run "
          "(gm.book._finish formula with the replaced one-way table; multiplier by the month the k = 1 trade executes "
          "and the cost is charged; our roll counts kept; EM borrow kept at x 1)")
    cols = list(bk_h["pos"].columns)
    other = [k for k in cols if RP2.cost_class(k) is None]
    held_o = [k for k in other if any(k in bk["pos"].columns and bk["pos"][k].fillna(0).ne(0).any()
                                      for bk in (bk_s, bk_h))]
    print("R13 TABLE | forms (b), (c) one-way bp: equity indexes %.0f, bonds and short rates %.0f, commodities %.0f, "
          "currencies %.0f; EM markets x our EM premium ratio (equities %.2f = %s / %s, currencies %.2f = %s / %s) | "
          "markets outside the four classes keep our table: %d (%s), held by the book: %d" % (
              RP2.HOP_BP["EQ"], RP2.HOP_BP["FI"], RP2.HOP_BP["CM"], RP2.HOP_BP["FX"], RP2.em_ratio("EQ"),
              B.EM_EQ[0], RP2.DM_REF["EQ"], RP2.em_ratio("FX"), B.EM_FX[0], RP2.DM_REF["FX"], len(other),
              ", ".join(other) or "none", len(held_o)))
    chk = [RP.max_abs_diff(RP2.net_with(bk, "engine")[0], bk["net"]) for bk in (bk_s, bk_h)]
    okc = all(c == (0.0, 0) for c in chk)
    print("R13 CHECK | our table at x 1 through the re-run path = the engine's net: design run max abs diff %.1e "
          "(missing %d), holdout run %.1e (missing %d) | %s" % (chk[0][0], chk[0][1], chk[1][0], chk[1][1],
                                                               "PASS" if okc else "FAIL"))
    if not okc:
        raise NotDone("the re-run path does not reproduce the engine's net at x 1")
    eng_d = bk_s["gross"] - bk_s["net"]
    eng_h = bk_h["gross"] - bk_h["net"]
    print(RP2.item_line("R13", "the A2-final book as run (our table x 1, reference)", base, base,
                        costs_extra(eng_d, bk_s["net"], eng_h, bk_h["net"])))
    for form, lab in RP2.FORMS:
        dn, dch = RP2.net_with(bk_s, form)
        hn, hch = RP2.net_with(bk_h, form)
        print(RP2.item_line("R13", "form (%s) %s" % (form, lab), RP2.window_stats(dn, hn, spx, E), base,
                            costs_extra(dch, dn, hch, hn)))
except Exception as e:  # noqa: BLE001
    item_fail("R13", e)

# ---- R18 commodity gaps filled from the daily files
fills = None
try:
    P, DL = M["P"], M["DL"]
    print("R18 | a missing Yahoo monthly bar (Y_*.csv; between the file's first and last bar) of a commodity market is "
          "filled with the last daily close of that month from D_<same symbol>.csv when the file exists and the daily "
          "last close matches the monthly bar close within 0.5% on >= 95% of the months with both (statistics and "
          "counts only); the filled bars enter gm.panel through gm.panel.Y inside this process (holdout.build "
          "unchanged)")
    plan, fills_ = RP2.fill_plan(P, DL, E)
    for r in plan:
        if not r["daily"]:
            dec = "no daily file: unfilled"
        elif not r["n_both"]:
            dec = "no month with both: unfilled"
        else:
            dec = "FILL" if r["fill"] else "UNFILLED (match rate < 0.95)"
        print("R18 FILE | %s | %s (%s) | bars %s..%s | missing bars inside: design %d, holdout %d, after %s %d | daily "
              "file %s | months with both %d | match rate within 0.5%% %s | fillable from the daily file: design %d, "
              "holdout %d | %s" % (
                  r["market"], r["symbol"], r["kind"], r["first"], r["last"], r["by_win"]["design"],
                  r["by_win"]["holdout"], E, r["by_win"]["later"], "D_%s.csv" % RP._fname(r["symbol"]) if r["daily"]
                  else "absent", r["n_both"], ("%.3f" % r["rate"]) if r["n_both"] else "n/a",
                  r["fill_by_win"]["design"], r["fill_by_win"]["holdout"], dec))
    h18 = RP2.build_variant(M, a1, tok, fills=fills_)
    chg, sig = RP2.panel_changes(h, h18)
    outside = {c: n for c, n in chg.items() if not c.startswith("cm_")}
    print("R18 CHECK | filled panel vs the holdout panel: cells changed %d in %d commodity columns, %d outside the "
          "commodity columns | signal frames changed: %s | %s" % (
              sum(n for c, n in chg.items() if c.startswith("cm_")), sum(1 for c in chg if c.startswith("cm_")),
              sum(outside.values()), ", ".join(sig) or "none", "PASS" if not outside else "FAIL"))
    if outside:
        raise NotDone("the fill changed non-commodity columns: %s" % ", ".join(sorted(outside)))
    tot = {}
    Rf = free["R"]
    for k in sorted(c for c in h["R"].columns if c.startswith("cm_")):
        f0 = Rf[k].first_valid_index() if k in Rf.columns else None
        if f0 is None:
            f0 = h["R"][k].loc[h["R"][k].index >= pd.Period(W_H[0], "M")].first_valid_index()
        g = RP2.gained(h["R"], h18["R"], k, E)
        b0, b1 = RP2.still_missing(h["R"], k, f0, E), RP2.still_missing(h18["R"], k, f0, E)
        sc = RP2.subclass_of(k)
        t_ = tot.setdefault(sc, [0] * 8)
        bars = [r for r in plan if r["market"] == k and r["fill"]]
        nb = (sum(r["fill_by_win"]["design"] for r in bars), sum(r["fill_by_win"]["holdout"] for r in bars))
        for i, v in enumerate((nb[0], nb[1], g["design"], g["holdout"])):
            t_[i] += v
        if b0 and b1:
            t_[4], t_[5], t_[6], t_[7] = t_[4] + b0[0], t_[5] + b1[0], t_[6] + b0[1], t_[7] + b1[1]
        print("R18 | %s (%s) | bars filled: design %d, holdout %d | panel return months gained: design %d, holdout %d "
              "| interior missing months (gm_repairs_v1 counting): design %s -> %s, holdout %s -> %s" % (
                  k, sc, nb[0], nb[1], g["design"], g["holdout"], b0[0] if b0 else "-", b1[0] if b1 else "-",
                  b0[1] if b0 else "-", b1[1] if b1 else "-"))
    for sc, _ms in RP2.SUBCLASS:
        if sc in tot:
            v = tot[sc]
            print("R18 CLASS | %s | bars filled: design %d, holdout %d | panel return months gained: design %d, holdout "
                  "%d" % (sc, v[0], v[1], v[2], v[3]))
    tv = [sum(v[i] for v in tot.values()) for i in range(8)]
    print("R18 CLASS | all commodity markets | bars filled: design %d, holdout %d | panel return months gained: design "
          "%d, holdout %d | interior missing market-months (gm_repairs_v1 counting): design %d -> %d, holdout %d -> %d"
          % tuple(tv))
    d18, hb18 = RP2.variant_books(h18, J, tok, days)
    print(RP2.item_line("R18", "the A2-final book (k = 1, net, costs x1) on the filled panel (Yahoo monthly files filled: %d)" %
                        len(fills_), RP2.window_stats(d18["net"], hb18["net"], spx, E), base))
    fills = fills_
except Exception as e:  # noqa: BLE001
    item_fail("R18", e)

# ---- R09 first-release US CPI
cpi_card = None
try:
    G = M["G"]
    print("R09 | every use of cpi_yoy('US') in the signals replaced (gm.signals.cpi_yoy wrapped for the United States "
          "only, inside this process, while holdout.build recomputes the signals; same lags as the engine; other "
          "countries unchanged) by the year-on-year change (percent, the engine's unit) of the ALFRED first-release "
          "US CPI (research/CPIAUCSL_FR.csv, macro-data %s)" % RP2.CPI_COMMIT[:7])
    cdir, why = RP2.find_cpi([LIB, os.path.join(FREE, "research"), getattr(M["P"], "RD", None)])
    if cdir is None:
        raise NotDone(why)
    print("R09 INPUT | files CPIAUCSL_FR.csv + CPIAUCSL.csv in %s | sha256 = macro-data %s (%s, %s)" % (
        "lib" if cdir == LIB else cdir, RP2.CPI_COMMIT[:7], RP2.CPI_FILES["CPIAUCSL_FR.csv"][:16],
        RP2.CPI_FILES["CPIAUCSL.csv"][:16]))
    frl = RP2.read_level(os.path.join(cdir, "CPIAUCSL_FR.csv"))
    ltl = RP2.read_level(os.path.join(cdir, "CPIAUCSL.csv"))
    forms = RP2.cpi_forms(frl, ltl)
    eng_us = G.cpi_yoy("US")
    print("R09 INPUT | first-release levels %s..%s (%d months) | first-release breaks (monthly change differs from the "
          "latest vintage's by > 2 points, card-inputs entry item 5): %s | as registered, yoy(t) = FR(t) / FR(t-12) - 1 "
          "over every window, including the %d windows that hold a break | card-inputs rule: latest-vintage yoy in %d "
          "break-window months and %d months without a first-release yoy" % (
              frl.index.min(), frl.index.max(), len(frl), ", ".join(str(b) for b in forms["breaks"]) or "none",
              forms["n_break_window"], forms["n_break_window"], forms["n_no_fr"]))
    LAB9 = {"registered": "as registered (first-release yoy only)",
            "card_rule": "with the card-inputs break rule (latest-vintage yoy where a first-release break lies in the "
                         "12-month window or no first-release yoy exists)"}
    for f in ("registered", "card_rule"):
        c = RP2.cpi_compare(eng_us, forms[f])
        print("R09 INPUT | %s | US CPI yoy vs the engine's (OECD / FRED), %s..%s: months with both %d, correlation %s, "
              "mean absolute difference %s points | months where the engine has a value and this form none: %d" % (
                  f, RP2.DESIGN[0], RP2.DESIGN[1], c["n"], RP.cell(c["corr"], c["n"], "%.3f"),
                  RP.cell(c["mad"], c["n"], "%.2f"), c["lost"]))
    ed0, eh0 = RP2.pod_books(h, J, tok, days, "econ")
    e0 = RP2.window_stats(ed0, eh0, spx, E)
    print("R09 | Economic trend alone on the unchanged panel (one-part equal-risk book, k = 1): design %s (A2 report "
          "%.2f), holdout %s" % (RP.cell(e0["d_sr"], e0["d_n"]), facts["pods"]["econ"][0],
                                 RP.cell(e0["h_sr"], e0["h_n"])))
    for f in ("registered", "card_rule"):
        h9 = RP2.build_variant(M, a1, tok, cpi=forms[f])
        chg, sig = RP2.panel_changes(h, h9)
        print("R09 CHECK | %s | panel returns changed: %d cells | signal frames changed: %s | %s" % (
            f, sum(chg.values()), ", ".join(sig) or "none", "PASS" if not chg else "FAIL"))
        if chg:
            raise NotDone("the CPI swap changed panel returns")
        d9, hb9 = RP2.variant_books(h9, J, tok, days)
        print(RP2.item_line("R09", "the A2-final book, US CPI %s" % LAB9[f],
                            RP2.window_stats(d9["net"], hb9["net"], spx, E), base))
        ed, eh = RP2.pod_books(h9, J, tok, days, "econ")
        es = RP2.window_stats(ed, eh, spx, E)
        print("R09 | Economic trend alone, US CPI %s | design %s (unchanged panel %s) | holdout %s (unchanged panel "
              "%s)" % (f, RP.cell(es["d_sr"], es["d_n"]), RP.cell(e0["d_sr"], e0["d_n"]),
                       RP.cell(es["h_sr"], es["h_n"]), RP.cell(e0["h_sr"], e0["h_n"])))
    cpi_card = forms["card_rule"]
except Exception as e:  # noqa: BLE001
    item_fail("R09", e)

# ---- R10 free vs LSEG front-contract returns (design months)
try:
    import b1_curve as BC
    import lsegdata as LD
    print("R10 | free panel monthly return vs the LSEG c1 monthly return (rolled on LSEG's own contract identity: the "
          "contract c1 holds at month-end t, from its price at month-end t-1 on c1 or c2; identity from TR.ExpiryDate "
          "on c1 / c2, else the exchange rules of lseg_rules) per commodity market, overlapping months %s..%s; "
          "correlation and mean absolute difference (points per month) only; reading fixed at registration: "
          "correlation < %.1f or mean absolute difference > %.1f point -> 'free data doubtful'" % (
              RP2.DESIGN[0], RP2.DESIGN[1], RP2.R10_CORR, RP2.R10_MAD))
    lid, why = BC.lseg_lock_of(WORK)
    okl = lid == RP2.LSEG_LOCK
    print("R10 GATE | LSEG store work\\lseg | lock id %s | LOCK_LSEG_v5 %s | %s" % (
        (lid or why)[:16], RP2.LSEG_LOCK[:16], "PASS" if okl else "FAIL"))
    if not okl:
        raise NotDone("the LSEG store is not LOCK_LSEG_v5 (%s)" % (why if lid is None else "lock " + lid[:16]))
    roots = LD.roots_config()
    com = {r: rc for r, rc in roots.items() if str(rc.get("engine_market", "")).startswith("cm_")}
    ser, plid = RP2.lseg_series(WORK, com)
    if plid != RP2.LSEG_LOCK:
        raise NotDone("lsegdata.Panel lock %s is not LOCK_LSEG_v5" % plid[:16])
    rid = RP2.rule_identity(roots)
    by_mkt = {str(rc["engine_market"]): r for r, rc in com.items()}
    res = {}
    for k in sorted(c for c in free["R"].columns if c.startswith("cm_")):
        root = by_mkt.get(k)
        if root is None:
            print("R10 | %s | no LSEG root in lseg_roots.csv" % k)
            continue
        r, cnt = RP2.c1_returns(ser[root]["px"], ser[root]["ex"], root, rid, *RP2.DESIGN)
        s = RP2.r10_stats(free["R"][k], r)
        idc = "identity: TR.ExpiryDate %d, exchange rules %d, unidentified %d, no contract match %d, no price %d" % (
            cnt["observed"], cnt["rule"], cnt["unidentified"], cnt["unmatched"], cnt["no price"])
        if s["n"] < RP2.MIN_PRINT:
            print("R10 | %s (%s) | overlapping months %d (< 60: not printed) | %s" % (k, root, s["n"], idc))
            continue
        res[k] = s
        print("R10 | %s (%s) | overlapping months %d | correlation %.3f | mean absolute difference %.2f points per "
              "month | %s | free data doubtful: %s" % (k, root, s["n"], s["corr"], s["mad"], idc,
                                                       "yes" if s["doubtful"] else "no"))
    if res:
        cs = pd.Series({k: v["corr"] for k, v in res.items()})
        ms = pd.Series({k: v["mad"] for k, v in res.items()})
        fl = sorted(k for k, v in res.items() if v["doubtful"])
        print("R10 SUMMARY | markets with >= 60 overlapping months %d | correlation median %.3f, worst %.3f (%s) | mean "
              "absolute difference median %.2f, worst %.2f (%s) points per month | 'free data doubtful' %d: %s" % (
                  len(res), cs.median(), cs.min(), cs.idxmin(), ms.median(), ms.max(), ms.idxmax(), len(fl),
                  ", ".join(fl) or "none"))
    else:
        print("R10 SUMMARY | no market with >= 60 overlapping months")
except Exception as e:  # noqa: BLE001
    item_fail("R10", e)

# ---- ALL: R13 form (a) + R18 fill + R09 (card-inputs rule form), one line
try:
    if fills is None:
        raise NotDone("R18 not completed")
    if cpi_card is None:
        raise NotDone("R09 not completed")
    hA = RP2.build_variant(M, a1, tok, fills=fills, cpi=cpi_card)
    dA, hbA = RP2.variant_books(hA, J, tok, days)
    for lab_, bk in (("design", dA), ("holdout", hbA)):
        g = RP2.cost_gate(bk)
        if g["cost"] != (0.0, 0) or g["net"] != (0.0, 0):
            raise NotDone("the engine's cost is not reproduced on the combined %s run" % lab_)
    dn, dch = RP2.net_with(dA, "a")
    hn, hch = RP2.net_with(hbA, "a")
    print(RP2.item_line("ALL", "R13 form (a) + R18 filled panel + R09 US CPI with the card-inputs break rule "
                        "(engine cost reproduced on both combined runs)", RP2.window_stats(dn, hn, spx, E), base,
                        costs_extra(dch, dn, hch, hn)))
except Exception as e:  # noqa: BLE001
    item_fail("ALL", e)

print("REPAIRS2 JOB DONE")
print("=== END === %.0fs" % (time.time() - T0))
