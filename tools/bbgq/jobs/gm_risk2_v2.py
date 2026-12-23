"""gm_risk2_v2: the deciding job of the risk version gm-3.1.0-risk2 (gm/CHANGES.md, entry "risk version
gm-3.1.0-risk2", registered 2026-12-21, and its ADDENDUM 2026-12-21; referee
docs/research/weakness_check/checks/REFEREE_RISK2_NO_CEILING.md), ON THE PC, ONE run (entry item 13 step 4). Queue it
only after the recheck of the corrections of CHECK_RISK2_CODE.md approves AND the report of gm_risk2_gate_a_v2 (gate
(a) PASS) is committed.

v2 = gm_risk2_v1 (approved as code by CHECK_RISK2_CODE.md, commit 537b1d3) with that check's corrections:
  M2  lib\\gm\\trials.csv must exist with the freeze record's book / pod digest (103 rows) in step 3, BEFORE any input
      is built; trial_rows checks it again (8 (g) wording);
  S2  RISK2's config hash pinned (3c0890a465) in step 5, and RISK2's definition, hash and the config about to run
      checked again right before the RISK2 books run;
  S3  each store copy compared with the sha256 that input step (f) accepted (not with a second read of the source);
  S5  every STOP names its consequence (entry item 8 letter, or the nearest registered case where the entry names none);
  S6  the plain summary is a function of the printed measures only: the registered label word for word, then the
      measured bound and point estimate (or "RETURN could not be computed");
  S7  the GATE R csv is written to the temporary folder and moved to results\\ only after the trial rows succeed; its
      name carries the run's UTC start time, so a repeat under 8 (g) cannot overwrite the first run's file;
  S8  the input record digest (zip sha256 + the 17 converted files) is printed for the run check to compare with the
      gate (a) job's report.
What is computed (the 22 reproduction figures + csv, RISK (i)-(iii), RETURN, letters 8d-8g and their conditions) is
unchanged from v1. gm_risk2_v1.py stays in the repository unchanged and is NEVER queued.

The job carries the tools/gm_risk files it imports (risk.py and run.py byte-identical to the repo, risk2.py, the input
manifest) and the GATE R file of 2026-12-10 inside itself (PAYLOAD at the end, sha256 checked), writes them to a
temporary folder and imports them from there. tools/gm_risk/build_risk2_job.py regenerates the PAYLOAD block.

Order (nothing of RISK2 is run before step 7; a STOP prints its reason and ends the job):
  1. header, running count 13, the job's own files: sha256 of every tools/gm_risk file written and imported (risk.py
     and run.py must equal their registered sha256: item 2) -> else STOP (job file damaged; nothing run).
  2. platform (Python, numpy, pandas, scipy) beside the first run's (item 4).
  3. gm code (lib\\gm) vs FREEZE_2026-11-28.json AND engine_ref.json: IDENTICAL; gm\\data vs engine_ref.json;
     engine_ref.json sha256 = the freeze record's; freeze record sha256; engine version; A1_INCUMBENT hash; the imported
     lib\\gm_engine.py and lib\\diag_a2.py = the freeze record's lib pins; lib\\gm\\trials.csv present with the
     freeze record's book / pod digest, 103 rows (M2) -> else STOP (item 4).
  4. the input check of the entry's ADDENDUM 2026-12-21 item 1 (a)-(g), in order (tools/gm_risk/inputs2.py): manifest
     sha256; work\\free\\gm_free_inputs.zip and its inputs_manifest.json (zip sha256 printed); its original digest =
     the freeze record's; its file set and original sha256 = the manifest's 239; every file on disk listed, none
     missing; each file exact or converted by record; counts exact / converted (222 / 17 expected). Any STOP: entry
     item 8 (b), before any input is built. run.py check_manifest is NOT called on the PC store. The checked files are
     then copied byte for byte (each copy compared) into the first run's layout (raw/, raw/research/) because run.py
     build_inputs reads that layout.
  5. configurations: incumbent (A1_INCUMBENT), gm-3.0.0-risk, F1 alone, F3 alone, RISK2; RISK2's config hash and its
     definition check (item 1) printed BEFORE any run.
  6. inputs built by run.py build_inputs UNCHANGED (free-data form, no A1 panel cells, design inputs cut at the seal,
     live inputs uncut); the four reproduction books run at k = 1, costs x1, wrappers installed, sealed and seal=None.
     REPRODUCTION GATE (item 5): every listed figure printed beside the 2026-12-10 figure, compared to its printed
     digits; gm-3.0.0-risk's seal=None net 2011-01..2026-09 vs the GATE R file of 2026-12-10 within 1e-8 in every
     month. Any FAIL -> STOP, no RISK2 book is run (entry item 8 (c)). Not trials (no trial row).
  7. RISK2 run (sealed, seal=None); the deciding block (item 6): RISK (i)-(iii), RETURN, the consequence letter
     (8d / 8e / 8f / 8g), the reported lines old beside new, the 2011-01..2026-09 lines (described only), the GATE R
     reference csv (written to the temporary folder, path and sha256 printed; moved to
     results\\gm_risk2_v2_risk2_net_2011-01_2026-09_<UTC start>.csv only after the trial rows succeed), the two trial
     rows for the lead to append (book / pod digest before and after, on a temporary copy of lib\\gm\\trials.csv),
     running count 13, a short summary in plain words (registered label word for word + the printed measures).
Print rules: statistics, counts, market names and months, hashes. No licensed series value, no per-date return except
the GATE R csv (RISK2's own monthly net, written to a file, not printed). gm's own console output is discarded unread.
Needs on the PC: lib\\gm\\ (gm-2.2.1 with trials.csv), lib\\gm_engine.py, lib\\diag_a2.py, lib\\engine_ref.json,
lib\\FREEZE_2026-11-28.json, work\\free\\raw\\ + work\\free\\research\\ (the store), work\\free\\gm_free_inputs.zip
(NOTE lines only). Writes: one csv in results\\ and a temporary folder (removed at the end). Nothing else.
"""
import os
import sys

sys.dont_write_bytecode = True          # importing writes no __pycache__ (also for the temporary package)

import base64  # noqa: E402
import contextlib  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
import zlib  # noqa: E402

JOB = "gm_risk2_v2"
JOB_VERSION = "gm_risk2_v2 1.1.0 (gm_risk2_v1 1.0.0 + CHECK_RISK2_CODE.md M2, S2, S3, S5, S6, S7, S8)"
RUNNING_COUNT = 13
RISK2_HASH = "3c0890a465"               # S2: gm.config.cfg_hash(RISK2), printed at the build and by the code check
BOOK_POD_ROWS = 103                     # M2: the freeze record's book / pod rows of gm/trials.csv

# registered sha256 (entry items 2, 4, 5); risk2.py and __init__.py are pinned by PAYLOAD_SHA below
RISK_PY_SHA = "5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5"
RUN_PY_SHA = "51ca76ce75d38e22b021e45feab93b7c569845dca9f0f0b02adfb534014df5c0"
MANIFEST_SHA = "ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76"
GATE_R_OLD_SHA = "7582128610d1521850d8bdd344e95d4b5a2f1d92a1335450425d044238320bf4"
FREEZE_NAME = "FREEZE_2026-11-28.json"
FREEZE_SHA = "e0a9c597fe0b0140f5d14427861e30746807de033690d97f95a0d590ebc1396e"
N_EXPECTED = 432
CSV_TOL = 1e-8
GATE_R_STEM = "gm_risk2_v2_risk2_net_2011-01_2026-09"
GATE_R_REPO = "docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv"
FIRST_RUN_PLATFORM = "not recorded"

# the four reproduction books (entry item 5) and RISK2; labels as printed
INC, PKG, F1A, F3A, R2L = "incumbent", "gm-3.0.0-risk", "F1 alone", "F3 alone", "RISK2"
REPRO_BOOKS = (INC, PKG, F1A, F3A)

# The 2026-12-10 report (docs/research/global_macro/review_2026-12-10/risk_run/RISK_RUN_REPORT.txt) as printed: the
# reproduction gate compares the reproduced figure, formatted as that report formats it, with these strings.
REF = {
    ("sharpe", INC, "1975-1989"): "1.219", ("sharpe", INC, "1990-2010"): "1.578",
    ("sharpe", PKG, "1975-1989"): "1.113", ("sharpe", PKG, "1990-2010"): "1.401",
    ("sharpe", F1A, "1975-1989"): "1.211", ("sharpe", F1A, "1990-2010"): "1.510",
    ("sharpe", F3A, "1975-1989"): "1.256", ("sharpe", F3A, "1990-2010"): "1.567",
    ("i", INC): "fx_brl 1999-01 -0.09893", ("i", PKG): "eq_au_asx 1987-10 -0.04490",
    ("ii", INC, "1975-1989"): "0.2000", ("ii", INC, "1990-2010"): "0.2619",
    ("ii", PKG, "1975-1989"): "0.0778", ("ii", PKG, "1990-2010"): "0.0079",
    ("iii", INC): "0.10946", ("iii", PKG): "0.09541",
    ("ret", "n"): "432", ("ret", "dsr"): "-0.1457", ("ret", "lb95"): "-0.2634", ("ret", "p"): "0.9574",
    # ADDENDUM 2026-12-21 item 6: gated, source the RESULT paragraph of the entry "risk candidate gm-3.0.0-risk"
    ("sharpe7510", INC): "1.429", ("sharpe7510", PKG): "1.284",
}
# printed beside, NOT gating: the report's 2011-2026 Sharpe of the four books
INFO_LATE = {INC: "0.373", PKG: "0.315", F1A: "0.381", F3A: "0.346"}

