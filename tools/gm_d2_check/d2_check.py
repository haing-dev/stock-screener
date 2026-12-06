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
Writes OUT_DIR/status.md, result.json and the candidates' monthly files. Exit 0 whatever the verdicts.
"""
import argparse
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from tools.gm_live import rates as RT  # noqa: E402

VERSION = "gm_d2_check-2.0.0"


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
    ap.add_argument("--ref-ez", required=True)
    ap.add_argument("--today", default=None)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    tm = today.strftime("%Y-%m")
    ref_gb, ref_ez = RT.read_monthly(a.ref_gb), RT.read_monthly(a.ref_ez)

    def oecd(area):
        def f():
            m, listed = RT.parse_oecd(RT.get(RT.oecd_url(area)))
            return m, {"area": area, "series": listed, "url": RT.oecd_url(area)}
        return f

    def boe():
        m = RT.parse_boe(RT.get(RT.boe_url("IUDBEDR")), "IUDBEDR")
        return m, {"url": RT.boe_url("IUDBEDR")}
    gb = [run_candidate("D2 (a) OECD SDMX GBR IR3TIB", oecd("GBR"), ref_gb, tm, a.out, "cand_gb_oecd.csv")]
    gb.append(run_candidate("D2 (b) BoE Bank Rate IUDBEDR monthly mean (definition departure; user decides)", boe, ref_gb,
                            tm, a.out, "cand_gb_bankrate.csv"))
    ez = []
    for area in RT.EURO_AREAS:
        r = run_candidate("E1 OECD SDMX %s IR3TIB" % area, oecd(area), ref_ez, tm, a.out, "cand_ez_%s.csv" % area)
        ez.append(r)
        if r["rows"]:
            break                                                # entry item 3: the first code that returns data
    d2v = ("PASS: " + gb[0]["candidate"]) if gb[0]["pass"] else (
        "NOT ADOPTED: (a) %s; (b) passes the check but departs from 7.10 item 2's definition, so it needs the user's yes"
        % gb[0]["verdict"] if gb[1]["pass"] else "FAIL (no candidate passed)")
    res = {"tool": VERSION, "run_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
           "ref_gb_last": max(ref_gb) if ref_gb else None, "ref_ez_last": max(ref_ez) if ref_ez else None,
           "D2": gb, "E1": ez,
           "D2_verdict": d2v,
           "E1_verdict": ("PASS: " + ez[-1]["candidate"]) if ez and ez[-1]["pass"] else "FAIL"}
    with open(os.path.join(a.out, "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)

    def line(r):
        return ("- %s: %s | rows %d, last %s | overlap to %s: %d months (%s..%s), mean abs diff %s, largest %s%s" % (
            r["candidate"], r["verdict"], r["rows"], r["last_observation"], RT.OVERLAP_END, r["overlap_months"],
            r["overlap_first"], r["overlap_last"], "%.3f" % r["mean_abs_diff"] if r["mean_abs_diff"] is not None else
            "n/a", "%.3f" % r["max_abs_diff"] if r["max_abs_diff"] is not None else "n/a",
            "; error: " + r["error"] if r["error"] else "") +
            ("; series returned: %s" % r["info"]["series"] if r.get("info") and r["info"].get("series") else ""))
    L = ["# 3-month rate replacements: one-off check", "",
         "Run %s UTC by %s. Registered in gm/CHANGES.md (648a70c amendment A9; 21872fd)." % (res["run_utc"], VERSION),
         "", "## D2 (UK): %s" % res["D2_verdict"], ""] + [line(r) for r in gb] + [
         "- reference IR3TIB01GBM156N last month: %s" % res["ref_gb_last"], "",
         "## E1 (euro area): %s" % res["E1_verdict"], ""] + [line(r) for r in ez] + [
         "- reference IR3TIB01EZM156N last month: %s" % res["ref_ez_last"], ""]
    open(os.path.join(a.out, "status.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
