"""Data entry D6: UK 3-month rate from the Bank of England's 3-month OIS (SONIA swap) rate, fifth attempt for D2
(gm/CHANGES.md, first entry "data: D6, ...", registered 2026-12-22 in 6cd2b93 as corrected by the referee,
docs/research/weakness_check/checks/REFEREE_D6_UK_OIS_RATE.md, BEFORE this code and BEFORE the candidate's data is read
again). Paper research only. gm/ is not edited: the splice and the per-month fallback swap module attributes in-process
and restore them on exit.

Candidate = the third attempt's (c) exactly (entry item 1): the workbooks are read with tools/gm_live/rates.py's own
read_xlsx and ois_sheet_values, the workbook-name rule and the sheet rule of rates.parse_ois_zip, and the month values of
rates.boe_ois (month-end archive, then months after its last month from the latest file's daily workbook, value = the
last observation dated in the month). parse_days() keeps each observation's date and workbook on top of that rule (the
store, the SETTLED rule and the D5 completeness rule need the dates); read_fetch() checks that its months and values are
exactly rates.boe_ois's on the same bytes (a difference = a code fault, never silently used).

  parse_days(data, kind)                 one zip -> {date: (value, workbook)}, per-workbook report (first / last date)
  candidate(arch, latest)                the month values of rates.boe_ois with the observation date and workbook
  read_fetch(raw_dir) -> Fetch           the two zips the live workflows download into RAW/research/boe_yc/ (item 9 (d))
  m_rule(decision_month), resolve_m()    item 9 (b): M = latest published decision month + 1, never before 2026-12
  live_guard(latest_json, dry_run)       check M3 / S5: a real run needs SPLICE_M; no published decision >= SPLICE_M
                                         that a D6 run did not write
  load_store / plan_store / append / verify   item 9 (c): rates/boe_ois3m_GB.csv on branch gm-price-store
  guard(store, fetch)                    item 9 (c) / 7 (g): more than half of the stored months differ -> unreadable
  prepare(...) -> state                  everything a run with --d6 needs (values, M, settled months, guard, dates)
  spliced_gb(M, state)                   item 9 (a): gm.panel.rate3m("GB") takes the D6 value for months >= M
  uk_gaps(P) / uk_fallback_months(M, g)  item 9 (e): the three UK markets hold no position at each month without a rate
  d5_series(state)                       item 9 (f): D5 item 1 (g), the Bank's daily OIS workbook with the store
  gb_flag(state, gaps, dm)               item 9 (h): health flag gb_rate
python -m tools.gm_live.d6 fetch RAW_DIR | append STORE_DIR LIST_CSV | verify STORE_DIR [--prev PREV] | m-rule LATEST_JSON
Stdlib at import (the one-off check in .github/workflows/gm_d2_check.yml installs nothing); pandas only inside the
functions the live run uses.
"""
import argparse
import contextlib
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from tools.gm_live import rates as RT  # noqa: E402

VERSION = "gm_d6-1.0.1"   # 1.0.1: code check CHECK_D6_CODE.md S5 (live_guard), S6 (append before STORE_FROM)
SOURCE = "Bank of England, yield curve data (OIS / SONIA spot curve, short end, 3 months)"   # referee S3
M_FLOOR = "2026-12"             # item 9 (b): never earlier than 2026-12
SPLICE_M = "2026-12"            # item 9 (b): set ONLY by the commit that switches D6 on (item 11 (f)), to
#                                 m_rule(latest.json decision_month on gm-live-record at that commit); never changed after
STORE_FROM = "2026-02"          # item 9 (c): settled months from 2026-02 on
STORE_FILE = "rates/boe_ois3m_GB.csv"   # item 9 (c): on branch gm-price-store, outside D4's 78-file manifest
STORE_HEADER = ("month", "obs_date", "value", "workbook")
DIFF_TOL = 0.005                # item 9 (c)
FETCH_SUB = ("research", "boe_yc")      # item 9 (d): RAW/research/boe_yc/<file>
ARCHIVE_FILE = "oismonthedata.zip"
LATEST_FILE = "latest-yield-curve-data.zip"
FALLBACK_FROM = RT.LIVE_FROM    # item 9 (e): decision months from 2026-10 (= the third attempt's item 4)
UK_MARKETS = RT.UK_MARKETS      # item 9 (e): fx_gbp, bd_gb_10y, st_gb_5y
D5_MARKETS = ("fx_gbp", "bd_gb_10y", "st_gb_5y", "eq_gb_ftse")    # item 9 (f)
D5_NAME = "boe_ois3m"           # the D5 series name of item (g)
SOURCE_ERRORS = ("URLError", "HTTPError", "TimeoutError", "timeout", "ConnectionError", "ConnectionResetError",
                 "RemoteDisconnected", "IncompleteRead", "BadZipFile", "FileNotFoundError", "SSLError", "OSError")


