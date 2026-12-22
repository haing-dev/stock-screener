"""D6 one-off check (gm/CHANGES.md first entry "data: D6, UK 3-month rate from the Bank of England's 3-month OIS (SONIA
swap) rate, fifth attempt for D2", registered 2026-12-22 in 6cd2b93 BEFORE this data is read again; referee
docs/research/weakness_check/checks/REFEREE_D6_UK_OIS_RATE.md). Run ONCE by .github/workflows/gm_d2_check.yml, started
by hand, with tools/gm_d2_check/mode.txt = "d6" (entry item 5). Stdlib only.

  check_d6(cand, ref, today_month)   entry items 3 and 4: available; all 121 months 2016-01..2026-01; mean absolute
                                     difference <= 0.25 over 2016-01..2026-01 AND over 2022-01..2026-01 (unrounded);
                                     2016-01..2019-12 and 2020-01..2021-12 reported, not gating
  run(out, ref_path, today, ...)     downloads the two zips once, reads (c) with the third attempt's code
                                     (tools/gm_live/rates.boe_ois, unchanged), checks, writes status.md, result.json and
                                     the candidate's monthly file; classifies the run (item 5: code fault or not)
rates.check() and the third attempt's code paths are not used for the verdict and are not changed (referee S1).
"""
import datetime as dt
import json
import os
import subprocess
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from tools.gm_live import rates as RT  # noqa: E402
from tools.gm_live import d6 as D6  # noqa: E402

VERSION = "gm_d6_check-1.0.0"
WINDOW = ("2016-01", "2026-01", 121)                                   # item 4
GATES = (("2016-01..2026-01 (whole window)", "2016-01", "2026-01", 121),
         ("2022-01..2026-01", "2022-01", "2026-01", 49))
REPORTED = (("2016-01..2019-12", "2016-01", "2019-12", 48),
            ("2020-01..2021-12", "2020-01", "2021-12", 24))
MAD_MAX = RT.MAD_MAX                                                   # 0.25, the pass mark (item 10: not changed)
CAND_FILE = "cand_gb_ois3m.csv"
OLD_RULE = "no overlap up to 2010-12: LISTED, not offered; fallback in force"   # item 6: the third attempt's result
SOURCE_FAIL = "source failure (not a code fault)"
RUNNING_COUNT = 14       # entry item 13: rule changes made after a result, at registration (15 only at switch-on)
CODE_FAULT = "CODE FAULT"


def available(cand, today_month):
    """Item 3 = the third attempt's rule (rates.check): an observation after 2026-01 and the last observation within
    3 months of the run month."""
    last = max(cand) if cand else None
    return bool(last and last > RT.AFTER and RT.months_between(last, today_month) <= RT.FRESH_MONTHS), last


def period_stats(cand, ref, a, b, expected):
    """One period: months in a..b where both have a value; mean absolute difference (candidate minus reference, % a
    year, unrounded), largest absolute difference and its month, mean signed difference."""
    both = [m for m in D6.month_range(a, b) if m in cand and m in ref]
    d = [(cand[m] - ref[m], m) for m in both]
    out = {"from": a, "to": b, "expected": expected, "months": len(both), "first": both[0] if both else None,
           "last": both[-1] if both else None, "mean_abs_diff": None, "max_abs_diff": None, "max_month": None,
           "mean_signed_diff": None}
    if d:
        out["mean_abs_diff"] = sum(abs(x) for x, _m in d) / len(d)
        mx = max(d, key=lambda t: (abs(t[0]), t[1]))
        out["max_abs_diff"], out["max_month"] = abs(mx[0]), mx[1]
        out["mean_signed_diff"] = sum(x for x, _m in d) / len(d)
    return out


