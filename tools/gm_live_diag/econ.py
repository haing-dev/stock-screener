"""Why does the positions gate of the strategy record differ from the frozen record by up to 0.0016 (limit 0.002)?

One-off, READ-ONLY diagnostic (mode `econ` of .github/workflows/gm_live_diag.yml). The price store (data entry D4) pins
the 78 Yahoo monthly files, yet on freshly fetched inputs the gate still differs (book 0.0016, Economic trend 0.0015
with 20 sign differences). This compares the restored frozen inputs (branch macro-data, kept aside BEFORE the fetch)
with the freshly fetched inputs, BOTH with the price store applied exactly as tools/gm_live/record.py --store applies it
(tools.gm_live.store.rebuild on the raw folder), and runs the engine part of the record (as tools.gm_live.record
.engine_lines: D3 fills, E1 euro-rate splice, D2 UK fallback, live.compute) once per input set, each run in its own
process (no module cache is shared between runs).

Printed:
  0. the two base runs against the PC export (gm/site_data/rules_detail.csv.gz), and whether the 78 rebuilt Yahoo files
     are identical in both sets;
  1. every raw file the engine opened (audit hook on open) that is not one of the 78 stored Yahoo files: frozen vs
     fetched, observations dated <= 2026-09-30: rows identical / changed / only in frozen / only in fetched, the months
     concerned and the largest relative change; grouped by source;
  2. the gate cells 2024-01..2026-09 (gated markets): 40 largest |difference| per rule (export, frozen run, this run)
     and counts of cells with |difference| > 0.0005 by month and by market;
  3. attribution: the fetched set with ONE source group put back to its frozen copy (and the reverse: the frozen set
     with one group taken from the fetched set); "all non-Yahoo files frozen" must equal the frozen run exactly;
  4. the Economic trend sign differences: which theme reading changed, which single file restores the cell, and whether
     the file's changed observations are revisions of values the frozen file held or values it did not hold.

Nothing of the record is read or written except the published PC export; output = OUT_DIR/econ.md. Free public values,
file names, dates and counts only; the 14 licensed-path stock markets (live.REPORTED_ONLY) are never printed cell by
cell. A failed request is never made here (no download).

    python -m tools.gm_live_diag.econ OUT_DIR --frozen FROZEN_RAW --fetched FETCHED_RAW --store STORE_DIR --work WORK
    python -m tools.gm_live_diag.econ _rebuild RAW STORE FRESH          (internal, one process)
    python -m tools.gm_live_diag.econ _one RAW RUN_DIR                  (internal, one engine run in its own process)
"""
import argparse
import contextlib
import csv
import datetime as dt
import gzip
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import traceback
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VERSION = "gm_live_diag econ 1.0.0"
CUT = "2026-09-30"                 # observations dated on or before this day are compared
SMALL = 0.0005
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s, flush=True)


def section(title, fn):
    say("")
    say("## " + title)
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        say("SECTION FAILED: %s: %s" % (type(e).__name__, str(e)[:300]))
        for x in traceback.format_exc().strip().splitlines()[-4:]:
            say("    " + x)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# =====================================================================================================================
# internal: the store rebuild and one engine run, each in its own process
# =====================================================================================================================
def do_rebuild(raw, store, fresh):
    from tools.gm_live import live as L
    from tools.gm_live import record as RC
    from tools.gm_live import store as ST
    from gm import daily as DLm
    from gm import execution as EX
    L.setup(raw)
    gs = RC._quiet(DLm.yahoo_daily, "^GSPC")
    days0 = EX.nyse_days(seal=None, gspc=gs)                   # as record.run: days before the rebuild
    rb = ST.rebuild(raw, store, fresh, days0, ST.load(store))
    named = {n: c["info"].get("named", []) for n, c in rb["files"].items() if c["info"].get("named")}
    print(json.dumps({"files": len(rb["files"]), "store_commit": ST.head_of(store), "named": named}, default=str))
    return 0


