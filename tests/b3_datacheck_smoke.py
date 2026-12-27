"""Smoke test for tools/bbgq/jobs/b3_datacheck_v2.py (B3 stage 1 data check; docs/research/b3/STAGE1_DATA_CHECK.md;
version 2 = version 1 with the corrections of docs/research/b3/CHECK_B3_DATACHECK_V1.md).

Everything here is INVENTED: mock Bloomberg workbooks (one block per held-back row of the real registered list
tools/bbgq/untouched_markets.csv, plus the support rows and two Korea bond futures) are built into a real bbgdata
catalog with bbgdata.build; the LSEG side is a mock catalog / manifest / LOCK / long tables written directly in the
lsegdata layout. No licensed data. Checks:
  T1  counts and dates equal the generation parameters; planted states (short, gap, invalid, absent, copy group, label
      mismatch, guessed ticker, daily, LSEG wrong series / copy / invalid / missing flag / short / duplicate rows)
  T2  rule words, REPLACE, SUPPORT, EXTRA (split, S9), NOTE lines; the 45 markets; every registered row reported
  T3  planted values refused (cells, META values, wider decimal scan S1, a float in a count or a note)
  T4  seal: only the metadata files are opened, no table, no Panel, no write, sealed_access.log unchanged; a planted
      sealed read gives one NOT COMPLETE line
  T5  locks: MISMATCH / AS REGISTERED / catalog edited
  T6  the job as the PC runner runs it; with pandas / numpy made unimportable it still completes (S7)
  M1  commodity value = n/a;  M2 far point per root (FARPOINT lines, far_long, a planted cocoa case);
  M3  fail closed: one line per missing or malformed input, nothing echoed; JOB ERROR line for other errors;
  M4  no presence pass in the code, an inherited B3_PRESENCE changes nothing;
  S1  free-text routes (source, file, EXTRA names) withheld unless they have the expected shape;
  S2  count bounds;  S3 forward route = new code;  S4 guess / no licensed words;  S5 seal warnings by code
  N   seal entry 2026-12-22 (gm/CHANGES.md first entry, item 4): every case above runs with the FROZEN old lists
      (tests/data/untouched_markets_lockv2.csv, tests/data/lseg_untouched_lockv5.csv = what lock v2 / v5 and the PC lib
      hold, the lists v2 was checked with); N1-N5 run the same job on stores built with the NEW repo lists: Korea and
      London cocoa rows flag yes, the six probes covered, PEN= and HP:LCCc1 still held back, ^BM.. codes of the 19
      markets held back, developed-market BM codes and QC1 Index (OMXS30) not

python3 tests/b3_datacheck_smoke.py [--keep]     prints "B3 DATACHECK SMOKE OK"
"""
import csv
import datetime as dt
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BBGQ = os.path.join(REPO, "tools", "bbgq")
JOB = os.path.join(BBGQ, "jobs", "b3_datacheck_v2.py")
# the lists b3_datacheck_v2 was checked with (= lock v2 / v5 and the PC lib copies); the repo lists are the new ones
FROZEN_BBG = os.path.join(REPO, "tests", "data", "untouched_markets_lockv2.csv")
FROZEN_LSEG = os.path.join(REPO, "tests", "data", "lseg_untouched_lockv5.csv")
NEW_BBG = os.path.join(BBGQ, "untouched_markets.csv")
NEW_LSEG = os.path.join(REPO, "tools", "lseg", "lseg_untouched.csv")
sys.path[:0] = [os.path.join(BBGQ, "lib"), os.path.join(REPO, "tools", "lseg")]
import bbgdata  # noqa: E402
import lsegdata  # noqa: E402


def load_job():
    spec = importlib.util.spec_from_file_location("b3_datacheck_v2", JOB)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


J = load_job()
FAILS = []


def check(name, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "  (%s)" % detail))
    if not cond:
        FAILS.append(name)


def month_ends(y0, m0, n):
    out, y, m = [], y0, m0
    for _ in range(n):
        nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
        out.append(nxt - dt.timedelta(days=1))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def walk(seed, n):
    rng = np.random.default_rng(seed)
    return list(np.round(100 * np.exp(np.cumsum(rng.normal(0, 0.03, n))), 6))


# ------------------------------------------------------------------------------------------------ mock Bloomberg
# default monthly history 1990-01 .. 2026-10 = 442 months (252 to 2010, 190 from 2011)
DEFAULT = (1990, 1, 442)
PLANT = {
    ("1", "Returns", "SPGSCCP Index"): ("short", (2003, 1, 100)),        # 96 to 2010, 4 after -> 100 months, < 120
    ("1", "Returns", "SPGSLHP Index"): ("gap", (1990, 1, 442)),          # 5 months blank (1995-02..1995-06)
    ("1", "Returns", "BCOMSM Index"): ("short", (2006, 1, 60)),          # soybean meal: the only return candidate
    ("3", "YieldsExtra", "RUGE10Y Index"): ("invalid", None),
    ("3", "YieldsExtra", "GSAB10YR Index"): ("absent", None),
    ("1", "Curves", "KW1 Comdty"): ("label", (1990, 1, 442)),
    ("1", "Curves", "CC6 Comdty"): ("short", (2005, 1, 60)),            # M2: cocoa's ~12m points short ...
    ("5", "ComCurve", "CC6 Comdty"): ("short", (2005, 1, 60)),          # ... while CC12 (about 2.4 years) is long
}
KOREA_BBG = [("3", "RatesFutExtra", "KE1 Comdty", "Korea 3y 1st ?"), ("3", "RatesFutExtra", "KAA1 Comdty",
                                                                         "Korea 10y 1st ?")]
COPY_GROUP = [("3", "YieldsExtra", t) for t in ("GTWN10Y Index", "PDSF10YR Index", "GCOL10Y Index",
                                                "CLGB10Y Index", "GRPE10Y Index")]
SUPPORT = [("2", "EconIntl", tk, lab) for tk, lab in J.BBG_CPI.values()] + \
          [("2", "PolicyMoney", tk, lab) for tk, lab in J.BBG_POLICY.values()]
GAP_MONTHS = 5


def bbg_blocks(list_path=FROZEN_BBG, extra=()):
    rows = list(csv.DictReader(open(list_path, newline="", encoding="utf-8")))
    blocks = {}
    for r in rows:
        blocks.setdefault((r["file"], r["sheet"]), []).append((r["ticker"], r["label"]))
    for f, s, tk, lab in SUPPORT + KOREA_BBG + list(extra):
        if tk not in [t for t, _ in blocks.get((f, s), [])]:     # the new list holds KE1 / KAA1 itself
            blocks.setdefault((f, s), []).append((tk, lab))
    return blocks


def truth_for(f, s, tk):
    """-> (kind, (y0, m0, n) or None) for a monthly block."""
    if (f, s, tk) in PLANT:
        return PLANT[(f, s, tk)]
    if (f, s, tk) in COPY_GROUP:
        return ("copy", DEFAULT)
    return ("normal", DEFAULT)


