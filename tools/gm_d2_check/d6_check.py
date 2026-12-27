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
  refusal(...)                       code check M2 (b) / S2: before any download, a run is REFUSED when it is a GitHub
                                     re-run, the one run is spent, two runs exist, the one CODE FAULT run had the same
                                     commit, or --today was given on GitHub Actions
1.1.0 (code check docs/research/weakness_check/checks/CHECK_D6_CODE.md): M1 a workbook that cannot be read as an .xlsx
is a source failure (unreadable()); M2 earlier runs read from branch gm-d2-check (prior_dir), refusals, the verdict kept
in status.md whenever it was computed; S1 classification wording; S2 --today refused on GitHub Actions, run attempt
printed.
rates.check() and the third attempt's code paths are not used for the verdict and are not changed (referee S1).
"""
import datetime as dt
import glob
import json
import os
import subprocess
import sys
import traceback
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from tools.gm_live import rates as RT  # noqa: E402
from tools.gm_live import d6 as D6  # noqa: E402

VERSION = "gm_d6_check-1.1.0"   # 1.1.0: code check M1, M2, S1, S2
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
REFUSED = "REFUSED"
AFTER_VERDICT = " (after the verdict was computed: the verdict above is on record)"


def unreadable(e):
    """Item 5 (code check M1): the Bank's bytes cannot be read as a workbook (a source failure, not a code fault)."""
    return isinstance(e, (zipfile.BadZipFile, ET.ParseError)) or (
        isinstance(e, KeyError) and "There is no item named" in str(e))


def prior_runs(prior_dir):
    """Code check M2 (b): the earlier runs of mode d6 on branch gm-d2-check, folder d6/<run id>_<attempt>/. -> list of
    dicts (folder, classification, commit, check); REFUSED runs and runs whose Check step never started
    (check_outcome.txt 'skipped': nothing was downloaded) are not runs. A folder without result.json whose Check step
    ran = status.md not written by the code = CODE FAULT (item 5). An unreadable result.json raises ValueError."""
    out = []
    for d in sorted(glob.glob(os.path.join(prior_dir, "*"))):
        if not os.path.isdir(d):
            continue
        rj, oc, cm = (os.path.join(d, x) for x in ("result.json", "check_outcome.txt", "commit.txt"))
        outcome = open(oc).read().strip() if os.path.exists(oc) else None
        commit = open(cm).read().strip() if os.path.exists(cm) else None
        if os.path.exists(rj):
            try:
                js = json.load(open(rj, encoding="utf-8"))
                cls = str(js["classification"])
            except Exception as e:                               # noqa: BLE001
                raise ValueError("earlier run %s: result.json unreadable (%s)" % (os.path.basename(d),
                                                                                type(e).__name__))
            if cls.startswith(REFUSED):
                continue
            out.append({"folder": os.path.basename(d), "classification": cls, "commit": js.get("commit") or commit,
                        "check": js.get("check")})
        elif outcome == "skipped":
            continue
        else:
            out.append({"folder": os.path.basename(d), "classification": CODE_FAULT + ": status.md not written by the "
                        "code (item 5)", "commit": commit, "check": None})
    return out


