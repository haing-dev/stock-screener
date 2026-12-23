"""Smoke test of the risk version gm-3.1.0-risk2 (tools/gm_risk/risk2.py, PC jobs tools/bbgq/jobs/gm_risk2_v2.py and
gm_risk2_gate_a_v2.py; gm/CHANGES.md entry "risk version gm-3.1.0-risk2", items 1-6, and its ADDENDUM 2026-12-21).
The v2 jobs carry the corrections of CHECK_RISK2_CODE.md (M1, M2, S1-S9); part (6) has one test per item. The v1 jobs
stay in the repository unchanged and are never queued (build_risk2_job.py --check pins their sha256).
Environment (only to show that the tests of part (6) fail on the old code): GM_RISK2_JOB / GM_RISK2_GATE_A = another
job file to test.

python3 tests/gm_risk2_smoke.py          INVENTED data only (run from tests/run_tests.py, under a minute): (1) risk.py and
                                         run.py byte-identical (registered sha256); (2) RISK2's config: no cost_ceiling,
                                         F1 / F3 objects equal the registered ones (deep copies), the rest = the
                                         incumbent, planted wrong configs refused; (3) the job's PAYLOAD = the
                                         repository files, its registered constants and its copy of the 2026-12-10
                                         figures = RISK_RUN_REPORT.txt; the job imports its own copy in a clean
                                         interpreter; (4) the job's gate logic on a synthetic panel: a store file that
                                         differs, is missing or is not listed stops it before any build; a planted
                                         mismatch in EACH reproduction figure (and in the GATE R csv) stops it before
                                         RISK2 is run; a clean synthetic run reaches the decision, writes the GATE R
                                         csv and two trial rows (digest unchanged); a crash after RISK2 started is 8 (g);
                                         (5) the decision letters d / e / f / g with ties and missing values.
python3 tests/gm_risk2_smoke.py --full   also the build gates of item 2 on the cached store (cache/macro/raw): (a) the
                                         24 reference cells with the wrappers installed and the keys off (wrapped =
                                         unwrapped item by item; counts against engine_ref.json printed), (b) the
                                         truncation test at the eight registered cut dates with RISK2's keys on
                                         (positions, v*, v, F1 mask, family positions; counts only).
Prints PASS / FAIL lines and counts only: no return, Sharpe, volatility or loss of RISK2 on real data. The synthetic
runs of part (4) print their job output to a buffer that is read, never shown.
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "bbgq"), REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gm import config as CF  # noqa: E402
from tools.gm_risk import risk as RK  # noqa: E402
from tools.gm_risk import risk2 as R2  # noqa: E402
from tools.gm_risk import run as RUN  # noqa: E402

JOB_PATH = os.environ.get("GM_RISK2_JOB") or os.path.join(REPO, "tools", "bbgq", "jobs", "gm_risk2_v2.py")
GATE_A_PATH = os.environ.get("GM_RISK2_GATE_A") or os.path.join(REPO, "tools", "bbgq", "jobs", "gm_risk2_gate_a_v2.py")
REG_COMMIT = "fa3f5c1"     # the commit that registered the entry "risk version gm-3.1.0-risk2" (S9)
REPORT = os.path.join(REPO, "docs", "research", "global_macro", "review_2026-12-10", "risk_run", "RISK_RUN_REPORT.txt")
OLD_CSV = os.path.join(REPO, "docs", "research", "global_macro", "review_2026-12-10", "risk_run",
                       "candidate_net_2011-01_2026-09.csv")


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_job(path=JOB_PATH, name="gm_risk2_v1_job"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------------------------------------ (1) (2) (3)
def part_config(check):
    c = R2.RISK2
    inc = CF.A1_INCUMBENT
    check("RISK2 name gm-3.1.0-risk2, version %s, config hash %s" % (R2.VERSION, R2.config_hash()),
          c["name"] == "gm-3.1.0-risk2" and R2.config_hash() == CF.cfg_hash(c))
    check("RISK2 has no cost_ceiling key (F2 absent)", "cost_ceiling" not in c)
    check("RISK2 vol_floor == risk.VOL_FLOOR (F1 object equal) and a deep copy (no shared dict or list)",
          c["vol_floor"] == RK.VOL_FLOOR and c["vol_floor"] is not RK.VOL_FLOOR and
          c["vol_floor"]["groups"] is not RK.VOL_FLOOR["groups"] and
          all(c["vol_floor"]["groups"][g] is not RK.VOL_FLOOR["groups"][g] for g in RK.VOL_FLOOR["groups"]))
    check("RISK2 gross_weights == risk.GROSS_WEIGHTS (F3 object equal, 65 columns) and a copy",
          c["gross_weights"] == RK.GROSS_WEIGHTS and c["gross_weights"] is not RK.GROSS_WEIGHTS and
          len(c["gross_weights"]) == 65)
    check("RISK2's F1 / F3 equal gm-3.0.0-risk's (RISK_CANDIDATE) and its other keys equal A1_INCUMBENT's",
          c["vol_floor"] == RK.RISK_CANDIDATE["vol_floor"] and c["gross_weights"] == RK.RISK_CANDIDATE["gross_weights"]
          and all(c.get(k) == inc.get(k) for k in set(c) | set(inc) if k not in ("name", "vol_floor",
                                                                                  "gross_weights")))
    check("RISK2 = variant(A1_INCUMBENT, name, vol_floor, gross_weights) without cost_ceiling = gm-3.0.0-risk minus "
          "its cost_ceiling key, renamed",
          c == dict({k: v for k, v in RK.RISK_CANDIDATE.items() if k != "cost_ceiling"}, name="gm-3.1.0-risk2"))
    check("RISK2 definition check passes; keys on for risk.py's wrappers; check_supported accepts it",
          R2.check_definition() == [] and RK.keys_on(c))
    check("RISK2 names fit the 65 panel columns", R2.validate_names(c, RK.BOOK_COLUMNS) == [])
    bad = {"with a cost_ceiling": CF.variant(c, cost_ceiling=copy.deepcopy(RK.COST_CEILING)),
           "ratio 0.4": CF.variant(c, vol_floor={"ratio": 0.4}),
           "a 30-year weight 1.0": CF.variant(c, gross_weights={"bd_us_30y": 1.0}),
           "another gross_cap": CF.variant(c, gross_cap=6.0),
           "another name": CF.variant(c, name="gm-3.1.0-risk2b")}
    for lab, cfg in bad.items():
        check("planted wrong RISK2 (%s) refused by the definition check" % lab, R2.check_definition(cfg) != [])
    check("a missing panel column is refused by validate_names",
          R2.validate_names(c, [k for k in RK.BOOK_COLUMNS if k != "fx_brl"]) != [])
    check("module import does not change risk.py's objects (VOL_FLOOR, GROSS_WEIGHTS, COST_CEILING as registered)",
          RK.VOL_FLOOR["ratio"] == 0.5 and RK.GROSS_WEIGHTS["bd_us_30y"] == 2.0 and RK.COST_CEILING["max"] == 0.10)


def part_payload(check, J):
    import build_risk2_job as BJ
    with contextlib.redirect_stdout(io.StringIO()):
        rc = BJ.main(["--check"])
    check("PAYLOAD blocks of both jobs are what build_risk2_job.py writes from the repository files", rc == 0)
    check("the jobs build_risk2_job.py writes are the v2 jobs tested here",
          sorted(BJ.JOBS) == sorted([JOB_PATH, GATE_A_PATH]), sorted(os.path.basename(x) for x in BJ.JOBS))
    for path, files in BJ.JOBS.items():
        mod = J if path == JOB_PATH else load_job(path, "gm_risk2_gate_a_job")
        for rel, src in files.items():
            b = mod.payload_bytes(rel) if hasattr(mod, "payload_bytes") else None
            if b is None:
                import base64
                import zlib
                b = zlib.decompress(base64.b64decode("".join(mod.PAYLOAD[rel])))
            want = b"" if src is BJ.EMPTY else open(os.path.join(REPO, *src.split("/")), "rb").read()
            check("%s carries %s byte for byte (sha256 %s)" % (os.path.basename(path), rel,
                                                               hashlib.sha256(b).hexdigest()[:16]),
                  b == want and hashlib.sha256(b).hexdigest() == mod.PAYLOAD_SHA[rel])
    check("the job carries risk.py / run.py / manifest / old GATE R csv with the registered sha256",
          J.PAYLOAD_SHA["tools/gm_risk/risk.py"] == J.RISK_PY_SHA and J.PAYLOAD_SHA["tools/gm_risk/run.py"] ==
          J.RUN_PY_SHA and J.PAYLOAD_SHA["tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt"] == J.MANIFEST_SHA and
          J.PAYLOAD_SHA["ref/candidate_net_2011-01_2026-09.csv"] == J.GATE_R_OLD_SHA)


def report_figures():
    """The 2026-12-10 figures read from RISK_RUN_REPORT.txt with regular expressions (independent of the job's REF)."""
    import re
    txt = open(REPORT, encoding="utf-8").read()
    lab = {"incumbent": "incumbent", "candidate": "gm-3.0.0-risk", "F1 alone": "F1 alone", "F3 alone": "F3 alone"}
    out = {}
    for m in re.finditer(r"^  (incumbent|candidate|F1 alone|F3 alone)\s+(1975-1989|1990-2010) net .*?Sharpe (-?\d\.\d{3})",
                         txt, re.M):
        out[("sharpe", lab[m.group(1)], m.group(2))] = m.group(3)
    for m in re.finditer(r"five largest losses (incumbent|candidate): (\S+) (\S+) (-?\d\.\d{5})", txt):
        out[("i", lab[m.group(1)])] = "%s %s %s" % (m.group(2), m.group(3), m.group(4))
    for m in re.finditer(r"RISK \(ii\) (1975-1989|1990-2010) .*?incumbent (\d\.\d{4}) .*?candidate (\d\.\d{4})", txt):
        out[("ii", "incumbent", m.group(1))] = m.group(2)
        out[("ii", "gm-3.0.0-risk", m.group(1))] = m.group(3)
    m = re.search(r"RISK \(iii\) .*?incumbent (\d\.\d{5}) .*?candidate (\d\.\d{5})", txt)
    out[("iii", "incumbent")], out[("iii", "gm-3.0.0-risk")] = m.group(1), m.group(2)
    m = re.search(r"common earning months: n (\d+) .*?dSR (-?\d\.\d{4}) \| lb95 (-?\d\.\d{4}) \| p (\d\.\d{4})", txt)
    out[("ret", "n")], out[("ret", "dsr")], out[("ret", "lb95")], out[("ret", "p")] = m.groups()
    late = {}
    for m in re.finditer(r"^  (incumbent|candidate|F1 alone|F3 alone)\s+2011-2026 net .*?Sharpe (-?\d\.\d{3})", txt,
                         re.M):
        late[lab[m.group(1)]] = m.group(2)
    return out, late


def result_figures():
    """ADDENDUM item 6: the 1975-2010 Sharpe of the incumbent and gm-3.0.0-risk from the RESULT paragraph of the entry
    "risk candidate gm-3.0.0-risk" in gm/CHANGES.md."""
    import re
    txt = open(os.path.join(REPO, "gm", "CHANGES.md"), encoding="utf-8").read()
    blk = txt[txt.index("RESULT of the deciding run (2026-12-10"):]
    m = re.search(r"RETURN did not hold: 1975-2010 Sharpe (\d\.\d{3}) -> (\d\.\d{3})", blk)
    return {("sharpe7510", "incumbent"): m.group(1), ("sharpe7510", "gm-3.0.0-risk"): m.group(2)}


def part_ref(check, J):
    got, late = report_figures()
    got.update(result_figures())
    check("the job's 2026-12-10 figures (%d) = the figures read from RISK_RUN_REPORT.txt + the RESULT paragraph (%d; 1975-2010 Sharpe %s / %s)" % (
              len(J.REF), len(got), got[("sharpe7510", "incumbent")], got[("sharpe7510", "gm-3.0.0-risk")]),
          got == J.REF, sorted(set(got.items()) ^ set(J.REF.items()))[:4])
    check("the job's 2011-2026 Sharpe beside lines = the report's", late == J.INFO_LATE)
    check("the job's reproduction list covers the four books' era Sharpe, (i)-(iii) of incumbent and gm-3.0.0-risk, "
          "RETURN n / dSR / lb95 / p, the 1975-2010 Sharpe of incumbent and gm-3.0.0-risk (22 figures + the csv)",
          len(J.REF) == 22)


def part_materialize(check):
    """A clean interpreter imports the job's own copy of tools/gm_risk (not the repository's)."""
    code = ("import sys, os, importlib.util\n"
            "sys.path.append(%r)\n"
            "spec = importlib.util.spec_from_file_location('j', %r); J = importlib.util.module_from_spec(spec); "
            "spec.loader.exec_module(J)\n"
            "lines = []\n"
            "job = J.Job(local=%r, out=lines.append, keep_tmp=True)\n"
            "job.materialize()\n"
            "root = os.path.join(job.tmp, 'pkg')\n"
            "print('FROM_COPY', all(m.__file__.startswith(root) for m in (job.RK, job.RUN, job.R2)))\n"
            "print('PASSLINES', sum(1 for l in lines if l.endswith('PASS') or '| PASS |' in l), len(lines))\n"
            "import shutil; shutil.rmtree(job.tmp)\n") % (REPO, JOB_PATH, tempfile.gettempdir())
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=tempfile.gettempdir())
    ok = "FROM_COPY True" in r.stdout
    check("clean interpreter: the job writes its PAYLOAD, checks every sha256 and imports risk.py, run.py, risk2.py "
          "from its own copy (%s)" % r.stdout.strip().replace("\n", "; "), ok and r.returncode == 0, r.stderr[-300:])


