"""View-system runner (MONITOR_PROTOCOL.md part 3, 3.11).

    python3 -m macro.views.runner --step census --out DIR [--work DIR] [--truncation]
        stances, sub-rule states, dials, E1 and the regime census (no outcome) -> DIR/CENSUS.md, DIR/census.csv
    python3 -m macro.views.runner --step site [--site-dir macro/site_data/views] [--replay PATH]
        the dashboard JSON with stances, sub-rule states, dials, E1 and census facts; once the logged replay exists
        (docs/research/monitor/views_2026-12/replay.json, T08) its scores, labels, forecast table and paper record are
        COPIED in (macro/views/site.py; nothing is re-scored), with B1 / B2 / E2 stances, plain words, readings, dark
        sources and the time machine's later returns (3.11 step 5)
    python3 -m macro.views.runner --step replay [--out docs/research/monitor/views_2026-12] --i-am-the-logged-run T08
        THE ONE REPLAY RUN (3.11 step 4): B1, B2, E2, scores, Romano-Wolf families, clean months, placebo, forecast
        table, paper portfolio. Refuses without the flag. Log it in docs/research/monitor/TRIAL_LOG.md (T08) first.
        Pre-flight (CHECK_VIEWS_CODE C2): refuses if <out>/replay.json exists or macro/views / tests/views_smoke.py
        have uncommitted changes; records HEAD; fresh pinned inputs in a new temp directory; truncation test first.
    python3 -m macro.views.runner --step ledger --ledger PATH --appended YYYY-MM-DD [--month YYYY-MM]
        appends the latest month's stances (every view, E1, E2, B1 and B2 at 6 and 12 months) to the append-only ledger
        (3.9); refuses on a hash that is not pinned.
    python3 -m macro.views.runner --step live --raw DIR --sit DIR --ledger PATH --appended YYYY-MM-DD [--site-dir D]
        the weekly live step (macro/views/live.py): on the WEEKLY board, raw store and rebuilt menu; appends the board's
        last month-end once it is later than the ledger's last month and writes views_live.json.

Every step first checks every pinned hash of 3.12 item 12 and stops if any differs; then it assembles the pinned raw
store (git archive of macro-data 264d0a2 and monitor-data d28d93a) and the situations inputs (8a941ade) into --work."""
import argparse
import csv
import json
import os
import sys
import tempfile
import time

import numpy as np
import pandas as pd

from . import VERSION, census as CE, inputs as IN, registry as VR, series as SE, stance as ST

MONITOR_CUTS = ("1979-06-30", "1987-09-30", "1994-12-31", "2000-02-29", "2007-06-30", "2012-08-31", "2019-12-31",
                "2024-03-31")             # the monitor's eight truncation dates (tests/monitor_smoke.py, part 1)


def default_work():
    return os.path.join(tempfile.gettempdir(), "views_inputs_%s_%s_%s" % (
        VR.PINS["macro_data"][:7], VR.PINS["monitor_data"][:7], VR.PINS["situations_inputs"][:7]))


class Build:
    """Everything a step needs: pins, readings, series, stances, dials, E1 (stances only; no outcome)."""

    def __init__(self, repo=IN.REPO, work=None, cut=None, pre1975="grid", grid_frame=None, pins=None, paths=None,
                 log=print):
        self.pins = pins or IN.check_pins(repo, log=log)
        self.raw, self.sit = paths or IN.assemble(work or default_work(), repo, log=log)
        self.fg = grid_frame if grid_frame is not None else IN.full_grid(self.raw, cut=cut)
        self.R = IN.readings(self.raw, self.pins["board_history"]["path"], self.pins["states_deciding"]["path"], cut=cut,
                             pre1975=pre1975, grid_frame=self.fg, log=log)
        self.series = SE.Series(self.sit, self.raw, cut=cut)
        self.months, self.res, self.dials = ST.all_views(self.R, self.series.returns)
        self.e1 = {L: ST.combine_equal(self.res, L) for L in ("A", "B")}