class D6Error(RuntimeError):
    """The D6 store cannot be read, or an append-only check failed."""


D6_TOOL_RE = r"gm_live-2\.6\.\d+-d4"   # check S5: the tool string a record.py --d6 run writes into latest.json


def ym(d):
    return "%04d-%02d" % (d.year, d.month)


def add_months(m, k):
    y, mo = int(m[:4]), int(m[5:7]) + k
    while mo > 12:
        y, mo = y + 1, mo - 12
    while mo < 1:
        y, mo = y - 1, mo + 12
    return "%04d-%02d" % (y, mo)


def month_range(a, b):
    out, m = [], a
    while m <= b:
        out.append(m)
        m = add_months(m, 1)
    return out


def err_text(e):
    """Error type only (and an HTTP status code); never the text of a failed request (it can carry a URL with a key)."""
    code = getattr(e, "code", None)
    return type(e).__name__ + (" %s" % code if isinstance(code, int) else "")


# =====================================================================================================================
# item 1: the candidate, read exactly as the third attempt's (c), with the observation dates kept
# =====================================================================================================================
def parse_days(data, kind):
    """rates.parse_ois_zip's rule (same workbook-name rule, same sheet rule, rates.read_xlsx, rates.ois_sheet_values,
    later workbooks in name order win a day they share) keeping every observation. -> ({date: (value, workbook)},
    info {read: [{workbook, sheet, maturity_row, column, days, first, last}], not_read, sheet_missing})."""
    z = zipfile.ZipFile(io.BytesIO(data))
    info = {"read": [], "not_read": [], "sheet_missing": []}
    by_day = {}
    for n in sorted(z.namelist()):
        b = os.path.basename(n)
        if "OIS" not in b.upper() or kind not in b.lower():
            continue
        if not b.lower().endswith(".xlsx"):
            if b.lower().endswith(".xls"):
                info["not_read"].append(b)
            continue
        wb = RT.read_xlsx(z.read(n))
        sh = next((k for k in wb if re.search(r"spot,?\s*short end\s*$", k.strip(), re.I)), None)
        if sh is None:
            info["sheet_missing"].append(b)
            continue
        vals, mrow, col = RT.ois_sheet_values(wb[sh])
        ds = sorted(vals)
        info["read"].append({"workbook": b, "sheet": sh, "maturity_row": mrow, "column": col, "days": len(vals),
                             "first": ds[0].isoformat() if ds else None, "last": ds[-1].isoformat() if ds else None})
        for d in ds:
            by_day[d] = (vals[d], b)
    return by_day, info


def month_ends(by_day):
    """{YYYY-MM: (date, value, workbook)} = the last observation dated in each month."""
    out = {}
    for d in sorted(by_day):
        out[ym(d)] = (d, by_day[d][0], by_day[d][1])
    return out


def candidate(arch_days, latest_days):
    """rates.boe_ois's combination on parsed days: archive months, then the latest file's months after the archive's
    last month. -> ({YYYY-MM: (date, value, workbook, 'archive' / 'daily')}, months added from the latest file)."""
    am = month_ends(arch_days or {})
    out = {m: v + ("archive",) for m, v in am.items()}
    top = max(am) if am else ""
    added = []
    for m, v in month_ends(latest_days or {}).items():
        if m > top:
            out[m] = v + ("daily",)
            added.append(m)
    return out, sorted(added)


