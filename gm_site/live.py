"""The strategy record on the site (gm/CHANGES.md "Strategy record ...", item 10, registered 2026-12-06). Reads what the
live jobs publish, copied in by the site workflow (all git-ignored):
  gm/site_data/live_returns.csv   branch gm-live-record returns.csv (tools/gm_live/record.py; append-only ledger)
  gm/site_data/live_lines.json    branch gm-live-record lines.json (latest holdings per line)
  gm/site_data/live_health.json   branch gm-live-status health.json (health flags)
  gm/site_data/live_week.json     branch gm-live-week week.json (Saturday estimate; estimates only)
and the monitor's published data (another track; read only): macro/site_data/monitor/*.json.
Every file is optional: a missing file gives None and the page says what is not there yet.
"""
import csv
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SD = os.path.join(REPO, "gm", "site_data")
RETURNS = os.path.join(SD, "live_returns.csv")
LINES = os.path.join(SD, "live_lines.json")
HEALTH = os.path.join(SD, "live_health.json")
WEEK = os.path.join(SD, "live_week.json")
MONITOR_DIR = os.path.join(REPO, "macro", "site_data", "monitor")
RET_COLS = ("month", "period", "line", "ret", "status", "reason", "run_utc", "tool")   # tools/gm_live/record.py
LINE_KEYS = ("book", "base", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5", "spx", "cash")
FIRST_LIVE = "2026-10"


class LiveError(ValueError):
    pass


def load_returns(path=RETURNS):
    """-> None or {months: [...], lines: {line: {month: [ret or None, status, reason]}}} from the NEWEST row of each
    (month, line) (a restatement is a later row)."""
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as f:
        rd = list(csv.reader(f))
    if not rd or tuple(rd[0]) != RET_COLS:
        raise LiveError("live_returns.csv does not have the registered columns")
    lines, months = {}, set()
    for r in rd[1:]:
        if not r:
            continue
        m, _per, ln, v, st, why = r[0], r[1], r[2], r[3], r[4], r[5]
        if ln not in LINE_KEYS or m < FIRST_LIVE:
            raise LiveError("live_returns.csv row %s %s is not a registered live line or month" % (m, ln))
        lines.setdefault(ln, {})[m] = [float(v) if v.strip() else None, st, why]
        months.add(m)
    return {"months": sorted(months), "lines": lines}


def _json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load(returns=RETURNS, lines=LINES, health=HEALTH, week=WEEK):
    return {"returns": load_returns(returns), "lines": _json(lines), "health": _json(health), "week": _json(week)}


def load_monitor(folder=MONITOR_DIR):
    """{file stem: parsed JSON} of macro/site_data/monitor/*.json, or None when there is none."""
    files = sorted(glob.glob(os.path.join(folder, "*.json")))
    if not files:
        return None
    out = {}
    for p in files:
        with open(p, encoding="utf-8") as f:
            out[os.path.splitext(os.path.basename(p))[0]] = json.load(f)
    return out