def refusal(commit, prior_dir=None, run_attempt=None, in_actions=False, today_flag=False):
    """Code check M2 (b) and S2: why this run may not start (no download), or None. -> (reason or None, prior runs)."""
    if in_actions and today_flag:
        return "--today was given on GitHub Actions (code check S2: the run month is the day of the run)", []
    if in_actions and run_attempt is None:
        return "the run attempt is not known (the workflow passes --run-attempt)", []
    if run_attempt is not None and str(run_attempt) != "1":
        return ("run attempt %s: a GitHub re-run repeats the same commit (item 5: never 'Re-run jobs'; a second run "
                "only after a CODE FAULT, with the fixed code, by a new dispatch)" % run_attempt), []
    if in_actions and prior_dir is None:
        return "the earlier runs of branch gm-d2-check were not given (--prior)", []
    if prior_dir is None:
        return None, []
    if not os.path.isdir(prior_dir):
        return "the folder of earlier runs %s does not exist" % prior_dir, []
    try:
        prior = prior_runs(prior_dir)
    except ValueError as e:
        return str(e) + "; a person must look before any run", []
    spent = [p for p in prior if not p["classification"].startswith(CODE_FAULT)]
    if spent:
        return ("the one run is spent: earlier run %s was classified '%s' (item 5: no second run unless a CODE FAULT)"
                % (spent[0]["folder"], spent[0]["classification"][:120])), prior
    if len(prior) >= 2:
        return ("two runs exist (%s), both CODE FAULT: 'not judged', consequence as FAIL (item 7 (d))" %
                ", ".join(p["folder"] for p in prior)), prior
    if prior and (not prior[0]["commit"] or not commit or prior[0]["commit"] == commit):
        return ("the earlier CODE FAULT run %s has the same commit %s (or it is not known): only the fixed, code-checked "
                "code may differ (item 5)" % (prior[0]["folder"], prior[0]["commit"])), prior
    return None, prior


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
        commit=None, prior_dir=None, run_attempt=None, in_actions=False, today_flag=False):
    """The one check run. Writes status.md, result.json and cand_gb_ois3m.csv in out_dir. -> exit code (0 = the check
    finished, verdict whatever it is; 1 = code fault or REFUSED). prior_dir: the d6/ folder of branch gm-d2-check
    (code check M2); run_attempt: GitHub's run attempt; in_actions: running on GitHub Actions; today_flag: --today was
    given (S2)."""
    os.makedirs(out_dir, exist_ok=True)
    today = today or dt.datetime.now(dt.timezone.utc).date()
    tm = today.strftime("%Y-%m")
    res = {"tool": VERSION, "d6_module": D6.VERSION, "rates_module": "tools/gm_live/rates.py (third attempt's code, "
           "unchanged)", "run_id": run_id or os.environ.get("GITHUB_RUN_ID") or "local",
           "run_attempt": None if run_attempt is None else str(run_attempt),
           "commit": commit or os.environ.get("GITHUB_SHA") or _git_head(ROOT),
           "run_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), "run_month": tm,
           "reference": {"series": "IR3TIB01GBM156N", "branch": ref_branch, "commit": ref_commit}, "source": D6.SOURCE,
           "classification": None, "faults": []}
    why, prior = refusal(res["commit"], prior_dir, run_attempt, in_actions, today_flag)   # M2 (b), S2: before any download
    res["prior_runs"] = prior
    if why:
        res["classification"] = REFUSED + ": " + why
        with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, default=str)
        txt = ("# D6 check: REFUSED (nothing downloaded, no verdict)\n\nRun %s (attempt %s), commit %s, %s UTC, tool %s.\n\n"
               "REFUSED: %s\n\nThis is not a run of item 5: nothing was downloaded or compared.\n" % (
                   res["run_id"], res["run_attempt"], res["commit"], res["run_utc"], VERSION, why))
        with open(os.path.join(out_dir, "status.md"), "w", encoding="utf-8") as f:
            f.write(txt)
        print(txt)
        return 1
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
                if unreadable(e):                                # M1: the Bank's bytes cannot be read as a workbook
                    errs["archive"] = ("not a zip file (%s)" if isinstance(e, zipfile.BadZipFile) else
                                       "not readable as a workbook (%s)") % D6.err_text(e)
                else:
                    raise
        res["candidate_info"] = info
        fx = D6.read_fetch(None, blobs.get("archive"), blobs.get("latest")) if "archive" in blobs and "archive" not in \
            errs else D6.Fetch()
        res["workbooks"] = {k: fx.info.get(k) for k in ("archive", "latest")}
        if "latest" not in blobs:
            latest_err = errs.get("latest")
        elif info is None:
            latest_err = "not parsed: the archive was not read"
        elif info.get("latest_error"):
            latest_err = info["latest_error"].split(":")[0]      # error type only
        else:
            latest_err = fx.errors.get("latest")
        res["latest_read"] = "read" if latest_err is None else "not read (%s)" % latest_err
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
        zero = ["%s %s" % (k, w["workbook"]) for k in ("archive", "latest") for w in
                ((res["workbooks"].get(k) or {}).get("read") or []) if w["days"] == 0]
        notes = []                                               # S1: what was not read, beside the classification
        if res["latest_read"] != "read":
            notes.append("latest file not read: %s" % latest_err)
        if zero:
            notes.append("a workbook read with 0 days (%s)" % ", ".join(zero))
        if res["faults"]:
            res["classification"] = CODE_FAULT + ": the printed counts contradict the parse report (item 5)"
        elif not cand:
            res["classification"] = SOURCE_FAIL + (": %s" % "; ".join(
                ["%s %s" % kv for kv in sorted(errs.items()) if kv[0] != "latest"] + notes) if (errs or notes) else
                ": no month read")
        else:
            res["classification"] = "completed: the verdict stands (no code fault)" + (
                "; " + "; ".join(notes) if notes else "")
        if prior:                                                # M2 ruling: the second run beside the first
            res["prior_gates"] = prior_gates(prior[0], res["check"])
    except Exception as e:                                       # noqa: BLE001  (an exception in the repo's code)
        res["classification"] = CODE_FAULT + ": exception %s in the repo's code (item 5)" % type(e).__name__ + (
            AFTER_VERDICT if res.get("check") else "")
        res["traceback_tail"] = traceback.format_exc().strip().splitlines()[-6:]
    with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)
    try:
        txt = status_text(res)
    except Exception as e:                                       # noqa: BLE001  (the status writer itself failed)
        res["classification"] = CODE_FAULT + ": exception %s while writing status.md (item 5)" % type(e).__name__ + (
            AFTER_VERDICT if res.get("check") else "")
        txt = ("# D6 check\n\n## Verdict: %s\n\nRun classification (item 5): %s\n\nSee result.json.\n" % (
            res["check"]["verdict"] if res.get("check") else "not judged", res["classification"]))
        with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, default=str)
    with open(os.path.join(out_dir, "status.md"), "w", encoding="utf-8") as f:
        f.write(txt)
    print(txt)
    return 1 if res["classification"].startswith(CODE_FAULT) else 0


