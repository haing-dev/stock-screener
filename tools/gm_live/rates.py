"""UK and euro-area 3-month rates from the OECD's data service (gm/CHANGES.md "data: UK and euro-area 3-month rates from
the OECD's own data service ...", registered 2026-12-06 in 21872fd BEFORE any of these data is read). Stdlib only for
fetching and checking; the splice into the engine runs in-process (gm/ untouched).

  oecd_url(area) / parse_oecd(text)   source O: SDMX csv -> {YYYY-MM: value} (several series: the longest; all listed)
  boe_url(code) / parse_boe(text)     Bank of England database csv -> daily values -> monthly mean
  check(cand, ref, today)             availability + overlap check (mean absolute difference <= 0.25 on months <= 2010-12)
  write_monthly(path, m) / read_monthly(path)   research/oecd_ir3tib_<area>.csv (date,value)
  spliced(M, raw_dir)                 context: gm.panel.rate3m("GB" / "EZ") takes the file's value from 2026-10 on

D2 third attempt (gm/CHANGES.md "data: UK 3-month rate, third attempt for D2, and the registered fallback", registered
2026-12-10 in d35c35a BEFORE any of these data is read):
  read_xlsx(data)                     stdlib .xlsx reader -> {sheet name: {row number: {column number: value}}}
  parse_ois_zip(data, kind)           (c) BoE OIS spot curve, short end, 3 months: {YYYY-MM: month-end value}, info
  boe_ois(get)                        (c) month-end archive + months after it from the latest daily file
  parse_dmo_xml(text)                 (d) DMO Treasury bill tender results: 3-month average yield, monthly mean, info
  dmo_tbill(get)                      (d) report D2.2A, else D2.2D (the first that returns tender rows)
  uk_stop_month(P) / uk_fallback(M, m0)   entry item 4: fx_gbp, bd_gb_10y, st_gb_5y hold no position from the first
                                      decision month (>= 2026-10) at which rate3m("GB") has no value
"""
import contextlib
import csv
import datetime as dt
import io
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

UA = {"User-Agent": "Mozilla/5.0 (macro-compass research; GitHub Actions)"}       # = macro/fetch.py's
OECD = ("https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_FINMARK,/%s.M.IR3TIB......"
        "?startPeriod=1970-01&dimensionAtObservation=AllDimensions&format=csvfilewithlabels")
BOE = ("https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&Datefrom=01/Jan/1970"
       "&Dateto=now&SeriesCodes=%s&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N")
EURO_AREAS = ("EA20", "EA19", "EA")          # entry item 3: the first code that returns data
OVERLAP_END = "2010-12"
AFTER = "2026-01"
MAD_MAX = 0.25
FRESH_MONTHS = 3
LIVE_FROM = "2026-10"                         # entry item 5
FILES = {"GB": "oecd_ir3tib_GBR.csv", "EZ": "oecd_ir3tib_EA.csv"}
MON = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
DIMS = ("REF_AREA", "FREQ", "MEASURE", "UNIT_MEASURE", "ACTIVITY", "ADJUSTMENT", "TRANSFORMATION", "TIME_HORIZ",
        "METHODOLOGY")


def get(url, timeout=90, binary=False):
    req = urllib.request.Request(url, headers=UA)
    data = urllib.request.urlopen(req, timeout=timeout).read()
    return data if binary else data.decode("utf-8", errors="replace")


def oecd_url(area):
    return OECD % area


def boe_url(code):
    return BOE % code


def month_of(txt):
    """'31 Jan 2026' / '2026-01-31' / '2026-01' -> 'YYYY-MM' (None if not a date)."""
    t = str(txt).strip().strip('"')
    p = t.replace("-", " ").split()
    try:
        if len(p) == 3 and p[1][:3].lower() in MON:
            return "%04d-%02d" % (int(p[2]), MON[p[1][:3].lower()])
        if len(p) >= 2 and len(p[0]) == 4:
            return "%04d-%02d" % (int(p[0]), int(p[1]))
    except ValueError:
        return None
    return None