# ------------------------------------------------------------------------------------------------ (4) synthetic job
def cut_cfg(cfg, cols):
    c = json.loads(json.dumps(cfg, default=list))
    if c.get("vol_floor"):
        c["vol_floor"]["groups"] = {g: [k for k in n if k in cols] for g, n in c["vol_floor"]["groups"].items()}
    if c.get("gross_weights"):
        c["gross_weights"] = {k: v for k, v in c["gross_weights"].items() if k in cols}
    c["x1_seasonal"] = list(cfg.get("x1_seasonal") or [])
    return c


def make_store(free, files, converted=()):
    """A fake PC store work\\free: files = {manifest path: original bytes}; the paths in `converted` are stored as
    'xlsx content' (b"PK" + bytes), recorded in the zip as the build does. -> (manifest text, zip manifest dict)."""
    import inputs2 as I2
    zm = {"files": {}, "converted": []}
    for p, b in files.items():
        rel = I2.zrel(p)
        disk = b"PK" + b if p in converted else b
        e = {"original_sha256": hashlib.sha256(b).hexdigest(), "original_bytes": len(b),
             "sha256": hashlib.sha256(disk).hexdigest(), "bytes": len(disk)}
        if p in converted:
            e["converted"] = "binary xls -> xlsx content, same name (PC has no xlrd); read back identically"
            zm["converted"].append(rel)
        zm["files"][rel] = e
        f = os.path.join(free, *rel.split("/"))
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "wb") as fh:
            fh.write(disk)
    os.makedirs(os.path.join(free, "raw"), exist_ok=True)
    os.makedirs(os.path.join(free, "research"), exist_ok=True)
    man = "\n".join("%s %s" % (p, hashlib.sha256(b).hexdigest()) for p, b in sorted(files.items())) + "\n"
    write_zip(free, zm)
    return man, zm


def write_zip(free, zm, raw_json=None):
    with zipfile.ZipFile(os.path.join(free, "gm_free_inputs.zip"), "w") as z:
        z.writestr("inputs_manifest.json", raw_json if raw_json is not None else json.dumps(zm))


def make_local(J, root, files, converted=()):
    """A PC-like folder: lib\\ (freeze record, engine_ref.json), work\\free (make_store), a fake manifest.
    -> (manifest path, original digest of the zip's manifest)."""
    import inputs2 as I2
    lib = os.path.join(root, "lib")
    os.makedirs(lib, exist_ok=True)
    shutil.copy(os.path.join(REPO, "docs", "research", "registration", J.FREEZE_NAME), lib)
    shutil.copy(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), lib)
    man, zm = make_store(os.path.join(root, "work", "free"), files, converted)
    mp = os.path.join(root, "manifest.txt")
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(man)
    return mp, I2.original_digest(zm)


def job_class(J, memo):
    class TJob(J.Job):
        """The job with three test hooks: the store manifest (a fake one), the runs (memoised by label and seal), and
        the inputs (synthetic, injected)."""
        built = 0

        def build_inputs(self):
            TJob.built += 1
            return super().build_inputs()

        def run_books(self, inputs, seal, labels):
            out = {}
            for lab in labels:
                key = (lab, seal, memo.get("tag"))
                if key not in memo:
                    memo[key] = super().run_books(inputs, seal, (lab,))[lab]
                    self.ran.pop()
                self.ran.append((lab, seal))
                out[lab] = memo[key]
            return out

    return TJob


_NJ = [0]


def new_job(TJob, root, md, lines, **kw):
    mp, dig = md
    j = TJob(local=root, out=lines.append, **kw)
    j.work = os.path.join(root, "work")
    j.free = os.path.join(j.work, "free")
    _NJ[0] += 1
    j.results = os.path.join(root, "results", "job%03d" % _NJ[0])    # one results folder per job (S7 names)
    j.manifest_path, j.manifest_sha, j.freeze_digest = mp, sha(mp), dig
    return j


def gate_r_file(j, J):
    """The GATE R file the job kept in results\\ (v2: j.gate_r_path; the old v1 constant as a fallback)."""
    p = getattr(j, "gate_r_path", None)
    if p is None and hasattr(J, "GATE_R_NEW"):
        p = os.path.join(j.results, J.GATE_R_NEW)
    return p or os.path.join(j.results, "missing")


