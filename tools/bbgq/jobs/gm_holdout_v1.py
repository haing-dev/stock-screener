"""gm_holdout_v1: the ONE-TIME holdout run of the A2-final book gm-2.0.4-candidate-x1 (77374d7bef), 2011-01..E, k = 1
(gm/CHANGES.md "Holdout run (one time)", registered 2026-11-28 in 686e6b3 + c19388c BEFORE this code; TESTING_PROTOCOL
7.13), on the PC. A second run is not allowed: the job STOPs if work\\holdout_done_<freeze sha256>.txt exists.

1. STOP at once if lib\\FREEZE_2026-11-28.json is not the registered freeze record or the marker exists.
2. Checks (else STOP, nothing after 2010 read): gm code = engine_ref.json and = the freeze record; engine_ref.json
   sha256; engine gm-2.2.1 and the four config hashes; lib files = LIB_SHA (holdout.py and this job's build; the ten
   existing lib files and lsegdata / lseg_rules = the freeze record); the book / pod rows of lib\\gm\\trials.csv = the
   freeze digest (103 rows); the reports gm_a2_v1 (A2 facts), gm_core_v1 (CORE BOOK V1 EMPTY), gm_b2_v1 (B2 facts),
   gm_postb2_v1, each = its freeze line-normalised sha256; Bloomberg store LOCK_v2; card inputs LOCK_CARD_v1; free
   inputs (file list and sizes, original digest = the freeze record). LSEG is not read.
3. Sealed design part (as every job since A2): free arm vs reference; the A1 panel rebuilt, id = the registered A1
   PANEL ID (= the freeze record); the A2-final book as run = the A2 report (diag_a2.as_run); the four card rules on the
   sealed B2 view = the B2 report (held months, episodes, Sharpe); holdout.card4_r1 on the sealed view = b2_batch's
   card 4 R1 net exactly.
4. HOLDOUT UNLOCK (holdout.Unlock, tied to the freeze sha256). Gates, STOP on a FAIL (PASS / FAIL and counts only): the
   holdout panel = the A1 panel on 1975-01..2010-12; the unsealed runs = the sealed runs on the design months (judged
   book and BASE: positions and k = 0 net to 2010-12, k = 1 net to 2010-11); the four card nets = their sealed nets to
   2010-11; truncation at the 8 design dates and 2014-12-31, 2018-12-31, 2022-12-31 (no switch shortens it: the job
   STOPs if HOLDOUT_TEST_CUTS is set); the window rule.
5. Every statistic computed, every report line formed, then the marker written WITH every report line (the durable
   copy), then the lines printed: WINDOW,
   CRITERION x 6, CRITERIA NOTES, HOLDOUT VERDICT, EXPECTED SHARPE, CONSEQUENCE, QUARTER table, QUARTERLY VIEW, BOOK
   variants, ERA, POD, D5, P4, K1 FLAGGED SHARE, CARD x 4, CONTEXT, RULE 5, TRIAL ROW, HOLDOUT JOB DONE.
Nothing is written to lib\\, to the Bloomberg store or to work\\a1\\ (only the marker in work\\);
gm_engine.ensure_free_inputs (as in every job) rewrites work\\free\\inputs_manifest.json and unpacks missing files.
Needs: lib\\gm\\ (gm-2.2.1, trials.csv with the post-B2 rows), lib\\gm_engine.py, bbgdata.py, bbg_panel.py, a1_panel.py,
a2_batch.py, diag_a2.py, diag_preb.py, card_inputs.py, b2_batch.py, postb2.py, lsegdata.py, lseg_rules.py, holdout.py,
lib\\engine_ref.json, lib\\FREEZE_2026-11-28.json, work\\bbg\\ (LOCK_v2), work\\free\\gm_free_inputs.zip,
work\\free\\gm_card_inputs.zip, results\\gm_a2_v1.txt, gm_core_v1.txt, gm_b2_v1.txt, gm_postb2_v1.txt; work\\a1\\
(optional: the A1 panel file)."""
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
import zipfile  # noqa: E402

T0 = time.time()
WORK = os.environ.get("BBG_WORK", os.path.join(os.getcwd(), "work"))
FREE = os.path.join(WORK, "free")
LIB = os.path.join(os.getcwd(), "lib")
print("=== gm_holdout_v1 ===")

# the registered build of holdout.py (HOLDOUT_BUILD hash table); the other lib files are pinned by the freeze record
LIB_SHA = {"holdout.py": "c5c9e6bccbb87ed9df2bd636d1972bf18700753023602cb8e6fa4d1cd768bae8"}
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


