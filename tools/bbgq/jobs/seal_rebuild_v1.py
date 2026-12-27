"""seal_rebuild_v1: Bloomberg lock v3 and LSEG lock v6 built BESIDE lock v2 / v5 with the new set-aside lists, and the
rebuild gates G1-G11 (gm/CHANGES.md first entry "data: seal gap closed: Korea bond futures, London cocoa, rouble and
EM-yield codes added to the set-aside lists; ...", items 3, 5, 6; referee's ruling docs/research/b3/
REFEREE_SEAL_KOREA_RUB_EM.md sections 4, 6, 8 M1 / M3; build note docs/research/b3/BUILD_SEAL.md).

What it does, in this order (fail closed: any doubt -> that store is not built or its gates FAIL):
1. Refuses to start (nothing written) unless lib\\bbgdata.py and lib\\lsegdata.py have the registered sha256, the list
   copies in lib\\ are the OLD lists (lock v2 / v5), the new lists built from them (old bytes + the registered added
   lines of the ruling's section 4) have the registered NEW sha256, and local\\work2 does not exist yet.
2. Per store, refuses that store unless the old store in local\\work (work\\bbg = lock v2, work\\lseg = lock v5) has
   its LOCK = the registered old lock id and lock_id_of(its manifest) = that id.
3. Writes local\\work2\\config: the two NEW lists, and the four other LSEG lists copied byte-identical from lib\\.
4. bbgdata.build(BBG_DIR, work2, live_csv=lib\\live_sources.csv, untouched_csv=work2\\config\\untouched_markets.csv)
   and lsegdata.build(<the v5 folders>, work2, cfg_dir=work2\\config): the readers' own, unchanged build.
5. Gates per store, each printed PASS / FAIL (item 6 of the entry): G1 reader, G2 workbooks, G3 seal date, G4 config,
   G5 tables, G6 catalog rows and keys, G7 flags, G8 counts, G9 warnings, G10 lock substitution, G11 (LSEG) lock.json
   series and tables = LOCK_LSEG_v5.json, and for both stores sealed_access.log unchanged (absent in work2); plus RO
   (stricter than the entry): every file of the old store has the same size and modification time after the run and
   its metadata files the same sha256. A store's lock is registrable only when all its lines PASS.

What it never does: opens no table (*.pkl) of either store (an open() guard refuses any table read, any write under
local\\work and any table read under work2 while the job runs; the readers' build WRITES the new tables), runs no check
code, creates no Panel, prints no catalog text beyond the keys and status words of changed rows (a differing non-flag
column is named, its content is not printed), never prints a price, return, level or statistic. Writes only under
local\\work2. Error messages are never printed (type name and code location only).

Runner (tools/bbgq/README.md): cwd = Documents\\WRDS results\\local; BBG_DIR = the Bloomberg workbook folder ('pulled
results', as for lock v2), BBG_WORK = local\\work; LSEG folders = lsegdata.default_dirs() (env LSEG_DIRS, else the two
folders lseg_build_v5 printed), as for lock v5. Report = what it prints (local\\results\\<job>.txt).
Needs in lib\\: bbgdata.py, lsegdata.py, live_sources.csv, untouched_markets.csv (old), lseg_untouched.csv (old),
lseg_live_sources.csv, lseg_exclusions.csv, lseg_engine_map.csv, lseg_roots.csv; pandas / numpy / openpyxl in pylib
(the readers import them; this file itself is stdlib only)."""
import os
import sys

sys.dont_write_bytecode = True          # importing the readers writes no __pycache__ into lib\
sys.path[:0] = [os.path.join(os.getcwd(), "lib"), os.path.join(os.getcwd(), "pylib")]

import builtins  # noqa: E402
import copy  # noqa: E402
import csv  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402

VERSION = "seal_rebuild-1.0.0"

# ------------------------------------------------------------------------------------------- registered pins (entry)
READER_SHA = {"bbgdata.py": "0b26bb21b50671dca7c2153d3d66a2a09f7f33eeaa7c96ca536b69bbca8e6351",    # bbgdata-1.2.0
              "lsegdata.py": "0d1b500ddb2e931ab4069ac8fd6fed0c16778da85b2665d3fcafadfae16198de"}   # lsegdata-1.0.0
OLD_LIST_SHA = {"untouched_markets.csv": "95bce64e4313716abc0297796272db77b4a5ed505c0f90a0f2e553ae92395454",
                "lseg_untouched.csv": "17ec5fb38c2cc3b3f337adac2478d04c100fb949bcbcfe159fd53f26ef705185"}
NEW_LIST_SHA = {"untouched_markets.csv": "c2b9d0a08a6a13511b68371c8629c3ccb9f6d812b0fb07624754da94d1886cdb",
                "lseg_untouched.csv": "57c828a621b65e558a3fbb126f34405f348ae93db1706b73c1ee24b8ed1e039b"}
