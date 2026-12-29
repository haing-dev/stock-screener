"""Smoke test of the PC job tools/bbgq/jobs/gm_frozen_checks_v1.py (referee REFEREE_RISK2_LIVE.md M3) on INVENTED
stores (PC layout work\\free\\raw, research, gm_free_inputs.zip) with the job's real payload, unpacking, staging and
input check, and injected check runners (the real checks need the real store, which only the PC holds).

Outcomes: PASS (store CORRECT with the expected counts, every required check passed); FAIL (a check failed, a required
check missing, a NOT RUN); REFUSED (store WRONG: one file changed; store ABSENT: no zip); STOP (a damaged job file).
Also: the payload is the tree's (builder --check); the job writes nothing outside its temporary folder and removes it;
no byte of an input file's content appears in its output.
python3 tests/gm_frozen_checks_smoke.py      (also run from tests/run_tests.py)
"""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOB = os.path.join(ROOT, "tools", "bbgq", "jobs", "gm_frozen_checks_v1.py")
SENTINEL = "LICENSEDVALUE-4711"


def load_job():
    spec = importlib.util.spec_from_file_location("gm_frozen_checks_v1_job", JOB)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def pc_store(d, n_exact=5, n_conv=17):
    """work\\free in the PC layout. -> (free, rows, digest)."""
    free = os.path.join(d, "work", "free")
    os.makedirs(os.path.join(free, "raw"))
    os.makedirs(os.path.join(free, "research"))
    rows, zm = [], {"files": {}, "converted": []}
    for i in range(n_exact):
        rel = ("research/E%d.csv" if i % 2 else "E%d.csv") % i
        b = ("%s exact %d\n" % (SENTINEL, i)).encode()
        disk = os.path.join(free, "raw", rel) if not rel.startswith("research/") else os.path.join(free, rel)
        open(disk, "wb").write(b)
        h = hashlib.sha256(b).hexdigest()
        rows.append((rel, h))
        zm["files"][rel if rel.startswith("research/") else "raw/" + rel] = {"original_sha256": h, "sha256": h}
    for i in range(n_conv):
        rel = "research/X%d.xls" % i
        orig, shipped = ("xls %d\n" % i).encode(), ("%s xlsx %d\n" % (SENTINEL, i)).encode()
        open(os.path.join(free, rel), "wb").write(shipped)
        rows.append((rel, hashlib.sha256(orig).hexdigest()))
        zm["files"][rel] = {"original_sha256": hashlib.sha256(orig).hexdigest(),
                            "sha256": hashlib.sha256(shipped).hexdigest(), "converted": True}
        zm["converted"].append(rel)
    with zipfile.ZipFile(os.path.join(free, "gm_free_inputs.zip"), "w") as z:
        z.writestr("inputs_manifest.json", json.dumps(zm))
    h = hashlib.sha256()
    for rel in sorted(zm["files"]):
        h.update(("%s\0%s\n" % (rel, zm["files"][rel]["original_sha256"])).encode())
    return free, rows, h.hexdigest()


def tree(d):
    out = []
    for dp, dn, fl in os.walk(d):
        dn.sort()
        for f in sorted(fl):
            p = os.path.join(dp, f)
            out.append((os.path.relpath(p, d), hashlib.sha256(open(p, "rb").read()).hexdigest()))
    return out


