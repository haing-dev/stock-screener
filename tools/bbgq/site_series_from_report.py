"""site_series_from_report: the PC report of job gm_site_export_v1 -> gm/site_data/series.csv (gm/CHANGES.md "Site
export (descriptive, after the spent holdout)", item 2). Cloud side; reads only the report's SERIES lines.

python3 tools/bbgq/site_series_from_report.py [REPORT] [OUT]
  REPORT  default tools/bbgq/results/gm_site_export_v1.txt
  OUT     default gm/site_data/series.csv

Refuses (exit 1, nothing written) unless the report has 'PASS SITE EXPORT GATES', 'SITE EXPORT JOB DONE', no 'STOP:'
line, the registered header, one SERIES line per month without gaps from 1975-01, period labels by the registered rule
(design <= 2010-12, holdout 2011-01..2026-09, live later) and a SERIES SHA line that matches the lines. Prints counts
only."""
import csv
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
COLS = ("book", "base", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5", "spx", "cash")
HEADER = "SERIES HEADER|month|period|" + "|".join(COLS)
HOLDOUT_END = "2026-09"


class ReportError(RuntimeError):
    pass


def _next(m):
    y, mo = int(m[:4]), int(m[5:7])
    return "%04d-%02d" % (y + (mo == 12), 1 if mo == 12 else mo + 1)


def period_of(m):
    if m <= "2010-12":
        return "design"
    if m <= HOLDOUT_END:
        return "holdout"
    return "live"


def parse(text):
    """-> list of rows [month, period, *values as strings]. Raises ReportError."""
    L = [x.rstrip("\r") for x in text.splitlines()]
    if any(x.startswith("STOP:") for x in L):
        raise ReportError("the report has a STOP line")
    for need in ("PASS SITE EXPORT GATES | all", "SITE EXPORT JOB DONE", HEADER):
        if need not in L:
            raise ReportError("missing line: %s" % need.split("|")[0])
    sl = [x for x in L if x.startswith("SERIES|")]
    shas = [x for x in L if x.startswith("SERIES SHA ")]
    if len(shas) != 1:
        raise ReportError("no single SERIES SHA line")
    want = shas[0].split()[2]
    if hashlib.sha256("\n".join(sl).encode("utf-8")).hexdigest() != want or ("| lines %d" % len(sl)) not in shas[0]:
        raise ReportError("SERIES SHA does not match the SERIES lines")
    rows, prev = [], None
    for x in sl:
        p = x.split("|")
        if len(p) != 3 + len(COLS):
            raise ReportError("a SERIES line has %d fields" % len(p))
        m, per = p[1], p[2]
        if prev is None and m != "1975-01":
            raise ReportError("the series does not start at 1975-01")
        if prev is not None and m != _next(prev):
            raise ReportError("months not contiguous at %s" % m)
        if per != period_of(m):
            raise ReportError("period label of %s is %s" % (m, per))
        for v in p[3:]:
            if v != "":
                float(v)
        rows.append(p[1:])
        prev = m
    if not rows:
        raise ReportError("no SERIES line")
    return rows


def write_csv(rows, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("month", "period") + COLS)
        w.writerows(rows)


def main(argv):
    rep = argv[1] if len(argv) > 1 else os.path.join(HERE, "results", "gm_site_export_v1.txt")
    out = argv[2] if len(argv) > 2 else os.path.join(REPO, "gm", "site_data", "series.csv")
    try:
        rows = parse(open(rep, encoding="utf-8", errors="replace").read())
    except (OSError, ReportError, ValueError) as e:
        print("REFUSED: %s (nothing written)" % e)
        return 1
    write_csv(rows, out)
    per = [r[1] for r in rows]
    print("written %s | months %d (%s..%s) | design %d | holdout %d | live %d" % (
        os.path.relpath(out, REPO), len(rows), rows[0][0], rows[-1][0], per.count("design"), per.count("holdout"),
        per.count("live")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
