"""site_positions_from_report: the PC report of job gm_site_export_v2 -> gm/site_data/positions.csv (gm/CHANGES.md "Site
v2: white paper, macro context, positions export", item 4: the final source that replaces the interim positions file
entirely). Cloud side; reads only the report's POS lines. Standard library only.

python3 tools/bbgq/site_positions_from_report.py [REPORT] [OUT]
  REPORT  default tools/bbgq/results/gm_site_export_v2.txt
  OUT     default gm/site_data/positions.csv

Refuses (exit 1, nothing written) unless the report has 'PASS SITE EXPORT V2 GATES | all', 'SITE EXPORT V2 JOB DONE', no
'STOP:' line, the registered header (with its timing statement), one POS line per month without gaps from 1975-01,
period labels by the registered rule (design <= 2010-12, holdout 2011-01..2026-09, live later), numeric fields where
present, top fields as 'market:+value', and a 'POS SHA | <sha256>' line that matches the POS lines. Prints counts only.

Columns: month, period, eq_trend .. cm_econ (16 class x part risk exposures), eq_net .. cm_net (class totals from the
book's positions), top1 .. top6 ('market:value'), c_eq .. c_cm (contributions by class), p_trend .. p_econ (by part),
caps, costs. Line t: exposures / tops = positions SET at month-end t; c_*, p_*, caps, costs = EARNED in month t by the
positions set at month-end t-1 (k = 1)."""
import csv
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CLASSES = ("eq", "bd", "fx", "cm")
PARTS = ("trend", "carry", "value", "econ")
EXPO = tuple("%s_%s" % (c, p) for c in CLASSES for p in PARTS)
TOTALS = tuple("%s_net" % c for c in CLASSES)
TOPS = tuple("top%d" % i for i in range(1, 7))
CCON = tuple("c_%s" % c for c in CLASSES)
PCON = tuple("p_%s" % p for p in PARTS)
FIELDS = EXPO + TOTALS + TOPS + CCON + PCON + ("caps", "costs")
# the job's header (tools/bbgq/lib/site_export2.py HEADER; equality checked in tests/site_export2_smoke.py)
TIMING = ("timing: exposures and top markets on line t = positions SET at the close of month-end t (decision month t), "
          "traded at the close of the first NYSE day of month t+1 and earning month t+1; c_*, p_*, caps, costs on line "
          "t = returns EARNED in month t (k = 1: close of the first NYSE day of month t to close of the first NYSE day "
          "of month t+1) by the positions SET at month-end t-1 (line t-1); exposures = position x the engine's "
          "volatility estimate (fraction, 4 decimals); contributions in fraction of capital (6 decimals); "
          "p_* + caps - costs = net; c_* add to gross")
HEADER = "POS HEADER | %s | month | period | %s" % (TIMING, " | ".join(FIELDS))
HOLDOUT_END = "2026-09"
N_ROWS, LAST = 621, "2026-09"        # 1975-01..2026-09 (addendum of 2026-12-03: a report that ends early is refused)
NUM = re.compile(r"^-?\d+\.\d+$")
TOP = re.compile(r"^[a-z0-9_]+:[+-]\d+\.\d{4}$")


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
    """-> list of rows [month, period, *FIELDS as strings]. Raises ReportError."""
    L = [x.rstrip("\r") for x in text.splitlines()]
    if any(x.startswith("STOP:") for x in L):
        raise ReportError("the report has a STOP line")
    for need, lab in (("PASS SITE EXPORT V2 GATES | all", "gates line"), ("SITE EXPORT V2 JOB DONE", "done line"),
                      (HEADER, "POS HEADER (registered form)")):
        if need not in L:
            raise ReportError("missing line: %s" % lab)
    pl = [x for x in L if x.startswith("POS | ")]
    shas = [x for x in L if x.startswith("POS SHA | ")]
    if len(shas) != 1:
        raise ReportError("no single POS SHA line")
    if hashlib.sha256("\n".join(pl).encode("utf-8")).hexdigest() != shas[0][len("POS SHA | "):].strip():
        raise ReportError("POS SHA does not match the POS lines")
    rows, prev = [], None
    for x in pl:
        p = x.split(" | ")
        if len(p) != 3 + len(FIELDS):
            raise ReportError("a POS line has %d fields" % len(p))
        m, per = p[1], p[2]
        if prev is None and m != "1975-01":
            raise ReportError("the positions do not start at 1975-01")
        if prev is not None and m != _next(prev):
            raise ReportError("months not contiguous at %s" % m)
        if per != period_of(m):
            raise ReportError("period label of %s is %s" % (m, per))
        seen = []
        for k, v in zip(FIELDS, p[3:]):
            if v == "":
                continue
            if k in TOPS:
                if not TOP.match(v):
                    raise ReportError("top field of %s is not 'market:+value'" % m)
                seen.append(v.split(":")[0])
            elif not NUM.match(v):
                raise ReportError("field %s of %s is not a number" % (k, m))
        if len(set(seen)) != len(seen):
            raise ReportError("a market is twice in the top six of %s" % m)
        rows.append(p[1:])
        prev = m
    if not rows:
        raise ReportError("no POS line")
    if len(rows) != N_ROWS or rows[-1][0] != LAST:
        raise ReportError("the positions are not the %d months 1975-01..%s (found %d, last %s)" % (
            N_ROWS, LAST, len(rows), rows[-1][0]))
    return rows


def write_csv(rows, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("month", "period") + FIELDS)
        w.writerows(rows)


def main(argv):
    rep = argv[1] if len(argv) > 1 else os.path.join(HERE, "results", "gm_site_export_v2.txt")
    out = argv[2] if len(argv) > 2 else os.path.join(REPO, "gm", "site_data", "positions.csv")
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