def part_job(check, J):
    t0 = time.time()
    inputs = RUN.synth_inputs()
    cols = list(inputs["design"][0].columns)
    cfgs = {J.INC: cut_cfg(CF.A1_INCUMBENT, cols), J.PKG: cut_cfg(RK.RISK_CANDIDATE, cols),
            J.F1A: cut_cfg(RK.F1_ALONE, cols), J.F3A: cut_cfg(RK.F3_ALONE, cols), J.R2L: cut_cfg(R2.RISK2, cols)}
    memo = {}
    TJob = job_class(J, memo)
    tmp = tempfile.mkdtemp(prefix="gm_risk2_smoke_")
    try:
        store = {"A.csv": b"a,1\n", "research/B.csv": b"b,2\n", "research/sub/C.xls": b"\x01\x02"}
        conv = ("research/sub/C.xls",)
        # -- a store that fails the input check: STOP before any build (one case through the whole job; the
        #    single steps (a)-(f) are tested on inputs2.check in part_inputs)
        root = os.path.join(tmp, "store_differs")
        md = make_local(J, root, store, conv)
        with open(os.path.join(root, "work", "free", "raw", "A.csv"), "wb") as fh:
            fh.write(b"a,9\n")
        lines = []
        TJob.built = 0
        j = new_job(TJob, root, md, lines, cfgs=cfgs, inputs=inputs)
        res = j.run()
        txt = "\n".join(lines)
        check("job with a store file that differs: STOP at the input check (item 8 (b)) before any build; no input "
              "built, no book run; run.py check_manifest not called",
              res is None and TJob.built == 0 and not j.ran and "entry item 8 (b)" in txt and
              "INPUT CHECK (f)" in txt and "MANIFEST CHECK" not in txt, [x for x in lines if x.startswith("STOP")])
        # -- clean synthetic run: the reference = the synthetic figures themselves
        root = os.path.join(tmp, "clean")
        mp = make_local(J, root, store, conv)
        lines = []
        j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs, ref={}, n_expected=0)
        j.materialize()
        from gm import config as CF_
        from gm import stats as ST
        rd = j.run_books(inputs["design"], "design", J.REPRO_BOOKS)
        rl = j.run_books(inputs["live"], None, J.REPRO_BOOKS)
        fig = J.figures(j.RUN, ST, CF_, rd, rl)
        shutil.rmtree(j.tmp, ignore_errors=True)
        ref_csv = os.path.join(tmp, "ref.csv")
        s = rl[J.PKG]["bk"]["net"].loc[pd.Period("2011-01", "M"):pd.Period("2026-09", "M")]
        with open(ref_csv, "w", encoding="utf-8", newline="\n") as f:
            f.write("month,net\n")
            for k, v in s.items():
                f.write("%s,%s\n" % (k, "" if pd.isna(v) else "%.10f" % v))
        n_syn = int(fig[("ret", "n")])
        check("synthetic figures: %d figures formed like the report's (n %d)" % (len(fig), n_syn),
              len(fig) == 22 and set(fig) == set(J.REF))
        lines = []
        j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs, ref=fig, n_expected=n_syn, ref_csv=ref_csv)
        dec = j.run()
        txt = "\n".join(lines)
        gp = gate_r_file(j, J)
        rows = [x for x in lines if x.startswith("TRIAL ROW")]
        clean = {"job": j, "lines": list(lines), "dec": dec, "gp": gp}
        check("clean synthetic run: REPRODUCTION GATE PASS (23 of 23), then RISK2 run sealed and seal=None, decision "
              "letter %s, GATE R csv written (%d lines), 2 trial rows family 'risk', digest UNCHANGED, running count 13, "
              "plain summary" % (dec and dec["letter"], len(open(gp).read().splitlines()) if os.path.exists(gp) else 0),
              dec is not None and "REPRODUCTION GATE PASS | 23 of 23" in txt and (J.R2L, "design") in j.ran and
              (J.R2L, None) in j.ran and os.path.exists(gp) and len(open(gp).read().splitlines()) == 190 and
              len(rows) == 2 and all(",risk," in r for r in rows) and "UNCHANGED" in txt and
              "RUNNING COUNT of rule changes made after a result: 13" in txt and "IN PLAIN WORDS" in txt and
              "DONE" in lines[-1], [x for x in lines if "STOP" in x][:2])
        check("the RISK2 books ran only after the gate line (order of runs: 8 reproduction runs, then RISK2)",
              [x[0] for x in j.ran].index(J.R2L) == 8 and
              txt.index("REPRODUCTION GATE PASS") < txt.index("DESIGN BLOCK"))
        check("GATE R csv in the form of run.py save_gate_r: header month,net and 189 months 2011-01..2026-09",
              open(gp).read().splitlines()[0] == "month,net" and open(gp).read().splitlines()[1].startswith("2011-01,")
              and open(gp).read().splitlines()[-1].startswith("2026-09,"))
        check("trial rows: risk:risk2:design and risk:risk2:2011-2026 with RISK2's hash and the risk2 version note",
              "risk:risk2:design" in rows[0] and "risk:risk2:2011-2026" in rows[1] and
              all(CF.cfg_hash(cfgs[J.R2L]) in r and "gm-3.1.0-risk2, code 1.0.0" in r for r in rows))
        # -- a planted mismatch in EACH reproduction figure: STOP before RISK2
        def perturb(v):
            if v[-1].isdigit():
                return v[:-1] + str((int(v[-1]) + 1) % 10)
            return v + "x"
        allstop, failed = True, []
        for k in fig:
            for how, val in (("last digit", perturb(fig[k])),) + ((("market", "zz_mkt " + fig[k].split(" ", 1)[1]),
                                                                    ("month", fig[k].split(" ")[0] + " 1901-01 " +
                                                                     fig[k].split(" ")[2])) if k[0] == "i" else ()):
                lines = []
                bad_ref = dict(fig)
                bad_ref[k] = val
                j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs, ref=bad_ref, n_expected=n_syn,
                            ref_csv=ref_csv)
                res = j.run()
                txt = "\n".join(lines)
                ok = (res is None and J.R2L not in [x[0] for x in j.ran] and "REPRODUCTION GATE FAIL" in txt and
                      "entry item 8 (c)" in txt and "DESIGN BLOCK" not in txt and
                      not (os.path.isdir(j.results) and os.listdir(j.results)))
                allstop &= ok
                if not ok:
                    failed.append((k, how))
        check("a planted mismatch in each of the %d reproduction figures (and the market and month of (i)) stops the "
              "job at the gate: no RISK2 book run, no design block, item 8 (c)" % len(fig), allstop, failed)
        # -- the GATE R csv of 2026-12-10: 2e-8 off in one month FAILS, 5e-9 passes, a missing month FAILS
        for lab, edit, want_stop in (("2e-8 off in one month", lambda d: d.__setitem__("2015-06", d["2015-06"] + 2e-8),
                                      True),
                                     ("5e-9 off in one month", lambda d: d.__setitem__("2015-06", d["2015-06"] + 5e-9),
                                      False),
                                     ("one month missing", lambda d: d.pop("2015-06"), True)):
            d = J.read_net_csv(ref_csv)
            edit(d)
            p2 = os.path.join(tmp, "ref2.csv")
            with open(p2, "w", encoding="utf-8", newline="\n") as f:
                f.write("month,net\n")
                for k2, v in d.items():
                    f.write("%s,%s\n" % (k2, "" if v is None else "%.12f" % v))
            lines = []
            j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs, ref=fig, n_expected=n_syn, ref_csv=p2)
            res = j.run()
            ran2 = J.R2L in [x[0] for x in j.ran]
            check("GATE R csv of 2026-12-10 with %s: %s" % (lab, "STOP before RISK2" if want_stop else "gate passes"),
                  (res is None and not ran2) if want_stop else (res is not None and ran2))
        # -- 8 (g): RISK2's net identical to the incumbent's; n not as expected; crash after RISK2 started
        memo["tag"] = "ident"
        cf2 = dict(cfgs)
        cf2[J.R2L] = cfgs[J.INC]
        lines = []
        j = new_job(TJob, root, mp, lines, cfgs=cf2, inputs=inputs, ref=fig, n_expected=n_syn, ref_csv=ref_csv)
        dec = j.run()
        check("RISK2 net identical to the incumbent's -> letter g", dec is not None and dec["letter"] == "g" and
              any("CONSEQUENCE 8g" in x for x in lines))
        memo["tag"] = None
        lines = []
        j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs, ref=dict(fig), n_expected=n_syn + 1,
                    ref_csv=ref_csv)
        j.ref[("ret", "n")] = fig[("ret", "n")]
        dec = j.run()
        check("n of the paired test not the expected count -> letter g", dec is not None and dec["letter"] == "g")

        class Crash(TJob):
            def deciding(self, *a, **k):
                self.out("RISK (i) partial line")
                raise ValueError("boom 0.123456")
        lines = []
        j = new_job(Crash, root, mp, lines, cfgs=cfgs, inputs=inputs, ref=fig, n_expected=n_syn, ref_csv=ref_csv)
        res = j.run()
        txt = "\n".join(lines)
        check("a crash after RISK2's run started -> STOP naming entry item 8 (g), numbers in the error scrubbed",
              res is None and "entry item 8 (g)" in txt and "0.123456" not in txt)
        check("temporary folders removed after every run", not os.path.exists(j.tmp))
        ctx = {"J": J, "TJob": TJob, "memo": memo, "cfgs": cfgs, "inputs": inputs, "fig": fig, "n_syn": n_syn,
               "ref_csv": ref_csv, "store": store, "conv": conv, "tmp": tmp, "root": root, "mp": mp, "clean": clean}
        for fn in (corr_m2, corr_s2, corr_s3, corr_s4, corr_s5, corr_s6_run, corr_s7):
            guarded(check, fn.__name__, fn, check, ctx)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    check("(4) synthetic job checks time %.0fs" % (time.time() - t0), True)


def guarded(check, name, fn, *a):
    """A part that raises counts as one FAIL (so that the old code shows its failures instead of stopping the run)."""
    try:
        fn(*a)
    except Exception as e:  # noqa: BLE001
        check("%s raised %s: %s" % (name, type(e).__name__, str(e)[:200]), False)


def fake_pc_local(tmp, name, edit_engine=False, edit_data=False, drop_trials=False):
    """A PC-like local\\ folder: lib\\ with engine_ref.json, the freeze record, a COPY of gm (code, data, trials.csv)
    and of gm_engine.py (optionally edited), work\\free\\raw without the zip."""
    local = os.path.join(tmp, name)
    lib = os.path.join(local, "lib")
    os.makedirs(lib)
    shutil.copy(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), lib)
    shutil.copy(os.path.join(REPO, "docs", "research", "registration", "FREEZE_2026-11-28.json"), lib)
    shutil.copytree(os.path.join(REPO, "gm"), os.path.join(lib, "gm"),
                    ignore=shutil.ignore_patterns("__pycache__", "site_data", "*.md"))
    if drop_trials:
        os.remove(os.path.join(lib, "gm", "trials.csv"))
    if edit_data:
        d = os.path.join(lib, "gm", "data")
        f = sorted(x for x in os.listdir(d) if x.lower().endswith(".csv"))[0]
        with open(os.path.join(d, f), "ab") as fh:
            fh.write(b"\n")
    shutil.copy(os.path.join(REPO, "tools", "bbgq", "lib", "gm_engine.py"), lib)
    if edit_engine:
        with open(os.path.join(lib, "gm_engine.py"), "a", encoding="utf-8") as fh:
            fh.write("\n# x\n")
    os.makedirs(os.path.join(local, "work", "free", "raw"))
    return local


def run_gate_a(local):
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.join(REPO, "tools", "bbgq", "lib"), REPO]),
               BBG_WORK=os.path.join(local, "work"))
    r = subprocess.run([sys.executable, GATE_A_PATH], cwd=local, env=env, capture_output=True, text=True)
    return r.stdout, r.stderr


