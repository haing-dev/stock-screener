"""Command line of part 4 (the workflow's steps, 4.13). Every step first checks the events file (EVENTS DIFFER) and
part 4's ledger files (LEDGER CHANGED); a failure of any step never touches the board, the views or their ledger.

  python -m macro.forecasts.run fetch     --forecast DIR [--dry]
  python -m macro.forecasts.run resolve   --monitor DIR --forecast DIR --ledger DIR
  python -m macro.forecasts.run cycle     --monitor DIR --forecast DIR --raw DIR --ledger DIR [--dry] [--push URL]
  python -m macro.forecasts.run situations --raw DIR --sit DIR --forecast DIR --ledger DIR
  python -m macro.forecasts.run read      --ledger DIR [--dry]
  python -m macro.forecasts.run report    --ledger DIR
  python -m macro.forecasts.run site      --ledger DIR --out macro/site_data/forecasts/forecasts.json
Common: --now ISO (UTC; default now), --run-id, --attempt. Dry mode (4.13): writes only into the ledger folder given
(the workflow force-pushes it to branch forecast-dry); nothing goes to monitor-record, main or the site."""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys

from . import CODE_VERSION, ai as AI, cal as C, cycle as CY, events as E, ledger as LG, read as RD, score as SC

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRAFT = os.path.join(REPO, "docs", "research", "monitor", "situations_draft.json")
HISTORY = os.path.join(REPO, "docs", "research", "monitor", "results_2026-12", "history.json")
BOARD_NOW = os.path.join(REPO, "macro", "site_data", "monitor", "board_now.json")
BOARD_HISTORY = os.path.join(REPO, "macro", "site_data", "monitor", "board_history.json")


def now_utc(a):
    if a.now:
        return dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")).astimezone(dt.timezone.utc)
    return dt.datetime.now(dt.timezone.utc)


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
            sk.append({"cycle": c, "saturday": s.isoformat(), "status": "skipped",
                       "reason": "no successful run in the cycle's window", "late": ""})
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


def board_fn_real(raw):
    def f(o):
        from ..monitor import board as B, registry as MR
        from .sheet import board_block
        res = B.compute(raw, cut=str(o))
        return board_block(res, o, MR.INDICATORS, MR.GROUP_IDS)
    return f


def step_cycle(a, led, log):
    from .data import Data, series_map
    start = now_utc(a)
    events, sha = E.load()
    data = Data(a.monitor, a.forecast, series_map(events))
    cyc, sat, o, why = decide(led, data.gspc_days(), start, CY.config(), a.dry)
    if why:
        log("cycle: " + why)
        return 0
    deadline = C.late_deadline(C.Calendar(data.gspc_days()), o)
    header = {"cycle": cyc, "run_id": a.run_id, "run_attempt": a.attempt, "board_version": _board_version(),
              "stores": {"monitor-data": a.monitor_commit, "forecast-data": a.forecast_commit}}
    prep = CY.prepare(a.monitor, a.forecast, o, header, board_fn=None if a.no_board else board_fn_real(a.raw), log=log)
    log("cycle %s: origin %s, sheet %s..., %d events asked" % (cyc, o, prep["fp"][:12], len(prep["sheet"]["events"])))
    guard = AI.Guard(AI.CAP_CYCLE)
    try:
        analysts = CY.run_analysts(prep, guard, log=log)
    except (AI.ToolsPresent, AI.ModelChanged) as e:
        reason = "tools present" if isinstance(e, AI.ToolsPresent) else "model change: %s" % e
        led.append("forecasts_cycles.csv", [{"cycle": cyc, "saturday": sat.isoformat(), "status": "skipped",
                                             "reason": reason, "origin": o.isoformat(), "run_id": a.run_id}])
        log("cycle %s SKIPPED: %s" % (cyc, e))
        return 0
    good = [x for x in analysts.values() if sum(r["valid"] for r in x["runs"]) >= 2]
    if not good:
        log("cycle %s: AI step failed (no analyst has 2 valid runs); nothing logged, a later run in the window retries" % cyc)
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
    except (AI.ToolsPresent, AI.ModelChanged) as e:
        scen = (None, "stopped: %s" % e, [], "")
    late = (not a.dry) and dt.datetime.now(dt.timezone.utc) > deadline - dt.timedelta(minutes=15)
    info = CY.write_cycle(led, prep, analysts, scen, cyc, sat, {"id": a.run_id, "attempt": a.attempt,
                                                               "start": start.strftime("%Y-%m-%dT%H:%M:%SZ")},
                          late, model, AI.cli_version(), a.dry, log=log)
    log("cycle %s written: %s" % (cyc, json.dumps({k: v for k, v in info.items() if k != "per"})))
    if a.push and not a.dry:
        from .gitops import commit_push
        ok, msg = commit_push(led.root, "forecast cycle %s (origin %s)" % (cyc, o), remote_url=a.push)
        log("push: " + msg)
        if ok and not late and dt.datetime.now(dt.timezone.utc) > deadline:
            led.append("forecasts_cycles.csv", [{"cycle": cyc, "saturday": sat.isoformat(), "status": "late",
                                                 "reason": "push completed after the deadline", "late": True}])
            log("push: " + commit_push(led.root, "forecast cycle %s: late" % cyc, remote_url=a.push)[1])
    return 0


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
def record_line(hist, sid):
    """'on N times since 1975: the target fell in H; usual rate U; false alarms F' from history.json (both halves of
    the deciding version added; U weighted by eligible months)."""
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
        n, "fell", h, "n/a" if u is None else "%.0f%%" % (100 * u), n - h)


