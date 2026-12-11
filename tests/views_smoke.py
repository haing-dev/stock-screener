"""Smoke test of the view system (macro/views, MONITOR_PROTOCOL.md part 3, monitor-2.0.0; 3.11 step 2).

Synthetic data everywhere except (a-real): the truncation test on the REAL pinned inputs (board history, raw store,
series cut at the monitor's eight dates), which reads only readings and stances, never an outcome. It runs when the
pinned commits are reachable in this git repository (fetch the branches macro-data, monitor-data-2026-12-07 and
situations-inputs); otherwise it prints SKIP. Prints PASS / FAIL lines and VIEWS SMOKE OK when every check passes.

    python3 tests/views_smoke.py            (VIEWS_SMOKE_REAL=0 skips the real-data truncation)"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from macro.views import VERSION, inputs as IN, ledger as LG, registry as VR, score as SC, stance as ST  # noqa: E402
from macro.views import dials as DL, forecast as FC, paper as PA  # noqa: E402
from macro.monitor import registry as MR  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (" (%s)" % (detail,) if (detail is not None and str(detail) != "")
                                                   else ""))
    if not cond:
        fails.append(name)


print("views smoke, %s" % VERSION)
MONTHS = pd.period_range("1950-01", "2026-11", freq="M")


# ====================================================================== (g) registry = protocol table
def protocol_table():
    txt = open(os.path.join(ROOT, "docs", "research", "monitor", "MONITOR_PROTOCOL.md")).read().split("\n")
    s = txt.index("| View | Source, date | Level | Rule |")
    rows = {}
    for ln in txt[s + 2:]:
        if not ln.startswith("| V"):
            break
        c = [x.strip() for x in ln.strip().strip("|").split(" | ")]
        rows[c[0].split()[0]] = {"name": c[0], "source": c[1], "level": c[2], "rule": c[3]}
    return rows


ITEMS_RE = "|".join(sorted(VR.LEVEL_A + VR.LEVEL_B, key=len, reverse=True))
TILT_RE = re.compile(r"((?:\b(?:%s)\b )+)([+-]\d)(?!\d|\.\d)" % ITEMS_RE)


def parse_tilts(text):
    out = []
    for m in TILT_RE.finditer(text):
        for it in m.group(1).split():
            out.append((it, int(m.group(2))))
    return out


tab = protocol_table()
check("(g) protocol table has the seventeen views in registry order", list(tab) == VR.VIEW_IDS, list(tab))
for vid in VR.VIEW_IDS:
    v, row = VR.BY_ID[vid], tab.get(vid, {})
    rule = row.get("rule", "")
    ok_lv = [x.strip() for x in row.get("level", "").split(",")] == v["levels"]
    date_ok = (v["date"] in row.get("source", "")) if v["date"] else row.get("source", "").rstrip().endswith("none")
    used, bad = [], []
    for s in v["subrules"]:
        for bn, b in s["branches"].items():
            if b["frag"] not in rule:
                bad.append("fragment not in cell: %s" % b["frag"][:50])
                continue
            if s["kind"] in ("v08a_item", "v08b"):
                continue
            if b["frag"].endswith("the reverse"):
                hi = dict(parse_tilts(s["branches"]["high"]["frag"]))
                want = {k: -x for k, x in hi.items()}
            else:
                want = dict(parse_tilts(b["frag"]))
            if want != b["tilts"]:
                bad.append("%s %s: registry %s vs protocol %s" % (s["id"], bn, b["tilts"], want))
            if b["frag"] not in used:
                used.append(b["frag"])
        if s["text"].split(" (")[0][:40] not in rule and not s["text"].startswith("every situation"):
            bad.append("sub-rule sentence not in cell: %s" % s["text"][:50])
    if vid not in ("V08a", "V08b"):
        cov = sorted(t for f in used for t in parse_tilts(f))
        cell = sorted(parse_tilts(rule))
        if cov != cell:
            bad.append("fragments cover %d tilts, cell has %d" % (len(cov), len(cell)))
    else:
        consts = {"V08a": ["10 month-ends", "all 10 needed", "more than half"],
                  "V08b": ["6-month", "at least 8 needed", "3 highest +1", "3 lowest -1", "SMALL no stance"]}[vid]
        bad += ["constant not in cell: %s" % c for c in consts if c not in rule]
        if vid == "V08a" and v["cash_text"] not in rule:
            bad.append("CASH line not in cell")
    check("(g) %s: levels, date, every fragment in the cell, tilts = protocol, full coverage" % vid,
          ok_lv and date_ok and not bad, "; ".join(bad[:3]) + ("" if ok_lv else " levels") + ("" if date_ok else " date"))
# (g, S1) thresholds and branch names: every "S(x) >= N" / "S(x) <= N" in a pair fragment equals args hi / lo and names
# the branch it belongs to ('high' / 'low')
THR = re.compile(r"S\((\w+)\) (>=|<=) (\d+)")
bad_thr = []
for v in VR.VIEWS:
    for s_ in v["subrules"]:
        if s_["kind"] != "pair":
            continue
        for bn, b in s_["branches"].items():
            found = THR.findall(b["frag"])
            if len(found) != 1:
                bad_thr.append("%s %s: %d thresholds in fragment" % (s_["id"], bn, len(found)))
                continue
            x, op, num = found[0]
            want_bn, want_n = ("high", s_["args"]["hi"]) if op == ">=" else ("low", s_["args"]["lo"])
            if x != s_["args"]["x"] or bn != want_bn or int(num) != want_n:
                bad_thr.append("%s %s: fragment S(%s) %s %s vs args %s hi %s lo %s" % (
                    s_["id"], bn, x, op, num, s_["args"]["x"], s_["args"]["hi"], s_["args"]["lo"]))
check("(g) pair thresholds and branch names = the fragment text (S1)", not bad_thr, "; ".join(bad_thr[:3]))
check("(g) dated views as M10", VR.DATED == {"V01": "2012-01", "V02": "2004-11", "V03": "2017-01", "V05a": "2018-10",
                                             "V07": "1998-01", "V08a": "2007-03", "V08b": "1999-08", "V12": "2000-03"})
check("(g) tilt sizes within -2..+2 and items on the menu",
      all(abs(x) <= 2 and it in VR.LEVEL_OF for v in VR.VIEWS for s in v["subrules"] for b in s["branches"].values()
          for it, x in b["tilts"].items()))


# ====================================================================== synthetic readings (stances)
def synth_readings(seed=1, months=MONTHS):
    rng = np.random.default_rng(seed)
    T = len(months)
    ids = [i["id"] for i in MR.INDICATORS if i["cls"] != "L"]

    def walk(sd=8.0):
        x = np.clip(50 + np.cumsum(rng.normal(0, sd, T)), 0, 100)
        return np.round(x)
    S = pd.DataFrame({k: walk() for k in ids}, index=months)
    V = pd.DataFrame({k: np.round(rng.normal(0, 2, T), 3) for k in ids}, index=months)
    V["core_cpi"] = np.round(np.abs(rng.normal(4, 3, T)), 3)
    V["y10_12m"] = np.round(rng.normal(0.5, 1.2, T), 3)
    for k, first in (("m2", "1981-02"), ("dollar_12m", "1975-01"), ("aaii", "1987-09")):
        S.loc[S.index < pd.Period(first, "M"), k] = np.nan
    G = pd.DataFrame({g: walk(5) for g in MR.GROUP_IDS}, index=months)
    G.loc[G.index < pd.Period("1960-01", "M")] = np.nan
    spx = pd.Series(100 * np.exp(np.cumsum(rng.normal(0.005, 0.04, T))), index=months)
    FF = pd.Series(np.round(np.clip(5 + np.cumsum(rng.normal(0, 0.3, T)), 0, 20), 2), index=months)
    st = pd.DataFrame({"S%02d" % i: rng.choice([np.nan, 0.0, 1.0], T, p=[0.2, 0.6, 0.2]) for i in range(1, 15)},
                      index=months)
    return IN.Readings(months, S, V, G, spx, FF, st, pd.Period("1975-01", "M"), {"pre1975": "grid"})


def synth_returns(seed=2, months=MONTHS, regimes=False, a=0.01, sd=0.04, p_switch=1 / 24.0):
    rng = np.random.default_rng(seed)
    T = len(months)
    cols = VR.LEVEL_A + VR.LEVEL_B
    mu = np.zeros((T, len(cols)))
    if regimes:
        s = rng.choice([-1.0, 1.0], len(cols))
        for t in range(T):
            flip = rng.random(len(cols)) < p_switch
            s = np.where(flip, -s, s)
            mu[t] = s * a
    r = mu + rng.normal(0.005, sd, (T, len(cols)))
    df = pd.DataFrame(r, index=months, columns=cols)
    df.loc[df.index < pd.Period("1989-07", "M"), "EM"] = np.nan
    df.loc[df.index < pd.Period(VR.HY_FIRST, "M"), "HY"] = np.nan
    df.loc[df.index < pd.Period(VR.GOLD_FIRST, "M"), "GOLD"] = np.nan
    return df, mu


R0 = synth_readings()
ret0, _ = synth_returns()
m0, res0, dl0 = ST.all_views(R0, ret0)
check("synthetic stances computed for every view", set(res0) == set(VR.VIEW_IDS))
check("stances inside -2..+2", all(np.abs(x["stance"]).max() <= 2 for r in res0.values() for x in r["levels"].values()))

# (a-synth) no look-ahead in the stance code: readings and returns after the cut month changed -> nothing up to and
# including the cut month changes; at two cut dates; a planted one-month look-ahead in a board reading must FAIL (S5)
class Planted(IN.Readings):
    """Readings whose S(px) at t secretly reads t + 1 (a planted one-month look-ahead)."""
    px = "baa"

    def S_(self, x, k):
        if x == self.px:
            k = k + 1
            if k >= len(self.months):
                return None
        return IN.Readings.S_(self, x, k)


def synth_trunc(cut, plant=False):
    """-> (differing cells in months <= cut, any later month changed)."""
    out = []
    for perturb in (False, True):
        R = synth_readings()
        kc = R.pos[cut]
        R.S.iloc[kc + 1, R.S.columns.get_loc("baa")] = 99.0           # the month after the cut: spreads wide
        ret = ret0.copy()
        if perturb:
            g = np.random.default_rng(99)
            for df in (R.S, R.V, R.G):
                after = df.index > cut
                df.loc[after] = g.permutation(df.loc[after].values)
            R.S.loc[R.S.index > cut, "baa"] = 0.0                     # ... and tight in the perturbed copy
            R.FF[R.FF.index > cut] = g.permutation(R.FF[R.FF.index > cut].values)
            R.spx[R.spx.index > cut] = R.spx[R.spx.index > cut] * 3
            R.states.loc[R.states.index > cut] = 1.0
            ret.loc[ret.index > cut] = -ret.loc[ret.index > cut] * 5
        cls = Planted if plant else IN.Readings
        R = cls(R.months, R.S, R.V, R.G, R.spx, R.FF, R.states, R.first_board, R.meta)
        out.append(ST.all_views(R, ret))
    (ma, ra, _), (mb, rb, _) = out
    keep = np.asarray(ma <= cut)
    d = sum(int((ra[v]["levels"][L]["stance"][keep] != rb[v]["levels"][L]["stance"][keep]).any(axis=1).sum()) +
            int((ra[v]["levels"][L]["has"][keep] != rb[v]["levels"][L]["has"][keep]).sum())
            for v in ra for L in ra[v]["levels"])
    d += sum(1 for v in ra for sid in ra[v]["subrules"] for j in np.where(keep)[0]
             if ra[v]["subrules"][sid][j] != rb[v]["subrules"][sid][j])
    for L in ("A", "B"):
        d += int((ST.combine_equal(ra, L)["stance"][keep] != ST.combine_equal(rb, L)["stance"][keep]).sum())
    later = any((ra[v]["levels"][L]["stance"][~keep] != rb[v]["levels"][L]["stance"][~keep]).any()
                for v in ra for L in ra[v]["levels"])
    return d, later


for cut in (pd.Period("1987-03", "M"), pd.Period("1999-06", "M")):
    d, later = synth_trunc(cut)
    check("(a-synth) data after %s changed: no dial, sub-rule state, stance or E1 changes up to and including %s"
          % (cut, cut), d == 0, "%d cells" % d)
    check("(a-synth) ... and later months do change at %s (the test can fail)" % cut, later)
    dp, _ = synth_trunc(cut, plant=True)
    check("(a-synth) a planted one-month look-ahead in S(baa) is caught at %s (cut month gated)" % cut, dp > 0,
          "%d cells" % dp)


# ---------------------------------------------------------------------- dials and rule details
class FakeR:
    """Minimal Readings for hand-made cases."""

    def __init__(self, n, S=None, V=None, G=None, FF=None, spx=None):
        self.months = pd.period_range("2000-01", periods=n, freq="M")
        self._S, self._V, self._G = S or {}, V or {}, G or {}
        self._FF, self._spx = FF, spx

    def S_(self, x, k):
        a = self._S.get(x)
        return None if a is None or k < 0 or a[k] is None else a[k]

    def val(self, x, k):
        a = self._V.get(x)
        return None if a is None or k < 0 or a[k] is None else a[k]

    def G_(self, g, k):
        a = self._G.get(g)
        return None if a is None or k < 0 or a[k] is None else a[k]

    def ff(self, k):
        return None if self._FF is None or k < 0 else self._FF[k]

    def spx_(self, k):
        return None if self._spx is None or k < 0 else self._spx[k]


gm = DL.GROWTH_MEMBERS
n = 10
S = {x: [None] * n for x in gm}
S[gm[0]] = [50, 50, 50, 50, 50, 50, 40, 60, 50, 50]
S[gm[1]] = [50, 50, 50, 50, 50, 50, 40, 40, 50, None]
S[gm[2]] = [None] * 6 + [99, 99, 99, 99]          # scored only at t, not at t-6: must not count
G = {"growth": [None, 40, 50, 60, 50, 50, 49, 51, 50, 50]}
fr = FakeR(n, S=S, V={"cpi_speed": [None, 0.1, 0.0, -0.2, 0.0, 0.0, 0.3, 0.0, 0.0, None]}, G=G)
d = DL.dials(fr)
check("dial growth level: <50 strong, >50 weak, exactly 50 keeps the previous level (unread if none)",
      d["growth_level"] == [None, "strong", "strong", "weak", "weak", "weak", "strong", "weak", "weak", "weak"],
      d["growth_level"])
check("dial growth direction: t vs t-6 over members scored at both, >= 2; equal keeps the previous; < 2 unread",
      d["growth_dir"][6] == "improving" and d["growth_dir"][7] == "improving" and d["growth_dir"][8] == "improving"
      and d["growth_dir"][9] is None and d["growth_members_n"][6] == 2, d["growth_dir"])
check("dial inflation direction from val(cpi_speed); 0 keeps the previous; unread if none",
      d["infl_dir"] == [None, "rising", "rising", "falling", "falling", "falling", "rising", "rising", "rising", None],
      d["infl_dir"])

# V04 R2: 'at least two of the warnings that can be read'; FF differences rounded (0.25 exactly)
c = ST.Ctx.__new__(ST.Ctx)
c.R = FakeR(30, V={"curve": [-0.1] * 30, "baa_speed": [0.2] * 30, "m2": [None] * 30},
            FF=[1.13] * 12 + [1.38] * 18)
c.dl, c._r = {}, {}
s_r2 = VR.BY_ID["V04"]["subrules"][1]
r = [ST._r2(c, s_r2, k) for k in range(30)]
check("V04 R2: FF +0.25 exactly (1.13 -> 1.38, rounded difference) with two readable warnings both on -> on",
      r[12] == (True, "on") and r[11] == (False, None) and r[24] == (True, None), str(r[10:14] + r[24:25]))
c.R = FakeR(30, V={"curve": [None] * 30, "baa_speed": [0.2] * 30, "m2": [None] * 30}, FF=[1.0] * 30)
check("V04 R2: fewer than two readable warnings -> unread", ST._r2(c, s_r2, 20) == (False, None))
path = ST.subrule_path(type("C", (), {"R": FakeR(40, V={"oil_12m": [1] * 40, "dollar_12m": [1] * 40},
                                                    FF=[1.0] * 20 + [2.0] * 5 + [0.5] * 15), "dl": {}, "_r": {}})(),
                       VR.BY_ID["V04"]["subrules"][0], list(range(40)))
check("V04 R1 tail: read only when the 13 months t-12..t are all read; on until 12 months after the last on month",
      path[23] is None and path[24] == "on" and path[36] == "on" and path[37] == "off", str(path[20:40]))

# S1 hand cases at the edges of the written rules (V06, V09 oil, V11, V14 R2, V04 R3 / R4)
def cx(**kw):
    c_ = ST.Ctx.__new__(ST.Ctx)
    c_.R, c_.dl, c_._r = FakeR(30, **kw), {}, {}
    return c_


def sub(vid, sid):
    return next(x for x in VR.BY_ID[vid]["subrules"] if x["id"] == sid)


s06 = sub("V06", "V06.curve")
cv = [0.5] * 30
cv[9] = -0.1                                                  # t - 11 for t = 20
cv12 = [0.5] * 30
cv12[8] = -0.1                                                # t - 12 for t = 20
r06 = [ST._v06(cx(V={"curve": cv}, S={"curve": [50] * 30}), s06, 20),
       ST._v06(cx(V={"curve": cv12}, S={"curve": [33] * 30}), s06, 20),
       ST._v06(cx(V={"curve": cv12}, S={"curve": [34] * 30}), s06, 20)]
check("V06: inverted at t-11 counts, at t-12 not; steep at S(curve) 33, off at 34",
      r06 == [(True, "inverted"), (True, "steep"), (True, None)], str(r06))
s09 = sub("V09", "V09.oil")
r09 = [ST._oil(cx(V={"oil_curve": [0.1] * 30, "oil_12m": [5.0] * 30}), s09, 5),
       ST._oil(cx(V={"oil_curve": [0.1] * 30, "oil_12m": [-5.0] * 30}), s09, 5),
       ST._oil(cx(V={"oil_curve": [-0.1] * 30, "oil_12m": [-5.0] * 30}), s09, 5),
       ST._oil(cx(V={"oil_curve": [0.0] * 30, "oil_12m": [5.0] * 30}), s09, 5)]
check("V09 oil: both > 0 tight, mixed off, both < 0 loose, zero curve off",
      r09 == [(True, "tight"), (True, None), (True, "loose"), (True, None)], str(r09))
s11 = sub("V11", "V11.money")
r11 = [ST._v11(cx(S={"m2": [33] * 30}, V={"fed_gate": [0.99] * 30}), s11, 5),
       ST._v11(cx(S={"m2": [33] * 30}, V={"fed_gate": [1.0] * 30}), s11, 5),
       ST._v11(cx(S={"m2": [34] * 30}, V={"fed_gate": [0.5] * 30}), s11, 5),
       ST._v11(cx(S={"m2": [67] * 30}, V={"fed_gate": [1.0] * 30}), s11, 5),
       ST._v11(cx(S={"m2": [66] * 30}, V={"fed_gate": [2.0] * 30}), s11, 5),
       ST._v11(cx(S={"m2": [67] * 30}, V={"fed_gate": [0.99] * 30}), s11, 5)]
check("V11: S(m2) 33 with fed_gate < 1.0 easy; fed_gate 1.0 or S 34 off; S 67 with fed_gate >= 1.0 tight; 66 off",
      r11 == [(True, "easy"), (True, None), (True, None), (True, "tight"), (True, None), (True, None)], str(r11))
s14 = sub("V14", "V14.R2")
spx = [100.0] * 30
r14 = []
for y, px in ((2.5, 75.0), (2.5, 74.9), (1.5, 100.0), (1.49, 100.0)):
    sp = list(spx)
    sp[20] = px
    r14.append(ST._v14_r2(cx(V={"y10_12m": [y] * 30}, spx=sp), s14, 20))
check("V14 R2: S&P change -25% with y10_12m 2.5 is on (>= -10 x 2.5), -25.1% off; y10_12m 1.5 on, 1.49 off",
      r14 == [(True, "on"), (True, None), (True, "on"), (True, None)], str(r14))
s43, s44 = sub("V04", "V04.R3"), sub("V04", "V04.R4")
ff3 = [2.0] * 27 + [1.75] * 3                                 # FF 0.25 below 3 months earlier at t = 27
r43 = [ST._r3(cx(S={"baa": [49] * 30}, V={"trend": [1.0] * 30}, FF=ff3), s43, 27),
       ST._r3(cx(S={"baa": [50] * 30}, V={"trend": [1.0] * 30}, FF=ff3), s43, 27),
       ST._r3(cx(S={"baa": [49] * 30}, V={"trend": [0.0] * 30}, FF=ff3), s43, 27)]
check("V04 R3: FF -0.25 in 3 months, S(baa) 49 and trend > 0 on; S(baa) 50 off; trend 0 off",
      r43 == [(True, "on"), (True, None), (True, None)], str(r43))
r44 = [ST._r4(cx(V={"core_cpi": [5.0] * 30}, FF=[1.0] * 30), s44, 5),
       ST._r4(cx(V={"core_cpi": [5.01] * 30}, FF=[4.0] * 30), s44, 5),
       ST._r4(cx(V={"core_cpi": [5.01] * 30}, FF=[5.01] * 30), s44, 5)]
check("V04 R4: core CPI 5.0 off, 5.01 with FF below on, FF equal off",
      r44 == [(True, None), (True, "on"), (True, None)], str(r44))

# V08a and V08b on hand-made returns
mm = pd.period_range("2000-01", periods=30, freq="M")
rr = pd.DataFrame(0.001, index=mm, columns=VR.LEVEL_A + VR.LEVEL_B)
rr["US"] = 0.01
rr["DM"] = -0.01
rr.iloc[:20, rr.columns.get_loc("EM")] = np.nan
for j, it in enumerate(VR.SECTORS):
    rr[it] = 0.001 * (j % 4)                      # ties: TECH=MAT=0, FIN=UTIL=0.001, ...
fr8 = FakeR(30)
fr8.months, fr8.pos = mm, {p: k for k, p in enumerate(mm)}
c8 = ST.Ctx.__new__(ST.Ctx)
c8.R, c8.dl, c8.ret = fr8, {}, rr
c8._r = {col: rr[col].values for col in rr.columns}
v8 = ST.view_stances(c8, VR.BY_ID["V08a"], list(range(30)))
A = v8["levels"]["A"]
iU, iD, iE, iC = (VR.LEVEL_A.index(x) for x in ("US", "DM", "EM", "CASH"))
check("V08a: rising level +1, falling -1, needs returns t-8..t (first stance at the 9th return)",
      A["stance"][8, iU] == 1 and A["stance"][8, iD] == -1 and not A["has"][7] and A["has"][8])
check("V08a: EM without 9 returns has no stance (0) until it has them",
      A["stance"][27, iE] == 0 and A["stance"][28, iE] == 1, str(A["stance"][26:29, iE]))
c8._r = {col: -rr[col].abs().values for col in rr.columns}
A2 = ST.view_stances(c8, VR.BY_ID["V08a"], list(range(30)))["levels"]["A"]
check("V08a: CASH +1 only when more than half of the items with a stance are -1",
      A["stance"][10, iC] == 0 and A2["stance"][10, iC] == 1, str((A["stance"][10], A2["stance"][10])))
c8._r = {col: rr[col].values for col in rr.columns}
v8b = ST.view_stances(c8, VR.BY_ID["V08b"], list(range(30)))
Bst = v8b["levels"]["B"]["stance"][10]
exp = {it: 0 for it in VR.LEVEL_B}
order = sorted(VR.SECTORS, key=lambda it: (-(VR.SECTORS.index(it) % 4), VR.LEVEL_B.index(it)))
for it in order[:3]:
    exp[it] = 1
for it in sorted(VR.SECTORS, key=lambda it: ((VR.SECTORS.index(it) % 4), VR.LEVEL_B.index(it)))[:3]:
    exp[it] = -1
check("V08b: top 3 +1, bottom 3 -1, ties to the earlier menu item, SMALL no stance",
      {it: int(Bst[j]) for j, it in enumerate(VR.LEVEL_B)} == exp and Bst[VR.LEVEL_B.index("SMALL")] == 0,
      str({it: int(Bst[j]) for j, it in enumerate(VR.LEVEL_B)}))

# E1 exact cuts
fake = {}
for j, s in enumerate([1, 1, 0, 0, 0]):
    fake["X%d" % j] = {"levels": {"A": {"has": np.array([True]), "stance": np.array([[s] + [0] * 8])}}}
e = ST.combine_equal(fake, "A", views=list(fake))
fake["X2"]["levels"]["A"]["stance"] = np.array([[0] * 9])
fake["X1"]["levels"]["A"]["stance"] = np.array([[0] * 9])
e2_ = ST.combine_equal(fake, "A", views=list(fake))
check("E1: m = 0.2 exactly -> +1; m = 0.1 -> 0; views with stance 0 count (3.12 item 8)",
      e["stance"][0, 0] == 1 and abs(e["m"][0, 0] - 0.2) < 1e-12 and e2_["stance"][0, 0] == 0 and e2_["n_views"][0] == 5)


# ====================================================================== (c) a standing stance scores exactly 0
U4 = np.array([[1.0], [1.0], [0.0], [-1.0]])
p4 = SC.Parts(U4, np.ones((4, 1)))
e4 = p4.edge(np.ones(4))[0]
check("(c) worked example of 3.6: always +1, above / above / equal / below: right 2.5, base 0.625, edge 0",
      p4.counts(np.ones(4))["right"] == 2.5 and abs(p4.ehp.sum() / 4 - 0.625) < 1e-15 and abs(e4) < 1e-15, e4)
# the same example built from returns (5 items, US is the median in month 3)
mm4 = pd.period_range("2001-01", periods=30, freq="M")
r4 = pd.DataFrame(np.nan, index=mm4, columns=VR.LEVEL_A + VR.LEVEL_B)
for it in ("US", "DM", "T10", "CASH", "CMD"):
    r4[it] = 0.0
starts = [0, 6, 12, 18]
pat = [(0.05, [0.01, 0.0, -0.01, 0.02]), (0.04, [0.01, 0.0, -0.01, 0.02]), (0.0, [0.01, -0.02, -0.01, 0.02]),
       (-0.05, [0.01, 0.0, -0.01, 0.02])]
for t, (us, oth) in zip(starts, pat):
    r4.iloc[t + 1, r4.columns.get_loc("US")] = us
    for it, x in zip(("DM", "T10", "CASH", "CMD"), oth):
        r4.iloc[t + 1, r4.columns.get_loc(it)] = x
U, Rw, M = SC.outcome(r4, "A", 6)
u_us = U["US"].iloc[starts].values
st4 = np.zeros((4, 9))
st4[:, 0] = 1
pp = SC.Parts(U.iloc[starts].values, st4)
check("(c) worked example from returns: U_US = +1, +1, 0, -1 and edge exactly 0",
      list(u_us) == [1.0, 1.0, 0.0, -1.0] and abs(pp.edge(np.ones(4))[0]) < 1e-15, str((list(u_us), pp.edge(np.ones(4)))))
# a standing stance on every item in every month, on a realistic panel, every sample
retR, _ = synth_returns(seed=5, regimes=True)
axis = SC.axis_months(retR)
UA = {h: SC.outcome(retR, "A", h)[0].reindex(axis).values for h in (6, 12)}
stand = np.tile(np.array([1, -1, 2, 0, -2, 1, 1, -1, 0], float), (len(axis), 1))
z = []
for smp in ("all", "first", "second"):
    for h in (6, 12):
        z.append(SC.Parts(UA[h], stand).edge(SC.sample_mask(axis, smp, h).astype(float))[0])
check("(c) the same stance on the same items in every month scores exactly 0 (all, halves, both horizons)",
      max(abs(x) for x in z) < 1e-12, max(abs(x) for x in z))
Cb = SC.stationary_counts(len(axis), 200, 24, VR.SEED)
zb = SC.Parts(UA[12], stand).edge(Cb)
check("(c) ... and inside every bootstrap draw (base rates recomputed in the draw)", np.nanmax(np.abs(zb)) < 1e-12)


# ====================================================================== (d) ties, full window, minimum items, late items
U6, R6, M6 = SC.outcome(retR, "A", 6)
rows75 = U6.index >= pd.Period("1975-01", "M")
k_items = R6.notna().sum(axis=1)
odd = rows75 & (k_items % 2 == 1) & (k_items >= 5) & M6.notna()
check("(d) ties: with an odd number of items exactly one item equals M each start month (counts half)",
      bool(((U6[odd] == 0).sum(axis=1) == 1).all()))
rw = retR.copy()
rw.iloc[rw.index.get_loc(pd.Period("1990-04", "M")), rw.columns.get_loc("US")] = np.nan
Uw = SC.outcome(rw, "A", 6)[0]
nan_starts = Uw["US"][Uw["US"].isna() & (Uw.index >= pd.Period("1989-01", "M")) & (Uw.index <= pd.Period("1991-01", "M"))]
check("(d) full window: one missing month removes exactly the 6 start months whose window contains it",
      [str(p) for p in nan_starts.index] == [str(p) for p in pd.period_range("1989-10", "1990-03", freq="M")])
rm = retR.copy()
rm[["DM", "EM", "T20", "HY", "GOLD"]] = np.nan
Um = SC.outcome(rm, "A", 6)[0]
check("(d) fewer than 5 items with a full window at A -> M missing, start month not scored", Um.isna().all().all())
rb = retR.copy()
rb[["TECH", "FIN", "ENE", "HLTH", "DISC", "STAP", "IND"]] = np.nan
check("(d) fewer than 6 items at B -> not scored", SC.outcome(rb, "B", 12)[0].isna().all().all())
_, _, Mfull = SC.outcome(retR, "A", 12)
Ug = SC.outcome(retR, "A", 12)[0]
pre = Ug.index < pd.Period(VR.GOLD_FIRST, "M") - 1
check("(d) GOLD / HY / EM enter late: no U before their series, the median uses the items present",
      Ug.loc[pre, "GOLD"].isna().all() and Ug.loc[Ug.index < pd.Period("1985-01", "M"), "HY"].isna().all()
      and Ug.loc[Ug.index < pd.Period("1989-06", "M"), "EM"].isna().all()
      and Mfull.loc[pd.Period("1980-01", "M")] == np.median(SC.windows(retR[VR.LEVEL_A], 12).loc[pd.Period("1980-01", "M")].dropna()))
stg = np.zeros((len(axis), 9))
stg[:, VR.LEVEL_A.index("GOLD")] = 1
pg = SC.Parts(UA[12], stg)
first_call = axis[np.argmax(pg.n_t > 0)]
check("(d) a call on GOLD counts only from its first full window", first_call >= pd.Period(VR.GOLD_FIRST, "M") - 1,
      str(first_call))


# ====================================================================== (b) planted skill found, no-skill not
retS, mu = synth_returns(seed=11, regimes=True, a=0.012, sd=0.045)
mu = pd.DataFrame(mu, index=MONTHS, columns=VR.LEVEL_A + VR.LEVEL_B)
rng = np.random.default_rng(3)


def regime_stance(p_switch=1 / 24.0, seed=0):
    g = np.random.default_rng(seed)
    s = g.choice([-1.0, 1.0], 9)
    out = np.zeros((len(MONTHS), 9))
    for t in range(len(MONTHS)):
        s = np.where(g.random(9) < p_switch, -s, s)
        out[t] = s
    return pd.DataFrame(out, index=MONTHS, columns=VR.LEVEL_A)


members, kinds = {}, {}
skill = np.sign(mu[VR.LEVEL_A]).replace(0, 1.0)
members["SKILL"] = {6: skill, 12: skill}
members["ANTI"] = {6: -skill, 12: -skill}
for j in range(6):
    x = regime_stance(seed=100 + j)
    members["NOSKILL%d" % j] = {6: x, 12: x}
for k in members:
    kinds[k] = "view"
res = SC.replay_level("A", retS, members, {"SKILL": "1998-01", "NOSKILL0": "1998-01"}, kinds, placebo_n=200)
lab = {k: v["label"] for k, v in res["members"].items()}
print("   synthetic labels: %s" % lab)
print("   synthetic scores: %s" % {k: round(v["score_all"], 1) for k, v in res["members"].items()})
check("(b) planted skill is found (ahead of chance, Romano-Wolf, both block lengths)",
      lab["SKILL"] == "ahead of chance (replay)", res["members"]["SKILL"].get("p_ahead"))
check("(b) planted no-skill views are not ahead", all(lab["NOSKILL%d" % j] != "ahead of chance (replay)" for j in range(6)))
check("(b) planted anti-skill is behind chance", lab["ANTI"] == "behind chance (replay)")
check("(b) the larger of the block-24 / block-60 p decides",
      res["members"]["SKILL"]["p_ahead"] == max(res["members"]["SKILL"]["p_ahead_24"], res["members"]["SKILL"]["p_ahead_60"]))
check("(b) clean months: skill held up after publication; placebo p of the skill small",
      res["members"]["SKILL"].get("clean_label") == "held up after it was published"
      and res["members"]["SKILL"]["placebo_p"] < 0.05, (res["members"]["SKILL"].get("clean_label"),
                                                        res["members"]["SKILL"]["placebo_p"]))
# M6: a view with too few spells reads "too few calls" and is left out of the family
few = pd.DataFrame(0.0, index=MONTHS, columns=VR.LEVEL_A)
few.loc[(few.index >= pd.Period("1980-01", "M")) & (few.index < pd.Period("1990-01", "M")), "US"] = 1.0
few.loc[few.index >= pd.Period("2012-01", "M"), "US"] = 1.0
res2 = SC.replay_level("A", retS, {"SKILL": members["SKILL"], "FEW": {6: few, 12: few}, "N0": members["NOSKILL0"]},
                       {}, {"SKILL": "view", "FEW": "view", "N0": "view"}, placebo_n=10)
check("(M6) fewer than 3 spells in a half -> too few calls, out of the family",
      res2["members"]["FEW"]["label"] == "too few calls" and res2["family_size_ahead_24"] == 2)
# Romano-Wolf by hand on a tiny case
Tobs = {"a": 3.0, "b": 1.0}
Tst = {"a": np.array([0.0, 4.0, -1.0, 0.5]), "b": np.array([2.0, 0.0, 1.5, 0.2])}
pw = SC.romano_wolf(Tobs, Tst)
check("Romano-Wolf step-down by hand: p_a = (1 + #max(a,b) >= 3) / 5 = 0.4; p_b = max(0.4, (1 + #b >= 1) / 5 = 0.6)",
      abs(pw["a"] - 0.4) < 1e-12 and abs(pw["b"] - 0.6) < 1e-12, pw)


# ====================================================================== (e) E2 uses only windows ended by t
axisM = MONTHS[MONTHS >= pd.Period("1975-01", "M")]
Ua = {h: SC.outcome(retS, "A", h)[0].reindex(axisM).values for h in (6, 12)}
sv = members["SKILL"][6].reindex(axisM).values
w_full = SC.asof_scores(Ua[6], Ua[12], sv, axisM)
t0 = pd.Period("1995-06", "M")
retF = retS.copy()
retF.loc[retF.index > t0] = -retF.loc[retF.index > t0]
UaF = {h: SC.outcome(retF, "A", h)[0].reindex(axisM).values for h in (6, 12)}
w_alt = SC.asof_scores(UaF[6], UaF[12], sv, axisM)
kk = np.asarray(axisM <= t0)
same = np.allclose(np.nan_to_num(w_full[kk], nan=-999), np.nan_to_num(w_alt[kk], nan=-999), atol=1e-12, rtol=0)
naive_full = SC.Parts(Ua[12], sv).edge(np.ones(len(axisM)))[0]
naive_alt = SC.Parts(UaF[12], sv).edge(np.ones(len(axisM)))[0]
check("(e) E2 as-of weights at t <= %s unchanged when every return after t is flipped" % t0, same)
check("(e) ... while a weight from the whole sample would change (the future matters in this case)",
      abs(naive_full - naive_alt) > 0.05, (naive_full, naive_alt))
first_w = axisM[np.argmax(~np.isnan(w_full))]
check("(e) E2 weight needs 60 start months with a 12-month call whose window ended by t",
      first_w == pd.Period("1975-01", "M") + 59 + 12, str(first_w))
est = np.zeros((len(axisM), 9), int)
stcs = {"a": np.ones((len(axisM), 9), int), "b": -np.ones((len(axisM), 9), int)}
hs = {"a": np.ones(len(axisM), bool), "b": np.ones(len(axisM), bool)}
ws = {"a": np.full(len(axisM), 2.0), "b": np.full(len(axisM), 1.0)}
e2s, _ = SC.combine_weighted(stcs, hs, ws, est)
ws3 = dict(ws, c=np.full(len(axisM), 1.0))
stcs3, hs3 = dict(stcs, c=np.ones((len(axisM), 9), int)), dict(hs, c=np.ones(len(axisM), bool))
e2t, mt = SC.combine_weighted(stcs3, hs3, ws3, est)
check("(e) E2 = E1 with fewer than three positive weights; weighted mean and cuts otherwise",
      (e2s == est).all() and abs(mt[0, 0] - (2 * 0.5 + 1 * -0.5 + 1 * 0.5) / 4) < 1e-12 and (e2t == 1).all())


# ====================================================================== (f) B1 / B2 fitting samples
b1 = SC.b1_stance(retS, "A", 12, axisM)
b1F = SC.b1_stance(retF, "A", 12, axisM)
check("(f) B1 at t uses only windows with s + 12 <= t (returns after t flipped: no change up to t)",
      b1.loc[b1.index <= t0].fillna(-9).equals(b1F.loc[b1F.index <= t0].fillna(-9)))
U12full = SC.outcome(retS, "A", 12)[0]
t1 = pd.Period("1980-06", "M")
win = U12full.loc[U12full.index <= t1 - 12, "US"].dropna()
share = ((win > 0).sum() + 0.5 * (win == 0).sum()) / len(win)
want = 1.0 if share > 0.55 else -1.0 if share < 0.45 else 0.0
check("(f) B1 by hand at %s: share %.3f over %d windows -> %+d" % (t1, share, len(win), want),
      b1.at[t1, "US"] == want)
shortret = retS.copy()
shortret.loc[shortret.index < pd.Period("1972-01", "M")] = np.nan
b1s = SC.b1_stance(shortret, "A", 12, axisM)
fb = b1s["US"].first_valid_index()
check("(f) B1 needs at least 60 windows (first stance 60 windows after the first full one)",
      fb == pd.Period("1972-01", "M") - 1 + 12 + 59, str(fb))
grp = pd.DataFrame({g: np.random.default_rng(i).uniform(0, 100, len(MONTHS)) for i, g in enumerate(VR.B2_GROUPS)},
                   index=MONTHS)
grp.loc[grp.index < pd.Period("1960-01", "M"), "fuel"] = np.nan
b2 = SC.b2_stance(retS, grp, "A", 12, axisM)
y = 2000
retY = retS.copy()
retY.loc[retY.index > pd.Period("%d-12" % (y - 1), "M")] *= -3
b2Y = SC.b2_stance(retY, grp, "A", 12, axisM)
yr = b2.index.year == y
check("(f) B2 for start months of %d is fitted on windows ended by December %d (later returns changed: same stances)"
      % (y, y - 1), b2[yr].fillna(-9).equals(b2Y[yr].fillna(-9)))
grpM = grp.copy()
grpM.loc[pd.Period("2000-05", "M"), "growth"] = np.nan
b2M = SC.b2_stance(retS, grpM, "A", 12, axisM)
check("(f) B2: a start month with a group score missing has no stance", b2M.loc[pd.Period("2000-05", "M")].isna().all())
zz = np.random.default_rng(5).normal(size=(150, 3))
yy = zz @ np.array([1.0, -2.0, 0.5]) + 0.3 + np.random.default_rng(6).normal(size=150)
a_, b_ = SC.ridge(zz, yy, 10.0)
X = np.hstack([np.ones((150, 1)), zz])
Xa = np.vstack([X, np.hstack([np.zeros((3, 1)), np.sqrt(10.0) * np.eye(3)])])
ya = np.concatenate([yy, np.zeros(3)])
sol = np.linalg.lstsq(Xa, ya, rcond=None)[0]
check("(f) B2 ridge = argmin SSE + 10 x sum of squared slopes with a free intercept",
      abs(sol[0] - a_) < 1e-9 and np.allclose(sol[1:], b_, atol=1e-9))
first_b2 = b2["US"].first_valid_index()
check("(f) B2 needs 120 windows: first stance year", first_b2 is not None and first_b2.year >= 1961 + 10, str(first_b2))


# ====================================================================== paper portfolio and forecast table
w0 = PA.target_weights({i: 0.0 for i in VR.LEVEL_A}, set(VR.LEVEL_A))
w1 = PA.target_weights({"US": 1.0, "T10": -1.0, "DM": -1.0, "GOLD": 1.0, "EM": 0.5}, set(VR.LEVEL_A))
pos = sum(max(0, w1.get(PA.KEY[i], 0) - VR.PAPER_BASE.get(i, 0)) for i in VR.LEVEL_A)
neg = sum(max(0, VR.PAPER_BASE.get(i, 0) - w1.get(PA.KEY[i], 0)) for i in VR.LEVEL_A)
check("paper: zero tilts = 60/40; no holding below zero; plus and minus tilts scaled to the same total",
      w0 == {"us_stocks": 0.6, "tsy_7_10": 0.4} and min(w1.values()) >= 0 and abs(pos - neg) < 1e-12
      and abs(sum(w1.values()) - 1) < 1e-12 and "non_us" not in w1, w1)
mframe = pd.DataFrame(0.0, index=axisM, columns=VR.LEVEL_A)
pv, pb = PA.run(mframe, retS[VR.LEVEL_A + ["TECH"]])
check("paper: with no tilt the views line equals the baseline exactly (2.13 code, k = 1)",
      np.allclose(pv["ret"].dropna(), pb["ret"].dropna()))
e1f = pd.DataFrame(np.where(np.arange(len(axisM))[:, None] % 2 == 0, 1.0, 0.0) * np.ones((1, 9)), index=axisM,
                   columns=VR.LEVEL_A)
ft = FC.table(e1f, retS, "A", axisM[30])
check("forecast table: fewer than 24 months -> too few cases; counts only ended windows",
      ft["US"][12]["same"]["note"] == "too few cases" and ft["US"][12]["all"]["months"] == 30 - 12 + 1)


# ====================================================================== the replay driver end to end (synthetic)
from macro.views import runner as RU  # noqa: E402
TMP = tempfile.mkdtemp(prefix="views_smoke_")
refused = False
try:
    RU.step_replay(None, TMP, None)
except SystemExit:
    refused = True
check("replay refuses to run without --i-am-the-logged-run T08", refused)


class FakeBuild:
    pass


fb_ = FakeBuild()
fb_.months, fb_.res = m0, res0
fb_.e1 = {L: ST.combine_equal(res0, L) for L in ("A", "B")}
fb_.series = type("S", (), {"returns": ret0})()
fb_.R = R0
fb_.pins = {"board_history": {"sha256": "synthetic"}}
fb_.sit = TMP
mf = pd.DataFrame(np.nan, index=MONTHS, columns=list(PA.KEY.values()))
mf.insert(0, "month", [str(p) for p in MONTHS])
mf.to_csv(os.path.join(TMP, "menu_first.csv"), index=False)
rep = RU.step_replay(fb_, os.path.join(TMP, "rep"), "T08", log=lambda *a: None, draws=300, placebo_n=5)
labs = {L: {k: v["label"] for k, v in rep["levels"][L]["members"].items()} for L in ("A", "B")}
check("replay driver runs end to end on synthetic data (views, E1, E2, B1, B2, clean months, forecast, paper)",
      set(labs["A"]) >= set(["E1", "E2", "B1", "B2", "V01", "V15"]) and "V08b" in labs["B"]
      and "first" in rep["paper"] and os.path.exists(os.path.join(TMP, "rep", "replay.json")), str(labs["A"])[:200])
check("replay: B1 is printed, not tested (outside the families)", labs["A"]["B1"] == "not tested")
fl = rep["levels"]["A"]["flags"]
check("replay writes 3.10's plain-words flags and counts stances on items without a full window (S3)",
      all(k in fl for k in ("b2_text", "b1_text", "e2_text"))
      and all("stances_without_full_window" in x for x in rep["levels"]["A"]["members"].values()), str(fl)[:200])
from macro.views import score as _SC  # noqa: E402
hf = _SC.flags_310({"V1": {"score_all": 1.0}, "V2": {"score_all": 3.0}, "B2": {"score_all": 4.0},
                    "B1": {"score_all": 2.0}, "E1": {"score_all": 1.5}, "E2": {"score_all": 1.0}},
                   {"V1": "view", "V2": "view", "B2": "B2", "B1": "B1", "E1": "E1", "E2": "E2"})
check("3.10 flags by hand: B2 above every view; B1 above E1 but not every view; E2 below E1",
      hf["b2_above_every_view"] and hf["b1_above_e1"] and not hf["b1_above_every_view"] and hf["e2_vs_e1"] == "below",
      str(hf))
refused2 = False
try:
    RU.step_replay(fb_, os.path.join(TMP, "rep"), "T08", log=lambda *a: None, draws=50, placebo_n=2)
except SystemExit:
    refused2 = True
check("replay refuses when <out>/replay.json exists (C2 d)", refused2)

# C2 pre-flight on a throw-away git repository (no real data): dirty tree refused; truncation FAIL stops and writes its
# lines into replay.json; PASS gives HEAD, a clean status and a NEW empty inputs folder
GR = os.path.join(TMP, "gitrepo")
os.makedirs(os.path.join(GR, "macro", "views"))
open(os.path.join(GR, "macro", "views", "x.py"), "w").write("a = 1\n")
gq = lambda *a: subprocess.run(["git", "-C", GR, "-c", "user.email=t@t", "-c", "user.name=t"] + list(a),
                               capture_output=True, text=True)
gq("init", "-q")
gq("add", "-A")
gq("commit", "-q", "-m", "x")
seen = {}


def fake_build(repo, work, log=None):
    seen["work"] = work
    seen["empty"] = os.listdir(work) == []
    return "B"


outp = os.path.join(TMP, "pre_ok")
bb, pre = RU.replay_preflight(GR, outp, log=lambda *a: None, build=fake_build,
                              trunc=lambda b, r, w, log=None: (True, ["cut x: PASS"]))
check("C2: clean tree -> HEAD recorded, fresh empty temp inputs folder, truncation lines kept",
      bb == "B" and len(pre["head"]) == 40 and pre["git_status_clean"] and seen["empty"]
      and os.path.basename(seen["work"]).startswith("views_replay_inputs_") and pre["truncation"] == ["cut x: PASS"])
open(os.path.join(GR, "macro", "views", "x.py"), "w").write("a = 2\n")
dirty_ref = False
try:
    RU.replay_preflight(GR, os.path.join(TMP, "pre_dirty"), log=lambda *a: None, build=fake_build,
                        trunc=lambda b, r, w, log=None: (True, []))
except SystemExit as e:
    dirty_ref = "uncommitted" in str(e)
check("C2: uncommitted changes in macro/views -> refused", dirty_ref)
gq("checkout", "-q", "--", ".")
outf = os.path.join(TMP, "pre_fail")
stop = False
try:
    RU.replay_preflight(GR, outf, log=lambda *a: None, build=fake_build,
                        trunc=lambda b, r, w, log=None: (False, ["cut 1979-06-30: FAIL {'x': 1}"]))
except SystemExit:
    stop = True
import json as _json  # noqa: E402
rj = _json.load(open(os.path.join(outf, "replay.json"))) if os.path.exists(os.path.join(outf, "replay.json")) else {}
check("C2: truncation FAIL stops before any outcome and writes its lines into replay.json",
      stop and rj.get("preflight", {}).get("truncation") == ["cut 1979-06-30: FAIL {'x': 1}"] and "levels" not in rj)

# ====================================================================== (h) the ledger never rewrites a row
lp = os.path.join(TMP, "views_ledger.csv")
H = VR.PINS["board_history"][1]
n1 = LG.append(lp, "2026-12", [("V01", "A", "US", 1), ("V07", "A", "US", None)], H, [H], "2027-01-05", VERSION)
b1_ = open(lp, "rb").read()
ok_re = False
try:
    LG.append(lp, "2026-12", [("V01", "A", "US", -1)], H, [H], "2027-01-06", VERSION)
except LG.LedgerRefused:
    ok_re = True
ok_hash = False
try:
    LG.append(lp, "2027-01", [("V01", "A", "US", -1)], "deadbeef" * 8, [H], "2027-02-03", VERSION)
except LG.LedgerRefused:
    ok_hash = True
LG.append(lp, "2027-02", [("V01", "A", "US", 0)], H, [H], "2027-03-03", VERSION)
ok_gap = False
try:
    LG.append(lp, "2027-01", [("V01", "A", "US", -1)], H, [H], "2027-03-04", VERSION)
except LG.LedgerRefused:
    ok_gap = True
b2_ = open(lp, "rb").read()
check("(h) ledger: a month already written is refused and the bytes are unchanged", ok_re and b2_.startswith(b1_))
check("(h) ledger: a board hash that is not pinned is refused (gap); a gap is never filled later", ok_hash and ok_gap)
check("(h) ledger: rows carry the window start 'close of <append day>' and '' for no stance",
      b"close of 2027-01-05" in b1_ and b",V07,A,US,," in b1_ and n1 == 2)

# ====================================================================== (i) live.run guards (3.13 (h), CHECK_VIEWS_RUN S5)
from macro.views import live as LV  # noqa: E402


def _board(path, months, age_fed=0):
    sc = {x: [50] * len(months) for x in LV.READY}
    ag = {x: [0] * len(months) for x in LV.READY}
    ag["fed_gate"][-1] = age_fed
    with open(path, "w") as f:
        _json.dump({"months": months, "score": sc, "age": ag}, f)


_built = []
_lb = LV.live_build
LV.live_build = lambda *a, **k: _built.append(1) or (_ for _ in ()).throw(AssertionError("no build expected"))
try:
    bp = os.path.join(TMP, "board_live.json")
    _board(bp, ["2026-11", "2026-12"], age_fed=1)
    lw = os.path.join(TMP, "ledger_wait.csv")
    LG.append(lw, "2026-11", [("V01", "A", "US", 1)], H, [H], "2026-12-11", VERSION)
    bw = open(lw, "rb").read()
    r_wait = LV.run(ROOT, None, None, lw, "2027-01-02", TMP, TMP, board=bp, log=lambda *a: None, require_clean=False)
    check("(i) 3.13 (h): a board whose month-t fed_gate has age 1 writes no row and returns 'waiting' (no build; exit 0 "
          "in the runner, which exits 3 only on 'refused')", r_wait.get("waiting") == ["fed_gate"] and
          r_wait.get("appended") == 0 and "refused" not in r_wait and open(lw, "rb").read() == bw and not _built)
    _board(bp, ["2026-10", "2026-11"], age_fed=0)
    r_same = LV.run(ROOT, None, None, lw, "2027-01-02", TMP, TMP, board=bp, log=lambda *a: None, require_clean=False)
    check("(i) live: the board's last month already in the ledger -> nothing appended, no build, bytes unchanged",
          r_same == {"appended": 0, "month": "2026-11"} and open(lw, "rb").read() == bw and not _built)
    gr = os.path.join(TMP, "dirty_repo")
    os.makedirs(os.path.join(gr, "macro", "views"))
    subprocess.run(["git", "init", "-q", gr], check=True)
    open(os.path.join(gr, "macro", "views", "x.py"), "w").write("# uncommitted\n")
    r_dirty = LV.run(gr, None, None, lw, "2027-01-02", TMP, TMP, board=bp, log=lambda *a: None, require_clean=True)
    os.makedirs(os.path.join(gr, "macro", "monitor"))
    os.remove(os.path.join(gr, "macro", "views", "x.py"))
    open(os.path.join(gr, "macro", "monitor", "y.py"), "w").write("# uncommitted\n")
    r_dirty2 = LV.run(gr, None, None, lw, "2027-01-02", TMP, TMP, board=bp, log=lambda *a: None, require_clean=True)
    check("(i) live: uncommitted changes in macro/views or macro/monitor -> refused, no build, ledger bytes unchanged",
          r_dirty.get("refused") == "dirty code tree" and r_dirty2.get("refused") == "dirty code tree" and
          open(lw, "rb").read() == bw and not _built)

    # the information line (menu items lacking month t's return) cannot stop the step: made to raise, live.run still
    # appends and returns as before (a stand-in build; the rows, the extra stances and the page block are stubs)
    class _FakeB:
        months = pd.PeriodIndex(["2026-12"], freq="M")
        pins = {"board_history": {"path": bp, "sha256": H}}
        live_facts = {}
    _stubs = (LV.ledger_rows, LV.month_block, LV.SI.extra_stances, LV.menu_missing_line)
    _logi = []
    try:
        LV.live_build = lambda *a, **k: _FakeB()
        LV.ledger_rows = lambda b, month, extra: [("V01", "A", "US", 1)]
        LV.month_block = lambda b, k, extra: {}
        LV.SI.extra_stances = lambda b, log=None: {}
        LV.menu_missing_line = lambda b, month: (_ for _ in ()).throw(RuntimeError("planted"))
        _board(bp, ["2026-11", "2026-12"], age_fed=0)
        li = os.path.join(TMP, "ledger_info.csv")
        LG.append(li, "2026-11", [("V01", "A", "US", 1)], H, [H], "2026-12-11", VERSION)
        r_info = LV.run(ROOT, None, None, li, "2027-01-02", os.path.join(TMP, "site_info"), TMP, board=bp,
                        log=_logi.append, require_clean=False)
    finally:
        LV.ledger_rows, LV.month_block, LV.SI.extra_stances, LV.menu_missing_line = _stubs
    check("(i) live: the information line raising does not stop the step: the month is appended and the same dict "
          "returned; one line says it is not available",
          r_info == {"appended": 1, "month": "2026-12"} and LG.months_in(li) == ["2026-11", "2026-12"] and
          os.path.exists(os.path.join(TMP, "site_info", LV.LIVE_JSON)) and
          any(x == "views live: information line not available: planted" for x in _logi), r_info)
finally:
    LV.live_build = _lb
shutil.rmtree(TMP, ignore_errors=True)

# ====================================================================== (j) 3.13 (i): the pinned board from git history
# A throw-away git repository (no real data; works in shallow clones and CI): v1 committed, then v2 committed, then the
# working file changed again and left uncommitted.
import hashlib as _hl  # noqa: E402
PT = tempfile.mkdtemp(prefix="views_pin_")
PR, PO = os.path.join(PT, "repo"), os.path.join(PT, "copies")
os.makedirs(os.path.join(PR, "d"))
os.makedirs(PO)
pq = lambda *a: subprocess.run(["git", "-C", PR, "-c", "user.email=t@t", "-c", "user.name=t"] + list(a),
                               capture_output=True)
rel_b = "d/board.json"
v1, v2, v3 = b'{"version": "x", "v": 1}\n', b'{"version": "x", "v": 2}\n', b'{"version": "x", "v": 3}\n'
h1, h2, h3 = (_hl.sha256(x).hexdigest() for x in (v1, v2, v3))
pq("init", "-q")
open(os.path.join(PR, rel_b), "wb").write(v1)
pq("add", rel_b)
pq("commit", "-q", "-m", "v1")
open(os.path.join(PR, rel_b), "wb").write(v2)
pq("commit", "-q", "-am", "v2")
q2 = IN.pinned_from_git(PR, rel_b, h1, out_dir=PO, log=lambda *a: None)
open(os.path.join(PR, rel_b), "wb").write(v3)
IN._PIN_CACHE.clear()                                   # search git again for the uncommitted case
q3 = IN.pinned_from_git(PR, rel_b, h1, out_dir=PO, log=lambda *a: None)
check("(j) 3.13 (i): the pinned content is found by its sha256 in the path's history when the working file is a later "
      "commit or uncommitted; the copy has the pinned bytes and lies outside the repository",
      q2 is not None and q3 is not None and open(q2, "rb").read() == v1 and open(q3, "rb").read() == v1 and not os.path.abspath(q3).startswith(PR + os.sep)
      and open(os.path.join(PR, rel_b), "rb").read() == v3)
# a planted file or link at any path the resolver would use is never used
open(q3, "wb").write(b"damaged")                      # the in-process cached copy damaged -> a NEW copy, not this one
q4 = IN.pinned_from_git(PR, rel_b, h1, out_dir=PO, log=lambda *a: None)
_good = os.path.join(PT, "good_v1.json")
open(_good, "wb").write(v1)
os.remove(q4)
os.symlink(_good, q4)                                 # the cached path replaced by a link (even to the right bytes)
q5 = IN.pinned_from_git(PR, rel_b, h1, out_dir=PO, log=lambda *a: None)
check("(j) the in-process cache: a damaged copy or a link at the cached path is not used; a new private copy is made",
      q4 != q3 and open(q4, "rb").read() == v1 and q5 not in (q3, q4) and not os.path.islink(q5) and
      open(q5, "rb").read() == v1)
_victim = os.path.join(PT, "victim.txt")
open(_victim, "wb").write(b"untouched")
_pn = IN._pin_name
_planted = {}
try:
    IN._pin_name = lambda rel, want: "fixed.json"         # make every new name predictable, then plant at it
    for kind in ("link", "file"):
        IN._PIN_CACHE.clear()
        fx = os.path.join(PO, "fixed.json")
        if os.path.lexists(fx):
            os.remove(fx)
        if kind == "link":
            os.symlink(_victim, fx)
        else:
            open(fx, "wb").write(v1)                      # even a file holding the right bytes
        try:
            _planted[kind] = IN.pinned_from_git(PR, rel_b, h1, out_dir=PO, log=lambda *a: None)
        except SystemExit as e:
            _planted[kind] = "stop: " + str(e)[:40]
finally:
    IN._pin_name = _pn
check("(j) a link or file planted at the name a new copy would take is never used or written through (exclusive "
      "create, no link followed): the resolver stops", all(str(v).startswith("stop: PIN DIFFERS") for v in
                                                          _planted.values()) and
      open(_victim, "rb").read() == b"untouched", _planted)
IN._PIN_CACHE.clear()
q6 = IN.pinned_from_git(PR, rel_b, h1, log=lambda *a: None)
_mode = lambda p: os.stat(p).st_mode & 0o777
check("(j) without out_dir the copy lies in a private folder of this process (mode 0700, prefix views_pinned_), the "
      "file has mode 0600 and a random name (no shared predictable name)",
      q6 is not None and open(q6, "rb").read() == v1 and _mode(os.path.dirname(q6)) == 0o700 and _mode(q6) == 0o600 and
      os.path.basename(os.path.dirname(q6)).startswith("views_pinned_") and
      os.path.dirname(q6) != tempfile.gettempdir() and
      os.path.basename(q6) != "views_pinned_board_%s.json" % h1[:12], oct(_mode(os.path.dirname(q6))))
check("(j) a sha256 that no commit holds (here: the uncommitted working content) -> nothing found",
      IN.pinned_from_git(PR, rel_b, h3, out_dir=PO, log=lambda *a: None) is None
      and IN.pinned_from_git(PT, rel_b, h1, out_dir=PO, log=lambda *a: None) is None)
_pins = dict(VR.PINS)
_msgs, _logs = {}, []
open(os.path.join(PR, "d", "states.csv"), "wb").write(b"month\n")
try:
    VR.PINS["states_deciding"] = ("d/states.csv", _hl.sha256(b"month\n").hexdigest())
    for tag, pin, kw in (("none", _hl.sha256(b"held by no commit").hexdigest(), {}), ("found", h1, {}), ("given", h1, {"board": os.path.join(PR, rel_b)})):
        VR.PINS["board_history"] = (rel_b, pin)
        try:
            IN.check_pins(PR, log=_logs.append, **kw)
            _msgs[tag] = "no stop"
        except SystemExit as e:
            _msgs[tag] = str(e)
finally:
    VR.PINS.clear()
    VR.PINS.update(_pins)
check("(j) check_pins: no commit holds the pin -> PIN DIFFERS (with the hint to fetch the full history)",
      _msgs["none"].startswith("PIN DIFFERS") and "full history" in _msgs["none"], _msgs["none"][:80])
check("(j) check_pins: pinned content found in history -> the board passes (it stops later only at the pinned commits, "
      "which this throw-away repository lacks) and one line names the commit",
      _pins["monitor_data"] in _msgs["found"] and not _msgs["found"].startswith("PIN DIFFERS: " + rel_b) and
      any(x.startswith("pinned board read from commit ") and x.endswith("has moved on (weekly rebuild)") for x in _logs),
      _msgs["found"][:60])
_logs2 = []
os.remove(os.path.join(PR, rel_b))
try:
    VR.PINS["states_deciding"] = ("d/states.csv", _hl.sha256(b"month\n").hexdigest())
    VR.PINS["board_history"] = (rel_b, h1)
    IN._PIN_CACHE.clear()
    try:
        IN.check_pins(PR, log=_logs2.append)
    except SystemExit:
        pass
finally:
    VR.PINS.clear()
    VR.PINS.update(_pins)
check("(j) check_pins: a missing working board is read from history and the line says 'the working file is missing'",
      any(x.startswith("pinned board read from commit ") and x.endswith("the working file is missing") for x in _logs2),
      _logs2[:1])
check("(j) check_pins: a board path given explicitly stays strict (moved file -> PIN DIFFERS, history not read)",
      _msgs["given"].startswith("PIN DIFFERS: " + rel_b) and "history" not in _msgs["given"], _msgs["given"][:60])
shutil.rmtree(PT, ignore_errors=True)


# ====================================================================== (a-real) truncation on the pinned inputs
def reachable():
    try:
        for c in (VR.PINS["macro_data"], VR.PINS["monitor_data"], VR.PINS["situations_inputs"]):
            r = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", c + "^{commit}"], capture_output=True)
            if r.returncode != 0:
                return False
        return True
    except Exception:  # noqa: BLE001
        return False


_real = "off"
if os.environ.get("VIEWS_SMOKE_REAL", "1") != "0" and reachable():
    _rb = VR.PINS["board_history"][0]
    _po = tempfile.mkdtemp(prefix="views_pin_real_")
    _q = IN.pinned_from_git(ROOT, _rb, H, out_dir=_po, log=lambda *a: None)
    _qok = _q is not None and IN.sha256(_q) == H
    shutil.rmtree(_po, ignore_errors=True)
    _shallow = subprocess.run(["git", "-C", ROOT, "rev-parse", "--is-shallow-repository"], capture_output=True,
                              text=True).stdout.strip() == "true"
    if _shallow and not _qok:
        # a shallow clone whose history does not hold the pinned board: the whole real block is skipped (a full
        # clone never skips: there the check below FAILS loudly and the real block does not run)
        print("SKIP (j-real) and (a) real data: shallow clone, the pinned board is not in its history "
              "(git fetch --unshallow origin main)")
        _real = "skipped"
    else:
        check("(j-real) 3.13 (i): the pinned board is found in the git history of %s (sha256 %s...)%s" % (
            _rb, H[:12], " (shallow clone that holds it)" if _shallow else ""), _qok)
        _real = "run" if _qok else "failed"
if _real == "run":
    from macro.views import runner as RU
    work = os.environ.get("VIEWS_WORK") or RU.default_work()
    full = RU.Build(ROOT, work, log=lambda *a: None)
    check("(a) pins checked: board_history sha256 and states_deciding sha256 as 3.12 item 12; commits resolve",
          full.pins["board_history"]["sha256"] == VR.PINS["board_history"][1])
    check("(a) full grid equals board_history.json from 1975-01 (scores, groups, used values, spx)",
          full.R.meta.get("grid_vs_history_mismatches") == {})
    ok, lines = RU.truncation(full, ROOT, work, log=lambda *a: None)
    for ln in lines:
        print("   " + ln)
    check("(a) REAL pinned inputs cut at the monitor's eight dates: every earlier dial, sub-rule state and stance of "
          "every view and of E1 unchanged", ok)
elif _real == "off":
    print("SKIP (a) real-data truncation: pinned commits not reachable here (or VIEWS_SMOKE_REAL=0)")

print("\n%s" % ("VIEWS SMOKE OK" if not fails else "VIEWS SMOKE FAILED: %d (%s)" % (len(fails), ", ".join(fails))))
sys.exit(1 if fails else 0)
