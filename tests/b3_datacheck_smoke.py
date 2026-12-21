"""Smoke test for tools/bbgq/jobs/b3_datacheck_v1.py (B3 stage 1 data check; docs/research/b3/STAGE1_DATA_CHECK.md).

Everything here is INVENTED: mock Bloomberg workbooks (one block per held-back row of the real registered list
tools/bbgq/untouched_markets.csv, plus the support rows) are built into a real bbgdata catalog with bbgdata.build;
the LSEG side is a mock catalog / manifest / LOCK / long tables written directly in the lsegdata layout. No licensed
data. Checks:
  T1  counts and dates of the report equal the generation parameters (months, to 2010, from 2011, first, last,
      missing, gap bound); planted states: short, gap, invalid, absent, copy group, label mismatch, wrong series,
      LSEG copy, guessed codes, a held-back LSEG row without its flag (seal warning)
  T2  rule words, REPLACE and SUPPORT lines for planted markets; the 45 markets; every registered row reported
  T3  a planted attempt to print a value is refused: Report cells (float, numpy float, bool, decimal text, scientific
      text, nan), META values, and a whole run where one cell carries a float -> only "SELF-CHECK FAIL", no table
  T4  the seal is not opened: catalog mode opens exactly the 7 metadata files, never a table; a planted open of a
      sealed table and a planted write are refused by the guard; Panel is never built; sealed_access.log and every
      file under work/ are unchanged; presence mode opens design tables only and gives the exact design gap
  T5  locks: mock locks -> MISMATCH + NOT AS REGISTERED; with the registered ids patched to the mock ids -> AS
      REGISTERED; a catalog edited after the build -> DOES NOT MATCH
  T6  the job as the PC runner runs it (cwd = local, lib/, BBG_WORK), exit 0, END line, its own sha256 printed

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
JOB = os.path.join(BBGQ, "jobs", "b3_datacheck_v1.py")
sys.path[:0] = [os.path.join(BBGQ, "lib"), os.path.join(REPO, "tools", "lseg")]
import bbgdata  # noqa: E402
import lsegdata  # noqa: E402


def load_job():
    spec = importlib.util.spec_from_file_location("b3_datacheck_v1", JOB)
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
}
COPY_GROUP = [("3", "YieldsExtra", t) for t in ("GTWN10Y Index", "PDSF10YR Index", "GCOL10Y Index",
                                                "CLGB10Y Index", "GRPE10Y Index")]
SUPPORT = [("2", "EconIntl", tk, lab) for tk, lab in J.BBG_CPI.values()] + \
          [("2", "PolicyMoney", tk, lab) for tk, lab in J.BBG_POLICY.values()]
GAP_MONTHS = 5


def bbg_blocks():
    rows = list(csv.DictReader(open(os.path.join(BBGQ, "untouched_markets.csv"), newline="", encoding="utf-8")))
    blocks = {}
    for r in rows:
        blocks.setdefault((r["file"], r["sheet"]), []).append((r["ticker"], r["label"]))
    for f, s, tk, lab in SUPPORT:
        blocks.setdefault((f, s), []).append((tk, lab))
    return blocks


def truth_for(f, s, tk):
    """-> (kind, (y0, m0, n) or None) for a monthly block."""
    if (f, s, tk) in PLANT:
        return PLANT[(f, s, tk)]
    if (f, s, tk) in COPY_GROUP:
        return ("copy", DEFAULT)
    return ("normal", DEFAULT)


def write_bbg(bbg_dir):
    daily_days = pd.bdate_range("2008-01-01", "2012-12-31")
    seed = 0
    copy_vals = walk(999, DEFAULT[2])
    for digit in sorted({f for f, _ in bbg_blocks()}):
        wb = openpyxl.Workbook()
        wb.remove(wb.active)
        for (f, s), lst in sorted(bbg_blocks().items()):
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
LSEG_EXTRA = ["M|HP:OJc1|CLOSE", "M|RH:ILS=|BID"]       # held back, not among the 45 markets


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


def write_lseg(work):
    root = os.path.join(work, "lseg")
    for d in ("design", "sealed"):
        os.makedirs(os.path.join(root, d), exist_ok=True)
    cat, longs = [], {"design": [], "sealed": []}
    keys = lseg_candidate_keys() + LSEG_EXTRA
    pats = [re.compile(l.split(",")[0]) for l in open(os.path.join(REPO, "tools", "lseg", "lseg_untouched.csv"))
            if l.startswith("^")]
    seed = 500
    for key in keys + [LSEG_DUP + "#dup"]:
        dup = key.endswith("#dup")
        k = key.replace("#dup", "")
        per, fc, field = k.split("|")
        fn, code = fc.split(":", 1)
        plant = LSEG_PLANT.get(k)
        unt = int(any(p.search(lsegdata.norm_code(code)) for p in pats))
        if plant == "noflag":
            unt = 0
        h = lseg_hist(k)
        row = {c: "" for c in lsegdata.CATALOG_COLUMNS}
        row.update({"file": "L8" if dup else "L1a", "sheet": "S", "block": "B1", "fn": fn, "code": code,
                    "field": field, "per": per, "untouched": str(unt), "status": "ok"})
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
        "months", "to2010", "from2011", "missing", "gap", "pmonths", "pgap", "identity", "enough", "note"]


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
        rep = bbgdata.build(bbg_dir, work, os.path.join(BBGQ, "live_sources.csv"),
                            os.path.join(BBGQ, "untouched_markets.csv"))
        bbg_lock = rep["lock_id"]
        lseg_lock = write_lseg(work)
        for f in ("untouched_markets.csv", "live_sources.csv"):
            shutil.copy(os.path.join(BBGQ, f), os.path.join(local, "lib", f))
        shutil.copy(os.path.join(BBGQ, "lib", "bbgdata.py"), os.path.join(local, "lib"))
        shutil.copy(os.path.join(REPO, "tools", "lseg", "lsegdata.py"), os.path.join(local, "lib"))
        shutil.copy(JOB, os.path.join(local, "jobs"))
        for root in ("bbg", "lseg"):                    # an existing access log that must stay as it is
            open(os.path.join(work, root, "sealed_access.log"), "w").write("2026-11-01T00:00:00Z\tmock line\n")
        before = tree_hash(work)
        unt = os.path.join(local, "lib", "untouched_markets.csv")

        # ---------------------------------------------------------------- T4 seal (catalog mode, in process)
        print("T4 seal")
        panel_calls = []
        orig_bp, orig_lp = bbgdata.Panel, lsegdata.Panel

        def no_panel(*a, **k):
            panel_calls.append(1)
            raise AssertionError("Panel must not be built")
        bbgdata.Panel = lsegdata.Panel = no_panel
        orig_rp = pd.read_pickle
        pickle_calls = []

        def spy_rp(*a, **k):
            pickle_calls.append(a[0] if a else k)
            return orig_rp(*a, **k)
        pd.read_pickle = spy_rp
        try:
            lines, guard = J.run(work, unt, "catalog", "x" * 64, ("bbgdata-mock", "lsegdata-mock"))
        finally:
            bbgdata.Panel, lsegdata.Panel = orig_bp, orig_lp
            pd.read_pickle = orig_rp
        opened = sorted(os.path.relpath(p, os.path.realpath(local)) for p in set(guard.opened))
        want = sorted(os.path.normcase(x) for x in [os.path.join("work", "bbg", "manifest.json"),
                                                    os.path.join("work", "bbg", "LOCK"),
                                                    os.path.join("work", "bbg", "catalog.csv"),
                                                    os.path.join("work", "lseg", "manifest.json"),
                                                    os.path.join("work", "lseg", "LOCK"),
                                                    os.path.join("work", "lseg", "catalog.csv"),
                                                    os.path.join("lib", "untouched_markets.csv")])
        check("T4a catalog mode opens exactly the 7 metadata files", opened == want, opened)
        check("T4b no table read (read_pickle never called), no Panel built", not pickle_calls and not panel_calls,
              (pickle_calls, panel_calls))
        check("T4c nothing refused in a normal run", not guard.refused, guard.refused)
        check("T4d sealed_access.log reported unchanged", any(l == "META | sealed_access_log | unchanged"
                                                              for l in lines), "")
        check("T4e every file under work/ unchanged (no write)", tree_hash(work) == before, "")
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
                pd.read_pickle(os.path.join(work, "bbg", "sealed", "monthly.pkl"))
                check("T4g pandas read of a sealed table refused under the guard", False, "read")
            except J.GuardError:
                check("T4g pandas read of a sealed table refused under the guard", True)
        check("T4h open restored after the guard", open(os.path.join(work, "bbg", "LOCK")).read().strip() == bbg_lock,
              "")
        # planted sealed read inside the check itself
        orig_check = J._check

        def bad_check(rep, work_, u, mode):
            open(os.path.join(work_, "bbg", "sealed", "monthly.pkl"), "rb")
        J._check = bad_check
        try:
            bl, bg = J.run(work, unt, "catalog")
        finally:
            J._check = orig_check
        check("T4i a planted sealed read stops the job (GUARD STOP, refused 1, no ROW)",
              any(l.startswith("GUARD STOP") for l in bl) and not rows_of(bl) and len(bg.refused) == 1, bl[-6:])
        check("T4j work/ still unchanged", tree_hash(work) == before, "")

        # ---------------------------------------------------------------- T1 counts and dates
        print("T1 counts and dates")
        R = rows_of(lines)
        check("T1 self-check passed", lines[-2].startswith("SELF-CHECK PASS"), lines[-3:])

        def one(**kw):
            x = find(R, **kw)
            return x[0] if len(x) == 1 else None
        r = one(source="BBG", code="SPGSIAP Index", where="1/Returns")
        check("T1a normal BBG monthly: 1990-01..2026-10, 442 = 252 + 190, missing 0, gap 0, confirmed, enough yes",
              r and (r["first"], r["last"], r["months"], r["to2010"], r["from2011"], r["missing"], r["gap"],
                     r["identity"], r["enough"]) == ("1990-01", "2026-10", "442", "252", "190", "0", "0",
                                                     "confirmed", "yes"), r)
        r = one(source="BBG", code="SPGSCCP Index", where="1/Returns")
        check("T1b short series: 100 months (96 + 4), enough no", r and (r["first"], r["last"], r["months"],
                                                                         r["to2010"], r["from2011"], r["enough"]) ==
              ("2003-01", "2011-04", "100", "96", "4", "no"), r)
        r = one(source="BBG", code="SPGSLHP Index", where="1/Returns")
        check("T1c gap: 437 months, missing 5, gap bound <=5", r and (r["months"], r["missing"], r["gap"],
                                                                     r["enough"]) == ("437", "5", "<=5", "yes"), r)
        r = one(source="BBG", code="RUGE10Y Index")
        check("T1d invalid block: status invalid, identity no data", r and (r["status"], r["identity"],
                                                                            r["enough"]) == ("invalid", "no data",
                                                                                             "no"), r)
        r = one(source="BBG", code="GSAB10YR Index")
        check("T1e absent block: not in catalog", r and (r["status"], r["identity"]) == ("absent", "not in catalog"),
              r)
        cps = [one(source="BBG", code=c[2]) for c in COPY_GROUP]
        check("T1f copy group of 5 tickers: status copy, identity copy, 0 months",
              all(c and (c["status"], c["identity"], c["months"], c["enough"]) == ("copy", "copy", "0", "no")
                  for c in cps), cps)
        r = one(source="BBG", code="KW1 Comdty", where="1/Curves")
        check("T1g label mismatch: identity label differs, enough no", r and (r["identity"], r["enough"]) ==
              ("label differs", "no"), r)
        r = one(source="BBG", code="GVTL10YR Index")
        check("T1h guessed ticker ('?'): identity guess, enough no", r and (r["identity"], r["enough"]) ==
              ("guess", "no"), r)
        r = one(source="BBG", code="CC1 Comdty", where="6/DailyFutures")
        nd = len(pd.bdate_range("2008-01-01", "2010-12-31"))
        ns = len(pd.bdate_range("2011-01-01", "2012-12-31"))
        check("T1i daily row: months '-', days in the note, enough '-'",
              r and r["months"] == "-" and r["enough"] == "-" and
              r["note"].startswith("daily: %d days to 2010 / %d days from 2011" % (nd, ns)), r)
        r = one(source="LSEG", code="GSCCEXR")
        check("T1j0 LSEG where = file/function", r and r["where"] == "L1a/DS", r)
        check("T1j LSEG normal: 1985-01..2026-10, 502 = 312 + 190, confirmed, yes",
              r and (r["first"], r["last"], r["months"], r["to2010"], r["from2011"], r["identity"], r["enough"]) ==
              ("1985-01", "2026-10", "502", "312", "190", "confirmed", "yes"), r)
        r = one(source="LSEG", code="CCc6")
        check("T1k LSEG wrong series", r and (r["status"], r["identity"], r["enough"]) ==
              ("wrong-series", "wrong series", "no"), r)
        r = one(source="LSEG", code="TRY3M=")
        check("T1l LSEG copy", r and (r["identity"], r["enough"]) == ("copy", "no"), r)
        r = one(source="LSEG", code="HUF3M=")
        check("T1m LSEG invalid", r and (r["status"], r["identity"]) == ("invalid", "no data"), r)
        r = one(source="LSEG", code="PEN=", kind="spot")
        check("T1n held-back LSEG row without its flag: identity flag missing + seal warning",
              r and r["identity"] == "flag missing" and
              any(l.startswith("META | seal_warning") and "PEN=" in l for l in lines), r)
        r = one(source="LSEG", code="GSFCEXR")
        check("T1o LSEG short (108 months): enough no", r and (r["months"], r["enough"]) == ("108", "no"), r)
        r = one(source="LSEG", code="CHCONPRCF")
        check("T1p guessed LSEG code: identity guess", r and r["identity"] == "guess", r)
        r = one(source="LSEG", code="CNY=", kind="spot")
        check("T1q duplicate LSEG rows: primary reported, note says 2 rows",
              r and r["months"] == "502" and "2 catalog rows" in r["note"], r)
        r = one(source="BBG", code="BZSTSETA Index")
        check("T1r policy rate listed as info with its note", r and r["kind"] == "policy_rate" and
              "never counted" in r["note"], r)
        r = one(source="LSEG", code="LAH3MTH")
        check("T1s LME 3-month point listed as far_3m, not counted as far", r and r["kind"] == "far_3m" and
              "not counted as far" in r["note"], r)

        # ---------------------------------------------------------------- T2 words, replace, support
        print("T2 rule words and lists")
        M = {p[0]: p for p in rows_of(lines, "MARKET")}
        check("T2a 45 MARKET lines", len(M) == 45, len(M))
        check("T2b MARKETS as registered for the 3 classes",
              sum(1 for l in lines if l.startswith("MARKETS |") and l.endswith("as registered")) == 3, "")
        unt_rows = list(csv.DictReader(open(unt, newline="", encoding="utf-8")))
        nb = len(find(R, source="BBG", role="set-aside"))
        check("T2c every registered held-back row reported once (%d)" % len(unt_rows), nb == len(unt_rows), nb)
        check("T2d soybean meal: return index not served -> trend no, value no, econ no; carry yes",
              M["soybean meal"][2:6] == ["no", "yes", "no", "no"], M["soybean meal"])
        check("T2e cocoa: short BBG index but LSEG GSCCEXR serves -> trend yes", M["cocoa"][2] == "yes", M["cocoa"])
        check("T2f aluminium carry yes from BBG far points (LME 3-month not needed)", M["aluminium"][3] == "yes",
              M["aluminium"])
        check("T2g bond words: South Africa (yield absent) trend no; Korea trend open, econ open",
              M["South Africa"][2] == "no" and M["Korea"][2] == "open" and M["Korea"][5] == "open",
              (M["South Africa"], M["Korea"]))
        check("T2h Taiwan bond (copy) -> yield not served -> all no", M["Taiwan"][2:6] == ["no"] * 4, M["Taiwan"])
        check("T2i Thailand bond (guessed ticker only) -> no", M["Thailand"][2] == "no", M["Thailand"])
        check("T2j India bond value: GIND10YR confirmed + India CPI confirmed -> value yes",
              M["India"][4] == "yes", M["India"])
        check("T2k currency: TRY trend yes (spot + forwards), econ open", M["TRY"][2] == "yes" and M["TRY"][5] ==
              "open", M["TRY"])
        rp = {(p[0], p[2]): p for p in rows_of(lines, "REPLACE")}
        check("T2l REPLACE South Africa yield_long proposes ZA10YT=RR", ("South Africa", "yield_long") in rp and
              "ZA10YT=RR" in rp[("South Africa", "yield_long")][5], rp.get(("South Africa", "yield_long")))
        check("T2m REPLACE soybean meal return_index names BCOMSM and no LSEG pull",
              ("soybean meal", "return_index") in rp and "BCOMSM Index ok/confirmed/60 months" in rp[("soybean meal", "return_index")][3] and
              "none pulled" in rp[("soybean meal", "return_index")][4], rp.get(("soybean meal", "return_index")))
        check("T2n no REPLACE line for a served input (cocoa return_index)", ("cocoa", "return_index") not in rp, "")
        sp = {p[0]: p for p in rows_of(lines, "SUPPORT")}
        check("T2o SUPPORT: 19 countries; Korea CPI from LSEG yes; Russia CPI guess -> open",
              len(sp) == 19 and sp["Korea"][1].startswith("local_cpi yes") and sp["Russia"][1].startswith(
                  "local_cpi open"), (len(sp), sp.get("Korea"), sp.get("Russia")))
        ex = [l for l in lines if l.startswith("EXTRA | LSEG")]
        check("T2p EXTRA lists held-back LSEG codes outside the 45 markets", ex and "HP:OJc1" in ex[0] and
              "RH:ILS=" in ex[0] and " | 2 | " in ex[0], ex)
        check("T2q no BBG held-back rows outside the registered list",
              any(l == "EXTRA | BBG | held-back rows outside the expected tickers | 0" for l in lines), "")

        # ---------------------------------------------------------------- T3 planted values refused
        print("T3 planted values")
        for label, val in (("float", 101.25), ("numpy float", np.float64(3.5)), ("bool", True),
                           ("decimal text", "101.2500"), ("scientific text", "1e+16"), ("nan text", "nan"),
                           ("negative decimal in text", "level -0.37 seen"), ("numpy int", np.int64(5)),
                           ("date object", dt.date(2010, 1, 31))):
            rp_ = J.Report()
            rp_.add("ROW", "cocoa", val)
            out = rp_.final()
            check("T3a cell refused: %s" % label, len(out) == 1 and out[0].startswith("SELF-CHECK FAIL") and
                  repr(val) not in out[0] and str(val) not in out[0].split("|", 1)[1], out)
        rp_ = J.Report()
        rp_.meta("job", 1.5)
        check("T3b META float refused", rp_.final()[0].startswith("SELF-CHECK FAIL"), "")
        rp_ = J.Report()
        rp_.meta("level", "x")
        check("T3c META unknown key refused", rp_.final()[0].startswith("SELF-CHECK FAIL"), "")
        rp_ = J.Report()
        rp_.lines.append("ROW | cocoa | 98.765")            # bypassing add(): caught by the final scan
        check("T3d final scan catches a line that bypassed the cell check", rp_.final()[0].startswith(
            "SELF-CHECK FAIL"), "")
        orig_judge = J.judge

        def leaky_judge(c, row):
            o = orig_judge(c, row)
            if c["code"] == "SPGSIAP Index":
                o["months"] = 1234.5678                    # a value slipping into a count column
            return o
        J.judge = leaky_judge
        try:
            ll, _ = J.run(work, unt, "catalog")
        finally:
            J.judge = orig_judge
        check("T3e whole run with one float cell -> only SELF-CHECK FAIL, no table, value not printed",
              ll[0].startswith("SELF-CHECK FAIL") and len(ll) == 2 and "1234" not in "\n".join(ll), ll)

        def leaky_note(c, row):
            o = orig_judge(c, row)
            if c["code"] == "SPGSIAP Index":
                o["note"] = "last level %s" % 87.125
            return o
        J.judge = leaky_note
        try:
            ll, _ = J.run(work, unt, "catalog")
        finally:
            J.judge = orig_judge
        check("T3f float hidden in a text note -> SELF-CHECK FAIL", ll[0].startswith("SELF-CHECK FAIL") and
              "87.125" not in "\n".join(ll), ll)
        txt = "\n".join(l for l in lines if not l.startswith("META |"))
        check("T3g the normal report holds no decimal-looking text", not J.FLOATY.search(txt), "")

        # ---------------------------------------------------------------- T5 locks
        print("T5 locks")
        check("T5a mock locks differ from the registered ids -> MISMATCH, NOT AS REGISTERED",
              any("bbg_lock" in l and "MISMATCH" in l for l in lines) and
              any("lseg_lock" in l and "MISMATCH" in l for l in lines) and
              any(l.startswith("VERDICT | NOT AS REGISTERED") for l in lines), "")
        ob, ol = J.REG_BBG_LOCK, J.REG_LSEG_LOCK
        J.REG_BBG_LOCK, J.REG_LSEG_LOCK = bbg_lock, lseg_lock
        try:
            ll, _ = J.run(work, unt, "catalog")
        finally:
            J.REG_BBG_LOCK, J.REG_LSEG_LOCK = ob, ol
        check("T5b registered ids = mock ids -> AS REGISTERED both, VERDICT locks as registered",
              sum(1 for l in ll if "_lock |" in l and "AS REGISTERED" in l and "MISMATCH" not in l) == 2 and
              any(l == "VERDICT | locks as registered" for l in ll), [l for l in ll if "lock" in l.lower()])
        check("T5c untouched list matches the Bloomberg manifest", any("untouched_csv" in l and
                                                                      "matches the Bloomberg manifest" in l
                                                                      for l in lines), "")
        work2 = os.path.join(tmp, "work_edit")
        shutil.copytree(work, work2)
        with open(os.path.join(work2, "bbg", "catalog.csv"), "a", encoding="utf-8") as f:
            f.write("\n")
        ll, _ = J.run(work2, unt, "catalog")
        check("T5d catalog edited after the build -> DOES NOT MATCH and NOT AS REGISTERED",
              any("bbg_catalog" in l and "DOES NOT MATCH" in l for l in ll) and
              any(l.startswith("VERDICT | NOT AS REGISTERED") for l in ll), "")

        # ---------------------------------------------------------------- T4 presence mode
        print("T4 presence mode (design tables only)")
        pickle_calls.clear()
        pd.read_pickle = spy_rp
        try:
            pl, pg = J.run(work, unt, "presence-design")
        finally:
            pd.read_pickle = orig_rp
        po = sorted(os.path.basename(os.path.dirname(p)) + "/" + os.path.basename(p) for p in set(pg.opened)
                    if p.endswith(".pkl"))
        check("T4k presence mode reads design pickles only, never sealed",
              po == ["design/daily.pkl", "design/long.pkl", "design/monthly.pkl"] and not pg.refused, po)
        PR = rows_of(pl)
        r = [x for x in PR if x["code"] == "SPGSLHP Index" and x["where"] == "1/Returns"][0]
        check("T4l presence: lean hogs index 247 design months, exact design gap 5", (r["pmonths"], r["pgap"]) ==
              ("247", "5"), r)
        r = [x for x in PR if x["code"] == "GSCCEXR"][0]
        check("T4m presence: LSEG 312 design months, gap 0", (r["pmonths"], r["pgap"]) == ("312", "0"), r)
        r = [x for x in PR if x["code"] == "CC1 Comdty" and x["where"] == "6/DailyFutures"][0]
        check("T4n presence: daily row 36 design months (2008-2010), gap 0", (r["pmonths"], r["pgap"]) == ("36", "0"),
              r)
        check("T4o presence report passes the self-check; catalog mode shows '-'",
              pl[-2].startswith("SELF-CHECK PASS") and
              [x for x in R if x["code"] == "GSCCEXR"][0]["pmonths"] == "-", "")
        check("T4p work/ unchanged after presence mode", tree_hash(work) == before, "")

        # ---------------------------------------------------------------- T6 as the PC runner runs it
        print("T6 runner form")
        env = dict(os.environ, BBG_WORK=work, PYTHONPATH="")
        env.pop("B3_PRESENCE", None)
        p = subprocess.run([sys.executable, os.path.join("jobs", "b3_datacheck_v1.py")], cwd=local, env=env,
                           capture_output=True, text=True, timeout=600)
        out = p.stdout
        sha = hashlib.sha256(open(JOB, "rb").read()).hexdigest()
        check("T6a exit 0, header and END line", p.returncode == 0 and out.startswith("=== b3_datacheck_v1 ===") and
              "=== END ===" in out, (p.returncode, p.stderr[-800:]))
        check("T6b job sha256 and reader versions printed", ("META | job_sha256 | " + sha) in out and
              ("META | bbgdata | " + bbgdata.VERSION) in out and ("META | lsegdata | " + lsegdata.VERSION) in out,
              out[:600])
        check("T6c same table as in process (ROW lines identical)",
              rows_of(out.splitlines()) == R, "")
        check("T6d self-check pass, mode catalog", "SELF-CHECK PASS" in out and "META | mode | catalog" in out, "")
        check("T6e work/ unchanged after the runner run", tree_hash(work) == before, "")
        if keep:
            open(os.path.join(tmp, "b3_datacheck_v1.txt"), "w").write(out)
            print("kept:", tmp)
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)
    print("B3 DATACHECK SMOKE OK" if not FAILS else "B3 DATACHECK SMOKE FAILED: " + ", ".join(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
