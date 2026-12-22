"""The cycle step (4.3-4.7, 4.9, 4.12) and the resolve step (4.6). A cycle: origin, truncated store, frozen values,
baselines, sheet, six analysts x three runs, logged means, scenario run, ledger rows, pack. Everything is written into
a ledger folder (a checkout of monitor-record, or of forecast-dry in dry mode); git pushing is done by gitops.py."""
import datetime as dt
import json
import os
import re

import numpy as np

from . import CODE_VERSION, ai as AI, baselines as BL, cal as C, events as E, prompts as P, resolve as RS
from . import scenario as SC, sheet as SH
from .data import Data, MONTHLY_LAG, series_map
from .ledger import Ledger

CLIP = (0.02, 0.98)
DARK_DAYS = 30
VOID_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "void.json")
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
DATE_RE = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b|\b(\d{1,2}) (January|February|March|April|May|June|July|August|"
                     r"September|October|November|December) (20\d\d)\b|\b(January|February|March|April|May|June|July|"
                     r"August|September|October|November|December) (\d{1,2}),? (20\d\d)\b")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"]


def clip(p):
    return None if p is None else min(CLIP[1], max(CLIP[0], float(p)))


def config():
    return json.load(open(CONFIG_PATH))


def voided():
    return set(json.load(open(VOID_PATH)).get("void", [])) if os.path.exists(VOID_PATH) else set()


def dates_after(text, o):
    """Count of dates after o written in 'answers' entries (4.5 item 7; printed, never deciding)."""
    n = 0
    for m in DATE_RE.finditer(text or ""):
        try:
            if m.group(1):
                d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            elif m.group(4):
                d = dt.date(int(m.group(6)), MONTHS.index(m.group(5)) + 1, int(m.group(4)))
            else:
                d = dt.date(int(m.group(9)), MONTHS.index(m.group(7)) + 1, int(m.group(8)))
        except ValueError:
            continue
        n += d > o
    return n


# ------------------------------------------------------------------ frozen values <-> JSON
def frozen_json(F):
    out = {}
    for k, v in F.items():
        if k in ("I",):
            continue
        if k == "asked":
            out[k] = {h: bool(a[0]) for h, a in v.items()}
        elif isinstance(v, np.ndarray):
            x = v[0]
            out[k] = None if (isinstance(x, float) and np.isnan(x)) else (int(x) if v.dtype.kind in "iu" else float(x))
        elif isinstance(v, list):
            out[k] = v[0]
    return out


def frozen_from_json(j):
    F = {"asked": {h: np.array([a]) for h, a in j["asked"].items()}}
    for k, v in j.items():
        if k in ("asked", "rates", "dark", "no_reading"):
            continue
        if k in ("top", "bottom"):
            F[k] = [v]
        elif isinstance(v, int) and not isinstance(v, bool):
            F[k] = np.array([v], dtype=np.int64)
        else:
            F[k] = np.array([np.nan if v is None else v], dtype=float)
    return F


def dark(ctx_o, ev, F, o):
    """'source stopped since <date>' (4.15): a daily or weekly series the event reads with no observation in the last
    30 days before o; a monthly series whose counting month is more than 3 months old."""
    for nm in RS.series_read(ev, F, 0):
        f = ctx_o.data.freq(nm)
        if f == "monthly":
            mv = ctx_o.mo(nm)
            if not mv or (o.year * 12 + o.month - 1) - max(mv) > 3:
                return "source %s stopped" % nm
            continue
        last = ctx_o.data.last_date(nm)
        if last is None or (o - last).days > DARK_DAYS:
            return "source %s stopped since %s" % (nm, last)
    return None


