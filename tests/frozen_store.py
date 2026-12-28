"""The precondition of the few checks that need the FROZEN INPUT STORE (gm_store_smoke T2, gm_sources_smoke T9, the
real-file half of gm_sources_smoke T6), and how they are reported (risk2 live build, part E; referee
REFEREE_RISK2_LIVE.md Q1, M1 and M2).

The frozen input store = the 239 files of the frozen record listed in tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt
(manifest sha256 ce51b176...6b0f76), as gm/CHANGES.md entry "risk version gm-3.1.0-risk2", ADDENDUM 2026-12-21 item 1
(a)-(f) defines it for the PC store: the zip gm_free_inputs.zip with a readable inputs_manifest.json whose original
digest equals the freeze record's free_inputs_original_digest (378d65b0...4414), the zip's file set and original sha256
equal to the manifest's, and each of the 239 files on disk either EXACT (its sha256 = the manifest's) or CONVERTED BY
RECORD (name ends in .xls, listed in the zip's "converted", the zip's entry carries "converted", sha256 on disk = the
zip's recorded "sha256"); expected 222 / 17 on the PC.

Layout read here: RAW = <root>/cache/macro/raw (the manifest's paths under it, research/ inside it), the zip at
<root>/cache/macro/gm_free_inputs.zip (the cloud equivalent of local\\work\\free\\gm_free_inputs.zip; the PC job
tools/bbgq/jobs/gm_frozen_checks_v1.py lays the PC store out this way in its own temporary folder).

Three states (status()["state"]):
  ABSENT   no zip, no readable inputs_manifest.json, or any of the 239 files missing      -> NOT RUN (counted, named)
  CORRECT  zip found, digest and file list as registered, every file exact or converted     -> the check runs, assertion
                                                                                               unchanged
  WRONG    zip found but its digest or file list is not the registered one, or a file differs otherwise
                                                                                            -> FAIL (never NOT RUN)
A check whose precondition is ABSENT prints one loud line "NOT RUN (needs the frozen input store): <check> (<why>)" and
is counted in NOT_RUN; tests/run_tests.py names them and counts them in its last line (final_line()). Nothing here
fetches or prints data: only names, counts and sha256 of the zip's manifest.
"""
import hashlib
import json
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache", "macro", "raw")
MANIFEST = os.path.join(ROOT, "tools", "gm_risk", "INPUT_MANIFEST_2026-12-10.txt")
MANIFEST_SHA = "ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76"
FREEZE_DIGEST = "378d65b09c23d2342b4020071da030dc633dc936ffd520525a5b41283a204414"   # FREEZE free_inputs_original_digest
ZIP_NAME = "gm_free_inputs.zip"
PREFIX = "NOT RUN (needs the frozen input store): "
ABSENT, CORRECT, WRONG = "absent", "correct", "wrong"
NOT_RUN = []          # names of the checks reported NOT RUN in this process (run_tests.py counts them)


def manifest():
    """-> [(path relative to the raw folder, sha256)] of the 239 lines; ValueError if the manifest file is not the
    registered one."""
    b = open(MANIFEST, "rb").read()
    if hashlib.sha256(b).hexdigest() != MANIFEST_SHA:
        raise ValueError("tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt is not the registered manifest")
    out = []
    for ln in b.decode("utf-8").splitlines():
        if ln.strip():
            p, s = ln.rsplit(" ", 1)
            out.append((p, s))
    return out


def zrel(p):
    """Manifest path -> the zip's relative path (raw/ prefix as engine_ref.json maps it; = tools/gm_risk/inputs2.zrel)."""
    return p if p.startswith("research/") else "raw/" + p


def original_digest(zm):
    """= gm_engine.original_digest / tools/gm_risk/inputs2.original_digest."""
    h = hashlib.sha256()
    for rel in sorted(zm["files"]):
        h.update(("%s\0%s\n" % (rel, zm["files"][rel]["original_sha256"])).encode())
    return h.hexdigest()


def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def zip_path_for(raw):
    return os.path.join(os.path.dirname(os.path.abspath(raw)), ZIP_NAME)


