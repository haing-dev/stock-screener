"""John Galt admission (docs/research/monitor/MONITOR_PROTOCOL.md part 2, sections 2.14 and 2.22 M3/M5): is the
pseudonymous X account (source MT228) counted as an independent investor for situations S15 and S16?

Reads <vault>/pipeline/forecasts/outcomes.csv written by tools/fcast/score.py (SCORING_RULES v1, unchanged) and prints
counts and statistics only (no row, no realised move). Run AFTER a cache refresh and score.py, BEFORE any situation
outcome is computed.

Pinned inputs (2.22 M3): the vault's pipeline/forecasts/ledger.csv must have the registered sha256, 2,102 rows and 239
rows with who = John Galt and source_id = MT228; score.py and scorecard.py must have the registered hashes; every Galt
row of outcomes.csv must be one of the pinned forecast ids. Any difference -> the script STOPS without a decision
(outcome G1 of 2.17, exit code 2).

usage: python3 tools/fcast/galt_admit.py <macro-vault worktree> [--write YYYY-MM-DD]
  --write also saves docs/research/monitor/GALT_ADMISSION_<date>.md"""
import collections
import csv
import hashlib
import math
import os
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scorecard as SC  # noqa: E402  (bmonth, fnum, fbool, DRAWS, BLOCK, SEED: the ledger's registered interval)

WHO, SOURCE = "John Galt", "MT228"
MIN_ROWS, MIN_MONTHS, MIN_SPAN = 20, 6, 36
Q_LOW = 2.5                       # 2.22 M5: decisive lower end = 2.5th percentile of the block bootstrap
PIN = {"vault_commit": "a09a036",
       "ledger_sha256": "355d5debe1272a24ee584c376af14d9295a195680d77572f223ece24509a3aab",
       "ledger_rows": 2102, "galt_rows": 239,
       "score_py": "60151341a9b5b78cbf4aa80be8924288035166550d500d0bf1a523b35ce68d76",
       "scorecard_py": "bcc1c559aa92f7def6c583f0d9ab178afccc65cd9f849664b72a97c797b540d2"}


class PinError(RuntimeError):
    """The run is impossible as registered (2.17 G1)."""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def boot_q(months, values, qs=(5, 95), draws=SC.DRAWS, block=SC.BLOCK, seed=SC.SEED):
    """scorecard.boot_ci (SCORING_RULES 5: circular block bootstrap over calendar months, same draws, block, seed and
    order of random numbers) returning the requested percentiles; qs=(5, 95) equals boot_ci exactly."""
    if not len(values):
        return tuple(float("nan") for _ in qs)
    per = pd.PeriodIndex(months, freq="M")
    allm = pd.period_range(per.min(), per.max(), freq="M")
    K = len(allm)
    if K <= block:
        return tuple(float("nan") for _ in qs)
    pos = np.array([(p.year - allm[0].year) * 12 + p.month - allm[0].month for p in per])
    sums, cnts = np.zeros(K), np.zeros(K)
    np.add.at(sums, pos, np.asarray(values, float))
    np.add.at(cnts, pos, 1.0)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(K / block))
    stats = []
    for _ in range(draws):
        st = rng.integers(0, K, size=nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % K).ravel()[:K]
        c = cnts[idx].sum()
        if c > 0:
            stats.append(sums[idx].sum() / c)
    return tuple(float(np.percentile(stats, q)) for q in qs)


def span_months(months):
    per = pd.PeriodIndex(months, freq="M")
    return int((per.max() - per.min()).n + 1) if len(per) else 0


def galt(r):
    return r.get("who") == WHO and r.get("source_id", SOURCE) == SOURCE


