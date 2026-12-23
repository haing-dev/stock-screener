"""gm_risk2_gate_a_v2: build gate (a) of the risk version gm-3.1.0-risk2 on the PC (gm/CHANGES.md, entry "risk version
gm-3.1.0-risk2", item 2 (a), and its ADDENDUM 2026-12-21 item 2: "24 of 24 reference cells against engine_ref.json,
difference 0, with the wrappers installed and the keys off, under the input check of item 1. It runs no risk config.").

v2 = gm_risk2_gate_a_v1 with the corrections of CHECK_RISK2_CODE.md (commit 537b1d3): M1 an item passes only when
nothing is missing AND the largest absolute difference is exactly 0 (v1 used gm_engine.compare's tolerances 1e-8 /
1e-6); S1 lib\\gm_engine.py (whose run / fingerprint / compare give the verdict) is checked against the freeze record's
lib pin and lib\\gm\\data against engine_ref.json BEFORE the input check; M2 (preflight line) lib\\gm\\trials.csv
present with the freeze record's book / pod digest is printed (not part of gate (a); the deciding job stops on it).
gm_risk2_gate_a_v1.py stays in the repository unchanged and is NEVER queued.

In the cloud the gate can only be shown on the store restored from macro-data, which is not the registered store; the
registered store is on this PC. This job runs NO risk configuration: gm_engine.run (BASE and CANDIDATE, sealed, k = 0,
the 24-cell reference run of every gm_repro job) once unwrapped and once with tools/gm_risk/risk.py's wrappers installed
(no config holds vol_floor or cost_ceiling, so the keys are off), and prints (1) each of the 24 reference items for the
wrapped run against lib\\engine_ref.json, PASS only at difference 0, (2) whether the wrapped fingerprint equals the
unwrapped fingerprint item by item. It prints PASS / FAIL, counts and differences only (no Sharpe, return or position
value). Design period only (gm_engine.fingerprint slices to 2010-12).
Inputs: the check of the entry's ADDENDUM 2026-12-21 item 1 (a)-(g) (tools/gm_risk/inputs2.py, carried here) on
work\\free as it stands, BEFORE any engine run; a STOP there is item 8 (b). gm_engine.ensure_free_inputs is NOT called.
The job carries risk.py (byte-identical to the repository, sha256 checked) in its PAYLOAD; regenerate the block with
tools/gm_risk/build_risk2_job.py. Needs: lib\\gm\\ (with trials.csv), lib\\gm_engine.py, lib\\diag_a2.py,
lib\\engine_ref.json, lib\\FREEZE_2026-11-28.json, work\\free\\raw + research and work\\free\\gm_free_inputs.zip.
Writes only a temporary folder.
"""
import os
import sys

sys.dont_write_bytecode = True

import base64  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
import zlib  # noqa: E402

JOB = "gm_risk2_gate_a_v2"
RISK_PY_SHA = "5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5"
FREEZE_NAME = "FREEZE_2026-11-28.json"
FREEZE_SHA = "e0a9c597fe0b0140f5d14427861e30746807de033690d97f95a0d590ebc1396e"


# ---------------------------------------------------------------------------------------------- pure functions (tested)
def item_pass(r):
    """M1: a reference item passes only with nothing missing and a largest absolute difference of exactly 0
    (ADDENDUM 2026-12-21 item 2: 'difference 0'); gm_engine.compare's own tolerance flag r['pass'] is NOT used."""
    try:
        return int(r["missing"]) == 0 and float(r["maxdiff"]) == 0.0
    except (KeyError, TypeError, ValueError):
        return False


def gate_verdict(rows, rows0):
    """-> (ok, npass, nsame): ok when all 24 reference items pass at difference 0 and the wrapped fingerprint equals
    the unwrapped one in every item."""
    npass = sum(1 for r in rows if item_pass(r))
    nsame = sum(1 for r in rows0 if item_pass(r))
    ok = npass == len(rows) == 24 and nsame == len(rows0) == 24
    return ok, npass, nsame


def trial_preflight(gm_dir, freeze, digest_fn):
    """M2 preflight: lib\\gm\\trials.csv exists and its book / pod digest = the freeze record's. -> (ok, line)."""
    p = os.path.join(gm_dir, "trials.csv")
    want = (freeze["trial_log"]["digest"], freeze["trial_log"]["book_pod_rows"])
    if not os.path.exists(p):
        return False, "TRIAL LOG PREFLIGHT %s not found | FAIL" % p
    try:
        got = tuple(digest_fn(p)[:2])
    except Exception as e:  # noqa: BLE001
        return False, "TRIAL LOG PREFLIGHT %s not readable (%s) | FAIL" % (p, type(e).__name__)
    ok = got == want
    return ok, "TRIAL LOG PREFLIGHT %s book / pod digest %s (%d rows) | freeze %s (%d rows) | %s" % (
        p, got[0][:16], got[1], want[0][:16], want[1], "PASS" if ok else "FAIL")