def part_gate_a_job(check):
    """The PC job of gate (a) in a clean interpreter on fake PC folders: (1) no zip -> input check (b) STOP before any
    engine run; (2) S1: an edited lib\\gm_engine.py or lib\\gm\\data stops it BEFORE the input check; (3) M2 preflight
    line. A store that passes (a) with a fake manifest is impossible here (the manifest is registered), so the job's
    carried inputs2.py and manifest are checked byte for byte instead (part_payload)."""
    tmp = tempfile.mkdtemp(prefix="gm_risk2_ga_")
    try:
        o, e = run_gate_a(fake_pc_local(tmp, "clean"))
        check("gate (a) PC job on a folder without the zip: payload, risk.py, inputs2.py, gm code and freeze record "
              "PASS, input check (a) PASS, then STOP at (b) before any engine run (item 8 (b))",
              "IMPORTED tools/gm_risk/risk.py" in o and "PASS gm code vs engine_ref.json" in o and
              "INPUT CHECK (a)" in o and "| PASS" in o and "INPUT CHECK (b)" in o and "STOP: input check (b)" in o and
              "8 (b)" in o and "unwrapped engine run" not in o and "=== END ===" in o, (o + e)[-400:])
        check("S1 gate (a) job, clean lib: gm_engine.py = the freeze record's lib pin and gm\\data = engine_ref.json, "
              "both PASS before the input check; M2 preflight line TRIAL LOG PREFLIGHT ... PASS printed",
              "LIB gm_engine.py" in o and "PASS gm\\data vs engine_ref.json" in o and
              "TRIAL LOG PREFLIGHT" in o and o.index("TRIAL LOG PREFLIGHT") < o.index("INPUT CHECK (a)") and
              "| PASS (printed for the deciding job" in o, (o + e)[-400:])
        for lab, kw in (("lib\\gm_engine.py with '# x' appended", {"edit_engine": True}),
                        ("a byte added to a lib\\gm\\data csv", {"edit_data": True})):
            o, e = run_gate_a(fake_pc_local(tmp, "s1_" + str(len(lab)), **kw))
            check("S1 gate (a) job with %s: STOP before the input check (nothing built)" % lab,
                  "STOP" in o and "INPUT CHECK (a)" not in o and "unwrapped engine run" not in o, (o + e)[-300:])
        o, e = run_gate_a(fake_pc_local(tmp, "m2", drop_trials=True))
        check("M2 gate (a) job with lib\\gm\\trials.csv missing: the preflight line says FAIL (seen before the deciding "
              "job is queued)", "TRIAL LOG PREFLIGHT" in o and "not found | FAIL" in o, (o + e)[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_inputs(check):
    """ADDENDUM 2026-12-21 item 1 (a)-(g) on invented stores (tools/gm_risk/inputs2.py)."""
    import inputs2 as I2
    tmp = tempfile.mkdtemp(prefix="gm_risk2_in_")
    try:
        files = {"F%03d.csv" % i: b"f,%d\n" % i for i in range(200)}
        files.update({"research/R%02d.csv" % i: b"r,%d\n" % i for i in range(22)})
        xls = ["research/eia_%02d.xls" % i for i in range(16)] + ["research/cb_au_f2_hist.xls"]
        files.update({p: b"\xd0\xcf%d" % i for i, p in enumerate(xls)})
        assert len(files) == 239

        def case(name, mutate=None, converted=tuple(xls)):
            root = os.path.join(tmp, name)
            free = os.path.join(root, "free")
            man, zm = make_store(free, files, converted)
            mp = os.path.join(root, "manifest.txt")
            open(mp, "w", encoding="utf-8", newline="\n").write(man)
            dig = I2.original_digest(zm)
            ms = sha(mp)
            if mutate:
                r = mutate(root, free, zm, mp)
                if r:
                    ms, dig = r.get("ms", ms), r.get("dig", dig)
            lines = []
            try:
                res = I2.check(free, mp, dig, lines.append, manifest_sha=ms)
                return res, None, lines
            except I2.InputStop as e:
                return None, str(e), lines

        res, err, lines = case("pass")
        check("input check PASS with 17 recorded conversions: exact 222, converted by record 17, zip sha256 printed, "
              "(a)-(g) in order", err is None and res["exact"] == 222 and res["converted"] == 17 and
              [l.split()[2] for l in lines if l.startswith("INPUT CHECK")] == ["(a)", "(b)", "(c)", "(d)", "(e)",
                                                                                "(f)", "(g)"] and
              any("sha256" in l and "gm_free_inputs.zip" in l for l in lines), err or lines[-1])
        # S3: the sha256 step (f) accepted, per file
        zm = json.loads(zipfile.ZipFile(os.path.join(tmp, "pass", "free", "gm_free_inputs.zip")).read(
            "inputs_manifest.json"))
        want = {I2.zrel(p_): (zm["files"][I2.zrel(p_)]["sha256"] if p_ in xls else hashlib.sha256(b).hexdigest())
                for p_, b in files.items()}
        check("S3 inputs2.check returns, per file, the sha256 step (f) accepted (the manifest's for 222 exact files, "
              "the zip's recorded 'sha256' for 17 converted ones)", isinstance(res.get("sha"), dict) and
              res["sha"] == want and set(res["sha"]) == set(res["files"]), sorted(res)[:8])
        # S8: one digest over the zip's sha256 and the converted files
        h = hashlib.sha256(("zip %s\n" % res["zip_sha"]).encode())
        for rel in sorted(I2.zrel(x) for x in xls):
            h.update(("%s %s\n" % (rel, zm["files"][rel]["sha256"])).encode())
        check("S8 inputs2.check prints and returns the input record digest (sha256 over the zip's sha256 and the 17 "
              "converted files), recomputed here", res.get("record_digest") == h.hexdigest() and
              any(l.startswith("INPUT RECORD DIGEST %s" % h.hexdigest()) for l in lines), res.get("record_digest"))

        def wz(zm2, raw=None):
            return lambda root, free, zm, mp: (write_zip(free, zm2(zm) if zm2 else zm, raw), None)[1]

        def m_a(root, free, zm, mp):
            return {"ms": "0" * 64}

        def m_b_missing(root, free, zm, mp):
            os.remove(os.path.join(free, "gm_free_inputs.zip"))

        def m_b_bad(root, free, zm, mp):
            write_zip(free, zm, raw_json="{not json")

        def m_c(root, free, zm, mp):
            return {"dig": "1" * 64}

        def m_d_set(root, free, zm, mp):
            z = json.loads(json.dumps(zm))
            z["files"]["raw/EXTRA.csv"] = dict(z["files"]["raw/F000.csv"])
            write_zip(free, z)
            return {"dig": I2.original_digest(z)}

        def m_d_orig(root, free, zm, mp):
            z = json.loads(json.dumps(zm))
            z["files"]["raw/F001.csv"]["original_sha256"] = "2" * 64
            write_zip(free, z)
            return {"dig": I2.original_digest(z)}

        def m_e_extra(root, free, zm, mp):
            open(os.path.join(free, "research", "stray.csv"), "wb").write(b"x")

        def m_e_missing(root, free, zm, mp):
            os.remove(os.path.join(free, "raw", "F005.csv"))

        def m_f_csv(root, free, zm, mp):
            open(os.path.join(free, "raw", "F007.csv"), "wb").write(b"changed\n")

        def m_f_convbytes(root, free, zm, mp):
            open(os.path.join(free, "research", "eia_03.xls"), "wb").write(b"PKother")

        def m_f_notlisted(root, free, zm, mp):
            z = json.loads(json.dumps(zm))
            z["converted"] = [r for r in z["converted"] if r != "research/eia_04.xls"]
            write_zip(free, z)

        def m_f_noflag(root, free, zm, mp):
            z = json.loads(json.dumps(zm))
            del z["files"]["research/eia_05.xls"]["converted"]
            write_zip(free, z)

        def m_f_notxls(root, free, zm, mp):
            # a .csv shipped 'converted by record' in the zip is still refused (name must end in .xls)
            z = json.loads(json.dumps(zm))
            b = b"PKf,9\n"
            open(os.path.join(free, "raw", "F009.csv"), "wb").write(b)
            z["files"]["raw/F009.csv"].update(sha256=hashlib.sha256(b).hexdigest(), converted="x")
            z["converted"].append("raw/F009.csv")
            write_zip(free, z)

        stops = [("(a) the manifest's sha256 not the registered one", m_a, "(a)"),
                 ("(b) zip missing", m_b_missing, "(b)"), ("(b) zip manifest unreadable", m_b_bad, "(b)"),
                 ("(c) original digest not the freeze record's", m_c, "(c)"),
                 ("(d) zip file set differs", m_d_set, "(d)"), ("(d) an original_sha256 differs", m_d_orig, "(d)"),
                 ("(e) a file on disk not listed", m_e_extra, "(e)"), ("(e) a listed file missing", m_e_missing, "(e)"),
                 ("(f) a non-.xls file that differs", m_f_csv, "(f)"),
                 ("(f) a converted file whose bytes differ from the zip's recorded sha256", m_f_convbytes, "(f)"),
                 ("(f) an .xls that differs and is not in the converted list", m_f_notlisted, "(f)"),
                 ("(f) an .xls whose zip entry carries no 'converted'", m_f_noflag, "(f)"),
                 ("(f) a non-.xls file the zip records as converted", m_f_notxls, "(f)")]
        for lab, mut, step in stops:
            res, err, lines = case("stop_" + str(abs(hash(lab))), mut)
            check("input check STOP %s: stops at %s, no later step printed" % (lab, step),
                  res is None and err is not None and err.startswith(step) and
                  not any(l.startswith("INPUT CHECK (g)") for l in lines), err)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------------------------------------ (6) corrections
# One test (or more) per item of CHECK_RISK2_CODE.md (commit 537b1d3). Each fails on the v1 jobs / inputs2 1.0.0 (run
# with GM_RISK2_JOB / GM_RISK2_GATE_A pointing at the v1 files in a checkout of the build), except S4, whose tests fail
# on the check's plants P13-P15 (applied here to copies of the job's source).
def corr_m1(check):
    """M1: gate (a) passes an item only at difference 0 (the check's plant P20: invented offsets that gm_engine.compare's
    tolerances accept)."""
    import gm_engine as GE
    G = load_job(GATE_A_PATH, "gm_risk2_gate_a_m1")
    cases = [({"missing": 0, "maxdiff": 0.0}, True), ({"missing": 0, "maxdiff": 1e-12}, False),
             ({"missing": 0, "maxdiff": 5e-9, "pass": True}, False), ({"missing": 1, "maxdiff": 0.0, "pass": False},
                                                                      False),
             ({"missing": 0, "maxdiff": float("nan")}, False), ({"missing": 0}, False)]
    for r, want in cases:
        check("M1 gate (a) item_pass(%s) -> %s" % (r, "PASS" if want else "FAIL"), G.item_pass(r) == want)
    ref = json.load(open(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), encoding="utf-8"))
    fp = copy.deepcopy(ref)

    def bump(d, eps):
        for k, v in d.items():
            if isinstance(v, dict):
                bump(v, eps)
            elif isinstance(v, (int, float)) and not isinstance(v, bool) and v is not None:
                d[k] = v + eps
    bump(fp["book_year_sum"], 5e-9)
    bump(fp["pos_abs_sum"], 5e-7)
    rows = GE.compare(fp, ref)
    rows0 = GE.compare(ref, ref)
    ok, npass, nsame = G.gate_verdict(rows, rows0)
    check("M1 plant P20 (engine output +5e-9 on book-year sums, +5e-7 on position sums): gm_engine.compare's tolerance "
          "flags pass %d of %d, the job's rule passes %d of %d -> GATE (a) %s" % (
              sum(r["pass"] for r in rows), len(rows), npass, len(rows), "PASS" if ok else "FAIL"),
          all(r["pass"] for r in rows) and len(rows) == 24 and npass < 24 and not ok)
    ok0, np0, ns0 = G.gate_verdict(rows0, rows0)
    check("M1 identical fingerprint: 24 of 24 at difference 0 -> GATE (a) PASS", ok0 and np0 == 24 and ns0 == 24)
    src = open(GATE_A_PATH, encoding="utf-8").read()
    check("M1 the gate (a) job's verdict and its PASS / FAIL lines use item_pass, not gm_engine.compare's r['pass']",
          'r["pass"]' not in src.split("def main")[1].split("# ==== PAYLOAD")[0] and "gate_verdict(rows, rows0)" in src)


def corr_s2_const(check, J):
    check("S2 the deciding job pins RISK2's config hash: RISK2_HASH %s = 3c0890a465 = cfg_hash(risk2.RISK2)" % getattr(
        J, "RISK2_HASH", None), getattr(J, "RISK2_HASH", None) == "3c0890a465" == R2.config_hash())


def corr_s6_unit(check, J):
    """S6: the plain summary is a function of the printed measures: registered label word for word, then the bound."""
    nan = float("nan")

    def mm(lb, dsr, i=(-0.10, -0.05), iii=(0.11, 0.10)):
        return ({"i": {"inc": i[0], "cand": i[1]}, "ii": {"1975-1989": {"inc": 0.2, "cand": 0.1},
                                                          "1990-2010": {"inc": 0.25, "cand": 0.01}},
                 "iii": {"inc": iii[0], "cand": iii[1]}}, {"n": 432, "dsr": dsr, "lb95": lb, "p": 0.6})
    dec = {"i": True, "ii": True, "iii": True, "risk": True}
    m, r = mm(-0.12, -0.030)
    s = J.plain(dict(dec, letter="e", **{"return": False}), m, r)
    check("S6 plain 8e with dSR -0.030, lb95 -0.12: label B word for word, then 'lower 95% bound ... -0.1200 (point "
          "estimate -0.0300)', the rule (above -0.10), '(i) and (ii) ... not evidence'; no '(Sharpe difference'",
          J.LABEL_B in s and "-0.1200" in s and "-0.0300" in s and "above -0.10" in s and "not evidence" in s and
          "(Sharpe difference" not in s, s[:300])
    m, r = mm(nan, nan)
    s = J.plain(dict(dec, letter="e", **{"return": False}), m, r)
    check("S6 plain 8e when RETURN cannot be computed: 'RETURN could not be computed'; no 'nan' figure of RETURN",
          J.LABEL_B in s and "RETURN could not be computed" in s and "difference nan" not in s and
          "estimate nan" not in s, s[:300])
    m, r = mm(-0.05, 0.02)
    s = J.plain(dict(dec, letter="d", **{"return": True}), m, r)
    check("S6 plain 8d: label A word for word, the bound on 1975-2010 data, '(i) and (ii) are checks that the rules "
          "work as built, not evidence'", J.LABEL_A in s and "On 1975-2010 data" in s and "-0.0500" in s and
          "(i) and (ii) are checks that the rules work as built, not evidence" in s, s[:300])
    m, r = mm(0.01, 0.05, iii=(0.10946, 0.11142))
    s = J.plain(dict(dec, letter="f", iii=False, risk=False, **{"return": True}), m, r)
    check("S6 plain 8f names the check that failed with its printed values", "(iii)" in s and "0.11142" in s and
          "0.10946" in s and J.LABEL_A not in s and J.LABEL_B not in s, s[:300])


def _gm_dir_ctx(newdir):
    import gm

    @contextlib.contextmanager
    def ctx():
        old = gm.__file__
        gm.__file__ = os.path.join(newdir, "__init__.py")
        try:
            yield
        finally:
            gm.__file__ = old
    return ctx()


def _gm_copy(tmp, name, trials=None):
    d = os.path.join(tmp, name)
    shutil.copytree(os.path.join(REPO, "gm"), d, ignore=shutil.ignore_patterns("__pycache__", "site_data"))
    if trials is False:
        os.remove(os.path.join(d, "trials.csv"))
    elif trials is not None:
        with open(os.path.join(d, "trials.csv"), "w", encoding="utf-8", newline="") as f:
            f.write(trials)
    return d


def _bad_trials():
    """gm/trials.csv with its first book row removed (book / pod digest and count change)."""
    import csv
    txt = open(os.path.join(REPO, "gm", "trials.csv"), encoding="utf-8", newline="").read()
    lines = txt.splitlines(keepends=True)
    head = next(csv.reader([lines[0]]))
    fi = head.index("family")
    for k in range(1, len(lines)):
        try:
            row = next(csv.reader([lines[k]]))
        except StopIteration:
            continue
        if len(row) > fi and row[fi] == "book":
            return "".join(lines[:k] + lines[k + 1:])
    raise AssertionError("no book row")


def _fresh(ctx, name):
    root = os.path.join(ctx["tmp"], name)
    md = make_local(ctx["J"], root, ctx["store"], ctx["conv"])
    return root, md


def _kw(ctx, **over):
    kw = dict(cfgs=ctx["cfgs"], inputs=ctx["inputs"], ref=ctx["fig"], n_expected=ctx["n_syn"], ref_csv=ctx["ref_csv"])
    kw.update(over)
    return kw


def _results_csvs(j):
    return [x for x in os.listdir(j.results) if x.endswith(".csv")] if os.path.isdir(j.results) else []


def corr_m2(check, ctx):
    """M2: lib\\gm\\trials.csv checked (exists, book / pod digest = the freeze record's) BEFORE any input is built, and
    again at the trial-row step (8 (g) wording)."""
    J, TJob = ctx["J"], ctx["TJob"]
    for lab, trials in (("missing", False), ("with its book / pod digest changed (a book row removed)", _bad_trials())):
        root, md = _fresh(ctx, "m2_" + lab[:7])
        gd = _gm_copy(ctx["tmp"], "gm_m2_" + lab[:7], trials)
        lines = []
        TJob.built = 0
        j = new_job(TJob, root, md, lines, **_kw(ctx))
        with _gm_dir_ctx(gd):
            res = j.run()
        txt = "\n".join(lines)
        check("M2 lib\\gm\\trials.csv %s: STOP in the engine check (TRIAL LOG PREFLIGHT FAIL) before any input is built; "
              "no book run, no GATE R file, the one repeat of 8 (g) not used" % lab,
              res is None and TJob.built == 0 and not j.ran and "TRIAL LOG PREFLIGHT" in txt and
              "INPUT CHECK (a)" not in txt and not _results_csvs(j) and "8 (g)" not in txt,
              [x for x in lines if x.startswith("STOP") or "PREFLIGHT" in x][:3])
    # the second check at the trial-row step: the file is replaced after the preflight passed
    root, md = _fresh(ctx, "m2_late")
    gd = _gm_copy(ctx["tmp"], "gm_m2_late")
    bad = _bad_trials()

    class Late(TJob):
        def deciding(self, *a, **k):
            out = super().deciding(*a, **k)
            with open(os.path.join(gd, "trials.csv"), "w", encoding="utf-8", newline="") as f:
                f.write(bad)
            return out
    lines = []
    j = new_job(Late, root, md, lines, **_kw(ctx))
    with _gm_dir_ctx(gd):
        res = j.run()
    txt = "\n".join(lines)
    check("M2 trials.csv changed after the preflight: STOP at the trial-row step naming entry item 8 (g); no trial row "
          "printed; the GATE R file not left in results\\ (S7)",
          res is None and "TRIAL LOG PREFLIGHT" in txt and "8 (g)" in [x for x in lines if x.startswith("STOP")][-1]
          and not any(x.startswith("TRIAL ROW") for x in lines) and not _results_csvs(j),
          [x for x in lines if x.startswith("STOP")][-1:])
    check("M2 clean run: TRIAL LOG PREFLIGHT PASS (freeze digest, 103 rows) printed before INPUT CHECK (a)",
          any(x.startswith("TRIAL LOG PREFLIGHT") and x.endswith("| PASS") for x in ctx["clean"]["lines"]) and
          "\n".join(ctx["clean"]["lines"]).index("TRIAL LOG PREFLIGHT") <
          "\n".join(ctx["clean"]["lines"]).index("INPUT CHECK (a)"))


def corr_s2(check, ctx):
    """S2 (the check's plant P03): RISK2 given a cost_ceiling AND its definition check blinded; the job stops on the
    pinned hash, before any input (in print_configs) or right before RISK2 runs (recheck)."""
    J, TJob = ctx["J"], ctx["TJob"]

    def planted(base, hook):
        class P(base):
            def _plant(self):
                self._orig = (self.R2, self.R2.check_definition)
                self.R2.RISK2["cost_ceiling"] = copy.deepcopy(RK.COST_CEILING)
                self.R2.check_definition = lambda cfg=None: []

            def _unplant(self):
                if getattr(self, "_orig", None):
                    mod, fn = self._orig
                    mod.RISK2.pop("cost_ceiling", None)
                    mod.check_definition = fn
        if hook == "materialize":
            def materialize(self):
                base.materialize(self)
                self._plant()
            P.materialize = materialize
        else:
            def reproduce(self, *a, **k):
                out = base.reproduce(self, *a, **k)
                self._plant()
                return out
            P.reproduce = reproduce
        return P
    for hook, where in (("materialize", "before the configurations are printed"),
                        ("reproduce", "after the reproduction gate passed, before RISK2 runs")):
        root, md = _fresh(ctx, "s2_" + hook)
        P = planted(TJob, hook)
        lines = []
        TJob.built = 0
        j = new_job(P, root, md, lines, **_kw(ctx))
        try:
            res = j.run()
        finally:
            j._unplant()
        txt = "\n".join(lines)
        ok = res is None and J.R2L not in [x[0] for x in j.ran] and "entry item 8 (a)" in txt
        if hook == "materialize":
            ok = ok and TJob.built == 0
        check("S2 plant P03 %s (risk2.RISK2 gets a cost_ceiling, check_definition blinded): STOP on the pinned hash "
              "3c0890a465, no RISK2 book run (8 (a))" % where, ok, [x for x in lines if "STOP" in x][:2])
    check("S2 planted objects restored (risk2.RISK2 without cost_ceiling, definition check live)",
          "cost_ceiling" not in R2.RISK2 and R2.check_definition() == [] and R2.config_hash() == "3c0890a465")
    root, md = _fresh(ctx, "s2_cfg")
    cf = dict(ctx["cfgs"])
    cf[J.R2L] = dict(ctx["cfgs"][J.R2L], cost_ceiling=copy.deepcopy(RK.COST_CEILING))
    lines = []
    j = new_job(TJob, root, md, lines, **_kw(ctx, cfgs=cf))
    res = j.run()
    check("S2 the config about to run holds a cost_ceiling key: the recheck right before RISK2 runs stops the job",
          res is None and J.R2L not in [x[0] for x in j.ran] and any("RISK2 RECHECK" in x and "FAIL" in x
                                                                      for x in lines),
          [x for x in lines if "STOP" in x or "RECHECK" in x][:2])
    check("S2 clean run: 'RISK2 config hash 3c0890a465 ... registered 3c0890a465 | PASS' and 'RISK2 RECHECK ... PASS'",
          any("registered 3c0890a465 | PASS" in x for x in ctx["clean"]["lines"]) and
          any(x.startswith("RISK2 RECHECK") and x.endswith("PASS") for x in ctx["clean"]["lines"]))


def corr_s3(check, ctx):
    """S3: a source file changed between the input check and the copy is caught (copies compared with the sha256 the
    check accepted, not with a second read of the source)."""
    J, TJob = ctx["J"], ctx["TJob"]
    root, md = _fresh(ctx, "s3")

    class S3(TJob):
        def check_store(self):
            orig = self.I2.check

            def chk(*a, **k):
                res = orig(*a, **k)
                with open(res["files"]["raw/A.csv"], "wb") as fh:
                    fh.write(b"a,7\n")
                return res
            self.I2.check = chk
            try:
                return super().check_store()
            finally:
                self.I2.check = orig
    lines = []
    TJob.built = 0
    j = new_job(S3, root, md, lines, **_kw(ctx))
    res = j.run()
    check("S3 a store file changed after the input check accepted it: the copy is compared with the accepted sha256 -> "
          "STOP before any input is built", res is None and TJob.built == 0 and not j.ran and
          any(x.startswith("STOP") and "accepted" in x for x in lines), [x for x in lines if "STOP" in x or
                                                                         x.startswith("STORE")][:2])


def _s4_mismatches(ctx, lines, gp):
    """Independent recomputation (the check's tools/mytest.py): RETURN, (ii) both eras, the GATE R csv. -> list."""
    from gm import stats as ST
    J, memo, cfgs = ctx["J"], ctx["memo"], ctx["cfgs"]
    import re
    bad = []
    inc = memo[(J.INC, "design", None)]
    r2d = memo[(J.R2L, "design", None)]
    r2l = memo[(J.R2L, None, None)]
    a, b = pd.Period("1975-01", "M"), pd.Period("2010-12", "M")
    r = ST.paired_sr_test(inc["bk"]["net"].loc[a:b], r2d["bk"]["net"].loc[a:b], n=10000, block=6, seed=CF.TEST_SEED)
    rl = [x for x in lines if x.startswith("RETURN gm.stats.paired_sr_test")]
    mt = re.search(r"n (\d+) \(\d+ expected\) \| dSR (\S+) \| lb95 (\S+) \| p (\S+?)(?: \||$)", rl[0]) if rl else None
    want = ("%d" % r["n"], "%.4f" % r["dsr"], "%.4f" % r["lb95"] if np.isfinite(r["lb95"]) else "nan", "%.4f" % r["p"])
    if not mt or mt.groups() != want:
        bad.append("RETURN %s vs recomputed %s" % (mt.groups() if mt else None, want))
    cfg = cfgs[J.R2L]
    pos = r2d["rec"]["pos_after_cap"]
    w = np.array([float(cfg.get("gross_weights", {}).get(k, 1.0)) for k in pos.columns])
    g = (pos.abs().values * w).sum(axis=1)
    cut = pd.Series(g > float(cfg["gross_cap"]), index=pos.index)
    net = r2d["bk"]["net"]
    for era, ea, eb in (("1975-1989", "1975-01", "1989-12"), ("1990-2010", "1990-01", "2010-12")):
        s = net.loc[pd.Period(ea, "M"):pd.Period(eb, "M")]
        months = s.index[s.notna()]
        c = cut.shift(1).reindex(months).fillna(False).astype(bool)
        mine = "%.4f (%d of %d)" % (float(c.mean()), int(c.sum()), len(months))
        ln = [x for x in lines if x.startswith("RISK (ii) %s" % era)]
        mt = re.search(r"\| RISK2 (\S+ \(\d+ of \d+\))", ln[0]) if ln else None
        if not mt or mt.group(1) != mine:
            bad.append("(ii) %s %s vs recomputed %s" % (era, mt.group(1) if mt else None, mine))
    want = r2l["bk"]["net"].loc[pd.Period("2011-01", "M"):pd.Period("2026-09", "M")]
    if not os.path.exists(gp):
        bad.append("GATE R csv missing")
    else:
        got = J.read_net_csv(gp)
        if sorted(got) != sorted(str(k) for k in want.index) or len(got) != 189:
            bad.append("GATE R csv months")
        else:
            mx = max(abs(got[str(k)] - v) for k, v in want.items() if v == v and got[str(k)] is not None)
            if mx > 1e-10 or any((got[str(k)] is None) != (v != v) for k, v in want.items()):
                bad.append("GATE R csv values (largest difference %.1e)" % mx)
    return bad


def corr_s4(check, ctx):
    """S4: RETURN, (ii) and the GATE R csv recomputed independently on the clean synthetic run; the check's plants
    P13 (block 12), P14 ((ii) with the incumbent's weights), P15 (GATE R from 'gross') each caught."""
    J, TJob = ctx["J"], ctx["TJob"]
    cl = ctx["clean"]
    bad = _s4_mismatches(ctx, cl["lines"], cl["gp"])
    check("S4 clean synthetic run: RETURN (paired_sr_test n=10000, block=6, seed=TEST_SEED), (ii) of both eras from "
          "RISK2's capture record with RISK2's weights, and the GATE R csv (RISK2 seal=None net, 189 months, 1e-10) "
          "equal an independent recomputation", not bad, bad)
    src = open(JOB_PATH, encoding="utf-8").read()
    plants = {
        "P13 RETURN with block = 12": (
            'r = ST.paired_sr_test(ni_, nc_, n=10000, block=6, seed=CF.TEST_SEED)',
            'r = ST.paired_sr_test(ni_, nc_, n=10000, block=12, seed=CF.TEST_SEED)', "RETURN"),
        "P14 (ii) of RISK2 with the incumbent's weights": (
            'sc, nc, cc = RUN.limit_share(r2["bk"], r2["rec"], ea, eb)',
            'sc, nc, cc = RUN.limit_share(r2["bk"], dict(r2["rec"], gross_weights=inc["rec"].get("gross_weights") or '
            '{}), ea, eb)', "(ii)"),
        "P15 GATE R csv written from 'gross'": (
            's = r2l[R2L]["bk"]["net"].loc[pd.Period(RUN.LATE[1], "M"):pd.Period(RUN.LATE[2], "M")]',
            's = r2l[R2L]["bk"]["gross"].loc[pd.Period(RUN.LATE[1], "M"):pd.Period(RUN.LATE[2], "M")]', "GATE R"),
    }
    for k, (lab, (a, b, what)) in enumerate(plants.items()):
        if src.count(a) != 1:
            check("S4 plant %s: the planted line is in the job once" % lab, False)
            continue
        pp = os.path.join(ctx["tmp"], "plant_%d.py" % k)
        with open(pp, "w", encoding="utf-8") as f:
            f.write(src.replace(a, b))
        Jm = load_job(pp, "gm_risk2_plant_%d" % k)
        TJm = job_class(Jm, ctx["memo"])
        root, md = _fresh(ctx, "s4_%d" % k)
        lines = []
        j = new_job(TJm, root, md, lines, **_kw(ctx))
        j.run()
        bad = _s4_mismatches(ctx, lines, gate_r_file(j, Jm))
        check("S4 plant %s: caught by the recomputation (%s)" % (lab, "; ".join(bad)[:120] or "not caught"),
              any(x.startswith(what) for x in bad), bad)


def corr_s5(check, ctx):
    """S5: every STOP names its consequence (entry item 8 letter or the nearest registered one)."""
    J, TJob = ctx["J"], ctx["TJob"]
    inputs = ctx["inputs"]

    class Disagree(TJob):
        def build_inputs(self):
            orig = self.RUN.build_inputs
            self.RUN.build_inputs = lambda store: dict(inputs, agree={"R": 3})
            self._inputs = None
            try:
                return J.Job.build_inputs(self)
            finally:
                self.RUN.build_inputs = orig

    class CrashRepro(TJob):
        def reproduce(self, *a, **k):
            raise ValueError("boom 1.234567")

    class CrashChecks(TJob):
        def platform(self):
            raise ValueError("boom 2.345678")

    class Differs(TJob):
        pass
    cases = [("design inputs and uncut inputs disagree", Disagree, "entry item 8 (c)"),
             ("a crash during the reproduction phase", CrashRepro, "entry item 8 (c)"),
             ("a crash in the checks before the input check", CrashChecks, "consequence:"),
             ("a store file that differs", Differs, "entry item 8 (b)")]
    for lab, cls, want in cases:
        root, md = _fresh(ctx, "s5_" + cls.__name__)
        if cls is Differs:
            with open(os.path.join(root, "work", "free", "raw", "A.csv"), "wb") as fh:
                fh.write(b"a,9\n")
        lines = []
        j = new_job(cls, root, md, lines, **_kw(ctx))
        res = j.run()
        st = [x for x in lines if x.startswith("STOP")]
        check("S5 STOP for %s names its consequence (%s) in the STOP line; no RISK2 book run" % (lab, want),
              res is None and st and want in st[-1] and "consequence" in st[-1] and
              J.R2L not in [x[0] for x in j.ran] and "1.234567" not in "\n".join(lines), st[-1:])


def corr_s6_run(check, ctx):
    """S6 on the clean synthetic run: every decimal number in the plain summary is printed above it."""
    import re
    lines, dec = ctx["clean"]["lines"], ctx["clean"]["dec"]
    pl = [k for k, x in enumerate(lines) if x.startswith("IN PLAIN WORDS")]
    if not pl:
        check("S6 clean run: IN PLAIN WORDS line present", False)
        return
    s = lines[pl[0]]
    above = "\n".join(lines[:pl[0]])
    nums = re.findall(r"-?\d+\.\d+", s)
    missing = [x for x in nums if x not in above]
    lab = {"d": ctx["J"].LABEL_A, "e": ctx["J"].LABEL_B}.get(dec["letter"]) if dec else None
    check("S6 clean synthetic run (letter %s): the %d decimal numbers of the plain summary all appear in the printed "
          "lines above it%s" % (dec and dec["letter"], len(nums), "; the registered label word for word" if lab else ""),
          nums and not missing and (lab is None or lab in s), missing[:5])


def corr_s7(check, ctx):
    """S7: the GATE R file is kept in results\\ only after the trial rows succeed, under a name with the run's UTC
    start time; a repeat never overwrites it."""
    import re
    J, TJob = ctx["J"], ctx["TJob"]
    cl = ctx["clean"]
    j0, gp = cl["job"], cl["gp"]
    name = os.path.basename(gp)
    check("S7 clean run: GATE R file %s in results\\ with the run's UTC start time in its name; 'GATE R file kept' "
          "with the same sha256 as printed when written" % name,
          re.match(r"gm_risk2_v2_risk2_net_2011-01_2026-09_\d{8}T\d{6}Z\.csv$", name) is not None and
          os.path.exists(gp) and any(x.startswith("GATE R file kept: ") and sha(gp) in x and "PASS" in x
                                      for x in cl["lines"]) and
          cl["lines"].index([x for x in cl["lines"] if x.startswith("GATE R file kept")][0]) >
          max(k for k, x in enumerate(cl["lines"]) if x.startswith("TRIAL ROW")))
    h0 = sha(gp)
    root = os.path.dirname(os.path.dirname(j0.results))
    md = (j0.manifest_path, j0.freeze_digest)
    lines = []
    j = new_job(TJob, root, md, lines, **_kw(ctx))
    j.results, j.stamp = j0.results, j0.stamp
    res = j.run()
    check("S7 a repeat with the same start time and results folder: STOP (8 (g)) instead of overwriting; the first "
          "run's file unchanged", res is None and sha(gp) == h0 and
          "8 (g)" in [x for x in lines if x.startswith("STOP")][-1], [x for x in lines if x.startswith("STOP")][-1:])

    class CrashTrial(TJob):
        def trial_rows(self, *a, **k):
            raise ValueError("boom")
    rr, md2 = _fresh(ctx, "s7_crash")
    lines = []
    j = new_job(CrashTrial, rr, md2, lines, **_kw(ctx))
    res = j.run()
    check("S7 a crash at the trial-row step (after the GATE R csv was written): STOP 8 (g), no csv left in results\\",
          res is None and not _results_csvs(j) and any("8 (g)" in x for x in lines if x.startswith("STOP")))


# ------------------------------------------------------------------------------------------------ (5) letters
def part_letters(check, J):
    nan = float("nan")

    def m(i=(-0.10, -0.05), ii=((0.20, 0.10), (0.25, 0.01)), iii=(0.11, 0.10), lb=-0.05, n=432, ident=False,
          dsr=-0.02):
        r = {"n": n, "dsr": dsr, "lb95": lb, "p": 0.5}
        if ident:
            r["identical"] = True
        return {"i": {"inc": i[0], "cand": i[1]},
                "ii": {"1975-1989": {"inc": ii[0][0], "cand": ii[0][1]}, "1990-2010": {"inc": ii[1][0],
                                                                                       "cand": ii[1][1]}},
                "iii": {"inc": iii[0], "cand": iii[1]}, "ret": r}
    cases = [
        ("all hold, lb95 above -0.10", m(), "d"),
        ("RETURN better than the incumbent (dSR > 0)", m(lb=0.05, dsr=0.1), "d"),
        ("lb95 exactly -0.10 (equal does not hold)", m(lb=-0.10), "e"),
        ("lb95 below -0.10", m(lb=-0.2), "e"),
        ("RETURN not computable (lb95 nan)", m(lb=nan), "e"),
        ("(i) tie (does not hold)", m(i=(-0.05, -0.05)), "f"),
        ("(i) worse", m(i=(-0.05, -0.06)), "f"),
        ("(i) not computable", m(i=(-0.05, nan)), "f"),
        ("(ii) tie in 1975-1989", m(ii=((0.20, 0.20), (0.25, 0.01))), "f"),
        ("(ii) higher in 1990-2010", m(ii=((0.20, 0.10), (0.25, 0.30))), "f"),
        ("(ii) incumbent 0 in an era (counts as held)", m(ii=((0.0, 0.0), (0.25, 0.01))), "d"),
        ("(ii) not computable", m(ii=((nan, 0.1), (0.25, 0.01))), "f"),
        ("(iii) tie (holds)", m(iii=(0.10946, 0.10946)), "d"),
        ("(iii) higher", m(iii=(0.10946, 0.11142)), "f"),
        ("(iii) not computable", m(iii=(0.1, nan)), "f"),
        ("RISK fails while RETURN holds", m(iii=(0.1, 0.2), lb=0.0), "f"),
        ("identical series", m(ident=True), "g"),
        ("n 431", m(n=431), "g"),
        ("n 432 but identical series flag from the job", dict(m(), identical_series=True), "g"),
    ]
    for lab, mm, want in cases:
        got = J.letter(RUN, mm)["letter"]
        check("decision letter: %s -> 8%s" % (lab, want), got == want, got)


# ------------------------------------------------------------------------------------------------ --full: gates
def gate_a(check, M):
    import gm_engine as GE
    ref = json.load(open(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), encoding="utf-8"))
    t0 = time.time()
    fp0 = GE.fingerprint(GE.run(M=M), M)
    with RK.installed():
        fp1 = GE.fingerprint(GE.run(M=M), M)
    check("gate (a): wrappers removed after the run", not RK.is_installed())
    rows0 = GE.compare(fp1, fp0)
    nsame = sum(1 for r in rows0 if r["maxdiff"] == 0 and r["missing"] == 0)
    check("gate (a), cached store: the 24 reference cells with the wrappers installed and the keys off are UNCHANGED "
          "(wrapped = unwrapped fingerprint, %d of %d items identical)" % (nsame, len(rows0)),
          nsame == len(rows0) == 24)
    r1 = GE.compare(fp1, ref)
    r0 = GE.compare(fp0, ref)
    n1, n0 = sum(r["pass"] for r in r1), sum(r["pass"] for r in r0)
    print("INFO | gate (a), cached store vs engine_ref.json: wrapped %d of %d PASS, unwrapped %d of %d PASS (the cached "
          "store is macro-data 264d0a2, not the registered 239-file store: 67 Yahoo files differ, two files missing; "
          "the 24-of-24 form runs on the PC: tools/bbgq/jobs/gm_risk2_gate_a_v1.py) | %.0fs" % (
              n1, len(r1), n0, len(r0), time.time() - t0), flush=True)
    check("gate (a): wrapped and unwrapped pass the same reference items", [r["pass"] for r in r1] ==
          [r["pass"] for r in r0])


