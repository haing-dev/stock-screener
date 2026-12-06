"""UK and euro-area 3-month rates from the OECD's data service (gm/CHANGES.md "data: UK and euro-area 3-month rates from
the OECD's own data service ...", registered 2026-12-06 in 21872fd BEFORE any of these data is read). Stdlib only for
fetching and checking; the splice into the engine runs in-process (gm/ untouched).

  oecd_url(area) / parse_oecd(text)   source O: SDMX csv -> {YYYY-MM: value} (several series: the longest; all listed)
  boe_url(code) / parse_boe(text)     Bank of England database csv -> daily values -> monthly mean
  check(cand, ref, today)             availability + overlap check (mean absolute difference <= 0.25 on months <= 2010-12)
  write_monthly(path, m) / read_monthly(path)   research/oecd_ir3tib_<area>.csv (date,value)
  spliced(M, raw_dir)                 context: gm.panel.rate3m("GB" / "EZ") takes the file's value from 2026-10 on
"""
import contextlib
import csv
import io
import os
import urllib.request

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


def get(url, timeout=90):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", errors="replace")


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


# entries adopted by a PASS of the one-off check (set by the commit that records the result; entry item 5)
ADOPTED = {"GB": False, "EZ": True}      # EZ: E1 PASS (run 47697086958, 2026-12-06); GB: no candidate passed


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
