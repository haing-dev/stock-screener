"""Command line of the judgment round (judge-1.0.1). Every printed line holds counts, hashes, times or fixed texts.

  python -m desks.judge_cli packs --scan YYYY-MM-DD        build the round's packs once and keep them in the store
  python -m desks.judge_cli rehearsal                      the technical rehearsal of 22.21 (stand 2026-06-30)
  python -m desks.judge_cli round --scan YYYY-MM-DD        a round (22.11 to 22.19); goes on where it stopped
  python -m desks.judge_cli status --scan YYYY-MM-DD       counts of a round, drift line, decoy readings
  python -m desks.judge_cli t008                           the calls of T008 (23.3, 23.4)
  python -m desks.judge_cli score-t008 [--ledger DIR]      the T008 report (refused before 23.4 allows it)

Common options: --store DIR (a checkout of branch desk-judge-store; default $DESK_JUDGE_STORE), --cache DIR (the SEC
cache folder; default cache/desk_judge), --budget MINUTES, --out FILE (the counts-only status, also printed).
The site password comes from $DESK_SITE_PASSWORD; without it nothing is read or written."""
import argparse
import os
import sys
from datetime import date, timedelta

from . import judge as J
from . import judge_score as JS
from . import packs as PK

ROOT = J.ROOT


def _sf(cache, min_fetched):
    from .secfacts import SecFacts
    return SecFacts(cache, min_fetched=min_fetched)


def _day_after(scan):
    return (date.fromisoformat(scan) + timedelta(days=1)).isoformat()


def _emit(lines, out):
    txt = "\n".join(lines) + "\n"
    sys.stdout.write(txt)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as f:
            f.write(txt)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="desks.judge_cli")
    ap.add_argument("cmd", choices=["packs", "rehearsal", "round", "status", "t008", "score-t008", "close"])
    ap.add_argument("--scan")
    ap.add_argument("--store")
    ap.add_argument("--cache", default=os.path.join(ROOT, "cache", "desk_judge"))
    ap.add_argument("--budget", type=float)
    ap.add_argument("--out")
    ap.add_argument("--ledger")
    ap.add_argument("--returns")
    ap.add_argument("--pilot", default=os.path.join(ROOT, "docs", "research", "equity", "newsys", "pilot", "set.json"))
    ap.add_argument("--repeat")
    a = ap.parse_args(argv)
    store = J.open_store(a.store)
    guard = J.Guard(budget_min=a.budget)
    today = J.utc_now().date().isoformat()            # the clock (UTC); the caller cannot name the day (check S3a)
    head = ["version %s; pack builder sha256 %s; tool %s" % (J.VERSION, PK.code_sha()[:16], J.ai.cli_version())]

    if a.cmd == "packs":
        if not a.scan or not J.is_month_end(a.scan):
            raise SystemExit("--scan must be a month-end scan day of the panel (24.1)")
        rows = J.desk_rows(a.scan)
        pk = J.round_packs(store, J.DESK, "round", a.scan, rows, _sf(a.cache, _day_after(a.scan)))
        n_full = sum(1 for p in pk["packs"].values() if p["sha"]["full"])
        reasons = {}
        for p in pk["packs"].values():
            r = p["info"].get("reason")
            if r:
                reasons[r] = reasons.get(r, 0) + 1
        asked = sum(1 for p in pk["packs"].values() if p["info"]["accel"])
        _emit(head + ["packs of %s: desk %d, full %d, name only %d (%s); sales chance asked %d, margin chance asked %d" % (
            a.scan, len(pk["packs"]), n_full, len(pk["packs"]) - n_full,
            ", ".join("%s %d" % kv for kv in sorted(reasons.items())) or "none", asked,
            sum(1 for p in pk["packs"].values() if p["info"]["margin"]))], a.out)
    elif a.cmd == "rehearsal":
        st = J.run_rehearsal(store, _sf(a.cache, _day_after(J.REHEARSAL_STAND)), guard=guard)
        _emit(head + J.rehearsal_lines(st), a.out)
        if st.get("stopped"):
            sys.exit(2)
    elif a.cmd == "round":
        if not a.scan:
            raise SystemExit("--scan is needed")
        st = J.run_round(store, a.scan, _sf(a.cache, _day_after(a.scan)), guard=guard)
        _emit(head + J.status_lines(st), a.out)
        if st.get("stopped"):
            sys.exit(2)
    elif a.cmd == "status":
        st = J.round_status(store, J.DESK, a.scan, J.utc_now())
        st["readings"] = J.decoy_readings(store, J.DESK, "round")
        _emit(head + J.status_lines(st), a.out)
    elif a.cmd == "close":
        t = J.close_round(store, a.scan)
        _emit(head + ["round %s closed at %s" % (a.scan, J.iso(t))], a.out)
    elif a.cmd == "t008":
        lines = head + ["scoring code sha256 %s (desks/judge_score.py, committed before the calls)" % JS.code_sha()]
        st = J.run_t008_calls(store, _sf(a.cache, _day_after(J.T008_STAND)), guard=guard)
        lines += J.status_lines({"scan": st["scan"], "packs": st["packs"], "seats": st["seats"], "guard": st["guard"],
                                 "stopped": st["stopped"]}, title="T008 calls")
        lines.append("sealed set of T008: %d files, sha256 %s" % (st["sealed_files"], st["sealed_sha"]))
        _emit(lines, a.out)
        if st.get("stopped"):
            sys.exit(2)
    elif a.cmd == "score-t008":
        from triage import paths as TP
        rf = a.returns or TP.RETURNS
        rows = J.desk_rows(J.T008_STAND)
        lines = JS.t008_report(store, _sf(a.cache, today), rows, rf, today, ledger=a.ledger,
                               pilot_ciks=JS.pilot_ciks(a.pilot, rows), repeat=a.repeat)
        _emit(head + lines, a.out)


if __name__ == "__main__":
    main()
