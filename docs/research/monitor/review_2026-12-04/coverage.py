"""Review evidence for the monitor plan (2026-12-04). No rule, no return statistic: dates and counts only.

How far back can each Macro Compass indicator (macro/registry.py 5.0.2) be scored in real time?
A score needs 10 years of the indicator's own first-published history (registry SETTINGS score_min_years).

Run from the repo root:
  mkdir RAW && git archive origin/macro-data | tar -x -C RAW
  python3 docs/research/monitor/review_2026-12-04/coverage.py RAW
"""
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.getcwd())
from macro import engine as E, registry as R  # noqa: E402


def main(raw):
    E.RAW = raw
    man = json.load(open(os.path.join(raw, "manifest.json")))
    grid = E.month_grid(pd.Timestamp(man["fetched"][:10]))
    rets, src, mkt = E.build_returns(grid)
    grid = grid[grid <= mkt.last_valid_index()]
    rets, mkt = rets.reindex(grid), mkt.reindex(grid)
    ind, _ = E.calc_all(grid, rets, mkt)
    sc = E.scores(ind)
    rows = []
    for i in R.INDICATORS:
        v, s = ind[i["id"]].dropna(), sc[i["id"]].dropna()
        rows.append((i["pillar"], i["id"], str(v.index[0]) if len(v) else "-", str(s.index[0]) if len(s) else "-", len(s)))
    df = pd.DataFrame(rows, columns=["group", "indicator", "value_from", "scored_from", "scored_months"])
    print("data fetched %s | first-published values: %s | grid ends %s" % (man["fetched"], man.get("fred_key"), grid[-1]))
    print(df.to_string(index=False))
    y = pd.to_numeric(df["scored_from"].str[:4], errors="coerce")
    for cut in (1975, 1990, 2000, 2010, 2020):
        print("scored in real time by %d: %d of %d" % (cut, int((y <= cut).sum()), len(df)))
    for g, d in df.groupby("group", sort=False):
        yy = pd.to_numeric(d["scored_from"].str[:4], errors="coerce")
        print("%-10s indicators %d | scored by 1975: %d | by 2000: %d" % (g, len(d), int((yy <= 1975).sum()), int((yy <= 2000).sum())))
    fr = {k: v["rows"] for k, v in man.get("series", {}).items() if v.get("how") == "first release"}
    print("first-published files (rows):", fr)


if __name__ == "__main__":
    main(sys.argv[1])