def prior_gates(p, ck):
    """Code check M2 ruling: the second run (after a CODE FAULT) prints the first run's gate table beside its own when the
    first run computed one; deciding which stands when they differ needs a referee's addendum (not this code)."""
    if not p.get("check") or not ck:
        return {"folder": p["folder"], "computed": False}
    rows = []
    for name in ("overlap", "gates", "reported"):
        a, b = p["check"].get(name), ck.get(name)
        for x, y in (zip(a, b) if isinstance(a, list) else [(a, b)]):
            rows.append({"name": y.get("name", "2016-01..2026-01 (window)"),
                         "first_run": [x.get("months"), x.get("mean_abs_diff")],
                         "this_run": [y.get("months"), y.get("mean_abs_diff")]})
    same = all(r["first_run"] == r["this_run"] for r in rows) and p["check"].get("verdict") == ck.get("verdict")
    return {"folder": p["folder"], "computed": True, "first_verdict": p["check"].get("verdict"), "rows": rows,
            "same": same}


def _f(x, nd=6):
    return ("%.*f" % (nd, x)) if isinstance(x, float) else "n/a" if x is None else str(x)


def status_text(res):
    L = ["# D6 check: UK 3-month rate from the Bank of England's 3-month OIS rate (one run)", "",
         "Registered in gm/CHANGES.md (data entry D6, 6cd2b93; referee REFEREE_D6_UK_OIS_RATE.md) BEFORE this data is "
         "read again. Run %s (attempt %s), commit %s, %s UTC, tools %s + %s; run month %s." % (
             res["run_id"], res.get("run_attempt"), res["commit"], res["run_utc"], res["tool"], res["d6_module"],
             res["run_month"]), ""]
    ck = res.get("check")
    L += ["## Verdict: %s" % (ck["verdict"] if ck else "not judged"), "",
          "Run classification (item 5): %s" % res["classification"], ""]
    for t in res.get("traceback_tail", []):
        L.append("    " + t)
    pr = res.get("prior_runs") or []
    L.append("Earlier runs of mode d6 on branch gm-d2-check (code check M2): %s" % (
        "; ".join("%s %s (commit %s)" % (p["folder"], p["classification"][:80], p["commit"]) for p in pr) if pr else
        "none"))
    L.append("")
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
        pg = res.get("prior_gates")
        if pg and pg.get("computed"):
            L += ["", "## The first run's table beside this run's (code check M2 ruling; first run %s, verdict %s)" % (
                pg["folder"], pg["first_verdict"]), "", "| Period | First run: months, mean abs diff | This run: months, "
                  "mean abs diff |", "|---|---|---|"]
            for r in pg["rows"]:
                L.append("| %s | %s, %s | %s, %s |" % (r["name"], r["first_run"][0], _f(r["first_run"][1]),
                                                       r["this_run"][0], _f(r["this_run"][1])))
            L += ["", "- same table and verdict: %s%s" % ("yes" if pg["same"] else "NO", "" if pg["same"] else
                                                          " (report both in R2; which stands needs a referee's addendum)")]
        orl = res.get("old_rule") or {}
        L += ["", "## Old beside new (item 6)", "",
              "- third attempt's rule (overlap up to 2010-12): %s (recomputed this run: %s months up to 2010-12)" % (
                  orl.get("text", OLD_RULE), orl.get("recomputed_overlap_to_2010_12", "n/a")),
              "- this entry's rule (2016-01..2026-01, two gates): %s" % ck["verdict"], "",
              "## Candidate after 2026-01 beside the carried value the engine uses now (the level at the splice)", "",
              "| Month | Candidate (BoE 3-month OIS, month-end) | Carried now (IR3TIB01GBM156N, gm/panel.py) |",
              "|---|---|---|"]
        for r in res.get("after_2026_01", []):
            L.append("| %s | %s | %s |" % (r["month"], _f(r["candidate"]), _f(r["carried_now"]) if r["carried_now"]
                                          is not None else "none (fallback)"))
    L += ["", "Running count of rule changes made after a result (entry item 13): %d (registration); one more only at "
              "switch-on." % RUNNING_COUNT]
    L += ["", "Consequences fixed in the entry (item 7): PASS -> the user is asked again with these numbers, nothing "
              "changes before her yes; FAIL or NOT AVAILABLE -> nothing changes, the fallback stays; CODE FAULT -> one "
              "second run after the fix and a new code check. Nothing of any strategy line is computed here.", ""]
    return "\n".join(L) + "\n"