def decide(rows):
    """rows = outcomes.csv dicts. -> dict of statistics and the decision ('counted' / 'not counted' + reason)."""
    g = [r for r in rows if galt(r)]
    ab = [r for r in g if r.get("pool") in ("A", "B")]
    res = [r for r in ab if r.get("status") == "resolved"]
    based = [r for r in res if SC.fnum(r.get("base_p")) is not None and SC.fbool(r.get("hit")) is not None]
    months = [SC.bmonth(r) for r in based]
    diff = [SC.fbool(r["hit"]) - SC.fnum(r["base_p"]) for r in based]
    n, nm = len(based), len(set(months))
    span = span_months(months)
    out = {"ledger_rows": len(g), "pool_ab": len(ab), "resolved_ab": len(res), "n": n, "start_months": nm,
           "span_months": span, "open_ab": sum(1 for r in ab if r.get("status") == "open"),
           "status_ab": dict(collections.Counter(r.get("status") for r in ab)),
           "pools_other": {p: dict(collections.Counter(r.get("status") for r in g if r.get("pool") == p))
                           for p in ("C", "D", "E")}}
    if n:
        hit = [SC.fbool(r["hit"]) for r in based]
        out["hit_rate"] = float(np.mean(hit))
        out["hit_ci"] = boot_q(months, hit)
        out["mean_minus_base"] = float(np.mean(diff))
        lo2, lo, hi = boot_q(months, diff, qs=(Q_LOW, 5, 95))
        out["base_ci"] = (lo, hi)              # registered 90% interval, reported
        out["base_lo_decisive"] = lo2          # 2.5th percentile, decisive (2.22 M5)
        tp = [(m, SC.fbool(r["hit"]) - SC.fbool(r["trend_hit"])) for m, r in zip(months, based)
              if SC.fbool(r.get("trend_hit")) is not None]
        if tp:
            out["mean_minus_trend"] = float(np.mean([x for _, x in tp]))
            out["trend_ci"] = boot_q([m for m, _ in tp], [x for _, x in tp])
            out["trend_n"] = len(tp)
    if n < MIN_ROWS:
        out["decision"], out["why"] = "not counted", "fewer than %d resolved rows with a base rate (%d)" % (MIN_ROWS, n)
    elif nm < MIN_MONTHS:
        out["decision"], out["why"] = "not counted", "fewer than %d start months (%d)" % (MIN_MONTHS, nm)
    elif span < MIN_SPAN:
        out["decision"], out["why"] = "not counted", "record too short: start months span %d months (< %d)" % (
            span, MIN_SPAN)
    else:
        lo2 = out["base_lo_decisive"]
        if lo2 != lo2:
            out["decision"], out["why"] = "not counted", "no interval (start months span 12 months or fewer)"
        elif lo2 > 0:
            out["decision"], out["why"] = "counted", "2.5th percentile of hit - base rate above 0"
        else:
            out["decision"], out["why"] = "not counted", "2.5th percentile of hit - base rate not above 0"
    return out


def pins(vault, rows=None, repo=None):
    """Check the pinned inputs (2.22 M3). Raises PinError with the reason. -> dict of the observed facts."""
    repo = repo or os.path.dirname(os.path.dirname(HERE))
    F = os.path.join(vault, "pipeline", "forecasts")
    lp = os.path.join(F, "ledger.csv")
    if not os.path.exists(lp):
        raise PinError("ledger.csv not found in %s" % F)
    obs = {"ledger_sha256": sha256(lp), "score_py": sha256(os.path.join(HERE, "score.py")),
           "scorecard_py": sha256(os.path.join(HERE, "scorecard.py")),
           "galt_admit_py": sha256(os.path.abspath(__file__))}
    try:
        obs["vault_head"] = subprocess.run(["git", "-C", vault, "rev-parse", "--short", "HEAD"], capture_output=True,
                                           text=True, timeout=30).stdout.strip() or "n/a"
    except Exception:  # noqa: BLE001
        obs["vault_head"] = "n/a"
    led = list(csv.DictReader(open(lp, newline="", encoding="utf-8")))
    ids = {r["forecast_id"] for r in led if galt(r)}
    obs["ledger_rows"], obs["galt_rows"] = len(led), len(ids)
    bad = [k for k in ("ledger_sha256", "score_py", "scorecard_py") if obs[k] != PIN[k]]
    bad += [k for k in ("ledger_rows", "galt_rows") if obs[k] != PIN[k]]
    if sum(1 for r in led if r.get("who") == WHO) != PIN["galt_rows"]:
        bad.append("who-only count")
    if rows is not None:
        extra = {r.get("forecast_id") for r in rows if galt(r)} - ids
        obs["outcome_rows_not_pinned"] = len(extra)
        if extra:
            bad.append("outcomes.csv has Galt rows outside the pinned ledger")
    if bad:
        raise PinError("pinned input differs: %s" % ", ".join(bad))
    return obs


