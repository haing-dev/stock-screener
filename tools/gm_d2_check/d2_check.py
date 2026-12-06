"""One-off check of data entry D2, the UK 3-month rate replacement (gm/CHANGES.md "Strategy record ...", amendment A9,
registered 2026-12-06 in 648a70c BEFORE any data is read; TESTING_PROTOCOL 7.10 item 2). Stdlib only. Runs in the
GitHub Actions run of .github/workflows/gm_d2_check.yml (the build session cannot reach the Bank of England's site).

python tools/gm_d2_check/d2_check.py OUT_DIR --oecd PATH [--boe PATH] [--today YYYY-MM-DD]
  --boe   a saved Bank of England CSV (else it is downloaded from URL)
  --oecd  IR3TIB01GBM156N.csv from branch macro-data (date,value)

Candidate: BoE IUMAJNB, end-month level of the discount rate on 3-month Treasury bills, sterling.
(i)  available: observations after 2026-01 and the last observation within 3 months of the run;
(ii) overlap: months up to 2010-12 where both have a value; mean absolute difference <= 0.25 percentage point.
Printed: overlap months, first and last, mean and largest absolute difference, last observation. No 2011+ statistic.
Writes OUT_DIR/status.md and OUT_DIR/result.json. Exit 0 whatever the verdict (the verdict is in the files).
"""
import argparse
import csv
import datetime as dt
import io
import json
import os
import sys
import urllib.request

VERSION = "gm_d2_check-1.0.0"
SERIES = "IUMAJNB"
URL = ("https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&Datefrom=01/Jan/1970"
       "&Dateto=now&SeriesCodes=IUMAJNB&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N")
UA = {"User-Agent": "Mozilla/5.0 (macro-compass research; GitHub Actions)"}     # = macro/fetch.py's
OVERLAP_END = "2010-12"
AFTER = "2026-01"
MAD_MAX = 0.25
FRESH_MONTHS = 3
MON = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}


def month_of(txt):
    """'31 Jan 2026' / '2026-01-31' / '2026-01-01' -> 'YYYY-MM' (None if not a date)."""
    t = txt.strip().strip('"')
    p = t.replace("-", " ").split()
    try:
        if len(p) == 3 and p[1][:3].lower() in MON:
            return "%04d-%02d" % (int(p[2]), MON[p[1][:3].lower()])
        if len(p) >= 2 and len(p[0]) == 4:
            return "%04d-%02d" % (int(p[0]), int(p[1]))
    except ValueError:
        return None
    return None


def read_monthly(text, col=None):
    """date,value csv text -> {YYYY-MM: last value of the month} (col: the column name, else the second column)."""
    rows = list(csv.reader(io.StringIO(text)))
    out, i = {}, None
    for r in rows:
        if not r:
            continue
        if i is None:
            if col and col in r:
                i = r.index(col)
                continue
            if month_of(r[0]) is None:
                i = 1 if col is None else i
                continue
            i = 1
        m = month_of(r[0])
        if m is None or len(r) <= i:
            continue
        try:
            out[m] = float(r[i])
        except ValueError:
            continue
    return out


def months_between(a, b):
    ya, ma = int(a[:4]), int(a[5:7])
    yb, mb = int(b[:4]), int(b[5:7])
    return (yb - ya) * 12 + (mb - ma)


def check(boe, oecd, today):
    """-> result dict (pure function; tests/gm_record_smoke.py runs it on invented series)."""
    last = max(boe) if boe else None
    run_m = today.strftime("%Y-%m")
    avail = bool(last and last > AFTER and months_between(last, run_m) <= FRESH_MONTHS)
    both = sorted(m for m in boe if m in oecd and m <= OVERLAP_END)
    d = [abs(boe[m] - oecd[m]) for m in both]
    mad = sum(d) / len(d) if d else None
    res = {"series": SERIES, "last_observation": last, "available": avail, "overlap_months": len(both),
           "overlap_first": both[0] if both else None, "overlap_last": both[-1] if both else None,
           "mean_abs_diff": mad, "max_abs_diff": max(d) if d else None, "mad_max": MAD_MAX}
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


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--oecd", required=True)
    ap.add_argument("--boe", default=None)
    ap.add_argument("--today", default=None)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    err = None
    try:
        if a.boe:
            text = open(a.boe, encoding="utf-8", errors="replace").read()
        else:
            req = urllib.request.Request(URL, headers=UA)
            text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", errors="replace")
            with open(os.path.join(a.out, "boe_%s.csv" % SERIES), "w", encoding="utf-8") as f:
                f.write(text)
        boe = read_monthly(text, SERIES)
    except Exception as e:                                       # noqa: BLE001
        boe, err = {}, "%s: %s" % (type(e).__name__, str(e)[:200])
    oecd = read_monthly(open(a.oecd, encoding="utf-8").read())
    res = check(boe, oecd, today)
    res.update(tool=VERSION, run_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), url=URL,
               download_error=err, oecd_last=max(oecd) if oecd else None, boe_rows=len(boe))
    with open(os.path.join(a.out, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    L = ["# D2 check: UK 3-month rate replacement (one-off)", "",
         "Run %s UTC by %s. Registered in gm/CHANGES.md 'Strategy record ...' amendment A9 (648a70c)." % (
             res["run_utc"], VERSION), "",
         "## Verdict: %s" % res["verdict"], "",
         "- candidate: Bank of England %s (end-month discount rate, 3-month Treasury bills, sterling); rows read %d; "
         "last observation %s%s" % (SERIES, len(boe), res["last_observation"], "; download error: " + err if err else ""),
         "- OECD IR3TIB01GBM156N last month: %s" % res["oecd_last"],
         "- overlap up to %s: %d months (%s..%s); mean absolute difference %s, largest %s (bar %.2f)" % (
             OVERLAP_END, res["overlap_months"], res["overlap_first"], res["overlap_last"],
             "%.3f" % res["mean_abs_diff"] if res["mean_abs_diff"] is not None else "n/a",
             "%.3f" % res["max_abs_diff"] if res["max_abs_diff"] is not None else "n/a", MAD_MAX), ""]
    open(os.path.join(a.out, "status.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
