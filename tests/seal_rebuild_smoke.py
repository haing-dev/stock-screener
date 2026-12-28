"""Smoke test for tools/bbgq/jobs/seal_rebuild_v1.py (seal entry 2026-12-22, gm/CHANGES.md first entry items 5-6;
referee's ruling docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md M3; build note docs/research/b3/BUILD_SEAL.md).

Everything here is INVENTED: mock Bloomberg workbooks (Korea bond futures KE1 / KAA1, London cocoa QC1 with five fields,
QC2-QC11, QC12 empty, OMXS30 future QC1 Index, held-back and visible rows) and mock LSEG pull workbooks (KTBc1, 10TBc1,
LKTBc1 empty, held-back CCc1 / TRY=, visible CLc1) are built with the REAL unchanged readers into an old store with the
FROZEN old lists (tests/data/*_lockv2/_lockv5.csv), then the job builds work2 with the REAL new repo lists.
Checks: C0 a clean run passes every gate (18 Bloomberg rows and 3 LSEG rows go 0 -> 1, exactly the added tickers /
codes), writes only under work2, opens no table, builds no Panel, prints no mock value; C1 refusals (reader, old list,
work2 present, old LOCK); then one planted fault per gate, each giving FAIL: G1 code hash, G2 workbook changed (and an
mtime-only change passes), G3 seal date, G4 another config list, G5 a table, G6 a catalog row, G7 a non-flag column
(its content never printed) / an extra row flagged / a flag removed (both stores), G8 counts, G9 warnings, G10 the new
LOCK, G11 lock.json series and the access log, the open() guard (table reads, writes under work), RO; R the job as the
PC runner runs it (refusal with the registered lock ids; a full pass with the mock ids).

python3 tests/seal_rebuild_smoke.py [--keep]     prints "SEAL REBUILD SMOKE OK"
"""
import copy
import csv
import datetime as dt
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BBGQ = os.path.join(REPO, "tools", "bbgq")
LSEGD = os.path.join(REPO, "tools", "lseg")
JOB = os.path.join(BBGQ, "jobs", "seal_rebuild_v1.py")
FROZEN_BBG = os.path.join(REPO, "tests", "data", "untouched_markets_lockv2.csv")
FROZEN_LSEG = os.path.join(REPO, "tests", "data", "lseg_untouched_lockv5.csv")
sys.path[:0] = [os.path.join(BBGQ, "lib"), LSEGD]
import bbgdata  # noqa: E402
import lsegdata  # noqa: E402


def load_job():
    spec = importlib.util.spec_from_file_location("seal_rebuild_v1", JOB)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


J = load_job()
# in process the job uses the readers already imported here (the same bytes as lib/: the job checks the sha256 of the
# module's own file); the runner-form cases R1-R2 exercise the job's own loader on local/lib
J.load_reader = lambda path, name: {"bbgdata": bbgdata, "lsegdata": lsegdata}[name]
FAILS = []
VALUES = set()


def check(name, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "  (%s)" % str(detail)[:900]))
    if not cond:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def tree_hash(d):
    h = {}
    for base, _, files in os.walk(d):
        for f in files:
            p = os.path.join(base, f)
            h[os.path.relpath(p, d)] = (sha(p), os.stat(p).st_mtime_ns)
    return h


def month_ends(y0, m0, n):
    out, y, m = [], y0, m0
    for _ in range(n):
        nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
        out.append(nxt - dt.timedelta(days=1))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def walk(seed, n, base=100.0):
    rng = np.random.default_rng(seed)
    v = [round(float(x), 4) for x in base * np.exp(np.cumsum(rng.normal(0, 0.03, n)))]
    VALUES.update("%.4f" % x for x in v)
    return v


# ------------------------------------------------------------------------------------------------ mock Bloomberg
QC_FIELDS = ["PX_LAST", "OPEN_INT", "PX_VOLUME", "FUT_AGGTE_OPEN_INT", "FUT_AGGTE_VOL"]
BBG_BOOKS = {
    "3": {"RatesFutExtra": [("KE1 Comdty", "Korea 3y 1st ?", ["PX_LAST"]), ("KAA1 Comdty", "Korea 10y 1st ?", ["PX_LAST"]),
                            ("TY1 Comdty", "US 10y 1st", ["PX_LAST"])],
          "YieldsExtra": [("GVSK10YR Index", "Korea 10", ["PX_LAST"]), ("GVSK3YR Index", "Korea 3", ["PX_LAST"])]},
    "5": {"ComFront": [("QC1 Comdty", "London cocoa ? 1st", QC_FIELDS), ("CC1 Comdty", "Cocoa 1st", ["PX_LAST"])],
          "ComCurve": [("QC%d Comdty" % n, "London cocoa ? %d" % n, ["PX_LAST"]) for n in range(2, 13)] +
                      [("CL2 Comdty", "WTI 2", ["PX_LAST"])]},
    "6": {"DailyFutures": [("QC1 Index", "OMXS30 ?", ["PX_LAST"])]},
}
ADDED_BBG = ["KE1 Comdty", "KAA1 Comdty"] + ["QC%d Comdty" % n for n in range(1, 13)]


def write_bbg(bbg_dir, change=None):
    """change = (ticker, field) whose first value is altered (a changed workbook)."""
    seed = 10
    dates = month_ends(1990, 1, 442)
    days = pd.bdate_range("2008-01-01", "2012-12-31")
    for digit, sheets in BBG_BOOKS.items():
        wb = openpyxl.Workbook()
        wb.remove(wb.active)
        for sh, blocks in sheets.items():
            ws = wb.create_sheet(sh)
            col = 1
            for tk, lab, fields in blocks:
                ws.cell(2, col, lab)
                ws.cell(3, col, tk)
                ws.cell(4, col, "date")
                for j, f in enumerate(fields):
                    ws.cell(4, col + 1 + j, f)
                ds = [d.to_pydatetime() for d in days] if sh.startswith("Daily") else \
                    [dt.datetime(d.year, d.month, d.day) for d in dates]
                for i, d in enumerate(ds):
                    ws.cell(5 + i, col, d)
                for j, f in enumerate(fields):
                    seed += 1
                    if tk == "QC12 Comdty":
                        continue                                  # empty block
                    vals = walk(seed, len(ds))
                    if change == (tk, f):
                        vals[0] = vals[0] + 1.0
                    for i, v in enumerate(vals):
                        ws.cell(5 + i, col + 1 + j, v)
                col += len(fields) + 2
        wb.save(os.path.join(bbg_dir, "%s_mock_bloomberg.xlsx" % digit))