# ---- 1. freeze record and marker, before anything else (CHECK_HOLDOUT M2: no switch can shorten a registered gate)
if "HOLDOUT_TEST_CUTS" in os.environ:
    stop("test hook HOLDOUT_TEST_CUTS is set: not the registered run (nothing read)")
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
    if os.path.exists(HO.marker_path(WORK)):
        stop("the holdout has already been run: marker work\\%s exists; a second run is not allowed" %
             os.path.basename(HO.marker_path(WORK)))
    print("PASS one-time marker work\\%s absent" % os.path.basename(HO.marker_path(WORK)))
    fr = json.load(open(FREEZE, encoding="utf-8"))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("freeze check failed: %s" % frames(e))

try:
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
    print("%s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | engine %s | %s" % (
        HO.VERSION, PS.VERSION, B2.VERSION, DP.VERSION, CIN.VERSION, DG.VERSION, A2.VERSION, A1.VERSION,
        bbgdata.VERSION, bbg_panel.VERSION, GE.VERSION, LD.VERSION, LR.VERSION, CF.ENGINE_VERSION,
        ", ".join("%s %s" % kv for kv in GE.lib_versions().items())))
    ref = json.load(open(os.path.join(LIB, "engine_ref.json"), encoding="utf-8"))
except Exception as e:  # noqa: BLE001
    stop("setup failed: %s" % frames(e))

# ---- 2. checks against the freeze record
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
    badl = []
    for n, want_sha in sorted(LIB_SHA.items()):
        p = os.path.join(LIB, n)
        got = sha(p) if os.path.exists(p) else "missing"
        print("%s lib %s | sha256 %s | registered %s" % ("PASS" if got == want_sha else "FAIL", n, got[:16],
                                                       want_sha[:16]))
        badl += [n] if got != want_sha else []
    if badl:
        stop("lib file differs from the registered build: %s" % ", ".join(badl))
    for n in sorted(list(fr["lib_sha256_existing"]) + list(fr["lib_sha256_lseg_code_imported_not_read"])):
        p = os.path.join(LIB, n)
        found["lib:" + n] = sha(p) if os.path.exists(p) else "missing"
    dg, nrow, _lines = DG.trial_rows_digest(os.path.join(gm_dir, "trials.csv"))
    found["trial_digest"], found["trial_rows"] = dg, nrow
    res_dir = os.environ.get("RESULTS_DIR", os.path.join(os.getcwd(), "results"))
    for r in REPORTS:
        p = os.path.join(res_dir, r)
        found["report:" + r] = PS.lines_sha(p) if os.path.exists(p) else "missing"
    facts, why = DG.a2_facts(os.path.join(res_dir, "gm_a2_v1.txt"))
    print("%s A2 report gm_a2_v1.txt: %s" % ("PASS" if facts else "FAIL", why))
    if not facts:
        stop("the gm_a2_v1 report is not usable (%s)" % why)
    okk, why = B2.core_facts(os.path.join(res_dir, "gm_core_v1.txt"))
    print("%s report gm_core_v1.txt: %s" % ("PASS" if okk else "FAIL", why))
    if not okk:
        stop("the gm_core_v1 report is not usable (%s)" % why)
    b2f, why = PS.b2_report_facts(os.path.join(res_dir, "gm_b2_v1.txt"))
    print("%s report gm_b2_v1.txt: %s" % ("PASS" if b2f else "FAIL", why))
    if not b2f:
        stop("the gm_b2_v1 report is not usable (%s)" % why)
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
    for k in sorted(found):
        m = [x for x in mism if x[0] == k]
        print("%s freeze item %s" % ("FAIL" if m else "PASS", k) + (
            " | registered %s | found %s" % (str(m[0][1])[:16], str(m[0][2])[:16]) if m else ""))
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
    cmp_ = A2.compare_saved(WORK, a1)
    print("%s A1 panel file work\\a1\\a1_panel_%s.pkl: %s" % ("FAIL" if cmp_.startswith("differs") else "PASS",
                                                              a1["panel_id"][:12], cmp_))
    if cmp_.startswith("differs"):
        stop("the saved A1 panel differs from the rebuild")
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
        print("%s B2 AS RUN | %s | held months %d | episodes %d | Sharpe %.2f (%d) | B2 report %d / %d, %.2f (%d)" % (
            "PASS" if okf else "FAIL", n, f["held"], f["episodes"], sr, len(r_["net"]), w["held"], w["episodes"],
            w["sr"], w["months"]))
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