def run(check):
    J = load_job()
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "bbgq", "build_frozen_checks_job.py"), "--check"],
                       capture_output=True, text=True)
    check("job: the PAYLOAD block is the tree's files (builder --check PASS); the job carries tests/frozen_store.py, "
          "gm_store_smoke.py, gm_sources_smoke.py, tools/gm_live/record.py and gm/panel.py",
          r.returncode == 0 and all(k in J.PAYLOAD_SHA for k in ("tests/frozen_store.py", "tests/gm_store_smoke.py",
                                                                 "tests/gm_sources_smoke.py", "tools/gm_live/record.py",
                                                                 "gm/panel.py", "tools/__init__.py")), r.stdout[-200:])
    names = [n for _l, n in J.REQUIRED]
    full6 = J.T6_REAL + " (Germany 31 Dec / 4 Jan, Canada 30 Sep, the Fed's closed 31 Dec 2021); held without any later"

    def runner(results, not_run=()):
        return lambda root: (list(results), list(not_run), None)
    good = [("T1 seed round trip", True), (names[0], True), ("T10 reproduction", True), (full6, True), (names[1], True)]

    def go(free, rows, dig, rn, payload_sha=None, expect=(5, 17)):
        out = []

        def patch(FS):
            FS.manifest = lambda: list(rows)
            FS.FREEZE_DIGEST = dig
        local = os.path.dirname(os.path.dirname(free))
        before = tree(local)
        w = J.job_main(local, free, out=out.append, runner=rn, fs_patch=patch, expect=expect,
                       payload_sha=payload_sha)
        return w, out, before == tree(local)
    d = tempfile.mkdtemp(prefix="fcj_")
    free, rows, dig = pc_store(d)
    w, out, same = go(free, rows, dig, runner(good))
    txt = "\n".join(out)
    check("job PASS: invented store CORRECT (5 exact + 17 converted by record), every job file PASS, all required "
          "checks passed -> one verdict line VERDICT PASS",
          w == "PASS" and sum(1 for x in out if x.startswith("VERDICT")) == 1 and "VERDICT PASS" in txt and
          "INPUT CHECK frozen store CORRECT | exact 5, converted by record 17, differ 0, missing 0" in txt and
          all(x.endswith("| PASS") for x in out if x.startswith("JOB FILE")), [x for x in out if "VERDICT" in x])
    check("job: nothing written outside its temporary folder (the store folder unchanged byte for byte), the temporary "
          "folder removed, no byte of an input file's content in the output",
          same and "temporary folder removed: True" in txt and SENTINEL not in txt)
    for lab, res, nr in (("a required check failed", [(n, ok if n != names[1] else False) for n, ok in good], ()),
                         ("T6's real-file half missing (only the invented-dates half ran)",
                          [x for x in good if not x[0].startswith("T6")] +
                          [("T6 local holidays, invented dates: complete once", True)], ()),
                         ("a NOT RUN", good, ("T9 map",)),
                         ("an extra check failed", good + [("T10 the frozen files", False)], ())):
        w, out, _s = go(free, rows, dig, runner(res, nr))
        check("job FAIL: %s -> VERDICT FAIL" % lab, w == "FAIL" and "VERDICT FAIL" in "\n".join(out))
    d2 = tempfile.mkdtemp(prefix="fcj_")
    free2, rows2, dig2 = pc_store(d2)
    open(os.path.join(free2, "raw", "E0.csv"), "wb").write(b"changed\n")
    called = []
    w, out, _s = go(free2, rows2, dig2, lambda root: called.append(1) or (good, [], None))
    check("job REFUSED: one file changed (store WRONG) -> VERDICT REFUSED, no check run", w == "REFUSED" and
          not called and "INPUT CHECK frozen store WRONG" in "\n".join(out))
    os.remove(os.path.join(free2, "gm_free_inputs.zip"))
    w, out, _s = go(free2, rows2, dig2, lambda root: called.append(1) or (good, [], None))
    check("job REFUSED: no zip (store ABSENT) -> VERDICT REFUSED, no check run", w == "REFUSED" and not called and
          "frozen store ABSENT" in "\n".join(out))
    w, out, _s = go(free, rows, dig, runner(good), expect=(222, 17))
    check("job REFUSED: counts other than the expected 222 / 17", w == "REFUSED")
    bad = dict(J.PAYLOAD_SHA, **{"tests/frozen_store.py": "0" * 64})
    w, out, _s = go(free, rows, dig, runner(good), payload_sha=bad)
    check("job STOP: a damaged job file -> VERDICT STOP, nothing staged or run", w == "STOP" and
          not any(x.startswith("STAGED") for x in out))
    src = open(JOB, encoding="utf-8").read()
    head = src[:src.index("# ==== PAYLOAD")]
    check("job: reads local\\work\\free (BBG_WORK overrides), puts only pylib on the path (never local\\lib), never names "
          "build_engine or work2 in code", 'os.path.join(local, "pylib")' in head and 'join(local, "lib")' not in head and
          "build_engine(" not in head and '"work2"' not in head)