def main():
    t0 = time.time()
    local = os.getcwd()
    sys.path[:0] = [os.path.join(local, "lib"), os.path.join(local, "pylib")]
    free = os.path.join(os.environ.get("BBG_WORK", os.path.join(local, "work")), "free")
    print("=== %s === entry 'risk version gm-3.1.0-risk2' item 2 (a), ADDENDUM 2026-12-21 item 2; running count 13" %
          JOB)
    tmp = tempfile.mkdtemp(prefix="gm_risk2_a_")
    try:
        root = os.path.join(tmp, "pkg")
        for rel in sorted(PAYLOAD):
            b = zlib.decompress(base64.b64decode("".join(PAYLOAD[rel])))
            p = os.path.join(root, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(b)
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            print("JOB FILE %s | sha256 %s | %s" % (rel, h, "PASS" if h == PAYLOAD_SHA[rel] else "FAIL"))
            if h != PAYLOAD_SHA[rel]:
                print("STOP: job file damaged")
                return 0
        if PAYLOAD_SHA["tools/gm_risk/risk.py"] != RISK_PY_SHA:
            print("STOP: the job does not carry the registered risk.py")
            return 0
        sys.path.insert(0, root)
        import gm_engine as GE
        from tools.gm_risk import risk as RK
        h = hashlib.sha256(open(RK.__file__, "rb").read()).hexdigest()
        print("IMPORTED tools/gm_risk/risk.py %s | sha256 %s | registered %s | %s" % (
            RK.VERSION, h, RISK_PY_SHA, "PASS" if h == RISK_PY_SHA else "FAIL"))
        if h != RISK_PY_SHA:
            print("STOP: imported risk.py is not the registered one")
            return 0
        print("gm_engine %s | %s" % (GE.VERSION, ", ".join("%s %s" % kv for kv in GE.lib_versions().items())))
        ref = json.load(open(os.path.join(local, "lib", "engine_ref.json"), encoding="utf-8"))
        import gm
        gm_dir = os.path.dirname(os.path.abspath(gm.__file__))
        here = GE.gm_code_hashes(gm_dir)
        bad = sorted(k for k in set(here) | set(ref["code"]["gm_files_sha256"])
                     if here.get(k) != ref["code"]["gm_files_sha256"].get(k))
        print("%s gm code vs engine_ref.json | %d files | differing: %s" % ("PASS" if not bad else "FAIL", len(here),
                                                                           ", ".join(bad) or "none"))
        if bad:
            print("STOP: the gm code on the PC is not the registered engine")
            return 0
        cfg = GE.config_hashes()
        print("config hashes %s | keys off: %s" % (", ".join("%s %s" % kv for kv in cfg.items()), not any(
            RK.keys_on(getattr(GE.gm_modules()["CF"], n)) for n in GE.CONFIGS)))
        fp = os.path.join(local, "lib", FREEZE_NAME)
        fs = hashlib.sha256(open(fp, "rb").read()).hexdigest() if os.path.exists(fp) else "missing"
        print("FREEZE lib\\%s sha256 %s | registered %s | %s" % (FREEZE_NAME, fs, FREEZE_SHA,
                                                              "PASS" if fs == FREEZE_SHA else "FAIL"))
        if fs != FREEZE_SHA:
            print("STOP: the freeze record is not the registered one (nothing built)")
            return 0
        freeze = json.load(open(fp, encoding="utf-8"))
        # S1: what computes the verdict (lib\gm_engine.py) and what gm reads besides the store (lib\gm\data)
        ges = hashlib.sha256(open(GE.__file__, "rb").read()).hexdigest()
        gpin = freeze["lib_sha256_existing"].get("gm_engine.py")
        print("LIB gm_engine.py (imported from %s) sha256 %s | freeze %s | %s" % (
            os.path.dirname(GE.__file__), ges, gpin, "PASS" if ges == gpin else "FAIL"))
        gd = GE.gm_data_hashes(gm_dir)
        gref = ref["code"].get("gm_data_sha256", {})
        gbad = sorted(k for k in set(gd) | set(gref) if gd.get(k) != gref.get(k))
        print("%s gm\\data vs engine_ref.json | %d files | differing: %s" % ("PASS" if not gbad else "FAIL", len(gd),
                                                                          ", ".join(gbad) or "none"))
        if ges != gpin or gbad or not gd:
            print("STOP: lib\\gm_engine.py or lib\\gm\\data is not the registered one (nothing built)")
            return 0
        # M2 preflight line (not part of gate (a)): the deciding job stops if this is not PASS
        try:
            import diag_a2 as DG
            _tok, tline = trial_preflight(gm_dir, freeze, DG.trial_rows_digest)
        except Exception as e:  # noqa: BLE001
            tline = "TRIAL LOG PREFLIGHT not computable (%s) | FAIL" % type(e).__name__
        print(tline + " (printed for the deciding job gm_risk2_v2, which stops unless PASS; not part of gate (a))")
        fdig = freeze["data"]["free_inputs_original_digest"]
        from tools.gm_risk import inputs2 as I2
        h2 = hashlib.sha256(open(I2.__file__, "rb").read()).hexdigest()
        print("IMPORTED tools/gm_risk/inputs2.py %s | sha256 %s | %s" % (I2.VERSION, h2,
                                                                       "PASS" if h2 == PAYLOAD_SHA[
                                                                           "tools/gm_risk/inputs2.py"] else "FAIL"))
        if h2 != PAYLOAD_SHA["tools/gm_risk/inputs2.py"]:
            print("STOP: imported inputs2.py is not the job's copy")
            return 0
        try:
            res = I2.check(free, os.path.join(root, "tools", "gm_risk", "INPUT_MANIFEST_2026-12-10.txt"), fdig)
        except I2.InputStop as e:
            print("STOP: input check %s: entry item 8 (b) (ADDENDUM 2026-12-21 item 1); no engine run" % e)
            return 0
        print("INPUTS exact %d, converted by record %d | gm_free_inputs.zip sha256 %s | input record digest %s" % (
            res["exact"], res["converted"], res["zip_sha"], res["record_digest"]))
        t = time.time()
        fp0 = GE.fingerprint(GE.run(free_dir=free))
        print("unwrapped engine run %.0fs" % (time.time() - t))
        t = time.time()
        with RK.installed():
            res = GE.run(free_dir=free)
        print("wrapped engine run %.0fs | wrappers removed after it: %s" % (time.time() - t, not RK.is_installed()))
        fp1 = GE.fingerprint(res)
        rows = GE.compare(fp1, ref)
        for r in rows:
            print("%s wrapped vs engine_ref | %s | values %d | missing or extra %d | max abs diff %.1e | required: "
                  "difference 0" % ("PASS" if item_pass(r) else "FAIL", r["item"], r["n"], r["missing"], r["maxdiff"]))
        rows0 = GE.compare(fp1, fp0)
        ok, npass, nsame = gate_verdict(rows, rows0)
        print("wrapped vs unwrapped fingerprint: %d of %d items identical (max abs diff 0, nothing missing)" % (
            nsame, len(rows0)))
        print("GATE (a) %s | %d of %d reference items PASS at difference 0 with the wrappers installed and the keys off "
              "| wrapped = unwrapped in %d of %d" % ("PASS" if ok else "FAIL", npass, len(rows), nsame, len(rows0)))
    except Exception as e:  # noqa: BLE001
        tb = traceback.extract_tb(e.__traceback__)[-6:]
        print("STOP: %s at %s" % (type(e).__name__, " <- ".join("%s:%d %s" % (os.path.basename(f.filename), f.lineno,
                                                                             f.name) for f in reversed(tb))))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        print("=== END === %.0fs" % (time.time() - t0))
    return 0


# ==== PAYLOAD (generated by tools/gm_risk/build_risk2_job.py from the repository files; do not edit by hand) ====
PAYLOAD_SHA = {
    'tools/__init__.py': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    'tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt': 'ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76',
    'tools/gm_risk/__init__.py': '925bdf9bdb8d417f3051dec8945b30c3a8a9b96ffc8714e10a44d9aba8f9944c',
    'tools/gm_risk/inputs2.py': 'b8da755b14cf72370c40c80ba332da11237080a387d654c1a3c955aa53a1313b',
    'tools/gm_risk/risk.py': '5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5',
}
PAYLOAD = {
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
}
# ==== END PAYLOAD ====

if __name__ == "__main__":
    sys.exit(main())