LABEL_A = ("Shadow line. A second version of the risk rules, without the cost limit. We picked it in December 2026 "
           "after seeing how the first version and each of its three rules did on old data. Not tested.")
LABEL_B = ("Shadow line. A second version of the risk rules, without the cost limit. On 1975-2010 it earned less per "
           "unit of risk than the main book, by more than the 0.10 we allow. We picked it in December 2026 after "
           "seeing how the first version and each of its three rules did on old data. Not tested.")


# S5: the consequence printed with every STOP (entry item 8; where the entry names no letter, the nearest one)
CONSEQ = {
    "pre": "consequence: none named by the entry for a stop before the input check (nothing was built or run); "
           "nearest registered case entry item 8 (c) (the cause is found; a fix that changes no written definition "
           "allows ONE repeat); the lead and the run check confirm whether this counts as that repeat",
    "8a": "consequence: entry item 8 (a), closed 'not built', no line",
    "8b": "consequence: entry item 8 (b), closed 'not run: registered inputs not available', no line; no substitute "
          "store",
    "store": "consequence: none named by the entry (the store passed the input check but a copy of it does not equal "
             "the accepted sha256): if the store itself no longer matches the manifest, entry item 8 (b); otherwise "
             "the nearest registered case is entry item 8 (c) (ONE repeat after the cause is found)",
    "8c": "consequence: entry item 8 (c): no RISK2 number exists; the cause is found; a fix that changes no written "
          "definition allows ONE repeat; a second failure closes the entry 'not run cleanly'",
    "8c_near": "consequence: none named by the entry for this stop; the nearest registered case is entry item 8 (c) "
               "(no RISK2 number exists; the cause is found; a fix that changes no written definition allows ONE "
               "repeat; a second failure closes the entry 'not run cleanly')",
    "8g": "consequence: entry item 8 (g): the consequence waits; the error is fixed without changing any written "
          "definition and the job is repeated once, both outputs kept; a second error closes the entry 'not run "
          "cleanly'",
}


class Stop(Exception):
    """A registered stop: the reason and its consequence (CONSEQ key) are printed, nothing after it is run."""

    def __init__(self, msg, conseq="pre"):
        super().__init__(msg)
        self.conseq = conseq


def gate_r_name(stamp):
    """S7: the GATE R file name in results\\ carries the run's UTC start time (YYYYmmddTHHMMSSZ)."""
    return "%s_%s.csv" % (GATE_R_STEM, stamp)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    with open(p, "rb") as f:
        return sha_bytes(f.read())


def frames(e):
    """Exception type and code frames only (no message text); numbers with 3+ decimals scrubbed anyway."""
    tb = traceback.extract_tb(e.__traceback__)[-6:]
    txt = "%s at %s" % (type(e).__name__, " <- ".join("%s:%d %s" % (os.path.basename(f.filename), f.lineno, f.name)
                                                       for f in reversed(tb)))
    return re.sub(r"-?\d+\.\d{3,}", "<num>", txt)


def payload_bytes(rel):
    return zlib.decompress(base64.b64decode("".join(PAYLOAD[rel])))


# ===================================================================================================================
# pure functions (tested on invented data by tests/gm_risk2_smoke.py)
# ===================================================================================================================
def figures(RUN, ST, CF, runs_d, runs_l):
    """The reproduction figures, formatted as the 2026-12-10 report formats them (keys as REF)."""
    a, b = RUN.DESIGN
    fig = {}
    for lab in REPRO_BOOKS:
        for era, ea, eb in RUN.ERAS:
            s = RUN.era_stats(runs_d[lab]["bk"]["net"].loc[ea:eb])
            fig[("sharpe", lab, era)] = "n/a" if s is None else "%.3f" % s["sr"]
    for lab in (INC, PKG):
        v, w = RUN.largest_loss(runs_d[lab]["bk"], a, b)
        fig[("i", lab)] = ("%s %s %.5f" % w[0]) if w else "n/a"
        for era, ea, eb in RUN.ERAS:
            s_, _n, _c = RUN.limit_share(runs_d[lab]["bk"], runs_d[lab]["rec"], ea, eb)
            fig[("ii", lab, era)] = "%.4f" % s_
        r_, _cy = RUN.cost_per_risk(runs_d[lab]["bk"], a, b)
        fig[("iii", lab)] = "%.5f" % r_
    ni = runs_d[INC]["bk"]["net"].loc[a:b]
    nc = runs_d[PKG]["bk"]["net"].loc[a:b]
    for lab, n_ in ((INC, ni), (PKG, nc)):
        fig[("sharpe7510", lab)] = "%.3f" % ST.sharpe(n_.dropna())
    r = ST.paired_sr_test(ni, nc, n=10000, block=6, seed=CF.TEST_SEED)
    fig[("ret", "n")] = "%d" % r["n"]
    fig[("ret", "dsr")] = "%.4f" % r["dsr"]
    fig[("ret", "lb95")] = "%.4f" % r["lb95"]
    fig[("ret", "p")] = "%.4f" % r["p"]
    return fig


def read_net_csv(path):
    """The GATE R csv form of run.py save_gate_r: header 'month,net', one line per month. -> {month: float or None}."""
    out = {}
    with open(path, encoding="utf-8") as f:
        head = f.readline().strip()
        if head != "month,net":
            raise ValueError("not a GATE R csv (header)")
        for line in f:
            line = line.strip()
            if not line:
                continue
            m, v = line.split(",", 1)
            out[m] = float(v) if v != "" else None
    return out


def csv_compare(series, ref):
    """series (PeriodIndex -> float, the months 2011-01..2026-09) vs the reference dict. -> (ok, months compared,
    months that differ (set, missing or > CSV_TOL), largest absolute difference)."""
    got = {str(k): (None if v != v else float(v)) for k, v in series.items()}
    months = sorted(set(got) | set(ref))
    bad, mx = 0, 0.0
    for m in months:
        if m not in got or m not in ref:
            bad += 1
            continue
        a, b = got[m], ref[m]
        if a is None or b is None:
            bad += int((a is None) != (b is None))
            continue
        d = abs(a - b)
        mx = max(mx, d)
        bad += d > CSV_TOL
    ok = bad == 0 and set(got) == set(ref) and len(months) > 0
    return ok, len(months), bad, mx


def gate_rows(fig, ref):
    """-> list of (key, 2026-12-10 figure, reproduced figure, pass) in REF order."""
    return [(k, want, fig.get(k, "missing"), fig.get(k) == want) for k, want in ref.items()]


def key_txt(k):
    return " ".join(str(x) for x in k)


def letter(RUN, m, n_expected=N_EXPECTED):
    """The consequence letter of entry item 8 from the measures dict m ('i', 'ii', 'iii', 'ret' as run.py decide):
    'g' when n is not n_expected or RISK2's net series is identical to the incumbent's; else run.py decide (its 7a /
    7b / 7c = this entry's d / e / f; ties and missing values as written there and in item 6)."""
    dec = RUN.decide(m)
    r = m["ret"]
    g_why = []
    if r.get("n") != n_expected:
        g_why.append("n %s is not %d" % (r.get("n"), n_expected))
    if r.get("identical") or m.get("identical_series"):
        g_why.append("RISK2's net series is identical to the incumbent's")
    dec["letter"] = "g" if g_why else {"7a": "d", "7b": "e", "7c": "f"}[dec["consequence"]]
    dec["g_why"] = g_why
    return dec