def compare(a, b, before):
    """Number of differing cells between two Builds in months < `before` (dials, sub-rule states, stances, E1)."""
    m = [p for p in a.months if p < before and p in set(b.months)]
    ia = {p: k for k, p in enumerate(a.months)}
    ib = {p: k for k, p in enumerate(b.months)}
    bad = {}
    for k in a.dials:
        d = sum(1 for p in m if a.dials[k][ia[p]] != b.dials[k][ib[p]])
        if d:
            bad["dial " + k] = d
    for v in VR.VIEW_IDS:
        for sid, pa in a.res[v]["subrules"].items():
            pb = b.res[v]["subrules"][sid]
            d = sum(1 for p in m if pa[ia[p]] != pb[ib[p]])
            if d:
                bad["subrule " + sid] = d
        for L in a.res[v]["levels"]:
            xa, xb = a.res[v]["levels"][L], b.res[v]["levels"][L]
            d = sum(1 for p in m if (xa["has"][ia[p]] != xb["has"][ib[p]]) or
                    (xa["stance"][ia[p]] != xb["stance"][ib[p]]).any())
            if d:
                bad["stance %s %s" % (v, L)] = d
    for L in ("A", "B"):
        xa, xb = a.e1[L], b.e1[L]
        d = sum(1 for p in m if (xa["has"][ia[p]] != xb["has"][ib[p]]) or (xa["stance"][ia[p]] != xb["stance"][ib[p]]).any())
        if d:
            bad["E1 " + L] = d
    return len(m), bad


def _cut_build(args):
    repo, work, c = args
    b = Build(repo, work, cut=c, log=lambda *a: None)
    return c, b


def truncation(full, repo=IN.REPO, work=None, cuts=MONITOR_CUTS, log=print, workers=2):
    """Board history, raw store (board full grid, FF, daily yields) and series cut at each date: every earlier dial,
    sub-rule state, stance of every view and of E1 must be unchanged in every month up to AND INCLUDING the cut month
    (the cut dates are month-ends; CHECK_VIEWS_CODE C1: a one-month look-ahead changes the cut month). -> (all_ok,
    lines)."""
    work = work or default_work()
    lines, ok = [], True
    builds = {}
    if workers > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(workers) as ex:
            for c, b in ex.map(_cut_build, [(repo, work, c) for c in cuts]):
                builds[c] = b
    else:
        for c in cuts:
            builds[c] = _cut_build((repo, work, c))[1]
    for c in cuts:
        b = builds[c]
        n, bad = compare(full, b, pd.Period(c, "M") + 1)
        lines.append("cut %s: %s (%d months compared, up to and including the cut month %s)" % (
            c, "PASS" if not bad else "FAIL %s" % bad, n, pd.Period(c, "M")))
        ok &= not bad
    for ln in lines:
        log(ln)
    return ok, lines


def alt_first(full, log=print):
    """Main reading vs 'no board reading before 1975-01' (for the checker): first month with a stance and months of
    1975-1976 that differ."""
    alt = Build(paths=(full.raw, full.sit), pins=full.pins, grid_frame=full.fg, pre1975="none", log=lambda *a: None)
    out = {}
    w = [k for k, p in enumerate(full.months) if p <= pd.Period("1976-12", "M")]
    for v in VR.VIEW_IDS:
        for L in full.res[v]["levels"]:
            a, b = full.res[v]["levels"][L], alt.res[v]["levels"][L]
            fa = str(full.months[a["has"].argmax()]) if a["has"].any() else "never"
            fb = str(alt.months[b["has"].argmax()]) if b["has"].any() else "never"
            nd = sum(1 for k in w if a["has"][k] != b["has"][k] or (a["stance"][k] != b["stance"][k]).any())
            out[(v, L)] = (fa, fb, nd)
    return out