# ------------------------------------------------------------------ preparing a cycle (no AI)
def prepare(monitor_dir, forecast_dir, o, header, board_fn=None, log=print):
    """-> dict(sheet, sheet_md, fp, frozen, rates, past, events, sha, dark). board_fn(o) -> board block or None."""
    events_all, sha = E.load()
    events = E.effective(events_all)                 # 4.20 item 5: void events and refused series never enter a cycle
    sm = series_map(events)
    ctx = RS.Ctx(Data(monitor_dir, forecast_dir, sm, cut=o))
    if not ctx.n or ctx.days[-1] != o:
        raise ValueError("origin %s is not the last NYSE day of the truncated store" % o)
    frozen, rates, past, darkr, nor = {}, {}, {}, {}, {}
    i0 = ctx.n - 1
    for ev in events["events"]:
        F = RS.freeze(ctx, ev, np.array([i0]))
        if np.isnan(F["trend_sign"][0]):             # 4.20 item 1: no reading at o; frozen.json records why
            nor[ev["id"]] = RS.no_reading_why(ctx, ev, F, i0)
        why = dark(ctx, ev, F, o)
        if why:
            darkr[ev["id"]] = why
            for hl in F["asked"]:
                F["asked"][hl] = np.array([False])
        frozen[ev["id"]] = F
        past[ev["id"]] = BL.past(ctx, ev)
        rates[ev["id"]] = BL.rates(ctx, ev, F["trend_sign"][0], past[ev["id"]])
    board = board_fn(o) if board_fn else None
    sheet = SH.build(ctx, events, sha, rates, frozen, board, header)
    md = SH.to_md(sheet)
    return {"sheet": sheet, "sheet_md": md, "fp": SH.fingerprint(sheet), "frozen": frozen, "rates": rates,
            "past": past, "events": events, "sha": sha, "dark": darkr, "no_reading": nor, "ctx": ctx}


# ------------------------------------------------------------------ analysts
def logged_rows(analyst, runs, items, rates, cyc, o, late, fp, sha, prompt_sha, card_sha, model):
    """Ledger rows of one analyst (4.5 items 6-8, 4.12)."""
    best = {}
    for r in runs:                                  # per run number: the original if valid, else its re-run if valid
        if r["valid"] and (r["k"] not in best):
            best[r["k"]] = r
    valid = [best[k] for k in sorted(best)][:3]
    missing = len(valid) < 2
    rows, repl_total = [], 0
    for eid, hl in items:
        rt = rates[eid][hl]
        u = clip(rt["usual_rate"])
        ps, nrep = [None, None, None], 0
        for r in valid:
            v = r["answers"].get((eid, hl))
            if v is None:
                nrep += 1
                v = u
            ps[r["k"] - 1] = clip(v)
        repl_total += nrep
        got = [x for x in ps if x is not None]
        p = None if missing or not got else float(np.mean(got))
        status = "missing" if missing else ("no baseline" if rt["no_baseline"] else "logged")
        rows.append({"cycle": cyc, "origin": o.isoformat(), "analyst": analyst, "event_id": eid, "horizon": hl,
                     "end_rule": END_RULE.get(hl, "o+%d" % E.H_DAYS.get(hl, 0)), "p_run1": ps[0], "p_run2": ps[1],
                     "p_run3": ps[2], "n_valid_runs": len(valid), "n_replaced": nrep, "p": p,
                     "usual_rate": rt["usual_rate"], "usual_n": rt["usual_n"], "trend_sign": rt["trend_sign"],
                     "trend_rate": rt["trend_rate"], "trend_n": rt["trend_n"], "trend_note": rt.get("trend_note", ""),
                     "status": status, "late": late,
                     "sheet_sha256": fp, "events_sha256": sha, "prompt_sha256": prompt_sha, "card_sha256": card_sha,
                     "model_id": model})
    return rows, repl_total


END_RULE = {"to X": "X", "X to X+5": "X+5", "to J": "J", "J to XM+1": "XM+1", "month M+3": "release of month M+3"}


def run_analysts(prep, guard, log=print):
    """-> dict(analyst -> dict(runs, items, free, pack, prompt_sha, card_sha)). ToolsPresent / ModelChanged propagate."""
    out = {}
    rerun_budget = [6]                               # 4.14: at most 6 re-runs per cycle
    for a in E.ANALYSTS:
        pack, card_sha, items, free = P.build(a, prep["events"], prep["sheet"], prep["sheet_md"])
        try:
            runs = AI.run_analyst(pack, items, guard, rerun_budget=rerun_budget)
        except AI.CapReached as e:
            log("%s: %s" % (a, e))
            runs = []
        out[a] = {"runs": runs, "items": items, "free": free, "pack": pack, "prompt_sha": P.sha(pack),
                  "card_sha": card_sha}
        log("%s: %d items, %d runs, %d valid" % (a, len(items), len(runs), sum(r["valid"] for r in runs)))
    return out