_QC_REASON = ("alternative commodity not in the book (gm ALT_COMMOD cocoa): London cocoa futures contract (related "
              "instrument)")
_KR_REASON = ("emerging-market government bond yield not traded by the book (Korea): bond futures (related "
              "instrument)")
# the ruling's section 4, part A and part B (the user's "ok" of 2026-12-22 to the part B question), appended in order
ADDED_LINES = {
    "untouched_markets.csv":
        "3,RatesFutExtra,KE1 Comdty,Korea 3y 1st ?,%s\n" % _KR_REASON +
        "3,RatesFutExtra,KAA1 Comdty,Korea 10y 1st ?,%s\n" % _KR_REASON +
        "5,ComFront,QC1 Comdty,London cocoa ? 1st,%s\n" % _QC_REASON +
        "".join("5,ComCurve,QC%d Comdty,London cocoa ? %d,%s\n" % (n, n, _QC_REASON) for n in range(2, 13)),
    "lseg_untouched.csv":
        "^(KTB|10TB|LKTB)C\\d+$,emerging-market government bond not traded by the book (Korea): bond futures (related "
        "instrument)\n"
        "^RUB[0-9A-Z]*=$,emerging-market currency not traded by the book (RUB): spot / forward / NDF / implied vol\n"
        "^(KR|CN|IN|ID|TH|MY|TW|PH|BR|MX|CO|CL|PE|ZA|PL|HU|CZ|TR|RU)\\d+Y[A-Z]*=RR$,emerging-market government bond "
        "yield not traded by the book: Workspace yield codes of the 19 set-aside bond markets\n"
        "^BM(KO|CH|IN|ID|TH|MY|TA|PH|BR|MX|CB|CL|PE|SA|PO|HN|CZ|TK|RS)\\d+Y$,emerging-market government bond yield not "
        "traded by the book: Datastream benchmark codes of the 19 set-aside bond markets\n"}
OTHER_LSEG_LISTS = ("lseg_live_sources.csv", "lseg_exclusions.csv", "lseg_engine_map.csv", "lseg_roots.csv")
KR_PATTERN_REASON = "emerging-market government bond not traded by the book (Korea): bond futures (related instrument)"

REG = {
    "bbg": {"name": "Bloomberg", "new_name": "lock v3", "old_name": "lock v2", "reader": "bbgdata.py",
            "list": "untouched_markets.csv",
            "old_lock": "d85a46cb2853646b24796f294f3ccab1d1507188c402e978fd59f5196ea41fc9",   # docs/research/bbg/LOCK_v2.json
            "entry_workbooks": 12, "entry_tables": 5, "entry_catalog_rows": 4210,
            "untouched_series": (152, 169),
            "untouched_tickers_new": 283, "untouched_listed_new": 283,
            "changed_rows": 18,
            "added": ["KE1 Comdty", "KAA1 Comdty"] + ["QC%d Comdty" % n for n in range(1, 13)]},
    "lseg": {"name": "LSEG", "new_name": "lock v6", "old_name": "lock v5", "reader": "lsegdata.py",
             "list": "lseg_untouched.csv",
             "old_lock": "90322681b9f989cc24393ae7de4fe24bf5af2f32074ffa6400b1cbed09c4074c",  # docs/research/lseg/LOCK_LSEG_v5.json
             "entry_workbooks": 35, "entry_tables": 4, "entry_catalog_rows": 5104,
             "untouched_series": (269, 271),
             "changed_rows": 3,
             "added": [("HP", "KTBC1", "CLOSE", "M"), ("HP", "10TBC1", "CLOSE", "M"), ("HP", "LKTBC1", "CLOSE", "M")],
             # canonical JSON (sort_keys, separators , :) of LOCK_LSEG_v5.json "series" (4,608 entries) and "tables"
             "lock_series_n": 4608,
             "lock_series_sha": "32baa43059d2d5b6429127d3bbfad7fc8162797838d2f876ee123d943d2c8869",
             "lock_tables_sha": "f30853dc9550ef33b713084fe3bdb7caa6064caa15753aa84065b0a8f8a12c81"},
}
FLAG_COLS = ("untouched", "untouched_reason")
KEY_COLS = {"bbg": ("file", "sheet", "col", "ticker", "field"), "lseg": ("file", "sheet", "block", "fn", "code",
                                                                       "field", "per")}
SHOW_COLS = {"bbg": ("file", "sheet", "ticker", "field"), "lseg": ("file", "fn", "code", "field", "per")}
STATUS_WORDS = {"bbg": {"ok", "requesting", "invalid", "empty", "copy"},
                "lseg": {"ok", "empty", "invalid", "no-dates", "copy", "wrong-series"}}