def check_d6(cand, ref, today_month):
    """Items 3 and 4. cand / ref {YYYY-MM: value}. -> dict with verdict and pass. Order: not available (item 7 (c));
    fewer than 121 overlap months (7 (b)); each gate (7 (b)); else PASS (7 (a))."""
    avail, last = available(cand, today_month)
    whole = period_stats(cand, ref, *WINDOW)
    gates = [dict(period_stats(cand, ref, a, b, n), name=nm) for nm, a, b, n in GATES]
    rep = [dict(period_stats(cand, ref, a, b, n), name=nm) for nm, a, b, n in REPORTED]
    res = {"available": avail, "last_month": last, "rows": len(cand), "first_month": min(cand) if cand else None,
           "overlap": whole, "gates": gates, "reported": rep, "mad_max": MAD_MAX}
    if not avail:
        res["verdict"] = ("NOT AVAILABLE (no observation after %s within %d months of the run month %s)" % (
            RT.AFTER, RT.FRESH_MONTHS, today_month))
    elif whole["months"] != WINDOW[2]:
        res["verdict"] = "FAIL (overlap incomplete: %d of %d months in %s..%s)" % (whole["months"], WINDOW[2],
                                                                                  WINDOW[0], WINDOW[1])
    else:
        bad = [g for g in gates if g["mean_abs_diff"] is None or g["mean_abs_diff"] > MAD_MAX]
        if bad:
            res["verdict"] = "FAIL (%s)" % "; ".join("mean absolute difference %s over %s > %.2f" % (
                "%.4f" % g["mean_abs_diff"] if g["mean_abs_diff"] is not None else "n/a", g["name"], MAD_MAX)
                for g in bad)
        else:
            res["verdict"] = "PASS"
    res["pass"] = res["verdict"] == "PASS"
    return res


def carried(ref, months):
    """The value the engine uses now for rate months after the reference's last month: gm/panel.py rate3m carries the
    last value 12 months (ffill(limit=12) up to last + 12), then none (the fallback)."""
    last = max(ref)
    end = D6.add_months(last, 12)
    return {m: (ref[last] if last < m <= end else None) for m in months}


def _git_head(path):
    try:
        r = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:                                            # noqa: BLE001
        return None


def contradictions(fx, cand):
    """Item 5: the printed counts contradict the parse report: a workbook read with days > 0 none of whose months is in
    the candidate, or the day-level reading not equal to rates.boe_ois's months and values."""
    out = []
    months = set(cand)
    for key in ("archive", "latest"):
        inf = fx.info.get(key) or {"read": []}
        for w in inf["read"]:
            if w["days"] > 0 and w["first"] and w["last"]:
                wm = set(D6.month_range(w["first"][:7], w["last"][:7]))
                if not (wm & months):
                    out.append("%s workbook %s: %d days read, no month in the candidate" % (key, w["workbook"],
                                                                                           w["days"]))
    if fx.months and fx.same_as_rates is False:
        out.append("the day-level reading differs from rates.boe_ois")
    if fx.months and set(fx.months) != months:
        out.append("candidate months differ between the day-level reading and rates.boe_ois")
    return out