def collect(led, log=print, close=(), near=()):
    """Facts for the read's pack from the files the run holds. close / near: from situations_ledger.close_and_near on
    the weekly board's full-grid scores (when the raw store is given)."""
    draft = json.load(open(DRAFT))
    hist = json.load(open(HISTORY)) if os.path.exists(HISTORY) else {}
    names = {s["id"]: s for s in draft["situations"]}
    rows = led.rows("situations_ledger.csv")
    weeks = sorted({r["week"] for r in rows})
    f = {"situations": [], "scoreboard": [], "changed": [], "changes_pending": list(near)}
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
            f["situations"].append({"id": s["id"], "name": s["name"], "kind": s["kind"], "state": state,
                                    "quotes": qs, "record": record_line(hist, s["id"]), "behaving": r.get("behaving")})
        if len(weeks) > 1:
            prev = {(r["situation"], r["version"]): r["state"] for r in rows if r["week"] == weeks[-2]}
            for r in rows:
                if r["week"] == weeks[-1] and prev.get((r["situation"], r["version"])) not in (None, r["state"]):
                    f["changed"].append("%s (%s version) went from %s to %s" % (
                        r["situation"], r["version"], prev[(r["situation"], r["version"])], r["state"]))
    vrows = []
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
    cyc = [r for r in led.rows("forecasts_cycles.csv") if r["status"] in ("logged", "late")]
    if cyc:
        c = cyc[-1]["cycle"]
        sc = [r for r in led.rows("scenarios_ledger.csv") if r["cycle"] == c]
        f["scenarios"] = [{"name": r["name"], "p": float(r["p"])} for r in sc]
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
    f["scoreboard"].append({"what": "views", "line": "no live call has come due yet", "behind": False})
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
    pk = RD.build_pack(collect(led, log, close, near))
    res = RD.run(pk)
    led.write_once("reads/%s.md" % ym, res["text_shown"])
    led.write_once("reads/%s.json" % ym, json.dumps({"pack": RD.pack_json(pk), "source": res["source"],
                                                    "record": res["record"], "writer_text": res.get("writer_text"),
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
    out = {"version": CODE_VERSION, "lines": SC.PAGE_LINES, "standing": SC.STANDING, "cycles": [], "answers": [],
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
    ap.add_argument("step", choices=("check", "fetch", "resolve", "cycle", "situations", "read", "report", "site",
                                     "probe"))
    for k in ("monitor", "forecast", "raw", "ledger", "sit", "out", "now", "push", "board_now", "board_history"):
        ap.add_argument("--" + k.replace("_", "-"), dest=k)
    ap.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID", "local"))
    ap.add_argument("--attempt", default=os.environ.get("GITHUB_RUN_ATTEMPT", "1"))
    ap.add_argument("--monitor-commit", default="")
    ap.add_argument("--forecast-commit", default="")
    ap.add_argument("--dry", action="store_true")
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
    led = LG.Ledger(a.ledger)
    led.check()                                                # LEDGER CHANGED stops every step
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
        return 0
    return {"cycle": step_cycle, "situations": step_situations, "read": step_read, "report": step_report,
            "site": step_site, "probe": step_probe}[a.step](a, led, log)


if __name__ == "__main__":
    sys.exit(main())