def do_one(raw, run_dir):
    """The engine part of tools.gm_live.record.engine_lines (book run only: its market frame carries every rule's
    position), with an audit hook that lists every file opened under RAW."""
    rawabs = os.path.realpath(raw)
    opened = set()

    def hook(ev, args):
        if ev == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
            try:
                p = os.path.realpath(os.fsdecode(args[0]))
            except Exception:  # noqa: BLE001
                return
            if p.startswith(rawabs + os.sep):
                opened.add(os.path.relpath(p, rawabs))
    sys.addaudithook(hook)
    import pandas as pd
    from tools.gm_live import live as L
    from tools.gm_live import record as RC
    from tools.gm_live import rates as RT
    from gm import daily as DLm
    from gm import execution as EX
    os.makedirs(run_dir, exist_ok=True)
    t0 = time.time()
    M = L.setup(raw)
    gs = RC._quiet(DLm.yahoo_daily, "^GSPC")
    days0 = EX.nyse_days(seal=None, gspc=gs)
    fills_rows, fills = RC._quiet(RC.fill_plan, M["P"], M["DL"], days0)
    P = M["P"]
    with contextlib.redirect_stdout(io.StringIO()):
        with RC.filled(M, fills), RT.spliced(M, raw) as spl:
            m0 = RT.uk_stop_month(P)
            with RT.uk_fallback(M, m0):
                run_ = L.compute(M)
    rows = L.rows_from_frame(run_["mf"], L.FIRST, L.GATE_LAST)
    rows = [r for r in rows if L.GATE_FIRST <= r[0] <= L.GATE_LAST]
    L.write_csv_gz(os.path.join(run_dir, "rows.csv.gz"), rows)
    _h, ref_rows = L.read_csv_gz(os.path.join(ROOT, "gm", "site_data", "rules_detail.csv.gz"))
    ref_book = L.read_series_book(os.path.join(ROOT, "gm", "site_data", "series.csv"))
    g = L.gate(ref_rows, rows, run_["bk"]["net"], ref_book)
    info = {"gate_lines": L.gate_lines(g), "ok": bool(g["ok"]), "seconds": round(time.time() - t0, 1),
            "data_through": str(pd.DatetimeIndex(run_["days"]).max().date()), "uk_fallback_from": str(m0),
            "spliced": {k: str(v) for k, v in (spl or {}).items()} if isinstance(spl, dict) else str(spl),
            "fills": {k: [str(i) for i in v.index] for k, v in (fills or {}).items()},
            "config_problems": list(run_["config_problems"])}
    with open(os.path.join(run_dir, "info.json"), "w") as f:
        json.dump(info, f, indent=1, default=str)
    with open(os.path.join(run_dir, "opened.txt"), "w") as f:
        f.write("\n".join(sorted(opened)) + "\n")
    return 0


def sub(*args, timeout=1800):
    """Run an internal step in a fresh process. -> (ok, stdout tail)."""
    cmd = [sys.executable, "-m", "tools.gm_live_diag.econ"] + list(args)
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    tail = (p.stdout or "")[-3000:]
    if p.returncode != 0:
        err = (p.stderr or "").strip().splitlines()[-6:]
        return False, tail + "\n".join(err)
    return True, tail


# =====================================================================================================================
# file observations (generic readers; dates normalised to YYYY-MM-DD strings)
# =====================================================================================================================
MON = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov",
                                   "dec"), 1)}


def as_date(v):
    """A cell -> 'YYYY-MM-DD' or None (monthly dates -> day 01, quarters -> first day of the quarter's last month,
    years -> 12-31)."""
    if v is None:
        return None
    if hasattr(v, "year") and hasattr(v, "month") and hasattr(v, "day"):
        try:
            if 1800 < v.year < 2200:
                return "%04d-%02d-%02d" % (v.year, v.month, v.day)
        except Exception:  # noqa: BLE001
            return None
        return None
    if isinstance(v, float):
        if v.is_integer() and 1900 <= v <= 2100:
            return "%04d-12-31" % int(v)
        return None
    if isinstance(v, int):
        v = str(v)
    s = str(v).strip().strip('"').strip()
    if not s or len(s) > 24:
        return None
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return "%s-%s-%s" % m.groups()
    m = re.fullmatch(r"(\d{4})-(\d{2})", s)
    if m:
        return "%s-%s-01" % m.groups()
    m = re.fullmatch(r"(\d{4})/(\d{1,2})/(\d{1,2})", s)
    if m:
        return "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3)))
    m = re.fullmatch(r"(\d{1,2})[ -]([A-Za-z]{3})[A-Za-z]*[ -](\d{2,4})", s)
    if m and m.group(2).lower() in MON:
        y = int(m.group(3))
        y = y + (2000 if y < 50 else 1900) if y < 100 else y
        return "%04d-%02d-%02d" % (y, MON[m.group(2).lower()], int(m.group(1)))
    m = re.fullmatch(r"(\d{4})M(\d{2})", s)
    if m:
        return "%s-%s-01" % m.groups()
    m = re.fullmatch(r"(\d{4})-?Q([1-4])", s)
    if m:
        return "%s-%02d-01" % (m.group(1), 3 * int(m.group(2)))
    m = re.fullmatch(r"(\d{4})(\d{2})(\d{2})", s)
    if m and 1 <= int(m.group(2)) <= 12 and 1 <= int(m.group(3)) <= 31:
        return "%s-%s-%s" % m.groups()
    m = re.fullmatch(r"(\d{4})(\d{2})", s)
    if m and 1 <= int(m.group(2)) <= 12 and 1800 < int(m.group(1)) < 2200:
        return "%s-%s-01" % m.groups()
    m = re.fullmatch(r"(\d{4})(\.0)?", s)
    if m and 1900 <= int(m.group(1)) <= 2100:
        return "%s-12-31" % m.group(1)
    return None