def run_store_bound(check):
    """The store-bound checks themselves (checker plants N5-N8): T6's real-file half runs (and passes) whenever its two
    files are present, here invented ones (business days, the Fed without 31 Dec 2021); T2 and T9 assert behind the
    three-state gate with their conditions unchanged (text pins: a plant that always reports NOT RUN or that turns a
    failure into NOT RUN changes them)."""
    import contextlib
    import io
    for p in (ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tools", "bbgq"),
              os.path.join(ROOT, "tools", "bbgq", "lib")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import pandas as pd
    import frozen_store as FS
    import gm_sources_smoke as S
    d = tempfile.mkdtemp(prefix="t6_")
    raw = os.path.join(d, "raw")
    os.makedirs(os.path.join(raw, "research"))
    days = pd.bdate_range("2021-06-01", "2022-03-31")
    days = days[~days.isin(pd.to_datetime(["2021-07-05", "2021-12-24", "2022-01-17"]))]
    pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "value": 100.0}).to_csv(
        os.path.join(raw, "research", "D__GSPC.csv"), index=False)
    eu = days[days != pd.Timestamp("2021-12-31")]
    pd.DataFrame({"date": eu.strftime("%Y-%m-%d"), "value": 1.1}).to_csv(
        os.path.join(raw, "research", "DEXUSEU.csv"), index=False)
    keep = S.CACHE
    res, n0 = [], len(FS.NOT_RUN)
    try:
        S.CACHE = raw
        with contextlib.redirect_stdout(io.StringIO()):
            S.t6(lambda n, c, dt="": res.append((n, bool(c))))
        S.CACHE = os.path.join(d, "none")
        res2 = []
        with contextlib.redirect_stdout(io.StringIO()):
            S.t6(lambda n, c, dt="": res2.append((n, bool(c))))
    finally:
        S.CACHE = keep
    nr2 = FS.NOT_RUN[n0:]
    check("T6: with its two files present (invented) the real-file half runs and passes, nothing NOT RUN; without them "
          "the invented-dates half passes and the real-file half is NOT RUN",
          len(res) == 1 and res[0][1] and res[0][0].startswith("T6 local holidays: complete once") and
          len(nr2) == 1 and nr2[0].startswith("T6 local holidays on the real files") and
          len(res2) == 1 and res2[0][1] and "invented dates" in res2[0][0], (res, res2, nr2))
    gs = open(os.path.join(ROOT, "tests", "gm_store_smoke.py"), encoding="utf-8").read()
    ss = open(os.path.join(ROOT, "tests", "gm_sources_smoke.py"), encoding="utf-8").read()
    t2 = ('    fs = FS.status(CACHE)                                       # ABSENT -> NOT RUN, WRONG -> FAIL, CORRECT -> '
          'assert\n    if FS.gate(check, T2_NAME, fs):\n        check(T2_NAME, g["ok"] and mx < 0.00005 and all(v["over"] '
          '== 0 for v in g["pos"]["fields"].values()),')
    t9 = '    if not FS.gate(check, T9_NAME, FS.status(CACHE)):'
    check("T2 / T9: asserted behind the three-state gate, T2's condition as before (largest difference below 0.00005, "
          "no cell over), T9 returns only when the gate says so; one gate call each in the judged path",
          t2 in gs and gs.count("FS.gate(check, T2_NAME") == 2 and t9 in ss and ss.count("FS.gate(check, T9_NAME") == 2
          and "FS.not_run(" not in gs and ss.count("FS.not_run(") == 1)


if __name__ == "__main__":
    fails, n = [], [0]

    def _check(name, cond, detail=""):
        n[0] += 1
        print(("  ok   " if cond else "  FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
        if not cond:
            fails.append(name)
    run(_check)
    run_store_bound(_check)
    print("GM FROZEN CHECKS SMOKE OK | %d checks" % n[0] if not fails else "GM FROZEN CHECKS SMOKE FAILED: %d" % len(fails))
    sys.exit(1 if fails else 0)