# ================================================================== steps
def step_census(b, out, log=print):
    alt = alt_first(b, log=log)
    md, rows, e2 = CE.build(b.months, b.res, b.dials, b.e1, b.series, b.R.meta, alt_first=alt)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "CENSUS.md"), "w") as f:
        f.write(md)
    with open(os.path.join(out, "census.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["view", "level", "subrule", "decade", "metric", "value"], lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    log("census written to %s (%d csv rows)" % (out, len(rows)))
    return md, rows, e2


def _stance_list(x):
    return [None if not h else [int(v) for v in s] for h, s in zip(x["has"], x["stance"])]


def step_site(b, site_dir, e2=None, scores=None, log=print, replay=None):
    """Dashboard JSON: per view its source, date, levels, sub-rules (text, branch tilts), sub-rule states and stance for
    every month from 1975-01; dials; E1; census facts. 'scores' and 'labels' are placeholders (null) that only the logged
    replay fills."""
    months = [str(p) for p in b.months]
    views = []
    for v in VR.VIEWS:
        r = b.res[v["id"]]
        views.append({
            "id": v["id"], "name": v["name"], "source": v["source"], "date": v["date"], "levels": v["levels"],
            "note": v.get("note"),
            "subrules": [{"id": s["id"], "text": s["text"], "kind": s["kind"], "tail": s.get("tail", 0),
                          "branches": {k: {"rule": x["frag"], "tilts": x["tilts"]} for k, x in s["branches"].items()}
                          if s["kind"] != "v08b" else {"ranked": {"rule": s["text"], "tilts": {}}}}
                         for s in v["subrules"]],
            "state": {sid: path for sid, path in r["subrules"].items()},
            "stance": {L: _stance_list(x) for L, x in r["levels"].items()},
            "first_stance": {L: (str(b.months[x["has"].argmax()]) if x["has"].any() else None)
                             for L, x in r["levels"].items()},
            "score": (scores or {}).get(v["id"]), "label": None, "clean_label": None})
    e1 = {L: {"stance": _stance_list(b.e1[L]), "n_views": [int(x) for x in b.e1[L]["n_views"]],
              "m": [None if not h else [round(float(z), 4) for z in mm] for h, mm in zip(b.e1[L]["has"], b.e1[L]["m"])]}
          for L in ("A", "B")}
    js = {"version": VERSION, "built": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
          "board_sha256": b.pins["board_history"]["sha256"], "board_version": b.R.meta.get("board_version"),
          "pins": {k: (v["sha256"] if isinstance(v, dict) else v) for k, v in b.pins.items()},
          "mode": "stances" if scores is None else "stances+scores",
          "note": "Stances as the board knew them at each month-end (MONITOR_PROTOCOL.md part 3). Scores are filled only by "
                  "the one logged replay (T08); until then they are null. Views are listed in registry order.",
          "hindsight": VR.HINDSIGHT, "replay_note": VR.REPLAY_NOTE,
          "months": months, "items": VR.LEVELS,
          "dials": {k: b.dials[k] for k in ("growth_level", "growth_dir", "infl_dir")},
          "views": views, "E1": e1, "E2": None, "B1": None, "B2": None,
          "census": {"e2_first_month_can_differ": {L: (e2 or {}).get(L, {}).get("first_month_e2_can_differ")
                                                   for L in ("A", "B")},
                     "series": b.series.availability()},
          "context_not_scored": ["Card 4 (Karsan: windows of days to two months)",
                                 "Macro Compass (tuned on the whole history)"]}
    if replay and os.path.exists(replay):
        from . import site as SI
        SI.enrich(js, b, replay, log=log)
    os.makedirs(site_dir, exist_ok=True)
    p = os.path.join(site_dir, "views.json")
    with open(p, "w") as f:
        json.dump(js, f, separators=(",", ":"))
    log("site JSON written: %s (%d bytes, mode %s)" % (p, os.path.getsize(p), js["mode"]))
    return p


REPLAY_OUT = os.path.join(IN.REPO, "docs", "research", "monitor", "views_2026-12")     # 3.11 step 4 (S2)
GUARDED = ("macro/views", "tests/views_smoke.py")


def git_state(repo):
    """-> (HEAD commit, lines of `git status --porcelain -- macro/views tests/views_smoke.py`)."""
    import subprocess
    h = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True)
    st = subprocess.run(["git", "-C", repo, "status", "--porcelain", "--"] + list(GUARDED), capture_output=True,
                        text=True)
    if h.returncode != 0 or st.returncode != 0:
        raise SystemExit("git state could not be read in %s: %s" % (repo, (h.stderr + st.stderr)[-200:]))
    return h.stdout.strip(), [x for x in st.stdout.splitlines() if x.strip()]


def replay_preflight(repo, out, log=print, build=None, trunc=None):
    """CHECK_VIEWS_CODE C2, before the one logged replay: (d) refuse if <out>/replay.json exists; (c) record HEAD and
    require a clean `git status --porcelain -- macro/views tests/views_smoke.py`; (a) assemble the pinned raw store and
    situations inputs into a NEW empty directory (never a reused stamped work folder); (b) run the truncation test
    (cut month gated, C1) and stop on FAIL, writing its lines into replay.json. -> (Build, preflight dict)."""
    target = os.path.join(out, "replay.json")
    if os.path.exists(target):
        raise SystemExit("REFUSED: %s exists: the replay runs once; it is never overwritten" % target)
    head, dirty = git_state(repo)
    if dirty:
        raise SystemExit("REFUSED: uncommitted changes in %s: %s" % (" ".join(GUARDED), "; ".join(dirty[:5])))
    work = tempfile.mkdtemp(prefix="views_replay_inputs_")
    log("replay pre-flight: HEAD %s, clean %s, fresh inputs in %s" % (head, " ".join(GUARDED), work))
    b = (build or Build)(repo, work, log=log)
    ok, lines = (trunc or truncation)(b, repo, work, log=log)
    pre = {"head": head, "git_status_clean": True, "guarded_paths": list(GUARDED), "fresh_inputs": True,
           "truncation": lines, "truncation_result": "PASS" if ok else "FAIL"}
    if not ok:
        os.makedirs(out, exist_ok=True)
        with open(target, "w") as f:
            json.dump({"version": VERSION, "stopped": "truncation test FAIL: no outcome computed", "preflight": pre},
                      f, indent=1)
        raise SystemExit("STOPPED: truncation test FAIL before the replay (lines written to %s)" % target)
    return b, pre


def step_replay(b, out, flag, log=print, draws=VR.DRAWS, placebo_n=VR.PLACEBO_N, preflight=None):
    """3.11 step 4: the ONE logged replay. Refuses unless flag == 'T08' and while <out>/replay.json exists."""
    if flag != "T08":
        raise SystemExit("replay computes outcomes: it runs only as the logged run T08 "
                         "(--i-am-the-logged-run T08, after the independent check of code and census)")
    if os.path.exists(os.path.join(out, "replay.json")):
        raise SystemExit("REFUSED: %s exists: the replay runs once" % os.path.join(out, "replay.json"))
    from . import score as SC, paper as PA, forecast as FC
    rets = b.series.returns
    axis = SC.axis_months(rets)
    groups = b.R.G
    results = {"version": VERSION, "pins": {k: (v["sha256"] if isinstance(v, dict) else v) for k, v in b.pins.items()},
               "notes": [VR.REPLAY_NOTE, VR.HINDSIGHT], "preflight": preflight, "levels": {}}
    for L in ("A", "B"):
        members, kinds = {}, {}
        for v in VR.VIEW_IDS:
            if L in b.res[v]["levels"]:
                f = ST.stance_frame(b.res[v]["levels"][L], b.months, L)
                members[v] = {6: f, 12: f}
                kinds[v] = "view"
        e1f = ST.stance_frame(b.e1[L], b.months, L)
        members["E1"], kinds["E1"] = {6: e1f, 12: e1f}, "E1"
        # E2: as-of weights
        U = {h: SC.outcome(rets, L, h)[0].reindex(b.months).values for h in VR.HORIZONS}
        w = {v: SC.asof_scores(U[6], U[12], members[v][6].values, b.months) for v in members if kinds[v] == "view"}
        has = {v: b.res[v]["levels"][L]["has"] for v in w}
        stc = {v: b.res[v]["levels"][L]["stance"] for v in w}
        e2s, e2m = SC.combine_weighted(stc, has, w, b.e1[L]["stance"])
        e2f = pd.DataFrame(np.where(b.e1[L]["has"][:, None], e2s, np.nan).astype(float), index=b.months,
                           columns=VR.LEVELS[L])
        members["E2"], kinds["E2"] = {6: e2f, 12: e2f}, "E2"
        members["B1"] = {h: SC.b1_stance(rets, L, h, b.months) for h in VR.HORIZONS}
        kinds["B1"] = "B1"
        members["B2"] = {h: SC.b2_stance(rets, groups, L, h, b.months) for h in VR.HORIZONS}
        kinds["B2"] = "B2"
        dated = {v: d for v, d in VR.DATED.items() if v in members}
        faber = ("V08a", VR.BY_ID["V08a"]["faber_items"]) if L == "A" else None
        results["levels"][L] = SC.replay_level(L, rets, members, dated, kinds, faber=faber, log=log, draws=draws,
                                               placebo_n=placebo_n)
        results["levels"][L]["forecast_now"] = FC.table(e1f, rets, L, b.months[-1])
    rf = rets["CASH"]
    m = pd.DataFrame(b.e1["A"]["m"], index=b.months, columns=VR.LEVEL_A)
    fd = pd.read_csv(os.path.join(b.sit, "menu_first.csv"))
    fd.index = pd.PeriodIndex(fd.pop("month").astype(str), freq="M")
    pv, pb = PA.run(m, rets, first_day=fd.reindex(rets.index))
    results["paper"] = PA.report(pv, pb, rf, {"first": ("1975-02", VR.FIRST_HALF_END), "second": (VR.SECOND_START,
                                                                                                    str(rets.index[-1]))})
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "replay.json"), "w") as f:
        json.dump(results, f, default=lambda x: x.item() if hasattr(x, "item") else str(x), indent=1)
    log("replay written: %s" % os.path.join(out, "replay.json"))
    return results