def run_scenario(prep, logged, guard, log=print):
    """One run (+ one re-run). -> (scenarios or None, reason, raw subsets)."""
    sheet = prep["sheet"]
    items52 = {e["id"] for e in sheet["events"] if any(h["h"] == "52" for h in e["horizons"])}
    table = {}
    for r in logged:
        if r["p"] is not None:
            table.setdefault((r["event_id"], r["horizon"]), {})[r["analyst"]] = r["p"]
    pack = P.scenario_pack(sheet, prep["sheet_md"], table)
    raws, reason = [], ""
    for attempt in range(2):
        try:
            raw = AI.run_once(pack, guard)
        except AI.CapReached as e:
            return None, str(e), raws, pack
        raws.append(AI.subset(raw))
        ok, reason, res = AI.check_run(raw)
        if not ok:
            continue
        sc, reason = SC.check(AI.parse_json_reply(res.get("result")), sheet, items52)
        if sc is not None:
            return sc, "", raws, pack
    return None, reason, raws, pack


# ------------------------------------------------------------------ the whole cycle
def write_cycle(led, prep, analysts, scen, cyc, saturday, run, late, model, cli, dry, log=print):
    """Ledger rows + pack files for one logged cycle (one commit is made by the caller)."""
    o = dt.date.fromisoformat(prep["sheet"]["header"]["origin"])
    rows, calls, discards, tin, tout = [], 0, 0, 0, 0
    per = {}
    for a, x in analysts.items():
        r, nrep = logged_rows(a, x["runs"], x["items"], prep["rates"], cyc, o, late, prep["fp"], prep["sha"],
                              x["prompt_sha"], x["card_sha"], model)
        rows.extend(r)
        calls += len(x["runs"])
        discards += sum(not q["valid"] for q in x["runs"])
        tin += sum(q["tokens_in"] for q in x["runs"])
        tout += sum(q["tokens_out"] for q in x["runs"])
        per[a] = {"replaced": nrep, "dates_after_o": sum(dates_after(q["why"], o) for q in x["runs"] if q["valid"]),
                  "free": [q["free"] for q in x["runs"] if q["valid"]]}
    base = "forecast_packs/%s/" % cyc
    led.write_once(base + "sheet.json", SH.canonical(prep["sheet"]))
    led.write_once(base + "sheet.md", prep["sheet_md"])
    led.write_once(base + "events_v1.sha256", prep["sha"] + "\n")
    fz = {eid: dict(SH_frozen(F), rates=prep["rates"][eid], dark=prep["dark"].get(eid),
                    no_reading=prep.get("no_reading", {}).get(eid)) for eid, F in prep["frozen"].items()}
    led.write_once(base + "frozen.json", json.dumps(fz, sort_keys=True, indent=1))
    for a, x in analysts.items():
        led.write_once(base + "prompts/%s.txt" % a, x["pack"])
        for q in x["runs"]:
            nm = "raw/%s_run%d%s.json" % (a, q["k"], "_rerun" if q["rerun"] else "")
            led.write_once(base + nm, json.dumps(dict(q["subset"], valid=q["valid"], reason=q["reason"]), indent=1))
        led.write_once(base + "raw/%s_free.json" % a, json.dumps({"dates_after_o": per[a]["dates_after_o"],
                                                                 "replaced": per[a]["replaced"],
                                                                 "free": per[a]["free"]}, indent=1))
    led.append("forecasts_ledger.csv", rows)
    srows = []
    sc, sreason, sraws, spack = scen if scen else (None, "not run", [], "")
    if spack:
        led.write_once(base + "prompts/scenario.txt", spack)
    for k, q in enumerate(sraws):
        led.write_once(base + "raw/scenario_run%d.json" % (k + 1), json.dumps(q, indent=1))
    calls += len(sraws)
    if sc:
        ev52 = {}
        for eid in {c[0] for s in sc for c in s["components"]}:
            ev52[eid] = prep["rates"][eid]["52"]["usual_rate"]
        ctrl = {r["event_id"]: r["p"] for r in rows if r["analyst"] == "control" and r["horizon"] == "52"}
        for k, s in enumerate(sc, 1):
            comps = [(prep["past"][eid], 1 if oc == "yes" else 0) for eid, oc in s["components"]]
            joint, _n = BL.joint_share(comps)
            up, cp, hj = SC.comparators(s, ev52, ctrl, joint)
            srows.append({"cycle": cyc, "origin": o.isoformat(), "scenario": k, "name": s["name"],
                          "components": ";".join("%s:%s" % c for c in s["components"]), "p": s["p"],
                          "usual_product": up, "hist_joint": hj, "control_product": cp,
                          "priced_ids": ";".join(x["id"] for x in s["priced"]), "status": "logged"})
        led.write_once(base + "scenarios.json", json.dumps(sc, indent=1))
        led.append("scenarios_ledger.csv", srows)
    status = "dry" if dry else ("late" if late else "logged")
    led.append("forecasts_cycles.csv", [{
        "cycle": cyc, "saturday": saturday.isoformat(), "status": status, "reason": "" if sc else "scenario: " + sreason,
        "origin": o.isoformat(), "run_id": run.get("id"), "run_attempt": run.get("attempt"), "started_utc": run.get("start"),
        "pushed_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "late": late,
        "events_sha256": prep["sha"], "sheet_sha256": prep["fp"], "model_id": model, "cli_version": cli,
        "ai_calls": calls, "discards": discards, "tokens_in": tin, "tokens_out": tout}])
    return {"rows": len(rows), "scenarios": len(srows), "calls": calls, "tokens": (tin, tout), "per": per}


