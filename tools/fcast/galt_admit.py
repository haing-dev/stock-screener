"""John Galt admission (docs/research/monitor/MONITOR_PROTOCOL.md part 2, section 2.14): is the pseudonymous X account
(source MT228) counted as an independent investor for situations S15 and S16?

Reads <vault>/pipeline/forecasts/outcomes.csv written by tools/fcast/score.py (SCORING_RULES v1, unchanged) and prints
counts and statistics only (no row, no realised move). Run AFTER a cache refresh and score.py, BEFORE any situation
outcome is computed.

usage: python3 tools/fcast/galt_admit.py <macro-vault worktree> [--write YYYY-MM-DD]
  --write also saves docs/research/monitor/GALT_ADMISSION_<date>.md"""
import collections
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scorecard as SC  # noqa: E402  (boot_ci, bmonth, fnum, fbool: the ledger's registered interval)

WHO = "John Galt"
MIN_ROWS, MIN_MONTHS = 20, 6


def decide(rows):
    """rows = outcomes.csv dicts. -> dict of statistics and the decision ('counted' / 'not counted' + reason)."""
    g = [r for r in rows if r.get("who") == WHO]
    ab = [r for r in g if r.get("pool") in ("A", "B")]
    res = [r for r in ab if r.get("status") == "resolved"]
    based = [r for r in res if SC.fnum(r.get("base_p")) is not None and SC.fbool(r.get("hit")) is not None]
    months = [SC.bmonth(r) for r in based]
    diff = [SC.fbool(r["hit"]) - SC.fnum(r["base_p"]) for r in based]
    n, nm = len(based), len(set(months))
    out = {"ledger_rows": len(g), "pool_ab": len(ab), "resolved_ab": len(res), "n": n, "start_months": nm,
           "open_ab": sum(1 for r in ab if r.get("status") == "open"),
           "status_ab": dict(collections.Counter(r.get("status") for r in ab)),
           "pools_other": {p: dict(collections.Counter(r.get("status") for r in g if r.get("pool") == p))
                           for p in ("C", "D", "E")}}
    if n:
        hit = [SC.fbool(r["hit"]) for r in based]
        out["hit_rate"] = float(np.mean(hit))
        out["hit_ci"] = SC.boot_ci(months, hit)
        out["mean_minus_base"] = float(np.mean(diff))
        lo, hi = SC.boot_ci(months, diff)
        out["base_ci"] = (lo, hi)
        tp = [(m, SC.fbool(r["hit"]) - SC.fbool(r["trend_hit"])) for m, r in zip(months, based)
              if SC.fbool(r.get("trend_hit")) is not None]
        if tp:
            out["mean_minus_trend"] = float(np.mean([x for _, x in tp]))
            out["trend_ci"] = SC.boot_ci([m for m, _ in tp], [x for _, x in tp])
            out["trend_n"] = len(tp)
    if n < MIN_ROWS:
        out["decision"], out["why"] = "not counted", "fewer than %d resolved rows with a base rate (%d)" % (MIN_ROWS, n)
    elif nm < MIN_MONTHS:
        out["decision"], out["why"] = "not counted", "fewer than %d start months (%d)" % (MIN_MONTHS, nm)
    else:
        lo, hi = out["base_ci"]
        if lo != lo:
            out["decision"], out["why"] = "not counted", "no interval (start months span 12 months or fewer)"
        elif lo > 0:
            out["decision"], out["why"] = "counted", "90% interval of hit - base rate above 0"
        else:
            out["decision"], out["why"] = "not counted", "90% interval of hit - base rate not above 0"
    return out


def report(o, stamp="", rules=""):
    f = lambda x: "" if x is None or x != x else "%+.1f pp" % (100 * x)
    ci = lambda t: "" if not t or t[0] != t[0] else "[%s, %s]" % (f(t[0]), f(t[1]))
    L = ["# John Galt admission (MONITOR_PROTOCOL.md part 2, 2.14)", "",
         "Rules: %s. Cache stamps: %s. Statistics only; no forecast row is printed." % (rules, stamp), "",
         "| item | value |", "|---|---|",
         "| ledger rows (who = John Galt) | %d |" % o["ledger_rows"],
         "| pools A + B | %d (status %s) |" % (o["pool_ab"], o["status_ab"]),
         "| resolved A + B with a base rate (n) | %d |" % o["n"],
         "| distinct start months | %d |" % o["start_months"]]
    if o["n"]:
        hc = o["hit_ci"]
        L += ["| hit rate [90%%] | %.0f%% %s |" % (100 * o["hit_rate"], "[%.0f%%, %.0f%%]" % (100 * hc[0], 100 * hc[1])
                                                   if hc[0] == hc[0] else ""),
              "| hit - base rate [90%%] (decisive) | %s %s |" % (f(o["mean_minus_base"]), ci(o["base_ci"])),
              "| hit - trend [90%%] (reported) | %s %s (n %d) |" % (f(o.get("mean_minus_trend")), ci(o.get("trend_ci")),
                                                                   o.get("trend_n", 0))]
    L += ["| pools C, D, E (reported) | %s |" % o["pools_other"], "",
          "**Decision: %s** (%s)." % (o["decision"].upper(), o["why"]), "",
          "Consequence (2.14): counted -> S15 and S16 admitted; not counted -> S15 and S16 dropped before the history "
          "test (their outcomes are never computed; later admission only by the routes of 2.14).", ""]
    return "\n".join(L)


def main():
    a = sys.argv[1:]
    vault = a[0]
    F = os.path.join(vault, "pipeline", "forecasts")
    rows = list(csv.DictReader(open(os.path.join(F, "outcomes.csv"))))
    stamp = rows[0].get("cache_fetched", "") if rows else ""
    rules = rows[0].get("rules", "") if rows else ""
    txt = report(decide(rows), stamp, rules)
    print(txt)
    if "--write" in a:
        day = a[a.index("--write") + 1]
        repo = os.path.dirname(os.path.dirname(HERE))
        p = os.path.join(repo, "docs", "research", "monitor", "GALT_ADMISSION_%s.md" % day)
        open(p, "w").write(txt)
        print("written", p)


if __name__ == "__main__":
    main()