def step_ledger(b, path, appended, month=None, allowed=None, log=print):
    from . import ledger as LG, live as LV, site as SI
    month = month or str(b.months[-1])
    rows = LV.ledger_rows(b, month, SI.extra_stances(b, log=log))
    allowed = allowed or [VR.PINS["board_history"][1]]
    n = LG.append(path, month, rows, b.pins["board_history"]["sha256"], allowed, appended, VERSION)
    log("ledger: %d rows appended for %s" % (n, month))
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", required=True, choices=("census", "replay", "site", "ledger", "live"))
    ap.add_argument("--replay", default=os.path.join(REPLAY_OUT, "replay.json"))
    ap.add_argument("--raw")
    ap.add_argument("--sit")
    ap.add_argument("--out", default=None)
    ap.add_argument("--work", default=None)
    ap.add_argument("--repo", default=IN.REPO)
    ap.add_argument("--site-dir", default=os.path.join(IN.REPO, "macro", "site_data", "views"))
    ap.add_argument("--truncation", action="store_true")
    ap.add_argument("--i-am-the-logged-run", dest="logged", default=None)
    ap.add_argument("--ledger")
    ap.add_argument("--appended")
    ap.add_argument("--month")
    a = ap.parse_args(argv)
    if a.step == "replay" and a.logged != "T08":
        raise SystemExit("replay computes outcomes: it runs only as the logged run T08 (--i-am-the-logged-run T08)")
    if a.step == "live":
        from . import live as LV
        if not (a.raw and a.sit and a.ledger and a.appended):
            raise SystemExit("--raw DIR --sit DIR --ledger PATH --appended YYYY-MM-DD needed")
        r = LV.run(a.repo, a.raw, a.sit, a.ledger, a.appended, a.site_dir, a.work or tempfile.mkdtemp(prefix="views_live_"))
        if r.get("refused"):                      # a wait (3.13 (h)) exits 0; only a refusal exits 3
            sys.exit(3)
        return
    if a.step == "replay":
        out = a.out or REPLAY_OUT
        b, pre = replay_preflight(a.repo, out)
    else:
        b = Build(a.repo, a.work)
    if a.step == "census":
        if not a.out:
            raise SystemExit("--out DIR needed")
        _, _, e2 = step_census(b, a.out)
        if a.truncation:
            ok, lines = truncation(b, a.repo, a.work)
            with open(os.path.join(a.out, "truncation_real.txt"), "w") as f:
                f.write("\n".join(lines) + "\nTRUNCATION %s\n" % ("PASS" if ok else "FAIL"))
            if not ok:
                sys.exit(1)
    elif a.step == "site":
        _, _, e2 = CE.build(b.months, b.res, b.dials, b.e1, b.series, b.R.meta)
        step_site(b, a.site_dir, e2=e2, replay=a.replay)
    elif a.step == "replay":
        step_replay(b, out, a.logged, preflight=pre)
    elif a.step == "ledger":
        if not a.ledger or not a.appended:
            raise SystemExit("--ledger PATH and --appended YYYY-MM-DD needed")
        step_ledger(b, a.ledger, a.appended, a.month)


if __name__ == "__main__":
    main()