EXEMPT_COUNTS = {"bbg": ("untouched_series", "untouched_tickers", "untouched_listed"), "lseg": ("untouched_series",)}
META_FILES = ("manifest.json", "catalog.csv", "LOCK", "lock.json", "sealed_access.log")
SAFE = re.compile(r"^[A-Za-z0-9 .:=<>/^#_()?&+\-]{1,60}$")
TABLE = re.compile(r"\.pkl(\.tmp)?$", re.I)


# ------------------------------------------------------------------------------------------- helpers
class Refused(Exception):
    pass


class GuardError(Exception):
    pass


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canon_sha(obj):
    return sha256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def safe(v):
    v = "" if v is None else str(v)
    return v if SAFE.match(v) else "[withheld]"


def norm_code(code):
    return re.sub(r"[<>\s]", "", str(code)).upper()


def where(e):
    """Type name and the innermost code location of an exception (never its message)."""
    tb = traceback.extract_tb(e.__traceback__)
    loc = ("%s:%d" % (os.path.basename(tb[-1].filename), tb[-1].lineno)) if tb else "-"
    return "%s at %s" % (type(e).__name__, loc)


def norm(p):
    return os.path.normcase(os.path.realpath(os.fsdecode(p)))


def under(p, root):
    return p == root or p.startswith(root.rstrip("\\/") + os.sep)


class Guard:
    """While active, builtins.open and io.open refuse: any write under the old work folder, any table (*.pkl) under the
    old work folder, and any READ of a table under work2 (the readers' build writes them). Libraries that open files
    through them (pandas, openpyxl / zipfile, json) are covered; os.open, os.replace and descriptors are not."""

    def __init__(self, old_root, new_root):
        self.old, self.new = norm(old_root), norm(new_root)
        self.refused = []
        self._orig = None

    def check(self, file, mode):
        if isinstance(file, int):
            return                                          # a descriptor from os.open (not used by this job)
        if not isinstance(file, (str, bytes, os.PathLike)):
            self.refused.append("non-path")
            raise GuardError("open of a non-path object")
        p = norm(file)
        write = any(ch in mode for ch in "wax+")
        if under(p, self.old) and (write or TABLE.search(p)):
            self.refused.append(p)
            raise GuardError("old store")
        if under(p, self.new) and TABLE.search(p) and not write:
            self.refused.append(p)
            raise GuardError("table read")

    def __enter__(self):
        self._orig = builtins.open
        orig, guard = self._orig, self

        def guarded_open(file, mode="r", *a, **k):
            guard.check(file, mode)
            return orig(file, mode, *a, **k)
        builtins.open = guarded_open
        io.open = guarded_open
        return self

    def __exit__(self, *exc):
        builtins.open = self._orig
        io.open = self._orig
        return False


def snapshot(root):
    """Old store: {relative path: (size, mtime_ns)} for every file, sha256 of the metadata files (no table read)."""
    files, meta = {}, {}
    if not os.path.isdir(root):
        return None
    for base, _, names in os.walk(root):
        for n in names:
            p = os.path.join(base, n)
            st = os.stat(p)
            rel = os.path.relpath(p, root)
            files[rel] = (st.st_size, st.st_mtime_ns)
            if rel in META_FILES:
                meta[rel] = sha256_file(p)
    return {"files": files, "meta": meta}


