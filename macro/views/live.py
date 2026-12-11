"""The weekly live step of the views (MONITOR_PROTOCOL.md 3.9, 3.10; run by .github/workflows/monitor_week.yml).

The replay and the dashboard history read the PINNED inputs of 3.12 item 12. A live month cannot: the weekly board
(board_history.json on main, rebuilt every Saturday), the weekly raw store and the menu returns move on. The live step
therefore builds the same views with the same code from:
  - the board_history.json the weekly run just committed (its sha256 is recorded in every ledger row; a row is written
    only when that hash is the pinned board's or the board file of HEAD, i.e. the weekly board: 3.10);
  - the raw store the weekly run restored and refreshed (cache/macro/raw);
  - the menu / targets files rebuilt by the situations runner's inputs-only step from the same raw store (no outcome);
  - the deciding states of part 2: the pinned states_deciding.csv for its months, and for later months the same state
    rule (macro.monitor.situations.engine.state_path, each situation's deciding version, Galt not counted, S17 left
    out) run on the weekly board's full-grid scores. Rows of the pinned file are kept as they are; recomputed rows that
    differ inside the pinned months are counted and printed, never used.
It appends one month (the board's last month-end) to the append-only ledger when that month is later than the ledger's
last month, and writes macro/site_data/views/views_live.json (the live month's stances, sub-rule states, readings, B1 /
B2 / E2 stances and E1's forecast table, a described line). Nothing here scores a view: a live call is scored only
when its windows end (3.9), by a later, separately registered step."""
import csv
import json
import os
import subprocess
import time

import numpy as np
import pandas as pd

from . import VERSION, forecast as FC, inputs as IN, registry as VR, site as SI, stance as ST

LIVE_JSON = "views_live.json"


def git_head_sha256(repo, rel):
    """sha256 of the file `rel` as committed at HEAD (the weekly board), or None."""
    r = subprocess.run(["git", "-C", repo, "show", "HEAD:%s" % rel], capture_output=True)
    if r.returncode != 0:
        return None
    import hashlib
    return hashlib.sha256(r.stdout).hexdigest()


def live_states(raw, pinned_path, out_path, log=print):
    """Deciding states for every month of the weekly board: pinned rows kept, later rows from the state rule. -> path."""
    from ..monitor.situations import engine as E, runner as SR, spec as SP
    fg = IN.full_grid(raw)
    S = fg["S"]
    pinned = IN.load_states(pinned_path)
    Sp, ids = SR.admitted("not-counted")                          # GALT_ADMISSION_2026-12-07: not counted
    ids = [i for i in ids if i in pinned.columns]
    rec = pd.DataFrame({sid: E.state_path(S, SP.version_legs(Sp[sid], Sp[sid]["deciding"]))[0] for sid in ids})
    both = rec.index.intersection(pinned.index)
    a, b = pinned.loc[both, ids], rec.loc[both, ids]
    differ = int((~((a == b) | (a.isna() & b.isna()))).values.sum())
    log("live states: %d recomputed cells differ from the pinned states inside the pinned months (pinned kept)" % differ)
    later = rec[rec.index > pinned.index[-1]]
    out = pd.concat([pinned[ids], later])
    d = out.copy()
    d.insert(0, "month", [str(p) for p in d.index])
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w") as f:
        f.write(d.to_csv(index=False, float_format="%.0f"))
    return out_path, differ, [str(p) for p in later.index]


def live_build(repo, raw, sit, board, work, log=print):
    """A runner.Build on the weekly inputs (no pin check: the board and the raw store are the weekly ones)."""
    from .runner import Build
    states_path, differ, later = live_states(raw, os.path.join(repo, VR.PINS["states_deciding"][0]),
                                             os.path.join(work, "states_live.csv"), log=log)
    pins = {"board_history": {"path": board, "sha256": SI.sha256(board)},
            "states_deciding": {"path": states_path, "sha256": SI.sha256(states_path)},
            "monitor_data": "weekly", "macro_data": "weekly", "situations_inputs": "weekly (inputs-only rebuild)"}
    b = Build(repo, None, pins=pins, paths=(raw, sit), log=log)
    b.live_facts = {"states_recomputed_differ_in_pinned_months": differ, "states_live_months": later}
    return b