class Fetch(object):
    """What one run read from the two zips. months {m: (date, value, workbook, src)}; archive_months; daily_dates (every
    observation date of the latest file's daily workbooks); dates (every observation date read); info; errors."""

    def __init__(self):
        self.months, self.archive_months, self.daily_dates, self.dates = {}, set(), [], []
        self.info = {"archive": None, "latest": None, "latest_months_added": []}
        self.errors = {}
        self.same_as_rates = None


def read_fetch(raw_dir=None, arch_bytes=None, latest_bytes=None):
    """Item 9 (d): the two zips in RAW/research/boe_yc (or the bytes given). A missing or unreadable zip is recorded in
    .errors (the run goes on: item 7 (f)). The month values are checked against rates.boe_ois on the same bytes."""
    f = Fetch()
    blobs = {}
    for key, name, given in (("archive", ARCHIVE_FILE, arch_bytes), ("latest", LATEST_FILE, latest_bytes)):
        if given is not None:
            blobs[key] = given
            continue
        p = os.path.join(raw_dir or "", *(FETCH_SUB + (name,)))
        if not raw_dir or not os.path.exists(p):
            f.errors[key] = "missing file"
            continue
        with open(p, "rb") as fh:
            blobs[key] = fh.read()
    days = {}
    for key, kind in (("archive", "month end"), ("latest", "daily")):
        if key not in blobs:
            continue
        try:
            days[key], f.info[key] = parse_days(blobs[key], kind)
        except Exception as e:                                   # noqa: BLE001  (a file the parser cannot open)
            f.errors[key] = err_text(e)
    if "archive" not in days:                                    # rates.boe_ois needs the archive first
        return f
    f.months, f.info["latest_months_added"] = candidate(days["archive"], days.get("latest"))
    f.archive_months = set(month_ends(days["archive"]))
    f.daily_dates = sorted(days.get("latest", {}))
    f.dates = sorted(set(days["archive"]) | set(days.get("latest", {})))

    def getter(url, binary=False):
        if url == RT.OIS_ARCHIVE:
            return blobs["archive"]
        if url == RT.OIS_LATEST and "latest" in blobs and "latest" not in f.errors:
            return blobs["latest"]
        raise OSError("not read")
    try:
        rm, _ri = RT.boe_ois(getter)
        f.same_as_rates = rm == {m: v[1] for m, v in f.months.items()}
    except Exception as e:                                       # noqa: BLE001
        f.same_as_rates = False
        f.errors["rates.boe_ois"] = err_text(e)
    return f


def fetch(raw_dir, getter=None):
    """Item 9 (d): download the two zips into RAW/research/boe_yc (a failed download leaves the old file, or none).
    -> {file: bytes or error type}. Prints sizes and error types only."""
    g = getter or RT.get
    d = os.path.join(raw_dir, *FETCH_SUB)
    os.makedirs(d, exist_ok=True)
    out = {}
    for url, name in ((RT.OIS_ARCHIVE, ARCHIVE_FILE), (RT.OIS_LATEST, LATEST_FILE)):
        try:
            b = g(url, binary=True)
            zipfile.ZipFile(io.BytesIO(b))                       # not a zip (an error page): keep the old file
            with open(os.path.join(d, name + ".part"), "wb") as fh:
                fh.write(b)
            os.replace(os.path.join(d, name + ".part"), os.path.join(d, name))
            out[name] = len(b)
        except Exception as e:                                   # noqa: BLE001
            out[name] = err_text(e)
    return out


# =====================================================================================================================
# item 9 (b): the splice month M
# =====================================================================================================================
def m_rule(decision_month):
    """M = the month after the latest decision month, never earlier than 2026-12."""
    if not decision_month:
        return M_FLOOR
    return max(add_months(str(decision_month)[:7], 1), M_FLOOR)