def SH_frozen(F):
    return frozen_json(F)


# ------------------------------------------------------------------ resolve step (4.6)
def resolve_due(led, monitor_dir, forecast_dir, run_id, now, commits="", log=print):
    """Append outcomes of answers that have come due (every weekly run). Never recomputes an outcome."""
    events, sha = E.load()
    evs = {e["id"]: e for e in events["events"]}
    void = voided()
    cyc = {r["cycle"]: r for r in led.rows("forecasts_cycles.csv") if r["status"] in ("logged", "late")}
    have = {(r["cycle"], r["event_id"], r["horizon"]) for r in led.rows("forecast_outcomes.csv")}
    todo = sorted({(r["cycle"], r["event_id"], r["horizon"]) for r in led.rows("forecasts_ledger.csv")
                   if r["cycle"] in cyc} - have)
    if not todo:
        return 0
    ctx = RS.Ctx(Data(monitor_dir, forecast_dir, series_map(events)))
    out = []
    fz_cache = {}
    for c, eid, hl in todo:
        ev = evs[eid]
        o = dt.date.fromisoformat(cyc[c]["origin"])
        base = {"cycle": c, "event_id": eid, "horizon": hl, "resolved_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "run_id": run_id, "store_commits": commits}
        if eid in void:
            out.append(dict(base, end_day="", outcome=None, status="void", reason="event void (4.6 item 6)",
                            values_used="{}"))
            continue
        if c not in fz_cache:
            fz_cache[c] = json.load(open(os.path.join(led.root, "forecast_packs", c, "frozen.json")))
        F = frozen_from_json(fz_cache[c][eid])
        i = ctx.pos_of(o)
        if i is None:
            continue
        I = np.array([i])
        e = int(RS.end_days(ctx, ev, hl, I, F)[0])
        if e < 0:
            continue
        end = C.to_date(e)
        if not RS.ready(ctx, ev, hl, 0, F, e):
            if (now.date() - end).days > 56:
                out.append(dict(base, end_day=end.isoformat(), outcome=None, status="not scorable",
                                reason="unresolved 8 weeks after its end day", values_used="{}"))
            continue
        y = RS.outcome(ctx, ev, hl, I, F)[0]
        vals = {}
        for nm in RS.series_read(ev, F, 0):
            if ctx.data.freq(nm) != "monthly":
                vals[nm] = {o.isoformat(): _f(ctx.at(nm, I)[0]), end.isoformat(): _f(ctx.on(nm, np.array([e]))[0])}
        if np.isnan(y):
            out.append(dict(base, end_day=end.isoformat(), outcome=None, status="not scorable",
                            reason="missing value on a needed date", values_used=json.dumps(vals, sort_keys=True)))
        else:
            out.append(dict(base, end_day=end.isoformat(), outcome=int(y), status="resolved", reason="",
                            values_used=json.dumps(vals, sort_keys=True)))
    led.append("forecast_outcomes.csv", out)
    # scenarios resolved with their components
    sres = {(r["cycle"], r["scenario"]) for r in led.rows("scenarios_outcomes.csv")}
    oc = {}
    for r in led.rows("forecast_outcomes.csv"):
        if r["horizon"] == "52":
            oc.setdefault(r["cycle"], {})[r["event_id"]] = (r["status"], r["outcome"] or None)
    srows = []
    for r in led.rows("scenarios_ledger.csv"):
        if (r["cycle"], r["scenario"]) in sres:
            continue
        st, y, why = SC.resolve(SC.parse_components(r["components"]), oc.get(r["cycle"], {}))
        if st != "open":
            srows.append({"cycle": r["cycle"], "scenario": r["scenario"], "resolved_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                          "outcome": y, "status": st, "reason": why})
    led.append("scenarios_outcomes.csv", srows)
    return len(out)


def _f(x):
    return None if x != x else float(x)
