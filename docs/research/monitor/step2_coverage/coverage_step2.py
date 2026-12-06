"""Step 2 evidence (monitor-1.0.0): how far back each board indicator is scored in real time, before and after the
history repair. Same method as docs/research/monitor/review_2026-12-04/coverage.py: dates and counts only, no rule, no
return statistic. 'Before' = Macro Compass 5.0.2's 43 indicators (that script, unchanged); 'after' = the 85 registered
board indicators (macro/monitor), classes A and B counted as real time, C and L listed apart.

Run from the repo root (RAW = the branch macro-data extracted, as for the review script):
  python3 docs/research/monitor/review_2026-12-04/coverage.py RAW
  python3 docs/research/monitor/step2_coverage/coverage_step2.py RAW
"""
import json
import os
import sys
import warnings

import pandas as pd

sys.path.insert(0, os.getcwd())
warnings.filterwarnings("ignore")
from macro.monitor import board as B, registry as R  # noqa: E402

CUTS = (1975, 1990, 2000, 2010, 2020)


def table(raw):
    res = B.compute(raw)
    V, S = res["values"], res["scores"]
    rows = []
    for i in R.INDICATORS:
        v, s = V[i["id"]].dropna(), S[i["id"]].dropna()
        rows.append((i["group"], i["id"], i["cls"], str(v.index[0]) if len(v) else "-", str(s.index[0]) if len(s) else "-",
                     len(s), "no data in this store" if not len(v) else ""))
    return res, pd.DataFrame(rows, columns=["group", "indicator", "class", "value_from", "scored_from", "scored_months",
                                            "note"])


def main(raw):
    man = json.load(open(os.path.join(raw, "manifest.json")))
    res, df = table(raw)
    print("monitor %s | data fetched %s | grid from %s | as of %s" % (R.VERSION, man["fetched"], R.GRID_START,
                                                                      res["store"].asof.date()))
    print(df.to_string(index=False))
    y = pd.to_numeric(df["scored_from"].str[:4], errors="coerce")
    rt = df["class"].isin(["A", "B"]) & (df["indicator"] != "calendar")
    print("\nscored in real time (classes A and B; calendar is not ranked):")
    for c in CUTS:
        print("  by %d: %d of %d (all classes: %d of %d)" % (c, int(((y <= c) & rt).sum()), int(rt.sum()),
                                                          int((y <= c).sum()), len(df)))
    print("\nby group (A and B): indicators | scored by 1975 | 1990 | 2000 | no data in this store")
    for g in R.GROUP_IDS:
        d = df[(df["group"] == g)]
        r = d[d["class"].isin(["A", "B"]) & (d["indicator"] != "calendar")]
        yy = pd.to_numeric(r["scored_from"].str[:4], errors="coerce")
        miss = ", ".join(d[d["note"] != ""]["indicator"]) or "-"
        print("  %-10s %2d | %2d | %2d | %2d | %s" % (g, len(r), int((yy <= 1975).sum()), int((yy <= 1990).sum()),
                                                    int((yy <= 2000).sum()), miss))
    print("\nclass C (shown only): %s" % ", ".join(df[df["class"] == "C"]["indicator"]))
    print("class L (LSEG fifths from the user's PC): %s" % ", ".join(df[df["class"] == "L"]["indicator"]))


if __name__ == "__main__":
    main(sys.argv[1])