def latest_decision(latest_json):
    """decision_month of a latest.json (gm-live-record), or None."""
    if not latest_json or not os.path.exists(latest_json):
        return None
    with open(latest_json, encoding="utf-8") as f:
        return json.load(f).get("decision_month")


_UNSET = object()


def resolve_m(latest_json=None, fixed=_UNSET):
    """-> (M, how, decision month read). fixed = SPLICE_M unless given: when set (the switch-on commit) it is used as
    it stands, whatever latest.json says now (later runs never move M); when not set (before switch-on: the dry run of
    item 11 (e)) M is computed by the rule from latest.json, marked provisional. Neither -> D6Error."""
    fixed = SPLICE_M if fixed is _UNSET else fixed
    dm = latest_decision(latest_json)
    if fixed is not None:
        if not re.fullmatch(r"\d{4}-\d{2}", str(fixed)) or str(fixed) < M_FLOOR:
            raise D6Error("SPLICE_M %r is not a month on or after %s" % (fixed, M_FLOOR))
        return str(fixed), "fixed at switch-on (SPLICE_M)", dm
    if latest_json is None or not os.path.exists(latest_json):
        raise D6Error("D6 is not switched on (SPLICE_M unset) and no latest.json was given (--d6-latest): M cannot be "
                      "set by the rule of item 9 (b)")
    return m_rule(dm), "provisional: SPLICE_M unset, by the rule from latest.json", dm


def live_guard(latest_json=None, dry_run=False, fixed=_UNSET):
    """Code check CHECK_D6_CODE.md M3 and S5, before anything is read. M3: a run that is not a dry run needs SPLICE_M
    (set only by the switch-on commit, item 11 (f)); before it only the dry run may take M from --d6-latest. S5: with
    SPLICE_M set, a --d6-latest whose decision_month is SPLICE_M or later must have been written by a D6 run (tool
    gm_live-2.6.x-d4): otherwise a decision was published between the switch-on's reading of latest.json and the commit
    (M would equal a published decision month). Raises D6Error; returns the M it checked against (or None)."""
    fixed = SPLICE_M if fixed is _UNSET else fixed
    if fixed is None:
        if not dry_run:
            raise D6Error("--d6 without --dry-run needs SPLICE_M, set only by the switch-on commit (data entry D6 item "
                          "11 (f)); before it only the dry run may take M from --d6-latest")
        return None
    if latest_json and os.path.exists(latest_json):
        with open(latest_json, encoding="utf-8") as f:
            js = json.load(f)
        dm, tool = js.get("decision_month"), js.get("tool")
        if dm and str(dm)[:7] >= str(fixed) and not re.fullmatch(D6_TOOL_RE, str(tool or "")):
            raise D6Error("--d6-latest names decision month %s (on or after SPLICE_M %s) written by %r, not by a D6 run: "
                          "a decision was published between the switch-on's reading of latest.json and its commit "
                          "(check S5); M must be set again before any --d6 run" % (dm, fixed, tool))
    return str(fixed)


# =====================================================================================================================
# item 9 (c): the store
# =====================================================================================================================
def store_path(store_dir):
    return os.path.join(store_dir, *STORE_FILE.split("/"))


def load_store(store_dir):
    """-> {YYYY-MM: [month, obs_date, value text, workbook]} ({} when the file does not exist yet)."""
    p = store_path(store_dir)
    if not os.path.exists(p):
        return {}
    with open(p, newline="", encoding="utf-8") as f:
        rd = list(csv.reader(f))
    if not rd or tuple(rd[0]) != STORE_HEADER:
        raise D6Error("%s: the header is not %s" % (STORE_FILE, ",".join(STORE_HEADER)))
    out, last = {}, None
    for r in rd[1:]:
        if not r:
            continue
        if len(r) != 4 or not re.fullmatch(r"\d{4}-\d{2}", r[0]) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r[1]):
            raise D6Error("%s: bad row %r" % (STORE_FILE, r[:2]))
        if last is not None and r[0] <= last:
            raise D6Error("%s: months not in strict order at %s" % (STORE_FILE, r[0]))
        if r[1][:7] != r[0]:
            raise D6Error("%s: observation date %s is not in month %s" % (STORE_FILE, r[1], r[0]))
        try:
            v = float(r[2])
        except ValueError:
            raise D6Error("%s: bad value in %s" % (STORE_FILE, r[0]))
        if v != v or v in (float("inf"), float("-inf")):
            raise D6Error("%s: value in %s is not finite" % (STORE_FILE, r[0]))
        out[r[0]] = list(r)
        last = r[0]
    return out