def build_live(M):
    P, G_, DL = M["P"], M["G"], M["DL"]
    with contextlib.redirect_stdout(io.StringIO()):
        R, _src, _flag, _rf = P.build()
        D = DL.build()
        gspc = DL.yahoo_daily("^GSPC")
        S = {"E": G_.econ_scores(R), "C": G_.carry_values(R), "V": G_.value_values(R)}
    G_._SDMX.clear()
    G_._PIT.clear()
    return R, D, S, gspc


def risk2_stages(bk):
    st = {"v* (vol)": bk["vol"], "v (vol_raw)": bk["vol_raw"], "F1 floor mask": bk["f1_floor"].astype(float),
          "F2 exclusion mask (all False)": bk["f2_excl"].astype(float), "positions": bk["pos"]}
    for f, p in bk["fam_pos"].items():
        st["family position " + f] = p
    return st


def gate_b(check, M):
    """Truncation at the eight registered cut dates with RISK2's keys on: positions and their inputs only."""
    import gm_engine as GE
    from gm import execution as EX
    from gm import seal as SL
    t0 = time.time()
    cfg = R2.RISK2

    def build(cut):
        with GE.Cut(M, cut):
            R, D, S, g = build_live(M)
        T = SL.resolve(SL.DESIGN)
        R, D, S, g = SL.cut_inputs(T, R, D, S, g)
        return R, D, S, EX.nyse_days(seal="design", gspc=g)

    def book(R, D, S, days):
        with RK.installed(), contextlib.redirect_stdout(io.StringIO()):
            return EX.run_k1(R, cfg, D, S, days, seal="design")

    full_in = build("2010-12-31")
    full = book(*full_in)
    check("gate (b) structure, cached store, RISK2 sealed: v* missing exactly where v is; v* >= v; floored = (v* > v); "
          "F2 mask all False; 'f2_h' None (no F2); F1 market-months floored to 2010-12: %d" % int(
              full["f1_floor"].sum().sum()),
          bool(full["vol"].notna().equals(full["vol_raw"].notna())) and
          bool(((full["vol"] - full["vol_raw"]).fillna(0) >= 0).all().all()) and
          bool(full["f1_floor"].equals((full["vol"] - full["vol_raw"]).fillna(0) > 0)) and
          not full["f2_excl"].any().any() and full["f2_h"] is None)
    allok = True
    for T in GE.CUT_DATES:
        t1 = time.time()
        cut = book(*build(T))
        Rf, Df, Sf, df = full_in
        alone = book(GE._mask(Rf, T), Df.loc[Df.index <= pd.Timestamp(T)], {k: GE._mask(v, T) for k, v in Sf.items()},
                     df[df <= pd.Timestamp(T)])
        Tp = pd.Period(pd.Timestamp(T), "M")
        a, b, c = risk2_stages(full), risk2_stages(cut), risk2_stages(alone)
        e2e = {k: GE._frame_diff(a[k], b[k], Tp) for k in a}
        own = {k: GE._frame_diff(a[k], c[k], Tp) for k in a}
        nf = sum(1 for r in e2e.values() if r["differ"])
        no = sum(1 for r in own.values() if r["differ"])
        cells = sum(r["cells"] for r in e2e.values())
        ok = nf == 0 and no == 0
        allok &= ok
        check("gate (b) truncation %s, RISK2 keys on: %d stages (v*, v, F1 mask, F2 mask, family positions, positions) "
              "months <= T: end-to-end differing stages %d, stage alone %d (%d cells compared) | %.0fs" % (
                  T, len(a), nf, no, cells, time.time() - t1), ok,
              "; ".join("%s %d" % (k, r["differ"]) for k, r in list(e2e.items()) + list(own.items()) if r["differ"]))
    check("GATE (b) TRUNCATION TEST (RISK2 keys on, %d cut dates) %s (%.0fs)" % (len(GE.CUT_DATES),
                                                                                  "PASS" if allok else "FAIL",
                                                                                  time.time() - t0), allok)