# ------------------------------------------------------------------------------------------------ mock LSEG
PULL = dt.datetime(2026, 11, 12, 12, 0)


def hp_f(ric):
    return ('RDP.HistoricalPricing("%s","CLOSE","START:01-Jan-1990 END:12-Nov-2026 INTERVAL:P1M SOURCE:RFV",,'
            '"SORT:ASC TSREPEAT:NO CH:Fd RH:Timestamp")' % ric)


def rh_f(ric):
    return 'RHistory("%s","BID.Timestamp;BID.Close","START:01-Jan-1990 INTERVAL:1MO",,"TSREPEAT:NO CH:Fd")' % ric


def write_lseg_book(path, key, blocks, change=None):
    """blocks: [(sheet, label, formula, code, kind)] kind 'hp' / 'rh' / 'empty'."""
    wb = openpyxl.Workbook()
    wb.active.title = "Check"
    wb.active["A1"] = "mock"
    pos, n, seed = {}, 0, 300 + len(path)
    dates = month_ends(1990, 1, 442)
    for sh, lab, formula, code, kind in blocks:
        if sh not in wb.sheetnames:
            wb.create_sheet(sh)
            pos[sh] = 0
        ws = wb[sh]
        c = 1 + pos[sh] * 6
        pos[sh] += 1
        n += 1
        ws.cell(2, c, "%s-%03d" % (key, n))
        ws.cell(3, c, lab)
        ws.cell(4, c, "formula: " + formula)
        if kind == "empty":
            continue
        seed += 1
        vals = walk(seed, len(dates), 50.0)
        if change == code:
            vals[5] += 1.0
        ws.cell(6, c, "Timestamp")
        ws.cell(6, c + 1, "CLOSE" if kind == "hp" else "Bid Close")
        rows = list(zip(dates, vals))
        if kind == "rh":
            rows = rows[::-1]
        for i, (d, v) in enumerate(rows):
            ws.cell(7 + i, c, dt.datetime(d.year, d.month, d.day))
            ws.cell(7 + i, c + 1, v)
    wb.save(path)
    t = PULL.timestamp()
    os.utime(path, (t, t))


L8 = [("Futures", "Korea 3y bond (guess)", hp_f("KTBc1"), "KTBc1", "hp"),
      ("Futures", "Korea 10y bond (guess)", hp_f("LKTBc1"), "LKTBc1", "empty"),
      ("Futures", "Cocoa 1st", hp_f("CCc1"), "CCc1", "hp"),
      ("Futures", "WTI 1st", hp_f("CLc1"), "CLc1", "hp"),
      ("FX", "TRY spot", rh_f("TRY="), "TRY=", "rh")]
L10 = [("Futures", "Korea 10y bond (guess 2)", hp_f("10TBc1"), "10TBc1", "hp")]


def write_lseg(d1, d2, change=None):
    write_lseg_book(os.path.join(d1, "L8_fixes_mock.xlsx"), "L8", L8, change)
    write_lseg_book(os.path.join(d2, "L10_strips_mock.xlsx"), "L10", L10, change)


# ------------------------------------------------------------------------------------------------ set-up
def setup(tmp):
    local = os.path.join(tmp, "local")
    lib, work = os.path.join(local, "lib"), os.path.join(local, "work")
    bbg_dir, d1, d2 = (os.path.join(tmp, x) for x in ("bbg_files", "lseg_pull", "lseg_identity"))
    for d in (lib, work, bbg_dir, d1, d2, os.path.join(local, "jobs")):
        os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(BBGQ, "lib", "bbgdata.py"), lib)
    shutil.copy(os.path.join(LSEGD, "lsegdata.py"), lib)
    shutil.copy(os.path.join(BBGQ, "live_sources.csv"), lib)
    shutil.copy(FROZEN_BBG, os.path.join(lib, "untouched_markets.csv"))
    shutil.copy(FROZEN_LSEG, os.path.join(lib, "lseg_untouched.csv"))
    for f in J.OTHER_LSEG_LISTS:
        shutil.copy(os.path.join(LSEGD, f), lib)
    write_bbg(bbg_dir)
    write_lseg(d1, d2)
    bbgdata.build(bbg_dir, work, os.path.join(lib, "live_sources.csv"), os.path.join(lib, "untouched_markets.csv"))
    lsegdata.build([d1, d2], work, cfg_dir=lib)
    for st in ("bbg", "lseg"):
        open(os.path.join(work, st, "sealed_access.log"), "w").write("2026-11-01T00:00:00Z\tmock line\n")
    return local, bbg_dir, [d1, d2]


def reg_for(local):
    work = os.path.join(local, "work")
    reg = copy.deepcopy(J.REG)
    for st in ("bbg", "lseg"):
        reg[st]["old_lock"] = open(os.path.join(work, st, "LOCK")).read().strip()
    bm = json.load(open(os.path.join(work, "bbg", "manifest.json")))
    lm = json.load(open(os.path.join(work, "lseg", "manifest.json")))
    reg["bbg"]["untouched_series"] = (bm["counts"]["untouched_series"], bm["counts"]["untouched_series"] + 17)
    reg["bbg"]["untouched_tickers_new"] = bm["counts"]["untouched_tickers"] + 14
    reg["lseg"]["untouched_series"] = (lm["counts"]["untouched_series"], lm["counts"]["untouched_series"] + 2)
    lj = json.load(open(os.path.join(work, "lseg", "lock.json")))
    reg["lseg"]["lock_series_n"] = len(lj["series"])
    reg["lseg"]["lock_series_sha"] = J.canon_sha(lj["series"])
    reg["lseg"]["lock_tables_sha"] = J.canon_sha(lj["tables"])
    return reg


def fresh(base, tmp, name):
    dst = os.path.join(tmp, name)
    shutil.copytree(base, dst)
    return dst


def run(local, reg, bbg_dir, dirs):
    lines, code = J.run(local, os.path.join(local, "work"), bbg_dir, dirs, reg)
    return lines


def gate(lines, g, store):
    for ln in lines:
        p = ln.split(" | ")
        if len(p) >= 3 and p[0] == g and p[1] == store:
            return p[2]
    return None


def gates_of(lines, store):
    return {g: gate(lines, g, store) for g in ["G%d" % i for i in range(1, 12)] + ["RO"]}


