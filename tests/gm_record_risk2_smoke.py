"""Smoke test of the twelfth line 'risk2' of the strategy record (gm/CHANGES.md, "risk version gm-3.1.0-risk2",
consequence 8e and item 9; tools/gm_live/record.py gm_live-2.3.1). INVENTED DATA ONLY: an invented 65-market panel run
through the real engine (gm.execution.run_k1) with the real configs, invented ledgers and invented D5 states. Prints
PASS / FAIL lines and counts only: no return, Sharpe, volatility or loss of any line.

  engine     the ten engine-run lines' stand-ins (book, base, four pods) and the line 'risk' are bit-identical with the
             line 'risk2' added or left out (every key of every run); the shadow lines run after the ten, 'risk' then
             'risk2'; risk2=None follows risk; the wrappers are installed only around each shadow run and are removed
             after it, also when the run fails; a wrong config hash or wrappers already installed stop the run
  lines      run_lines (engine part and card part replaced by invented stand-ins): the eleven lines (ten + spx, cash) and
             'risk' identical with 'risk2' added or left out; 'risk2' only when asked
  gate R     the saved reference read only with its sha256 (189 months 2011-01..2026-09); item 3's thresholds (corr 0.99
             with >= 24 non-zero months); the gate reads the line 'risk2', not 'risk'; pass -> official rows, fail /
             reference missing -> "held, not verified" with the GATE R reason, nothing else changes
  first      rows of 'risk2' before 2027-01 "before the rules were written", from 2027-01 "live"; restated rows keep
             the period word; other lines always live
  D5         'risk2' is in D5 item 6's list of engine lines: an early series holds it (positions clause and held market)
  status     the record's status names the line under label B, the sentence of item 9 and the two-tries rule only when
             it has rows; texts word for word as gm/CHANGES.md registers them
  versions   tool strings (minor number = data entry; D6's tool pattern still matches), --no-risk2, config hash
python3 tests/gm_record_risk2_smoke.py      (also run from tests/run_tests.py)
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from tools.gm_live import record as RC  # noqa: E402
from tools.gm_live import sources as SRC  # noqa: E402

CHANGES = os.path.join(ROOT, "gm", "CHANGES.md")


def same(a, b):
    if isinstance(a, (pd.Series, pd.DataFrame)):
        return type(a) is type(b) and a.equals(b)
    if isinstance(a, dict):
        return isinstance(b, dict) and set(a) == set(b) and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return type(a) is type(b) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    try:
        return bool(a == b) or (a != a and b != b)
    except Exception:  # noqa: BLE001
        return a is b


def run_equal(a, b):
    return set(a) == set(b) and all(same(a[k], b[k]) for k in a)


def invented_panel(seed=5):
    """An invented panel with the 65 names of the registered F3 weights (real names, invented numbers)."""
    from tools.gm_risk import risk as RK
    mk = sorted(RK.GROSS_WEIGHTS)
    rng = np.random.default_rng(seed)
    idx = pd.period_range("1990-01", "2026-12", freq="M")
    R = pd.DataFrame({k: rng.normal(0.002, 0.012 if k.startswith(("bd_", "st_")) else 0.04, len(idx)) for k in mk},
                     index=idx)
    S = {k: pd.DataFrame(rng.normal(0, 1, (len(idx), len(mk))), index=idx, columns=mk) for k in "ECV"}
    S["E"] = np.tanh(S["E"] / 2)
    days = pd.bdate_range("1995-01-01", "2026-12-31")
    dcols = ["eq_us_spx", "bd_us_10y", "fx_eur", "cm_wti"]
    D = pd.DataFrame(rng.normal(0, 0.009, (len(days), len(dcols))), index=days, columns=dcols)
    return R, D, S, days


def ten_runs(R, D, S, days):
    """The engine runs of engine_lines with invented inputs: book (the incumbent stands in for live.compute), BASE and
    the four pods alone, exactly as engine_lines calls them."""
    from gm import config as CF
    from gm import execution as EX
    runs = {"book": EX.run_k1(R, CF.A1_INCUMBENT, D, S, days, seal=None)}
    runs["base"] = EX.run_k1(R, CF.BASE, D, S, days, seal=None)
    for p in RC.PODS:
        runs[p] = EX.run_k1(R, CF.A1_INCUMBENT, D, S, days, seal=None, parts={"alone": [(p, "*", "*")]})
    return runs


# ---------------------------------------------------------------------------------------------------------------- engine
def part_engine(check):
    from tools.gm_risk import risk as RK
    from gm import execution as EX
    R, D, S, days = invented_panel()
    base = ten_runs(R, D, S, days)
    A = dict(base)
    RC._shadow_runs(A, R, D, S, days, True, False)
    B = dict(base)
    RC._shadow_runs(B, R, D, S, days, True, True)
    order = list(B)
    check("engine: the shadow lines run after the ten lines, 'risk' then 'risk2'",
          order[-2:] == [RC.RISK, RC.RISK2] and set(A) == set(B) - {RC.RISK2})
    again = ten_runs(R, D, S, days)
    check("engine: the ten lines' runs and 'risk' bit-identical with 'risk2' added (every key of every run), and the ten "
          "re-run after both shadow lines equal the first runs (no state left behind)",
          all(run_equal(A[k], B[k]) for k in A) and all(run_equal(base[k], again[k]) for k in base),
          [k for k in A if not run_equal(A[k], B[k])])
    check("engine: the wrappers are not installed after the shadow runs", not RK.is_installed())
    check("engine: the line 'risk2' is its own run (net differs from 'risk' and from the book stand-in)",
          not B[RC.RISK2]["net"].equals(B[RC.RISK]["net"]) and not B[RC.RISK2]["net"].equals(B["book"]["net"]) and
          B[RC.RISK2]["cfg"]["name"] == "gm-3.1.0-risk2")
    C = {}
    RC._shadow_runs(C, R, D, S, days, False, None)
    E_ = {}
    RC._shadow_runs(E_, R, D, S, days, True, None)
    F_ = {}
    RC._shadow_runs(F_, R, D, S, days, False, True)
    check("engine: risk2=None follows risk (none / both); risk=False with risk2=True runs 'risk2' alone",
          C == {} and list(E_) == [RC.RISK, RC.RISK2] and list(F_) == [RC.RISK2] and
          F_[RC.RISK2]["net"].equals(B[RC.RISK2]["net"]))
    # guards
    with RK.installed():
        try:
            RC.run_risk2(R, D, S, days)
            g1 = False
        except RuntimeError as e:
            g1 = "installed before" in str(e)
    h0 = RC.RISK2_CFG_HASH
    RC.RISK2_CFG_HASH = "0000000000"
    try:
        RC.run_risk2(R, D, S, days)
        g2 = False
    except RuntimeError as e:
        g2 = "config hash" in str(e)
    finally:
        RC.RISK2_CFG_HASH = h0
    k0 = EX.run_k1

    def boom(*a, **k):
        raise ValueError("planted")
    EX.run_k1 = boom
    try:
        RC.run_risk2(R, D, S, days)
        g3 = False
    except ValueError:
        g3 = not RK.is_installed()
    finally:
        EX.run_k1 = k0
    check("engine: run_risk2 refuses with the wrappers already installed, refuses a config hash other than the "
          "registered 3c0890a465, and leaves the wrappers removed when the run fails", g1 and g2 and g3)
    seen = []

    def spy(R_, cfg, *a, **k):
        seen.append((RK.is_installed(), cfg["name"], k.get("seal", "x")))
        return {"net": pd.Series(dtype=float)}
    EX.run_k1 = spy
    try:
        RC.run_risk2(R, D, S, days)
        before = RK.is_installed()
    finally:
        EX.run_k1 = k0
    from tools.gm_risk import risk2 as RK2
    c0 = RK2.check_definition
    RK2.check_definition = lambda cfg=None: ["planted difference"]
    try:
        RC.run_risk2(R, D, S, days)
        g4 = False
    except RuntimeError as e:
        g4 = "not the registered definition" in str(e)
    finally:
        RK2.check_definition = c0
    check("engine: the risk2 run is ONE engine run of gm-3.1.0-risk2 at seal=None made while the wrappers are installed "
          "(removed after it); a config that is not item 1's definition is refused",
          seen == [(True, "gm-3.1.0-risk2", None)] and not before and g4, seen)
    return base, A, B


# ---------------------------------------------------------------------------------------------------------------- lines
def part_lines(check, base, A, B):
    """run_lines with the engine part and the card part replaced by invented stand-ins."""
    import holdout as HO
    import b2_batch as B2
    from gm import daily as DLm
    R = base["book"]["R_earn"]
    idx = base["book"]["net"].index

    def fake_engine(M, raw, fills=None, risk=True, d6=None, risk2=None):
        runs = dict(base)
        src = B if (risk if risk2 is None else risk2) else A
        if risk:
            runs[RC.RISK] = src[RC.RISK]
        if risk if risk2 is None else risk2:
            runs[RC.RISK2] = B[RC.RISK2]
        run_ = {"R": R, "D": None, "days": pd.bdate_range("2026-01-01", "2026-12-31")}
        return run_, pd.Series(0.001, index=idx), runs
    nets = {n: pd.Series(0.003, index=idx) for n in RC.CARD_COL}
    held = {"card 4 R1": pd.Series(False, index=idx)}
    keep = (RC.engine_lines, RC.card_files, RC.card_inputs_live, RC.card_view, HO.card_nets, B2.rule_run,
            DLm.yahoo_daily)
    RC.engine_lines = fake_engine
    RC.card_files = lambda raw: {}
    RC.card_inputs_live = lambda files: None
    RC.card_view = lambda *a: {"R1": R}
    HO.card_nets = lambda view: (nets, held, {n: n for n in RC.CARD_COL})
    B2.rule_run = lambda rule, view: {"pos": pd.DataFrame({"bd_us_10y": 1.0}, index=idx)}
    DLm.yahoo_daily = lambda sym: pd.Series(1.0, index=pd.bdate_range("2026-01-01", "2026-01-10"))
    try:
        r0 = RC.run_lines({}, "raw", None, risk=True, risk2=False)
        r1 = RC.run_lines({}, "raw", None, risk=True, risk2=True)
        r2 = RC.run_lines({}, "raw", None)
        r3 = RC.run_lines({}, "raw", None, risk=False)
    finally:
        (RC.engine_lines, RC.card_files, RC.card_inputs_live, RC.card_view, HO.card_nets, B2.rule_run,
         DLm.yahoo_daily) = keep
    eleven = RC.ALL + (RC.RISK,)
    check("lines: the ten lines, spx, cash and 'risk' identical with 'risk2' added or left out; 'risk2' only when asked; "
          "defaults = both shadow lines; risk=False alone = neither",
          all(r0["lines"][k].equals(r1["lines"][k]) for k in eleven) and RC.RISK2 not in r0["lines"] and
          RC.RISK2 in r1["lines"] and set(r2["lines"]) == set(r1["lines"]) and
          not (set(r3["lines"]) & set(RC.SHADOW)), [k for k in eleven if not r0["lines"][k].equals(r1["lines"][k])])
    check("lines: 'risk2' is the risk2 run's net series", r1["lines"][RC.RISK2].equals(
        pd.Series(B[RC.RISK2]["net"], dtype=float)[~B[RC.RISK2]["net"].index.duplicated(keep="last")].sort_index()))


# ---------------------------------------------------------------------------------------------------------------- gate R
def fake_res(last="2027-02", with_r2=True, with_r=True, days_to="2027-03-05"):
    idx = pd.period_range("2026-06", last, freq="M")
    pos = pd.DataFrame({"eq_us_spx": 1.0, "fx_eur": 0.5}, index=idx)
    RE = pd.DataFrame({"eq_us_spx": 0.01, "fx_eur": 0.02}, index=idx)
    days = pd.bdate_range("2026-06-01", days_to)
    names = ("book", "base") + RC.PODS + ((RC.RISK,) if with_r else ()) + ((RC.RISK2,) if with_r2 else ())
    run = {k: {"pos": pos, "R_earn": RE, "net": pd.Series(0.01, index=idx)} for k in names}
    lines = {k: pd.Series(0.01, index=idx) for k in RC.LINES}
    lines.update(spx=pd.Series(0.02, index=idx), cash=pd.Series(0.003, index=idx))
    if with_r:
        lines[RC.RISK] = pd.Series(0.011, index=idx)
    if with_r2:
        lines[RC.RISK2] = pd.Series(0.012, index=idx)
    return {"lines": lines, "runs": run, "run": {"days": days, "R": RE},
            "card": {"pos": {}, "held": {"card 4 R1": pd.Series(False, index=idx)}, "view": {"R1": RE}}}


def part_gate(check):
    ref, why = RC.read_risk_ref(RC.RISK2_REF, RC.RISK2_REF_SHA)
    check("gate R: the saved reference of 'risk2' is read only with its registered sha256 40d3bab1... (189 months "
          "2011-01..2026-09)", ref is not None and why == "" and len(ref) == 189 and str(ref.index[0]) == "2011-01" and
          str(ref.index[-1]) == "2026-09" and RC.RISK2_REF_SHA.startswith("40d3bab146d39a4d"))
    bad, why_b = RC.read_risk_ref(RC.RISK2_REF, "0" * 64)
    gb = RC.gate_r_risk2({RC.RISK2: ref}, want="0" * 64)
    check("gate R: another sha256 is refused; the gate then fails with the reason (rule 'reference')",
          bad is None and "differs" in why_b and not gb["ok"] and gb["rule"] == "reference" and "differs" in gb["why"])
    ok = RC.gate_r_risk2({RC.RISK2: ref})
    noisy = ref + np.random.default_rng(3).normal(0, 0.02, len(ref))
    miss = ref.copy()
    miss.iloc[100] = np.nan
    check("gate R: item 3's thresholds: the series itself passes on the correlation rule; a noisy copy fails (below "
          "0.99); one missing month fails; no line fails",
          ok["ok"] and ok["rule"] == "corr" and ok["months"] == 189 and not RC.gate_r_risk2({RC.RISK2: noisy})["ok"]
          and not RC.gate_r_risk2({RC.RISK2: miss})["ok"] and not RC.gate_r_risk2({})["ok"] and
          RC.R_CORR == 0.99 and RC.R_NONZERO == 24)
    rref, _w = RC.read_risk_ref()
    check("gate R: 'risk2' is gated on its own line against its own reference file ('risk' passes its reference; "
          "the risk2 gate does not read the 'risk' line; the two references are different files)",
          not RC.gate_r_risk2({RC.RISK: ref})["ok"] and RC.gate_r_risk({RC.RISK: rref})["ok"] and
          RC.RISK2_REF != RC.RISK_REF and RC.RISK2_REF_SHA != RC.RISK_REF_SHA and
          not RC.gate_r_risk({RC.RISK2: rref})["ok"])
    t = pd.Period("2027-02", "M")
    gr = {k: {"ok": True} for k in RC.ALL + (RC.RISK,)}
    gpass = dict(gr, **{RC.RISK2: ok})
    gfail = dict(gr, **{RC.RISK2: RC.gate_r_risk2({RC.RISK2: noisy})})
    gmiss = dict(gr, **{RC.RISK2: RC.gate_r_risk2({}, path=os.path.join(ROOT, "no_such_file.csv"))})
    cp = RC.compute_returns(fake_res(), t, gpass, True)
    cf = RC.compute_returns(fake_res(), t, gfail, True)
    cm = RC.compute_returns(fake_res(), t, gmiss, True)
    r2 = lambda c: [x for x in c if x[1] == RC.RISK2]  # noqa: E731
    check("gate R pass: the rows of 'risk2' are official (all other checks clear)",
          len(r2(cp)) == 5 and all(x[3] == RC.OFFICIAL and x[4] == "" for x in r2(cp)))
    check("gate R fail: the rows of 'risk2' are held, not verified, with the GATE R reason (corr); nothing else moves",
          all(x[3] == RC.HELD and "GATE R" in x[4] and "corr" in x[4] for x in r2(cf)) and
          [x for x in cf if x[1] != RC.RISK2] == [x for x in cp if x[1] != RC.RISK2] and
          [x[2] for x in r2(cf)] == [x[2] for x in r2(cp)])
    check("gate R held (reference missing): held with the reason 'reference file missing'",
          all(x[3] == RC.HELD and "reference file missing" in x[4] for x in r2(cm)))
    without = RC.compute_returns(fake_res(with_r2=False), t, gr, True)
    check("gate R: the eleven lines' rows and 'risk''s rows identical with 'risk2' present or absent",
          [x for x in cp if x[1] != RC.RISK2] == without)
    # a pass after a held run: the held row is restated official, period word kept
    old, _a, _r = RC.returns_update([], cf, "t1", RC.D5_VERSION)
    new, add, res = RC.returns_update(old, cp, "t2", RC.D5_VERSION)
    rs = [r for r in new[len(old):]]
    check("gate R: a later pass restates the held 'risk2' rows once ('<period>-restated', official); old rows kept",
          new[:len(old)] == old and not add and len(rs) == 5 and all(r[2] == RC.RISK2 and r[4] == RC.OFFICIAL for r in rs)
          and {r[1] for r in rs} == {RC.RISK_BEFORE + "-restated", "live-restated"})
    return cp


def part_first(check, cp):
    rows, _a, _r = RC.returns_update([], cp, "t1", RC.D5_VERSION)
    per = {(r[0], r[2]): r[1] for r in rows}
    check("first live month: 'risk2' rows of 2026-10..2026-12 'before the rules were written', 2027-01 and later 'live' "
          "(RISK2_LIVE_FIRST 2027-01); 'risk' the same; the other lines always live",
          RC.RISK2_LIVE_FIRST == "2027-01" and
          [per[(m, RC.RISK2)] for m in ("2026-10", "2026-11", "2026-12", "2027-01", "2027-02")] ==
          [RC.RISK_BEFORE] * 3 + ["live"] * 2 and per[("2026-12", RC.RISK)] == RC.RISK_BEFORE and
          per[("2027-01", RC.RISK)] == "live" and all(per[(m, "book")] == "live" for m in ("2026-10", "2027-02")))
    check("first live month: period_of by the string month (2026-12 before, 2027-01 live) for 'risk2' only and 'risk'",
          RC.period_of("2026-12", RC.RISK2) == RC.RISK_BEFORE and RC.period_of("2027-01", RC.RISK2) == "live" and
          RC.period_of("2020-01", "c2r1") == "live")


# ---------------------------------------------------------------------------------------------------------------- D5
def part_d5(check):
    check("D5: item 6's list of engine lines reads book, base, trend, carry, econ, value, risk, risk2; the --d5 reports "
          "print the running count in force, 14 (referee M9)",
          SRC.ENGINE_LINES == ("book", "base", "trend", "carry", "econ", "value", "risk", "risk2") and
          SRC.VERSION == "gm_sources-1.0.4" and SRC.RUNNING_COUNT == 14)   # referee M9: the count in force
    res = fake_res(last="2026-11", days_to="2026-12-04")
    days = res["run"]["days"]
    t = "2026-11"

    def ev(has_f0, markets):
        s = SRC.Series("DEXUSEU", "fed", ["DEXUSEU.csv"], markets, "x", lambda: pd.DatetimeIndex([]))
        return {"months": [t], "days": days, "rows": [{"series": s, "last": None,
                                                       "states": {t: {"state": "early", "f1": None,
                                                                      "has_f0": has_f0, "stale": False}}}]}
    lines = [ln for ln in RC.ALL + RC.shadow_here(res["lines"]) if ln not in RC.EXTRA]
    m_held = SRC.line_reasons(res, ev(True, ["fx_eur"]), lines)
    m_pos = SRC.line_reasons(res, ev(False, ["fx_jpy"]), lines)
    check("D5: an early series of a market 'risk2' held holds 'risk2' (held-market clause), as 'risk' and the book",
          (t, RC.RISK2) in m_held and m_held[(t, RC.RISK2)].startswith(SRC.REASON_OPEN) and
          m_held[(t, RC.RISK2)] == m_held[(t, RC.RISK)] == m_held[(t, "book")])
    check("D5: the positions clause (decision made before the series reached f(t)) holds 'risk2' although it held no "
          "market of the series; card lines not", (t, RC.RISK2) in m_pos and "decision of" in m_pos[(t, RC.RISK2)]
          and (t, "c2r1") not in m_pos)
    gr = {k: {"ok": True} for k in RC.ALL + RC.SHADOW}
    comp = RC.compute_returns(res, pd.Period(t, "M"), gr, True, d5=m_pos)
    r2 = [x for x in comp if x[1] == RC.RISK2 and x[0] == t][0]
    check("D5: the returns row of 'risk2' is held, not verified, with the D5 reason; value unchanged",
          r2[3] == RC.HELD and SRC.REASON_OPEN in r2[4] and abs(r2[2] - 0.012) < 1e-15)


# ---------------------------------------------------------------------------------------------------------------- status
def registered_texts():
    txt = re.sub(r"\s+", " ", open(CHANGES, encoding="utf-8").read())
    i = txt.index("## risk version gm-3.1.0-risk2")
    e = txt[i:i + 40000]
    lab = re.search(r'e\. RISK holds and RETURN does not .*?label B: "(.*?)" The user is told', e).group(1)
    note = re.search(r'under the sentence "(.*?)"; its worst month', e).group(1)
    return lab, note


def part_status(check):
    lab, note = registered_texts()
    check("texts: label B and the sentence of item 9 in record.py are the registered texts word for word",
          RC.RISK2_LABEL == lab and RC.RISK2_NOTE == note)
    gr = {k: {"months": 189, "missing": 0, "nonzero": 189, "corr": 1.0, "maxdiff": 0.0, "meandiff": 0.0,
              "rule": "corr", "ok": True} for k in RC.ALL + RC.SHADOW}
    rows = [["2026-11", "live", "book", "0.01000000", RC.OFFICIAL, "", "t", "x"],
            ["2026-11", RC.RISK_BEFORE, RC.RISK, "0.01100000", RC.OFFICIAL, "", "t", "x"],
            ["2026-11", RC.RISK_BEFORE, RC.RISK2, "0.01200000", RC.OFFICIAL, "", "t", "x"]]
    hl = {"flags": []}
    dm = pd.Period("2026-11", "M")
    s1 = RC.status_text("t", "## Result: PASS\n", gr, rows, [], [], [], "", hl, dm, {})
    s0 = RC.status_text("t", "## Result: PASS\n", {k: v for k, v in gr.items() if k != RC.RISK2}, rows[:2], [], [], [],
                        "", hl, dm, {})
    check("status: the twelfth line's section carries label B, the sentence of item 9 and the two-tries rule; its GATE "
          "R line is printed", "## The twelfth line 'risk2'" in s1 and RC.RISK2_LABEL in s1 and RC.RISK2_NOTE in s1 and
          RC.TWO_TRIES in s1 and "Holm over both" in s1 and "\n  risk2 months 189" in s1)
    sq = lambda x: re.sub(r"\n{3,}", "\n\n", x)  # noqa: E731  (blank lines only)
    cut = re.sub(r"\n  risk2 months[^\n]*", "", s1)
    cut = re.sub(r"## The twelfth line 'risk2'.*?(?=\n## )", "", cut, flags=re.S)
    check("status: without 'risk2' rows none of it appears, and the rest of the status is as before (the 'risk' "
          "section unchanged)", "risk2" not in s0 and RC.TWO_TRIES not in s0 and
          "## The eleventh line 'risk' (%s)\n\n%s\n\n- 2026-11" % (RC.RISK_LABEL, RC.RISK_NOTE) in s0 and
          sq(cut.replace("Ledger rows 3.", "Ledger rows 2.")) == sq(s0))


# ---------------------------------------------------------------------------------------------------------------- versions
def part_versions(check):
    from tools.gm_live import d6 as D6
    from tools.gm_risk import risk2 as RK2
    from gm import config as CF
    check("versions: gm_live-2.3.1 / 2.4.2-d4 / 2.5.3-d4 / 2.6.2-d4 (minor number = data entry; every D4 tool string "
          "ends -d4; D6's tool pattern still matches the D6 string)",
          (RC.VERSION, RC.D4_VERSION, RC.D5_VERSION, RC.D6_VERSION) ==
          ("gm_live-2.3.1", "gm_live-2.4.2-d4", "gm_live-2.5.3-d4", "gm_live-2.6.2-d4") and
          all(v.endswith(RC.D4_SUFFIX) for v in (RC.D4_VERSION, RC.D5_VERSION, RC.D6_VERSION)) and
          re.fullmatch(D6.D6_TOOL_RE, RC.D6_VERSION) is not None)
    a, b, c = RC.parse_args(["o"]), RC.parse_args(["o", "--no-risk2"]), RC.parse_args(["o", "--no-risk"])
    check("versions: --no-risk2 leaves out only 'risk2' (default off); --no-risk does not set it",
          not a.no_risk2 and b.no_risk2 and not b.no_risk and c.no_risk and not c.no_risk2)
    check("versions: RISK2 is the registered definition, config hash 3c0890a465",
          CF.cfg_hash(RK2.RISK2) == RC.RISK2_CFG_HASH == "3c0890a465" and RK2.check_definition() == [])
    src = open(os.path.join(ROOT, "tools", "gm_live", "record.py"), encoding="utf-8").read()
    check("versions: every run_lines / d4_old_method call in run() passes the --no-risk2 switch or leaves 'risk2' out "
          "with 'risk' (the D3 comparison)", src.count("risk2=not args.no_risk2") == 4 and
          src.count("risk=False, risk2=False") == 1 and src.count("risk=False, d6=d6, risk2=False") == 1)
    check("versions: no weekly estimate and no performance band for 'risk2' (not in LINES; week.py does not name it)",
          RC.RISK2 not in RC.LINES and "risk2" not in open(os.path.join(ROOT, "tools", "gm_live", "week.py")).read())


def part_health(check):
    f2 = RC.gate_r_flag(RC.RISK2, {"ok": False, "why": "reference file missing"})
    f1 = RC.gate_r_flag(RC.RISK, {"ok": False, "why": ""})
    fb = RC.gate_r_flag("book", {"ok": False})
    check("health: a GATE R failure of 'risk2' flags it against the deciding run's saved series with the reason, as "
          "'risk'; a ten-line failure against the frozen record",
          f2["line"] == RC.RISK2 and "deciding run's saved series" in f2["text"] and "reference file missing" in
          f2["text"] and "deciding run's saved series" in f1["text"] and "frozen record" in fb["text"] and
          f2["id"] == f1["id"] == fb["id"] == "gate_r" and f2["level"] == "on")
    src = open(os.path.join(ROOT, "tools", "gm_live", "record.py"), encoding="utf-8").read()
    check("health / run: run() gates 'risk2' with its own reference (gate_r_risk2) and every failed gate goes through "
          "gate_r_flag", src.count('gr[RISK2] = gate_r_risk2(res["lines"])') == 1 and
          src.count("flags.append(gate_r_flag(k, g))") == 1)


def invented_store(d, n_exact=5, n_conv=17):
    """An invented frozen store laid out as frozen_store reads it: <d>/cache/macro/raw/... and
    <d>/cache/macro/gm_free_inputs.zip. -> (raw, rows (the invented manifest), freeze digest, zm)."""
    import hashlib
    import json
    import zipfile
    import frozen_store as FS
    raw = os.path.join(d, "cache", "macro", "raw")
    os.makedirs(os.path.join(raw, "research"))
    rows, zm = [], {"files": {}, "converted": []}
    for i in range(n_exact):
        rel = ("research/E%d.csv" if i % 2 else "E%d.csv") % i
        b = ("exact %d\n" % i).encode()
        open(os.path.join(raw, *rel.split("/")), "wb").write(b)
        h = hashlib.sha256(b).hexdigest()
        rows.append((rel, h))
        zm["files"][FS.zrel(rel)] = {"original_sha256": h, "sha256": h}
    for i in range(n_conv):
        rel = "research/X%d.xls" % i
        orig, shipped = ("xls %d\n" % i).encode(), ("xlsx content %d\n" % i).encode()
        open(os.path.join(raw, *rel.split("/")), "wb").write(shipped)
        rows.append((rel, hashlib.sha256(orig).hexdigest()))
        zm["files"][FS.zrel(rel)] = {"original_sha256": hashlib.sha256(orig).hexdigest(),
                                     "sha256": hashlib.sha256(shipped).hexdigest(), "converted": True}
        zm["converted"].append(FS.zrel(rel))
    with zipfile.ZipFile(os.path.join(d, "cache", "macro", FS.ZIP_NAME), "w") as z:
        z.writestr("inputs_manifest.json", json.dumps(zm))
    return raw, rows, FS.original_digest(zm), zm


def part_frozen(check):
    """tests/frozen_store.py: the three states of the frozen input store (referee M1), the gate, the final line (M2)."""
    import tempfile
    import json
    import zipfile
    import io
    import contextlib
    import frozen_store as FS
    keep = FS.manifest

    def fresh():
        d = tempfile.mkdtemp(prefix="fs_")
        raw, rows, dig, zm = invented_store(d)
        FS.manifest = lambda: list(rows)
        return d, raw, dig, zm
    try:
        d, raw, dig, zm = fresh()
        ok = FS.status(raw, freeze_digest=dig)
        check("frozen store CORRECT: 5 exact + 17 converted by record (zip found, digest and file list as registered) "
              "-> the check runs", ok["state"] == FS.CORRECT and ok["ok"] and ok["exact"] == 5 and
              ok["converted"] == 17 and ok["differ"] == 0 and ok["missing"] == 0, ok["why"])
        bad_d = FS.status(raw, freeze_digest="0" * 64)
        open(os.path.join(raw, "research", "E1.csv"), "wb").write(b"changed\n")
        dif = FS.status(raw, freeze_digest=dig)
        check("frozen store WRONG: a digest other than the freeze record's, or one exact file changed -> WRONG (a FAIL, "
              "never NOT RUN), counted and named", bad_d["state"] == FS.WRONG and not bad_d["digest_ok"] and
              dif["state"] == FS.WRONG and dif["differ"] == 1 and dif["differ_names"] == ["research/E1.csv"])
        d, raw, dig, zm = fresh()
        zm2 = dict(zm, converted=[c for c in zm["converted"] if not c.endswith("X3.xls")])
        with zipfile.ZipFile(os.path.join(d, "cache", "macro", FS.ZIP_NAME), "w") as z:
            z.writestr("inputs_manifest.json", json.dumps(zm2))
        nolist = FS.status(raw, freeze_digest=dig)
        d, raw, dig, zm = fresh()
        open(os.path.join(raw, "research", "X5.xls"), "wb").write(b"other bytes\n")
        badconv = FS.status(raw, freeze_digest=dig)
        check("frozen store WRONG: an .xls whose bytes differ and that the zip does not list as converted, or whose "
              "bytes are not the zip's recorded sha256 -> WRONG",
              nolist["state"] == FS.WRONG and nolist["converted"] == 16 and badconv["state"] == FS.WRONG and
              badconv["differ_names"] == ["research/X5.xls"])
        d, raw, dig, zm = fresh()
        os.remove(os.path.join(raw, "E0.csv"))
        mis = FS.status(raw, freeze_digest=dig)
        d, raw, dig, zm = fresh()
        os.remove(os.path.join(d, "cache", "macro", FS.ZIP_NAME))
        nozip = FS.status(raw, freeze_digest=dig)
        check("frozen store ABSENT: one of the files missing, or no zip -> ABSENT (NOT RUN) with the counts",
              mis["state"] == FS.ABSENT and mis["missing_names"] == ["E0.csv"] and nozip["state"] == FS.ABSENT and
              nozip["zip"] == "not found" and nozip["differ"] == 17 and "5 exact + 0 converted" in
              nozip["why"])
        n0 = list(FS.NOT_RUN)
        got = []
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g_ok = FS.gate(lambda n, c, dt="": got.append((n, c)), "X", ok)
            g_ab = FS.gate(lambda n, c, dt="": got.append((n, c)), "Y", mis)
            g_wr = FS.gate(lambda n, c, dt="": got.append((n, c)), "Z", dif)
        added = FS.NOT_RUN[len(n0):]
        FS.NOT_RUN[:] = n0
        check("frozen store gate: CORRECT -> run (True, nothing printed); ABSENT -> one loud NOT RUN line, counted; "
              "WRONG -> one FAIL through check(), not counted as NOT RUN",
              g_ok and not g_ab and not g_wr and added == ["Y"] and got == [("Z [frozen input store present but WRONG]",
                                                                            False)] and
              buf.getvalue().strip().startswith("NOT RUN (needs the frozen input store): Y (zip found;"))
    finally:
        FS.manifest = keep
    empty = FS.status(tempfile.mkdtemp())
    check("frozen store: the registered manifest (239 lines, sha256 ce51b176...) is read; an empty folder -> ABSENT, 239 "
          "missing, zip not found", len(FS.manifest()) == 239 and empty["state"] == FS.ABSENT and
          empty["missing"] == 239 and empty["zip"] == "not found")
    check("final line (run_tests.py): 'ALL TESTS PASSED' / 'ALL TESTS PASSED (2 checks not run: ...)' / 'k FAILED: ... "
          "(n not run)' -- a failure with NOT RUN present never prints ALL TESTS PASSED",
          FS.final_line([], []) == "ALL TESTS PASSED" and
          FS.final_line([], ["a", "b"]) == "ALL TESTS PASSED (2 checks not run: need the frozen input store)" and
          FS.final_line(["x"], ["a"]) == "1 FAILED: x (1 check not run: need the frozen input store)" and
          FS.final_line(["x", "y"], []) == "2 FAILED: x, y" and
          "print(\"\\n\" + _FS.final_line(failures))" in open(os.path.join(ROOT, "tests", "run_tests.py")).read())


def part_d6(check):
    """Referee M10 / checker SHOULD 1: engine_lines_d6 (the D6 path) computes 'risk2' as engine_lines does, with the
    engine part (live.compute, the D6 splice and fallbacks, the rate splice) replaced by invented stand-ins."""
    import contextlib
    import types
    from gm import config as CF
    from gm import execution as EX
    from tools.gm_live import d6 as D6
    from tools.gm_live import live as L
    from tools.gm_live import rates as RT
    R, D, S, days = invented_panel(seed=9)

    def compute(M):
        return {"R": R, "D": D, "S": S, "days": days, "cfg": CF.A1_INCUMBENT,
                "bk": EX.run_k1(R, CF.A1_INCUMBENT, D, S, days, seal=None)}
    P = types.SimpleNamespace(build=lambda: (R, None, None, pd.Series(0.001, index=R.index)))
    M = {"P": P, "CF": CF}
    null = contextlib.nullcontext
    keep = (RC.filled, RT.spliced, RT.uk_stop_month, RT.uk_fallback, D6.spliced_gb, D6.uk_gaps, D6.uk_fallback_months,
            L.compute)
    RC.filled = lambda M_, f: null()
    RT.spliced = lambda M_, raw: null([])
    RT.uk_stop_month = lambda P_: None
    RT.uk_fallback = lambda M_, m0: null()
    D6.spliced_gb = lambda M_, d6: null([])
    D6.uk_gaps = lambda P_: []
    D6.uk_fallback_months = lambda M_, g: null()
    L.compute = compute
    try:
        _a, _ra, plain = RC.engine_lines(M, "raw", None, True)
        _b, _rb, dpath = RC.engine_lines(M, "raw", None, True, {"state": "invented"})
        _c, _rc, d_off = RC.engine_lines(M, "raw", None, True, {"state": "invented"}, risk2=False)
        _e, _re, d_none = RC.engine_lines(M, "raw", None, False, {"state": "invented"})
    finally:
        (RC.filled, RT.spliced, RT.uk_stop_month, RT.uk_fallback, D6.spliced_gb, D6.uk_gaps, D6.uk_fallback_months,
         L.compute) = keep
    check("D6 path: engine_lines_d6 runs 'risk2' after 'risk' and computes both exactly as the path without D6 does "
          "(every key of each run); risk2=False leaves it out; risk=False with risk2 unset leaves out both",
          list(dpath)[-2:] == [RC.RISK, RC.RISK2] and run_equal(dpath[RC.RISK2], plain[RC.RISK2]) and
          run_equal(dpath[RC.RISK], plain[RC.RISK]) and RC.RISK2 not in d_off and RC.RISK in d_off and
          not (set(d_none) & set(RC.SHADOW)) and dpath[RC.RISK2]["cfg"]["name"] == "gm-3.1.0-risk2")


def part_order(check):
    """Checker SHOULD 2: 'risk' before 'risk2' in every output (lines order, returns rows, status sections)."""
    res = fake_res(last="2026-11", days_to="2026-12-04")
    rev = dict(res, lines={k: res["lines"][k] for k in [RC.RISK2, RC.RISK] + [k for k in res["lines"]
                                                                              if k not in RC.SHADOW]})
    gr = {k: {"ok": True} for k in RC.ALL + RC.SHADOW}
    comp = RC.compute_returns(rev, pd.Period("2026-11", "M"), gr, True)
    lns = [x[1] for x in comp if x[0] == "2026-11"]
    rows, _a, _r = RC.returns_update([], comp, "t", RC.D5_VERSION)
    st = RC.status_text("t", "## Result: PASS\n", {k: {"months": 1, "missing": 0, "nonzero": 1, "corr": 1.0,
                                                        "maxdiff": 0.0, "meandiff": 0.0, "rule": "corr", "ok": True}
                                                    for k in RC.ALL + RC.SHADOW}, rows, [], [], [], "",
                        {"flags": []}, pd.Period("2026-11", "M"), {})
    check("order: SHADOW = ('risk', 'risk2'); shadow_here, the returns rows and the status list 'risk' before 'risk2' "
          "whatever order the lines dict holds", RC.SHADOW == (RC.RISK, RC.RISK2) and
          RC.shadow_here({RC.RISK2: 1, RC.RISK: 1}) == RC.SHADOW and lns[-2:] == [RC.RISK, RC.RISK2] and
          st.index("## The eleventh line") < st.index("## The twelfth line") and
          st.index("\n  risk  months") < st.index("\n  risk2 months"))


def part_d5_evaluate(check):
    """Checker plant R5: d5_evaluate itself passes 'risk2' to line_reasons (series list and states invented)."""
    keep = (SRC.series_list, SRC.check_scope, SRC.evaluate, SRC.line_reasons)
    seen = {}
    SRC.series_list = lambda P_, DL_: []
    SRC.check_scope = lambda sl: []
    SRC.evaluate = lambda sl, days, today, months: {"months": [], "rows": []}
    SRC.line_reasons = lambda res_, ev, lines: seen.setdefault("lines", list(lines)) and {}
    try:
        res = fake_res(last="2026-11", days_to="2026-12-04")
        RC.d5_evaluate({"P": None, "DL": None}, res, pd.Period("2026-11", "M"), pd.Timestamp("2026-12-05"))
        res2 = fake_res(last="2026-11", days_to="2026-12-04", with_r2=False)
        RC.d5_evaluate({"P": None, "DL": None}, res2, pd.Period("2026-11", "M"), pd.Timestamp("2026-12-05"))
    finally:
        SRC.series_list, SRC.check_scope, SRC.evaluate, SRC.line_reasons = keep
    check("D5: d5_evaluate hands line_reasons the ten lines (without spx, cash), then 'risk' and 'risk2' when the run "
          "has them", seen.get("lines") == list(RC.LINES) + [RC.RISK, RC.RISK2])


def part_s6(check):
    """Checker SHOULD 6: a shadow line in the run's lines without a GATE R entry is held, never passed by default."""
    res = fake_res(last="2026-11", days_to="2026-12-04")
    gr = {k: {"ok": True} for k in RC.ALL + (RC.RISK,)}
    comp = RC.compute_returns(res, pd.Period("2026-11", "M"), gr, True)
    r2 = [x for x in comp if x[1] == RC.RISK2]
    check("gate R: 'risk2' in the lines but missing from the gate results -> held, 'no GATE R entry for this line'; "
          "the ten lines keep their default", r2 and all(x[3] == RC.HELD and "no GATE R entry" in x[4] for x in r2) and
          all(x[3] == RC.OFFICIAL for x in comp if x[1] == "book"))


def run(check):
    base, A, B = part_engine(check)
    part_lines(check, base, A, B)
    cp = part_gate(check)
    part_first(check, cp)
    part_d5(check)
    part_status(check)
    part_versions(check)
    part_health(check)
    part_frozen(check)
    part_d6(check)
    part_order(check)
    part_d5_evaluate(check)
    part_s6(check)


if __name__ == "__main__":
    fails, n = [], [0]

    def _check(name, cond, detail=""):
        n[0] += 1
        print(("  ok   " if cond else "  FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
        if not cond:
            fails.append(name)
    run(_check)
    print("GM RECORD RISK2 SMOKE OK | %d checks" % n[0] if not fails else "GM RECORD RISK2 SMOKE FAILED: %d" % len(fails))
    sys.exit(1 if fails else 0)