def as_val(v):
    if v is None:
        return ""
    if isinstance(v, (int, float)):
        return float(v) if not (isinstance(v, float) and math.isnan(v)) else ""
    s = str(v).strip().strip('"').strip()
    try:
        x = float(s.replace(",", ""))
        return x if not math.isnan(x) else ""
    except ValueError:
        return s


SDMX_ATTR = {"OBS_VALUE", "TIME_PERIOD", "OBS_STATUS", "UNIT_MULT", "DECIMALS", "BASE_PER", "ACTION", "STRUCTURE",
             "STRUCTURE_ID", "STRUCTURE_NAME", "CONF_STATUS", "OBS_CONF", "PRICE_BASE", "DURABILITY"}


def grid_obs(grid, tag, out):
    """Generic grid (list of rows): a row whose FIRST cell is a date is a data row; a non-date row after data rows
    starts a new block. Key = (date, tag, block, column) -> value."""
    block, in_data = 0, False
    for row in grid:
        if not row:
            continue
        d = as_date(row[0])
        if d is None:
            if in_data:
                block += 1
                in_data = False
            continue
        in_data = True
        for j, c in enumerate(row[1:], 1):
            v = as_val(c)
            if v == "":
                continue
            out[(d, tag, block, j)] = v


def text_obs(text, tag, out):
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return "empty"
    hdr = [h.strip().strip('"') for h in rows[0]]
    low = [h.lower() for h in hdr]
    if "date" in low and "value" in low and len(hdr) <= 3:
        i, j = low.index("date"), low.index("value")
        for r in rows[1:]:
            if len(r) > max(i, j):
                d = as_date(r[i])
                v = as_val(r[j])
                if d is not None and v != "":
                    out[(d, tag, 0, "value")] = v
        return "date,value"
    if "TIME_PERIOD" in hdr and "OBS_VALUE" in hdr:
        ti, vi = hdr.index("TIME_PERIOD"), hdr.index("OBS_VALUE")
        dims = [k for k, h in enumerate(hdr) if h and h == h.upper() and re.fullmatch(r"[A-Z0-9_]+", h)
                and h not in SDMX_ATTR]
        for r in rows[1:]:
            if len(r) <= max(ti, vi):
                continue
            d = as_date(r[ti])
            v = as_val(r[vi])
            if d is None or v == "":
                continue
            out[(d, tag, "/".join(r[k] for k in dims if k < len(r)), "OBS_VALUE")] = v
        return "SDMX"
    grid_obs(rows, tag, out)
    return "grid"


def file_obs(path):
    """-> (kind, {key: value}); key[0] = date 'YYYY-MM-DD'."""
    out = {}
    low = path.lower()
    if low.endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            for n in sorted(z.namelist()):
                if n.lower().endswith((".csv", ".txt")):
                    text_obs(z.read(n).decode("utf-8", errors="replace"), n, out)
        return "zip", out
    if low.endswith((".xls", ".xlsx")):
        import pandas as pd
        with contextlib.redirect_stderr(io.StringIO()):
            sheets = pd.read_excel(path, sheet_name=None, header=None)
        for sn, df in sheets.items():
            grid = [[None if (isinstance(c, float) and math.isnan(c)) else c for c in r] for r in df.itertuples(
                index=False, name=None)]
            grid_obs(grid, sn, out)
        return "excel", out
    with open(path, "rb") as f:
        text = f.read().decode("utf-8-sig", errors="replace")
    return text_obs(text, "", out), out


