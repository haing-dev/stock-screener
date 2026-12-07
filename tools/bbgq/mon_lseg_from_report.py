"""Market monitor: PC report of job mon_lseg_v1 (tools/bbgq/results/mon_lseg_v1.txt) -> macro/site_data/monitor/
lseg_buckets.enc (the sealed fifths: ciphertext only, from the report's ENC lines) and the formulas that worked ->
docs/data_requests/lseg_monitor_2026-12-06/choices.csv (input of build_lseg_monitor.py --choices for a cleaner weekly
file). monitor-1.0.1 (check M5): the report may hold counts, dates, formula texts and ciphertext only; this script refuses
a report with any BUCKET line (readable fifths must never reach the public repository) and checks that the ENC parts
are complete, decode to a MONSEAL1 file and match the SEALED line's size and sha256. It never decrypts.
usage: python3 tools/bbgq/mon_lseg_from_report.py REPORT [OUT_ENC] [CHOICES_CSV]"""
import base64
import csv
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "macro", "site_data", "monitor", "lseg_buckets.enc")
CHOICES = os.path.join(REPO, "docs", "data_requests", "lseg_monitor_2026-12-06", "choices.csv")
ENC = re.compile(r"^ENC (\d+)/(\d+) ([A-Za-z0-9+/=]+)$")
SEALED = re.compile(r"^SEALED \S+ \| bytes (\d+) \| sha256 ([0-9a-f]{64}) \|")
MAGIC = b"MONSEAL1\n"


class ReportError(ValueError):
    pass


def parse(text):
    """-> (sealed bytes or None, [(indicator, role, formula)]). ReportError on a BUCKET line or broken ENC parts."""
    parts, ch, sealed = {}, [], None
    total = None
    for ln in text.splitlines():
        ln = ln.rstrip("\r")
        if ln.startswith("BUCKET"):
            raise ReportError("the report holds a readable BUCKET line: it must not be committed (check M5)")
        if ln.startswith("ENC "):
            m = ENC.match(ln.strip())
            if not m:
                raise ReportError("unexpected ENC line")
            i, n = int(m.group(1)), int(m.group(2))
            if total not in (None, n) or i in parts:
                raise ReportError("ENC parts do not fit together")
            total, parts[i] = n, m.group(3)
        elif ln.startswith("SEALED "):
            m = SEALED.match(ln)
            if not m:
                raise ReportError("unexpected SEALED line")
            sealed = (int(m.group(1)), m.group(2))
        elif ln.startswith("CHOICE "):
            ind, role, f = ln[7:].split(",", 2)
            ch.append((ind, role, f))
    if not parts:
        return None, ch
    if sorted(parts) != list(range(1, total + 1)):
        raise ReportError("ENC parts missing (%d of %d)" % (len(parts), total))
    blob = base64.b64decode("".join(parts[i] for i in range(1, total + 1)), validate=True)
    if not blob.startswith(MAGIC):
        raise ReportError("the ENC lines are not a MONSEAL1 file")
    if sealed is None or sealed != (len(blob), hashlib.sha256(blob).hexdigest()):
        raise ReportError("the sealed file does not match the SEALED line (size / sha256)")
    return blob, ch


def main(report, out=OUT, choices=CHOICES):
    blob, ch = parse(open(report, encoding="utf-8", errors="replace").read())
    if blob is not None:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(blob)
    with open(choices, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["indicator", "role", "formula"])
        w.writerows(ch)
    print("lseg fifths: %s; %d formula choices -> %s" % (
        "sealed file %d bytes -> %s" % (len(blob), out) if blob is not None else "NONE in the report (site key missing?)",
        len(ch), choices))
    return blob, ch


if __name__ == "__main__":
    main(*sys.argv[1:])