def write_bbg(bbg_dir, list_path=FROZEN_BBG, extra=()):
    daily_days = pd.bdate_range("2008-01-01", "2012-12-31")
    seed = 0
    copy_vals = walk(999, DEFAULT[2])
    blocks = bbg_blocks(list_path, extra)
    for digit in sorted({f for f, _ in blocks}):
        wb = openpyxl.Workbook()
        wb.remove(wb.active)
        for (f, s), lst in sorted(blocks.items()):
            if f != digit:
                continue
            ws = wb.create_sheet(s)
            col = 1
            for tk, lab in lst:
                kind, par = truth_for(f, s, tk)
                if kind == "absent":
                    continue
                seed += 1
                lab_w = "Wrong label" if kind == "label" else lab
                ws.cell(2, col, lab_w)
                ws.cell(3, col, tk)
                ws.cell(4, col, "date")
                ws.cell(4, col + 1, "PX_LAST")
                if s.startswith("Daily"):
                    vals = walk(seed, len(daily_days))
                    for i, d in enumerate(daily_days):
                        ws.cell(5 + i, col, d.to_pydatetime())
                        ws.cell(5 + i, col + 1, float(vals[i]))
                elif kind == "invalid":
                    ws.cell(5, col, dt.datetime(1990, 1, 31))
                    ws.cell(5, col + 1, "#N/A Invalid Security")
                else:
                    y0, m0, n = par
                    dates = month_ends(y0, m0, n)
                    vals = copy_vals if kind == "copy" else walk(seed, n)
                    for i, d in enumerate(dates):
                        ws.cell(5 + i, col, dt.datetime(d.year, d.month, d.day))
                        if kind == "gap" and dt.date(1995, 2, 1) <= d <= dt.date(1995, 6, 30):
                            continue
                        ws.cell(5 + i, col + 1, float(vals[i]))
                col += 3
        wb.save(os.path.join(bbg_dir, "%s_mock_bloomberg.xlsx" % digit))


# ------------------------------------------------------------------------------------------------ mock LSEG
LSEG_PLANT = {"M|HP:CCc6|CLOSE": "wrong-series", "M|RH:TRY3M=|BID": "copy", "M|RH:HUF3M=|BID": "invalid",
              "M|RH:PEN=|BID": "noflag", "M|DS:GSFCEXR|X": "short"}
LSEG_DUP = "M|RH:CNY=|BID"            # also present as a secondary copy from another file
LSEG_EXTRA = ["M|HP:OJc1|CLOSE", "M|RH:ILS=|BID",       # held back, not among the 45 markets
              "M|HP:KTBc1|CLOSE", "M|HP:10TBc1|CLOSE",  # Korea bond futures: not flagged (S5)
              "M|RH:RUB=|BID", "M|HP:CCc3|CLOSE"]        # RUB (no pattern: not flagged), cocoa c3 (not a candidate)


def lseg_candidate_keys():
    keys = []
    for d in list(J.LSEG_COMMOD.values()) + list(J.LSEG_FX.values()):
        for ks in d.values():
            keys += ks
    return keys + list(J.LSEG_CPI.values())


def lseg_hist(key):
    """-> (y0, m0, n) monthly or ('D', start, end) daily."""
    if key.startswith("D|"):
        return ("D", "2008-01-01", "2012-12-31")
    if LSEG_PLANT.get(key) == "short":
        return (2002, 1, 108)                      # 108 months: < 120
    return (1985, 1, 502)                          # 1985-01 .. 2026-10: 312 to 2010, 190 after


def write_lseg(work, pat_path=FROZEN_LSEG, extra=(), empty=(), plants=True):
    """Mock LSEG store; the held-back flag of each row = the patterns of pat_path (lsegdata's rule). extra: more ok
    rows; empty: rows with status empty (not stored); plants=False drops the planted missing flag of PEN=."""
    root = os.path.join(work, "lseg")
    for d in ("design", "sealed"):
        os.makedirs(os.path.join(root, d), exist_ok=True)
    cat, longs = [], {"design": [], "sealed": []}
    keys = lseg_candidate_keys() + LSEG_EXTRA + list(extra) + list(empty)
    pats = [re.compile(l.split(",")[0]) for l in open(pat_path) if l.startswith("^")]
    seed = 500
    for key in keys + [LSEG_DUP + "#dup"]:
        dup = key.endswith("#dup")
        k = key.replace("#dup", "")
        per, fc, field = k.split("|")
        fn, code = fc.split(":", 1)
        plant = LSEG_PLANT.get(k) if plants else None
        if k in empty:
            plant = "empty"
        unt = int(any(p.search(lsegdata.norm_code(code)) for p in pats))
        if plant == "noflag":
            unt = 0
        h = lseg_hist(k)
        row = {c: "" for c in lsegdata.CATALOG_COLUMNS}
        row.update({"file": "L8" if dup else "L1a", "sheet": "S", "block": "B1", "fn": fn, "code": code,
                    "field": field, "per": per, "untouched": str(unt), "status": "ok"})
        if plant == "empty":
            row["status"] = "empty"
            cat.append(row)
            continue
        if plant in ("invalid",):
            row["status"] = "invalid"
            cat.append(row)
            continue
        if plant == "wrong-series":
            row["status"], row["wrong_reason"] = "wrong-series", "other contract (mock)"
            cat.append(row)
            continue
        if plant == "copy":
            row["status"], row["copy_group"] = "copy", "3"
            cat.append(row)
            continue
        if h[0] == "D":
            days = [d.date() for d in pd.bdate_range(h[1], h[2])]
        else:
            days = month_ends(*h)
        seed += 1
        vals = walk(seed, len(days))
        sid = "%s:%s|%s" % (fn, code, field) + ("#L8.B1" if dup else "")
        des = [d for d in days if d <= dt.date(2010, 12, 31)]
        row.update({"series_id": sid, "duplicate_of": ("%s:%s|%s" % (fn, code, field)) if dup else "",
                    "first": days[0].isoformat(), "last": days[-1].isoformat(), "n_design": str(len(des)),
                    "n_sealed": str(len(days) - len(des)), "last_design": des[-1].isoformat() if des else ""})
        cat.append(row)
        for d, v in zip(days, vals):
            part = "design" if d <= dt.date(2010, 12, 31) else "sealed"
            longs[part].append((sid, per, pd.Timestamp(d), pd.Timestamp(d), float(v), 0))
    tables = {}
    for part in ("design", "sealed"):
        df = pd.DataFrame(longs[part], columns=["sid", "per", "obs", "key", "value", "hol"])
        p = os.path.join(root, part, "long.pkl")
        df.to_pickle(p)
        tables["%s/long.pkl" % part] = {"content_sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()}
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=lsegdata.CATALOG_COLUMNS, lineterminator="\n")
    w.writeheader()
    for r in cat:
        w.writerow(r)
    cb = buf.getvalue().encode()
    open(os.path.join(root, "catalog.csv"), "wb").write(cb)
    man = {"seal_date": "2010-12-31", "workbooks": {"L1a": {"sha256": "0" * 64, "size": 1}},
           "config": {"lseg_untouched.csv": "mock"}, "tables": tables,
           "catalog": {"file": "catalog.csv", "sha256": hashlib.sha256(cb).hexdigest()}}
    json.dump(man, open(os.path.join(root, "manifest.json"), "w"))
    open(os.path.join(root, "LOCK"), "w").write(J.lock_id_of(man) + "\n")
    return J.lock_id_of(man)


