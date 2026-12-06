"""Market monitor: PC report of job mon_lseg_v1 (tools/bbgq/results/mon_lseg_v1.txt) -> macro/site_data/monitor/
lseg_buckets.csv (month, indicator, bucket, flag) and the formulas that worked -> docs/data_requests/
lseg_monitor_2026-12-06/choices.csv (input of build_lseg_monitor.py --choices for a cleaner weekly file).
The report holds fifths, flags, counts, dates and formula texts only; this script refuses any other BUCKET field.
usage: python3 tools/bbgq/mon_lseg_from_report.py REPORT [OUT_CSV] [CHOICES_CSV]"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "macro", "site_data", "monitor", "lseg_buckets.csv")
CHOICES = os.path.join(REPO, "docs", "data_requests", "lseg_monitor_2026-12-06", "choices.csv")
LINE = re.compile(r"^BUCKET ([a-z0-9_]+) (\d{4}-\d{2}) ([1-5]|-) ([01])$")


def parse(text):
    rows, ch = [], []
    for ln in text.splitlines():
        if ln.startswith("BUCKET "):
            m = LINE.match(ln.strip())
            if not m:
                raise ValueError("unexpected BUCKET line (only fifths and flags may come back): %r" % ln[:80])
            rows.append((m.group(2), m.group(1), "" if m.group(3) == "-" else m.group(3), m.group(4)))
        elif ln.startswith("CHOICE "):
            ind, role, f = ln[7:].split(",", 2)
            ch.append((ind, role, f))
    return rows, ch


def main(report, out=OUT, choices=CHOICES):
    rows, ch = parse(open(report, encoding="utf-8", errors="replace").read())
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "indicator", "bucket", "flag"])
        w.writerows(rows)
    with open(choices, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["indicator", "role", "formula"])
        w.writerows(ch)
    print("lseg buckets: %d rows -> %s; %d formula choices -> %s" % (len(rows), out, len(ch), choices))
    return rows, ch


if __name__ == "__main__":
    main(*sys.argv[1:])