def run(out_dir, ref_path, today=None, getter=None, ref_branch="macro-data-pin-264d0a2", ref_commit=None, run_id=None,
        commit=None):
    """The one check run. Writes status.md, result.json and cand_gb_ois3m.csv in out_dir. -> exit code (0 = the check
    finished, verdict whatever it is; 1 = code fault)."""
    os.makedirs(out_dir, exist_ok=True)
    today = today or dt.datetime.now(dt.timezone.utc).date()
    tm = today.strftime("%Y-%m")
    res = {"tool": VERSION, "d6_module": D6.VERSION, "rates_module": "tools/gm_live/rates.py (third attempt's code, "
           "unchanged)", "run_id": run_id or os.environ.get("GITHUB_RUN_ID") or "local",
           "commit": commit or os.environ.get("GITHUB_SHA") or _git_head(ROOT),
           "run_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), "run_month": tm,
           "reference": {"series": "IR3TIB01GBM156N", "branch": ref_branch, "commit": ref_commit}, "source": D6.SOURCE,
           "classification": None, "faults": []}
    try:
        ref = RT.read_monthly(ref_path)
        res["reference"]["last_month"] = max(ref) if ref else None
        g = getter or RT.get
        blobs, errs = {}, {}
        for key, url in (("archive", RT.OIS_ARCHIVE), ("latest", RT.OIS_LATEST)):     # each file downloaded once
            try:
                blobs[key] = g(url, binary=True)
            except Exception as e:                               # noqa: BLE001  (HTTP error, no answer: a source failure)
                errs[key] = D6.err_text(e)
        res["download"] = {k: ("%d bytes" % len(v)) for k, v in blobs.items()}
        res["download"].update({k: "not downloaded (%s)" % v for k, v in errs.items()})

        def cached(url, binary=False):
            key = "archive" if url == RT.OIS_ARCHIVE else "latest" if url == RT.OIS_LATEST else None
            if key in blobs:
                return blobs[key]
            raise OSError("not downloaded: %s" % errs.get(key, "unknown url"))
        cand, info = {}, None
        if "archive" in blobs:
            try:
                cand, info = RT.boe_ois(cached)                  # the third attempt's (c), unchanged
            except Exception as e:                               # noqa: BLE001
                if type(e).__name__ in ("BadZipFile",):
                    errs["archive"] = "not a zip file (%s)" % D6.err_text(e)
                else:
                    raise
        res["candidate_info"] = info
        fx = D6.read_fetch(None, blobs.get("archive"), blobs.get("latest")) if "archive" in blobs and "archive" not in \
            errs else D6.Fetch()
        res["workbooks"] = {k: fx.info.get(k) for k in ("archive", "latest")}
        res["latest_read"] = ("read" if "latest" in blobs and not (info or {}).get("latest_error") and "latest" not in
                              fx.errors else "not read (%s)" % (errs.get("latest") or fx.errors.get("latest") or
                                                               (info or {}).get("latest_error", "").split(":")[0]))
        res["latest_months_added"] = (info or {}).get("latest_months_added", [])
        res["candidate"] = {"rows": len(cand), "first": min(cand) if cand else None, "last": max(cand) if cand else None,
                            "last_observation_date": fx.months[max(fx.months)][0].isoformat() if fx.months else None}
        res["faults"] = contradictions(fx, cand)
        if cand:
            RT.write_monthly(os.path.join(out_dir, CAND_FILE), cand)
        res["check"] = check_d6(cand, ref, tm)
        old = RT.check(cand, ref, tm)                            # the third attempt's rule, printed beside (item 6)
        res["old_rule"] = {"text": OLD_RULE, "recomputed_overlap_to_2010_12": old["overlap_months"]}
        after = sorted(m for m in cand if m > RT.AFTER)
        cv = carried(ref, after) if ref else {}
        res["after_2026_01"] = [{"month": m, "candidate": cand[m], "carried_now": cv.get(m)} for m in after]
        res["source_errors"] = errs
        if res["faults"]:
            res["classification"] = CODE_FAULT + ": the printed counts contradict the parse report (item 5)"
        elif errs or not cand:
            res["classification"] = SOURCE_FAIL + (": %s" % "; ".join("%s %s" % kv for kv in sorted(errs.items()))
                                                   if errs else ": no month read")
        else:
            res["classification"] = "completed: the verdict stands (no code fault)"
    except Exception as e:                                       # noqa: BLE001  (an exception in the repo's code)
        res["classification"] = CODE_FAULT + ": exception %s in the repo's code (item 5)" % type(e).__name__
        res["traceback_tail"] = traceback.format_exc().strip().splitlines()[-6:]
    with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)
    try:
        txt = status_text(res)
    except Exception as e:                                       # noqa: BLE001  (the status writer itself failed)
        res["classification"] = CODE_FAULT + ": exception %s while writing status.md (item 5)" % type(e).__name__
        txt = "# D6 check\n\nRun classification (item 5): %s\n\nSee result.json.\n" % res["classification"]
        with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, default=str)
    with open(os.path.join(out_dir, "status.md"), "w", encoding="utf-8") as f:
        f.write(txt)
    print(txt)
    return 1 if res["classification"].startswith(CODE_FAULT) else 0


def _f(x, nd=6):
    return ("%.*f" % (nd, x)) if isinstance(x, float) else "n/a" if x is None else str(x)