def only_fail(lines, store, want, other_store_pass=True):
    gs = gates_of(lines, store)
    ok = all((v == "FAIL") if g in want else (v == "PASS") for g, v in gs.items())
    other = "lseg" if store == "Bloomberg" else "Bloomberg"
    if other_store_pass:
        ok = ok and all(v == "PASS" for v in gates_of(lines, "LSEG" if store == "Bloomberg" else "Bloomberg").values())
    verdict = [ln for ln in lines if ln.startswith("VERDICT | %s" % store)]
    ok = ok and bool(verdict) and "NOT REGISTRABLE" in verdict[0]
    return ok, (gs, other)


def edit_catalog(root, match, changes=None, drop=False):
    p = os.path.join(root, "catalog.csv")
    rows = list(csv.DictReader(open(p, newline="", encoding="utf-8")))
    cols = list(rows[0].keys())
    out = []
    for r in rows:
        if match(r):
            if drop:
                continue
            r.update(changes or {})
        out.append(r)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in out:
        w.writerow(r)
    b = buf.getvalue().encode("utf-8")
    open(p, "wb").write(b)
    return b, len(out)


def reseal(root, reader, reg, st, cat_bytes=None, rows=None, mutate=None):
    """Make an edited old store self-consistent again (catalog sha, rows, LOCK) and point the reg at its lock."""
    mp = os.path.join(root, "manifest.json")
    m = json.load(open(mp))
    if cat_bytes is not None:
        m["catalog"]["sha256"] = hashlib.sha256(cat_bytes).hexdigest()
        m["catalog"]["rows"] = rows
    if mutate:
        mutate(m)
    json.dump(m, open(mp, "w"), indent=1, sort_keys=True)
    lid = reader.lock_id_of(m)
    open(os.path.join(root, "LOCK"), "w").write(lid + "\n")
    reg[st]["old_lock"] = lid


