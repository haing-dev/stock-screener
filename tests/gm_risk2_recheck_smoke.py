"""Smoke test of the PC job tools/bbgq/jobs/gm_risk2_recheck_v1.py (CHECK_RISK2_RUN.md MUST 1), on INVENTED data only.

    python3 tests/gm_risk2_recheck_smoke.py                  run the checks
    python3 tests/gm_risk2_recheck_smoke.py --write-payload  rewrite the job's PAYLOAD block from the repository files

Parts:
  (1) the job's PAYLOAD = the repository files byte for byte, and its pins (risk.py, run.py, risk2.py, inputs2.py, the
      input manifest, the committed GATE R csv 40d3bab1...) are the registered sha256;
  (2) the job's REPORT figures = the figures read from tools/bbgq/results/gm_risk2_v2.txt by this test's own regular
      expressions;
  (3) static: the job calls none of run.py's / risk.py's measure functions nor gm.stats.sharpe, calls
      gm.stats.paired_sr_test once (MUST 1), opens no file for writing outside its temporary folder, has no trial-row or
      GATE R writer;
  (4) the own measures on hand-made frames with known answers; own_paired_sr = gm.stats.paired_sr_test exactly (same
      seed, same draws); csv comparison and the verdict both ways;
  (5) on a synthetic panel: the own measures = run.py's measures and gm.stats (the two codes agree on invented data);
      the job end to end: AGREES when the reference equals its figures, DOES NOT AGREE for a planted difference in each
      figure, in the csv (2e-10 off; 5e-11 passes; a missing month; a csv that is not the pinned file), and for a failed
      method check; it refuses to run (no book run) for a planted RISK2 hash, a planted incumbent hash, a store file
      that differs, a damaged payload and another freeze record; it writes nothing in its folder.
Prints PASS / FAIL lines and counts; no figure of RISK2 or of any book on real data is computed.
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import os
import re
import shutil
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "bbgq"), REPO,
           os.path.join(REPO, "tools", "gm_risk"), os.path.join(REPO, "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gm import config as CF  # noqa: E402
from gm import stats as ST  # noqa: E402
from tools.gm_risk import risk2 as R2  # noqa: E402
from tools.gm_risk import run as RUN  # noqa: E402

JOB_PATH = os.environ.get("GM_RISK2_RECHECK_JOB") or os.path.join(REPO, "tools", "bbgq", "jobs",
                                                                  "gm_risk2_recheck_v1.py")
REPORT_TXT = os.path.join(REPO, "tools", "bbgq", "results", "gm_risk2_v2.txt")
GATE_R_REPO = os.path.join(REPO, "docs", "research", "global_macro", "review_2026-12-10", "risk2_run",
                           "risk2_net_2011-01_2026-09.csv")
PAYLOAD_FILES = {
    "tools/__init__.py": None,
    "tools/gm_risk/__init__.py": "tools/gm_risk/__init__.py",
    "tools/gm_risk/risk.py": "tools/gm_risk/risk.py",
    "tools/gm_risk/run.py": "tools/gm_risk/run.py",
    "tools/gm_risk/risk2.py": "tools/gm_risk/risk2.py",
    "tools/gm_risk/inputs2.py": "tools/gm_risk/inputs2.py",
    "tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt": "tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt",
    "ref/risk2_net_2011-01_2026-09.csv":
        "docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv",
}


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_job(path=JOB_PATH, name="gm_risk2_recheck_job"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def bj_files():
    import build_risk2_job as BJ
    return BJ, {k: (BJ.EMPTY if v is None else v) for k, v in PAYLOAD_FILES.items()}


def write_payload():
    BJ, files = bj_files()
    new = BJ.render(JOB_PATH, files)
    with open(JOB_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    print("written %s sha256 %s" % (os.path.relpath(JOB_PATH, REPO), hashlib.sha256(new.encode()).hexdigest()))


# ------------------------------------------------------------------------------------------------ (1) payload
def part_payload(check, J):
    BJ, files = bj_files()
    check("PAYLOAD block = what build_risk2_job.block() writes from the repository files (regenerate with "
          "--write-payload)", BJ.render(JOB_PATH, files) == open(JOB_PATH, encoding="utf-8").read())
    check("PAYLOAD holds exactly the 8 files of the list", sorted(J.PAYLOAD) == sorted(PAYLOAD_FILES))
    for rel, src in PAYLOAD_FILES.items():
        b = J.payload_bytes(rel)
        want = b"" if src is None else open(os.path.join(REPO, *src.split("/")), "rb").read()
        check("payload %s byte for byte = the repository file (sha256 %s)" % (rel, hashlib.sha256(b).hexdigest()[:16]),
              b == want and hashlib.sha256(b).hexdigest() == J.PAYLOAD_SHA[rel])
    pins = {"tools/gm_risk/risk.py": J.RISK_PY_SHA, "tools/gm_risk/run.py": J.RUN_PY_SHA,
            "tools/gm_risk/risk2.py": J.RISK2_PY_SHA, "tools/gm_risk/inputs2.py": J.INPUTS2_PY_SHA,
            "tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt": J.MANIFEST_SHA, J.GATE_R_REL: J.GATE_R_SHA}
    reg = {"tools/gm_risk/risk.py": "5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5",
           "tools/gm_risk/run.py": "51ca76ce75d38e22b021e45feab93b7c569845dca9f0f0b02adfb534014df5c0",
           "tools/gm_risk/risk2.py": "3e10c8738c7fabfb8cb4173619a8d2f55f39d588f46e8269245bec07dd97f5b2",
           "tools/gm_risk/inputs2.py": "b8da755b14cf72370c40c80ba332da11237080a387d654c1a3c955aa53a1313b",
           "tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt":
               "ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76",
           J.GATE_R_REL: "40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036"}
    for rel, want in reg.items():
        check("pin %s = registered %s and = the payload's sha256" % (rel, want[:16]),
              pins[rel] == want and J.PAYLOAD_SHA[rel] == want)
    check("the committed GATE R csv in the repository has the pinned sha256", sha(GATE_R_REPO) == J.GATE_R_SHA)
    check("the job names gm_risk2_v2.txt by the repository file's sha256", sha(REPORT_TXT) == J.REPORT_FILE_SHA)
    check("RISK2 hash pinned 3c0890a465 = the repository's risk2.RISK2 hash; incumbent 77374d7bef = A1_INCUMBENT's",
          J.RISK2_HASH == "3c0890a465" == CF.cfg_hash(R2.RISK2) and J.INC_HASH == "77374d7bef" ==
          CF.cfg_hash(CF.A1_INCUMBENT))


# ------------------------------------------------------------------------------------------------ (2) report figures
def report_figures():
    """gm_risk2_v2.txt's figures, read here with regular expressions (independent of the job's REPORT dict)."""
    txt = open(REPORT_TXT, encoding="utf-8").read().replace("\r\n", "\n")
    out = {}
    m = re.search(r"^INPUT RECORD DIGEST ([0-9a-f]{64})", txt, re.M)
    out[("input", "record digest")] = m.group(1)
    m = re.search(r"^INPUT CHECK \(g\) exact (\d+), converted by record (\d+)", txt, re.M)
    out[("input", "exact")], out[("input", "converted by record")] = m.groups()
    for lab, key in (("incumbent", "incumbent"), ("RISK2    ", "RISK2")):
        m = re.search(r"five largest losses %s: (.*)$" % re.escape(lab), txt, re.M)
        items = [x.strip() for x in m.group(1).split(";")]
        for j, it in enumerate(items):
            out[("i5", key, j + 1)] = it
        out[("i", key)] = items[0]
    for era in ("1975-1989", "1990-2010"):
        m = re.search(r"^RISK \(ii\) %s .*?incumbent (\d\.\d{4} \(\d+ of \d+\)) \| RISK2 (\d\.\d{4} \(\d+ of \d+\))" %
                      era, txt, re.M)
        out[("ii", "incumbent", era)], out[("ii", "RISK2", era)] = m.groups()
    m = re.search(r"^RISK \(iii\) .*?incumbent (\d\.\d{5}) \(cost (\d\.\d{3})% of capital a year\) \| RISK2 (\d\.\d{5}) "
                  r"\(cost (\d\.\d{3})% a year\)", txt, re.M)
    out[("iii", "incumbent")], out[("iii cost %/yr", "incumbent")], out[("iii", "RISK2")], \
        out[("iii cost %/yr", "RISK2")] = m.groups()
    m = re.search(r"^RETURN .*?n (\d+) \(432 expected\) \| dSR (-?\d\.\d{4}) \| lb95 (-?\d\.\d{4}) \| p (\d\.\d{4})", txt,
                  re.M)
    n, dsr, lb, p = m.groups()
    for k in ("ret", "own paired"):
        out[(k, "n")], out[(k, "dsr")], out[(k, "lb95")], out[(k, "p")] = n, dsr, lb, p
    out[("plain sharpe difference", "1975-2010")] = dsr
    m = re.search(r"H2 dSR at twice the costs (-?\d\.\d{4})", txt)
    out[("plain sharpe difference", "2x costs (H2)")] = m.group(1)
    m = re.search(r"^REPRO sharpe7510 incumbent\s+\| 2026-12-10 (\d\.\d{3})\s+\| now (\d\.\d{3})", txt, re.M)
    out[("sharpe 1975-2010", "incumbent")] = m.group(2)
    blk = txt[txt.index("REPORTED, NO GATE"):txt.index("2011-01..2026-09 (seal=None")]
    for m in re.finditer(r"^  (incumbent|RISK2)\s+(1975-1989|1990-2010) net  months (\d+) \| return (-?\d+\.\d\d)%/yr \| "
                         r"volatility (\d+\.\d\d)% \| Sharpe (-?\d\.\d{3}) \| worst month (-?\d+\.\d\d)% \| worst fall "
                         r"(-?\d+\.\d)%", blk, re.M):
        out[("era", m.group(1), m.group(2))] = (
            "months %s | return %s%% | volatility %s%% | Sharpe %s | worst month %s%% | worst fall %s%%" % m.groups()[2:])
    return out


def part_report(check, J):
    got = report_figures()
    check("the job's REPORT (%d figures) = the figures read from gm_risk2_v2.txt by this test (%d)" % (
        len(J.REPORT), len(got)), got == J.REPORT, sorted(set(got.items()) ^ set(J.REPORT.items()))[:4])
    check("MUST 1's own figures: input digest + counts, (i) and five largest for both books, (ii) both eras for both, "
          "(iii) for both, RETURN n / dSR / lb95 / p, the plain Sharpe difference (%d)" % len(J.MUST1_KEYS),
          len(J.MUST1_KEYS) == 3 + 2 + 10 + 4 + 2 + 4 + 1 and
          all(k in J.MUST1_KEYS for k in J.REPORT if k[0] in ("i", "i5", "ii", "iii", "ret")))


# ------------------------------------------------------------------------------------------------ (3) static
def part_static(check):
    src = open(JOB_PATH, encoding="utf-8").read()
    code = src[:src.index("# ==== PAYLOAD")]
    banned = ["RUN.largest_loss", "RUN.limit_share", "RUN.cost_per_risk", "RUN.era_stats", "RUN.contributions",
              "RUN.decide", "RUN.net2x", "RUN.fmt_stats", "RK.limit_cut", "ST.sharpe", "ST.noninferiority",
              "ST.summary", "append_trials", "trial_rows(", "save_gate_r", "shutil.move", "RUN.check_manifest"]
    found = [b for b in banned if b in code]
    check("the job calls none of run.py's / risk.py's measure functions, gm.stats.sharpe, a trial-row or GATE R "
          "writer, run.check_manifest", not found, found)
    check("gm.stats.paired_sr_test called once (MUST 1)", code.count("paired_sr_test(") == 1)
    opens = re.findall(r"open\([^)]*?,\s*\"(w|wb|a|ab|x)\"", code)
    check("one file opened for writing (the payload, written inside the temporary folder)", opens == ["wb"], opens)
    check("no os.remove / os.replace / os.rename / copy into lib or work", not re.search(r"os\.(remove|replace|rename)\(",
                                                                                        code))


def part_materialize(check):
    """A clean interpreter (as on the PC) imports the job's own copy of tools/gm_risk, not the repository's."""
    import subprocess
    code = ("import sys, os, importlib.util\n"
            "sys.path.append(%r)\n"
            "spec = importlib.util.spec_from_file_location('j', %r); J = importlib.util.module_from_spec(spec); "
            "spec.loader.exec_module(J)\n"
            "lines = []\n"
            "job = J.Job(local=%r, out=lines.append, keep_tmp=True)\n"
            "job.materialize()\n"
            "root = os.path.join(job.tmp, 'pkg')\n"
            "print('FROM_COPY', all(m.__file__.startswith(root) for m in (job.RK, job.RUN, job.R2, job.I2)))\n"
            "print('CSV', job.csv_path.startswith(root), J.sha_file(job.csv_path) == J.GATE_R_SHA)\n"
            "import shutil; shutil.rmtree(job.tmp)\n") % (REPO, JOB_PATH, tempfile.gettempdir())
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=tempfile.gettempdir())
    check("clean interpreter: the job writes its PAYLOAD, checks every sha256, imports risk.py, run.py, risk2.py, "
          "inputs2.py from its own copy and reads the GATE R csv from its own pinned copy (%s)" % r.stdout.strip().replace(
              "\n", "; "), "FROM_COPY True" in r.stdout and "CSV True True" in r.stdout and r.returncode == 0,
          r.stderr[-300:])


# ------------------------------------------------------------------------------------------------ (4) pure functions
def toy_book():
    """3 markets, 6 months; positions decided at month-end (index = decision month), R_earn on earning months."""
    idx = pd.period_range("1989-10", "1990-03", freq="M")
    cols = ["eq_a", "bd_us_2y", "fx_b"]
    pos = pd.DataFrame([[1.0, 3.0, 1.0],      # 1989-10: unweighted 5.0 (cut), weighted (2y 0.2) 2.6
                        [2.0, 1.0, -1.0],     # 1989-11: 4.0
                        [1.0, 10.0, 1.0],     # 1989-12: unweighted 12, weighted 4.0
                        [0.5, 0.5, np.nan],   # 1990-01
                        [2.5, 2.5, 0.0],      # 1990-02: unweighted 5.0 (cut)
                        [1.0, 1.0, 1.0]], index=idx, columns=cols)
    R_earn = pd.DataFrame([[np.nan] * 3,
                           [0.01, -0.02, 0.03],
                           [-0.05, 0.01, 0.00],
                           [0.02, -0.001, 0.04],
                           [-0.10, 0.02, np.nan],
                           [0.01, 0.01, 0.01]], index=idx, columns=cols)
    gross = (pos.shift(1) * R_earn).sum(axis=1, min_count=1)
    cost = pd.Series([np.nan, 0.001, 0.002, 0.0005, 0.001, 0.003], index=idx)
    net = gross - cost
    return {"pos": pos, "R_earn": R_earn, "gross": gross, "net": net}


def part_pure(check, J):
    bk = toy_book()
    # (i): contributions 1989-11: 0.01, -0.06, 0.03; 1989-12: -0.10, 0.01, 0; 1990-01: 0.02, -0.01, 0.04;
    #      1990-02: -0.05, 0.01, nan; 1990-03: 0.025, 0.025, 0
    v, w = J.own_largest(bk, "1989-01", "1990-12", k=3)
    check("own_largest on a toy book: -0.10 (eq_a 1989-12), then -0.06 (bd_us_2y 1989-11), -0.05 (eq_a 1990-02)",
          abs(v + 0.10) < 1e-15 and [x[:2] for x in w] == [("eq_a", "1989-12"), ("bd_us_2y", "1989-11"),
                                                            ("eq_a", "1990-02")], w)
    v2, w2 = J.own_largest(bk, "1990-01", "1990-12", k=5)
    check("own_largest limited to earning months 1990: -0.05 first, 5 cells listed", abs(v2 + 0.05) < 1e-15 and
          len(w2) == 5, w2)
    # (ii) unweighted: final gross 5.0 at 1989-10 and 1990-02 (cut); 12 at 1989-12 cannot occur in the engine (it scales
    #      a book above 5 down to 5) and counts as cut by the rule 'final >= 5' -> earning months cut 1989-11, 1990-01,
    #      1990-03
    s, nm, nc, (cut, dec), umax, cmin = J.own_limit(bk, {}, "1989-11", "1990-03")
    check("own_limit unweighted: 3 of 5 earning months cut (1989-11, 1990-01, 1990-03 earn on cut decisions); largest "
          "uncut 4.0 (1989-11), smallest cut 5.0", (nm, nc) == (5, 3) and abs(s - 0.6) < 1e-15 and umax == 4.0 and
          cmin == 5.0, (s, nm, nc, umax, cmin))
    s, nm, nc, _c, _u, _m = J.own_limit(bk, {"bd_us_2y": 0.2}, "1989-11", "1990-03")
    check("own_limit with weights (2y 0.2): 1989-10 weighted 2.6 not cut, 1990-02 weighted 3.0 not cut -> 0 of 5",
          (nm, nc) == (5, 0), (s, nm, nc))
    s, nm, nc, _c, _u, _m = J.own_limit(bk, {}, "1990-01", "1990-12")
    check("own_limit per era: 1990 earning months 3, cut 2 (1990-01, 1990-03)", (nm, nc) == (3, 2))
    g = bk["gross"].loc["1989-11":].to_numpy()
    c = (bk["gross"] - bk["net"]).loc["1989-11":].to_numpy()
    want = c.mean() * 12 / (g.std(ddof=1) * np.sqrt(12))
    r3, cy = J.own_cost_per_risk(bk, "1989-01", "1990-12")
    check("own_cost_per_risk = mean cost x 12 / (sd gross x sqrt 12) by hand; cost %%/yr = mean cost x 1200 (%.6f)" % want,
          abs(r3 - want) < 1e-12 and abs(cy - c.mean() * 1200) < 1e-12)
    x = np.array([0.01, -0.02, 0.03, 0.005, -0.001, 0.02, 0.0, 0.01, -0.03, 0.015, 0.02, 0.01, -0.005])
    check("own_sharpe = mean / sd(n-1) x sqrt 12", abs(J.own_sharpe(x) - x.mean() / x.std(ddof=1) * np.sqrt(12)) < 1e-12)
    e = J.own_era(pd.Series(x, index=pd.period_range("2000-01", periods=len(x), freq="M")), "2000-01", "2001-12")
    wealth = np.cumprod(1 + x)
    check("own_era: months 13, worst month -3%, worst fall from compounded wealth",
          e["n"] == 13 and abs(e["wm"] + 0.03) < 1e-15 and
          abs(e["fall"] - (wealth / np.maximum.accumulate(wealth) - 1).min()) < 1e-15)
    rng = np.random.default_rng(11)
    same = True
    for k in range(4):
        T = [432, 300, 60, 25][k]
        b = rng.normal(0.01, 0.03, T)
        cc = b * 0.9 + rng.normal(0.001, 0.01, T)
        idx = pd.period_range("1975-01", periods=T, freq="M")
        fr = ST.paired_sr_test(pd.Series(b, idx), pd.Series(cc, idx), n=2000 if k else 10000, block=6, seed=20261101 + k)
        ow = J.own_paired_sr(b, cc, n=2000 if k else 10000, block=6, seed=20261101 + k)
        same &= all(fr[q] == ow[q] for q in ("dsr", "p", "lb95", "n"))
    check("own_paired_sr = gm.stats.paired_sr_test exactly (dSR, p, lb95, n; 4 invented pairs, T 432 / 300 / 60 / 25, "
          "n 10000 / 2000)", same)
    idx = pd.period_range("1975-01", periods=40, freq="M")
    b = rng.normal(0.01, 0.03, 40)
    fr = ST.paired_sr_test(pd.Series(b, idx), pd.Series(b, idx))
    ow = J.own_paired_sr(b, b)
    check("own_paired_sr on identical series: identical, as the frozen function", fr.get("identical") and
          ow.get("identical") and fr["lb95"] == ow["lb95"] == 0.0)
    ow = J.own_paired_sr(b[:20], b[:20] * 1.1)
    check("own_paired_sr with fewer than 24 months: no bound (nan), as the frozen function", ow["lb95"] != ow["lb95"])
    # csv
    idx = pd.period_range("2011-01", "2026-09", freq="M")
    net = pd.Series(rng.normal(0.003, 0.03, len(idx)), index=idx)
    text = "month,net\n" + "".join("%s,%.10f\n" % (m, v) for m, v in net.items())
    ref = J.csv_values(text)
    ok, nm, nb, mx = J.csv_compare(net, ref)
    check("csv_compare: the series vs its own 10-decimal csv: PASS, 189 months, largest difference <= 5e-11",
          ok and nm == 189 and nb == 0 and mx <= 5.0001e-11, (ok, nm, nb, mx))
    for lab, edit, want in (("2e-10 off in one month", lambda d: d.__setitem__("2015-06", d["2015-06"] + 2e-10), False),
                            ("5e-11 off in one month", lambda d: d.__setitem__("2015-06", round(net[pd.Period(
                                "2015-06", "M")], 12) + 5e-11), True),
                            ("one month missing", lambda d: d.pop("2015-06"), False),
                            ("one month more (2026-10)", lambda d: d.__setitem__("2026-10", 0.0), False),
                            ("one month empty", lambda d: d.__setitem__("2015-06", None), False)):
        d = dict(ref)
        edit(d)
        check("csv_compare with %s: %s" % (lab, "PASS" if want else "DIFFERS"), J.csv_compare(net, d)[0] == want)
    s2 = net.copy()
    s2.iloc[3] = np.nan
    check("csv_compare with the series missing a month: DIFFERS", not J.csv_compare(s2, ref)[0])
    bad = False
    try:
        J.csv_values("month,net\n2011-01,1\n2011-01,2\n")
    except ValueError:
        bad = True
    check("csv_values refuses a month listed twice and another header", bad and _raises(J.csv_values, "m,n\n"))
    # verdict
    rows_ok = [(("x", 1), "1", "1", True), (("y", 2), "2", "2", True)]
    meth_ok = {("m",): (True, "")}
    check("verdict: all PASS -> AGREES", J.verdict(rows_ok, True, meth_ok) == (True, "AGREES"))
    a, t = J.verdict(rows_ok[:1] + [(("y", 2), "2", "3", False)], True, meth_ok)
    check("verdict: one figure differs -> DOES NOT AGREE naming it", not a and t.startswith("DOES NOT AGREE") and "y 2" in t)
    a, t = J.verdict(rows_ok, False, meth_ok)
    check("verdict: csv differs -> DOES NOT AGREE", not a and "GATE R csv" in t)
    a, t = J.verdict(rows_ok, True, {("m",): (False, "")})
    check("verdict: a method check fails -> DOES NOT AGREE, says the recomputation is not valid", not a and
          "METHOD" in t and "not valid" in t)


def _raises(fn, *a):
    try:
        fn(*a)
    except Exception:  # noqa: BLE001
        return True
    return False


# ------------------------------------------------------------------------------------------------ (5) synthetic job
def setup_synth(J):
    import gm_risk2_smoke as S
    inputs = RUN.synth_inputs()
    cols = list(inputs["design"][0].columns)
    cfgs = {J.INC: S.cut_cfg(CF.A1_INCUMBENT, cols), J.R2L: S.cut_cfg(R2.RISK2, cols)}
    return S, inputs, cfgs


def snapshot(root):
    out = {}
    for d, _s, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root)] = sha(p)
    return out


def part_synth(check, J):
    t0 = time.time()
    S, inputs, cfgs = setup_synth(J)
    store = {"A.csv": b"a,1\n", "research/B.csv": b"b,2\n", "research/sub/C.xls": b"\x01\x02"}
    conv = ("research/sub/C.xls",)
    tmp = tempfile.mkdtemp(prefix="gm_risk2_recheck_smoke_")
    memo = {}

    class TJob(J.Job):
        def run_books(self, inputs_, seal, labels):
            out = {}
            for lab in labels:
                key = (lab, seal, memo.get("tag"))
                if key not in memo:
                    memo[key] = super().run_books(inputs_, seal, (lab,))[lab]
                    self.ran.pop()
                self.ran.append((lab, seal))
                out[lab] = memo[key]
            return out

    def new(root, md, lines, **kw):
        j = TJob(local=root, out=lines.append, cfgs=kw.pop("cfgs", cfgs), inputs=inputs, **kw)
        j.work = os.path.join(root, "work")
        j.free = os.path.join(j.work, "free")
        j.manifest_path, j.manifest_sha, j.freeze_digest = md[0], sha(md[0]), md[1]
        return j

    try:
        root = os.path.join(tmp, "clean")
        md = S.make_local(J, root, store, conv)
        # the synthetic runs, measured by the job's own functions and by run.py / gm.stats
        lines = []
        j = new(root, md, lines)
        j.materialize()
        rd = j.run_books(inputs["design"], "design", J.BOOKS)
        rl = j.run_books(inputs["live"], None, J.BOOKS)
        fig, meth, _info = J.mine_figures(rd, cfgs, ST, CF)
        shutil.rmtree(j.tmp, ignore_errors=True)
        a, b = J.DESIGN
        theirs = {}
        for lab in J.BOOKS:
            bk, rec = rd[lab]["bk"], rd[lab]["rec"]
            v, w = RUN.largest_loss(bk, a, b)
            theirs[("i", lab)] = "%s %s %.5f" % w[0]
            for k, x in enumerate(w):
                theirs[("i5", lab, k + 1)] = "%s %s %.5f" % x
            for era, ea, eb in J.ERAS:
                s_, n_, c_ = RUN.limit_share(bk, rec, ea, eb)
                theirs[("ii", lab, era)] = "%.4f (%d of %d)" % (s_, c_, n_)
                e = RUN.era_stats(bk["net"].loc[ea:eb])
                theirs[("era sharpe", lab, era)] = "%.3f" % e["sr"]
            r3, cy = RUN.cost_per_risk(bk, a, b)
            theirs[("iii", lab)], theirs[("iii cost %/yr", lab)] = "%.5f" % r3, "%.3f" % cy
        ni = rd[J.INC]["bk"]["net"].loc[a:b]
        nc = rd[J.R2L]["bk"]["net"].loc[a:b]
        r = ST.paired_sr_test(ni, nc, n=10000, block=6, seed=CF.TEST_SEED)
        theirs[("own paired", "dsr")], theirs[("own paired", "lb95")], theirs[("own paired", "p")] = (
            "%.4f" % r["dsr"], "%.4f" % r["lb95"], "%.4f" % r["p"])
        theirs[("plain sharpe difference", "1975-2010")] = "%.4f" % r["dsr"]
        theirs[("sharpe 1975-2010", J.INC)] = "%.3f" % ST.sharpe(ni.dropna())
        i2 = RUN.net2x(rd[J.INC]["bk"]).loc[a:b]
        c2 = RUN.net2x(rd[J.R2L]["bk"]).loc[a:b]
        theirs[("plain sharpe difference", "2x costs (H2)")] = "%.4f" % ST.noninferiority(ni, nc, i2, c2)["H2_dsr_2x"]
        mine = dict(fig)
        for lab in J.BOOKS:
            for era, _ea, _eb in J.ERAS:
                mine[("era sharpe", lab, era)] = fig[("era", lab, era)].split("Sharpe ")[1].split(" ")[0]
        diff = {k: (v, mine.get(k)) for k, v in theirs.items() if mine.get(k) != v}
        check("synthetic panel: the job's own measures = run.py's largest_loss / limit_share / cost_per_risk / "
              "era_stats and gm.stats (sharpe, paired_sr_test, noninferiority H2) on all %d figures" % len(theirs),
              not diff, list(diff.items())[:3])
        ok_m = all(v[0] for v in meth.values())
        check("synthetic panel: method checks PASS (cut months from final positions = after-cap gross > 5; "
              "contributions add up to gross) and some months were cut (%s)" % ", ".join(
                  fig[("ii", lab, era)] for lab in J.BOOKS for era, _a, _b in J.ERAS),
              ok_m and any(not fig[("ii", lab, era)].startswith("0.0000") for lab in J.BOOKS for era, _a, _b in J.ERAS))
        check("synthetic panel: the frozen paired test and own_paired_sr give the same printed figures",
              all(fig[("ret", q)] == fig[("own paired", q)] for q in ("n", "dsr", "lb95", "p")))
        check("synthetic panel: all keys of the job's REPORT are recomputed (input keys added by the run)",
              set(J.REPORT) - set(fig) == {("input", "record digest"), ("input", "exact"),
                                          ("input", "converted by record")})
        # synthetic reference csv of RISK2's seal=None net
        s = rl[J.R2L]["bk"]["net"].loc[pd.Period("2011-01", "M"):pd.Period("2026-09", "M")]
        csvp = os.path.join(tmp, "ref.csv")
        with open(csvp, "w", encoding="utf-8", newline="\n") as f:
            f.write("month,net\n" + "".join("%s,%s\n" % (k, "" if pd.isna(v) else "%.10f" % v) for k, v in s.items()))
        ref = {k: fig[k] for k in J.REPORT if k in fig}
        lines = []
        jj = new(root, md, lines, ref={}, csv_path=csvp)
        jj.csv_sha = sha(csvp)
        jj.run()
        dig = re.search(r"input record digest ([0-9a-f]{64})", "\n".join(lines)).group(1)
        ref.update({("input", "record digest"): dig, ("input", "exact"): "2", ("input", "converted by record"): "1"})
        # clean run -> AGREES
        before = snapshot(root)
        lines = []
        jj = new(root, md, lines, ref=ref, csv_path=csvp)
        jj.csv_sha = sha(csvp)
        res = jj.run()
        txt = "\n".join(lines)
        check("clean synthetic run: last line AGREES; %d figures PASS; GATE R csv PASS; books run = incumbent and RISK2, "
              "sealed and seal=None, nothing else" % len(ref),
              res is True and lines[-1] == "AGREES" and txt.count("| PASS") >= len(ref) and "DIFFERS" not in txt and
              jj.ran == [(J.INC, "design"), (J.R2L, "design"), (J.INC, None), (J.R2L, None)],
              [x for x in lines if "DIFFERS" in x or "STOP" in x][:3] + [lines[-1]])
        check("clean synthetic run: the job's folder is unchanged (no file written, none changed) and its temporary "
              "folder is removed", snapshot(root) == before and not os.path.exists(jj.tmp))
        check("clean synthetic run: no trial row, no GATE R file, the 'NOTHING WRITTEN' line printed",
              "TRIAL ROW" not in txt and "GATE R file kept" not in txt and "NOTHING WRITTEN" in txt)
        # a planted difference in each figure (pure comparison) and in one figure through the whole job
        def perturb(v):
            return (v[:-1] + str((int(v[-1]) + 1) % 10)) if v[-1].isdigit() else v + "x"
        allbad = []
        for k in ref:
            bad_ref = dict(ref)
            bad_ref[k] = perturb(ref[k])
            rows = J.compare(fig | {kk: ref[kk] for kk in ref if kk[0] == "input"}, bad_ref)
            agrees, t = J.verdict(rows, True, meth)
            if agrees or J.key_txt(k) not in t:
                allbad.append(k)
        check("a planted difference in each of the %d figures (last digit) -> DOES NOT AGREE naming the figure" %
              len(ref), not allbad, allbad[:3])
        for k in (("i5", J.R2L, 3), ("ii", J.INC, "1990-2010"), ("ret", "lb95"), ("input", "record digest")):
            bad_ref = dict(ref)
            if k[0] == "i5":
                parts = ref[k].split(" ")
                bad_ref[k] = "zz_mkt %s %s" % (parts[1], parts[2])
            elif k[0] == "ii":
                bad_ref[k] = re.sub(r"\((\d+) of", lambda m: "(%d of" % (int(m.group(1)) + 1), ref[k])
            else:
                bad_ref[k] = perturb(ref[k])
            lines = []
            jj = new(root, md, lines, ref=bad_ref, csv_path=csvp)
            jj.csv_sha = sha(csvp)
            res = jj.run()
            check("whole job with a planted difference in %s (%s) -> DIFFERS on that line, last line DOES NOT AGREE" % (
                J.key_txt(k), "market" if k[0] == "i5" else ("count" if k[0] == "ii" else "last digit")),
                res is False and lines[-1].startswith("DOES NOT AGREE") and J.key_txt(k) in lines[-1] and
                sum(1 for x in lines if x.rstrip().endswith("DIFFERS")) == 1)
        # csv: 2e-10 off, 5e-11 off, a month missing, not the pinned file
        vals = J.csv_values(open(csvp).read())
        for lab, edit, want in (("2e-10 off in one month", lambda d: d.__setitem__("2015-06", d["2015-06"] + 2e-10),
                                 False),
                                ("5e-11 off in one month", lambda d: d.__setitem__("2015-06", d["2015-06"] + 5e-11),
                                 True),
                                ("one month missing", lambda d: d.pop("2015-06"), False)):
            d = dict(vals)
            edit(d)
            p2 = os.path.join(tmp, "ref2.csv")
            with open(p2, "w", encoding="utf-8", newline="\n") as f:
                f.write("month,net\n" + "".join("%s,%.12f\n" % (k, v) for k, v in d.items()))
            lines = []
            jj = new(root, md, lines, ref=ref, csv_path=p2)
            jj.csv_sha = sha(p2)
            res = jj.run()
            check("whole job, reference csv with %s -> %s" % (lab, "AGREES" if want else "DOES NOT AGREE (GATE R)"),
                  (res is True and lines[-1] == "AGREES") if want else
                  (res is False and "GATE R csv" in lines[-1]), lines[-1][:200])
        lines = []
        jj = new(root, md, lines, ref=ref, csv_path=csvp)          # csv_sha left at the committed file's sha256
        res = jj.run()
        check("whole job, a csv whose sha256 is not the committed file's -> DOES NOT AGREE (even if the values agree)",
              res is False and any("DIFFERS (not the committed file)" in x for x in lines))
        # a failed method check (a capture record without the after-cap positions)
        rd2 = {lab: dict(rd[lab], rec={}) for lab in rd}
        f2, m2, _i2 = J.mine_figures(rd2, cfgs, ST, CF)
        rows = J.compare(f2 | {kk: ref[kk] for kk in ref if kk[0] == "input"}, ref)
        agrees, t = J.verdict(rows, True, m2)
        check("a method check that cannot be made -> DOES NOT AGREE (method), the figures themselves still PASS",
              not agrees and "METHOD" in t and all(r[3] for r in rows))
        # pins refuse: nothing run
        for lab, setup, want in (
                ("a planted RISK2 hash", lambda x: setattr(x, "risk2_hash", "0000000000"), "this job refuses to run"),
                ("a planted incumbent hash", lambda x: setattr(x, "inc_hash", "0000000000"), "not the registered engine"),
        ):
            lines = []
            jj = new(root, md, lines, ref=ref, csv_path=csvp)
            jj.csv_sha = sha(csvp)
            setup(jj)
            res = jj.run()
            check("refuses with %s: STOP before any book is run, last line DOES NOT AGREE" % lab,
                  res is None and not jj.ran and any(want in x for x in lines) and lines[-1].startswith("DOES NOT AGREE"),
                  [x for x in lines if x.startswith("STOP")])
        rbad = os.path.join(tmp, "store_differs")
        mdb = S.make_local(J, rbad, store, conv)
        with open(os.path.join(rbad, "work", "free", "raw", "A.csv"), "wb") as fh:
            fh.write(b"a,9\n")
        lines = []
        jj = new(rbad, mdb, lines, ref=ref, csv_path=csvp)
        res = jj.run()
        check("refuses with a store file that differs: STOP at the input check, nothing built or run",
              res is None and not jj.ran and any("INPUT CHECK (f)" in x for x in lines) and
              any(x.startswith("STOP: input check") for x in lines))
        rfz = os.path.join(tmp, "freeze_other")
        mdf = S.make_local(J, rfz, store, conv)
        with open(os.path.join(rfz, "lib", J.FREEZE_NAME), "a", encoding="utf-8") as fh:
            fh.write(" ")
        lines = []
        jj = new(rfz, mdf, lines, ref=ref, csv_path=csvp)
        res = jj.run()
        check("refuses with another freeze record: STOP, nothing run", res is None and not jj.ran and
              any("the freeze record is not the registered one" in x for x in lines))
        saved = dict(J.PAYLOAD_SHA)
        try:
            J.PAYLOAD_SHA["tools/gm_risk/run.py"] = "0" * 64
            lines = []
            jj = new(root, md, lines, ref=ref, csv_path=csvp)
            res = jj.run()
            check("refuses with a damaged payload (run.py's sha256 not the registered one): STOP, nothing run",
                  res is None and not jj.ran and any("the job file is damaged" in x for x in lines))
        finally:
            J.PAYLOAD_SHA.clear()
            J.PAYLOAD_SHA.update(saved)
        cf_bad = copy.deepcopy(cfgs)
        cf_bad[J.R2L]["cost_ceiling"] = {"max": 0.1, "avg_months": 12, "min_months": 6}
        lines = []
        jj = new(root, md, lines, cfgs=cf_bad, ref=ref, csv_path=csvp)
        with contextlib.redirect_stdout(io.StringIO()):
            res = jj.run()
        check("refuses when the config about to run holds a cost_ceiling key: STOP before any book is run",
              res is None and not jj.ran and lines[-1].startswith("DOES NOT AGREE"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    check("(5) synthetic job checks time %.0fs" % (time.time() - t0), True)


def run(check):
    J = load_job()
    part_payload(check, J)
    part_report(check, J)
    part_static(check)
    part_materialize(check)
    part_pure(check, J)
    part_synth(check, J)


if __name__ == "__main__":
    if "--write-payload" in sys.argv:
        write_payload()
        sys.exit(0)
    res = {"pass": 0, "fail": 0}

    def check(name, cond, detail=""):
        ok = bool(cond)
        res["pass" if ok else "fail"] += 1
        print("%s | %s%s" % ("PASS" if ok else "FAIL", name, "" if ok or detail == "" else " | " + str(detail)[:300]),
              flush=True)

    t0 = time.time()
    run(check)
    print("GM RISK2 RECHECK SMOKE %s | %d passed, %d failed | invented data | %.0fs" % (
        "OK" if res["fail"] == 0 else "FAILED", res["pass"], res["fail"], time.time() - t0))
    sys.exit(0 if res["fail"] == 0 else 1)