# ---- 4. unlock and gates
try:
    tok = HO.Unlock(FREEZE, WORK, print)
except (HO.FreezeMismatch, HO.MarkerExists) as e:
    stop("unlock refused: %s" % type(e).__name__)
try:
    t = time.time()
    h = HO.build(M, a1, tok)
    pid = HO.panel_identity(h, a1)
    for lab, ok, n, mx, nm in pid:
        print("%s HOLDOUT PANEL = A1 PANEL (1975-01..2010-12) | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
            "PASS" if ok else "FAIL", lab, n, mx, nm))
    if not all(r[1] for r in pid):
        stop("the holdout panel differs from the A1 panel on the design months (no holdout statistic printed)")
    J, BA = CF.A1_INCUMBENT, CF.BASE
    bk = {"k1": HO.run(h, J, tok), "k0": HO.run(h, J, tok, "k0"), "d1": HO.run(h, J, tok, "k0", delay=1),
          "x2": HO.run(h, J, tok, cost_mult=2.0)}
    bb = {"k1": HO.run(h, BA, tok), "k0": HO.run(h, BA, tok, "k0")}
    ids = HO.book_identity({"pos": bk["k1"]["pos"], "net_k1": bk["k1"]["net"], "net_k0": bk["k0"]["net"]},
                           sealed["judged"], "judged book") + \
        HO.book_identity({"pos": bb["k1"]["pos"], "net_k1": bb["k1"]["net"], "net_k0": bb["k0"]["net"]},
                         sealed["BASE"], "BASE")
    ci_o = HO.card_inputs_open(card_files, tok)
    cv = HO.card_view(h, ci_o, tok)
    cn, held, _rules = HO.card_nets(cv)
    for n in HO.CARDS:
        ids.append(("%s net (<= 2010-11)" % n,) + HO.same(cn[n], card_s[n], HO.K1_CMP_END,
                                                          first=card_s[n].index[0]))
    for lab, ok, n, mx, nm in ids:
        print("%s UNSEALED = SEALED (design months) | %s | cells %d | max abs diff %.1e | missing-pattern %d" % (
            "PASS" if ok else "FAIL", lab, n, mx, nm))
    if not all(r[1] for r in ids):
        stop("the unsealed run differs from the sealed run on the design months (no holdout statistic printed)")
    print("holdout build and identities %.0fs" % (time.time() - t))
    t = time.time()
    dates = tuple(GE.CUT_DATES) + tuple(HO.HOLDOUT_CUTS)
    okt = HO.truncation(M, a1, card_files, tok, h, bk["k1"], cn, dates, print)
    print("%s HOLDOUT truncation | %d cut dates | %.0fs" % ("PASS" if okt else "FAIL", len(dates), time.time() - t))
    if not okt:
        stop("the holdout path fails the truncation test (no holdout statistic printed)")
    win = HO.window_end(h, bk["k1"]["net"])
    if win["problems"]:
        stop("window: %s (no holdout statistic printed)" % "; ".join(win["problems"]))
    print("PASS window rule | E found | months %d | no missing book month" % win["n"])
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("holdout gates failed: %s (no holdout statistic printed)" % frames(e))

# ---- 5. statistics and report lines (formed before the marker)
try:
    t = time.time()
    res = HO.compute(h, tok, bk, bb, cn, held, win, os.path.join(gm_dir, "trials.csv"), facts["book"]["k1"])
    lines = HO.report(res)
    lines.append("TRIAL ROW " + json.dumps(HO.trial_row(res, CF.ENGINE_VERSION), sort_keys=True))
    print("statistics formed %.0fs (not printed yet)" % (time.time() - t))
except SystemExit:
    raise
except Exception as e:  # noqa: BLE001
    stop("statistics failed before the marker: %s (no holdout statistic printed; a logged rerun is allowed)" % frames(e))

# ---- 6. marker, then the lines
try:
    mp = tok.mark(lines)
    print("MARKER written work\\%s | report lines sha256 %s | the marker holds every report line (the durable copy)" % (
        os.path.basename(mp), HO.lines_sha(lines)[:16]))
except Exception as e:  # noqa: BLE001
    stop("marker could not be written: %s (no holdout statistic printed)" % frames(e))
for x in lines:
    print(x)
print("HOLDOUT JOB DONE")
print("=== END === %.0fs" % (time.time() - T0))