# ===================================================================================================================
# the job
# ===================================================================================================================
class Job:
    def __init__(self, local=None, out=None, ref=None, n_expected=N_EXPECTED, cfgs=None, inputs=None, ref_csv=None,
                 keep_tmp=False):
        self.local = local or os.getcwd()
        self.lib = os.path.join(self.local, "lib")
        self.work = os.environ.get("BBG_WORK", os.path.join(self.local, "work"))
        self.free = os.path.join(self.work, "free")
        self.results = os.environ.get("RESULTS_DIR", os.path.join(self.local, "results"))
        self.out = out or (lambda s="": print(s, flush=True))
        self.ref = REF if ref is None else ref
        self.n_expected = n_expected
        self._cfgs = cfgs                 # tests: configs cut to a synthetic panel
        self._inputs = inputs             # tests: synthetic inputs
        self.ref_csv = ref_csv
        self.keep_tmp = keep_tmp
        self.manifest_path = None         # tests only: a fake manifest (None = the job's registered copy)
        self.manifest_sha = None          # tests only: a fake manifest's sha256 (None = the registered one)
        self.freeze_digest = None         # tests only: a fake original digest (None = the freeze record's)
        self.tmp = None
        self.ran = []                     # labels of the books run, in order (read by the tests)
        self.phase = "checks"
        self.t0 = time.time()
        self.start = dt.datetime.now(dt.timezone.utc)
        self.stamp = self.start.strftime("%Y%m%dT%H%M%SZ")
        self.gate_r_path = None
        self.input_record = None

    # ---- 1. the job's own files
    def materialize(self):
        o = self.out
        self.tmp = tempfile.mkdtemp(prefix="gm_risk2_")
        root = os.path.join(self.tmp, "pkg")
        bad = []
        for rel in sorted(PAYLOAD):
            data = payload_bytes(rel)
            p = os.path.join(root, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(data)
            got = sha_file(p)
            ok = got == PAYLOAD_SHA[rel]
            o("JOB FILE %s | sha256 %s | registered %s | %s" % (rel, got, PAYLOAD_SHA[rel], "PASS" if ok else "FAIL"))
            bad += [rel] if not ok else []
        for rel, want in (("tools/gm_risk/risk.py", RISK_PY_SHA), ("tools/gm_risk/run.py", RUN_PY_SHA),
                          ("tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt", MANIFEST_SHA),
                          ("ref/candidate_net_2011-01_2026-09.csv", GATE_R_OLD_SHA)):
            if PAYLOAD_SHA.get(rel) != want:
                bad.append(rel + " (not the registered file)")
        if bad:
            raise Stop("the job file is damaged (%s); nothing run" % ", ".join(bad))
        if root not in sys.path:
            sys.path.insert(0, root)
        from tools.gm_risk import risk as RK
        from tools.gm_risk import run as RUN
        from tools.gm_risk import risk2 as R2
        from tools.gm_risk import inputs2 as I2
        self.RK, self.RUN, self.R2, self.I2 = RK, RUN, R2, I2
        imp = {"tools/gm_risk/__init__.py": sys.modules["tools.gm_risk"].__file__, "tools/gm_risk/risk.py": RK.__file__,
               "tools/gm_risk/run.py": RUN.__file__, "tools/gm_risk/risk2.py": R2.__file__,
               "tools/gm_risk/inputs2.py": I2.__file__,
               "tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt": RUN.MANIFEST}
        for rel, p in imp.items():
            got = sha_file(p)
            ok = got == PAYLOAD_SHA[rel]
            o("IMPORTED %s | sha256 %s | %s | from %s" % (rel, got, "PASS" if ok else "FAIL",
                                                         "the job's copy" if p.startswith(root) else "elsewhere"))
            bad += [rel] if not ok else []
        if RUN.MANIFEST_SHA != MANIFEST_SHA:
            bad.append("run.MANIFEST_SHA")
        if bad:
            raise Stop("an imported tools/gm_risk file is not the registered one (%s); nothing run" % ", ".join(bad))
        o("risk.py %s | run.py %s | risk2.py %s | byte-identical to the repository files (sha256 above)" % (
            RK.VERSION, RUN.JOB_VERSION, R2.VERSION))
        if self.ref_csv is None:
            self.ref_csv = os.path.join(root, "ref", "candidate_net_2011-01_2026-09.csv")

    # ---- 2. platform
    def platform(self):
        import platform as PF
        import numpy
        import pandas
        try:
            import scipy
            sv = scipy.__version__
        except Exception:  # noqa: BLE001
            sv = "missing"
        refp = self._engine_ref().get("libraries", {})
        self.out("PLATFORM now (this PC): python %s, numpy %s, pandas %s, scipy %s | first risk run (2026-12-10): %s | "
                 "engine_ref.json's versions (made %s): %s" % (
                     PF.python_version(), numpy.__version__, pandas.__version__, sv, FIRST_RUN_PLATFORM,
                     self._engine_ref().get("made", "?"),
                     ", ".join("%s %s" % (k, refp[k]) for k in ("python", "numpy", "pandas", "scipy") if k in refp)))

    def _engine_ref(self):
        p = os.path.join(self.lib, "engine_ref.json")
        return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}

    # ---- 3. gm code vs the freeze record and engine_ref.json
    def check_engine(self):
        o = self.out
        import gm
        import gm_engine as GE
        import diag_a2 as DG
        from gm import config as CF
        fp = os.path.join(self.lib, FREEZE_NAME)
        ep = os.path.join(self.lib, "engine_ref.json")
        bad = []
        if not (os.path.exists(fp) and os.path.exists(ep)):
            raise Stop("lib\\%s or lib\\engine_ref.json not found" % FREEZE_NAME)
        fs = sha_file(fp)
        o("FREEZE lib\\%s sha256 %s | registered %s | %s" % (FREEZE_NAME, fs, FREEZE_SHA,
                                                            "PASS" if fs == FREEZE_SHA else "FAIL"))
        if fs != FREEZE_SHA:
            raise Stop("the freeze record is not the registered one")
        fr = json.load(open(fp, encoding="utf-8"))
        ref = json.load(open(ep, encoding="utf-8"))
        gm_dir = os.path.dirname(os.path.abspath(gm.__file__))
        here = GE.gm_code_hashes(gm_dir)
        same_f = here == fr["engine"]["gm_files_sha256"]
        same_r = here == ref["code"]["gm_files_sha256"]
        es = sha_file(ep)
        same_e = es == fr["engine"]["engine_ref_json_sha256"]
        gd = GE.gm_data_hashes(gm_dir)
        same_d = gd == ref["code"].get("gm_data_sha256", {})
        o("GM CODE (%d files, %s) vs freeze record %s: %s | vs engine_ref.json: %s | gm\\data (%d files) vs "
          "engine_ref.json: %s | engine_ref.json sha256 %s vs freeze: %s" % (
              len(here), gm_dir, FREEZE_NAME, "IDENTICAL" if same_f else "DIFFERS", "IDENTICAL" if same_r else "DIFFERS",
              len(gd), "IDENTICAL" if same_d else "DIFFERS", es[:16], "IDENTICAL" if same_e else "DIFFERS"))
        for k in sorted(set(here) | set(fr["engine"]["gm_files_sha256"])):
            if here.get(k) != fr["engine"]["gm_files_sha256"].get(k):
                o("   gm file differs: %s" % k)
        bad += [] if (same_f and same_r and same_d and same_e) else ["gm code / data / engine_ref.json"]
        ev, ih = CF.ENGINE_VERSION, CF.cfg_hash(CF.A1_INCUMBENT)
        o("ENGINE %s (freeze %s) | A1_INCUMBENT %s hash %s (freeze %s)" % (
            ev, fr["engine"]["version"], CF.A1_INCUMBENT["name"], ih, fr["book_judged"]["cfg_hash"]))
        bad += [] if (ev == fr["engine"]["version"] and ih == fr["book_judged"]["cfg_hash"]) else ["engine / A1"]
        pins = fr["lib_sha256_existing"]
        for n, mod in (("gm_engine.py", GE), ("diag_a2.py", DG)):
            got = sha_file(mod.__file__)
            ok = got == pins.get(n)
            o("LIB %s (imported from %s) sha256 %s | freeze %s | %s" % (n, os.path.dirname(mod.__file__), got[:16],
                                                                       str(pins.get(n))[:16], "PASS" if ok else "FAIL"))
            bad += [] if ok else [n]
        self.freeze = fr
        self.gm_dir = gm_dir
        # M2: the trial log that trial_rows will copy, checked BEFORE any input is built
        tp = os.path.join(gm_dir, "trials.csv")
        want = (fr["trial_log"]["digest"], fr["trial_log"]["book_pod_rows"])
        if not os.path.exists(tp):
            o("TRIAL LOG PREFLIGHT %s not found | FAIL" % tp)
            bad.append("lib\\gm\\trials.csv missing")
        else:
            try:
                got = tuple(DG.trial_rows_digest(tp)[:2])
            except Exception as e:  # noqa: BLE001
                got = ("not readable (%s)" % type(e).__name__, -1)
            tok = got == want and want[1] == BOOK_POD_ROWS
            o("TRIAL LOG PREFLIGHT %s book / pod digest %s (%d rows) | freeze %s (%d rows) | %s" % (
                tp, str(got[0])[:16], got[1], want[0][:16], want[1], "PASS" if tok else "FAIL"))
            bad += [] if tok else ["lib\\gm\\trials.csv book / pod digest"]
        if bad:
            raise Stop("not the registered engine (%s): entry item 4, nothing run" % ", ".join(bad))

    # ---- 4. the store (entry ADDENDUM 2026-12-21 item 1; run.py check_manifest is NOT called on the PC store)
    def check_store(self):
        o = self.out
        I2 = self.I2
        try:
            res = I2.check(self.free, self.manifest_path or self.RUN.MANIFEST, self.freeze_digest or
                           self.freeze["data"]["free_inputs_original_digest"], o,
                           manifest_sha=self.manifest_sha or I2.MANIFEST_SHA)
        except I2.InputStop as e:
            raise Stop("input check %s: entry item 8 (b), closed 'not run: registered inputs not available'; no "
                       "substitute store; nothing was built" % e, "8b")
        self.input_counts = (res["exact"], res["converted"])
        self.input_record = res.get("record_digest")
        o("INPUTS exact %d, converted by record %d | gm_free_inputs.zip sha256 %s | input record digest %s (S8: equal "
          "to the gate (a) job's line, checked by CHECK_RISK2_RUN.md)" % (res["exact"], res["converted"],
                                                                         res["zip_sha"], self.input_record))
        # run.py build_inputs reads raw/ with research/ inside it (the first run's layout): the checked files are
        # copied byte for byte into that layout in a temporary folder and every copy is compared with the sha256 that
        # input step (f) accepted for it (S3: the manifest's for an exact file, the zip's recorded one if converted)
        store = os.path.join(self.tmp, "store", "raw")
        bad = 0
        for rel, src in sorted(res["files"].items()):
            sub, rest = rel.split("/", 1)
            dst = os.path.join(store, *rest.split("/")) if sub == "raw" else os.path.join(store, "research",
                                                                                          *rest.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            bad += sha_file(dst) != res["sha"].get(rel)
        o("STORE the %d checked files copied byte for byte into the first run's layout (raw/, raw/research/) for "
          "run.py build_inputs: copies equal to the sha256 accepted by input step (f) %d of %d" % (
              len(res["files"]), len(res["files"]) - bad, len(res["files"])))
        if bad:
            raise Stop("a copy of the store differs from the sha256 the input check accepted (nothing was built)",
                       "store")
        self.store = store

    # ---- 5. configurations
    def configs(self):
        if self._cfgs is not None:
            return self._cfgs
        from gm import config as CF
        RK, R2 = self.RK, self.R2
        return {INC: CF.A1_INCUMBENT, PKG: RK.RISK_CANDIDATE, F1A: RK.F1_ALONE, F3A: RK.F3_ALONE, R2L: R2.RISK2}

    def print_configs(self):
        from gm import config as CF
        o, RK, R2 = self.out, self.RK, self.R2
        for lab, cfg in self.configs().items():
            o("CONFIG %-14s %s" % (lab, R2.describe(cfg)))
            RK.check_supported(cfg)
        pr = R2.check_definition()
        o("RISK2 DEFINITION (item 1) %s | config hash %s | %s" % (
            R2.NAME, R2.config_hash(), "PASS: A1_INCUMBENT + deep copies of risk.VOL_FLOOR and risk.GROSS_WEIGHTS, no "
            "cost_ceiling key" if not pr else "FAIL " + "; ".join(pr)))
        if pr:
            raise Stop("RISK2 is not the registered definition (entry item 8 (a)); nothing run", "8a")
        h = CF.cfg_hash(R2.RISK2)
        o("RISK2 config hash %s printed before any run (risk.py's wrappers read vol_floor; F3 = gross_weights; no F2) "
          "| registered %s | %s" % (h, RISK2_HASH, "PASS" if h == RISK2_HASH else "FAIL"))
        if h != RISK2_HASH:
            raise Stop("RISK2's config hash %s is not the registered %s (entry item 8 (a)); nothing run" % (
                h, RISK2_HASH), "8a")

    def recheck_risk2(self):
        """S2: right before the RISK2 books run: RISK2's definition and hash again, and the config about to run (the
        job's own R2.RISK2 object outside tests; never a cost_ceiling key)."""
        from gm import config as CF
        R2 = self.R2
        c = self.configs()[R2L]
        pr = R2.check_definition()
        h = CF.cfg_hash(R2.RISK2)
        if "cost_ceiling" in c:
            pr.append("the config about to run holds a cost_ceiling key")
        if self._cfgs is None and c is not R2.RISK2:
            pr.append("the config about to run is not risk2.RISK2")
        if h != RISK2_HASH:
            pr.append("config hash %s is not %s" % (h, RISK2_HASH))
        self.out("RISK2 RECHECK right before its books run: definition, hash %s, config to run | %s" % (
            h, "PASS" if not pr else "FAIL " + "; ".join(pr)))
        if pr:
            raise Stop("RISK2 is not the registered definition right before its run (entry item 8 (a)); no RISK2 "
                       "book was run", "8a")

    # ---- 6. inputs and runs
    def build_inputs(self):
        if self._inputs is not None:
            return self._inputs
        t = time.time()
        inp = self.RUN.build_inputs(self.store)
        self.out("INPUTS built by run.py build_inputs (free-data form, no A1 panel cells) (%.0fs): design inputs cut "
                 "at the seal vs uncut inputs on design months, cells that differ (expected 0): %s" % (
                     time.time() - t, ", ".join("%s %d" % kv for kv in inp["agree"].items())))
        if any(v != 0 for v in inp["agree"].values()):
            raise Stop("the design inputs and the uncut inputs disagree on design months (before any RISK2 book "
                       "was run)", "8c_near")
        return inp

    def check_names(self, columns):
        o = self.out
        bad, labs = [], []
        for lab, cfg in self.configs().items():
            pr = self.R2.validate_names(cfg, columns) if cfg.get("vol_floor") or cfg.get("gross_weights") else []
            o("NAMES %-14s vs %d panel columns: %s" % (lab, len(columns), "PASS" if not pr else "FAIL " + "; ".join(pr)))
            bad += pr
            labs += [lab] if pr else []
        if bad:
            raise Stop("config names do not fit the panel columns (%s)" % ", ".join(labs),
                       "8a" if R2L in labs else "8c_near")

    def run_books(self, inputs, seal, labels):
        """As run.py run_books (k = 1, costs x1, wrappers installed, one capture record per book), for these labels."""
        from gm import execution as EX
        RK = self.RK
        R, D, S, days = inputs
        cfgs = self.configs()
        out = {}
        with RK.installed():
            for lab in labels:
                self.ran.append((lab, seal))
                with RK.capture() as cap, contextlib.redirect_stdout(io.StringIO()):
                    bk = EX.run_k1(R, cfgs[lab], D, S, days, seal=seal)
                if len(cap) != 1 or cap[0].get("pos_after_cap") is None:
                    raise RuntimeError("capture: expected one gm.book.run record with the capped positions, got %d" %
                                       len(cap))
                out[lab] = {"bk": bk, "rec": cap[0], "cfg": cfgs[lab]}
        if RK.is_installed():
            raise RuntimeError("wrappers still installed after the runs")
        return out

    # ---- reproduction gate (item 5)
    def reproduce(self, runs_d, runs_l, fig=None):
        from gm import config as CF
        from gm import stats as ST
        o, RUN = self.out, self.RUN
        o("")
        o("=" * 100)
        o("REPRODUCTION GATE (entry item 5): incumbent, gm-3.0.0-risk, F1 alone, F3 alone at k = 1, costs x1, sealed "
          "design run and seal=None run; 2026-12-10 figure beside the reproduced figure, to its printed digits")
        o("=" * 100)
        fig = figures(RUN, ST, CF, runs_d, runs_l) if fig is None else fig
        rows = gate_rows(fig, self.ref)
        for k, want, got, ok in rows:
            o("REPRO %-32s | 2026-12-10 %-26s | now %-26s | %s" % (key_txt(k), want, got, "PASS" if ok else "FAIL"))
        la, lb = RUN.LATE[1], RUN.LATE[2]
        s = runs_l[PKG]["bk"]["net"].loc[la:lb]
        try:
            refc = read_net_csv(self.ref_csv)
            okc, nm, nb, mx = csv_compare(s, refc)
        except Exception as e:  # noqa: BLE001
            okc, nm, nb, mx = False, 0, -1, float("nan")
            o("REPRO csv not read (%s)" % type(e).__name__)
        o("REPRO gm-3.0.0-risk seal=None net %s..%s vs candidate_net_2011-01_2026-09.csv (sha256 %s): months %d | "
          "months differing (> %.0e, or set on one side only) %d | largest abs difference %.1e | %s" % (
              la, lb, GATE_R_OLD_SHA[:16], nm, CSV_TOL, nb, mx, "PASS" if okc else "FAIL"))
        npass = sum(1 for r in rows if r[3]) + int(okc)
        ntot = len(rows) + 1
        ok = npass == ntot
        o("REPRODUCTION GATE %s | %d of %d figures reproduced" % ("PASS" if ok else "FAIL", npass, ntot))
        if not ok:
            raise Stop("the reproduction gate failed: entry item 8 (c); no RISK2 book was run and no RISK2 number "
                       "exists; find the cause; a fix that changes no written definition allows ONE repeat", "8c")
        return fig

    # ---- 7. the deciding run
    def deciding(self, rd, rl, r2d, r2l):
        from gm import book as B  # noqa: F401  (the measures import it)
        from gm import config as CF
        from gm import stats as ST
        import numpy as np
        import pandas as pd
        o, RUN = self.out, self.RUN
        a, b = RUN.DESIGN
        inc, r2 = rd[INC], r2d[R2L]
        books_d = dict(rd, **r2d)
        books_l = dict(rl, **r2l)
        m = {"ii": {}}
        o("")
        o("=" * 100)
        o("DESIGN BLOCK (entry item 6): sealed runs (seal='design'), k = 1, costs x 1, earning months %s..%s; "
          "candidate = RISK2 %s (hash %s), incumbent = the run of item 5" % (a, b, self.R2.NAME,
                                                                             CF.cfg_hash(r2["cfg"])))
        o("=" * 100)
        vi, wi = RUN.largest_loss(inc["bk"], a, b)
        vc, wc = RUN.largest_loss(r2["bk"], a, b)
        vp, _wp = RUN.largest_loss(rd[PKG]["bk"], a, b)
        m["i"] = {"inc": vi, "cand": vc}
        o("RISK (i) largest single-market loss (position decided at m-1 x k = 1 return in m, before costs, fraction of "
          "capital): incumbent %.5f | RISK2 %.5f | holds if RISK2's is strictly above (a tie does not hold): %s | "
          "old: gm-3.0.0-risk %.5f" % (vi, vc, "HOLDS" if np.isfinite(vi) and np.isfinite(vc) and vc > vi else
                                       "DOES NOT HOLD", vp))
        for lab, w in ((INC, wi), (R2L, wc)):
            o("   five largest losses %-9s: %s" % (lab, "; ".join("%s %s %.5f" % x for x in w)))
        for era, ea, eb in RUN.ERAS:
            si, ni, ci = RUN.limit_share(inc["bk"], inc["rec"], ea, eb)
            sc, nc, cc = RUN.limit_share(r2["bk"], r2["rec"], ea, eb)
            sp, npk, cp = RUN.limit_share(rd[PKG]["bk"], rd[PKG]["rec"], ea, eb)
            m["ii"][era] = {"inc": si, "cand": sc}
            verdict = ("NOT APPLICABLE (incumbent 0), counts as held" if si == 0 else
                       ("HOLDS" if np.isfinite(si) and np.isfinite(sc) and sc < si else "DOES NOT HOLD"))
            o("RISK (ii) %s share of earning months cut by the 5x limit (own weighted gross after the per-market cap > "
              "5.0; RISK2 with the F3 weights): incumbent %.4f (%d of %d) | RISK2 %.4f (%d of %d) | strictly lower: %s "
              "| old: gm-3.0.0-risk %.4f (%d of %d)" % (era, si, ci, ni, sc, cc, nc, verdict, sp, cp, npk))
        ri, ci_ = RUN.cost_per_risk(inc["bk"], a, b)
        rc, cc_ = RUN.cost_per_risk(r2["bk"], a, b)
        rp, cp_ = RUN.cost_per_risk(rd[PKG]["bk"], a, b)
        m["iii"] = {"inc": ri, "cand": rc}
        o("RISK (iii) cost per unit of risk (mean cost charged x 12 / std of monthly gross x sqrt 12): incumbent %.5f "
          "(cost %.3f%% of capital a year) | RISK2 %.5f (cost %.3f%% a year) | not higher (a tie holds): %s | old: "
          "gm-3.0.0-risk %.5f (%.3f%%)" % (ri, ci_, rc, cc_, "HOLDS" if np.isfinite(ri) and np.isfinite(rc) and
                                           rc <= ri else "DOES NOT HOLD", rp, cp_))
        ni_ = inc["bk"]["net"].loc[pd.Period(a, "M"):pd.Period(b, "M")]
        nc_ = r2["bk"]["net"].loc[pd.Period(a, "M"):pd.Period(b, "M")]
        r = ST.paired_sr_test(ni_, nc_, n=10000, block=6, seed=CF.TEST_SEED)
        m["ret"] = r
        jj = pd.concat([ni_, nc_], axis=1).dropna()
        m["identical_series"] = bool(len(jj) and np.max(np.abs(jj.iloc[:, 0].values - jj.iloc[:, 1].values)) == 0)
        o("RETURN gm.stats.paired_sr_test(incumbent net, RISK2 net, n=10000, block=6, seed=%d) on common earning months:"
          " n %d (%d expected) | dSR %.4f | lb95 %s | p %.4f%s | holds if identical or lb95 > %.2f strictly: %s" % (
              CF.TEST_SEED, r["n"], self.n_expected, r["dsr"], "%.4f" % r["lb95"] if np.isfinite(r["lb95"]) else "nan",
              r["p"], " | IDENTICAL" if r.get("identical") else "", CF.NI_MARGIN,
              "HOLDS" if (r.get("identical") or (np.isfinite(r["lb95"]) and r["lb95"] > CF.NI_MARGIN))
              else "DOES NOT HOLD"))
        i2 = RUN.net2x(inc["bk"]).loc[pd.Period(a, "M"):pd.Period(b, "M")]
        c2 = RUN.net2x(r2["bk"]).loc[pd.Period(a, "M"):pd.Period(b, "M")]
        nf = ST.noninferiority(ni_, nc_, i2, c2)
        o("   printed, not gating: gm.stats.noninferiority H1 %s, H2 dSR at twice the costs %.4f, H3 (tail test 5) %s "
          "[%s]" % (nf["H1"], nf.get("H2_dsr_2x", float("nan")), nf["H3"], RUN._tail_txt(nf["tail"])))
        ki = 0.10 / (jj.iloc[:, 0].std() * np.sqrt(12))
        kc = 0.10 / (jj.iloc[:, 1].std() * np.sqrt(12))
        t10 = ST.tail_test(jj.iloc[:, 0] * ki, jj.iloc[:, 1] * kc)
        o("   H3 with both books rescaled to 10%% realised volatility over %s..%s (factors %.3f / %.3f): %s [%s]" % (
            a, b, ki, kc, t10["pass"], RUN._tail_txt(t10)))
        dec = letter(RUN, m, self.n_expected)
        o("")
        o("DECISION | (i) %s | (ii) %s | (iii) %s | RISK %s | RETURN %s | n %d | identical %s | CONSEQUENCE 8%s%s" % (
            _hold(dec["i"]), _hold(dec["ii"]), _hold(dec["iii"]), _hold(dec["risk"]), _hold(dec["return"]), r["n"],
            "yes" if (r.get("identical") or m["identical_series"]) else "no", dec["letter"],
            (" (" + "; ".join(dec["g_why"]) + ")") if dec["g_why"] else ""))
        o({"d": "8d: RISK and RETURN hold -> the twelfth live line 'risk2', label A: \"%s\" No claim of improvement."
                % LABEL_A,
           "e": "8e: RISK holds, RETURN does not -> the twelfth live line 'risk2', label B: \"%s\" The user is told the "
                "measured cost (dSR %.4f, lb95 %s)." % (LABEL_B, r["dsr"], "%.4f" % r["lb95"] if np.isfinite(r["lb95"])
                                                        else "nan"),
           "f": "8f: a RISK check failed (or could not be computed) -> no line; closed 'did not do what it is for'.",
           "g": "8g: the consequence waits: the error is found and fixed without changing any written definition and "
                "the job is repeated once, both outputs kept."}[dec["letter"]])
        o("   (applied only after the independent check of this run, CHECK_RISK2_RUN.md, entry item 7; never called "
          "tested; the frozen book stays the headline and the book of record)")
        # reported, design
        o("")
        o("REPORTED, NO GATE (design months; old beside new)")
        for lab in (INC, PKG, F1A, F3A, R2L):
            for era, ea, eb in RUN.ERAS:
                o("  %-14s %s net  %s" % (lab, era, RUN.fmt_stats(RUN.era_stats(books_d[lab]["bk"]["net"].loc[ea:eb]))))
        for lab in (PKG, F1A, F3A):
            x = books_d[lab]
            v_, _w = RUN.largest_loss(x["bk"], a, b)
            sh = [RUN.limit_share(x["bk"], x["rec"], ea, eb) for _e, ea, eb in RUN.ERAS]
            r_, cy_ = RUN.cost_per_risk(x["bk"], a, b)
            o("  %-14s RISK measures, described only: (i) %.5f | (ii) %s | (iii) %.5f (cost %.3f%%/yr)" % (
                lab, v_, " / ".join("%s %.4f" % (e[0], s[0]) for e, s in zip(RUN.ERAS, sh)), r_, cy_))
        self._touch(books_d, RUN.ERAS)
        # late block
        o("")
        o("=" * 100)
        o("2011-01..2026-09 (seal=None runs; described only: the holdout is spent; these lines change no consequence, "
          "entry item 8 (h))")
        o("=" * 100)
        la, lb = RUN.LATE[1], RUN.LATE[2]
        for lab in (INC, PKG, F1A, F3A, R2L):
            o("  %-14s %s net  %s%s" % (lab, RUN.LATE[0], RUN.fmt_stats(RUN.era_stats(books_l[lab]["bk"]["net"].loc[
                la:lb])), (" | 2026-12-10 Sharpe %s" % INFO_LATE[lab]) if lab in INFO_LATE else ""))
        o("  largest single-market loss: %s" % " | ".join("%s %.5f" % (lab, RUN.largest_loss(books_l[lab]["bk"], la,
                                                                                               lb)[0])
                                                          for lab in (INC, PKG, R2L)))
        for lab in (INC, PKG, F1A, F3A, R2L):
            s_, n_, c_ = RUN.limit_share(books_l[lab]["bk"], books_l[lab]["rec"], la, lb)
            r_, cy_ = RUN.cost_per_risk(books_l[lab]["bk"], la, lb)
            o("  %-14s limit binding %.4f (%d of %d) | cost per unit of risk %.5f | cost %.3f%%/yr" % (
                lab, s_, c_, n_, r_, cy_))
        self._touch(books_l, (RUN.LATE,))
        return dec, m, r

    def _touch(self, books, eras):
        o, RUN = self.out, self.RUN
        for lab in (INC, PKG, F1A, F3A, R2L):
            bk, cfg = books[lab]["bk"], books[lab]["cfg"]
            for era, ea, eb in eras:
                if cfg.get("vol_floor"):
                    n1, per1 = RUN.touched(bk.get("f1_floor"), ea, eb)
                    o("  %-14s %s F1 market-months floored %d | per market %s" % (lab, era, n1, RUN._per(per1)))
                mu, mx = RUN.gross_notional(bk, ea, eb)
                wmu, wmx = RUN.gross_notional(bk, ea, eb, cfg.get("gross_weights"))
                o("  %-14s %s gross notional unweighted mean %.2f largest %.2f | weighted (own weights) mean %.2f "
                  "largest %.2f" % (lab, era, mu, mx, wmu, wmx))

    def gate_r(self, r2l):
        """S7: written to the temporary folder; keep_gate_r moves it to results\\ after the trial rows succeed."""
        import pandas as pd
        RUN = self.RUN
        s = r2l[R2L]["bk"]["net"].loc[pd.Period(RUN.LATE[1], "M"):pd.Period(RUN.LATE[2], "M")]
        name = gate_r_name(self.stamp)
        p = os.path.join(self.tmp, name)
        with open(p, "w", encoding="utf-8", newline="\n") as f:        # the form of run.py save_gate_r
            f.write("month,net\n")
            for k, v in s.items():
                f.write("%s,%s\n" % (k, "" if pd.isna(v) else "%.10f" % v))
        h = sha_file(p)
        self.gate_r_tmp, self.gate_r_sha = p, h
        self.gate_r_path = os.path.join(self.results, name)
        self.out("GATE R reference (RISK2 monthly net %s..%s, seal=None run, %d months, %d present): sha256 %s | "
                 "written to the temporary folder; moved to %s only after the trial rows succeed | commit it unchanged "
                 "as %s (the committed file must have this sha256)" % (
                     RUN.LATE[1], RUN.LATE[2], len(s), int(s.notna().sum()), h, self.gate_r_path, GATE_R_REPO))
        return p, h

    def keep_gate_r(self):
        os.makedirs(self.results, exist_ok=True)
        if os.path.exists(self.gate_r_path):
            raise Stop("%s exists already (a repeat must not overwrite the first run's file)" % self.gate_r_path, "8g")
        shutil.move(self.gate_r_tmp, self.gate_r_path)
        h = sha_file(self.gate_r_path)
        self.out("GATE R file kept: %s sha256 %s | %s" % (self.gate_r_path, h, "PASS (= the sha256 printed above)"
                                                          if h == self.gate_r_sha else "FAIL (differs)"))
        if h != self.gate_r_sha:
            raise Stop("the GATE R file moved to results\\ differs from the one written", "8g")
        return self.gate_r_path

    def trial_rows(self, r2d, r2l):
        """The two rows (RISK2 design, RISK2 seal=None) in the form of run.py trial_rows (family 'risk'), appended
        through run.py append_trials to a TEMPORARY copy of lib\\gm\\trials.csv (digest before and after printed);
        the rows are printed as CSV lines for the lead to append to gm/trials.csv."""
        import pandas as pd
        from gm import config as CF
        from gm import stats as ST
        from gm import trials as TR
        o = self.out
        when = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
        rows = []
        for tag, x in (("design", r2d[R2L]), ("2011-2026", r2l[R2L])):
            bk, cfg = x["bk"], x["cfg"]
            d, e = ST.summary(bk["net"]), ST.summary(bk["net"], *ST.EXTRA)
            rows.append({"when": when, "trial": "risk:risk2:%s" % tag, "family": "risk", "hash": CF.cfg_hash(cfg),
                         "sr_9010": round(d["sr"], 3), "t_9010": round(d["t"], 2), "maxdd_9010": round(d["maxdd"], 3),
                         "sr_7589": round(e["sr"], 3),
                         "turnover": round(float(ST.cut(bk["turnover"], *ST.DESIGN).mean() * 12), 1),
                         "note": "%s; k=1; costs x1; %s" % (self.R2.VERSION, "seal=design" if tag == "design" else
                                                             "seal=None run (2011-2026 lines)"),
                         "config": json.dumps(cfg, sort_keys=True, default=list)})
        import diag_a2 as DG
        src = os.path.join(self.gm_dir, "trials.csv")
        cp = os.path.join(self.tmp, "trials_copy.csv")
        if not os.path.exists(src):
            raise Stop("lib\\gm\\trials.csv is missing at the trial-row step (it was present at the preflight)", "8g")
        shutil.copyfile(src, cp)
        before = tuple(DG.trial_rows_digest(cp)[:2])
        want = (self.freeze["trial_log"]["digest"], BOOK_POD_ROWS)
        if before != want:
            raise Stop("the copy of lib\\gm\\trials.csv does not have the freeze record's book / pod digest (%s, %d "
                       "rows) at the trial-row step" % (str(before[0])[:16], before[1]), "8g")
        o("TRIAL LOG: a temporary copy of %s (sha256 %s); freeze digest %s (%d book / pod rows)" % (
            src, sha_file(src)[:16], self.freeze["trial_log"]["digest"][:16], self.freeze["trial_log"]["book_pod_rows"]))
        ok = self.RUN.append_trials(rows, cp, o)
        txt = pd.DataFrame(rows)[TR.COLS].to_csv(index=False, header=False, lineterminator="\n")
        for line in txt.rstrip("\n").split("\n"):
            o("TRIAL ROW for gm/trials.csv (the lead appends it): %s" % line)
        return ok

    # ---- main
    def run(self):
        o = self.out
        o("=== %s === %s | started %s UTC | entry 'risk version gm-3.1.0-risk2' items 4-6 | RUNNING COUNT of rule "
          "changes made after a result: %d (entry item 12)" % (JOB, JOB_VERSION, self.start.strftime(
              "%Y-%m-%d %H:%M:%S"), RUNNING_COUNT))
        try:
            self.materialize()
            self.platform()
            self.check_engine()
            self.check_store()
            self.print_configs()
            self.phase = "inputs"
            inputs = self.build_inputs()
            self.check_names(list(inputs["design"][0].columns))
            self.phase = "reproduction"
            rd = self.run_books(inputs["design"], "design", REPRO_BOOKS)
            rl = self.run_books(inputs["live"], None, REPRO_BOOKS)
            self.reproduce(rd, rl)
            self.recheck_risk2()
            self.phase = "risk2"
            r2d = self.run_books(inputs["design"], "design", (R2L,))
            r2l = self.run_books(inputs["live"], None, (R2L,))
            self.out("RUNS done: 4 reproduction books + RISK2 x (design, seal=None) at k = 1 (%.0fs)" % (
                time.time() - self.t0))
            dec, m, r = self.deciding(rd, rl, r2d, r2l)
            o("")
            self.gate_r(r2l)
            tok = self.trial_rows(r2d, r2l)
            if not tok:
                raise Stop("the book / pod digest of the trial log changed when the two rows were appended", "8g")
            self.keep_gate_r()
            o("")
            o("RUNNING COUNT of rule changes made after a result: %d (entry item 12; unchanged by any outcome)" %
              RUNNING_COUNT)
            o("IN PLAIN WORDS: " + plain(dec, m, r))
            o("%s DONE %.0fs" % (JOB, time.time() - self.t0))
            return dec
        except Stop as e:
            o("STOP: %s. %s." % (e, CONSEQ[e.conseq]))
            o("RUNNING COUNT of rule changes made after a result: %d (entry item 12)" % RUNNING_COUNT)
            o("%s STOPPED %.0fs" % (JOB, time.time() - self.t0))
            return None
        except Exception as e:  # noqa: BLE001
            if self.phase == "risk2":
                o("STOP after RISK2's run started (part of RISK2's figures may be printed above): entry item 8 (g); "
                  "the consequence waits, the error is fixed without changing any written definition and the job is "
                  "repeated once. %s" % frames(e))
            else:
                o("STOP during %s, before any RISK2 book was run (no RISK2 number exists): %s. %s." % (
                    self.phase, frames(e), CONSEQ["8c_near" if self.phase in ("inputs", "reproduction") else "pre"]))
            o("RUNNING COUNT of rule changes made after a result: %d (entry item 12)" % RUNNING_COUNT)
            o("%s STOPPED %.0fs" % (JOB, time.time() - self.t0))
            return None
        finally:
            if self.tmp and not self.keep_tmp:
                root = os.path.join(self.tmp, "pkg")
                if root in sys.path:
                    sys.path.remove(root)
                shutil.rmtree(self.tmp, ignore_errors=True)


def _hold(x):
    return "HOLDS" if x else "FAILS"


def _f(x, fmt):
    try:
        return fmt % x if x == x and abs(x) != float("inf") else "nan"
    except TypeError:
        return "nan"


def plain(dec, m, r):
    """S6: the plain summary as a function of the printed measures only (m: (i), (ii) per era, (iii) as printed in
    the RISK lines; r: RETURN's n, dSR, lb95 as printed). For 8d / 8e the registered label is given word for word,
    then what the measures show; nothing is said beyond them."""
    from gm import config as CF
    tail = (" (i) and (ii) are checks that the rules work as built, not evidence. This waits for the independent check "
            "of the run (CHECK_RISK2_RUN.md); RISK2 is never called tested, the frozen book stays the headline, and its "
            "only test is its live months from January 2027.")
    lb = r.get("lb95", float("nan"))
    lb_ok = isinstance(lb, (int, float)) and lb == lb and abs(lb) != float("inf")
    ret = ("On 1975-2010 data the lower 95%% bound of the Sharpe difference (RISK2 minus the main book) was %s (point "
           "estimate %s); the rule is that the bound must be above %.2f." % (_f(lb, "%.4f"), _f(r.get("dsr"), "%.4f"),
                                                                            CF.NI_MARGIN)
           if lb_ok else "RETURN could not be computed (no lower bound).")
    risk = ("Risk measures on 1975-2010: (i) largest single-market loss RISK2 %s vs main book %s; (ii) share of months "
            "cut by the 5x limit %s; (iii) cost per unit of risk RISK2 %s vs main book %s." % (
                _f(m["i"]["cand"], "%.5f"), _f(m["i"]["inc"], "%.5f"),
                "; ".join("%s RISK2 %s vs main book %s" % (era, _f(x["cand"], "%.4f"), _f(x["inc"], "%.4f"))
                          for era, x in m["ii"].items()),
                _f(m["iii"]["cand"], "%.5f"), _f(m["iii"]["inc"], "%.5f")))
    if dec["letter"] == "d":
        return "Consequence 8d, label A, word for word: \"%s\" %s %s%s" % (LABEL_A, ret, risk, tail)
    if dec["letter"] == "e":
        return "Consequence 8e, label B, word for word: \"%s\" %s %s%s" % (LABEL_B, ret, risk, tail)
    if dec["letter"] == "f":
        failed = [n for n, k in (("(i)", "i"), ("(ii)", "ii"), ("(iii)", "iii")) if not dec.get(k)]
        return ("Consequence 8f: the risk check(s) %s did not hold or could not be computed, so this version did not do "
                "what it is for. No line; the entry closes. %s %s Nothing else changes." % (
                    ", ".join(failed) or "(see the DECISION line)", risk, ret))
    return ("Consequence 8g: the run is not clean (%s). No consequence is applied; the cause is fixed without changing "
            "the rules and the job is run once more." % "; ".join(dec.get("g_why") or ["see above"]))


def main():
    local = os.getcwd()
    sys.path[:0] = [os.path.join(local, "lib"), os.path.join(local, "pylib")]
    Job(local).run()
    return 0


# ==== PAYLOAD (generated by tools/gm_risk/build_risk2_job.py from the repository files; do not edit by hand) ====
PAYLOAD_SHA = {
    'ref/candidate_net_2011-01_2026-09.csv': '7582128610d1521850d8bdd344e95d4b5a2f1d92a1335450425d044238320bf4',
    'tools/__init__.py': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    'tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt': 'ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76',
    'tools/gm_risk/__init__.py': '925bdf9bdb8d417f3051dec8945b30c3a8a9b96ffc8714e10a44d9aba8f9944c',
    'tools/gm_risk/inputs2.py': 'b8da755b14cf72370c40c80ba332da11237080a387d654c1a3c955aa53a1313b',
    'tools/gm_risk/risk.py': '5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5',
    'tools/gm_risk/risk2.py': '3e10c8738c7fabfb8cb4173619a8d2f55f39d588f46e8269245bec07dd97f5b2',
    'tools/gm_risk/run.py': '51ca76ce75d38e22b021e45feab93b7c569845dca9f0f0b02adfb534014df5c0',
}
PAYLOAD = {
    'ref/candidate_net_2011-01_2026-09.csv': [
        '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',
    ],
    'tools/__init__.py': [
        'eNoDAAAAAAE=',
    ],
    'tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt': [
        'eNqF3N2WHdWxJeB7P4Wf4HT+/1xKIEAgSrJKOgjd1Mhfm9MY3IDPsfvp+5t776raWdIYzYWNjYiduVasiDlnzJUv39bvXj4vyi+e',
        'fV+23c1/LL//95+nZp7avSzateqqvW3qfh3nut+6uVjaoh7bqqrarayWfuq3Yaj6smyLtajadl6mrij+9PI+6DePQdtu2odh6Odp',
        'Kuap3Mppqqpm2sZ+q4ZmXLuy3ZZ2ada5HretHsdhK+a+6dpyXfp5XR6CfvniMWi1F+M2l/NeNcs2tsXQlFvdbNveV0sxDk3f73Pb',
        '1kvT7mPl4cdlLLe+Lra+7+ZymR6Cvvj4GHRbl2rv274au3mbiqVol7Kqy7HZ631vu7qZh35Y6nIZ132Zh2pZPWrTl/PYDfU+jQ9B',
        'v37+GLQbymXotnGv+3rbLOm0DeMwW7+mmppxsH6NJWqHafZ8ZdVWe9WvdbuMQ1sU8+OafvvmMejurUZLWG/zMDTt1HvApaunui3H',
        'trEO3nWzgOu0+D/7ycuX2zi1U7Vu6zatD0Fvr9a0KMpyWJpm6YZh6oei3mf7kHfd52JYvWG/LX5ha7ammZtpn5d9nKd5q6pxmJps',
        '1O27L14ed78obVFfVbs374aiH5MHnrhcJFa5F305DmVRVMNUFJ5sK/dlqMZy8qe61dY+BL1+/a0dy9FO11W9FoNdGixvV+zrOFZd',
        '0dd1U6xTcmgo5qYs67KuJekyrPK5sKF/+vHu9s2Pp1CWeuvarur6vtjmfWzGtivHYt/abqn33pM0k1ySbKK3qy1vu3Xr+nHoZXy3',
        '/+m37fdt+m352/969v721etXL9+9vnl9++722ffnPO0m52Sqy9br2qmy7/xVW9xxkl+TlWuade0Wq1msvWQe9q2v+l1GFXtZPoZ/',
        '/uxZWfx4jrr1Q1lvwzo0s7+bhtY62uR1bbqisfVO2dru1TQt3dqWQ7+0tXRtp6VfG2dqvor69tmnD731krxflmbc7L0V6fe6Kme5',
        '6e9rDz90xbyNxbzvfd0M+z7Xe7u1WzN03TZXV+G/eHbzafh2LaxwU41j3zXjuJTzWpZyrNmLdd+WaqwbP+QH5knCyGvJ6Az6275f',
        'trm+Cv/Ni88s+dgtbTtWVTfsNr4sq3ndu7Ua1iaLsW7tWu6z1+vzOyrFUqpQ6yIzLHl/CP+Zp++HqphVE7lXqSZKV7/1So1yuUzz',
        'XPWjtOv6ppWa1SajnZGuqWx4v/Zz31+Ff/Ps1bt3Rfn87fddO94fl7Zv96nNCevKOguyNQ5OX+zDuNTb5P9vrUQ3qn2lgjGWS905',
        'fms71NO6fhpdfX+I3hT7tM5j0y/yRO1sy2paLfdstdZSyo2FwNVY7Ur01G1yXJI7mfs+FU09fSb6N4/R266v16kvunUoxB92Z7h3',
        'cJQ3/WSdB+XFPy3nZe6qsp9Lq60tyDCHtyuWz0S/eYzu9edlGDSLdayWptYZ6rkZmnWZxrooRkfVUtnxymHqnWSNZW4Eb6ein+bh',
        '0+j6yUP0qmuGdi7btZ76vuq2vtmk+VbWct877Hu514ueMDli07LUQ90WKepl16nkS/Vp9K8OuyqH+8G/OHSyp+nKdDbHXT8ah2ro',
        'JjVnLpqm9PxzVVSFstGnG69T4QB+Gl2HeYje71s5KPkKVFGtnWa4bGpaK+9LIYe2TbrW8yhFp6qURsO+2KxhtxvVtH8a/eXVuuuk',
        'baHkF9Oudulys7KzVM02jzWEsO+1UM0qOzY1ot5rR3rUSMtdYeuua819dJX8IboCNTZzUU1OZtNW9dhph52229UpsXO9VprH6MRq',
        'H301e7GtUcr9GfVt/sxp+u5q3fWBVvfXIvd9lTRbV5T1vowq8DoANWmW+zbL+Xbdp3ntR2mztmNX9mtpWz6N/v2Hx+h7ObeNqqK/',
        'WWkRNMgxj94VaoyapTw3g7Kpp5dV3zcTzDJatkJVaJbPZOTN66voq3LYdWXZOIpN3amvSlm5AQr7XtU61iK99c1dWs2Wv3Hamnm1',
        'hJBL+ZnTdHuV74NjoiN4pJydpap38AjEmWu9xNKAfTr/0ixLK5vard+LSrKvTiw8UH4m39/fXtWZaZjF6GrlFqjT8ut92Bq5U0kX',
        'vRrym6GCYVPrduu07P7cpBcAastefxr941UVKxW6fSr7ct3XVLNVKMCyLTtPmU5YV8U4Vacnbda6aOdirut9HOdhB9euMvLLF+8/',
        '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',
    ],
    'tools/gm_risk/__init__.py': [
        'eNpTUlJKz40vyizOtlIoyUhVALEUkhPzUjJTEktSFdJzdY31DPQMdMHiGum5+s4ejn7ursF6uSk6Cql5JUWVCvlpCkYGRma6hka6',
        'hgaaOgpJpZk5JQr+oSHBni6uQBP0FTQyS1JzFQw19ZSUlLgA8GchPA==',
    ],
    'tools/gm_risk/inputs2.py': [
        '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',
    ],
    'tools/gm_risk/risk.py': [
        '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',
        'rZU8J504Ut5Rkb8M5+ggM3Ghdd2ERd2DUi/7US4MZ4OieWmohhKzHTE1sVLHgZd7pylkzY0MhOVWCkkKWbDF/clABjl3Da2OLC+r',
        'e8X7B9qm28Rp3f5qmlymFhHotAsLzgPfaCTpZWo2dqSZYbDfuAJlnTvKkujigwxqFfTGTABvzO0Qj0pBigBdiPboSjUCk8wSVo5V',
        'OlvYR+3yN+qmkrpx1roIZt7/UpGMRp2me/JmljV1lPFlftyYxQl5i2rv9lVtg2VuyJe+Xpo3u6BtKvevL4DZ9S0rdakKd5jkxSmu',
        'Y6heC6HSvT8HTHBTp82to7GFhhPhxQf+PqWeBUFtTZu0gAMCqz8he/NX08mCkdMhK+jaNgta7dh+OpSVSsUxflWeai+TJ+Lg7kOx',
        'Ccj4cJOT6OEhlIDmj3GTg6mEflt9xOQWe0/l8smtLHx/cHkjnqsZd9NEvwCBphJQv1UjDdiTAkpWxRwErUB7cqszny+m9E2HWjbo',
        'Oo7lO2LWWAbfxXXNPKQK3Uw9YkeuYPt1MEBfeWjWDPGVIRSupL905UUdTODXvUKMYIcpy0WOoGq8/1z8Mjv+ca+9oANEj0Gg16hM',
        'EZg9YZ/6ZWfLUsv+ZHz15GF6hTGCZYZN6fo7ZemUTzH9y1T9S66gdjIUU0CUU7oKNVbpspQY+OHEtNhf62l2vsvKNz7/XIfd5HTA',
        'IXTd3r2dTg6Wy+xj3qCL5r4LnDaYmUiZ6Eg+7VVIay2a7ttO6rjJi1cumD23MlSGrax06Uaz+zmLUutn9/rTLemZuuear2OSln4x',
        '0yX54x5cAc8uWQPf8SjPrWvHDHqDxijsuf4GL5WD1mWTlldHNN0sUmkPQXN8ORb98cJLA2q7Dtkcp6J1kqEDiTTAbS18MAwV+vXU',
        'nDzigcj/HMBOHefUy6WmKDXiafCYuk2gg8kRUUF60BFv8UXujV9nmFJdNtJwRKgbkabjf69Y8+3c2DiKQMyz3GrHDGxuAYXM/ImA',
        'e5XnG/hKNGnbxdxRtwR/+HKqcmKo2Kk74Lgy5OPSpN30bmQKYMDJ7xR/6BsZ6grueEvNc3VVQIraMymjUBdwx5wg4hz5r9ElYoX6',
        'Q2L6lWNX41XLBYC8jYFuXc+18OTQXVtHdS1NC9uKAFvLIBjdhR1ysiPRSQxVMg5GEw2p7/vY0OOIhyBkV07nPxP5ybyHM9t49+bA',
        '7eDDDSmQAFkRCzYpaQJhGPMt8Oe9FEKveNyfh2RW6UaDh9+9pIc9WE5NPvls8qnjxhy6uY5fjDz9L5waAUVfpx8VrkHTE5e01UYB',
        'nw5of4vDoIpSeE2XPYdG52ncTTvAGJsmoEbumC2QwDXm4Lg//roQNRM0thzwAmV1hSYwGrH23u2ZQ41dB1R8VsvMe0mQ1/YuJMCO',
        'OKOCVK0Wh0IKIxZXJoZvuCoTw8/ShqjHVb9zg4EqwxyKA1cVttffOYr+6KrrLhaxzjYD/dtnAvyPrgxK5I8Q+EaaOuoPgEyHqdXG',
        'iV+epy5FMLptR4J5oLv8381FdVc9Jn7qL8OC9dz4FV6d0l3Kse6lf/0zPjIiSbaVxTL8ZoQaUnGZ8Rs5nzrrUuqnqiydIRV4dUZB',
        'rVqiSd9+l5MzrhQV9HMyaj3vGswUVeAzwfuS72LJk8jv6wjNMQs9dMVKQU386fp751AEv68HxhatsobTLbio4xRFqHNr1BGcblL7',
        '3DkkA46y3W0k2o7J2XNxSgXn8laYuoTUsoIk07iVKo0FfgfE3XxJ07ZeSENJs/iiTogidlVY9dL2lZSy+xk7t2cQSNpiGbs0k3ZR',
        'GM8PG9AWzNwMoX4mIhJr3niTZ0AxUGnO40E3QHOkMDpxc+RNylGPHtqjKNOMdK0tKr09lTNTUN7c/rre1nVKoxDD9c5uUfZosXOk',
        'cGyZdKcx1tI51bGGvEhSy4tsER35SRKy7nCRqR/a8obyp9CcODutqq70j/SLuZd11EiP0jzKp1VtUdB/4rSs8WW9jm87IrwsI3vr',
        '9h1uayM6TbGNwfeCDfvLhubv8Xsqvr6h+gqyY99UsR+pFYZV+veRBi1G7UuEdI9G8oBYxdNq6krU2z/6+rFhlKrbveafcak2G8mS',
        'mKLrFIKlnX3lcFMcy6Vn3Istm3tdiL7lIvZxhWqQG4HAg3SrDreXGu+X61Bc5VTUobdQNpmhroSGFC5I7bWslS4s6zaRcRpDRZFJ',
        '738AWtlUfw==',
    ],
    'tools/gm_risk/risk2.py': [
        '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',
        '638UhoT+',
    ],
    'tools/gm_risk/run.py': [
        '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',
        'xWNvHokyJ47X/i9m4EcM',
    ],
}
# ==== END PAYLOAD ====

if __name__ == "__main__":
    sys.exit(main())