# ------------------------------------------------------------------------------------------------ main
def run(check, full=False):
    J = load_job()
    for fn in (part_files_ok, part_config, part_payload, part_ref, part_materialize, part_inputs, part_gate_a_job,
               part_letters, corr_m1, corr_s2_const, corr_s6_unit, part_job):
        args = (check, J) if fn not in (part_config, part_materialize, part_inputs, part_gate_a_job, corr_m1) else \
            (check,)
        guarded(check, fn.__name__, fn, *args)
    if full:
        import gm_engine as GE
        M = GE.setup()
        gate_a(check, M)
        gate_b(check, M)


def part_files_ok(check, J):
    check("risk.py sha256 unchanged (%s)" % sha(os.path.join(REPO, "tools", "gm_risk", "risk.py")),
          sha(os.path.join(REPO, "tools", "gm_risk", "risk.py")) == J.RISK_PY_SHA ==
          "5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5")
    check("run.py sha256 unchanged (%s)" % sha(os.path.join(REPO, "tools", "gm_risk", "run.py")),
          sha(os.path.join(REPO, "tools", "gm_risk", "run.py")) == J.RUN_PY_SHA ==
          "51ca76ce75d38e22b021e45feab93b7c569845dca9f0f0b02adfb534014df5c0")
    check("manifest, GATE R csv of 2026-12-10 and freeze record: registered sha256",
          sha(RUN.MANIFEST) == J.MANIFEST_SHA == RUN.MANIFEST_SHA and sha(OLD_CSV) == J.GATE_R_OLD_SHA and
          sha(os.path.join(REPO, "docs", "research", "registration", J.FREEZE_NAME)) == J.FREEZE_SHA)
    ok, why = _gm_untouched()
    check("risk2.py and the jobs edit nothing under gm/ (git diff %s..working tree, gm/CHANGES.md, gm/site_data and "
          "the appended rows of gm/trials.csv excepted; untracked files counted; FAIL without git)" % REG_COMMIT, ok, why)
    guarded(check, "part_s9", part_s9, check)