def status_text(res):
    L = ["# D6 check: UK 3-month rate from the Bank of England's 3-month OIS rate (one run)", "",
         "Registered in gm/CHANGES.md (data entry D6, 6cd2b93; referee REFEREE_D6_UK_OIS_RATE.md) BEFORE this data is "
         "read again. Run %s, commit %s, %s UTC, tools %s + %s; run month %s." % (
             res["run_id"], res["commit"], res["run_utc"], res["tool"], res["d6_module"], res["run_month"]), ""]
    ck = res.get("check")
    L += ["## Verdict: %s" % (ck["verdict"] if ck else "not judged"), "",
          "Run classification (item 5): %s" % res["classification"], ""]
    for t in res.get("traceback_tail", []):
        L.append("    " + t)
    rf = res["reference"]
    L += ["## Inputs", "",
          "- reference: %s from branch %s, commit %s, last month %s" % (rf["series"], rf["branch"], rf.get("commit"),
                                                                       rf.get("last_month")),
          "- candidate source: %s; monthly file %s on this branch" % (res["source"], CAND_FILE)]
    for k, v in sorted((res.get("download") or {}).items()):
        L.append("- download %s: %s" % (k, v))
    for key in ("archive", "latest"):
        inf = (res.get("workbooks") or {}).get(key)
        if not inf:
            continue
        for w in inf["read"]:
            L.append("- %s workbook read: %s | sheet %s | maturity row %s | column %s | %d days, first %s, last %s" % (
                key, w["workbook"], w["sheet"], w["maturity_row"], w["column"], w["days"], w["first"], w["last"]))
        for w in inf["sheet_missing"]:
            L.append("- %s workbook without a 'spot, short end' sheet: %s" % (key, w))
        for w in inf["not_read"]:
            L.append("- %s workbook listed, not read (.xls): %s" % (key, w))
    if "latest_read" in res:
        L.append("- latest file: %s; months it added after the archive: %s" % (
            res["latest_read"], ", ".join(res.get("latest_months_added") or []) or "none"))
    c = res.get("candidate")
    if c:
        L.append("- candidate rows %d, first month %s, last month %s, last observation date %s" % (
            c["rows"], c["first"], c["last"], c["last_observation_date"]))
    for ft in res.get("faults") or []:
        L.append("- CONTRADICTION: %s" % ft)
    if ck:
        L += ["", "## Check (item 4; mean absolute difference = candidate minus reference, %% a year, unrounded; pass mark "
                  "%.2f)" % MAD_MAX, "",
              "- available (an observation after 2026-01, the last within 3 months of the run month): %s (last month "
              "%s)" % ("yes" if ck["available"] else "no", ck["last_month"]),
              "", "| Period | Role | Months (n of expected) | First | Last | Mean abs diff | Largest abs diff (month) | "
                  "Mean signed diff |", "|---|---|---|---|---|---|---|---|"]
        rows = [("2016-01..2026-01 (window)", "all months required", ck["overlap"])] + \
            [(g["name"], "GATE", g) for g in ck["gates"]] + [(g["name"], "reported", g) for g in ck["reported"]]
        for nm, role, g in rows:
            L.append("| %s | %s | %d of %d | %s | %s | %s | %s (%s) | %s |" % (
                nm, role, g["months"], g["expected"], g["first"], g["last"], _f(g["mean_abs_diff"]),
                _f(g["max_abs_diff"]), g["max_month"], _f(g["mean_signed_diff"])))
        L += ["", "## Old beside new (item 6)", "",
              "- third attempt's rule (overlap up to 2010-12): %s (recomputed this run: %d months up to 2010-12)" % (
                  res["old_rule"]["text"], res["old_rule"]["recomputed_overlap_to_2010_12"]),
              "- this entry's rule (2016-01..2026-01, two gates): %s" % ck["verdict"], "",
              "## Candidate after 2026-01 beside the carried value the engine uses now (the level at the splice)", "",
              "| Month | Candidate (BoE 3-month OIS, month-end) | Carried now (IR3TIB01GBM156N, gm/panel.py) |",
              "|---|---|---|"]
        for r in res["after_2026_01"]:
            L.append("| %s | %s | %s |" % (r["month"], _f(r["candidate"]), _f(r["carried_now"]) if r["carried_now"]
                                          is not None else "none (fallback)"))
    L += ["", "Running count of rule changes made after a result (entry item 13): %d (registration); one more only at "
              "switch-on." % RUNNING_COUNT]
    L += ["", "Consequences fixed in the entry (item 7): PASS -> the user is asked again with these numbers, nothing "
              "changes before her yes; FAIL or NOT AVAILABLE -> nothing changes, the fallback stays; CODE FAULT -> one "
              "second run after the fix and a new code check. Nothing of any strategy line is computed here.", ""]
    return "\n".join(L) + "\n"
