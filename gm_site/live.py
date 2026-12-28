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
LINE_KEYS = ("book", "base", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5", "spx", "cash", "risk",
             "risk2")
SHADOW_KEYS = ("risk", "risk2")
# the eleventh line 'risk' (gm/CHANGES.md risk candidate gm-3.0.0-risk, ADDENDUM items c-d): its saved series
# 2011-01..2026-09 from the deciding run (public, in the repository) and its rows of returns.csv
RISK_REF = os.path.join(REPO, "docs", "research", "global_macro", "review_2026-12-10", "risk_run",
                        "candidate_net_2011-01_2026-09.csv")
RISK_REF_SHA = "7582128610d1521850d8bdd344e95d4b5a2f1d92a1335450425d044238320bf4"
RISK_LABEL = "shadow: lowered the 1975-2010 Sharpe by more than the 0.10 margin"
RISK_NOTE = "Rules written in December 2026 after seeing 1975-2026; these months are not a test."
RISK_LIVE_FIRST = "2027-01"
# the twelfth line 'risk2' (gm/CHANGES.md "risk version gm-3.1.0-risk2", consequence 8e and item 9): its saved series
# 2011-01..2026-09 from the deciding run (GATE R reference), label B word for word, the sentence of item 9 word for word,
# and the two figures of RESULT (c) that the run check's MUST 2 requires beside the label (CHECK_RISK2_RUN.md)
RISK2_REF = os.path.join(REPO, "docs", "research", "global_macro", "review_2026-12-10", "risk2_run",
                         "risk2_net_2011-01_2026-09.csv")
RISK2_REF_SHA = "40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036"
RISK2_LABEL = ("Shadow line. A second version of the risk rules, without the cost limit. On 1975-2010 it earned less "
               "per unit of risk than the main book, by more than the 0.10 we allow. We picked it in December 2026 "
               "after seeing how the first version and each of its three rules did on old data. Not tested.")
RISK2_NOTE = ("Rules written in December 2026 after seeing 1975-2026; these months are not a test. Leaving out the "
              "rule that cost the most on old data makes this history look better than it would have been.")
RISK2_LIVE_FIRST = "2027-01"
RISK2_RESULT = {"dsr": -0.044, "lb95": -0.118, "margin": -0.10,
                "source": "gm/CHANGES.md, risk2 entry, RESULT (c): RETURN n 432, dSR -0.0440, lb95 -0.1184"}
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
        lines.setdefault(ln, {})[m] = [float(v) if v.strip() else None, st, why] + ([_per] if ln in SHADOW_KEYS else [])
        months.add(m)
    return {"months": sorted(months), "lines": lines}


def _json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_risk(path=RISK_REF, want=RISK_REF_SHA):
    """-> {months, net, label, note, live_first, sha256} of the saved series, or None (missing or sha256 differs)."""
    import hashlib
    if not os.path.exists(path) or hashlib.sha256(open(path, "rb").read()).hexdigest() != want:
        return None
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f)]
    return {"months": [r["month"] for r in rows], "net": [float(r["net"]) for r in rows], "label": RISK_LABEL,
            "note": RISK_NOTE, "live_first": RISK_LIVE_FIRST, "sha256": want}


def load_risk2(path=RISK2_REF, want=RISK2_REF_SHA):
    """-> {months, net, label, note, live_first, sha256, result} of the line 'risk2''s saved series, or None (missing
    or sha256 differs)."""
    import hashlib
    if not os.path.exists(path) or hashlib.sha256(open(path, "rb").read()).hexdigest() != want:
        return None
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f)]
    return {"months": [r["month"] for r in rows], "net": [float(r["net"]) for r in rows], "label": RISK2_LABEL,
            "note": RISK2_NOTE, "live_first": RISK2_LIVE_FIRST, "sha256": want, "result": dict(RISK2_RESULT)}


def load(returns=RETURNS, lines=LINES, health=HEALTH, week=WEEK):
    return {"returns": load_returns(returns), "lines": _json(lines), "health": _json(health), "week": _json(week),
            "risk": load_risk(), "risk2": load_risk2()}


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