def write_store(store_dir, rows):
    p = store_path(store_dir)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(STORE_HEADER)
        w.writerows(sorted(rows, key=lambda r: r[0]))


def append(store_dir, rows):
    """Adds the rows (never a month already stored, never a month before STORE_FROM: item 9 (c), check S6), checks
    append-only against the state before. -> rows in total."""
    for r in rows:
        if not re.fullmatch(r"\d{4}-\d{2}", str(r[0])) or str(r[0]) < STORE_FROM:
            raise D6Error("append: %r is not a month from %s on (item 9 (c): settled months from %s)" % (
                r[0], STORE_FROM, STORE_FROM))
    before = load_store(store_dir)
    for r in rows:
        if r[0] in before:
            raise D6Error("append: %s is already stored (a stored month is never replaced)" % r[0])
    if len({r[0] for r in rows}) != len(rows):
        raise D6Error("append: a month is listed twice")
    write_store(store_dir, list(before.values()) + [list(r) for r in rows])
    after = load_store(store_dir)
    for m, r in before.items():
        if after.get(m) != r:
            raise D6Error("append-only check failed after writing: %s" % m)
    if len(after) != len(before) + len(rows):
        raise D6Error("append: row count after writing is not the count before plus the rows added")
    return len(after)


def verify(store_dir, prev_dir=None):
    """The file reads; with prev_dir every row of the earlier copy is still there unchanged. -> (rows, rows added)."""
    new = load_store(store_dir)
    added = 0
    if prev_dir:
        old = load_store(prev_dir)
        for m, r in old.items():
            if new.get(m) != r:
                raise D6Error("append-only check failed: %s %s" % (STORE_FILE, m))
        added = len(new) - len(old)
    return len(new), added


