"""Scoring series of the menu (MONITOR_PROTOCOL.md 3.2, M4 bullet; 3.12 item 11) and the splice table of both versions.

Level A: US us_stocks, DM non_us, EM em, CASH tbills, CMD commod (menu.csv), HY hy (targets.csv) from 1985-02;
T10 / T20: the fund (IEF / TLT) from its first full month (fund_start.json); before it, par bonds priced with the existing
function macro.monitor.situations.inputs.par_monthly from MONTH-END values of the daily constant-maturity yields
(T10: DGS10, 10-year bond; T20: the DGS20 return where DGS20 has both months, else the DGS30 return, DGS30 priced as a
20-year bond); a month without a month-end yield is missing. GOLD: missing before GLD's first full month (2004-12).
Level B: the sector funds and small caps of menu.csv (French industry stand-ins before the funds, 2.13).
Month-end value of a daily yield = the last observation dated in that month (no carry from an earlier month).

This module builds SERIES ONLY: the splice table prints availability and dates, never a return statistic."""
import json
import os

import numpy as np
import pandas as pd

from . import registry as VR
from ..monitor.situations.inputs import par_monthly


def _frame(path, cut_month=None):
    df = pd.read_csv(path)
    df.index = pd.PeriodIndex(df.pop("month").astype(str), freq="M")
    if cut_month is not None:
        df = df[df.index <= cut_month]
    return df


def month_end_yield(raw, name, grid, cut=None):
    """Last daily observation of each month (no carry), on the grid; the board's Store with its cut."""
    from ..monitor.store import Store
    from ..monitor import registry as MR
    st = Store(raw, MR.GRID_START, cut=cut)
    s = st.series(name)
    if s is None:
        return pd.Series(np.nan, index=grid)
    return st.asof_daily(s, 0, carry=0).v.reindex(grid)