def parse_oecd(text):
    """SDMX 'csvfilewithlabels' text -> (monthly {YYYY-MM: value} of the longest series, [(series key, n obs)])."""
    rows = list(csv.DictReader(io.StringIO(text)))
    series = {}
    for r in rows:
        m = month_of(r.get("TIME_PERIOD", ""))
        v = r.get("OBS_VALUE", "")
        if m is None or v in ("", None):
            continue
        try:
            x = float(v)
        except ValueError:
            continue
        key = ".".join(r.get(d, "") for d in DIMS)
        series.setdefault(key, {})[m] = x
    listed = sorted(((k, len(v)) for k, v in series.items()), key=lambda a: (-a[1], a[0]))
    return (series[listed[0][0]] if listed else {}), listed


def parse_boe(text, code):
    """Bank of England csv (DATE,<code>; '31 Jan 2026' dates) -> monthly mean of the daily values."""
    rows = list(csv.reader(io.StringIO(text)))
    i, acc = None, {}
    for r in rows:
        if not r:
            continue
        if i is None and code in r:
            i = r.index(code)
            continue
        if i is None or len(r) <= i:
            continue
        m = month_of(r[0])
        try:
            x = float(r[i])
        except ValueError:
            continue
        if m:
            acc.setdefault(m, []).append(x)
    return {m: sum(v) / len(v) for m, v in acc.items()}


def months_between(a, b):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


def check(cand, ref, today_month):
    """Entry item 4. cand / ref: {YYYY-MM: value}; today_month 'YYYY-MM'. -> dict with verdict and pass."""
    last = max(cand) if cand else None
    avail = bool(last and last > AFTER and months_between(last, today_month) <= FRESH_MONTHS)
    both = sorted(m for m in cand if m in ref and m <= OVERLAP_END)
    d = [abs(cand[m] - ref[m]) for m in both]
    mad = sum(d) / len(d) if d else None
    res = {"last_observation": last, "available": avail, "overlap_months": len(both),
           "overlap_first": both[0] if both else None, "overlap_last": both[-1] if both else None,
           "mean_abs_diff": mad, "max_abs_diff": max(d) if d else None, "mad_max": MAD_MAX, "rows": len(cand)}
    if not avail:
        res["verdict"] = "FAIL (not available: no observation after %s within %d months of the run)" % (AFTER, FRESH_MONTHS)
    elif not both:
        res["verdict"] = "PASS on definition (no overlap before 2011; listed)"
    elif mad <= MAD_MAX:
        res["verdict"] = "PASS"
    else:
        res["verdict"] = "FAIL (mean absolute difference %.3f > %.2f)" % (mad, MAD_MAX)
    res["pass"] = res["verdict"].startswith("PASS")
    return res


def write_monthly(path, m):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("date,value\n")
        for k in sorted(m):
            f.write("%s-01,%s\n" % (k, repr(m[k])))


