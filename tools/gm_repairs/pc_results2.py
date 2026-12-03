"""Parse the PC job report tools/bbgq/results/gm_repairs_v2.txt into gm/site_data/repairs_pc2.json for the site.
Copies printed figures only (no new computation). Refuses a report without 'REPAIRS2 JOB DONE' or with a STOP /
NOT COMPLETED line.      python3 tools/gm_repairs/pc_results2.py"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT = os.path.join(ROOT, "tools", "bbgq", "results", "gm_repairs_v2.txt")
OUT = os.path.join(ROOT, "gm", "site_data", "repairs_pc2.json")
SH = r"design [\d.-]+ Sharpe (-?[\d.]+) \(\d+\).*?\| holdout [\d.-]+ Sharpe (-?[\d.]+) \(\d+\)"


def parse(path=REPORT):
    L = open(path, encoding="utf-8").read().splitlines()
    if "REPAIRS2 JOB DONE" not in L or any(x.startswith("STOP") or "NOT COMPLETED" in x for x in L):
        raise SystemExit("report not complete")
    J = {"report": os.path.relpath(path, ROOT), "report_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
         "r13": {}, "r18": {}, "r09": {}, "r10": {"markets": []}}

    def two(m):
        return {"design": float(m[1]), "holdout": float(m[2])}
    for x in L:
        m = re.match(r"R13 \| the A2-final book as run .*?\| " + SH, x)
        if m:
            J["r13"]["as_run"] = two(m)
        m = re.match(r"R13 \| form \((a|b|c)\) .*?\| " + SH, x)
        if m:
            J["r13"][m[1]] = {"design": float(m[2]), "holdout": float(m[3])}
        m = re.match(r"R18 \| the A2-final book .*on the filled panel.*?\| " + SH, x)
        if m:
            J["r18"]["book"] = two(m)
        m = re.match(r"R18 CLASS \| all commodity markets \| bars filled: design (\d+), holdout (\d+) \| panel return "
                     r"months gained: design (\d+), holdout (\d+) \| interior missing market-months[^:]*: design (\d+) -> "
                     r"(\d+), holdout (\d+) -> (\d+)", x)
        if m:
            g = [int(v) for v in m.groups()]
            J["r18"].update(filled={"design": g[0], "holdout": g[1]}, gained={"design": g[2], "holdout": g[3]},
                            missing_before={"design": g[4], "holdout": g[6]},
                            missing_after={"design": g[5], "holdout": g[7]})
        m = re.match(r"R09 \| the A2-final book, US CPI (as registered|with the card-inputs break rule).*?\| " + SH, x)
        if m:
            J["r09"]["registered" if m[1] == "as registered" else "card_rule"] = {"design": float(m[2]),
                                                                                   "holdout": float(m[3])}
        m = re.match(r"R09 \| Economic trend alone, US CPI (registered|card_rule) \| design (-?[\d.]+) \(\d+\) \(unchanged "
                     r"panel (-?[\d.]+) \(\d+\)\) \| holdout (-?[\d.]+) \(\d+\) \(unchanged panel (-?[\d.]+)", x)
        if m:
            J["r09"]["econ_" + m[1]] = {"design": float(m[2]), "design_before": float(m[3]), "holdout": float(m[4]),
                                        "holdout_before": float(m[5])}
        m = re.match(r"R10 \| (cm_\w+) \((\w+)\) \| overlapping months (\d+) \| correlation ([\d.]+) \| mean absolute "
                     r"difference ([\d.]+) points per month \|.*\| free data doubtful: (yes|no)", x)
        if m:
            J["r10"]["markets"].append({"market": m[1], "root": m[2], "months": int(m[3]), "corr": float(m[4]),
                                        "mad": float(m[5]), "doubtful": m[6] == "yes"})
        m = re.match(r"R10 SUMMARY \| markets with >= 60 overlapping months (\d+) \| correlation median ([\d.]+), worst "
                     r"([\d.]+) \((\w+)\) \| mean absolute difference median ([\d.]+), worst ([\d.]+) \((\w+)\)[^|]*\| "
                     r"'free data doubtful' (\d+)", x)
        if m:
            J["r10"].update(n=int(m[1]), corr_median=float(m[2]), corr_worst=float(m[3]), corr_worst_market=m[4],
                            mad_median=float(m[5]), mad_worst=float(m[6]), doubtful=int(m[8]))
        m = re.match(r"ALL \| .*?\| " + SH, x)
        if m:
            J["all"] = two(m)
    need = [J["r13"].get(k) for k in ("as_run", "a", "b", "c")] + [J["r18"].get("book"), J["r18"].get("missing_after"),
                                                                    J["r09"].get("card_rule"), J["r10"].get("n"),
                                                                    J.get("all")]
    if any(v is None for v in need) or len(J["r10"]["markets"]) != J["r10"]["n"]:
        raise SystemExit("a registered line was not found in the report")
    return J


if __name__ == "__main__":
    J = parse()
    with open(OUT, "w") as f:
        json.dump(J, f, indent=1)
    print(json.dumps({k: v for k, v in J.items() if k != "r10"}, indent=1))
    print({k: v for k, v in J["r10"].items() if k != "markets"}, [m["market"] for m in J["r10"]["markets"] if m["doubtful"]])
    sys.exit(0)
