"""One-off check of the UK and euro-area 3-month rate replacements (gm/CHANGES.md: amendment A9 of "Strategy record ..."
(648a70c), and "data: UK and euro-area 3-month rates from the OECD's own data service ..." (21872fd), both registered
BEFORE any data is read; TESTING_PROTOCOL 7.10 item 2). Runs in .github/workflows/gm_d2_check.yml (the build session
cannot reach the data services). Stdlib only (tools/gm_live/rates.py).

python tools/gm_d2_check/d2_check.py OUT_DIR --ref-gb IR3TIB01GBM156N.csv --ref-ez IR3TIB01EZM156N.csv [--today YYYY-MM-DD]

v2.0.0 (21872fd): D2 (UK) candidates in order, first PASS wins: (a) OECD SDMX GBR IR3TIB; (b) BoE Bank Rate IUDBEDR,
monthly mean (departs from 7.10 item 2's definition: printed for the user's decision, never used without it).
E1 (euro area): OECD SDMX IR3TIB, area EA20, else EA19, else EA. Each: available (observations after 2026-01, last
within 3 months) and mean absolute difference <= 0.25 on months up to 2010-12 where both exist. v1.0.0 (648a70c) checked
BoE IUMAJNB: FAIL (ended 2017-06), result kept in gm/CHANGES.md.
v3.0.0 (third attempt for D2, gm/CHANGES.md "data: UK 3-month rate, third attempt for D2, and the registered
fallback", registered 2026-12-10 in d35c35a BEFORE any of these data is read): (c) BoE OIS spot curve, short end,
3 months (departs from the definition: printed for the user's decision, never used without it and the 7.14 item 6
procedure; it never ends the search); (d) DMO Treasury bill tender results, 3-month average yield, monthly mean
(meets the definition; must hold a tender month up to 2010-12, else "not read in full" = FAIL). The first candidate
that meets the definition and passes is used. --ref-ez is accepted and ignored (E1 is closed).
Writes OUT_DIR/status.md, result.json and the candidates' monthly files. Exit 0 whatever the verdicts.
v5.0.0 (data entry D6, gm/CHANGES.md first entry, registered 2026-12-22 in 6cd2b93 BEFORE this data is read again):
mode.txt "d6" (or --mode d6) runs tools/gm_d2_check/d6_check.py: candidate (c) read by the third attempt's code
unchanged, reference IR3TIB01GBM156N from branch macro-data-pin-264d0a2, the new check of item 4. Modes "check" and
"probe" are unchanged. --ref-branch / --ref-commit are printed (mode d6). Exit 1 in mode d6 = a code fault (item 5).
v5.1.0 (code check docs/research/weakness_check/checks/CHECK_D6_CODE.md M2, S2; mode d6 only): --prior DIR (the d6/
folder of branch gm-d2-check, read only) and --run-attempt N (GitHub's run attempt; else GITHUB_RUN_ATTEMPT) are passed
to d6_check.run, which REFUSES (exit 1, nothing downloaded) a re-run, a spent run, a third run or an unchanged commit;
--today is refused on GitHub Actions (GITHUB_ACTIONS = "true").
"""
import argparse
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from tools.gm_live import rates as RT  # noqa: E402

VERSION = "gm_d2_check-5.1.0"   # 5.1.0: mode d6 --prior / --run-attempt, --today refused on Actions (code check M2, S2); 5.0.0: mode "d6" (data entry D6); 4.0.0: mode.txt "probe" = D2 fourth attempt step 1