def read_monthly(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for r in list(csv.reader(f))[1:]:
            if len(r) >= 2 and month_of(r[0]):
                try:
                    out[month_of(r[0])] = float(r[1])
                except ValueError:
                    pass
    return out


def fetch_live(research_dir, which=("GB", "EZ")):
    """The live workflow's fetch (entry item 5): writes research/oecd_ir3tib_<area>.csv for the adopted entries.
    -> {cc: (rows, area or error)}; a failed fetch leaves the old file (or none)."""
    out = {}
    for cc in which:
        areas = ("GBR",) if cc == "GB" else EURO_AREAS
        got = None
        for a in areas:
            try:
                m, _l = parse_oecd(get(oecd_url(a)))
            except Exception as e:                               # noqa: BLE001
                out[cc] = (0, "%s: %s" % (type(e).__name__, str(e)[:120]))
                continue
            if m:
                got = (m, a)
                break
        if got:
            write_monthly(os.path.join(research_dir, FILES[cc]), got[0])
            out[cc] = (len(got[0]), got[1])
    return out


# =====================================================================================================================
# D2 third attempt (registered 2026-12-10, d35c35a): (c) BoE OIS 3 months, (d) DMO 3-month Treasury bill
# =====================================================================================================================
BOE_YC = "https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/"
OIS_ARCHIVE = BOE_YC + "oismonthedata.zip"
OIS_LATEST = BOE_YC + "latest-yield-curve-data.zip"
DMO_XML = "https://www.dmo.gov.uk/data/XmlDataReport?reportCode=%s"
DMO_CODES = ("D2.2A", "D2.2D")                 # entry item 1 (d): the first code that returns tender rows
DMO_FILE = "dmo_tbill3m_GB.csv"                # entry item 3: the live file if (d) is adopted
UK_MARKETS = ("fx_gbp", "bd_gb_10y", "st_gb_5y")  # entry item 4
MAT_ROWS = (4, 3, 5, 6)
XL_EPOCH = dt.date(1899, 12, 30)


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _col_no(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n


def read_xlsx(data):
    """.xlsx bytes -> {sheet name: {row number: {column number (A = 1): value}}}; numbers as float, text as str."""
    z = zipfile.ZipFile(io.BytesIO(data))
    names = set(z.namelist())
    shared = []
    if "xl/sharedStrings.xml" in names:
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")):
            if _local(si.tag) == "si":
                shared.append("".join(t.text or "" for t in si.iter() if _local(t.tag) == "t"))
    rels = {}
    if "xl/_rels/workbook.xml.rels" in names:
        for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")):
            t = r.get("Target", "")
            t = t.lstrip("/") if t.startswith("/") else "xl/" + t
            rels[r.get("Id")] = t
    out = {}
    for sh in ET.fromstring(z.read("xl/workbook.xml")).iter():
        if _local(sh.tag) != "sheet":
            continue
        rid = next((v for k, v in sh.attrib.items() if _local(k) == "id"), None)
        path = rels.get(rid)
        if not path or path not in names:
            continue
        rows = {}
        for c in ET.fromstring(z.read(path)).iter():
            if _local(c.tag) != "c" or not c.get("r"):
                continue
            ref = c.get("r")
            typ = c.get("t", "n")
            v = next((x.text for x in c if _local(x.tag) == "v"), None)
            if typ == "inlineStr":
                v = "".join(x.text or "" for x in c.iter() if _local(x.tag) == "t")
            if v is None:
                continue
            if typ == "s":
                v = shared[int(v)] if int(v) < len(shared) else ""
            elif typ in ("n", ""):
                try:
                    v = float(v)
                except ValueError:
                    pass
            rows.setdefault(int(re.search(r"\d+", ref).group(0)), {})[_col_no(ref)] = v
        out[sh.get("name", "")] = rows
    return out


def date_of(v):
    """Excel serial / 'YYYY-MM-DD[T..]' / 'DD Mon YYYY' / 'DD-Mon-YYYY' / 'DD/MM/YYYY' -> datetime.date (None if not)."""
    if isinstance(v, (int, float)):
        return XL_EPOCH + dt.timedelta(days=int(v)) if 20000 <= v <= 80000 else None
    t = str(v).strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", t)
    try:
        if m:
            return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        m = re.match(r"(\d{1,2})[ \-/]([A-Za-z]{3})[A-Za-z]*[ \-/](\d{4})", t)
        if m and m.group(2).lower() in MON:
            return dt.date(int(m.group(3)), MON[m.group(2).lower()], int(m.group(1)))
        m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", t)
        if m:
            return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None
    return None


def ois_sheet_values(rows):
    """One 'spot, short end' sheet -> ({date: 3-month value}, maturity row used, column used) (entry item 1 (c))."""
    mrow = col = None
    for r in MAT_ROWS:
        cells = {c: v for c, v in rows.get(r, {}).items() if c > 1 and v not in ("", None)}
        if len(cells) >= 3 and all(isinstance(v, float) for v in cells.values()):
            mrow = r
            col = next((c for c, v in sorted(cells.items()) if abs(v - 0.25) < 1e-9), None)
            if col is None and all(v == int(v) and 1 <= v <= 60 for v in cells.values()):
                col = next((c for c, v in sorted(cells.items()) if v == 3), None)
            break
    vals = {}
    if mrow is None or col is None:
        return vals, mrow, col
    for r in sorted(rows):
        if r <= mrow:
            continue
        d = date_of(rows[r].get(1))
        x = rows[r].get(col)
        if d is not None and isinstance(x, float):
            vals[d] = x
    return vals, mrow, col


def parse_ois_zip(data, kind):
    """(c): zip bytes -> ({YYYY-MM: value on the month's last date}, info). kind: 'month end' (archive) or 'daily'
    (latest file). Workbooks whose name contains 'OIS' and kind, .xlsx; .xls listed, not read. Later workbooks in name
    order win a month they share."""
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
        wb = read_xlsx(z.read(n))
        sh = next((k for k in wb if re.search(r"spot,?\s*short end\s*$", k.strip(), re.I)), None)
        if sh is None:
            info["sheet_missing"].append(b)
            continue
        vals, mrow, col = ois_sheet_values(wb[sh])
        info["read"].append({"workbook": b, "sheet": sh, "maturity_row": mrow, "column": col, "days": len(vals)})
        by_day.update(vals)
    last = {}
    for d in sorted(by_day):
        last["%04d-%02d" % (d.year, d.month)] = by_day[d]
    return last, info


def boe_ois(getter=None):
    """(c): month-end archive, then months after its last month from the latest file's daily OIS workbook."""
    g = getter or get
    m, info = parse_ois_zip(g(OIS_ARCHIVE, binary=True), "month end")
    info = {"archive": info, "url": OIS_ARCHIVE, "latest_url": OIS_LATEST}
    try:
        lm, linfo = parse_ois_zip(g(OIS_LATEST, binary=True), "daily")
        top = max(m) if m else ""
        added = {k: v for k, v in lm.items() if k > top}
        m.update(added)
        info["latest"] = linfo
        info["latest_months_added"] = sorted(added)
    except Exception as e:                                       # noqa: BLE001
        info["latest_error"] = "%s: %s" % (type(e).__name__, str(e)[:160])
    return m, info


def _fields(el):
    f = {_local(k).upper(): v for k, v in el.attrib.items()}
    for ch in el:
        if len(ch) == 0 and ch.text and ch.text.strip():
            f.setdefault(_local(ch.tag).upper(), ch.text.strip())
    return f


def _num(v):
    try:
        return float(str(v).replace("%", "").replace(",", "").strip())
    except ValueError:
        return None


def dmo_pick(fields):
    """Entry item 1 (d) field rule over one row's field names -> (tender date, average yield) names or None."""
    names = list(fields)
    dates = [k for k in names if "DATE" in k]
    td = next((k for k in dates if any(w in k for w in ("TENDER", "AUCTION", "DEAL"))), dates[0] if dates else None)
    ay = next((k for k in names if "YIELD" in k and ("AVERAGE" in k or "AVG" in k)), None)
    return (td, ay) if td and ay else None


def is_three_month(f, td):
    """Entry item 1 (d): a term / maturity / tenor field reading 3 months, else maturity date minus settlement / issue
    date (else tender date) of 80 to 100 days."""
    for k, v in f.items():
        if any(w in k for w in ("TERM", "TENOR", "MATURITY")) and date_of(v) is None:
            t = str(v).upper()
            if re.search(r"(^|[^0-9])3\s*-?\s*MONTH|(^|[^0-9A-Z])3M([^A-Z]|$)|(^|[^0-9])91([^0-9]|$)", t):
                return True
            if re.search(r"\d", t):
                return False                                     # a term field that reads another term
    mat = next((date_of(v) for k, v in f.items() if "MATURITY" in k and date_of(v)), None)
    if mat is None:
        return False
    start = next((date_of(v) for k, v in f.items() if ("SETTLE" in k or "ISSUE" in k) and date_of(v)), None)
    start = start or date_of(f.get(td))
    return start is not None and 80 <= (mat - start).days <= 100


def parse_dmo_xml(text):
    """(d): DMO XML report -> ({YYYY-MM: mean 3-month average yield}, info with the field names used (no values))."""
    root = ET.fromstring(text.encode("utf-8") if isinstance(text, str) else text)
    rows, used, acc, three = 0, None, {}, 0
    for el in root.iter():
        f = _fields(el)
        pick = dmo_pick(f) if f else None
        if not pick:
            continue
        d, y = date_of(f.get(pick[0])), _num(f.get(pick[1]))
        if d is None or y is None:
            continue
        rows += 1
        used = used or {"tender_date": pick[0], "average_yield": pick[1], "fields": sorted(f)}
        if is_three_month(f, pick[0]):
            three += 1
            acc.setdefault("%04d-%02d" % (d.year, d.month), []).append(y)
    m = {k: sum(v) / len(v) for k, v in acc.items()}
    return m, {"rows": rows, "three_month_rows": three, "fields_used": used}


def dmo_tbill(getter=None):
    """(d): the first report code in DMO_CODES that returns tender rows."""
    g = getter or get
    tried = []
    for code in DMO_CODES:
        url = DMO_XML % code
        try:
            m, info = parse_dmo_xml(g(url))
        except Exception as e:                                   # noqa: BLE001
            tried.append({"code": code, "error": "%s: %s" % (type(e).__name__, str(e)[:160])})
            continue
        info.update(code=code, url=url)
        tried.append({"code": code, "rows": info["rows"]})
        if info["rows"]:
            info["tried"] = tried
            return m, info
    return {}, {"tried": tried, "rows": 0}


def full_read(m, end=OVERLAP_END):
    """(d) 'read in full': at least one month up to 2010-12 (DMO tenders run from 2000)."""
    return any(k <= end for k in m)


def uk_stop_month(P, live_from=LIVE_FROM):
    """Entry item 4: the first month (not before live_from) at which gm.panel.rate3m('GB') as read has no value, given
    by the last month with a value + 1; None when the rate has a value up to the end of its grid."""
    import pandas as pd
    r = P.rate3m("GB")
    last = r.last_valid_index()
    if last is None:
        return str(pd.Period(live_from, "M"))
    if last >= r.index[-1]:
        return None
    return str(max(pd.Period(last, "M") + 1, pd.Period(live_from, "M")))


@contextlib.contextmanager
def uk_fallback(M, m0, markets=UK_MARKETS):
    """Entry item 4: while active, gm.vol.estimate returns no volatility for the three UK markets from month m0 on, so
    their position (score x 40% / volatility) is missing in every family and they hold nothing from m0; every earlier
    month and every other market unchanged. m0 None = no change. The module attribute is restored on exit."""
    if m0 is None:
        yield None
        return
    import numpy as np
    import pandas as pd
    VM = M.get("VM")
    if VM is None:
        from gm import vol as VM
    orig = VM.estimate
    p0 = pd.Period(m0, "M")

    def estimate(*a, _o=orig, **kw):
        v = _o(*a, **kw)
        cols = [c for c in markets if c in getattr(v, "columns", ())]
        if not cols:
            return v
        v = v.copy()
        idx = v.index
        mask = (idx >= p0) if isinstance(idx, pd.PeriodIndex) else (idx >= p0.start_time)
        v.loc[mask, cols] = np.nan
        return v
    VM.estimate = estimate
    try:
        yield m0
    finally:
        VM.estimate = orig


# entries adopted by a PASS of the one-off check (set by the commit that records the result; entry item 5)
ADOPTED = {"GB": False, "EZ": True}      # EZ: E1 PASS (run 47697086958, 2026-12-06); GB: no candidate passed in three
# attempts (last: run 48496324476, 2026-12-10) -> the registered fallback uk_fallback() is in force (d35c35a item 4)


@contextlib.contextmanager
def spliced(M, raw_dir, adopted=None):
    """Entry item 5: while active, gm.panel.rate3m(cc) for an adopted cc takes the file's value for months >= 2026-10
    (in place of the carried UK rate / the German stand-in); every earlier month is the engine's own. gm/ untouched;
    the module attribute is restored on exit. A missing file changes nothing."""
    import pandas as pd
    P = M["P"]
    adopted = ADOPTED if adopted is None else adopted
    files = {cc: os.path.join(raw_dir, "research", FILES[cc]) for cc, on in adopted.items() if on}
    files = {cc: p for cc, p in files.items() if os.path.exists(p)}
    if not files:
        yield {}
        return
    orig = P.rate3m
    vals = {cc: read_monthly(p) for cc, p in files.items()}
    lf = pd.Period(LIVE_FROM, "M")

    def rate3m(cc, _o=orig):
        r = _o(cc)
        v = vals.get(cc)
        if v is None:
            return r
        r = r.copy()
        for k, x in v.items():
            p = pd.Period(k, "M")
            if p >= lf and p in r.index:
                r.loc[p] = x
        return r
    P.rate3m = rate3m
    try:
        yield {cc: len(v) for cc, v in vals.items()}
    finally:
        P.rate3m = orig