GM_EXCEPT = (":!gm/CHANGES.md", ":!gm/trials.csv", ":!gm/site_data")


def _gm_untouched(repo=REPO, base=REG_COMMIT, git="git"):
    """S9: -> (ok, reason). Nothing under gm/ differs from the registration commit (committed or not, tracked or not),
    except gm/CHANGES.md (later entries), gm/site_data (site exports, not read by the engine) and gm/trials.csv, which
    may only GROW by appended lines (entry item 6: the lead appends the two RISK2 rows). FAIL when git cannot answer."""
    try:
        r = subprocess.run([git, "-C", repo, "diff", "--quiet", base, "--", "gm"] + list(GM_EXCEPT),
                           capture_output=True, text=True)
        if r.returncode != 0:
            return False, "git diff %s: %s" % (base, "changes under gm/" if r.returncode == 1 else
                                                (r.stderr.strip()[:120] or "git failed"))
        u = subprocess.run([git, "-C", repo, "status", "--porcelain", "--untracked-files=all", "--", "gm"] +
                           list(GM_EXCEPT), capture_output=True, text=True)
        if u.returncode != 0 or u.stdout.strip():
            return False, "git status: %s" % (u.stdout.strip()[:120] or u.stderr.strip()[:120])
        old = subprocess.run([git, "-C", repo, "show", "%s:gm/trials.csv" % base], capture_output=True)
        if old.returncode != 0:
            return False, "git show %s:gm/trials.csv failed" % base
        with open(os.path.join(repo, "gm", "trials.csv"), "rb") as f:
            now = f.read()
        if not now.startswith(old.stdout):
            return False, "gm/trials.csv is not the registration commit's file plus appended lines"
        return True, ""
    except Exception as e:  # noqa: BLE001
        return False, "git not available (%s)" % type(e).__name__