# ------------------------------------------------------------------------------------------------ parsing
COLS = ["market", "class", "kind", "role", "source", "where", "code", "field", "per", "status", "first", "last",
        "months", "to2010", "from2011", "missing", "gap", "identity", "enough", "note"]


def rows_of(lines, kind="ROW"):
    out = []
    for ln in lines:
        p = ln.split(" | ")
        if p[0] == kind:
            out.append(dict(zip(COLS, p[1:])) if kind == "ROW" else p[1:])
    return out


def find(rows, **kw):
    return [r for r in rows if all(r.get(k) == v for k, v in kw.items())]


def tree_hash(d):
    h = {}
    for base, _, files in os.walk(d):
        for f in files:
            p = os.path.join(base, f)
            h[os.path.relpath(p, d)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return h


# ------------------------------------------------------------------------------------------------ helpers for v2
def edit_catalog(work, side, match, changes):
    """Change fields of the catalog rows for which match(row) is true (the manifest is left as is)."""
    p = os.path.join(work, side, "catalog.csv")
    rows = list(csv.DictReader(open(p, newline="", encoding="utf-8")))
    cols = list(rows[0].keys())
    n = 0
    for r in rows:
        if match(r):
            r.update(changes)
            n += 1
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    open(p, "w", encoding="utf-8", newline="").write(buf.getvalue())
    return n


def add_catalog_row(work, side, changes):
    p = os.path.join(work, side, "catalog.csv")
    rows = list(csv.DictReader(open(p, newline="", encoding="utf-8")))
    new = {c: "" for c in rows[0]}
    new.update(changes)
    rows.append(new)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    open(p, "w", encoding="utf-8", newline="").write(buf.getvalue())


def produce_in(local, work=None):
    return J.produce(work or os.path.join(local, "work"), local, "x" * 64, ("bbgdata-mock", "lsegdata-mock"))


def copy_local(local, tmp, name):
    dst = os.path.join(tmp, name)
    shutil.copytree(local, dst)
    return dst


# ------------------------------------------------------------------------------------------------ new lists (seal entry)
NEW_SHA = {"frozen_bbg": "95bce64e4313716abc0297796272db77b4a5ed505c0f90a0f2e553ae92395454",
           "frozen_lseg": "17ec5fb38c2cc3b3f337adac2478d04c100fb949bcbcfe159fd53f26ef705185"}
ADDED_BBG = ["KE1 Comdty", "KAA1 Comdty"] + ["QC%d Comdty" % n for n in range(1, 13)]
NEW_EXTRA_BBG = [("6", "DailyFutures", "QC1 Index", "OMXS30 ?")]          # equity future: must stay visible
NEW_EXTRA_LSEG = ["M|HP:LCCc1|CLOSE", "M|DS:BMKO10Y|X", "M|DS:BMSA10Y|X", "M|RH:RUB3M=|BID", "M|RH:KR10YT=RR|X",
                  "M|DS:BMUS10Y|X", "M|DS:BMJP10Y|X", "M|RH:US10YT=RR|X"]
NEW_EMPTY_LSEG = ["M|HP:LKTBc1|CLOSE"]


def new_lists_cases(tmp):
    """N1-N5: the same job on stores built with the NEW repo lists (names and flags only)."""
    print("N new lists (seal entry 2026-12-22)")
    bbg_dir = os.path.join(tmp, "bbg_files_new")
    local = os.path.join(tmp, "local_new")
    work = os.path.join(local, "work")
    for d in (bbg_dir, os.path.join(local, "lib"), os.path.join(local, "jobs"), work):
        os.makedirs(d, exist_ok=True)
    write_bbg(bbg_dir, NEW_BBG, NEW_EXTRA_BBG)
    bbgdata.build(bbg_dir, work, os.path.join(BBGQ, "live_sources.csv"), NEW_BBG)
    write_lseg(work, NEW_LSEG, NEW_EXTRA_LSEG, NEW_EMPTY_LSEG, plants=False)
    shutil.copy(NEW_BBG, os.path.join(local, "lib", "untouched_markets.csv"))
    shutil.copy(os.path.join(BBGQ, "live_sources.csv"), os.path.join(local, "lib", "live_sources.csv"))
    shutil.copy(NEW_LSEG, os.path.join(local, "lib", "lseg_untouched.csv"))
    shutil.copy(JOB, os.path.join(local, "jobs"))
    bcat = list(csv.DictReader(open(os.path.join(work, "bbg", "catalog.csv"), newline="", encoding="utf-8")))
    got = {}
    for r in bcat:
        got.setdefault(r["ticker"], set()).add(r["untouched"])
    check("N1 BBG catalog (new list): every row of KE1, KAA1, QC1-QC12 Comdty flagged 1; QC1 Index (OMXS30) 0",
          all(got.get(t) == {"1"} for t in ADDED_BBG) and got.get("QC1 Index") == {"0"},
          {t: got.get(t) for t in ADDED_BBG + ["QC1 Index"]})
    lcat = {r["fn"] + ":" + r["code"]: r for r in
            csv.DictReader(open(os.path.join(work, "lseg", "catalog.csv"), newline="", encoding="utf-8"))}
    want = {"HP:KTBc1": "1", "HP:10TBc1": "1", "HP:LKTBc1": "1", "RH:RUB=": "1", "RH:RUB3M=": "1",
            "RH:KR10YT=RR": "1", "DS:BMKO10Y": "1", "DS:BMSA10Y": "1", "RH:PEN=": "1", "HP:LCCc1": "1",
            "DS:BMUS10Y": "0", "DS:BMJP10Y": "0", "RH:US10YT=RR": "0", "RH:EUR=": None}
    seen = {k: (lcat[k]["untouched"] if k in lcat else None) for k in want}
    check("N2 LSEG mock catalog (new patterns): Korea futures (LKTBc1 empty too), RUB, KR10YT=RR, BMKO10Y, BMSA10Y "
          "flagged; PEN= and HP:LCCc1 still flagged; BMUS10Y, BMJP10Y, US10YT=RR not", seen == want, seen)
    lines, code = produce_in(local)
    sw = [l for l in lines if l.startswith("META | seal_warning")]
    check("N3 Korea bond futures named with flag yes (BBG KE1, KAA1; LSEG KTBC1, 10TBC1, LKTBC1 empty row)",
          code == 0 and all(any(x in l and "held-back flag yes" in l for l in sw)
                            for x in ("KE1 Comdty", "KAA1 Comdty", "HP:KTBC1", "HP:10TBC1", "HP:LKTBC1")) and
          not any("held-back flag no" in l for l in sw), sw)
    check("N4 the six pattern probes covered (RUB=, RUB3M=, KR10YT=RR, ZA10YT=RR, KTBC1, 10TBC1)",
          all(any(("pattern check %s covered" % x) in l for l in sw) for x in J.PATTERN_PROBES) and
          not any("NOT covered" in l for l in sw) and len(J.PATTERN_PROBES) == 6, sw)
    check("N5 no LSEG code of the 45 markets left unflagged (no 'not flagged' warning: RUB=, PEN= flagged)",
          not any("not flagged" in l for l in sw), sw)


# ------------------------------------------------------------------------------------------------ main
def main():
    keep = "--keep" in sys.argv
    tmp = tempfile.mkdtemp(prefix="b3dc_smoke_")
    try:
        bbg_dir = os.path.join(tmp, "bbg_files")
        local = os.path.join(tmp, "local")
        work = os.path.join(local, "work")
        for d in (bbg_dir, os.path.join(local, "lib"), os.path.join(local, "pylib"), os.path.join(local, "jobs"), work):
            os.makedirs(d, exist_ok=True)
        print("building mock Bloomberg workbooks and catalog (invented values)")
        write_bbg(bbg_dir)
        rep = bbgdata.build(bbg_dir, work, os.path.join(BBGQ, "live_sources.csv"), FROZEN_BBG)
        bbg_lock = rep["lock_id"]
        lseg_lock = write_lseg(work)
        shutil.copy(FROZEN_BBG, os.path.join(local, "lib", "untouched_markets.csv"))
        shutil.copy(os.path.join(BBGQ, "live_sources.csv"), os.path.join(local, "lib", "live_sources.csv"))
        shutil.copy(FROZEN_LSEG, os.path.join(local, "lib", "lseg_untouched.csv"))
        shutil.copy(os.path.join(BBGQ, "lib", "bbgdata.py"), os.path.join(local, "lib"))
        shutil.copy(os.path.join(REPO, "tools", "lseg", "lsegdata.py"), os.path.join(local, "lib"))
        shutil.copy(JOB, os.path.join(local, "jobs"))
        for root in ("bbg", "lseg"):                    # an existing access log that must stay as it is
            open(os.path.join(work, root, "sealed_access.log"), "w").write("2026-11-01T00:00:00Z\tmock line\n")
        before = tree_hash(work)
        unt = os.path.join(local, "lib", "untouched_markets.csv")
        lun = os.path.join(local, "lib", "lseg_untouched.csv")
        src = open(JOB, encoding="utf-8").read()

        # ---------------------------------------------------------------- T4 seal (in process)
        print("T4 seal")
        panel_calls, pickle_calls = [], []
        orig_bp, orig_lp, orig_rp = bbgdata.Panel, lsegdata.Panel, pd.read_pickle

        def no_panel(*a, **k):
            panel_calls.append(1)
            raise AssertionError("Panel must not be built")

        def spy_rp(*a, **k):
            pickle_calls.append(a[0] if a else k)
            return orig_rp(*a, **k)
        bbgdata.Panel = lsegdata.Panel = no_panel
        pd.read_pickle = spy_rp
        try:
            lines, guard = J.run(work, unt, "x" * 64, ("bbgdata-mock", "lsegdata-mock"), lun)
        finally:
            bbgdata.Panel, lsegdata.Panel = orig_bp, orig_lp
            pd.read_pickle = orig_rp
        opened = sorted(os.path.relpath(p, os.path.realpath(local)) for p in set(guard.opened))
        want = sorted(os.path.normcase(x) for x in [
            os.path.join("work", s, n) for s in ("bbg", "lseg") for n in ("manifest.json", "LOCK", "catalog.csv")] +
            [os.path.join("lib", "untouched_markets.csv"), os.path.join("lib", "lseg_untouched.csv")])
        check("T4a opens exactly the 6 metadata files + the two lists", opened == want, opened)
        check("T4b no table read, no Panel built", not pickle_calls and not panel_calls, (pickle_calls, panel_calls))
        check("T4c nothing refused in a normal run", not guard.refused, guard.refused)
        check("T4d sealed_access.log reported unchanged", "META | sealed_access_log | unchanged" in lines, "")
        check("T4e every file under work/ unchanged", tree_hash(work) == before, "")
        g = J.Guard([os.path.join(work, "bbg", "catalog.csv")])
        with g:
            for path, mode, label in ((os.path.join(work, "bbg", "sealed", "monthly.pkl"), "rb", "sealed"),
                                      (os.path.join(work, "lseg", "sealed", "long.pkl"), "rb", "sealed lseg"),
                                      (os.path.join(work, "bbg", "design", "monthly.pkl"), "rb", "design"),
                                      (os.path.join(work, "bbg", "catalog.csv"), "w", "write"),
                                      (os.path.join(tmp, "new_report.txt"), "w", "new file")):
                try:
                    open(path, mode)
                    check("T4f guard refuses %s" % label, False, "opened")
                except J.GuardError:
                    check("T4f guard refuses %s" % label, True)
            try:
                pd.read_pickle(os.path.join(work, "bbg", "design", "monthly.pkl"))
                check("T4g pandas read of a table refused under the guard", False, "read")
            except J.GuardError:
                check("T4g pandas read of a table refused under the guard", True)
        check("T4h open restored after the guard", open(os.path.join(work, "bbg", "LOCK")).read().strip() == bbg_lock,
              "")
        orig_check = J._check

        def bad_check(rep_, work_, u, lu):
            open(os.path.join(work_, "bbg", "sealed", "monthly.pkl"), "rb")
        J._check = bad_check
        try:
            bl, bc = produce_in(local)
        finally:
            J._check = orig_check
        check("T4i planted sealed read -> one line 'DATA CHECK NOT COMPLETE | guard | GuardError'",
              bl == ["DATA CHECK NOT COMPLETE | guard | GuardError"] and bc == 0, bl)
        check("T4j work/ still unchanged", tree_hash(work) == before, "")

        # ---------------------------------------------------------------- T1 counts and dates
        print("T1 counts and dates")
        R = rows_of(lines)
        check("T1 self-check passed", lines[-2].startswith("SELF-CHECK PASS"), lines[-3:])

        def one(**kw):
            x = find(R, **kw)
            return x[0] if len(x) == 1 else None
        r = one(source="BBG", code="SPGSIAP Index", where="1/Returns")
        check("T1a normal BBG monthly: 1990-01..2026-10, 442 = 252 + 190, missing 0, gap 0, confirmed, yes",
              r and (r["first"], r["last"], r["months"], r["to2010"], r["from2011"], r["missing"], r["gap"],
                     r["identity"], r["enough"]) == ("1990-01", "2026-10", "442", "252", "190", "0", "0",
                                                     "confirmed", "yes"), r)
        r = one(source="BBG", code="SPGSCCP Index", where="1/Returns")
        check("T1b short: 100 months (96 + 4), enough no", r and (r["first"], r["last"], r["months"], r["to2010"],
                                                                  r["from2011"], r["enough"]) ==
              ("2003-01", "2011-04", "100", "96", "4", "no"), r)
        r = one(source="BBG", code="SPGSLHP Index", where="1/Returns")
        check("T1c gap: 437 months, missing 5, gap bound <=5", r and (r["months"], r["missing"], r["gap"],
                                                                     r["enough"]) == ("437", "5", "<=5", "yes"), r)
        r = one(source="BBG", code="RUGE10Y Index")
        check("T1d invalid: status invalid, identity no data", r and (r["status"], r["identity"], r["enough"]) ==
              ("invalid", "no data", "no"), r)
        r = one(source="BBG", code="GSAB10YR Index")
        check("T1e absent: not in catalog", r and (r["status"], r["identity"]) == ("absent", "not in catalog"), r)
        cps = [one(source="BBG", code=c[2]) for c in COPY_GROUP]
        check("T1f copy group of 5: copy, 0 months", all(c and (c["status"], c["identity"], c["months"], c["enough"])
                                                         == ("copy", "copy", "0", "no") for c in cps), cps)
        r = one(source="BBG", code="KW1 Comdty", where="1/Curves")
        check("T1g label mismatch -> label differs", r and (r["identity"], r["enough"]) == ("label differs", "no"), r)
        r = one(source="BBG", code="GVTL10YR Index")
        check("T1h guessed ticker -> guess", r and (r["identity"], r["enough"]) == ("guess", "no"), r)
        r = one(source="BBG", code="CC1 Comdty", where="6/DailyFutures")
        nd = len(pd.bdate_range("2008-01-01", "2010-12-31"))
        ns = len(pd.bdate_range("2011-01-01", "2012-12-31"))
        check("T1i daily row: months '-', days in the note, enough '-'",
              r and r["months"] == "-" and r["enough"] == "-" and
              r["note"].startswith("daily: %d days to 2010 / %d days from 2011" % (nd, ns)), r)
        r = one(source="LSEG", code="GSCCEXR")
        check("T1j LSEG normal: L1a/DS, 1985-01..2026-10, 502 = 312 + 190, confirmed, yes",
              r and (r["where"], r["first"], r["last"], r["months"], r["to2010"], r["from2011"], r["identity"],
                     r["enough"]) == ("L1a/DS", "1985-01", "2026-10", "502", "312", "190", "confirmed", "yes"), r)
        r = one(source="LSEG", code="CCc6")
        check("T1k LSEG wrong series", r and (r["identity"], r["enough"]) == ("wrong series", "no"), r)
        r = one(source="LSEG", code="TRY3M=")
        check("T1l LSEG copy", r and (r["identity"], r["enough"]) == ("copy", "no"), r)
        r = one(source="LSEG", code="HUF3M=")
        check("T1m LSEG invalid", r and (r["status"], r["identity"]) == ("invalid", "no data"), r)
        r = one(source="LSEG", code="PEN=", kind="spot")
        check("T1n held-back LSEG row without its flag -> flag missing + seal warning",
              r and r["identity"] == "flag missing" and
              any(l.startswith("META | seal_warning") and "PEN=" in l for l in lines), r)
        r = one(source="LSEG", code="GSFCEXR")
        check("T1o LSEG short (108 months): enough no", r and (r["months"], r["enough"]) == ("108", "no"), r)
        r = one(source="LSEG", code="CHCONPRCF")
        check("T1p guessed LSEG code -> guess", r and r["identity"] == "guess", r)
        r = one(source="LSEG", code="CNY=", kind="spot")
        check("T1q duplicate LSEG rows: primary reported, note 2 rows", r and r["months"] == "502" and
              "2 catalog rows" in r["note"], r)
        r = one(source="BBG", code="BZSTSETA Index")
        check("T1r policy rate is info", r and r["kind"] == "policy_rate" and "never counted" in r["note"], r)
        r = one(source="LSEG", code="LAH3MTH")
        check("T1s LME 3-month point = far_3m, not far", r and r["kind"] == "far_3m", r)

        # ---------------------------------------------------------------- M1, M2
        print("M1 / M2")
        M = {p[0]: p for p in rows_of(lines, "MARKET")}
        check("M1a every commodity value = n/a", all(M[m][4] == "n/a" for m in J.COMMODITIES),
              [M[m][4] for m in J.COMMODITIES])
        check("M1b TOTAL commodity value: n/a 11, yes 0",
              any(l.startswith("TOTAL | markets | commodity | value |") and "| yes 0 |" in l and "| n/a 11" in l
                  for l in lines), [l for l in lines if "commodity | value" in l])
        unt_rows = list(csv.DictReader(open(unt, newline="", encoding="utf-8")))
        far = sorted((r_["file"], r_["sheet"], r_["ticker"]) for r_ in unt_rows
                     if J.classify_bbg(r_) and J.classify_bbg(r_)[2] == "far")
        want_far = sorted([("1", "Curves", "%s%d Comdty" % (k, v)) for k, v in J.FAR_CURVES.items()] +
                          [("5", "ComCurve", "%s%d Comdty" % (k, v)) for k, v in J.FAR_COMCURVE.items()])
        check("M2a far = registered ~12m generics only (22 rows)", far == want_far, far)
        check("M2b registered file 1 ~12m generics = build_bloomberg.py ALT",
              all(("%s%d Comdty" % (k, v)) in open(os.path.join(REPO, "docs", "data_requests", "build_bloomberg.py"))
                  .read() for k, v in J.FAR_CURVES.items()), "")
        r = one(source="BBG", code="CC12 Comdty", where="5/ComCurve")
        check("M2c ComCurve CC12 = far_long (info, not counted)", r and r["kind"] == "far_long" and
              r["enough"] == "yes" and "not counted as far" in r["note"], r)
        r = one(source="BBG", code="LA12 Comdty", where="5/ComCurve")
        check("M2d ComCurve LA12 = far (monthly root)", r and r["kind"] == "far", r)
        check("M2e cocoa: ~12m points short, CC12 long, LSEG c6 wrong series -> carry no licensed",
              M["cocoa"][3] == "no licensed" and "not served far" in M["cocoa"][6], M["cocoa"])
        fp = {p[0]: p for p in rows_of(lines, "FARPOINT")}
        check("M2f FARPOINT per root: cocoa CC6 / CC6 / HP:CCc6; gasoil QS13 / QS12 / HP:LGOc12; LME none",
              len(fp) == 11 and fp["cocoa"][2] == "file 1 Curves CC6 Comdty" and
              fp["cocoa"][3] == "file 5 ComCurve CC6 Comdty" and fp["cocoa"][4] == "LSEG HP:CCc6" and
              fp["gasoil"][2] == "file 1 Curves QS13 Comdty" and fp["gasoil"][3] == "file 5 ComCurve QS12 Comdty"
              and fp["aluminium"][4].startswith("LSEG none"), fp.get("cocoa"))

        # ---------------------------------------------------------------- T2 / S3 / S4 words and lists
        print("T2 words and lists")
        check("T2a 45 MARKET lines", len(M) == 45, len(M))
        check("T2b MARKETS as registered", sum(1 for l in lines if l.startswith("MARKETS |") and
                                                l.endswith("as registered")) == 3, "")
        nb = len(find(R, source="BBG", role="set-aside"))
        check("T2c every registered held-back row reported once (%d)" % len(unt_rows), nb == len(unt_rows), nb)
        check("T2d soybean meal: trend no licensed, carry yes, value n/a, econ no licensed",
              M["soybean meal"][2:6] == ["no licensed", "yes", "n/a", "no licensed"], M["soybean meal"])
        check("T2e cocoa trend yes via LSEG GSCCEXR", M["cocoa"][2] == "yes", M["cocoa"])
        check("S4a South Africa (yield absent) trend no licensed; Korea trend open, econ open",
              M["South Africa"][2] == "no licensed" and M["Korea"][2] == "open" and M["Korea"][5] == "open",
              (M["South Africa"], M["Korea"]))
        check("S4b Taiwan (copy) -> no licensed", M["Taiwan"][2:6] == ["no licensed"] * 4, M["Taiwan"])
        check("S4c Thailand (guessed ticker only, long enough) -> guess", M["Thailand"][2:6] == ["guess"] * 4,
              M["Thailand"])
        check("T2f India bond value yes (yield + CPI confirmed)", M["India"][4] == "yes", M["India"])
        check("S3a TRY trend and carry = new code (forwards), value yes, econ open",
              M["TRY"][2:6] == ["new code", "new code", "yes", "open"], M["TRY"])
        check("S3b RUB (forwards guessed, LSEG none) -> carry guess", M["RUB"][3] == "guess", M["RUB"])
        check("S4d NOTE lines: words and the free sources not checked",
              any(l.startswith("NOTE | words:") for l in lines) and
              any(l.startswith("NOTE | free sources not checked") and "stooq" in l for l in lines), "")
        check("T2g LME carry note on the metals' MARKET line", "cash vs 3-month" in M["zinc"][6], M["zinc"])
        rp = {(p[0], p[2]): p for p in rows_of(lines, "REPLACE")}
        check("T2h REPLACE South Africa yield_long proposes ZA10YT=RR", "ZA10YT=RR" in
              rp.get(("South Africa", "yield_long"), ["", "", "", "", "", ""])[5], rp.get(("South Africa",
                                                                                         "yield_long")))
        check("T2i REPLACE soybean meal return_index names BCOMSM with its months",
              "BCOMSM Index ok/confirmed/60 months" in rp.get(("soybean meal", "return_index"), ["", "", "", ""])[3],
              rp.get(("soybean meal", "return_index")))
        sp = {p[0]: p for p in rows_of(lines, "SUPPORT")}
        check("T2j SUPPORT 19 countries; Korea CPI yes; Russia open", len(sp) == 19 and
              sp["Korea"][1].startswith("local_cpi yes") and sp["Russia"][1].startswith("local_cpi open"), "")
        exl = [l for l in lines if l.startswith("EXTRA | LSEG")]
        ours = [l for l in exl if "codes of the 45 markets that are not candidates" in l]
        others = [l for l in exl if "held-back codes of other markets" in l]
        check("S9 EXTRA LSEG split: ours = CCc3, KTBc1, 10TBc1, RUB=; others = OJc1, ILS=",
              ours and others and all(x in ours[0] for x in ("HP:CCc3", "HP:KTBc1", "HP:10TBc1", "RH:RUB=")) and
              " | 4 | " in ours[0] and all(x in others[0] for x in ("HP:OJc1", "RH:ILS=")) and " | 2 | " in others[0],
              exl)
        check("T2k no BBG held-back rows outside the registered list",
              "EXTRA | BBG | held-back rows outside the registered tickers | 0" in lines, "")

        # ---------------------------------------------------------------- S5 seal warnings by code
        print("S5 seal warnings")
        sw = [l for l in lines if l.startswith("META | seal_warning")]
        check("S5a Korea bond futures named with flag no (BBG KE1, KAA1; LSEG KTBC1, 10TBC1); LKTBC1 not in catalog",
              all(any(x in l and "held-back flag no" in l for l in sw) for x in ("KE1 Comdty", "KAA1 Comdty",
                                                                                  "HP:KTBC1", "HP:10TBC1")) and
              any("HP:LKTBC1 not in catalog" in l for l in sw), sw)
        check("S5b RUB= not flagged -> warning", any("RH:RUB=" in l and "not flagged" in l for l in sw), sw)
        check("S5c pattern check: RUB= and KR10YT=RR NOT covered, KTBC1 NOT covered",
              all(any(("pattern check %s NOT covered" % x) in l for l in sw) for x in ("RUB=", "KR10YT=RR", "KTBC1")),
              sw)

        # ---------------------------------------------------------------- T3 / S1 planted values
        print("T3 / S1 planted values")
        for label, val in (("float", 101.25), ("numpy float", np.float64(3.5)), ("bool", True),
                           ("decimal text", "101.2500"), ("scientific text", "1e+16"), ("nan text", "nan"),
                           ("negative decimal", "level -0.37 seen"), ("numpy int", np.int64(5)),
                           ("date object", dt.date(2010, 1, 31)), ("leading dot", ".5"), ("trailing dot", "5."),
                           ("comma decimal", "1,5"), ("negative leading dot", "-.75"), ("thousands space", "1 234"),
                           ("Infinity", "Infinity"), ("middle dot", "1\u00b75"), ("arabic decimal", "1\u066b5")):
            rp_ = J.Report()
            rp_.add("ROW", "cocoa", val)
            out = rp_.final()
            check("T3a cell refused: %s" % label, len(out) == 1 and out[0].startswith("SELF-CHECK FAIL") and
                  str(val) not in out[0].split("|", 1)[1], out)
        for label, vals in (("float", (1.5,)), ("decimal text", ("1234.5",)), ("decimal after a word",
                                                                                ("sha256 12.5",))):
            rp_ = J.Report()
            rp_.meta("untouched_csv", *vals)
            check("T3b META %s refused" % label, rp_.final()[0].startswith("SELF-CHECK FAIL"), rp_.lines)
        rp_ = J.Report()
        rp_.meta("level", "x")
        check("T3c META unknown key refused", rp_.final()[0].startswith("SELF-CHECK FAIL"), "")
        rp_ = J.Report()
        rp_.meta("python", "3.15.0")
        rp_.meta("job_sha256", "a" * 64)
        check("T3d META version string and hash pass", rp_.refused is None, rp_.refused)
        rp_ = J.Report()
        rp_.lines.append("ROW | cocoa | 98.765")
        check("T3e final scan catches a line that bypassed the cell check", rp_.final()[0].startswith(
            "SELF-CHECK FAIL"), "")
        orig_judge = J.judge

        def leaky(field, value):
            def f(c, row):
                o = orig_judge(c, row)
                if c["code"] == "SPGSIAP Index":
                    o[field] = value
                return o
            return f
        for field, value, label in (("months", 1234.5678, "float in a count"), ("note", "level %s" % 87.125,
                                                                               "float in a note")):
            J.judge = leaky(field, value)
            try:
                ll, _ = J.run(work, unt)
            finally:
                J.judge = orig_judge
            check("T3f %s -> only SELF-CHECK FAIL" % label, ll[0].startswith("SELF-CHECK FAIL") and len(ll) == 2 and
                  str(value) not in "\n".join(ll), ll)
        check("T3g the normal report holds no decimal-looking text",
              not J.FLOATY.search("\n".join(l for l in lines if not l.startswith("META |"))), "")
        # S1: catalog free-text routes
        l1 = copy_local(local, tmp, "local_s1")
        w1 = os.path.join(l1, "work")
        edit_catalog(w1, "bbg", lambda r: r["ticker"] == "SPGSIAP Index" and r["sheet"] == "Returns",
                     {"source": "1234"})
        edit_catalog(w1, "lseg", lambda r: r["code"] == "GSCCEXR", {"file": "4321"})
        add_catalog_row(w1, "bbg", {"file": "1", "sheet": "Returns", "ticker": "1234 Comdty", "field": "5678",
                                    "status": "ok", "per": "M", "untouched": "1"})
        add_catalog_row(w1, "lseg", {"file": "L1a", "fn": "HP", "code": "9876", "field": "CLOSE", "per": "M",
                                     "status": "ok", "untouched": "1"})
        out, code = produce_in(l1)
        txt = "\n".join(l for l in out if not l.startswith("META |"))     # META holds lock hashes (random hex)
        R1 = rows_of(out)
        r = [x for x in R1 if x["code"] == "SPGSIAP Index" and x["where"] == "1/Returns"][0]
        r2 = [x for x in R1 if x["code"] == "GSCCEXR"][0]
        check("S1a BBG source '1234' -> 'source not allowed'; LSEG file '4321' -> withheld",
              "source not allowed" in r["note"] and r2["where"] == "[withheld]/DS", (r["note"], r2["where"]))
        check("S1b EXTRA names '1234 Comdty', '5678', '9876' withheld; none of them printed",
              "1234" not in txt and "5678" not in txt and "9876" not in txt and "[withheld]" in txt and
              out[-2].startswith("SELF-CHECK PASS"), [l for l in out if l.startswith("EXTRA")])
        # S2: count bounds
        l2 = copy_local(local, tmp, "local_s2")
        w2 = os.path.join(l2, "work")
        edit_catalog(w2, "bbg", lambda r: r["ticker"] == "SPGSIAP Index" and r["sheet"] == "Returns",
                     {"n_design": "98765"})
        edit_catalog(w2, "lseg", lambda r: r["code"] == "GSCCEXR", {"n_sealed": "55555"})
        edit_catalog(w2, "bbg", lambda r: r["ticker"] == "CC1 Comdty" and r["sheet"] == "DailyFutures",
                     {"n_design": "77777"})
        out, _ = produce_in(l2)
        txt = "\n".join(l for l in out if not l.startswith("META |"))
        R2 = rows_of(out)
        a = [x for x in R2 if x["code"] == "SPGSIAP Index" and x["where"] == "1/Returns"][0]
        b = [x for x in R2 if x["code"] == "GSCCEXR"][0]
        c = [x for x in R2 if x["code"] == "CC1 Comdty" and x["where"] == "6/DailyFutures"][0]
        check("S2 counts beyond the span -> 'counts inconsistent', no counts printed, enough no",
              all(x["months"] == "-" and "counts inconsistent" in x["note"] for x in (a, b, c)) and
              a["enough"] == "no" and b["enough"] == "no" and "98765" not in txt and "55555" not in txt and
              "77777" not in txt, (a, b, c))

        # ---------------------------------------------------------------- M3 fail closed
        print("M3 fail closed")
        cases = []
        lm = copy_local(local, tmp, "m3_no_lseg")
        shutil.rmtree(os.path.join(lm, "work", "lseg"))
        cases.append(("work/lseg missing", lm, "DATA CHECK NOT COMPLETE | work/lseg | FileNotFoundError"))
        lm = copy_local(local, tmp, "m3_no_bbg_manifest")
        os.remove(os.path.join(lm, "work", "bbg", "manifest.json"))
        cases.append(("bbg manifest missing", lm, "DATA CHECK NOT COMPLETE | bbg manifest.json | FileNotFoundError"))
        lm = copy_local(local, tmp, "m3_seal_date")
        mp = os.path.join(lm, "work", "lseg", "manifest.json")
        m = json.load(open(mp))
        m.pop("seal_date")
        json.dump(m, open(mp, "w"))
        cases.append(("manifest without seal_date", lm, "DATA CHECK NOT COMPLETE | lseg manifest.json | KeyError"))
        lm = copy_local(local, tmp, "m3_bad_json")
        open(os.path.join(lm, "work", "bbg", "manifest.json"), "w").write('{"seal_date": 1234.5678, ')
        cases.append(("manifest not JSON", lm, "DATA CHECK NOT COMPLETE | bbg manifest.json | JSONDecodeError"))
        lm = copy_local(local, tmp, "m3_utf8")
        with open(os.path.join(lm, "work", "lseg", "catalog.csv"), "ab") as f:
            f.write(b"\xe9 1234.5678\n")
        cases.append(("catalog not UTF-8", lm, "DATA CHECK NOT COMPLETE | lseg catalog.csv | UnicodeDecodeError"))
        lm = copy_local(local, tmp, "m3_columns")
        cp = os.path.join(lm, "work", "bbg", "catalog.csv")
        rows = list(csv.reader(open(cp, newline="", encoding="utf-8")))
        k = rows[0].index("n_sealed")
        open(cp, "w", newline="", encoding="utf-8").write("\n".join(",".join(x[:k] + x[k + 1:]) for x in rows))
        cases.append(("catalog column missing", lm, "DATA CHECK NOT COMPLETE | bbg catalog.csv | KeyError"))
        lm = copy_local(local, tmp, "m3_no_list")
        os.remove(os.path.join(lm, "lib", "untouched_markets.csv"))
        cases.append(("registered list missing", lm,
                      "DATA CHECK NOT COMPLETE | untouched_markets.csv | FileNotFoundError"))
        for label, lm, want_line in cases:
            out, code = produce_in(lm)
            check("M3 %s -> exactly one line" % label, out == [want_line] and code == 0 and "1234" not in out[0],
                  out[:3])
        lm = copy_local(local, tmp, "m3_runner")
        os.remove(os.path.join(lm, "work", "bbg", "LOCK"))
        p = subprocess.run([sys.executable, os.path.join("jobs", "b3_datacheck_v2.py")], cwd=lm,
                           env=dict(os.environ, BBG_WORK=os.path.join(lm, "work"), PYTHONPATH=""),
                           capture_output=True, text=True, timeout=600)
        check("M3 runner form: LOCK missing -> one stdout line, empty stderr, exit 0",
              p.stdout.strip().splitlines() == ["DATA CHECK NOT COMPLETE | bbg LOCK | FileNotFoundError"] and
              p.stderr == "" and p.returncode == 0, (p.stdout[-300:], p.stderr[-300:]))
        orig_check = J._check

        def boom(*a, **k):
            raise RuntimeError("cell text 1234.5678 secret")
        J._check = boom
        try:
            out, code = produce_in(local)
        finally:
            J._check = orig_check
        check("M3 any other error -> 'JOB ERROR | RuntimeError', exit 1, no message text",
              out == ["JOB ERROR | RuntimeError"] and code == 1, out)

        # ---------------------------------------------------------------- M4 no presence pass
        print("M4 no presence pass")
        check("M4a no presence code path in v2 (no read_pickle, no B3_PRESENCE, no table path on the read list)",
              "read_pickle" not in src and "B3_PRESENCE" not in src and "monthly.pkl" not in src and
              "long.pkl" not in src and "presence" not in src.lower().replace("no presence", ""), "")
        env = dict(os.environ, BBG_WORK=work, PYTHONPATH="", B3_PRESENCE=" Design ")
        p = subprocess.run([sys.executable, os.path.join("jobs", "b3_datacheck_v2.py")], cwd=local, env=env,
                           capture_output=True, text=True, timeout=600)
        check("M4b inherited B3_PRESENCE changes nothing (same ROW lines, guard 8 distinct files)",
              rows_of(p.stdout.splitlines()) == R and "distinct files 8 | refused 0" in p.stdout, p.stdout[-400:])

        # ---------------------------------------------------------------- T5 locks
        print("T5 locks")
        check("T5a mock locks -> MISMATCH, NOT AS REGISTERED",
              any("bbg_lock" in l and "MISMATCH" in l for l in lines) and
              any("lseg_lock" in l and "MISMATCH" in l for l in lines) and
              any(l.startswith("VERDICT | NOT AS REGISTERED") for l in lines), "")
        ob, ol = J.REG_BBG_LOCK, J.REG_LSEG_LOCK
        J.REG_BBG_LOCK, J.REG_LSEG_LOCK = bbg_lock, lseg_lock
        try:
            ll, _ = J.run(work, unt)
        finally:
            J.REG_BBG_LOCK, J.REG_LSEG_LOCK = ob, ol
        check("T5b registered ids = mock ids -> AS REGISTERED both, VERDICT locks as registered",
              sum(1 for l in ll if "_lock |" in l and "AS REGISTERED" in l and "MISMATCH" not in l) == 2 and
              "VERDICT | locks as registered" in ll, [l for l in ll if "lock" in l.lower()])
        check("T5c untouched list matches the Bloomberg manifest", any("untouched_csv" in l and
                                                                      "matches the Bloomberg manifest" in l
                                                                      for l in lines), "")
        l5 = copy_local(local, tmp, "local_t5")
        with open(os.path.join(l5, "work", "bbg", "catalog.csv"), "a", encoding="utf-8") as f:
            f.write("\n")
        ll, _ = produce_in(l5)
        check("T5d catalog edited after the build -> DOES NOT MATCH and NOT AS REGISTERED",
              any("bbg_catalog" in l and "DOES NOT MATCH" in l for l in ll) and
              any(l.startswith("VERDICT | NOT AS REGISTERED") for l in ll), "")

        # ---------------------------------------------------------------- T6 / S7 runner form
        print("T6 / S7 runner form")
        env = dict(os.environ, BBG_WORK=work, PYTHONPATH="")
        env.pop("B3_PRESENCE", None)
        for mod in ("pandas", "numpy"):                 # S7: the job must not need them
            open(os.path.join(local, "lib", mod + ".py"), "w").write("raise ImportError('blocked in this test')\n")
        p = subprocess.run([sys.executable, os.path.join("jobs", "b3_datacheck_v2.py")], cwd=local, env=env,
                           capture_output=True, text=True, timeout=600)
        for mod in ("pandas", "numpy"):
            os.remove(os.path.join(local, "lib", mod + ".py"))
        out = p.stdout
        sha = hashlib.sha256(open(JOB, "rb").read()).hexdigest()
        check("T6a exit 0, header and END line with pandas and numpy blocked",
              p.returncode == 0 and out.startswith("=== b3_datacheck_v2 ===") and "=== END ===" in out,
              (p.returncode, p.stderr[-800:]))
        check("S7a reader versions read as text from lib/", ("META | bbgdata | " + bbgdata.VERSION) in out and
              ("META | lsegdata | " + lsegdata.VERSION) in out and ("META | job_sha256 | " + sha) in out, out[:500])
        code_lines = [l for l in src.splitlines() if not l.lstrip().startswith("#")]
        check("S7b no import of pandas, numpy, bbgdata or lsegdata in v2",
              not any(re.match(r"\s*(import|from)\s+(pandas|numpy|bbgdata|lsegdata)\b", l) for l in code_lines) and
              "__import__" not in src, "")
        check("T6b same table as in process", rows_of(out.splitlines()) == R, "")
        check("T6c work/ unchanged after every run", tree_hash(work) == before, "")
        check("N0 the v2 cases above ran with the frozen old lists (sha256 = lock v2 / lock v5 config)",
              hashlib.sha256(open(unt, "rb").read()).hexdigest() == NEW_SHA["frozen_bbg"] and
              hashlib.sha256(open(lun, "rb").read()).hexdigest() == NEW_SHA["frozen_lseg"], "")
        new_lists_cases(tmp)
        if keep:
            open(os.path.join(tmp, "b3_datacheck_v2.txt"), "w").write(out)
            print("kept:", tmp)
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)
    print("B3 DATACHECK SMOKE OK" if not FAILS else "B3 DATACHECK SMOKE FAILED: " + ", ".join(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