def months_text(ms, limit=14):
    """Sorted 'YYYY-MM' strings -> compact ranges."""
    ms = sorted(set(ms))
    if not ms:
        return "-"
    rng = []
    a = b = ms[0]

    def nxt(m):
        y, mo = int(m[:4]), int(m[5:7])
        return "%04d-%02d" % (y + (mo == 12), 1 if mo == 12 else mo + 1)
    for m in ms[1:]:
        if m == nxt(b):
            b = m
        else:
            rng.append((a, b))
            a = b = m
    rng.append((a, b))
    txt = [a if a == b else "%s..%s" % (a, b) for a, b in rng]
    if len(txt) > limit:
        return "%s ... %s (%d ranges, %d months)" % (", ".join(txt[:limit // 2]), ", ".join(txt[-limit // 2:]),
                                                     len(txt), len(ms))
    return ", ".join(txt)


def compare_files(pf, pn):
    """Frozen vs fetched copy of one file. -> dict."""
    r = {"frozen": os.path.exists(pf), "fetched": os.path.exists(pn)}
    if r["frozen"] and r["fetched"] and sha(pf) == sha(pn):
        r["status"] = "same bytes"
        return r
    if not (r["frozen"] and r["fetched"]):
        r["status"] = "only in frozen" if r["frozen"] else "only in fetched"
    try:
        kf, A = file_obs(pf) if r["frozen"] else ("-", {})
        kn, B = file_obs(pn) if r["fetched"] else ("-", {})
    except Exception as e:  # noqa: BLE001
        r["status"] = r.get("status", "differs") + " (unreadable: %s)" % type(e).__name__
        return r
    r["kind"] = kf if kf != "-" else kn

    def rows_of(D):
        out = {}
        for k, v in D.items():
            out.setdefault(k[:3], {})[k[3:]] = v
        return out
    RA, RB = rows_of(A), rows_of(B)
    inA = {k for k in RA if k[0] <= CUT}
    inB = {k for k in RB if k[0] <= CUT}
    same = changed = 0
    ch_m, newm, gone_m = [], [], []
    rel = (0.0, None)
    newcells_m = []
    for k in sorted(inA & inB):
        a, b = RA[k], RB[k]
        if a == b:
            same += 1
            continue
        changed += 1
        ch_m.append(k[0][:7])
        for c in set(a) | set(b):
            x, y = a.get(c), b.get(c)
            if c not in a:
                newcells_m.append(k[0][:7])
            if isinstance(x, float) and isinstance(y, float) and x != y:
                d = abs(y / x - 1) if x != 0 else abs(y - x)
                if d > rel[0]:
                    rel = (d, k[0][:7])
    for k in sorted(inB - inA):
        newm.append(k[0][:7])
    for k in sorted(inA - inB):
        gone_m.append(k[0][:7])
    r.update(rows_same=same, rows_changed=changed, only_frozen=len(inA - inB), only_fetched=len(inB - inA),
             months_changed=sorted(set(ch_m)), months_new=sorted(set(newm)), months_gone=sorted(set(gone_m)),
             months_newcells=sorted(set(newcells_m)), maxrel=rel,
             after_frozen=len({k for k in RA if k[0] > CUT}), after_fetched=len({k for k in RB if k[0] > CUT}),
             last_frozen=max((k[0] for k in RA), default="-"), last_fetched=max((k[0] for k in RB), default="-"))
    if "status" not in r:
        r["status"] = "differs <= %s" % CUT if (changed or r["only_frozen"] or r["only_fetched"]) else \
            "same <= %s (differs after)" % CUT
    return r


GROUPS = (("OECD direct (SDMX files)", lambda b: b.startswith("oecd_")),
          ("FRED: OECD MEI rates / CPI / CLI, IMF", lambda b: re.match(r"(IR3TIB01|IRSTCI01|IRSTCB01|CPALTT01|INTDSR|"
                                                                       r"INTGST|[A-Z]{3}LOLITONOSTSAM)", b) is not None),
          ("BIS effective exchange rates (via FRED)", lambda b: re.fullmatch(r"NB[A-Z]{2}BIS\.csv", b) is not None),
          ("FRED: Fed H.10 daily FX", lambda b: b.startswith("DEX")),
          ("FRED: Treasury daily yields", lambda b: re.match(r"(DGS|DFII|T10YIE)", b) is not None),
          ("FRED: other", lambda b: re.fullmatch(r"[A-Z0-9]+\.csv", b) is not None and not b.startswith(("Y_", "D_"))),
          ("central banks", lambda b: b.startswith("cb_")),
          ("Yahoo daily D_", lambda b: b.startswith("D_")),
          ("Yahoo monthly Y_ outside the store", lambda b: b.startswith("Y_")),
          ("EIA", lambda b: b.startswith("eia_")),
          ("other", lambda b: True))


def group_of(rel):
    b = os.path.basename(rel)
    for g, f in GROUPS:
        if f(b):
            return g
    return "other"


# =====================================================================================================================
# comparisons of run rows
# =====================================================================================================================
def read_rows(run_dir):
    from tools.gm_live import live as L
    _h, rows = L.read_csv_gz(os.path.join(run_dir, "rows.csv.gz"))
    return rows


def cellmap(rows, gated=True):
    from tools.gm_live import live as L
    return {(r[0], r[2]): r for r in rows if L.GATE_FIRST <= r[0] <= L.GATE_LAST and
            ((r[2] not in L.REPORTED_ONLY) if gated else True)}


def sgn(x):
    return (x > 0) - (x < 0)


def rule_stats(A, B):
    """Two cell maps -> {rule: (maxdiff, n over SMALL, n over POS_TOL, sign differences, nonzero)}."""
    from tools.gm_live import live as L
    C = {c: i for i, c in enumerate(L.COLUMNS)}
    out = {}
    for f in L.POS_FIELDS:
        i = C[f]
        mx, small, over, sd, nz = 0.0, 0, 0, 0, 0
        for k in set(A) | set(B):
            a = L._num(A[k][i]) if k in A else 0.0
            b = L._num(B[k][i]) if k in B else 0.0
            d = abs(a - b)
            mx = max(mx, d)
            small += d > SMALL + L.EPS
            over += d > L.POS_TOL + L.EPS
            if a != 0 or b != 0:
                nz += 1
                sd += sgn(a) != sgn(b)
        out[f] = (mx, small, over, sd, nz)
    return out


def stats_line(st):
    return " | ".join("%s %.4f s%d" % (f, v[0], v[3]) for f, v in st.items())


# =====================================================================================================================
# the diagnostic
# =====================================================================================================================
def copytree(src, dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=False)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "_rebuild":
        return do_rebuild(*argv[1:4])
    if argv and argv[0] == "_one":
        return do_one(*argv[1:3])
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--frozen", required=True)
    ap.add_argument("--fetched", required=True)
    ap.add_argument("--store", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--budget-min", type=float, default=80.0, help="time budget for the single-file runs of part 4")
    a = ap.parse_args(argv)
    t_start = time.time()
    os.makedirs(a.out, exist_ok=True)
    W = os.path.abspath(a.work)
    os.makedirs(W, exist_ok=True)
    from tools.gm_live import live as L
    from tools.gm_live import store as ST
    C = {c: i for i, c in enumerate(L.COLUMNS)}
    say("# Positions gate: which fetched inputs move it (read-only; nothing recorded)")
    say("Run %s UTC | %s | observations compared up to %s | gate window %s..%s, gated markets only" % (
        dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), VERSION, CUT, L.GATE_FIRST, L.GATE_LAST))
    box = {}
    FZ, NW = os.path.join(W, "frozen_raw"), os.path.join(W, "fetched_raw")
    RUNS = os.path.join(W, "runs")
    os.makedirs(RUNS, exist_ok=True)

    def s_base():
        for lab, src, dst in (("frozen", a.frozen, FZ), ("fetched", a.fetched, NW)):
            copytree(src, dst)
            ok, tail = sub("_rebuild", dst, os.path.abspath(a.store), os.path.join(W, "fresh_" + lab))
            if not ok:
                raise RuntimeError("store rebuild failed on the %s set: %s" % (lab, tail[-600:]))
            js = json.loads(tail.strip().splitlines()[-1])
            say("%s set: price store applied (store commit %s; %d files rebuilt; files with notes: %s)" % (
                lab, js["store_commit"], js["files"], ", ".join("%s: %s" % (k, "; ".join(map(str, v))[:80])
                                                               for k, v in sorted(js["named"].items())) or "none"))
        diff, diff_in = [], []
        for n, w in ST.scope():
            rel = os.path.join("research", n) if os.path.exists(os.path.join(FZ, "research", n)) else n
            pf, pn = os.path.join(FZ, rel), os.path.join(NW, rel)
            if not (os.path.exists(pf) and os.path.exists(pn)) or sha(pf) != sha(pn):
                diff.append(n)
                c = compare_files(pf, pn)
                if c.get("rows_changed") or c.get("only_frozen") or c.get("only_fetched"):
                    diff_in.append(n)
        say("the 78 rebuilt Yahoo monthly files: identical bytes in both sets %d; differ %d (%s); of these differ in "
            "months <= %s: %d (%s)" % (78 - len(diff), len(diff), ", ".join(diff) or "-", CUT[:7], len(diff_in),
                                       ", ".join(diff_in) or "-"))
        for lab, d in (("frozen", FZ), ("fetched", NW)):
            t0 = time.time()
            ok, tail = sub("_one", d, os.path.join(RUNS, lab))
            if not ok:
                raise RuntimeError("engine run failed on the %s set: %s" % (lab, tail[-800:]))
            info = json.load(open(os.path.join(RUNS, lab, "info.json")))
            say("")
            say("### %s set + store against the PC export (%.0f s; data through %s; UK fallback from %s; fills %s)" % (
                lab, time.time() - t0, info["data_through"], info["uk_fallback_from"], info["fills"] or "none"))
            say("```")
            for x in info["gate_lines"]:
                say(x)
            say("```")
        box["F"] = cellmap(read_rows(os.path.join(RUNS, "frozen")))
        box["N"] = cellmap(read_rows(os.path.join(RUNS, "fetched")))
        _h, ref = L.read_csv_gz(os.path.join(ROOT, "gm", "site_data", "rules_detail.csv.gz"))
        box["X"] = cellmap(ref)
        say("fetched run against the frozen run (largest difference and sign differences per rule): %s" %
            stats_line(rule_stats(box["F"], box["N"])))
        of = set(open(os.path.join(RUNS, "frozen", "opened.txt")).read().split())
        on = set(open(os.path.join(RUNS, "fetched", "opened.txt")).read().split())
        box["opened"] = (of, on)
        say("files opened under the raw folder: frozen run %d, fetched run %d, opened in only one: %s" % (
            len(of), len(on), ", ".join(sorted(of ^ on)) or "none"))

    section("0. The two input sets with the price store applied, and their base runs", s_base)

    def s_files():
        of, on = box["opened"]
        names = set(ST.scope_names())
        files = sorted(f for f in (of | on) if os.path.basename(f) not in names)
        res = {}
        for f in files:
            res[f] = compare_files(os.path.join(FZ, f), os.path.join(NW, f))
        box["files"] = res
        by = {}
        for f in files:
            by.setdefault(group_of(f), []).append(f)
        box["groups"] = by
        say("%d files the engine opened besides the 78 stored Yahoo files; observations dated <= %s compared" % (
            len(files), CUT))
        for g, _fn in GROUPS:
            fl = by.get(g, [])
            if not fl:
                continue
            same = [f for f in fl if res[f]["status"] == "same bytes"]
            after = [f for f in fl if res[f]["status"].startswith("same <=")]
            dif = [f for f in fl if f not in same and f not in after]
            say("")
            say("### %s: %d files | same bytes %d | same up to %s, differ after %d | differ up to %s %d" % (
                g, len(fl), len(same), CUT[:7], len(after), CUT[:7], len(dif)))
            if after:
                say("  same up to %s (later rows only): %s" % (CUT[:7], ", ".join(
                    "%s (last %s -> %s)" % (os.path.basename(f), res[f].get("last_frozen", "-")[:10],
                                            res[f].get("last_fetched", "-")[:10]) for f in after)))
            for f in dif:
                r = res[f]
                if "rows_same" not in r:
                    say("  %-34s %s" % (f, r["status"]))
                    continue
                say("  %-34s %s [%s] rows same %d | changed %d | only frozen %d | only fetched %d | largest rel. "
                    "change %s | last obs %s -> %s" % (
                        f, r["status"], r.get("kind", "?"), r["rows_same"], r["rows_changed"], r["only_frozen"],
                        r["only_fetched"], "%.4g in %s" % r["maxrel"] if r["maxrel"][1] else "-",
                        r["last_frozen"][:10], r["last_fetched"][:10]))
                if r["months_changed"]:
                    say("      changed (revised) months: %s" % months_text(r["months_changed"]))
                if r["months_new"]:
                    say("      months only in fetched (<= %s): %s" % (CUT[:7], months_text(r["months_new"])))
                if r["months_gone"]:
                    say("      months only in frozen: %s" % months_text(r["months_gone"]))

    section("1. Input files other than the 78 stored Yahoo files: frozen vs fetched", s_files)

    def s_cells():
        X, F, N = box["X"], box["F"], box["N"]
        for f in L.POS_FIELDS:
            i = C[f]
            cells = []
            for k in set(X) | set(N):
                x = L._num(X[k][i]) if k in X else 0.0
                y = L._num(N[k][i]) if k in N else 0.0
                z = L._num(F[k][i]) if k in F else 0.0
                cells.append((abs(y - x), k, x, z, y))
            cells.sort(key=lambda t: (-t[0], t[1]))
            big = [c for c in cells if c[0] > SMALL + L.EPS]
            say("")
            say("### %s: largest |this run - export| (export | frozen run | this run = fetched + store)" % f)
            say("```")
            for d, k, x, z, y in cells[:40]:
                if d == 0:
                    break
                say("  %s %-14s %+.4f | %+.4f | %+.4f | diff %+.4f%s" % (k[0], k[1], x, z, y, y - x,
                                                                      "  sign" if sgn(x) != sgn(y) else ""))
            say("```")
            bm, bk = {}, {}
            for d, k, x, z, y in big:
                bm[k[0]] = bm.get(k[0], 0) + 1
                bk[k[1]] = bk.get(k[1], 0) + 1
            say("cells with |diff| > %.4f: %d | by month: %s | by market: %s" % (
                SMALL, len(big), ", ".join("%s %d" % kv for kv in sorted(bm.items())) or "-",
                ", ".join("%s %d" % kv for kv in sorted(bk.items(), key=lambda t: (-t[1], t[0]))) or "-"))
            fz = [c for c in cells if abs(c[4] - c[3]) > SMALL + L.EPS]
            say("cells with |this run - frozen run| > %.4f: %d" % (SMALL, len(fz)))

    section("2. Gate cells 2024-01..2026-09 (gated markets)", s_cells)

    def variant(name, base, donor, rels):
        """base set with the files rels taken from donor (deleted where the donor has none) -> run dir."""
        vd = os.path.join(W, "variant_raw")
        copytree(base, vd)
        for rel in rels:
            src, dst = os.path.join(donor, rel), os.path.join(vd, rel)
            if os.path.exists(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
            elif os.path.exists(dst):
                os.remove(dst)
        rd = os.path.join(RUNS, name)
        ok, tail = sub("_one", vd, rd)
        shutil.rmtree(vd, ignore_errors=True)
        if not ok:
            raise RuntimeError("engine run %s failed: %s" % (name, tail[-500:]))
        return cellmap(read_rows(rd))

    def s_attr():
        X, F, N = box["X"], box["F"], box["N"]
        res, by = box["files"], box["groups"]
        changed = {g: [f for f in fl if res[f]["status"] != "same bytes"] for g, fl in by.items()}
        box["changed"] = changed
        names = set(ST.scope_names())
        allf = set()
        for d in (FZ, NW):
            for dp, _dn, fn in os.walk(d):
                for x in fn:
                    rel = os.path.relpath(os.path.join(dp, x), d)
                    if os.path.basename(rel) not in names:
                        allf.add(rel)
        say("per variant: largest |difference| and sign differences per rule, against the export (gate) and against "
            "the frozen run; 'restores' = econ sign-difference cells of the fetched run (vs export) whose econ value "
            "equals the frozen run's again")
        sdc = [k for k in sorted(set(X) | set(N)) if sgn(L._num(X[k][C["econ"]]) if k in X else 0.0) !=
               sgn(L._num(N[k][C["econ"]]) if k in N else 0.0)]
        box["sdc"] = sdc
        box["restore"] = {}

        moved = [k for k in sdc if (N[k][C["econ"]] if k in N else "") != (F[k][C["econ"]] if k in F else "")]
        box["moved"] = moved
        say("of the %d econ sign differences against the export, %d are moved by the fetched data (fetched run != frozen "
            "run); the other %d are already in the frozen run" % (len(sdc), len(moved), len(sdc) - len(moved)))

        def restored(V):
            rest = [k for k in moved if k in V and k in F and V[k][C["econ"]] == F[k][C["econ"]]]
            back = [k for k in sdc if sgn(L._num(V[k][C["econ"]]) if k in V else 0.0) ==
                    sgn(L._num(X[k][C["econ"]]) if k in X else 0.0)]
            return rest, back
        box["restored"] = restored

        def show(name, V, key):
            sx, sf = rule_stats(X, V), rule_stats(F, V)
            rest, back = restored(V)
            box["restore"][key] = (set(rest), set(back))
            say("  %-58s vs export: %s" % (name, stats_line(sx)))
            say("  %-58s vs frozen: %s | econ cells restored exactly %d of %d moved, sign back to the export %d of %d" % (
                "", stats_line(sf), len(rest), len(moved), len(back), len(sdc)))
        say("```")
        show("fetched + store (no file put back)", N, "fetched")
        show("frozen + store", F, "frozen")
        t0 = time.time()
        V = variant("all_frozen", NW, FZ, sorted(allf))
        show("ALL non-Yahoo files frozen (fetched Y files)", V, "all_frozen")
        say("```")
        exact = rule_stats(F, V)
        say("all non-Yahoo files frozen = frozen run exactly: %s (%.0f s per engine run)" % (
            "YES (0.0000 in every rule)" if all(v[0] == 0 for v in exact.values()) else "NO: " + stats_line(exact),
            time.time() - t0))
        say("")
        say("```")
        for g, _fn in GROUPS:
            fl = changed.get(g, [])
            if not fl:
                continue
            V = variant("put_back_" + re.sub(r"\W+", "_", g), NW, FZ, fl)
            show("fetched, %s FROZEN (%d files)" % (g, len(fl)), V, "put_back|" + g)
            V = variant("take_" + re.sub(r"\W+", "_", g), FZ, NW, fl)
            show("frozen, %s FETCHED (%d files)" % (g, len(fl)), V, "take|" + g)
        say("```")

    section("3. Attribution by source group", s_attr)

    def s_econ():
        X, F, N = box["X"], box["F"], box["N"]
        sdc, res, changed = box["sdc"], box["files"], box["changed"]
        th = ("s_econ", "infl", "trade", "monetary", "risk")
        say("econ sign differences of the fetched run against the export: %d (cells; export | frozen run | fetched)" %
            len(sdc))
        say("```")
        for k in sdc:
            x = X[k][C["econ"]] if k in X else ""
            z = F[k][C["econ"]] if k in F else ""
            y = N[k][C["econ"]] if k in N else ""
            moved = [t for t in th if k in F and k in N and F[k][C[t]] != N[k][C[t]]]
            base = [t for t in th if k in X and k in F and X[k][C[t]] != F[k][C[t]]]
            say("  %s %-12s econ %s | %s | %s | themes moved by the fetched data: %s | already different in the "
                "frozen run: %s" % (k[0], k[1], x or "0", z or "0", y or "0", ", ".join(
                    "%s %s->%s" % (t, F[k][C[t]], N[k][C[t]]) for t in moved) or "none", ", ".join(base) or "none"))
        say("```")
        grp = [k.split("|", 1)[1] for k, (ex, bk) in box["restore"].items()
               if k.startswith(("put_back|", "take|")) and (ex or bk)]
        grp = sorted(set(grp))
        pri = ("BIS effective exchange rates (via FRED)", "FRED: other", "OECD direct (SDMX files)",
               "FRED: OECD MEI rates / CPI / CLI, IMF", "central banks", "FRED: Treasury daily yields")
        grp.sort(key=lambda g: pri.index(g) if g in pri else len(pri))
        cand = []
        for g in grp:
            cand += [f for f in changed.get(g, []) if res[f]["status"] not in ("same bytes",)]
        say("groups whose put-back or take-over moves at least one of these cells back: %s" % (", ".join(grp) or "none"))
        say("single-file put-back runs (fetched set, ONE file frozen): %d candidate files" % len(cand))
        found = {}
        budget = a.budget_min * 60
        t0 = time.time()
        skipped = []
        say("```")
        for f in cand:
            if time.time() - t0 > budget:
                skipped.append(f)
                continue
            V = variant("file_" + re.sub(r"\W+", "_", f), NW, FZ, [f])
            rest, back = box["restored"](V)
            st = rule_stats(N, V)
            sx = rule_stats(X, V)
            say("  %-34s econ cells restored exactly %d of %d moved, sign back %d of %d | vs fetched run: %s | vs export: "
                "book %.4f econ %.4f s%d" % (f, len(rest), len(box["moved"]), len(back), len(sdc), stats_line(st),
                                             sx["book"][0],
                                        sx["econ"][0], sx["econ"][3]))
            for k in set(rest) | set(back):
                found.setdefault(k, []).append(f + ("" if k in rest else " (sign)"))
        say("```")
        if skipped:
            say("not run (time budget): %s" % ", ".join(skipped))
        say("")
        say("per sign-difference cell: the file(s) whose frozen copy alone restores it")
        say("```")
        for k in sdc:
            if k not in box["moved"]:
                say("  %s %-12s same econ value in the frozen run (not caused by the fetched data)" % k)
                continue
            say("  %s %-12s %s" % (k[0], k[1], ", ".join(found.get(k, [])) or "none alone"))
        say("```")
        say("")
        say("the files found: revisions of values the frozen file held (a) vs values the frozen file did not hold (b), "
            "observations <= %s" % CUT)
        for f in sorted({x.replace(" (sign)", "") for v in found.values() for x in v}):
            r = res[f]
            say("  %s: (a) revised rows %d, months %s" % (f, r.get("rows_changed", 0),
                                                          months_text(r.get("months_changed", []))))
            say("  %s  (b) rows not in the frozen file %d, months %s%s" % (
                " " * len(f), r.get("only_fetched", 0), months_text(r.get("months_new", [])),
                ("; new columns in existing rows: %s" % months_text(r["months_newcells"])) if r.get("months_newcells")
                else ""))

    section("4. Economic trend sign differences: themes and files", s_econ)

    say("")
    say("total time %.0f min" % ((time.time() - t_start) / 60))
    with open(os.path.join(a.out, "econ.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
