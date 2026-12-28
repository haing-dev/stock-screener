"""The precondition of the few checks that need the FROZEN INPUT STORE, and how such a check is reported when the store
is absent (docs/research/global_macro/risk2_live/BUILD_RISK2_LIVE.md, part E).

The frozen input store = the 239 files of the frozen record whose names and sha256 are listed in
tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt (manifest sha256 ce51b176...6b0f76; the files tools/bbgq/engine_ref.json
names as "inputs"), under cache/macro/raw. The full store lives on the user's PC only (local\\work\\free); it holds a
LICENSED MSCI file (research/msci_manual_gross_local.csv) that never comes to the cloud. The cache the cloud can restore
(branch macro-data at 264d0a2) differs from it in 67 Yahoo monthly files and lacks research/RBI_CALLMONEY_M.csv and the
licensed file, so on that cache a check that asserts what only the frozen store gives cannot be judged.

A check whose precondition is absent is NOT a pass and NOT a failure: it prints one loud line
    NOT RUN (needs the frozen input store): <check> (<why>)
and is counted in NOT_RUN; tests/run_tests.py prints the count in its last line. With the precondition present, the
check asserts exactly what it asserted before. Nothing here fetches data.
"""
import hashlib
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache", "macro", "raw")
MANIFEST = os.path.join(ROOT, "tools", "gm_risk", "INPUT_MANIFEST_2026-12-10.txt")
MANIFEST_SHA = "ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76"
PREFIX = "NOT RUN (needs the frozen input store): "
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
            p, s = ln.split()
            out.append((p, s))
    return out


def status(raw=CACHE):
    """-> dict: ok (every one of the 239 files present with its manifest sha256), exact, differ, missing, total, and
    the first names that differ or are missing (names only: no content is read beyond the hash)."""
    exact, differ, missing = 0, [], []
    rows = manifest()
    for p, s in rows:
        f = os.path.join(raw, *p.split("/"))
        if not os.path.exists(f):
            missing.append(p)
            continue
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for blk in iter(lambda: fh.read(1 << 20), b""):
                h.update(blk)
        if h.hexdigest() == s:
            exact += 1
        else:
            differ.append(p)
    return {"ok": exact == len(rows), "exact": exact, "differ": len(differ), "missing": len(missing),
            "total": len(rows), "differ_names": differ[:3], "missing_names": missing[:3]}


def why(st):
    """One short reason from status()."""
    if st["ok"]:
        return ""
    parts = ["%d of %d files equal to the manifest" % (st["exact"], st["total"])]
    if st["differ"]:
        parts.append("%d differ (e.g. %s)" % (st["differ"], ", ".join(st["differ_names"])))
    if st["missing"]:
        parts.append("%d missing (e.g. %s)" % (st["missing"], ", ".join(st["missing_names"])))
    return "; ".join(parts)


def files_present(names, raw=CACHE):
    """-> list of the names (relative to the raw folder) that are NOT present."""
    return [n for n in names if not os.path.exists(os.path.join(raw, *n.split("/")))]


def not_run(name, reason=""):
    """Prints the loud NOT RUN line and counts the check."""
    print("  " + PREFIX + name + (" (%s)" % reason if reason else ""))
    NOT_RUN.append(name)


def summary_suffix():
    """' (N checks not run: need the frozen input store)' or ''."""
    n = len(NOT_RUN)
    return (" (%d check%s not run: need the frozen input store)" % (n, "" if n == 1 else "s")) if n else ""