def part_s9(check):
    """S9 on a throw-away git repository: a change under gm/ (committed, uncommitted or untracked), a rewritten
    trials.csv and a missing git all FAIL; appended trial rows and a CHANGES.md edit pass."""
    tmp = tempfile.mkdtemp(prefix="gm_risk2_s9_")
    try:
        def g(*a):
            return subprocess.run(["git", "-C", tmp] + list(a), capture_output=True, text=True)
        g("init", "-q")
        g("config", "user.email", "t@t")
        g("config", "user.name", "t")
        os.makedirs(os.path.join(tmp, "gm", "site_data"))
        for f, b in (("gm/x.py", "x = 1\n"), ("gm/trials.csv", "a,b\n1,2\n"), ("gm/CHANGES.md", "c\n"),
                     ("gm/site_data/s.csv", "s\n")):
            open(os.path.join(tmp, *f.split("/")), "w").write(b)
        g("add", "-A")
        g("commit", "-q", "-m", "base")
        base = g("rev-parse", "HEAD").stdout.strip()
        cases = []
        open(os.path.join(tmp, "gm", "trials.csv"), "a").write("3,4\n")
        open(os.path.join(tmp, "gm", "CHANGES.md"), "a").write("more\n")
        open(os.path.join(tmp, "gm", "site_data", "s.csv"), "a").write("t\n")
        cases.append(("appended trial rows, CHANGES.md and site_data edited", True, _gm_untouched(tmp, base)[0]))
        g("commit", "-q", "-am", "ok")
        cases.append(("the same, committed", True, _gm_untouched(tmp, base)[0]))
        open(os.path.join(tmp, "gm", "x.py"), "a").write("y = 2\n")
        cases.append(("gm/x.py edited, not committed", False, _gm_untouched(tmp, base)[0]))
        g("commit", "-q", "-am", "edit")
        cases.append(("gm/x.py edited and committed (git status alone would not see it)", False,
                      _gm_untouched(tmp, base)[0]))
        g("reset", "-q", "--hard", base)
        open(os.path.join(tmp, "gm", "new.py"), "w").write("z = 3\n")
        cases.append(("an untracked new file under gm/", False, _gm_untouched(tmp, base)[0]))
        os.remove(os.path.join(tmp, "gm", "new.py"))
        open(os.path.join(tmp, "gm", "trials.csv"), "w").write("a,b\n9,9\n")
        cases.append(("gm/trials.csv rewritten (not only appended)", False, _gm_untouched(tmp, base)[0]))
        g("checkout", "-q", "--", "gm/trials.csv")
        cases.append(("clean", True, _gm_untouched(tmp, base)[0]))
        cases.append(("git not available", False, _gm_untouched(tmp, base, git="/nonexistent/git")[0]))
        cases.append(("registration commit unknown", False, _gm_untouched(tmp, "0" * 40)[0]))
        for lab, want, got in cases:
            check("S9 _gm_untouched on a throw-away repository: %s -> %s" % (lab, "PASS" if want else "FAIL"),
                  got == want, got)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(REPO, "tools", "gm_risk"))
    full = "--full" in sys.argv
    res = {"pass": 0, "fail": 0}

    def check(name, cond, detail=""):
        ok = bool(cond)
        res["pass" if ok else "fail"] += 1
        print("%s | %s%s" % ("PASS" if ok else "FAIL", name, "" if ok or detail == "" else " | " + str(detail)[:300]),
              flush=True)

    t0 = time.time()
    run(check, full)
    print("GM RISK2 SMOKE %s | %d passed, %d failed | %s | %.0fs" % (
        "OK" if res["fail"] == 0 else "FAILED", res["pass"], res["fail"], "full" if full else "invented data",
        time.time() - t0))
    sys.exit(0 if res["fail"] == 0 else 1)