def run_candidate(label, fetch, ref, today_m, out_dir, fname):
    try:
        m, info = fetch()
        err = None
    except Exception as e:                                       # noqa: BLE001
        m, info, err = {}, None, "%s: %s" % (type(e).__name__, str(e)[:200])
    res = RT.check(m, ref, today_m)
    res.update(candidate=label, error=err, info=info)
    if m:
        RT.write_monthly(os.path.join(out_dir, fname), m)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--ref-gb", required=True)
    ap.add_argument("--ref-ez", default=None)                    # E1 closed (attempt 2); accepted, not used
    ap.add_argument("--today", default=None)
    ap.add_argument("--mode", default=None, help="check | probe | d6 (default: mode.txt when run as a script, else check)")
    ap.add_argument("--ref-branch", default="macro-data-pin-264d0a2", help="mode d6: printed")
    ap.add_argument("--ref-commit", default=None, help="mode d6: printed")
    ap.add_argument("--prior", default=None, help="mode d6: d6/ folder of branch gm-d2-check (earlier runs, read only)")
    ap.add_argument("--run-attempt", default=None, help="mode d6: GitHub's run attempt (refused unless 1)")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    mode_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mode.txt")
    mode = open(mode_file).read().strip() if os.path.exists(mode_file) and argv is None else "check"
    if a.mode:
        mode = a.mode
    if mode == "d6":                                             # data entry D6 (6cd2b93): the one check run
        from tools.gm_d2_check import d6_check
        in_actions = os.environ.get("GITHUB_ACTIONS") == "true"
        today6 = dt.date.fromisoformat(a.today) if a.today and not in_actions else None   # S2: refused below on Actions
        attempt = a.run_attempt if a.run_attempt is not None else os.environ.get("GITHUB_RUN_ATTEMPT")
        return d6_check.run(a.out, a.ref_gb, today6, ref_branch=a.ref_branch, ref_commit=a.ref_commit,
                            prior_dir=a.prior, run_attempt=attempt, in_actions=in_actions, today_flag=bool(a.today))
    if mode == "probe":                                          # fourth attempt, step 1: names only
        from tools.gm_d2_check import d2_probe
        return d2_probe.probe(a.out)
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    tm = today.strftime("%Y-%m")
    ref_gb = RT.read_monthly(a.ref_gb)
    c = run_candidate("D2 (c) BoE OIS (SONIA) spot curve, short end, 3 months (definition departure; user decides)",
                      RT.boe_ois, ref_gb, tm, a.out, "cand_gb_ois3m.csv")
    if c["pass"] and not c["overlap_months"]:
        c["verdict"] = "LISTED (no overlap up to 2010-12; departs from the definition, so not accepted on definition)"
        c["pass"] = False
    d = run_candidate("D2 (d) DMO Treasury bill tenders, 3-month average yield, monthly mean", RT.dmo_tbill, ref_gb, tm,
                      a.out, RT.DMO_FILE)
    if d["rows"] and not RT.full_read(RT.read_monthly(os.path.join(a.out, RT.DMO_FILE))):
        d["verdict"] = "FAIL (not read in full: no tender month up to %s in the download)" % RT.OVERLAP_END
        d["pass"] = False
    if d["pass"]:
        d2v = "PASS: " + d["candidate"] + " (meets the definition; adopted as registered, item 3)"
    elif c["pass"]:
        d2v = ("NOT ADOPTED: (d) %s; (c) passes the check but departs from 7.10 item 2's definition, so it needs the "
               "7.14 item 6 procedure and the user's yes; the fallback (item 4) is in force meanwhile" % d["verdict"])
    else:
        d2v = "FAIL (no candidate passed): the registered fallback (item 4) is in force"
    res = {"tool": VERSION, "attempt": 3, "run_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
           "ref_gb_last": max(ref_gb) if ref_gb else None, "D2": [c, d], "D2_verdict": d2v}
    with open(os.path.join(a.out, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)

    def line(r):
        return ("- %s: %s | rows %d, last %s | overlap to %s: %d months (%s..%s), mean abs diff %s, largest %s%s" % (
            r["candidate"], r["verdict"], r["rows"], r["last_observation"], RT.OVERLAP_END, r["overlap_months"],
            r["overlap_first"], r["overlap_last"], "%.3f" % r["mean_abs_diff"] if r["mean_abs_diff"] is not None else
            "n/a", "%.3f" % r["max_abs_diff"] if r["max_abs_diff"] is not None else "n/a",
            "; error: " + r["error"] if r["error"] else ""))

    def src(r):
        return "  - source: " + json.dumps(r.get("info"), default=str)[:1500]
    L = ["# 3-month rate replacements: one-off check (D2, third attempt)", "",
         "Run %s UTC by %s. Registered in gm/CHANGES.md (d35c35a: D2 third attempt, BEFORE any of these data is read)."
         % (res["run_utc"], VERSION), "", "## D2 (UK): %s" % d2v, "", line(c), src(c), line(d), src(d),
         "- reference IR3TIB01GBM156N last month: %s" % res["ref_gb_last"], "",
         "No 2011+ statistic is printed. Earlier attempts: gm/CHANGES.md (A9; attempt 2 incl. E1 PASS).", ""]
    open(os.path.join(a.out, "status.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