def report(o, stamp="", rules="", obs=None):
    f = lambda x: "" if x is None or x != x else "%+.1f pp" % (100 * x)
    ci = lambda t: "" if not t or t[0] != t[0] else "[%s, %s]" % (f(t[0]), f(t[1]))
    L = ["# John Galt admission (MONITOR_PROTOCOL.md part 2, 2.14 with 2.22 M3/M5)", "",
         "Rules: %s. Cache stamps: %s. Statistics only; no forecast row is printed." % (rules, stamp), ""]
    if obs:
        L += ["Pinned inputs (2.22 M3): ledger sha256 %s (%d rows, %d Galt rows), score.py %s, scorecard.py %s, "
              "galt_admit.py %s, vault HEAD %s (pinned commit %s): all as registered." % (
                  obs["ledger_sha256"][:12], obs["ledger_rows"], obs["galt_rows"], obs["score_py"][:12],
                  obs["scorecard_py"][:12], obs["galt_admit_py"][:12], obs["vault_head"], PIN["vault_commit"]), ""]
    L += ["| item | value |", "|---|---|",
          "| ledger rows (who = John Galt, source MT228) | %d |" % o["ledger_rows"],
          "| pools A + B | %d (status %s) |" % (o["pool_ab"], o["status_ab"]),
          "| resolved A + B with a base rate (n) | %d |" % o["n"],
          "| distinct start months | %d |" % o["start_months"],
          "| start months spanned (needs >= %d) | %d |" % (MIN_SPAN, o["span_months"])]
    if o["n"]:
        hc = o["hit_ci"]
        L += ["| hit rate [90%%] | %.0f%% %s |" % (100 * o["hit_rate"], "[%.0f%%, %.0f%%]" % (100 * hc[0], 100 * hc[1])
                                                   if hc[0] == hc[0] else ""),
              "| hit - base rate, 2.5th percentile (decisive) | %s |" % f(o["base_lo_decisive"]),
              "| hit - base rate [90%%] (reported) | %s %s |" % (f(o["mean_minus_base"]), ci(o["base_ci"])),
              "| hit - trend [90%%] (reported) | %s %s (n %d) |" % (f(o.get("mean_minus_trend")), ci(o.get("trend_ci")),
                                                                   o.get("trend_n", 0))]
    L += ["| pools C, D, E (reported) | %s |" % o["pools_other"], "",
          "**Decision: %s** (%s)." % (o["decision"].upper(), o["why"]), "",
          "Consequence (2.14): counted -> S15 and S16 admitted; not counted -> S15 and S16 dropped before the history "
          "test (their outcomes are never computed; later admission only by the routes of 2.14).", ""]
    return "\n".join(L)


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    vault = a[0]
    F = os.path.join(vault, "pipeline", "forecasts")
    rows = list(csv.DictReader(open(os.path.join(F, "outcomes.csv"))))
    try:
        obs = pins(vault, rows)
    except PinError as e:
        print("RUN IMPOSSIBLE AS REGISTERED (2.17 G1): %s. No decision is printed." % e)
        sys.exit(2)
    stamp = rows[0].get("cache_fetched", "") if rows else ""
    rules = rows[0].get("rules", "") if rows else ""
    txt = report(decide(rows), stamp, rules, obs)
    print(txt)
    if "--write" in a:
        day = a[a.index("--write") + 1]
        repo = os.path.dirname(os.path.dirname(HERE))
        p = os.path.join(repo, "docs", "research", "monitor", "GALT_ADMISSION_%s.md" % day)
        open(p, "w").write(txt)
        print("written", p)


if __name__ == "__main__":
    main()
