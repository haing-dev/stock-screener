"""Which days are scan days (registration 24.1): the ONE function for the engine and the judgment round (merge
round 2, item 10). The panel names its scan days by the last trading day on or before the 15th and the month's last
day (triage/panel.py scan_grid); the grid is kept in cache/tri/grid.json.gz as [{"ym", "d", "e"}]. A desk's scans are
the panel's month-end scan days: the grid's days after the 15th of their month.

  read_grid(path)            the grid file as [{"ym", "d", "e"}] in order of d ([] when the file is not there)
  month_end_scans(grid)      the panel's month-end scan days, in order
  is_month_end(day, grid)    True when the day is one of them
"""
import os

VERSION = "days-1.0.0"


def read_grid(path):
    if not path or not os.path.exists(path):
        return []
    from qs.backtest_support import read_json
    raw = read_json(path) or []
    return sorted(({k: g[k] for k in ("ym", "d", "e")} for g in raw), key=lambda g: g["d"])


def month_end_scans(grid):
    return [g["d"] for g in grid if int(g["d"][8:10]) > 15]


def is_month_end(day, grid):
    return isinstance(day, str) and day in month_end_scans(grid)