def status(raw=CACHE, zip_path=None, freeze_digest=None):
    """-> dict: state (ABSENT / CORRECT / WRONG), ok (= CORRECT), exact, converted, differ, missing, total, the first
    names that differ or are missing, zip (found / not found / unreadable), digest_ok, set_ok, and a short 'why'."""
    rows = manifest()
    freeze_digest = FREEZE_DIGEST if freeze_digest is None else freeze_digest
    zp = zip_path or zip_path_for(raw)
    out = {"state": ABSENT, "ok": False, "exact": 0, "converted": 0, "differ": 0, "missing": 0, "total": len(rows),
           "differ_names": [], "missing_names": [], "zip": "not found", "digest_ok": None, "set_ok": None}
    zm = None
    if os.path.exists(zp):
        try:
            with zipfile.ZipFile(zp) as z:
                zm = json.loads(z.read("inputs_manifest.json").decode("utf-8"))
            if not isinstance(zm.get("files"), dict):
                raise ValueError("no files")
            out["zip"] = "found"
        except Exception:  # noqa: BLE001
            zm, out["zip"] = None, "unreadable"
    zf = zm["files"] if zm else {}
    conv = set(zm.get("converted", [])) if zm else set()
    if zm:
        try:
            out["digest_ok"] = original_digest(zm) == freeze_digest
        except Exception:  # noqa: BLE001
            out["digest_ok"] = False
        want = {zrel(p): s for p, s in rows}
        out["set_ok"] = set(want) == set(zf) and all(zf[r].get("original_sha256") == want[r] for r in want)
    differ, missing = [], []
    for p, s in rows:
        f = os.path.join(raw, *p.split("/"))
        if not os.path.exists(f):
            missing.append(p)
            continue
        h = _sha(f)
        if h == s:
            out["exact"] += 1
            continue
        z = zf.get(zrel(p), {})
        if p.lower().endswith(".xls") and zrel(p) in conv and z.get("converted") and h == z.get("sha256"):
            out["converted"] += 1
        else:
            differ.append(p)
    out.update(differ=len(differ), missing=len(missing), differ_names=differ[:3], missing_names=missing[:3])
    if zm is None or missing:
        out["state"] = ABSENT
    elif not out["digest_ok"] or not out["set_ok"] or differ:
        out["state"] = WRONG
    else:
        out["state"] = CORRECT
    out["ok"] = out["state"] == CORRECT
    out["why"] = why(out)
    return out


def why(st):
    """One short reason from status() (names and counts only)."""
    parts = ["zip %s" % st["zip"]]
    if st.get("digest_ok") is False:
        parts.append("zip digest not the freeze record's")
    if st.get("set_ok") is False:
        parts.append("zip file list not the manifest's")
    parts.append("%d exact + %d converted by record of %d" % (st["exact"], st["converted"], st["total"]))
    if st["differ"]:
        parts.append("%d differ (e.g. %s)" % (st["differ"], ", ".join(st["differ_names"])))
    if st["missing"]:
        parts.append("%d missing (e.g. %s)" % (st["missing"], ", ".join(st["missing_names"])))
    return "; ".join(parts)


def input_line(st):
    """The input-check line of addendum item 1 (g), as the PC job prints it."""
    return "INPUT CHECK frozen store %s | exact %d, converted by record %d, differ %d, missing %d (of %d; 222 / 17 " \
           "expected) | %s" % (st["state"].upper(), st["exact"], st["converted"], st["differ"], st["missing"],
                               st["total"], st["why"])


def files_present(names, raw=CACHE):
    """-> list of the names (relative to the raw folder) that are NOT present."""
    return [n for n in names if not os.path.exists(os.path.join(raw, *n.split("/")))]


def not_run(name, reason=""):
    """Prints the loud NOT RUN line and counts the check."""
    print("  " + PREFIX + name + (" (%s)" % reason if reason else ""))
    NOT_RUN.append(name)


def gate(check, name, st):
    """The precondition of a store-bound check: CORRECT -> True (the caller asserts as before); ABSENT -> NOT RUN,
    False; WRONG -> one FAIL line through check(), False (a store that claims to be the frozen one and differs fails)."""
    if st["state"] == CORRECT:
        return True
    if st["state"] == WRONG:
        check(name + " [frozen input store present but WRONG]", False, st["why"])
        return False
    not_run(name, st["why"])
    return False


def summary_suffix(n_not_run=None):
    """' (N checks not run: need the frozen input store)' or ''."""
    n = len(NOT_RUN) if n_not_run is None else n_not_run
    return (" (%d check%s not run: need the frozen input store)" % (n, "" if n == 1 else "s")) if n else ""


def final_line(failures, not_run=None):
    """tests/run_tests.py's last line: 'ALL TESTS PASSED' only with no failure, whatever was not run; the not-run count
    is appended in both forms."""
    nr = NOT_RUN if not_run is None else not_run
    head = "ALL TESTS PASSED" if not failures else "%d FAILED: %s" % (len(failures), ", ".join(failures))
    return head + summary_suffix(len(nr))
