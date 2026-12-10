"""Live record of the views (MONITOR_PROTOCOL.md 3.9, 3.10): an append-only ledger (branch monitor-record,
views_ledger.csv). Build and test only here: nothing writes to a branch in this step.

- One row per month, member (view, baseline, combination), level and item: the stance ('' = no stance), the board's
  data hash, the append date and the live window start ("close of <append date>": a live call's windows start at the
  close of the day its row is appended, from daily closes of the menu funds, not at month-end t).
- Rows are never rewritten: append() refuses a month that is already in the ledger or that is earlier than its last
  month (a month that could not be written is never filled later), and checks that the old bytes are an unchanged
  prefix of the new file.
- append() refuses when the board hash is not the pinned board's or the weekly board's (allowed set given by the
  caller): no row is written that month; the gap is printed."""
import csv
import hashlib
import io
import os

FIELDS = ["month", "member", "level", "item", "stance", "board_hash", "appended", "window_start", "version"]


class LedgerRefused(Exception):
    pass


def _read(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def months_in(path):
    return sorted({r["month"] for r in _read(path)})


def append(path, month, rows, board_hash, allowed_hashes, appended, version):
    """rows: iterable of (member, level, item, stance or None). Returns the number of rows written."""
    if board_hash not in set(allowed_hashes):
        raise LedgerRefused("board hash %s is not the pinned or the weekly board's: no row written for %s (gap)" % (
            board_hash[:12], month))
    have = months_in(path)
    if month in have:
        raise LedgerRefused("month %s is already in the ledger: rows are never rewritten" % month)
    if have and month < have[-1]:
        raise LedgerRefused("month %s is earlier than the ledger's last month %s: a gap is never filled later" % (
            month, have[-1]))
    old = open(path, "rb").read() if os.path.exists(path) else b""
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    if not old:
        w.writeheader()
    n = 0
    for member, level, item, st in rows:
        w.writerow({"month": month, "member": member, "level": level, "item": item,
                    "stance": "" if st is None else int(st), "board_hash": board_hash, "appended": appended,
                    "window_start": "close of %s" % appended, "version": version})
        n += 1
    with open(path, "ab") as f:
        f.write(buf.getvalue().encode())
    new = open(path, "rb").read()
    if new[:len(old)] != old:
        raise LedgerRefused("ledger prefix changed: integrity failure")
    return n


def digest(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest() if os.path.exists(path) else None
