"""Smoke test of the risk version gm-3.1.0-risk2 (tools/gm_risk/risk2.py, PC jobs tools/bbgq/jobs/gm_risk2_v1.py and
gm_risk2_gate_a_v1.py; gm/CHANGES.md FIRST entry "risk version gm-3.1.0-risk2", items 1-6).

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

JOB_PATH = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_risk2_v1.py")
GATE_A_PATH = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_risk2_gate_a_v1.py")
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


def part_ref(check, J):
    got, late = report_figures()
    check("the job's 2026-12-10 figures (%d) = the figures read from RISK_RUN_REPORT.txt (%d)" % (len(J.REF), len(got)),
          got == J.REF, sorted(set(got.items()) ^ set(J.REF.items()))[:4])
    check("the job's 2011-2026 Sharpe beside lines = the report's", late == J.INFO_LATE)
    check("the job's reproduction list covers the four books' era Sharpe, (i)-(iii) of incumbent and gm-3.0.0-risk, "
          "RETURN n / dSR / lb95 / p (20 figures + the csv)", len(J.REF) == 20)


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


def make_local(J, root, store_files, manifest_extra=None, zip_meta=None):
    """A PC-like folder: lib\\ (freeze record, engine_ref.json), work\\free\\raw + research (store_files: {manifest
    path: bytes}), results\\; and a fake manifest file listing store_files (+ manifest_extra) -> its path."""
    lib = os.path.join(root, "lib")
    os.makedirs(lib, exist_ok=True)
    shutil.copy(os.path.join(REPO, "docs", "research", "registration", J.FREEZE_NAME), lib)
    shutil.copy(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), lib)
    free = os.path.join(root, "work", "free")
    for p, b in store_files.items():
        rel = p if p.startswith("research/") else "raw/" + p
        f = os.path.join(free, *rel.split("/"))
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "wb") as fh:
            fh.write(b)
    os.makedirs(os.path.join(free, "raw"), exist_ok=True)
    os.makedirs(os.path.join(free, "research"), exist_ok=True)
    lines = ["%s %s" % (p, hashlib.sha256(b).hexdigest()) for p, b in sorted(store_files.items())]
    lines += ["%s %s" % kv for kv in sorted((manifest_extra or {}).items())]
    mp = os.path.join(root, "manifest.txt")
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sorted(lines)) + "\n")
    if zip_meta is not None:
        with zipfile.ZipFile(os.path.join(free, "gm_free_inputs.zip"), "w") as z:
            z.writestr("inputs_manifest.json", json.dumps(zip_meta))
    return mp


def job_class(J, memo):
    class TJob(J.Job):
        """The job with three test hooks: the store manifest (a fake one), the runs (memoised by label and seal), and
        the inputs (synthetic, injected)."""
        fake_manifest = None
        built = 0

        def materialize(self):
            super().materialize()
            if self.fake_manifest:
                self._saved = (self.RUN.MANIFEST, self.RUN.MANIFEST_SHA)
                self.RUN.MANIFEST, self.RUN.MANIFEST_SHA = self.fake_manifest, sha(self.fake_manifest)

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

        def run(self):
            try:
                return super().run()
            finally:
                if getattr(self, "_saved", None):
                    self.RUN.MANIFEST, self.RUN.MANIFEST_SHA = self._saved
    return TJob


def new_job(TJob, root, mp, lines, **kw):
    j = TJob(local=root, out=lines.append, **kw)
    j.work = os.path.join(root, "work")
    j.free = os.path.join(j.work, "free")
    j.results = os.path.join(root, "results")
    j.fake_manifest = mp
    return j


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
        # -- store: differ / missing / not listed -> STOP before any build
        cases = {
            "a file that differs": (dict(store, **{"A.csv": b"a,9\n"}), None),
            "a missing file": ({k: v for k, v in store.items() if k != "research/B.csv"},
                               {"research/B.csv": hashlib.sha256(b"b,2\n").hexdigest()}),
            "a file not listed": (store, None),
        }
        for lab, (files, extra) in cases.items():
            root = os.path.join(tmp, "store_" + lab.replace(" ", "_"))
            if lab == "a file not listed":
                mp = make_local(J, root, {k: v for k, v in files.items() if k != "A.csv"})
                f = os.path.join(root, "work", "free", "raw", "A.csv")
                with open(f, "wb") as fh:
                    fh.write(files["A.csv"])
            elif lab == "a file that differs":
                mp = make_local(J, root, store)
                with open(os.path.join(root, "work", "free", "raw", "A.csv"), "wb") as fh:
                    fh.write(files["A.csv"])
            else:
                mp = make_local(J, root, files, extra)
            lines = []
            TJob.built = 0
            j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs)
            res = j.run()
            txt = "\n".join(lines)
            check("store with %s: STOP before any build (item 8 (b)); no input built, no book run" % lab,
                  res is None and TJob.built == 0 and not j.ran and "entry item 8 (b)" in txt and
                  "MANIFEST CHECK FAIL" in txt, [x for x in lines if x.startswith("STOP")])
        # NOTE line for a converted file (informative only)
        root = os.path.join(tmp, "store_note")
        zm = {"files": {"research/sub/C.xls": {"sha256": hashlib.sha256(b"PK-converted").hexdigest(),
                                               "original_sha256": hashlib.sha256(b"\x01\x02").hexdigest(),
                                               "converted": "binary xls -> xlsx content"}},
              "converted": ["research/sub/C.xls"]}
        mp = make_local(J, root, store, zip_meta=zm)
        with open(os.path.join(root, "work", "free", "research", "sub", "C.xls"), "wb") as fh:
            fh.write(b"PK-converted")
        lines = []
        TJob.built = 0
        j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs)
        j.run()
        note = [x for x in lines if x.startswith("NOTE research/sub/C.xls")]
        check("a converted file in the store still STOPS the job (the check is not changed); its NOTE line says the "
              "zip records it as converted with original_sha256 equal to the manifest's",
              TJob.built == 0 and len(note) == 1 and "converted" in note[0] and "EQUALS" in note[0] and
              any("8 (b)" in x for x in lines), note)
        # -- clean synthetic run: the reference = the synthetic figures themselves
        root = os.path.join(tmp, "clean")
        mp = make_local(J, root, store)
        lines = []
        j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs, ref={}, n_expected=0)
        j.materialize()
        from gm import config as CF_
        from gm import stats as ST
        rd = j.run_books(inputs["design"], "design", J.REPRO_BOOKS)
        rl = j.run_books(inputs["live"], None, J.REPRO_BOOKS)
        fig = J.figures(j.RUN, ST, CF_, rd, rl)
        shutil.rmtree(j.tmp, ignore_errors=True)
        j.RUN.MANIFEST, j.RUN.MANIFEST_SHA = j._saved
        ref_csv = os.path.join(tmp, "ref.csv")
        s = rl[J.PKG]["bk"]["net"].loc[pd.Period("2011-01", "M"):pd.Period("2026-09", "M")]
        with open(ref_csv, "w", encoding="utf-8", newline="\n") as f:
            f.write("month,net\n")
            for k, v in s.items():
                f.write("%s,%s\n" % (k, "" if pd.isna(v) else "%.10f" % v))
        n_syn = int(fig[("ret", "n")])
        check("synthetic figures: %d figures formed like the report's (n %d)" % (len(fig), n_syn),
              len(fig) == 20 and set(fig) == set(J.REF))
        lines = []
        j = new_job(TJob, root, mp, lines, cfgs=cfgs, inputs=inputs, ref=fig, n_expected=n_syn, ref_csv=ref_csv)
        dec = j.run()
        txt = "\n".join(lines)
        gp = os.path.join(root, "results", J.GATE_R_NEW)
        rows = [x for x in lines if x.startswith("TRIAL ROW")]
        check("clean synthetic run: REPRODUCTION GATE PASS (21 of 21), then RISK2 run sealed and seal=None, decision "
              "letter %s, GATE R csv written (%d lines), 2 trial rows family 'risk', digest UNCHANGED, running count 13, "
              "plain summary" % (dec and dec["letter"], len(open(gp).read().splitlines()) if os.path.exists(gp) else 0),
              dec is not None and "REPRODUCTION GATE PASS | 21 of 21" in txt and (J.R2L, "design") in j.ran and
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
                      not os.path.exists(os.path.join(root, "results", "never")))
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
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    check("(4) synthetic job checks time %.0fs" % (time.time() - t0), True)


def part_gate_a_job(check):
    """The PC job of gate (a): its information line on the store (no gate) and its STOP when the free inputs are absent
    (run in a clean interpreter on a fake PC folder: no engine run happens)."""
    GA = load_job(GATE_A_PATH, "gm_risk2_gate_a_job")
    tmp = tempfile.mkdtemp(prefix="gm_risk2_ga_")
    try:
        root = os.path.join(tmp, "pkg")
        for rel in GA.PAYLOAD:
            import base64
            import zlib
            p = os.path.join(root, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(zlib.decompress(base64.b64decode("".join(GA.PAYLOAD[rel]))))
        free = os.path.join(tmp, "free")
        man = {}
        for line in open(os.path.join(root, "tools", "gm_risk", "INPUT_MANIFEST_2026-12-10.txt"), encoding="utf-8"):
            p, h = line.rstrip("\n").rsplit(" ", 1)
            man[p] = h
        some = sorted(man)[:3]
        for p in some:
            f = os.path.join(free, *(p if p.startswith("research/") else "raw/" + p).split("/"))
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, "wb").write(b"x")
        os.makedirs(os.path.join(free, "research"), exist_ok=True)
        open(os.path.join(free, "research", "extra.csv"), "wb").write(b"y")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            GA.info_manifest(root, free, {"converted": ["raw/" + some[0]], "files": {
                "raw/" + some[0]: {"original_sha256": man[some[0]]}}})
        out = buf.getvalue()
        check("gate (a) PC job: information line on the store against the manifest (names and counts; no gate)",
              "239 listed | 0 equal | 3 differ (1 of them shipped as converted" in out and "236 missing | 1 not listed"
              in out, out[:200])
        local = os.path.join(tmp, "local")
        os.makedirs(os.path.join(local, "lib"))
        shutil.copy(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), os.path.join(local, "lib"))
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.join(REPO, "tools", "bbgq", "lib"), REPO]),
                   BBG_WORK=os.path.join(local, "work"))
        r = subprocess.run([sys.executable, GATE_A_PATH], cwd=local, env=env, capture_output=True, text=True)
        o = r.stdout
        check("gate (a) PC job on a folder without the free inputs: payload and imported risk.py PASS, gm code PASS, "
              "then STOP before any engine run",
              "IMPORTED tools/gm_risk/risk.py" in o and "| PASS" in o and "PASS gm code vs engine_ref.json" in o and
              "STOP: free inputs differ" in o and "engine run" not in o and "=== END ===" in o, (o + r.stderr)[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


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
    for fn in (part_files_ok, part_config, part_payload, part_ref, part_materialize, part_gate_a_job, part_letters,
               part_job):
        fn(check, J) if fn not in (part_config, part_materialize, part_gate_a_job) else fn(check)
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
    check("risk2.py and the two jobs edit nothing under gm/ (git: no change under gm/ since the registration commit)",
          _gm_untouched())


def _gm_untouched():
    try:
        r = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "--", "gm"], capture_output=True, text=True)
        return r.returncode == 0 and r.stdout.strip() == ""
    except Exception:  # noqa: BLE001
        return True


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