class Series:
    """returns: DataFrame (months x the 21 items) of the part-3 scoring series; part2: the same items as part 2 had
    them (T10 / T20 from FRED monthly averages, GOLD from the monthly-average stand-in, HY from 1980-02); splices: rows
    (item, version, segment, first, last, months)."""

    def __init__(self, sit_dir, raw, cut=None):
        cm = pd.Period(cut, "M") if cut is not None else None
        menu = _frame(os.path.join(sit_dir, "menu.csv"), cm)
        targ = _frame(os.path.join(sit_dir, "targets.csv"), cm)
        fs = json.load(open(os.path.join(sit_dir, "fund_start.json")))
        g = menu.index
        self.grid = g
        last = g[-1]
        self.fund_start = {k: (pd.Period(v, "M") if v and pd.Period(v, "M") <= last else None) for k, v in fs.items()}
        P2, R = {}, {}
        for it, (f, col) in VR.SERIES.items():
            P2[it] = (menu if f == "menu" else targ)[col].reindex(g).astype(float)
        self.splices = []
        # T10, T20 before the funds: par bonds from month-end daily yields
        y10 = month_end_yield(raw, "DGS10", g, cut)
        y20 = month_end_yield(raw, "DGS20", g, cut)
        y30 = month_end_yield(raw, "DGS30", g, cut)
        p10 = par_monthly(y10, 10)
        r20, r30 = par_monthly(y20, 20), par_monthly(y30, 20)
        p20 = r20.where(r20.notna(), r30)
        for it, par, label in (("T10", p10, "10-year par bond from month-end DGS10"),
                               ("T20", p20, "20-year par bond from month-end DGS20 (DGS30 where DGS20 lacks a month)")):
            fsm = self.fund_start.get(VR.FUND_KEY[it])
            fund = P2[it].where(g >= fsm) if fsm is not None else pd.Series(np.nan, index=g)
            pre = par.where(g < fsm) if fsm is not None else par.copy()
            R[it] = pre.where(g < fsm, fund) if fsm is not None else pre
            self._seg(it, "part 3", label + " (before the fund)", pre)
            if it == "T20":
                self._seg(it, "part 3", "  of which the DGS20 return", r20.where(g < fsm) if fsm is not None else r20)
                self._seg(it, "part 3", "  of which the DGS30 return (DGS20 lacks a month)",
                          (r30.where(r20.isna())).where(g < fsm) if fsm is not None else r30.where(r20.isna()))
            self._seg(it, "part 3", {"T10": "IEF", "T20": "TLT"}[it] + " (fund, from its first full month)", fund)
        gold_first = pd.Period(VR.GOLD_FIRST, "M")
        R["GOLD"] = P2["GOLD"].where(g >= gold_first)
        hy_first = pd.Period(VR.HY_FIRST, "M")
        R["HY"] = P2["HY"].where(g >= hy_first)
        for it in VR.SERIES:
            if it not in R:
                R[it] = P2[it]
        self.returns = pd.DataFrame({it: R[it] for it in VR.LEVEL_A + VR.LEVEL_B}, index=g)
        self.part2 = pd.DataFrame({it: P2[it] for it in VR.LEVEL_A + VR.LEVEL_B}, index=g)
        # splice rows for the other items (availability only)
        self._seg("GOLD", "part 3", "GLD only (missing before %s)" % VR.GOLD_FIRST, R["GOLD"])
        self._seg("HY", "part 3", "targets hy from %s (VWEHX monthly file, then HYG)" % VR.HY_FIRST, R["HY"])
        ff = fs
        for it in VR.LEVEL_A + VR.LEVEL_B:
            f, col = VR.SERIES[it]
            fsm = self.fund_start.get(col) if col in fs else None
            if it not in ("T10", "T20", "GOLD", "HY"):
                if fsm is not None:
                    self._seg(it, "part 3 = part 2", "stand-in before the fund (%s %s)" % (f, col), P2[it].where(g < fsm))
                    self._seg(it, "part 3 = part 2", "fund from %s" % fsm, P2[it].where(g >= fsm))
                else:
                    self._seg(it, "part 3 = part 2", "%s %s" % (f, col), P2[it])
            self._seg(it, "part 2", "%s %s as stored (2.5 / 2.13)" % (f, col), P2[it])
        self.notes = [
            "COMM is the French telecom industry (Telcm) before XLC (2018-07): a different business mix.",
            "FIN's stand-in before XLF (1999-01) averages French Banks, Insur, Fin and RlEst; RlEst is also the RE item "
            "before XLRE (2015-11): before 1999 FIN and RE share the RlEst industry.",
            "T10 and T20 before IEF / TLT (2002-08): part 2 prices the par bonds from FRED's MONTHLY AVERAGE yields "
            "(GS10, GS20 / GS30); part 3 from MONTH-END daily yields (DGS10, DGS20 / DGS30).",
            "GOLD before GLD (2004-12): part 2 uses the Macro Compass gold file (monthly averages); part 3 has no GOLD.",
            "HY 1980-02..1985-01: part 2 uses month-end to month-end of VWEHX's daily file (updates once a month); part 3 "
            "scores HY from 1985-02.",
            "fund first months (fund_start.json): %s" % json.dumps(ff)]

    def _seg(self, item, version, label, s):
        s = s.dropna()
        if len(s):
            gaps = int(len(pd.period_range(s.index[0], s.index[-1], freq="M")) - len(s))
            self.splices.append({"item": item, "version": version, "segment": label, "first": str(s.index[0]),
                                 "last": str(s.index[-1]), "months": int(len(s)), "gaps": gaps})
        else:
            self.splices.append({"item": item, "version": version, "segment": label, "first": "", "last": "",
                                 "months": 0, "gaps": 0})

    def availability(self):
        """Per item: first and last month with a return, months, missing months inside (no values)."""
        rows = []
        for it in self.returns.columns:
            s = self.returns[it].dropna()
            if not len(s):
                rows.append({"item": it, "first": "", "last": "", "months": 0, "gaps": 0})
                continue
            n = len(pd.period_range(s.index[0], s.index[-1], freq="M"))
            rows.append({"item": it, "first": str(s.index[0]), "last": str(s.index[-1]), "months": int(len(s)),
                         "gaps": int(n - len(s))})
        return rows

    def splice_table(self):
        L = ["| item | version | segment | first month | last month | months | missing inside |", "|---|---|---|---|---|---|---|"]
        for r in self.splices:
            L.append("| %s | %s | %s | %s | %s | %d | %d |" % (r["item"], r["version"], r["segment"], r["first"],
                                                             r["last"], r["months"], r["gaps"]))
        return "\n".join(L)
