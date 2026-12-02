"""Parse the PC job report tools/bbgq/results/gm_repairs_v1.txt into gm/site_data/repairs_pc.json for the site.
Copies printed figures only (no new computation). Refuses a report without 'REPAIRS JOB DONE' or with a STOP /
NOT COMPLETED line.      python3 tools/gm_repairs/pc_results.py"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT = os.path.join(ROOT, "tools", "bbgq", "results", "gm_repairs_v1.txt")
OUT = os.path.join(ROOT, "gm", "site_data", "repairs_pc.json")


def parse(path=REPORT):
    L = open(path, encoding="utf-8").read().splitlines()
    if "REPAIRS JOB DONE" not in L or any(x.startswith("STOP") or "NOT COMPLETED" in x for x in L):
        raise SystemExit("report not complete")
    J = {"report": os.path.relpath(path, ROOT), "report_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
         "r17": {"design": {}, "holdout": {}}, "scaler": {}, "r05": [], "r05_synth": [], "r27": [], "r33": []}
    for x in L:
        m = re.match(r"R17 \| (design|holdout) \| (trend|carry|econ|value|caps|costs) \| mean ([+-][\d.]+) %/yr \| "
                     r"Sharpe contribution ([+-][\d.]+)(?: \| own Sharpe (-?[\d.]+))?", x)
        if m:
            J["r17"][m[1]][m[2]] = {"mean": float(m[3]), "contrib": float(m[4]),
                                    "own": float(m[5]) if m[5] else None}
        m = re.match(r"R17 \| (design|holdout) [\d.-]+ \| months \d+ \| book net Sharpe ([\d.]+)", x)
        if m:
            J["r17"][m[1]]["book"] = float(m[2])
        m = re.match(r"R17 SCALER \| book scaler s \(decision months\) \| ([^|]+) \| months \d+ \| mean ([\d.]+)", x)
        if m:
            J["scaler"][m[1].strip()] = float(m[2])
        m = re.match(r"R05 \| (registered form|Value-out form)[^|]*\| (\w+) \| n \d+[^|]*\| max fall ([+-][\d.]+) pts, "
                     r"worst month ([+-][\d.]+) pts \|.*\| breach: ([^|]+) \|.*\| ([^|]+)$", x)
        if m:
            J["r05"].append({"form": m[1], "part": m[2], "fall": float(m[3]), "month": float(m[4]),
                             "breach": m[5].strip(), "word": m[6].strip()})
        m = re.match(r"R05 SYNTH \| (\S+) \| tested part true Sharpe ([\d.]+) \| 3-part form[^:]*: fail ([\d.]+).*"
                     r"2-part form[^:]*: fail ([\d.]+)", x)
        if m:
            J["r05_synth"].append({"label": m[1], "sharpe": float(m[2]), "fail3": float(m[3]), "fail2": float(m[4])})
        m = re.match(r"R21 \|.*challenger Sharpe ([\d.]+) \(189\), A2-final ([\d.]+)", x)
        if m:
            J["r21"] = {"challenger": float(m[1]), "book": float(m[2])}
        m = re.match(r"R27 \| ([^|]+) \| markets removed (\d+) .*holdout Sharpe ([\d.]+) \(189\) vs full ([\d.]+)", x)
        if m:
            J["r27"].append({"group": m[1].strip(), "n": int(m[2]), "holdout": float(m[3]), "full": float(m[4])})
        m = re.match(r"R33 \| (trend|carry|value) \| engine Sharpe (-?[\d.]+).*rebuild Sharpe (-?[\d.]+).*correlation "
                     r"([\d.]+)", x)
        if m:
            J["r33"].append({"part": m[1], "engine": float(m[2]), "rebuild": float(m[3]), "corr": float(m[4])})
        m = re.match(r"R18 TOTAL \| (design|holdout) \| commodity markets (\d+) \| with an interior missing month (\d+) \| "
                     r"interior missing market-months (\d+) of (\d+)", x)
        if m:
            J.setdefault("r18", {})[m[1]] = {"markets": int(m[2]), "with_gap": int(m[3]), "missing": int(m[4]),
                                             "of": int(m[5])}
    return J


if __name__ == "__main__":
    J = parse()
    with open(OUT, "w") as f:
        json.dump(J, f, indent=1)
    print(json.dumps({k: (v if k in ("r17", "r21", "r18", "scaler") else len(v) if isinstance(v, list) else v)
                      for k, v in J.items()}, indent=1)[:3000])
    sys.exit(0)