def write_list(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(STORE_HEADER)
        w.writerows(rows)


def read_list(path):
    with open(path, newline="", encoding="utf-8") as f:
        rd = list(csv.reader(f))
    if not rd or tuple(rd[0]) != STORE_HEADER:
        raise D6Error("the D6 append list's header is not %s" % ",".join(STORE_HEADER))
    return [list(r) for r in rd[1:] if r]


def guard(store, fx):
    """Items 9 (c) and 7 (g): the stored months present in the fetch; those whose fetched value differs from the stored
    one by more than 0.005 point (printed); unreadable when MORE than half of them differ. -> dict."""
    present = sorted(m for m in store if m in fx.months)
    diff = [(m, float(store[m][2]), fx.months[m][1]) for m in present if abs(fx.months[m][1] - float(store[m][2])) >
            DIFF_TOL]
    return {"present": len(present), "differ": diff, "unreadable": bool(present) and len(diff) * 2 > len(present)}


def settled(m, fx, days):
    """Item 9 (c): month m is SETTLED when it is in the month-end archive, or the daily workbook holds an observation
    dated in m and one dated on or after f(m + 1), the first NYSE day of the next month (D5 item 2's calendar)."""
    if m in fx.archive_months:
        return True
    from tools.gm_live import sources as SRC
    import pandas as pd
    f1 = SRC.first_day(days, pd.Period(m, "M") + 1)
    if f1 is None:
        return False
    f1 = f1.date()
    return any(ym(d) == m for d in fx.daily_dates) and any(d >= f1 for d in fx.daily_dates)


def plan_store(store, fx, readable, days):
    """Item 9 (c): every SETTLED month from 2026-02 the store does not hold, from a readable fetch. -> rows."""
    if not readable:
        return []
    rows = []
    for m in sorted(fx.months):
        if m < STORE_FROM or m in store or not settled(m, fx, days):
            continue
        d, v, wb, _src = fx.months[m]
        rows.append([m, d.isoformat(), repr(float(v)), wb])
    return rows


# =====================================================================================================================
# a run with --d6
# =====================================================================================================================
def prepare(raw_dir, store_dir, days, latest_json=None, fixed=_UNSET):
    """-> state dict: M (and how), fetch, guard, values {m: float} (stored months win; fetched months only from a
    readable fetch), settled months, rows to store, the D5 dates (store + readable fetch)."""
    M, how, dm_read = resolve_m(latest_json, fixed)
    store = load_store(store_dir)
    fx = read_fetch(raw_dir)
    if fx.same_as_rates is False:
        raise D6Error("the day-level reading of the two zips differs from rates.boe_ois (the third attempt's code): %s"
                      % (fx.errors.get("rates.boe_ois") or "month values differ"))
    g = guard(store, fx)
    readable = bool(fx.months) and not g["unreadable"]
    vals = {m: float(r[2]) for m, r in store.items()}
    if readable:
        for m, v in fx.months.items():
            vals.setdefault(m, float(v[1]))
    rows = plan_store(store, fx, readable, days)
    dates = {dt.date.fromisoformat(r[1]) for r in store.values()}
    if readable:
        dates |= set(fx.dates)
    sett = sorted(m for m in fx.months if readable and m >= STORE_FROM and settled(m, fx, days))
    return {"M": M, "how": how, "decision_read": dm_read, "store": store, "fetch": fx, "guard": g,
            "readable": readable, "values": vals, "rows": rows, "settled": sett, "dates": sorted(dates),
            "latest_settled": max(set(sett) | set(store)) if (sett or store) else None}


@contextlib.contextmanager
def spliced_gb(M_, state):
    """Item 9 (a): while active, gm.panel.rate3m("GB") takes the D6 value for every rate month m >= M that has one;
    every other month (and every other country) is the engine's own. No level adjustment. Restored on exit."""
    import pandas as pd
    P = M_["P"]
    orig = P.rate3m
    m0 = pd.Period(state["M"], "M")
    vals = {pd.Period(k, "M"): v for k, v in state["values"].items() if pd.Period(k, "M") >= m0}
    used = []

    def rate3m(cc, _o=orig):
        r = _o(cc)
        if cc != "GB" or not vals:
            return r
        r = r.copy()
        for p, x in sorted(vals.items()):
            if p in r.index:
                r.loc[p] = x
                if str(p) not in used:
                    used.append(str(p))
        return r
    P.rate3m = rate3m
    try:
        yield used
    finally:
        P.rate3m = orig


def uk_gaps(P, live_from=FALLBACK_FROM):
    """Item 9 (e): the runs of decision months >= 2026-10 at which gm.panel.rate3m("GB"), as read, has no value.
    -> [(first, last or None)]: last None = the run reaches the end of the rate's months (a trailing gap, which then
    holds for every later month too, as the third attempt's code does)."""
    import pandas as pd
    r = P.rate3m("GB")
    lf = pd.Period(live_from, "M")
    idx = [p for p in r.index if p >= lf]
    if not idx:                                                  # the rate's months end before 2026-10: as uk_stop_month
        last = r.last_valid_index()
        return [] if (last is not None and last >= r.index[-1]) else [(str(lf), None)]
    out, start = [], None
    for p in idx:
        if pd.isna(r.loc[p]):
            start = p if start is None else start
        elif start is not None:
            out.append((str(start), str(p - 1)))
            start = None
    if start is not None:
        out.append((str(start), None))
    return out


def gap_months(gaps, upto=None):
    """The months of the gap runs (a trailing run up to `upto`)."""
    out = []
    for a, b in gaps:
        end = b if b is not None else (upto or a)
        if end >= a:
            out += month_range(a, end)
    return out


@contextlib.contextmanager
def uk_fallback_months(M_, gaps, markets=UK_MARKETS):
    """Item 9 (e) = the third attempt's item 4 per month: while active, gm.vol.estimate returns no volatility for the
    three UK markets at the months of each gap run (a trailing run: from its first month on, exactly as
    rates.uk_fallback), so they hold no position at those months only; every other month and market unchanged."""
    if not gaps:
        yield []
        return
    import numpy as np
    import pandas as pd
    VM = M_.get("VM")
    if VM is None:
        from gm import vol as VM
    orig = VM.estimate
    spans = [(pd.Period(a, "M"), pd.Period(b, "M") if b is not None else None) for a, b in gaps]

    def estimate(*a, _o=orig, **kw):
        v = _o(*a, **kw)
        cols = [c for c in markets if c in getattr(v, "columns", ())]
        if not cols:
            return v
        v = v.copy()
        idx = v.index
        per = isinstance(idx, pd.PeriodIndex)
        mask = np.zeros(len(idx), dtype=bool)
        for a, b in spans:
            lo = a if per else a.start_time
            m = idx >= lo
            if b is not None:
                m = m & ((idx <= b) if per else (idx <= b.end_time))
            mask |= np.asarray(m)
        v.loc[mask, cols] = np.nan
        return v
    VM.estimate = estimate
    try:
        yield gaps
    finally:
        VM.estimate = orig


def d5_series(state):
    """Item 9 (f): D5 item 1 (g) = the Bank's daily OIS workbook with the store; markets fx_gbp, bd_gb_10y, st_gb_5y,
    eq_gb_ftse; in scope for earning months t with t - 1 >= M (first_t = M + 1); not on the dead list."""
    import pandas as pd
    from tools.gm_live import sources as SRC
    obs = pd.DatetimeIndex(pd.to_datetime([d.isoformat() for d in state["dates"]])).normalize().unique().sort_values()
    s = SRC.Series(D5_NAME, "boe", [STORE_FILE, LATEST_FILE], D5_MARKETS, "3-month OIS (D6)", (lambda o=obs: o))
    s.first_t = pd.Period(state["M"], "M") + 1
    return s


def gb_flag(state, gaps, dm, upto=None):
    """Item 9 (h): health flag gb_rate (source and M, latest settled month, months under the fallback, unreadable)."""
    g = state["guard"]
    fx = state["fetch"]
    under = [m for m in gap_months(gaps, upto) if dm is None or m <= str(dm)]
    parts = ["UK 3-month rate from %s from %s on (data entry D6; M %s)." % (SOURCE, state["M"], state["how"]),
             "Latest settled month: %s." % (state["latest_settled"] or "none")]
    if under:
        parts.append("Months under the fallback (fx_gbp, bd_gb_10y and st_gb_5y hold no position): %s." % ", ".join(
            under))
    if g["unreadable"]:
        parts.append("The Bank's files were UNREADABLE this run: %d of %d stored months differ by more than %.3f point; "
                     "no fetched month was used or stored." % (len(g["differ"]), g["present"], DIFF_TOL))
    elif g["differ"]:
        parts.append("Fetched values that differ from the stored ones (the stored ones are used): %s." % ", ".join(
            "%s stored %s, fetched %s" % (m, a, b) for m, a, b in g["differ"]))
    if fx.errors:
        parts.append("Not read: %s." % ", ".join("%s (%s)" % (k, v) for k, v in sorted(fx.errors.items())))
    on = bool(under) or g["unreadable"] or bool(fx.errors) or not fx.months
    return {"id": "gb_rate", "line": "all", "level": "on" if on else "info", "text": " ".join(parts)}


def report_lines(state, gaps, used, dm, dry=False):
    """The D6 section of a run's status and its d6_report.txt."""
    fx, g = state["fetch"], state["guard"]
    L = ["## UK 3-month rate (data entry D6, %s)" % VERSION,
         "source: %s; M = %s (%s; latest decision read %s)" % (SOURCE, state["M"], state["how"],
                                                                 state["decision_read"] or "none")]
    for key in ("archive", "latest"):
        inf = fx.info.get(key)
        if key in fx.errors:
            L.append("%s zip: not read (%s)" % (key, fx.errors[key]))
        elif inf:
            for w in inf["read"]:
                L.append("%s zip: %s | sheet %s | maturity row %s, column %s | %d days, %s..%s" % (
                    key, w["workbook"], w["sheet"], w["maturity_row"], w["column"], w["days"], w["first"], w["last"]))
            for w in inf["sheet_missing"]:
                L.append("%s zip: %s | no 'spot, short end' sheet" % (key, w))
            for w in inf["not_read"]:
                L.append("%s zip: %s | .xls, listed not read" % (key, w))
    L.append("months read %d (%s..%s); stored months %d (store file %s); stored months in the fetch %d, differing by more "
             "than %.3f point %d -> %s" % (len(fx.months), min(fx.months) if fx.months else "-", max(fx.months) if
                                          fx.months else "-", len(state["store"]), STORE_FILE, g["present"], DIFF_TOL,
                                          len(g["differ"]), "UNREADABLE (no fetched month used or stored)" if
                                          g["unreadable"] else "readable" if fx.months else "nothing read"))
    for m, a, b in g["differ"]:
        L.append("  differs: %s stored %s fetched %r" % (m, a, b))
    L.append("settled months from %s: %s" % (STORE_FROM, ", ".join(state["settled"]) or "none"))
    L.append("months %s: %s" % ("that would be stored (dry run)" if dry else "to store", ", ".join(r[0] for r in
                                                                                                 state["rows"]) or "none"))
    L.append("rate months >= M spliced into gm.panel.rate3m('GB'): %s" % (", ".join(
        "%s %r" % (m, state["values"][m]) for m in used) or "none"))
    L.append("months under the fallback (per month, item 9 (e)): %s" % (", ".join(
        "%s..%s" % (a, b or "on") for a, b in gaps) or "none"))
    L.append("also moved by this rate (item 9 (g)): the excess returns of fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse; GB bond "
             "carry, GBP currency carry, eq_gb_ftse dividend-yield carry; the UK monetary theme of Economic trend")
    return L


# =====================================================================================================================
# command line
# =====================================================================================================================
def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m tools.gm_live.d6")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("fetch")
    a.add_argument("raw")
    a = sub.add_parser("append")
    a.add_argument("store")
    a.add_argument("list")
    a = sub.add_parser("verify")
    a.add_argument("store")
    a.add_argument("--prev", default=None)
    a = sub.add_parser("m-rule")
    a.add_argument("latest_json")
    x = ap.parse_args(argv)
    try:
        if x.cmd == "fetch":
            r = fetch(x.raw)
            print("%s fetch: %s" % (VERSION, "; ".join("%s %s" % (k, ("%d bytes" % v) if isinstance(v, int) else
                                                                   "not downloaded (%s)" % v) for k, v in r.items())))
            return 0
        if x.cmd == "append":
            rows = read_list(x.list)
            if not rows:
                print("%s append: no month to add; %s unchanged" % (VERSION, STORE_FILE))
                return 0
            n = append(x.store, rows)
            print("%s append: %d months added (%s); %d rows in %s" % (VERSION, len(rows), ", ".join(r[0] for r in rows),
                                                                    n, STORE_FILE))
            return 0
        if x.cmd == "verify":
            n, add = verify(x.store, x.prev)
            print("%s verify: %s %d rows%s: OK" % (VERSION, STORE_FILE, n, (", %d added since the earlier copy, none "
                                                                            "changed or removed" % add) if x.prev else ""))
            return 0
        if x.cmd == "m-rule":
            dm = latest_decision(x.latest_json)
            print("%s m-rule: latest decision month %s -> M = %s (SPLICE_M now %s)" % (VERSION, dm, m_rule(dm), SPLICE_M))
            return 0
    except D6Error as e:
        print("ERROR (D6): %s" % e)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