# ------------------------------------------------------------------------------------------------ main
def main():
    keep = "--keep" in sys.argv
    tmp = tempfile.mkdtemp(prefix="seal_rebuild_smoke_")
    try:
        print("building mock workbooks and the old stores with the frozen lists (invented values)")
        base, bbg_dir, dirs = setup(tmp)
        REG = reg_for(base)
        base_work_hash = tree_hash(os.path.join(base, "work"))

        # ---------------------------------------------------------------- C0 clean run (in process, spies)
        print("C0 clean run")
        loc = fresh(base, tmp, "c0")
        work = os.path.join(loc, "work")
        lib_before = tree_hash(os.path.join(loc, "lib"))
        before = tree_hash(work)
        panel_calls, pickle_reads = [], []
        ob, ol, orp = bbgdata.Panel, lsegdata.Panel, pd.read_pickle

        def no_panel(*a, **k):
            panel_calls.append(1)
            raise AssertionError("Panel")

        def spy(*a, **k):
            pickle_reads.append(a[0] if a else k)
            return orp(*a, **k)
        bbgdata.Panel = lsegdata.Panel = no_panel
        pd.read_pickle = spy
        try:
            L0 = run(loc, REG, bbg_dir, dirs)
        finally:
            bbgdata.Panel, lsegdata.Panel, pd.read_pickle = ob, ol, orp
        txt = "\n".join(L0)
        for st in ("Bloomberg", "LSEG"):
            gs = gates_of(L0, st)
            check("C0 %s: G1-G11 and RO PASS" % st, all(v == "PASS" for v in gs.values()), gs)
            check("C0 %s: verdict ALL GATES PASS" % st, any(l.startswith("VERDICT | %s | ALL GATES PASS" % st)
                                                            for l in L0), [l for l in L0 if "VERDICT" in l])
        ch_b = [l for l in L0 if l.startswith("CHANGED | Bloomberg")]
        ch_l = [l for l in L0 if l.startswith("CHANGED | LSEG")]
        check("C0 G7 Bloomberg: 18 rows 0 -> 1 = KE1, KAA1, QC1 x5, QC2-QC12 (QC12 empty), all expected",
              len(ch_b) == 18 and all("expected" in l and "NOT" not in l for l in ch_b) and
              sorted({l.split(" | ")[2].split("|")[2] for l in ch_b}) == sorted(ADDED_BBG) and
              sum("QC1 Comdty" in l for l in ch_b) == 5 and any("QC12 Comdty|PX_LAST|empty" in l for l in ch_b), ch_b)
        check("C0 G7 LSEG: 3 rows 0 -> 1 = HP KTBc1, 10TBc1, LKTBc1 (empty)",
              len(ch_l) == 3 and {l.split(" | ")[2].split("|")[2] for l in ch_l} == {"KTBc1", "10TBc1", "LKTBc1"} and
              any("LKTBc1|CLOSE|M|empty" in l for l in ch_l), ch_l)
        check("C0 QC1 Index (OMXS30) and the visible rows not flagged", "QC1 Index" not in txt and "CLc1" not in txt
              and "TY1 Comdty" not in txt, "")
        w2 = os.path.join(loc, "work2")
        cfgs = {f: sha(os.path.join(w2, "config", f)) for f in os.listdir(os.path.join(w2, "config"))}
        want = dict(J.NEW_LIST_SHA, **{f: sha(os.path.join(LSEGD, f)) for f in J.OTHER_LSEG_LISTS})
        check("C0 work2/config = the 2 new lists + 4 other LSEG lists byte-identical", cfgs == want, cfgs)
        check("C0 the job's new lists = the repo lists (tools/bbgq/untouched_markets.csv, tools/lseg/lseg_untouched.csv)",
              sha(os.path.join(BBGQ, "untouched_markets.csv")) == J.NEW_LIST_SHA["untouched_markets.csv"] and
              sha(os.path.join(LSEGD, "lseg_untouched.csv")) == J.NEW_LIST_SHA["lseg_untouched.csv"] and
              open(FROZEN_BBG, "rb").read() + J.ADDED_LINES["untouched_markets.csv"].encode() ==
              open(os.path.join(BBGQ, "untouched_markets.csv"), "rb").read(), "")
        check("C0 old store byte-identical (every file incl. tables, modification times)", tree_hash(work) == before,
              "")
        check("C0 lib unchanged, no __pycache__ written there", tree_hash(os.path.join(loc, "lib")) == lib_before and
              not os.path.exists(os.path.join(loc, "lib", "__pycache__")), "")
        check("C0 no Panel built, no table read", not panel_calls and not pickle_reads, (panel_calls, pickle_reads))
        check("C0 work2 holds bbg, lseg, config and no sealed_access.log",
              sorted(os.listdir(w2)) == ["bbg", "config", "lseg"] and
              not any(os.path.exists(os.path.join(w2, s, "sealed_access.log")) for s in ("bbg", "lseg")), "")
        leaked = [v for v in VALUES if v in txt]
        check("C0 no mock value in the report", not leaked, leaked[:5])
        # independent check of the job's G7 claim: catalogs differ only in the flag columns of those rows
        for st, n in (("bbg", 18), ("lseg", 3)):
            o = list(csv.DictReader(open(os.path.join(work, st, "catalog.csv"), encoding="utf-8")))
            nw = list(csv.DictReader(open(os.path.join(w2, st, "catalog.csv"), encoding="utf-8")))
            diff = [(a, b) for a, b in zip(o, nw) if a != b]
            only = all({k for k in a if a[k] != b[k]} <= {"untouched", "untouched_reason"} for a, b in diff)
            check("C0 %s catalogs (test's own read): %d rows differ, only in the flag columns" % (st, n),
                  len(o) == len(nw) and len(diff) == n and only, len(diff))
        bm = json.load(open(os.path.join(w2, "bbg", "manifest.json")))
        lm = json.load(open(os.path.join(w2, "lseg", "manifest.json")))
        check("C0 VERDICT prints the new lock ids = lock_id_of(new manifests); LOCKMETA lines are JSON",
              ("lock v3 %s" % bbgdata.lock_id_of(bm)) in txt and ("lock v6 %s" % lsegdata.lock_id_of(lm)) in txt and
              all(json.loads(l.split(" | ", 2)[2])["lock_id"] for l in L0 if l.startswith("LOCKMETA")) and
              sum(l.startswith("LOCKMETA") for l in L0) == 2, "")

        # ---------------------------------------------------------------- C1 refusals
        print("C1 refusals")
        loc = fresh(base, tmp, "c1a")
        open(os.path.join(loc, "lib", "bbgdata.py"), "a").write("\n")
        L = run(loc, REG, bbg_dir, dirs)
        check("C1a reader sha256 changed -> REFUSED, nothing written", any(l.startswith("REFUSED | reader bbgdata.py")
                                                                           for l in L) and
              not os.path.exists(os.path.join(loc, "work2")), L[-3:])
        loc = fresh(base, tmp, "c1b")
        shutil.copy(os.path.join(BBGQ, "untouched_markets.csv"), os.path.join(loc, "lib", "untouched_markets.csv"))
        L = run(loc, REG, bbg_dir, dirs)
        check("C1b lib list is not the old list -> REFUSED (the lib copies must stay at the old hashes)",
              any("is not the old list" in l for l in L) and not os.path.exists(os.path.join(loc, "work2")), L[-3:])
        loc = fresh(base, tmp, "c1c")
        os.makedirs(os.path.join(loc, "work2"))
        L = run(loc, REG, bbg_dir, dirs)
        check("C1c work2 present -> REFUSED", any("work2 exists already" in l for l in L) and
              os.listdir(os.path.join(loc, "work2")) == [], L[-3:])
        loc = fresh(base, tmp, "c1d")
        open(os.path.join(loc, "work", "bbg", "LOCK"), "w").write("0" * 64 + "\n")
        L = run(loc, REG, bbg_dir, dirs)
        check("C1d old Bloomberg LOCK not registered -> Bloomberg NOT BUILT, LSEG built and PASS",
              any(l.startswith("REFUSED | Bloomberg") for l in L) and
              any(l.startswith("VERDICT | Bloomberg | NOT BUILT") for l in L) and
              any(l.startswith("VERDICT | LSEG | ALL GATES PASS") for l in L) and
              not os.path.exists(os.path.join(loc, "work2", "bbg")), [l for l in L if "VERDICT" in l or "REFUSED" in l])
        loc = fresh(base, tmp, "c1e")
        L = run(loc, dict(REG, bbg=dict(REG["bbg"], old_lock="1" * 64), lseg=dict(REG["lseg"], old_lock="2" * 64)),
                bbg_dir, dirs)
        check("C1e both old locks unregistered -> nothing written", any("both stores refused" in l for l in L) and
              not os.path.exists(os.path.join(loc, "work2")), L[-3:])

        # ---------------------------------------------------------------- one fault per gate
        print("planted faults")
        loc = fresh(base, tmp, "g1")
        mp = os.path.join(loc, "work", "bbg", "manifest.json")
        m = json.load(open(mp))
        m["code_sha256"] = "0" * 64                              # not in the lock id
        json.dump(m, open(mp, "w"), indent=1, sort_keys=True)
        ok, d = only_fail(run(loc, REG, bbg_dir, dirs), "Bloomberg", {"G1"})
        check("G1 old manifest's code_sha256 differs -> G1 FAIL only", ok, d)

        loc = fresh(base, tmp, "g2a")
        bdir2 = os.path.join(tmp, "bbg_files_mtime")
        shutil.copytree(bbg_dir, bdir2)
        p3 = os.path.join(bdir2, "3_mock_bloomberg.xlsx")
        os.utime(p3, (1.7e9, 1.7e9))
        L = run(loc, REG, bdir2, dirs)
        check("G2 an mtime-only change -> G2 PASS with an MTIME information line",
              gate(L, "G2", "Bloomberg") == "PASS" and any(l.startswith("MTIME | Bloomberg | 3") for l in L) and
              any(l.startswith("VERDICT | Bloomberg | ALL GATES PASS") for l in L), [l for l in L if "G2" in l])
        loc = fresh(base, tmp, "g2b")
        bdir3 = os.path.join(tmp, "bbg_files_changed")
        os.makedirs(bdir3)
        write_bbg(bdir3, change=("TY1 Comdty", "PX_LAST"))
        L = run(loc, REG, bdir3, dirs)
        check("G2 a workbook changed (one cell) -> G2 FAIL, DIFF line names the key, Bloomberg not registrable",
              gate(L, "G2", "Bloomberg") == "FAIL" and any(l.startswith("G2 DIFF | Bloomberg | 3") for l in L) and
              any(l.startswith("VERDICT | Bloomberg | NOT REGISTRABLE") for l in L), [l for l in L if "G" in l][:12])
        loc = fresh(base, tmp, "g2c")
        e1, e2 = os.path.join(tmp, "lp_changed"), os.path.join(tmp, "li_changed")
        os.makedirs(e1)
        os.makedirs(e2)
        write_lseg(e1, e2, change="CLc1")
        L = run(loc, REG, bbg_dir, [e1, e2])
        check("G2 an LSEG workbook changed -> LSEG G2 FAIL", gate(L, "G2", "LSEG") == "FAIL" and
              any(l.startswith("VERDICT | LSEG | NOT REGISTRABLE") for l in L), [l for l in L if "LSEG" in l][:6])

        loc = fresh(base, tmp, "g3")
        osd = bbgdata.SEAL_DATE
        bbgdata.SEAL_DATE = pd.Timestamp("2009-12-31")
        try:
            L = run(loc, REG, bbg_dir, dirs)
        finally:
            bbgdata.SEAL_DATE = osd
        check("G3 a different seal date -> G3 FAIL", gate(L, "G3", "Bloomberg") == "FAIL" and
              any(l.startswith("VERDICT | Bloomberg | NOT REGISTRABLE") for l in L), gates_of(L, "Bloomberg"))

        loc = fresh(base, tmp, "g4")
        open(os.path.join(loc, "lib", "lseg_roots.csv"), "a").write("# planted comment line\n")
        ok, d = only_fail(run(loc, REG, bbg_dir, dirs), "LSEG", {"G4", "G10"})
        check("G4 another LSEG config list differs -> G4 (and G10) FAIL only", ok, d)

        loc = fresh(base, tmp, "g5")
        reg = copy.deepcopy(REG)

        def plant_table(m):
            m["tables"]["design/monthly.pkl"]["content_sha256"] = "a" * 64
        reseal(os.path.join(loc, "work", "bbg"), bbgdata, reg, "bbg", mutate=plant_table)
        ok, d = only_fail(run(loc, reg, bbg_dir, dirs), "Bloomberg", {"G5", "G10"})
        check("G5 a table's content differs (one cell) -> G5 (and G10) FAIL only", ok, d)

        loc = fresh(base, tmp, "g6")
        reg = copy.deepcopy(REG)
        root = os.path.join(loc, "work", "bbg")
        b, n = edit_catalog(root, lambda r: r["ticker"] == "CL2 Comdty", drop=True)
        reseal(root, bbgdata, reg, "bbg", b, n)
        L = run(loc, reg, bbg_dir, dirs)
        check("G6 a catalog row missing -> G6 FAIL, G7 not run", gate(L, "G6", "Bloomberg") == "FAIL" and
              gate(L, "G7", "Bloomberg") == "FAIL" and any("G7 | Bloomberg | FAIL | not run" in l for l in L),
              gates_of(L, "Bloomberg"))

        loc = fresh(base, tmp, "g7a")
        reg = copy.deepcopy(REG)
        root = os.path.join(loc, "work", "bbg")
        b, n = edit_catalog(root, lambda r: r["ticker"] == "TY1 Comdty", {"label": "SECRET LABEL 4711"})
        reseal(root, bbgdata, reg, "bbg", b, n)
        L = run(loc, reg, bbg_dir, dirs)
        ok, d = only_fail(L, "Bloomberg", {"G7"})
        check("G7 a non-flag column differs -> G7 FAIL, the column is named, its content never printed",
              ok and any(l.startswith("COLUMN | Bloomberg | 3|RatesFutExtra|TY1 Comdty|PX_LAST|ok") and "label" in l
                         for l in L) and "SECRET" not in "\n".join(L) and "4711" not in "\n".join(L), d)

        loc = fresh(base, tmp, "g7b")
        reg = copy.deepcopy(REG)
        root = os.path.join(loc, "work", "bbg")
        b, n = edit_catalog(root, lambda r: r["ticker"] == "GVSK10YR Index", {"untouched": "0", "untouched_reason": ""})
        reseal(root, bbgdata, reg, "bbg", b, n)
        L = run(loc, reg, bbg_dir, dirs)
        check("G7 an extra row goes 0 -> 1 (outside the added tickers) -> G7 FAIL, NOT EXPECTED line",
              gate(L, "G7", "Bloomberg") == "FAIL" and
              any(l.startswith("CHANGED | Bloomberg | 3|YieldsExtra|GVSK10YR Index") and "NOT EXPECTED" in l
                  for l in L), [l for l in L if "G7" in l or "CHANGED" in l][:4])

        loc = fresh(base, tmp, "g7c")
        reg = copy.deepcopy(REG)
        root = os.path.join(loc, "work", "bbg")
        b, n = edit_catalog(root, lambda r: r["ticker"] == "TY1 Comdty", {"untouched": "1", "untouched_reason": "x"})
        reseal(root, bbgdata, reg, "bbg", b, n)
        L = run(loc, reg, bbg_dir, dirs)
        check("G7 a flag removed (1 -> 0) -> G7 FAIL, REMOVED line", gate(L, "G7", "Bloomberg") == "FAIL" and
              any(l.startswith("REMOVED | Bloomberg | 3|RatesFutExtra|TY1 Comdty") for l in L),
              [l for l in L if "G7" in l][:3])

        loc = fresh(base, tmp, "g7d")
        reg = copy.deepcopy(REG)
        root = os.path.join(loc, "work", "lseg")
        b, n = edit_catalog(root, lambda r: r["code"] == "CLc1", {"untouched": "1", "untouched_reason": "x"})
        reseal(root, lsegdata, reg, "lseg", b, n)
        L = run(loc, reg, bbg_dir, dirs)
        check("G7 LSEG flag removed -> LSEG G7 FAIL, REMOVED line (file|fn|code|field|per|status)",
              gate(L, "G7", "LSEG") == "FAIL" and any(l.startswith("REMOVED | LSEG | L8|HP|CLc1|CLOSE|M|ok")
                                                      for l in L), [l for l in L if "LSEG" in l][:8])
        loc = fresh(base, tmp, "g7e")
        reg = copy.deepcopy(REG)
        root = os.path.join(loc, "work", "lseg")
        b, n = edit_catalog(root, lambda r: r["code"] == "KTBc1", {"untouched": "1", "untouched_reason":
                                                                    J.KR_PATTERN_REASON})
        reseal(root, lsegdata, reg, "lseg", b, n)
        L = run(loc, reg, bbg_dir, dirs)
        check("G7 LSEG: an expected code already flagged (2 rows change, not 3) -> G7 FAIL, NOT CHANGED line",
              gate(L, "G7", "LSEG") == "FAIL" and any(l.startswith("NOT CHANGED | LSEG | L8|HP|KTBc1") for l in L),
              [l for l in L if "G7" in l or "CHANGED" in l][:6])

        loc = fresh(base, tmp, "g8")
        mp = os.path.join(loc, "work", "bbg", "manifest.json")
        m = json.load(open(mp))
        m["counts"]["blocks"] += 1                              # counts are not in the lock id
        json.dump(m, open(mp, "w"), indent=1, sort_keys=True)
        ok, d = only_fail(run(loc, REG, bbg_dir, dirs), "Bloomberg", {"G8"})
        check("G8 a count differs -> G8 FAIL only", ok, d)
        loc = fresh(base, tmp, "g8b")
        reg = copy.deepcopy(REG)
        reg["lseg"]["untouched_series"] = (reg["lseg"]["untouched_series"][0], reg["lseg"]["untouched_series"][1] + 1)
        ok, d = only_fail(run(loc, reg, bbg_dir, dirs), "LSEG", {"G8"})
        check("G8 untouched_series not the registered figure -> G8 FAIL only", ok, d)

        loc = fresh(base, tmp, "g9")
        mp = os.path.join(loc, "work", "lseg", "manifest.json")
        m = json.load(open(mp))
        m["warnings"] = sorted(m["warnings"] + ["planted warning"])
        json.dump(m, open(mp, "w"), indent=1, sort_keys=True)
        ok, d = only_fail(run(loc, REG, bbg_dir, dirs), "LSEG", {"G9"})
        check("G9 warnings differ -> G9 FAIL only", ok, d)

        def wrapped(mod, after):
            real = mod.build

            def w(*a, **k):
                rep = real(*a, **k)
                after(a[1])
                return rep
            return real, w

        loc = fresh(base, tmp, "g10")
        real, w = wrapped(bbgdata, lambda w2: open(os.path.join(w2, "bbg", "LOCK"), "w").write("0" * 64 + "\n"))
        bbgdata.build = w
        try:
            ok, d = only_fail(run(loc, REG, bbg_dir, dirs), "Bloomberg", {"G10"})
        finally:
            bbgdata.build = real
        check("G10 the new LOCK file is not lock_id_of(new manifest) -> G10 FAIL only", ok, d)

        loc = fresh(base, tmp, "g11")

        def tamper(w2):
            p = os.path.join(w2, "lseg", "lock.json")
            lj = json.load(open(p))
            k = sorted(lj["series"])[0]
            lj["series"][k][2] += 1
            json.dump(lj, open(p, "w"))
        real, w = wrapped(lsegdata, tamper)
        lsegdata.build = w
        try:
            ok, d = only_fail(run(loc, REG, bbg_dir, dirs), "LSEG", {"G11"})
        finally:
            lsegdata.build = real
        check("G11 lock.json series differ from LOCK_LSEG_v5 -> G11 FAIL only", ok, d)
        loc = fresh(base, tmp, "g11b")
        reg = copy.deepcopy(REG)
        reg["lseg"]["lock_series_sha"] = "b" * 64
        ok, d = only_fail(run(loc, reg, bbg_dir, dirs), "LSEG", {"G11"})
        check("G11 series not the registered LOCK_LSEG_v5 hash -> G11 FAIL only", ok, d)
        loc = fresh(base, tmp, "g11c")

        def log_line(w2):
            p = os.path.join(os.path.dirname(w2), "work", "bbg", "sealed_access.log")
            fd = os.open(p, os.O_WRONLY | os.O_APPEND)           # os.open: not covered by the guard
            os.write(fd, b"planted access\n")
            os.close(fd)
        real, w = wrapped(bbgdata, log_line)
        bbgdata.build = w
        try:
            ok, d = only_fail(run(loc, REG, bbg_dir, dirs), "Bloomberg", {"G11", "RO"})
        finally:
            bbgdata.build = real
        check("G11 old sealed_access.log changed during the run -> G11 and RO FAIL", ok, d)

        loc = fresh(base, tmp, "guard1")

        def read_table(w2):
            open(os.path.join(os.path.dirname(w2), "work", "bbg", "design", "monthly.pkl"), "rb").read(10)
        real, w = wrapped(bbgdata, read_table)
        bbgdata.build = w
        try:
            L = run(loc, REG, bbg_dir, dirs)
        finally:
            bbgdata.build = real
        check("GUARD a read of an old table during the run -> BUILD FAILED GuardError, GUARD line, RO FAIL, "
              "Bloomberg not registrable", any(l.startswith("BUILD FAILED | Bloomberg | GuardError") for l in L) and
              any(l.startswith("GUARD | Bloomberg") for l in L) and gate(L, "RO", "Bloomberg") == "FAIL" and
              any(l.startswith("VERDICT | Bloomberg | NOT REGISTRABLE") for l in L) and
              any(l.startswith("VERDICT | LSEG | ALL GATES PASS") for l in L), [l for l in L if "|" in l][-8:])
        loc = fresh(base, tmp, "guard2")

        def read_new_table(w2):
            pd.read_pickle(os.path.join(w2, "lseg", "design", "long.pkl"))
        real, w = wrapped(lsegdata, read_new_table)
        lsegdata.build = w
        try:
            L = run(loc, REG, bbg_dir, dirs)
        finally:
            lsegdata.build = real
        check("GUARD a read of a NEW table (work2) -> BUILD FAILED GuardError for LSEG",
              any(l.startswith("BUILD FAILED | LSEG | GuardError") for l in L) and
              any(l.startswith("VERDICT | LSEG | NOT REGISTRABLE") for l in L), [l for l in L if "LSEG" in l][-4:])
        loc = fresh(base, tmp, "guard3")

        def write_old(w2):
            open(os.path.join(os.path.dirname(w2), "work", "lseg", "planted.txt"), "w").write("x")
        real, w = wrapped(lsegdata, write_old)
        lsegdata.build = w
        try:
            L = run(loc, REG, bbg_dir, dirs)
        finally:
            lsegdata.build = real
        check("GUARD a write under local/work -> refused (BUILD FAILED GuardError), nothing written there",
              any(l.startswith("BUILD FAILED | LSEG | GuardError") for l in L) and
              not os.path.exists(os.path.join(loc, "work", "lseg", "planted.txt")), [l for l in L if "LSEG" in l][-4:])

        loc = fresh(base, tmp, "ro")

        def touch(w2):
            p = os.path.join(os.path.dirname(w2), "work", "bbg", "design", "daily.pkl")
            os.utime(p, (1.6e9, 1.6e9))
        real, w = wrapped(bbgdata, touch)
        bbgdata.build = w
        try:
            ok, d = only_fail(run(loc, REG, bbg_dir, dirs), "Bloomberg", {"RO"})
        finally:
            bbgdata.build = real
        check("RO an old table's modification time changed -> RO FAIL only", ok, d)

        # ---------------------------------------------------------------- S1 of the code check (five test additions)
        print("S1 five test additions (docs/research/b3/CHECK_SEAL_CODE.md section 9)")
        # S1a G2: the old manifest's workbook sha256 alone changed (size equal), resealed -> G2 compares sha256, not size
        loc = fresh(base, tmp, "s1a")
        reg = copy.deepcopy(REG)

        def plant_wb(m):
            k = sorted(m["workbooks"])[0]
            m["workbooks"][k]["sha256"] = "b" * 64                     # size unchanged
        reseal(os.path.join(loc, "work", "bbg"), bbgdata, reg, "bbg", mutate=plant_wb)
        L = run(loc, reg, bbg_dir, dirs)
        ok, d = only_fail(L, "Bloomberg", {"G2", "G10"})
        check("S1a G2 a workbook of equal size with another sha256 -> G2 (and G10) FAIL, DIFF line", ok and
              any(l.startswith("G2 DIFF | Bloomberg") for l in L), d)
        # S1b G6: a key swap between two catalog rows (same counts, same set of keys) -> G6 FAIL
        loc = fresh(base, tmp, "s1b")
        reg = copy.deepcopy(REG)
        root = os.path.join(loc, "work", "bbg")
        rows_ = list(csv.DictReader(open(os.path.join(root, "catalog.csv"), newline="", encoding="utf-8")))
        ia = next(i for i, r in enumerate(rows_) if r["ticker"] == "TY1 Comdty")
        ib = next(i for i, r in enumerate(rows_) if r["ticker"] == "CL2 Comdty")
        ta, tb = rows_[ia]["ticker"], rows_[ib]["ticker"]
        rows_[ia]["ticker"], rows_[ib]["ticker"] = tb, ta
        buf = io.StringIO()
        wr = csv.DictWriter(buf, fieldnames=list(rows_[0].keys()), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows_)
        b = buf.getvalue().encode("utf-8")
        open(os.path.join(root, "catalog.csv"), "wb").write(b)
        reseal(root, bbgdata, reg, "bbg", b, len(rows_))
        L = run(loc, reg, bbg_dir, dirs)
        check("S1b G6 two catalog rows with their tickers swapped -> G6 FAIL, Bloomberg not registrable",
              gate(L, "G6", "Bloomberg") == "FAIL" and
              any(l.startswith("VERDICT | Bloomberg | NOT REGISTRABLE") for l in L), gates_of(L, "Bloomberg"))

        # S1c G7: a wrong reason on an expected row (written into the NEW catalog after the reader's build), both stores
        def wrong_reason(st, match):
            def after(w2):
                root2 = os.path.join(w2, st)
                p2 = os.path.join(root2, "catalog.csv")
                rr = list(csv.DictReader(open(p2, newline="", encoding="utf-8")))
                for r in rr:
                    if match(r):
                        r["untouched_reason"] = "planted wrong reason (not the registered line)"
                buf2 = io.StringIO()
                w3 = csv.DictWriter(buf2, fieldnames=list(rr[0].keys()), lineterminator="\n")
                w3.writeheader()
                w3.writerows(rr)
                b2 = buf2.getvalue().encode("utf-8")
                open(p2, "wb").write(b2)
                mp2 = os.path.join(root2, "manifest.json")
                m2 = json.load(open(mp2))
                m2["catalog"]["sha256"] = hashlib.sha256(b2).hexdigest()
                json.dump(m2, open(mp2, "w"), indent=1, sort_keys=True)
                mod = bbgdata if st == "bbg" else lsegdata
                open(os.path.join(root2, "LOCK"), "w").write(mod.lock_id_of(m2) + "\n")
            return after
        for st, mod, store, match in (("bbg", bbgdata, "Bloomberg", lambda r: r.get("ticker") == "KE1 Comdty"),
                                      ("lseg", lsegdata, "LSEG", lambda r: r.get("code") == "KTBc1")):
            loc = fresh(base, tmp, "s1c_" + st)
            real, w = wrapped(mod, wrong_reason(st, match))
            mod.build = w
            try:
                L = run(loc, REG, bbg_dir, dirs)
            finally:
                mod.build = real
            ok, d = only_fail(L, store, {"G7"})
            check("S1c G7 %s: a wrong reason on an expected row -> G7 FAIL only, the row marked NOT EXPECTED" % store,
                  ok and any(l.startswith("CHANGED | %s" % store) and l.endswith("NOT EXPECTED") for l in L), d)
        # S1d G9: one warning replaced by another (same count): old store + 'planted warning A', new store + 'planted
        # warning B' (written after the reader's build; warnings are not in the lock id) -> G9 FAIL
        loc = fresh(base, tmp, "s1d")
        mp = os.path.join(loc, "work", "lseg", "manifest.json")
        m = json.load(open(mp))
        n_w = len(m["warnings"]) + 1
        m["warnings"] = sorted(m["warnings"] + ["planted warning A"])
        json.dump(m, open(mp, "w"), indent=1, sort_keys=True)

        def other_warning(w2):
            mp2 = os.path.join(w2, "lseg", "manifest.json")
            m2 = json.load(open(mp2))
            m2["warnings"] = sorted(m2["warnings"] + ["planted warning B"])
            json.dump(m2, open(mp2, "w"), indent=1, sort_keys=True)
        real, w = wrapped(lsegdata, other_warning)
        lsegdata.build = w
        try:
            L = run(loc, REG, bbg_dir, dirs)
        finally:
            lsegdata.build = real
        ok, d = only_fail(L, "LSEG", {"G9"})
        check("S1d G9 one warning replaced by another (count %d on both sides) -> G9 FAIL only" % n_w, ok and any(
            l.startswith("G9 | LSEG | FAIL | warnings new %d / old %d" % (n_w, n_w)) for l in L), d)
        # S1e the job's REG figures = the entry and the lock files (old lock ids, counts, rows, v5 canonical hashes)
        lv2 = json.load(open(os.path.join(REPO, "docs", "research", "bbg", "LOCK_v2.json")))
        lv3 = json.load(open(os.path.join(REPO, "docs", "research", "bbg", "LOCK_v3.json")))
        lv5 = json.load(open(os.path.join(REPO, "docs", "research", "lseg", "LOCK_LSEG_v5.json")))
        lv6 = json.load(open(os.path.join(REPO, "docs", "research", "lseg", "LOCK_LSEG_v6.json")))
        R0 = J.REG
        figs = {
            "bbg old lock = LOCK_v2": R0["bbg"]["old_lock"] == lv2["lock_id"] == lv3["previous_lock_id"],
            "lseg old lock = LOCK_LSEG_v5": R0["lseg"]["old_lock"] == lv5["lock_id"] == lv6["previous_lock_id"],
            "bbg untouched_series 152 -> 169": R0["bbg"]["untouched_series"] == (152, 169) ==
            (lv2["counts"]["untouched_series"], lv3["counts"]["untouched_series"]),
            "bbg tickers / listed 283": R0["bbg"]["untouched_tickers_new"] == R0["bbg"]["untouched_listed_new"] == 283 ==
            lv3["counts"]["untouched_tickers"] == lv3["counts"]["untouched_listed"],
            "lseg untouched_series 269 -> 271": R0["lseg"]["untouched_series"] == (269, 271) ==
            (lv5["counts"]["untouched_series"], lv6["counts"]["untouched_series"]),
            "changed rows 18 / 3 (entry item 6 G7)": R0["bbg"]["changed_rows"] == 18 and R0["lseg"]["changed_rows"] == 3
            and len(R0["bbg"]["added"]) == 14 and len(R0["lseg"]["added"]) == 3,
            "v5 series 4,608 and canonical hashes": R0["lseg"]["lock_series_n"] == len(lv5["series"]) == 4608 and
            R0["lseg"]["lock_series_sha"] == J.canon_sha(lv5["series"]) and
            R0["lseg"]["lock_tables_sha"] == J.canon_sha(lv5["tables"]),
            "entry figures 12 / 34 (35 slip) workbooks, 5 / 4 tables, 4,210 / 5,104 rows":
            len(lv2["workbooks"]) == R0["bbg"]["entry_workbooks"] == 12 and len(lv5["workbooks"]) == 34 and
            R0["lseg"]["entry_workbooks"] == 35 and len(lv2["tables"]) == R0["bbg"]["entry_tables"] and
            len(lv5["tables"]) == R0["lseg"]["entry_tables"] and lv2["catalog"]["rows"] == R0["bbg"]["entry_catalog_rows"]
            and lv5["counts"]["expected_series"] == R0["lseg"]["entry_catalog_rows"],
            "new list hashes = LOCK_v3 / LOCK_LSEG_v6 config": J.NEW_LIST_SHA["untouched_markets.csv"] ==
            lv3["config"]["untouched_markets.csv"] and J.NEW_LIST_SHA["lseg_untouched.csv"] ==
            lv6["config"]["lseg_untouched.csv"],
            "old list hashes = LOCK_v2 / LOCK_LSEG_v5 config": J.OLD_LIST_SHA["untouched_markets.csv"] ==
            lv2["config"]["untouched_markets.csv"] and J.OLD_LIST_SHA["lseg_untouched.csv"] ==
            lv5["config"]["lseg_untouched.csv"]}
        check("S1e REG figures of the job = the entry and the lock files (%d groups)" % len(figs), all(figs.values()),
              [k for k, v in figs.items() if not v])

        # ---------------------------------------------------------------- R runner form
        print("R runner form")
        env = dict(os.environ, BBG_WORK="", BBG_DIR=bbg_dir, LSEG_DIRS=";".join(dirs), PYTHONPATH="")
        loc = fresh(base, tmp, "r1")
        shutil.copy(JOB, os.path.join(loc, "jobs"))
        env["BBG_WORK"] = os.path.join(loc, "work")
        p = subprocess.run([sys.executable, os.path.join("jobs", "seal_rebuild_v1.py")], cwd=loc, env=env,
                           capture_output=True, text=True, timeout=900)
        check("R1 as queued (registered lock ids) on mock stores -> both REFUSED, nothing written, exit 0, empty stderr",
              p.returncode == 0 and p.stderr == "" and "REFUSED | Bloomberg | old LOCK" in p.stdout and
              "REFUSED | LSEG | old LOCK" in p.stdout and "both stores refused" in p.stdout and
              ("job sha256 %s" % sha(JOB)) in p.stdout and not os.path.exists(os.path.join(loc, "work2")),
              (p.stdout[-600:], p.stderr[-600:]))
        loc = fresh(base, tmp, "r2")
        src = open(JOB, encoding="utf-8").read()
        src = src.replace('\nif __name__ == "__main__":',
                          '\nREG = json.loads(%r)\nif __name__ == "__main__":' % json.dumps(REG))
        open(os.path.join(loc, "jobs", "seal_rebuild_v1.py"), "w", encoding="utf-8").write(src)
        env["BBG_WORK"] = os.path.join(loc, "work")
        p = subprocess.run([sys.executable, os.path.join("jobs", "seal_rebuild_v1.py")], cwd=loc, env=env,
                           capture_output=True, text=True, timeout=900)
        out = p.stdout
        check("R2 runner form with the mock ids -> both stores ALL GATES PASS, SUMMARY PASS PASS, END line",
              p.returncode == 0 and "VERDICT | Bloomberg | ALL GATES PASS" in out and
              "VERDICT | LSEG | ALL GATES PASS" in out and "SUMMARY | Bloomberg PASS | LSEG PASS" in out and
              "=== END ===" in out and not os.path.exists(os.path.join(loc, "lib", "__pycache__")),
              (out[-800:], p.stderr[-800:]))
        check("R2 no mock value in the runner report", not [v for v in VALUES if v in out], "")
        check("base old store never changed by any case", tree_hash(os.path.join(base, "work")) == base_work_hash, "")
        if keep:
            open(os.path.join(tmp, "seal_rebuild_report_c0.txt"), "w").write("\n".join(L0))
            open(os.path.join(tmp, "seal_rebuild_report_r2.txt"), "w").write(out)
            print("kept:", tmp)
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)
    print("SEAL REBUILD SMOKE OK" if not FAILS else "SEAL REBUILD SMOKE FAILED: " + ", ".join(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