def ledger_rows(b, month, extra):
    """Rows of one month: every view at its levels, E1, E2, B1 and B2 (6- and 12-month), every item."""
    k = [str(p) for p in b.months].index(month)
    rows = []
    for v in VR.VIEW_IDS:
        for L, x in b.res[v]["levels"].items():
            for j, it in enumerate(VR.LEVELS[L]):
                rows.append((v, L, it, int(x["stance"][k, j]) if x["has"][k] else None))
    for L in ("A", "B"):
        for j, it in enumerate(VR.LEVELS[L]):
            rows.append(("E1", L, it, int(b.e1[L]["stance"][k, j]) if b.e1[L]["has"][k] else None))
        for m in ("E2", "B1_6m", "B1_12m", "B2_6m", "B2_12m"):
            df = extra[L][m]
            for j, it in enumerate(VR.LEVELS[L]):
                x = df.iat[k, j]
                rows.append((m, L, it, None if x != x else int(x)))
    return rows


def month_block(b, k, extra):
    """The live month's page data (same shapes as views.json, one month)."""
    t = str(b.months[k])
    return SI._clean({
        "month": t, "dials": {d: b.dials[d][k] for d in ("growth_level", "growth_dir", "infl_dir")},
        "views": {v: {"state": {sid: p[k] for sid, p in b.res[v]["subrules"].items()},
                      "stance": {L: (None if not x["has"][k] else [int(s) for s in x["stance"][k]])
                                 for L, x in b.res[v]["levels"].items()}} for v in VR.VIEW_IDS},
        "E1": {L: {"stance": None if not b.e1[L]["has"][k] else [int(s) for s in b.e1[L]["stance"][k]],
                   "m": None if not b.e1[L]["has"][k] else [round(float(z), 4) for z in b.e1[L]["m"][k]],
                   "n_views": int(b.e1[L]["n_views"][k])} for L in ("A", "B")},
        "extra": {L: {m: (None if np.isnan(df.values[k]).all() else [None if x != x else int(x) for x in df.values[k]])
                      for m, df in mem.items()} for L, mem in extra.items()},
        "readings": SI.readings_now(b, k), "paper_now": SI.paper_now(b, k),
        "dark": SI.dark_sources(b.months[:k + 1], {v: {"subrules": {s: p[:k + 1] for s, p in r["subrules"].items()},
                                                       "levels": {L: {"has": x["has"][:k + 1]} for L, x in
                                                                  r["levels"].items()}} for v, r in b.res.items()}),
        "forecast": {L: FC.table(ST.stance_frame(b.e1[L], b.months, L), b.series.returns, L, b.months[k])
                     for L in ("A", "B")}})


def menu_missing_line(b, month):
    """Information only (no rule reads it): how many menu items lack month t's return on the rebuilt menu."""
    rt = b.series.returns
    row = rt.reindex(pd.PeriodIndex([month], freq="M")).iloc[0]
    return "views live: %d of %d menu items lack month %s's return on the rebuilt menu (information only)" % (
        int(row.isna().sum()), len(rt.columns), month)


# MONITOR_PROTOCOL 3.13 (h): month t is appended only when every delay-'none' monthly average the views use is scored at
# t with data month t (age 0) on the weekly board; until then the step waits for the next Saturday (a wait is not a gap).
# The menu's month-t returns (V08a / V08b) are NOT waited for: 3.13 (h) names board readings only, and a view whose
# reading is missing has no stance that month (3.12 item 4); waiting for them would be a new rule.
READY = ("curve", "fed_gate", "baa", "baa_speed", "y10_12m", "dollar_12m")

GUARDED = ("macro/views", "macro/monitor", "tests/views_smoke.py")     # CHECK_VIEWS_RUN S5: clean code tree


