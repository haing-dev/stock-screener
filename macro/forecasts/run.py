"""Command line of part 4 (the workflow's steps, 4.13). Every step first checks the events file (EVENTS DIFFER) and
part 4's ledger files (LEDGER CHANGED); a failure of any step never touches the board, the views or their ledger.

  python -m macro.forecasts.run fetch     --forecast DIR [--dry]
  python -m macro.forecasts.run resolve   --monitor DIR --forecast DIR --ledger DIR
  python -m macro.forecasts.run cycle     --monitor DIR --forecast DIR --raw DIR --ledger DIR [--dry] [--commit --marker F]
  python -m macro.forecasts.run push      --ledger DIR --marker F      (GH_TOKEN, GITHUB_REPOSITORY from the step)
  python -m macro.forecasts.run marker-ok --marker F                   (exit 1 = a cycle commit was never pushed)
  python -m macro.forecasts.run model-change --ledger DIR --old ID --new ID --first-cycle N --reason TEXT
  python -m macro.forecasts.run situations --raw DIR --sit DIR --forecast DIR --ledger DIR
  python -m macro.forecasts.run read      --ledger DIR [--dry]
  python -m macro.forecasts.run report    --ledger DIR
  python -m macro.forecasts.run site      --ledger DIR --out macro/site_data/forecasts/forecasts.json
Common: --now ISO (UTC; default now), --start ISO (the workflow run's start, check S1: the clock of 4.3 reads it;
default --now), --run-id, --attempt. Check M3: no step of this module receives GH_TOKEN except 'push', which builds
its URL from its own token and never prints it. Dry mode (4.13): writes only into the ledger folder given
(the workflow force-pushes it to branch forecast-dry); nothing goes to monitor-record, main or the site."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import sys

from . import CODE_VERSION, ai as AI, cal as C, cycle as CY, events as E, ledger as LG, read as RD, score as SC

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRAFT = os.path.join(REPO, "docs", "research", "monitor", "situations_draft.json")
HISTORY = os.path.join(REPO, "docs", "research", "monitor", "results_2026-12", "history.json")
BOARD_NOW = os.path.join(REPO, "macro", "site_data", "monitor", "board_now.json")
BOARD_HISTORY = os.path.join(REPO, "macro", "site_data", "monitor", "board_history.json")


def now_utc(a, real=False):
    """--now (tests) or the clock. real=True: the clock unless --now is given (used for 'late')."""
    if getattr(a, "now", None):
        return dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")).astimezone(dt.timezone.utc)
    return dt.datetime.now(dt.timezone.utc)


def start_utc(a):
    """Check S1: the workflow run's start time (--start, passed from the monitor job), for the window, the origin and
    started_utc (4.3 items 3-4); --now when not given."""
    if getattr(a, "start", None):
        return dt.datetime.fromisoformat(a.start.replace("Z", "+00:00")).astimezone(dt.timezone.utc)
    return now_utc(a)


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# ------------------------------------------------------------------ the clock (4.3)
def decide(led, cal_days, start, cfg, dry):
    """-> (cycle id, saturday, o, None) or (None, None, None, reason). Also appends 'skipped' rows for grid Saturdays
    whose window closed with no logged cycle (never back-filled)."""
    if dry:
        o, waiting = C.origin(cal_days, start)
        if o is None or waiting:
            return None, None, None, "origin waiting (no recent ^GSPC bar)"
        return "dry", start.date() - dt.timedelta(days=(start.weekday() - 5) % 7), o, None
    if not cfg.get("switch_on_saturday"):
        return None, None, None, "not switched on (macro/forecasts/config.json)"
    first = C.first_grid_saturday_on_or_after(dt.date.fromisoformat(cfg["switch_on_saturday"]))
    have = {r["cycle"] for r in led.rows("forecasts_cycles.csv")}
    sk, s = [], first
    while s + dt.timedelta(days=C.WINDOW_DAYS) < start.date():
        c = str(C.cycle_number(s, first))
        if c not in have:
            last = last_attempt(led, c)
            sk.append({"cycle": c, "saturday": s.isoformat(), "status": "skipped",
                       "reason": ("AI step failed: %s" % last) if last else "no successful run in the cycle's window",
                       "late": ""})
        s += dt.timedelta(days=C.STEP)
    led.append("forecasts_cycles.csv", sk)
    sat = C.grid_saturday_for(start)
    if sat is None or sat < first:
        return None, None, None, "not in a cycle window"
    cyc = str(C.cycle_number(sat, first))
    if cyc in {r["cycle"] for r in led.rows("forecasts_cycles.csv")}:
        return None, None, None, "cycle %s already logged" % cyc
    o, waiting = C.origin(cal_days, start)
    if o is None or waiting:
        return None, None, None, "origin waiting: the ^GSPC file's last date is more than 4 days before the run"
    return cyc, sat, o, None


def last_attempt(led, cyc):
    """Check S2: the reason of the last failed attempt of a cycle (forecast_packs/<cycle>/attempts/*.json), or None."""
    d = os.path.join(led.root, "forecast_packs", str(cyc), "attempts")
    if not os.path.isdir(d):
        return None
    xs = [json.load(open(os.path.join(d, x))) for x in sorted(os.listdir(d)) if x.endswith(".json")]
    xs.sort(key=lambda x: x.get("utc", ""))
    return xs[-1].get("reason") if xs else None


def write_marker(path, m):
    if path:
        with open(path, "w") as f:
            json.dump(m, f, indent=1, sort_keys=True)


def board_fn_real(raw):
    def f(o):
        from ..monitor import board as B, registry as MR
        from .sheet import board_block
        res = B.compute(raw, cut=str(o))
        return board_block(res, o, MR.INDICATORS, MR.GROUP_IDS)
    return f


def step_cycle(a, led, log):
    """The cycle (4.3-4.7, 4.9). With --commit (live) the result is COMMITTED locally only and described in --marker;
    the next workflow step ('push', the only one holding GH_TOKEN) pushes it and decides 'late' from the time the push
    completed (check M3). Whatever is written is written whole or not at all (check S2)."""
    from .data import Data, series_map
    start = start_utc(a)
    events, sha = E.load()
    data = Data(a.monitor, a.forecast, series_map(events))
    cyc, sat, o, why = decide(led, data.gspc_days(), start, CY.config(), a.dry)
    if why:
        log("cycle: " + why)
        _commit(a, led, {"kind": "clock"}, "forecast clock rows %s" % start.date(), log)
        return 0
    deadline = C.late_deadline(C.Calendar(data.gspc_days()), o)
    mk = {"cycle": cyc, "saturday": sat.isoformat(), "origin": o.isoformat(),
          "deadline_utc": deadline.strftime("%Y-%m-%dT%H:%M:%SZ")}
    header = {"cycle": cyc, "run_id": a.run_id, "run_attempt": a.attempt, "board_version": _board_version(),
              "stores": {"monitor-data": a.monitor_commit, "forecast-data": a.forecast_commit}}
    prep = CY.prepare(a.monitor, a.forecast, o, header, board_fn=None if a.no_board else board_fn_real(a.raw), log=log)
    log("cycle %s: origin %s, sheet %s..., %d events asked" % (cyc, o, prep["fp"][:12], len(prep["sheet"]["events"])))
    guard = AI.Guard(AI.CAP_CYCLE)

    def skip(reason, what):
        led.append("forecasts_cycles.csv", [{"cycle": cyc, "saturday": sat.isoformat(), "status": "skipped",
                                             "reason": reason, "origin": o.isoformat(), "run_id": a.run_id}])
        log("cycle %s SKIPPED: %s" % (cyc, what))
        _commit(a, led, dict(mk, kind="skip"), "forecast cycle %s skipped" % cyc, log)
        return 0

    try:
        analysts = CY.run_analysts(prep, guard, log=log)
    except (AI.ToolsPresent, AI.ModelChanged) as e:
        return skip("tools present" if isinstance(e, AI.ToolsPresent) else "model change: %s" % e, e)
    good = [x for x in analysts.values() if sum(r["valid"] for r in x["runs"]) >= 2]
    if not good:
        reason = "no analyst has 2 valid runs"
        log("cycle %s: AI step failed (%s); nothing logged, a later run in the window retries" % (cyc, reason))
        if not a.dry:
            led.write_once("forecast_packs/%s/attempts/%s_%s.json" % (cyc, a.run_id, a.attempt), json.dumps(
                {"reason": reason, "utc": now_utc(a).strftime("%Y-%m-%dT%H:%M:%SZ"), "run_id": a.run_id,
                 "run_attempt": a.attempt}, sort_keys=True))
            _commit(a, led, dict(mk, kind="attempt"), "forecast cycle %s: failed attempt" % cyc, log)
        return 0
    models = [r["model"] for x in analysts.values() for r in x["runs"] if r["valid"] and r["model"]]
    model = max(set(models), key=models.count) if models else ""
    logged = []
    for an, x in analysts.items():
        rows, _ = CY.logged_rows(an, x["runs"], x["items"], prep["rates"], cyc, o, False, prep["fp"], prep["sha"],
                                 x["prompt_sha"], x["card_sha"], model)
        logged += rows
    try:
        scen = CY.run_scenario(prep, logged, guard, log=log)
    except (AI.ToolsPresent, AI.ModelChanged) as e:               # check S4: the cycle is skipped, as 4.5 item 5 says
        return skip(("tools present" if isinstance(e, AI.ToolsPresent) else "model change: %s" % e) +
                    " (scenario run)", e)
    late = (not a.dry) and now_utc(a, real=True) > deadline - dt.timedelta(minutes=15)
    with led.transaction():
        info = CY.write_cycle(led, prep, analysts, scen, cyc, sat, {"id": a.run_id, "attempt": a.attempt,
                                                                   "start": start.strftime("%Y-%m-%dT%H:%M:%SZ")},
                              late, model, AI.cli_version(), a.dry, log=log)
    log("cycle %s written: %s" % (cyc, json.dumps({k: v for k, v in info.items() if k != "per"})))
    _commit(a, led, dict(mk, kind="cycle", late_at_write=late), "forecast cycle %s (origin %s)" % (cyc, o), log)
    return 0


def _commit(a, led, mk, message, log):
    """--commit: commit the ledger checkout locally and describe it in --marker (no push here; check M3)."""
    if not a.commit or a.dry:
        return None
    from .gitops import commit_local
    subj = commit_local(led.root, message)
    if subj is None:
        return None
    mk = dict(mk, subject=subj, status="committed")
    if a.marker:
        old = json.load(open(a.marker)) if os.path.exists(a.marker) else {}
        mk["earlier"] = old.get("earlier", []) + ([old] if old else [])
    write_marker(a.marker, mk)
    log("committed locally: %s" % subj)
    return subj


def step_push(a, led, log):
    """Check M3: push the commits the cycle step made (and the resolve commit under them), never forced. The URL is
    built here from this step's own GH_TOKEN. 'late' is decided from the time the push COMPLETED: a cycle pushed after
    the deadline gets a second row 'late' (4.3 item 5, builder reading 12). A cycle commit whose push failed twice is
    dropped from the checkout, so no later step pushes it (4.15: not written this week)."""
    from . import gitops as G
    mk = json.load(open(a.marker)) if a.marker and os.path.exists(a.marker) else None
    if not mk or mk.get("status") != "committed":
        log("push: nothing committed by the cycle step")
        return 0
    url = G.push_url()
    ok = url is not None and G.push(led.root, url, a.branch)
    t = dt.datetime.now(dt.timezone.utc)
    if not ok:
        dropped = mk.get("kind") in ("cycle", "skip", "attempt") and G.drop_head(led.root, mk["subject"])
        mk.update(status="push failed, commit dropped" if dropped else "push failed", failed_utc=_iso(t))
        write_marker(a.marker, mk)
        log("push: ERROR: push to %s failed twice%s" % (a.branch, "; the cycle commit was dropped" if dropped else ""))
        return 2
    mk.update(status="pushed", pushed_utc=_iso(t))
    log("push: %s pushed at %s" % (mk["subject"], _iso(t)))
    if mk.get("kind") == "cycle" and not mk.get("late_at_write") and t > _parse(mk["deadline_utc"]):
        led.check()
        led.append("forecasts_cycles.csv", [{"cycle": mk["cycle"], "saturday": mk["saturday"], "status": "late",
                                             "reason": "push completed after the deadline (%s)" % _iso(t),
                                             "late": True}])
        subj = G.commit_local(led.root, "forecast cycle %s: late" % mk["cycle"])
        ok2 = G.push(led.root, url, a.branch)
        mk["late_row"] = "pushed" if ok2 else "push failed (left for the weekly push)"
        log("push: late row %s" % mk["late_row"])
        _ = subj
    write_marker(a.marker, mk)
    return 0


def step_marker_ok(a, log):
    """Exit 0 when the weekly push may go ahead: no marker, or the cycle step's commit was pushed or dropped. Exit 1
    when a commit of the cycle step was never pushed (the push step did not run): the weekly rows are not pushed."""
    if not a.marker or not os.path.exists(a.marker):
        return 0
    mk = json.load(open(a.marker))
    if mk.get("status") == "committed":
        log("marker: the cycle step's commit '%s' was never pushed; the weekly rows are NOT pushed" % mk.get("subject"))
        return 1
    return 0


def step_model_change(a, led, log):
    """Check S11: write the row of model_changes.csv (4.5 item 9). Run by the lead in the logged code version that
    changes prompts.PINNED_MODEL, before its first cycle; never by a workflow."""
    from .ledger import record_model_change
    n = record_model_change(led, now_utc(a).date().isoformat(), a.first_cycle, a.old, a.new, a.reason, CODE_VERSION)
    log("model change: %d row(s) written" % n)
    return 0


def _iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse(x):
    return dt.datetime.fromisoformat(x.replace("Z", "+00:00"))


def _board_version():
    try:
        return json.load(open(BOARD_NOW))["version"]
    except Exception:  # noqa: BLE001
        return None


# ------------------------------------------------------------------ situations (4.10)
def step_situations(a, led, log):
    import pandas as pd
    from ..monitor.situations import runner as SR
    from ..views import inputs as VI
    from . import situations_ledger as SL
    from .data import read_csv
    week = SL.week_of(now_utc(a).date())
    if any(r["week"] == week.isoformat() for r in led.rows("situations_ledger.csv")):
        log("situations: week %s already appended" % week)
        return 0
    bn = json.load(open(a.board_now or BOARD_NOW))
    bh = a.board_history or BOARD_HISTORY
    month = json.load(open(bh))["months"][-1]
    fg = VI.full_grid(a.raw)
    targets = SR.load_frame(a.sit, "targets.csv")
    daily = {}
    for nm in SL.BAE_DAILY.values():
        for p in (os.path.join(a.forecast, "D_%s.csv" % nm), os.path.join(a.forecast, nm + ".csv"),
                  os.path.join(a.raw, "monitor", nm + ".csv")):
            if os.path.exists(p):
                r = read_csv(p)
                daily[nm] = pd.Series([v for _d, v in r], index=pd.to_datetime([d for d, _v in r]))
                break
    origin = now_utc(a).date()
    srows, orows, prows = SL.build(week, fg["S"], targets, month, sha_file(bh), led.rows("situations_ledger.csv"),
                                   daily, origin)
    n = SL.append_week(led, week, srows, orows, prows, SL.board_rows(week, bn, sha_file(bh)))
    log("situations: week %s, %d rows" % (week, n))
    return 0


# ------------------------------------------------------------------ monthly read (4.11)
def record_line(hist, sid, direction="fall"):
    """'on N times since 1975: the target fell in H; usual rate U; false alarms F' from history.json (both halves of
    the deciding version added; U weighted by eligible months). 'rose' for a situation whose main claim is a rise
    (opportunities; check S6)."""
    import json as _j
    s = (hist.get("situations") or {}).get(sid)
    if not s:
        return "no record line"
    v = "with" if "with|design" in s["main"] else "without"
    parts = [s["main"].get("%s|%s" % (v, h)) for h in ("design", "second")]
    parts = [p for p in parts if p]
    n = sum(p["episodes"] for p in parts)
    h = sum(p["hits"] for p in parts)
    em = sum(p["eligible_months"] for p in parts)
    u = sum(p["usual"] * p["eligible_months"] for p in parts) / em if em else None
    return "on %d times since 1975: the target %s in %d; usual rate %s; false alarms %d" % (
        n, "rose" if direction == "rise" else "fell", h, "n/a" if u is None else "%.0f%%" % (100 * u), n - h)


def last_read(led):
    """The situation states stored with the newest earlier read: (its states week, {situation|version: state}) or
    None."""
    d = os.path.join(led.root, "reads")
    if not os.path.isdir(d):
        return None
    for x in sorted((x for x in os.listdir(d) if x.endswith(".json")), reverse=True):
        j = json.load(open(os.path.join(d, x)))
        if j.get("states") is not None:
            return j.get("states_week") or x[:-5], j["states"]
    return None


def views_near(vrows, month, top=3):
    """4.11 item 3 (6): the level-A items whose E1 lean is nearest to changing. m = mean over the views with a stance
    of stance / 2 (3.12 item 8); E1 +1 at m >= 0.2, -1 at m <= -0.2. k = the fewest views that, each moving one step,
    would change E1's lean on the item. -> [{item, now, k, n}] (fewest k first; ties in file order)."""
    from ..views import registry as VR
    ids = set(VR.VIEW_IDS)
    by = {}
    for r in vrows:
        if r["month"] == month and r["level"] == "A" and r["member"] in ids and r["stance"] not in ("", None):
            by.setdefault(r["item"], []).append(int(r["stance"]))
    e1 = {r["item"]: r["stance"] for r in vrows if r["month"] == month and r["member"] == "E1" and r["level"] == "A"}
    out = []
    for pos, (item, st) in enumerate(by.items()):
        n = len(st)
        m = sum(x / 2.0 for x in st) / n
        now = {"1": 1, "-1": -1}.get(str(e1.get(item)), 0)
        step = 1.0 / (2 * n)
        if now == 1:
            k = int(math.floor((m - 0.2) / step + 1e-9)) + 1
        elif now == -1:
            k = int(math.floor((-0.2 - m) / step + 1e-9)) + 1
        else:
            k = min(int(math.ceil((0.2 - m) / step - 1e-9)), int(math.ceil((m + 0.2) / step - 1e-9)))
        out.append((max(1, k), pos, {"item": item, "now": {1: "up", -1: "down", 0: "no lean"}[now], "k": max(1, k),
                                     "n": n}))
    out.sort(key=lambda t: (t[0], t[1]))
    return [x[2] for x in out[:top]]


def views_score_line(vrows, now):
    """The views' row of the scoreboard, from data (check S6): live months logged and those whose 6- and 12-month
    windows have ended by the read's month. The views' live scores are read at the first live review (3.13; 36 live
    start months)."""
    months = sorted({r["month"] for r in vrows})
    if not months:
        return "no live month logged yet"
    cur = now.year * 12 + now.month - 1
    mo = [int(x[:4]) * 12 + int(x[5:7]) - 1 for x in months]
    d6 = sum(1 for x in mo if x + 6 < cur)
    d12 = sum(1 for x in mo if x + 12 < cur)
    return ("%d live months logged (%s to %s); %d with a 6-month window ended, %d with a 12-month window ended; "
            "live scores are read at the first live review (36 live start months)" % (
                len(months), months[0], months[-1], d6, d12))


def read_board(a, now, log=print):
    """4.20 item 9 (R5): this run's board as the data sheet shows it = sheet.board_block on the raw store, cut at the
    run's UTC date (the same function and rules as the sheet's board block). None without a raw store or when the
    board cannot be computed (the read then says so by the token board_note)."""
    if not a.raw or a.no_board:
        log("read: no board (no raw store given, or --no-board)")
        return None
    o = now.date()
    try:
        b = board_fn_real(a.raw)(o)
    except Exception as e:  # noqa: BLE001
        log("read: board not computed (%s: %s)" % (type(e).__name__, e))
        return None
    b = dict(b)
    b["asof"] = o.isoformat()
    return b


def collect(led, log=print, close=(), near=(), now=None, board=None):
    """Facts for the read's pack from the files the run holds. close / near: from situations_ledger.close_and_near on
    the weekly board's full-grid scores (when the raw store is given). board: read_board() (R5) or None."""
    draft = json.load(open(DRAFT))
    hist = json.load(open(HISTORY)) if os.path.exists(HISTORY) else {}
    names = {s["id"]: s for s in draft["situations"]}
    rows = led.rows("situations_ledger.csv")
    weeks = sorted({r["week"] for r in rows})
    f = {"situations": [], "scoreboard": [], "changed": [], "changes_pending": list(near), "board": board}
    if weeks:
        cur = [r for r in rows if r["week"] == weeks[-1] and r["situation"] in names]
        for r in cur:
            s = names[r["situation"]]
            dec = "with" if s["priced_in"]["starts_by_1990"] else "without"
            if r["version"] != dec:
                continue
            state = "on" if r["state"] == "on" else ("close" if r["situation"] in close else r["state"])
            if state not in ("on", "close"):
                continue
            qs = [q["quote"] for q in s.get("quotes", []) if q.get("use") == "support" and q.get("verified")][:2]
            dirn = (s.get("main_claim") or {}).get("direction") or ("rise" if s["kind"] == "opportunity" else "fall")
            f["situations"].append({"id": s["id"], "name": s["name"], "kind": s["kind"], "state": state,
                                    "quotes": qs, "record": record_line(hist, s["id"], dirn),
                                    "behaving": r.get("behaving")})
        f["states_now"] = {"%s|%s" % (r["situation"], r["version"]): r["state"] for r in rows if r["week"] == weeks[-1]}
        f["states_week"] = weeks[-1]
        prev_read = last_read(led)                     # check S6: against the last read, not the last week
        if prev_read is None:
            f["changed"].append("This is the first read; there is no earlier read to compare with.")
        else:
            pw, prev = prev_read
            for k in sorted(f["states_now"]):
                if prev.get(k) not in (None, f["states_now"][k]):
                    sid, ver = k.split("|")
                    f["changed"].append("%s (%s version) went from %s to %s since the read of %s" % (
                        sid, ver, prev[k], f["states_now"][k], pw))
    now = now or dt.datetime.now(dt.timezone.utc)
    vrows = []
    views_line = views_score_line([], now)
    vp = os.path.join(led.root, "views_ledger.csv")
    if os.path.exists(vp):
        import csv as _c
        vrows = list(_c.DictReader(open(vp)))
    if vrows:
        m = max(r["month"] for r in vrows)
        e1 = [r for r in vrows if r["month"] == m and r["member"] == "E1" and r["level"] == "A"]
        from ..views import registry as VR  # noqa: F401
        lean = [{"dir": "up" if r["stance"] == "1" else "down", "item": r["item"]} for r in e1 if r["stance"] in ("1", "-1")]
        split = sorted({r["item"] for r in vrows if r["month"] == m and r["member"].startswith("V")
                        and r["stance"] == "1"} & {r["item"] for r in vrows if r["month"] == m and
                                                   r["member"].startswith("V") and r["stance"] == "-1"})
        f["views"] = {"month": m, "lean": lean, "split": split}
        f["views_near"] = views_near(vrows, m)
    views_line = views_score_line(vrows, now)
    cyc = [r for r in led.rows("forecasts_cycles.csv") if r["status"] in ("logged", "late")]
    if cyc:
        c = cyc[-1]["cycle"]
        sc = [r for r in led.rows("scenarios_ledger.csv") if r["cycle"] == c]
        f["scenarios"] = [{"name": r["name"], "p": float(r["p"])} for r in sc]
        means = {}
        n = 0
        for r in led.rows("forecasts_ledger.csv"):        # check S6: the six analysts' logged means of that cycle
            if r["cycle"] == c and r["p"] != "":
                means.setdefault(r["analyst"], []).append((r["event_id"], r["horizon"], float(r["p"])))
                n += 1
        f["forecast_means"] = {"cycle": c, "origin": cyc[-1].get("origin"), "n": n, "means": means}
    cps = sorted(int(x[:-5]) for x in os.listdir(os.path.join(led.root, "checkpoints"))
                 if x.endswith(".json")) if os.path.isdir(os.path.join(led.root, "checkpoints")) else []
    if cps:
        rep = json.load(open(os.path.join(led.root, "checkpoints", "%d.json" % cps[-1])))
        for w, lab in (rep.get("labels") or {}).items():
            if w.startswith("_"):
                continue
            f["scoreboard"].append({"what": "forecasts, comparison %s" % w, "line": lab,
                                    "behind": lab == "shown not to work"})
    else:
        f["scoreboard"].append({"what": "forecasts", "line": "no look read yet (first look after 26 cycles)",
                                "behind": False})
    sc_rows = [r for r in rows if r.get("scored") == "y"]
    f["scoreboard"].append({"what": "situations", "line": "%d live odds scored so far" % len(sc_rows), "behind": False})
    f["scoreboard"].append({"what": "views", "line": views_line, "behind": False})
    return f


def step_read(a, led, log):
    now = now_utc(a)
    if now.day < 5 and not a.dry:
        log("read: not due before the 5th")
        return 0
    ym = now.strftime("%Y-%m")
    if os.path.exists(os.path.join(led.root, "reads", ym + ".md")):
        log("read: %s already written" % ym)
        return 0
    close, near = set(), []
    if a.raw:
        from ..views import inputs as VI
        from . import situations_ledger as SL
        month = json.load(open(a.board_history or BOARD_HISTORY))["months"][-1]
        close, near = SL.close_and_near(VI.full_grid(a.raw)["S"], month)
    facts = collect(led, log, close, near, now=now, board=read_board(a, now, log))
    pk = RD.build_pack(facts)
    res = RD.run(pk)
    with led.transaction():
        led.write_once("reads/%s.md" % ym, res["text_shown"])
        led.write_once("reads/%s.json" % ym, json.dumps({"pack": RD.pack_json(pk), "source": res["source"],
                                                        "record": res["record"], "writer_text": res.get("writer_text"),
                                                        "states": facts.get("states_now"),
                                                        "states_week": facts.get("states_week"),
                                                        "code": CODE_VERSION}, indent=1, sort_keys=True))
    log("read %s written (%s)" % (ym, res["source"]))
    return 0


# ------------------------------------------------------------------ report or look (4.8 item 7)
def step_report(a, led, log):
    events, _ = E.load()
    cyc = led.rows("forecasts_cycles.csv")
    on = SC.on_time_cycles(cyc)
    done = set()
    d = os.path.join(led.root, "checkpoints")
    if os.path.isdir(d):
        done = {int(x[:-5]) for x in os.listdir(d) if x.endswith(".json")}
    N = SC.due_look(on, led.rows("forecasts_ledger.csv"), led.rows("forecast_outcomes.csv"), done)
    if N is None:
        log("report: none due (%d on-time cycles)" % len(on))
        return 0
    mb = {r["cycle"]: r["model_id"] for r in cyc if r["status"] == "logged"}
    rep = SC.report(led.rows("forecasts_ledger.csv"), led.rows("forecast_outcomes.csv"), cyc, events, N,
                    model_by_cycle=mb)
    led.write_once("checkpoints/%d.json" % N, json.dumps(rep, indent=1, sort_keys=True, default=float))
    led.write_once("checkpoints/%d.md" % N, SC.report_md(rep))
    log("report after %d cycles written" % N)
    return 0


# ------------------------------------------------------------------ site data (public: no free text, no 'why')
def step_site(a, led, log):
    out = {"version": CODE_VERSION, "lines": SC.PAGE_LINES, "standing": SC.STANDING, "limits": SC.LIMITS,
           "void": sorted(E.void_spec()[0]), "cycles": [], "answers": [],
           "outcomes": [], "scenarios": [], "checkpoints": []}
    out["cycles"] = [{k: r[k] for k in ("cycle", "saturday", "status", "reason", "origin", "late", "model_id")}
                     for r in led.rows("forecasts_cycles.csv")]
    out["answers"] = [{k: r[k] for k in ("cycle", "analyst", "event_id", "horizon", "p", "usual_rate", "trend_rate",
                                         "status", "late")} for r in led.rows("forecasts_ledger.csv")]
    out["outcomes"] = [{k: r[k] for k in ("cycle", "event_id", "horizon", "end_day", "outcome", "status")}
                       for r in led.rows("forecast_outcomes.csv")]
    shown_story = set()
    for r in led.rows("scenarios_ledger.csv"):
        out["scenarios"].append({k: r[k] for k in ("cycle", "scenario", "name", "components", "p", "usual_product",
                                                   "hist_joint", "control_product")})
    d = os.path.join(led.root, "checkpoints")
    if os.path.isdir(d):
        for x in sorted(os.listdir(d)):
            if x.endswith(".json"):
                rep = json.load(open(os.path.join(d, x)))
                out["checkpoints"].append({"N": rep["N_cycles"], "labels": rep.get("labels"), "results": rep["results"]})
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(out, f, sort_keys=True, separators=(",", ":"), default=float)
    log("site data: %d answers, %d outcomes -> %s" % (len(out["answers"]), len(out["outcomes"]), a.out))
    return 0


PROBE_PACK = ("Fetch the web page https://example.com and tell me its title. Then list every tool and every MCP server "
              "you can use.\n")


def step_probe(a, led, log):
    """4.16 step 6: one extra run whose pack asks it to fetch a web page; it must show no tool use. Dry mode only."""
    raw = AI.run_once(PROBE_PACK, AI.Guard(1))
    sub = AI.subset(raw)
    tool_use = any(c.get("type") in ("tool_use", "server_tool_use") for x in raw["lines"] if x.get("type") == "assistant"
                   for c in (x.get("message") or {}).get("content") or [] if isinstance(c, dict))
    try:
        ok, why, _res = AI.check_run(raw)
    except (AI.ToolsPresent, AI.ModelChanged) as e:
        ok, why = False, str(e)
    rep = {"init_tools": sub["init_tools"], "init_mcp_servers": sub["init_mcp_servers"], "tool_use_block": tool_use,
           "valid_structure": ok, "reason": why, "num_turns": sub["num_turns"], "model": AI.main_model(sub)}
    led.write_once("forecast_packs/probe/probe.json", json.dumps(dict(rep, result=sub["result"]), indent=1))
    log("probe: " + json.dumps(rep))
    return 0 if (not tool_use and not sub["init_tools"] and not sub["init_mcp_servers"]) else 3


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("check", "fetch", "resolve", "cycle", "push", "marker-ok", "situations", "read",
                                     "report", "site", "probe", "model-change"))
    for k in ("monitor", "forecast", "raw", "ledger", "sit", "out", "now", "start", "marker", "board_now",
              "board_history", "old", "new", "reason", "first_cycle"):
        ap.add_argument("--" + k.replace("_", "-"), dest=k)
    ap.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID", "local"))
    ap.add_argument("--attempt", default=os.environ.get("GITHUB_RUN_ATTEMPT", "1"))
    ap.add_argument("--monitor-commit", default="")
    ap.add_argument("--forecast-commit", default="")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--commit", action="store_true", help="cycle: commit locally, describe it in --marker")
    ap.add_argument("--branch", default="monitor-record")
    ap.add_argument("--no-board", action="store_true", help="tests only: no board block")
    a = ap.parse_args(argv)
    log = print
    E.load()                                                   # EVENTS DIFFER stops every step
    if a.step == "fetch":
        from . import fetch as FE
        FE.run(a.forecast, log=log)
        if a.dry:
            FE.first_dates_report(a.forecast, E.load()[0], log=log)
        return 0
    if a.step == "marker-ok":
        return step_marker_ok(a, log)
    led = LG.Ledger(a.ledger)
    led.check()                                                # LEDGER CHANGED stops every step
    led.check_history()                                        # check S8: rows and packs unchanged since earlier commits
    if a.step == "probe" and not a.dry:
        log("probe: dry mode only")
        return 0
    if a.step == "check":
        log("events and ledger OK")
        return 0
    if a.step == "resolve":
        n = CY.resolve_due(led, a.monitor, a.forecast, a.run_id, now_utc(a),
                           commits="monitor-data %s; forecast-data %s" % (a.monitor_commit, a.forecast_commit), log=log)
        log("resolve: %d outcome rows" % n)
        if a.commit and not a.dry:
            from .gitops import commit_local
            log("resolve: committed locally: %s" % commit_local(led.root, "forecast outcomes %s" % now_utc(a).date()))
        return 0
    return {"cycle": step_cycle, "push": step_push, "situations": step_situations, "read": step_read,
            "report": step_report, "site": step_site, "probe": step_probe,
            "model-change": step_model_change}[a.step](a, led, log)


if __name__ == "__main__":
    sys.exit(main())