def load_reader(path, name):
    """The reader module from exactly this file (already loaded from it, or loaded now). Never another copy found on
    sys.path."""
    import importlib.util
    m = sys.modules.get(name)
    if m is not None and norm(getattr(m, "__file__", "") or "") == norm(path):
        return m
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def read_catalog(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows:
        raise ValueError("empty catalog")
    return rows[0], rows[1:]


# ------------------------------------------------------------------------------------------- gates
class Out:
    def __init__(self):
        self.lines = []

    def __call__(self, *parts):
        self.lines.append(" | ".join(str(p) for p in parts))


def gates(store, reg, reader, old_root, new_root, snap_before, out):
    """-> {gate: bool}. Reads only manifest.json, catalog.csv, LOCK, lock.json and the access logs."""
    res = {}
    S = reg["name"]

    def gate(g, ok, *detail):
        res[g] = bool(ok)
        out(g, S, "PASS" if ok else "FAIL", *detail)

    om = json.load(open(os.path.join(old_root, "manifest.json"), encoding="utf-8"))
    nm = json.load(open(os.path.join(new_root, "manifest.json"), encoding="utf-8"))
    rname = reg["reader"]
    # G1 reader
    try:
        g1 = nm["code_sha256"] == om["code_sha256"] == READER_SHA[rname]
        gate("G1", g1, "reader %s sha256 %s" % (rname, nm["code_sha256"]), "old code_sha256 %s" % om["code_sha256"],
             "registered %s" % READER_SHA[rname])
    except Exception as e:  # noqa: BLE001
        gate("G1", False, "error " + where(e))
    # G2 workbooks
    try:
        ow, nw = om["workbooks"], nm["workbooks"]
        diff = sorted(k for k in set(ow) | set(nw) if k not in ow or k not in nw or
                      (ow[k]["sha256"], ow[k]["size"]) != (nw[k]["sha256"], nw[k]["size"]))
        gate("G2", not diff, "workbooks new %d / old %d (entry figure %d)" % (len(nw), len(ow), reg["entry_workbooks"]),
             "key, sha256 and size differ for %d" % len(diff))
        for k in diff:
            o, n = ow.get(k), nw.get(k)
            out("G2 DIFF", S, safe(k), "old %s" % ("%s %s %d" % (safe(o["name"]), o["sha256"], o["size"]) if o else "absent"),
                "new %s" % ("%s %s %d" % (safe(n["name"]), n["sha256"], n["size"]) if n else "absent"))
        for k in sorted(set(ow) & set(nw)):
            if ow[k].get("mtime") != nw[k].get("mtime"):
                out("MTIME", S, safe(k), "old %s" % safe(ow[k].get("mtime")), "new %s" % safe(nw[k].get("mtime")),
                    "information")
            if ow[k].get("name") != nw[k].get("name"):
                out("NAME", S, safe(k), "old %s" % safe(ow[k].get("name")), "new %s" % safe(nw[k].get("name")),
                    "information")
        if len(ow) != reg["entry_workbooks"]:
            out("NOTE", S, "the old manifest holds %d workbooks, the entry's figure is %d (see BUILD_SEAL.md; G2 compares "
                "with the old manifest, whose identity the lock id proves)" % (len(ow), reg["entry_workbooks"]))
    except Exception as e:  # noqa: BLE001
        gate("G2", False, "error " + where(e))
    # G3 seal date
    try:
        gate("G3", nm["seal_date"] == om["seal_date"], "seal date new %s / old %s" % (safe(nm["seal_date"]),
                                                                                       safe(om["seal_date"])))
    except Exception as e:  # noqa: BLE001
        gate("G3", False, "error " + where(e))
    # G4 config
    try:
        oc, nc, ln = om["config"], nm["config"], reg["list"]
        others = sorted(k for k in set(oc) | set(nc) if k != ln)
        bad = [k for k in others if oc.get(k) != nc.get(k)]
        ok = set(oc) == set(nc) and ln in nc and not bad and nc.get(ln) == NEW_LIST_SHA[ln]
        gate("G4", ok, "%s old %s -> new %s (registered new %s)" % (ln, oc.get(ln), nc.get(ln), NEW_LIST_SHA[ln]),
             "other config files equal %d of %d" % (len(others) - len(bad), len(others)))
        for k in bad:
            out("G4 DIFF", S, safe(k), "old %s" % oc.get(k), "new %s" % nc.get(k))
    except Exception as e:  # noqa: BLE001
        gate("G4", False, "error " + where(e))
    # G5 tables
    try:
        ot, nt = om["tables"], nm["tables"]
        diff = sorted(k for k in set(ot) | set(nt) if k not in ot or k not in nt or
                      ot[k]["content_sha256"] != nt[k]["content_sha256"])
        gate("G5", not diff, "tables new %d / old %d (entry figure %d)" % (len(nt), len(ot), reg["entry_tables"]),
             "content_sha256 differs for %d" % len(diff))
        for k in diff:
            out("G5 DIFF", S, safe(k), "old %s" % (ot[k]["content_sha256"] if k in ot else "absent"),
                "new %s" % (nt[k]["content_sha256"] if k in nt else "absent"))
    except Exception as e:  # noqa: BLE001
        gate("G5", False, "error " + where(e))
    # G6 catalog rows and keys
    ohdr = orows = nhdr = nrows = None
    try:
        ohdr, orows = read_catalog(os.path.join(old_root, "catalog.csv"))
        nhdr, nrows = read_catalog(os.path.join(new_root, "catalog.csv"))
        kc = KEY_COLS[store]
        ok = ohdr == nhdr and len(orows) == len(nrows) and all(c in nhdr for c in kc + FLAG_COLS)
        ok = ok and om["catalog"]["rows"] == len(orows) and nm["catalog"]["rows"] == len(nrows)
        nkey = 0
        if ok:
            ki = [nhdr.index(c) for c in kc]
            for o, n in zip(orows, nrows):
                if len(o) != len(nhdr) or len(n) != len(nhdr) or [o[i] for i in ki] != [n[i] for i in ki]:
                    nkey += 1
            ok = nkey == 0
        gate("G6", ok, "catalog rows new %d / old %d (entry figure %d)" % (len(nrows), len(orows),
                                                                          reg["entry_catalog_rows"]),
             "header %s" % ("equal" if ohdr == nhdr else "DIFFERS"), "rows whose key differs %d" % nkey)
    except Exception as e:  # noqa: BLE001
        gate("G6", False, "error " + where(e))
    # G7 flags
    try:
        if not res.get("G6"):
            raise Refused("G6 failed")
        hdr = nhdr
        iu, ir = hdr.index("untouched"), hdr.index("untouched_reason")
        si = [hdr.index(c) for c in SHOW_COLS[store]]
        st_i = hdr.index("status")
        other = [j for j in range(len(hdr)) if j not in (iu, ir)]
        changed, removed, colbad, reason_bad = [], [], [], 0

        def show(n):
            st = n[st_i] if n[st_i] in STATUS_WORDS[store] else "other"
            return "|".join(safe(n[i]) for i in si) + "|" + st
        for o, n in zip(orows, nrows):
            cols = [hdr[j] for j in other if o[j] != n[j]]
            if cols:
                colbad.append((show(o), cols))
            if o[iu] == "0" and n[iu] == "1":
                changed.append(n)
            elif o[iu] == "1" and n[iu] == "0":
                removed.append(n)
            elif o[iu] != n[iu]:
                colbad.append((show(o), ["untouched (not 0/1)"]))
            elif o[ir] != n[ir]:
                reason_bad += 1
        if store == "bbg":
            added = set(reg["added"])
            it = hdr.index("ticker")
            expect = [n for n in nrows if n[it] in added]
            reasons = {}
            for ln in ADDED_LINES["untouched_markets.csv"].splitlines():
                p = next(csv.reader([ln]))
                reasons[p[2]] = p[4]
            exp_ok = [n for n in changed if n[it] in added and n[ir] == reasons.get(n[it])]
        else:
            ifn, ic, ifd, ip = (hdr.index(c) for c in ("fn", "code", "field", "per"))
            added = {tuple(x) for x in reg["added"]}
            kf = lambda n: (n[ifn], norm_code(n[ic]), n[ifd], n[ip])   # noqa: E731
            expect = [n for n in nrows if kf(n) in added]
            exp_ok = [n for n in changed if kf(n) in added and n[ir] == KR_PATTERN_REASON]
        ok = (not colbad and not removed and reason_bad == 0 and len(changed) == len(exp_ok) == len(expect) ==
              reg["changed_rows"] and {id(x) for x in changed} == {id(x) for x in expect})
        gate("G7", ok, "rows 0 -> 1: %d (registered %d; rows of the added %s in the catalog %d)" % (
            len(changed), reg["changed_rows"], "tickers" if store == "bbg" else "codes", len(expect)),
             "rows 1 -> 0: %d" % len(removed), "rows with another column changed: %d" % len(colbad),
             "reason changed on an unchanged flag: %d" % reason_bad)
        for n in changed:
            out("CHANGED", S, show(n), "0 -> 1", "expected" if any(n is x for x in exp_ok) else "NOT EXPECTED")
        for n in expect:
            if not any(n is x for x in changed):
                out("NOT CHANGED", S, show(n), "expected 0 -> 1")
        for n in removed:
            out("REMOVED", S, show(n), "1 -> 0")
        for k, cols in colbad[:50]:
            out("COLUMN", S, k, "columns differ: %s" % ", ".join(safe(c) for c in cols))
    except Exception as e:  # noqa: BLE001
        gate("G7", False, "not run (%s)" % (str(e) if isinstance(e, Refused) else where(e)))
    # G8 counts
    try:
        oc_, nc_ = om["counts"], nm["counts"]
        ex = EXEMPT_COUNTS[store]
        bad = sorted(k for k in set(oc_) | set(nc_) if k not in ex and oc_.get(k) != nc_.get(k))
        o_us, n_us = oc_.get("untouched_series"), nc_.get("untouched_series")
        ok = not bad and (o_us, n_us) == tuple(reg["untouched_series"])
        det = ["untouched_series %s -> %s (registered %d -> %d)" % (o_us, n_us, *reg["untouched_series"])]
        if store == "bbg":
            ok = ok and nc_.get("untouched_tickers") == reg["untouched_tickers_new"] and \
                nc_.get("untouched_listed") == reg["untouched_listed_new"]
            det.append("untouched_tickers %s -> %s (registered %d)" % (oc_.get("untouched_tickers"),
                                                                       nc_.get("untouched_tickers"),
                                                                       reg["untouched_tickers_new"]))
            det.append("untouched_listed %s -> %s (registered %d)" % (oc_.get("untouched_listed"),
                                                                      nc_.get("untouched_listed"),
                                                                      reg["untouched_listed_new"]))
        det.append("other counts differing: %d%s" % (len(bad), (" (%s)" % ", ".join(safe(k) for k in bad)) if bad
                                                      else ""))
        gate("G8", ok, *det)
    except Exception as e:  # noqa: BLE001
        gate("G8", False, "error " + where(e))
    # G9 warnings
    try:
        ow_, nw_ = list(om["warnings"]), list(nm["warnings"])
        gate("G9", ow_ == nw_, "warnings new %d / old %d" % (len(nw_), len(ow_)),
             "only old %d, only new %d" % (len(set(ow_) - set(nw_)), len(set(nw_) - set(ow_))))
    except Exception as e:  # noqa: BLE001
        gate("G9", False, "error " + where(e))
    # G10 substitution proof
    new_lock = None
    try:
        m = copy.deepcopy(nm)
        m["config"][reg["list"]] = om["config"][reg["list"]]
        m["catalog"]["sha256"] = om["catalog"]["sha256"]
        sub = reader.lock_id_of(m)
        new_lock = reader.lock_id_of(nm)
        lock_file = open(os.path.join(new_root, "LOCK"), encoding="utf-8").read().strip()
        ok = sub == reg["old_lock"] == reader.lock_id_of(om) and lock_file == new_lock
        gate("G10", ok, "lock_id_of(new manifest, list hash and catalog sha256 set back) %s" % sub,
             "old lock %s" % reg["old_lock"], "new LOCK file %s lock_id_of(new manifest)" % (
                 "=" if lock_file == new_lock else "DIFFERS FROM"))
    except Exception as e:  # noqa: BLE001
        gate("G10", False, "error " + where(e))
    # G11 lock.json (LSEG) and the access logs (both)
    try:
        det, ok = [], True
        if store == "lseg":
            ol = json.load(open(os.path.join(old_root, "lock.json"), encoding="utf-8"))
            nl = json.load(open(os.path.join(new_root, "lock.json"), encoding="utf-8"))
            s_ok = nl["series"] == ol["series"] and canon_sha(nl["series"]) == reg["lock_series_sha"] and \
                len(nl["series"]) == reg["lock_series_n"]
            t_ok = nl["tables"] == ol["tables"] and canon_sha(nl["tables"]) == reg["lock_tables_sha"]
            ok = s_ok and t_ok
            det.append("lock.json series %d %s LOCK_LSEG_v5.json (registered %d)" % (
                len(nl["series"]), "identical to" if s_ok else "DIFFERS FROM", reg["lock_series_n"]))
            det.append("tables %s" % ("identical" if t_ok else "DIFFER"))
        before = snap_before["meta"].get("sealed_access.log")
        now = os.path.join(old_root, "sealed_access.log")
        after = sha256_file(now) if os.path.exists(now) else None
        l_ok = before == after and not os.path.exists(os.path.join(new_root, "sealed_access.log"))
        ok = ok and l_ok
        det.append("sealed_access.log old store %s, new store %s" % (
            "unchanged" if before == after else "CHANGED",
            "absent" if not os.path.exists(os.path.join(new_root, "sealed_access.log")) else "PRESENT"))
        gate("G11", ok, *det)
    except Exception as e:  # noqa: BLE001
        gate("G11", False, "error " + where(e))
    return res, new_lock, nm


def lock_meta(store, reg, nm, new_root, new_lock):
    """Metadata of the new lock for LOCK_v3.json / LOCK_LSEG_v6.json (no catalog row, no value)."""
    d = {"lock_id": new_lock, "previous_lock_id": reg["old_lock"], "seal_date": nm["seal_date"],
         "code": {"version": nm["code_version"], "sha256": nm["code_sha256"]}, "built": nm["build_time"],
         "workbooks": nm["workbooks"], "config": nm["config"], "counts": nm["counts"], "warnings": nm["warnings"]}
    if store == "bbg":
        d["tables"] = nm["tables"]
        d["catalog"] = nm["catalog"]
    else:
        nl = json.load(open(os.path.join(new_root, "lock.json"), encoding="utf-8"))
        d["tables"] = nl["tables"]
        d["counts"] = nl["counts"]                      # as lock.json writes them (without the copy-group examples)
        d["series_count"] = len(nl["series"])
        d["series_canonical_sha256"] = canon_sha(nl["series"])
        d["series_note"] = "identical to LOCK_LSEG_v5.json series (gate G11)"
    return json.dumps(d, sort_keys=True, separators=(",", ":"))


# ------------------------------------------------------------------------------------------- run
def run(local, work, bbg_dir, lseg_dirs, reg=None, job_sha=""):
    reg = reg or REG
    out = Out()
    lib = os.path.join(local, "lib")
    out("=== seal_rebuild_v1 ===", VERSION, dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    out("JOB", "python %s" % sys.version.split()[0], "job sha256 %s" % (job_sha or "-"))
    work = os.path.abspath(work)
    work2 = os.path.join(os.path.dirname(work), "work2")
    cfg = os.path.join(work2, "config")
    try:
        # ---- 1. pins (nothing written before they pass)
        for f, want in READER_SHA.items():
            p = os.path.join(lib, f)
            got = sha256_file(p) if os.path.exists(p) else "absent"
            out("PIN", "lib/" + f, got, "OK" if got == want else "REGISTERED %s" % want)
            if got != want:
                raise Refused("reader %s does not have the registered sha256" % f)
        new_bytes = {}
        for f in ("untouched_markets.csv", "lseg_untouched.csv"):
            p = os.path.join(lib, f)
            b = open(p, "rb").read() if os.path.exists(p) else None
            got = sha256_bytes(b) if b is not None else "absent"
            out("PIN", "lib/%s (old list, lock v2 / v5)" % f, got, "OK" if got == OLD_LIST_SHA[f] else
                "REGISTERED %s" % OLD_LIST_SHA[f])
            if got != OLD_LIST_SHA[f]:
                raise Refused("lib list %s is not the old list" % f)
            nb = b + ADDED_LINES[f].encode("utf-8")
            out("PIN", "new %s (old + registered lines)" % f, sha256_bytes(nb),
                "OK" if sha256_bytes(nb) == NEW_LIST_SHA[f] else "REGISTERED %s" % NEW_LIST_SHA[f])
            if sha256_bytes(nb) != NEW_LIST_SHA[f]:
                raise Refused("new list %s does not have the registered sha256" % f)
            new_bytes[f] = nb
        if os.path.lexists(work2):
            raise Refused("local/work2 exists already (one run only: rename it to rerun)")
        if under(norm(work2), norm(work)):
            raise Refused("work2 would lie inside work")
        for f in ("live_sources.csv",) + OTHER_LSEG_LISTS:
            if not os.path.isfile(os.path.join(lib, f)):
                raise Refused("lib/%s not found" % f)
        bbgdata = load_reader(os.path.join(lib, "bbgdata.py"), "bbgdata")       # pinned above
        lsegdata = load_reader(os.path.join(lib, "lsegdata.py"), "lsegdata")
        readers = {"bbg": bbgdata, "lseg": lsegdata}
        for st, mod in readers.items():
            if sha256_file(mod.__file__) != READER_SHA[reg[st]["reader"]]:
                raise Refused("%s loaded from a file without the registered sha256" % reg[st]["reader"])
        out("READERS", "%s %s" % (bbgdata.VERSION, "lib/bbgdata.py"), "%s %s" % (lsegdata.VERSION, "lib/lsegdata.py"))
    except Refused as e:
        out("REFUSED", str(e), "nothing was built or written")
        out("=== END ===")
        return out.lines, 0

    # ---- 2. old stores (preconditions per store)
    stores = {}
    for st in ("bbg", "lseg"):
        r, root = reg[st], os.path.join(work, st)
        try:
            lock = open(os.path.join(root, "LOCK"), encoding="utf-8").read().strip()
            om = json.load(open(os.path.join(root, "manifest.json"), encoding="utf-8"))
            if lock != r["old_lock"]:
                raise Refused("old LOCK %s is not the registered %s %s" % (lock, r["old_name"], r["old_lock"]))
            if readers[st].lock_id_of(om) != lock:
                raise Refused("lock_id_of(old manifest) differs from the old LOCK")
            if not os.path.isfile(os.path.join(root, "catalog.csv")):
                raise Refused("old catalog.csv not found")
            if st == "lseg" and not os.path.isfile(os.path.join(root, "lock.json")):
                raise Refused("old lock.json not found")
            stores[st] = {"root": root, "snap": snapshot(root)}
            out("OLD", r["name"], "%s %s" % (r["old_name"], lock), "local/work/%s" % st, "files %d" %
                len(stores[st]["snap"]["files"]))
        except Refused as e:
            out("REFUSED", r["name"], str(e), "this store is not built")
        except Exception as e:  # noqa: BLE001
            out("REFUSED", r["name"], "old store unreadable: " + where(e), "this store is not built")

    # ---- 3. work2 and its config
    if not stores:
        out("REFUSED", "both stores refused above", "nothing was built or written")
        out("=== END ===")
        return out.lines, 0
    os.makedirs(cfg)
    for f, b in new_bytes.items():
        with open(os.path.join(cfg, f), "wb") as fh:
            fh.write(b)
        if sha256_file(os.path.join(cfg, f)) != NEW_LIST_SHA[f]:
            out("REFUSED", "work2/config/%s read back differs" % f, "nothing built")
            out("=== END ===")
            return out.lines, 0
    for f in OTHER_LSEG_LISTS:
        with open(os.path.join(lib, f), "rb") as fh:
            b = fh.read()
        with open(os.path.join(cfg, f), "wb") as fh:
            fh.write(b)
    for f in sorted(os.listdir(cfg)):
        out("CONFIG", "work2/config/" + f, sha256_file(os.path.join(cfg, f)))

    # ---- 4-5. build and gates per store
    verdicts = {}
    for st in ("bbg", "lseg"):
        r = reg[st]
        if st not in stores:
            out("VERDICT", r["name"], "NOT BUILT (refused above)", "%s stays the lock of record" % r["old_name"])
            verdicts[st] = False
            continue
        new_root = os.path.join(work2, st)
        t0 = time.time()
        guard = Guard(work, work2)
        res, new_lock, nm = {}, None, None
        try:
            with guard:
                if st == "bbg":
                    if not os.path.isdir(bbg_dir or ""):
                        raise Refused("BBG_DIR not found")
                    readers[st].build(bbg_dir, work2, live_csv=os.path.join(lib, "live_sources.csv"),
                                      untouched_csv=os.path.join(cfg, "untouched_markets.csv"))
                else:
                    for d in lseg_dirs:
                        out("DIR", r["name"], d, "found" if os.path.isdir(d) else "NOT FOUND")
                    readers[st].build(list(lseg_dirs), work2, cfg_dir=cfg)
                out("BUILT", r["name"], "work2/%s" % st, "%.0fs" % (time.time() - t0))
                res, new_lock, nm = gates(st, r, readers[st], stores[st]["root"], new_root, stores[st]["snap"], out)
        except Exception as e:  # noqa: BLE001
            out("BUILD FAILED", r["name"], str(e) if isinstance(e, Refused) else where(e))
        if guard.refused:
            out("GUARD", r["name"], "refused opens %d" % len(guard.refused))
        snap_after = snapshot(stores[st]["root"])
        ro = snap_after == stores[st]["snap"] and not guard.refused
        out("RO", r["name"], "PASS" if ro else "FAIL", "local/work/%s %s (files, sizes, modification times, metadata "
            "sha256)" % (st, "unchanged" if snap_after == stores[st]["snap"] else "CHANGED"),
            "guard refusals %d" % len(guard.refused))
        allg = ["G%d" % i for i in range(1, 12)]
        failed = [g for g in allg if not res.get(g)] + ([] if ro else ["RO"])
        verdicts[st] = not failed
        if not failed:
            out("VERDICT", r["name"], "ALL GATES PASS", "%s %s" % (r["new_name"], new_lock),
                "%s %s" % (r["old_name"], r["old_lock"]))
            out("LOCKMETA", r["name"], lock_meta(st, r, nm, new_root, new_lock))
        else:
            out("VERDICT", r["name"], "NOT REGISTRABLE", "failed %s" % " ".join(failed),
                "%s stays the lock of record" % r["old_name"])
    out("SUMMARY", "Bloomberg %s" % ("PASS" if verdicts.get("bbg") else "FAIL"),
        "LSEG %s" % ("PASS" if verdicts.get("lseg") else "FAIL"))
    out("=== END ===")
    return out.lines, 0


def main():
    cwd = os.getcwd()
    work = os.environ.get("BBG_WORK", os.path.join(cwd, "work"))
    bbg_dir = os.environ.get("BBG_DIR", "")
    t0 = time.time()
    try:
        job_sha = sha256_file(os.path.abspath(__file__))
    except OSError:
        job_sha = ""
    try:
        lines, code = run(cwd, work, bbg_dir, lseg_dirs_default(cwd), job_sha=job_sha)
    except Exception as e:  # noqa: BLE001
        lines, code = ["JOB ERROR | %s" % where(e)], 0
    if lines and lines[-1] == "=== END ===":
        lines[-1] = "=== END === %ds" % int(time.time() - t0)
    print("\n".join(lines))
    sys.exit(code)


def lseg_dirs_default(cwd):
    """Same rule as lsegdata.default_dirs() (lsegdata-1.0.0), which lseg_build_v5 used: env LSEG_DIRS (';'), else
    <Documents>\\WRDS results\\lseg\\pull_2026-11-12 and the contract-identity folder. Written out here so that the
    folders are known before the reader is imported (the reader is imported only after its sha256 is checked)."""
    env = os.environ.get("LSEG_DIRS") or os.environ.get("LSEG_DIR")
    if env:
        return [d for d in env.split(";") if d.strip()]
    return [os.path.join(os.path.dirname(cwd), "lseg", "pull_2026-11-12"),
            r"G:\My Drive\Screener project\LSEG\09_contract_identity"]


if __name__ == "__main__":
    main()