def code_clean(repo):
    """-> list of uncommitted changes in the code the live step runs (empty = clean)."""
    r = subprocess.run(["git", "-C", repo, "status", "--porcelain", "--"] + list(GUARDED), capture_output=True, text=True)
    if r.returncode != 0:
        return ["git status failed: %s" % r.stderr[-200:]]
    return [x for x in r.stdout.splitlines() if x.strip()]


def run(repo, raw, sit, ledger, appended, site_dir, work, board=None, log=print, require_clean=True):
    """-> dict of what happened. Appends at most one month; never rewrites a row (ledger.append refuses). Refuses
    (no row) while the code it runs has uncommitted changes (CHECK_VIEWS_RUN S5). Waits (no row, {'waiting': [...]},
    exit 0) while a READY reading of month t is not yet month t's on this board (3.13 (h))."""
    from . import ledger as LG
    if require_clean:
        dirty = code_clean(repo)
        if dirty:
            log("views live: NO ROW WRITTEN: uncommitted changes in %s: %s" % (" ".join(GUARDED), "; ".join(dirty[:5])))
            return {"appended": 0, "refused": "dirty code tree"}
    rel = VR.PINS["board_history"][0]
    board = board or os.path.join(repo, rel)
    bh = json.load(open(board))
    month = bh["months"][-1]
    have = LG.months_in(ledger)
    if have and month <= have[-1]:
        log("views live: the board's last month-end %s is already in the ledger (last %s): nothing appended" % (
            month, have[-1]))
        return {"appended": 0, "month": month}
    k = bh["months"].index(month)
    late = [x for x in READY if bh["score"][x][k] is not None and bh["age"][x][k] not in (0, None)]
    if late:
        log("views live: waiting: month %s readings not yet published on this board: %s" % (month, ", ".join(late)))
        return {"appended": 0, "month": month, "waiting": late}
    b = live_build(repo, raw, sit, board, work, log=log)
    if str(b.months[-1]) != month:
        raise SystemExit("live build ends %s, the board %s" % (b.months[-1], month))
    extra = SI.extra_stances(b, log=log)
    allowed = [VR.PINS["board_history"][1]] + [h for h in (git_head_sha256(repo, rel),) if h]
    try:                                          # information only, before the append: it can never stop the step
        log(menu_missing_line(b, month))
    except Exception as e:  # noqa: BLE001
        log("views live: information line not available: %s" % e)
    try:
        n = LG.append(ledger, month, ledger_rows(b, month, extra), b.pins["board_history"]["sha256"], allowed, appended,
                      VERSION)
    except LG.LedgerRefused as e:
        log("views live: NO ROW WRITTEN for %s: %s" % (month, e))
        return {"appended": 0, "month": month, "refused": str(e)}
    blk = month_block(b, len(b.months) - 1, extra)
    blk.update({"version": VERSION, "built": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
                "board_sha256": b.pins["board_history"]["sha256"], "appended": appended,
                "window_start": "close of %s" % appended, "facts": b.live_facts})
    os.makedirs(site_dir, exist_ok=True)
    with open(os.path.join(site_dir, LIVE_JSON), "w") as f:
        json.dump(blk, f, separators=(",", ":"))
    log("views live: %d rows appended for %s (board %s...); %s written" % (n, month,
                                                                       b.pins["board_history"]["sha256"][:12], LIVE_JSON))
    return {"appended": n, "month": month}


def read_ledger(path):
    """-> {months, appended: {month: date}, rows, members} summary of the ledger for the site (or None)."""
    if not path or not os.path.exists(path):
        return None
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    months = sorted({r["month"] for r in rows})
    return {"months": months, "appended": {m: next(r["appended"] for r in rows if r["month"] == m) for m in months},
            "rows": len(rows), "members": sorted({r["member"] for r in rows}),
            "board_hash": {m: next(r["board_hash"] for r in rows if r["month"] == m) for m in months},
            "stances": {m: [[r["member"], r["level"], r["item"], r["stance"]] for r in rows if r["month"] == m]
                        for m in months}}
