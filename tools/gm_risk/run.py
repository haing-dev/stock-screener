"""The deciding job of the risk candidate gm-3.0.0-risk (gm/CHANGES.md, entry of 2026-12-10, item 6; consequences 7).

python3 tools/gm_risk/run.py [--raw RAW] [--out DIR] [--trials CSV]      the deciding run (ONE run, step 5 of 7e)
python3 tools/gm_risk/run.py --check-only                                  manifest check + configuration, then stop
python3 tools/gm_risk/run.py --dry [--out DIR]                             manifest check + configuration, then every
                                                                           step on a SMALL SYNTHETIC panel (no book is
                                                                           built on the real store; report and trial
                                                                           rows go to a temporary folder / copy)
Run from the repository root. RAW = the free raw store (default cache/macro/raw); OUT = the run record folder
(default docs/research/global_macro/review_2026-12-10/risk_run); CSV = the trial log (default gm/trials.csv).

What the real run does, in order (nothing is printed between the runs and the measures: a fault in any run stops the
job before any number exists):
  1. manifest: sha256 of tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt must be the registered one; every file of RAW must
     be listed with the same sha256 and no file may be added (prints the sha256 of every input file); else STOP.
  2. configuration: versions, gm code hashes (must equal the freeze record's), config hashes, the name lists of F1-F3
     checked against the panel columns, F2's break-even volatility per market (no data).
  3. inputs built as tools/gm_live/live.py builds them (gm_engine.setup on RAW, gm.panel.build, gm.daily.build,
     gm.signals econ_scores / carry_values / value_values, NYSE days from ^GSPC): once with every loader cut at the seal
     (gm_engine.Cut at 2010-12-31, as the registered design runs) for the sealed design runs, once uncut for the
     2011-2026 lines. Printed: that the two agree on every design month (cells that differ: expected 0).
  4. ten book runs at k = 1 (gm.execution.run_k1), costs x 1, wrappers installed (tools/gm_risk/risk.py): incumbent
     (gm.config.A1_INCUMBENT), candidate (RISK_CANDIDATE), F1, F2, F3 alone; first seal='design', then seal=None.
  5. RISK (i)-(iii) and RETURN exactly as item 6; the reported lines; the consequence 7a / 7b / 7c; the 2011-2026 lines
     after the design block; the GATE R reference series; the trial-log rows (family 'risk', checked against the frozen
     book / pod digest before and after).
"""
import argparse
import contextlib
import datetime as dt
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for _p in (os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "bbgq"), REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from tools.gm_risk import risk as RK  # noqa: E402

JOB_VERSION = "gm_risk run 1.0.0 (%s)" % RK.VERSION
MANIFEST = os.path.join(HERE, "INPUT_MANIFEST_2026-12-10.txt")
MANIFEST_SHA = "ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76"
OUT_DEFAULT = os.path.join(REPO, "docs", "research", "global_macro", "review_2026-12-10", "risk_run")
REPORT_NAME = "RISK_RUN_REPORT.txt"
GATE_R_NAME = "candidate_net_2011-01_2026-09.csv"
FREEZE = os.path.join(REPO, "docs", "research", "registration", "FREEZE_2026-11-28.json")
DESIGN = ("1975-01", "2010-12")
ERAS = (("1975-1989", "1975-01", "1989-12"), ("1990-2010", "1990-01", "2010-12"))
LATE = ("2011-2026", "2011-01", "2026-09")
SER_PC = os.path.join(REPO, "gm", "site_data", "series.csv")


class Stop(Exception):
    """A registered stop: nothing after it is run or printed."""


def sha_file(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ===================================================================================================================
# 1-2 manifest and configuration
# ===================================================================================================================
def check_manifest(raw, out):
    got = sha_file(MANIFEST)
    out("MANIFEST %s sha256 %s | registered %s | %s" % (os.path.relpath(MANIFEST, REPO), got, MANIFEST_SHA,
                                                        "PASS" if got == MANIFEST_SHA else "FAIL"))
    if got != MANIFEST_SHA:
        raise Stop("the manifest file is not the registered one")
    want = {}
    for line in open(MANIFEST, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.strip():
            p, h = line.rsplit(" ", 1)
            want[p] = h
    have = sorted(os.path.relpath(os.path.join(d, f), raw).replace(os.sep, "/")
                  for d, _, fl in os.walk(raw) for f in fl)
    bad = []
    for rel in have:
        h = sha_file(os.path.join(raw, rel))
        tag = "ok" if want.get(rel) == h else ("NOT IN MANIFEST" if rel not in want else "DIFFERS")
        out("INPUT %s %s %s" % (rel, h, tag))
        if tag != "ok":
            bad.append(rel)
    missing = sorted(set(want) - set(have))
    for rel in missing:
        out("INPUT %s MISSING" % rel)
    ok = not bad and not missing and len(have) == len(want)
    out("MANIFEST CHECK %s | %d files in the store, %d listed, %d differ or unlisted, %d missing" % (
        "PASS" if ok else "FAIL", len(have), len(want), len(bad), len(missing)))
    if not ok:
        raise Stop("the input store differs from the manifest")


def print_config(out):
    import gm_engine as GE
    import holdout as HO
    from gm import config as CF
    out("JOB %s | engine %s | gm_engine %s" % (JOB_VERSION, CF.ENGINE_VERSION, GE.VERSION))
    gm_h = GE.gm_code_hashes(os.path.join(REPO, "gm"))
    items = HO.freeze_items(json.load(open(FREEZE, encoding="utf-8")))
    same = gm_h == items["gm_files"]
    ref_same = sha_file(os.path.join(REPO, "tools", "bbgq", "engine_ref.json")) == items["engine_ref_sha"]
    out("GM CODE vs freeze record %s: %s (%d files) | engine_ref.json %s | A1_INCUMBENT hash %s (frozen %s)" % (
        os.path.basename(FREEZE), "IDENTICAL" if same else "DIFFERS", len(gm_h), "IDENTICAL" if ref_same else "DIFFERS",
        CF.cfg_hash(CF.A1_INCUMBENT), items["judged"]))
    if not (same and ref_same and CF.cfg_hash(CF.A1_INCUMBENT) == items["judged"]):
        raise Stop("gm/, engine_ref.json or A1_INCUMBENT differ from the freeze record (item 1: gm/ is not edited)")
    cfgs = configs()
    for lab, cfg in cfgs.items():
        out("CONFIG %-10s %-28s hash %s | vol_floor %s | cost_ceiling %s | gross_weights %s" % (
            lab, cfg["name"], CF.cfg_hash(cfg), "yes" if cfg.get("vol_floor") else "no",
            json.dumps(cfg.get("cost_ceiling")) if cfg.get("cost_ceiling") else "no",
            "written in full (%d columns, not 1.0: %s)" % (len(cfg["gross_weights"]), ", ".join(
                "%s %.1f" % (k, v) for k, v in cfg["gross_weights"].items() if v != 1.0))
            if cfg.get("gross_weights") else "no"))
        RK.check_supported(cfg)
    vf = RK.VOL_FLOOR
    out("F1 ratio %.2f min_group %d groups: %s | never floored: %s" % (
        vf["ratio"], vf["min_group"], "; ".join("%s %s" % (g, ",".join(n)) for g, n in vf["groups"].items()),
        ",".join(RK.UNGROUPED)))


def check_names(out, columns):
    """The F1 / F3 name lists against the panel columns (stop on a mismatch) and F2's break-even per market."""
    from gm import book as B
    for lab, cfg in configs().items():
        pr = RK.validate_config(cfg, columns)
        out("NAMES %-10s vs %d panel columns: %s" % (lab, len(columns), "PASS" if not pr else "FAIL " + "; ".join(pr)))
        if pr:
            raise Stop("config names do not fit the panel columns")
    out("F2 break-even (no data): excluded when the 12-month mean of v* < 20 x c x (n + 1): " + ", ".join(
        "%s %.1f%%" % (k, 20 * B.cost_bp(k)[0] / 1e4 * (B.cost_bp(k)[1] + 1) * 100) for k in columns))


_OVERRIDE = []        # --dry only: the synthetic name lists


def configs():
    from gm import config as CF
    if _OVERRIDE:
        return _OVERRIDE[0]
    return {"incumbent": CF.A1_INCUMBENT, "candidate": RK.RISK_CANDIDATE, "F1 alone": RK.F1_ALONE,
            "F2 alone": RK.F2_ALONE, "F3 alone": RK.F3_ALONE}


# ===================================================================================================================
# 3-4 inputs and runs
# ===================================================================================================================
def build_inputs(raw):
    """-> {"design": (R, D, S, days), "live": (R, D, S, days), "agree": {...}} built as live.py builds them."""
    import gm_engine as GE
    from gm import execution as EX
    from gm import seal as SL
    M = GE.setup(None)
    P, G, DL, BBG = M["P"], M["G"], M["DL"], M["BBG"]
    P.RAW = os.path.abspath(raw)
    P.RD = os.path.join(P.RAW, "research")
    BBG.PATH = os.path.join(P.RD, "bloomberg", "_free_data_reference_run_no_file_.xlsx")
    BBG._CACHE.clear()
    G._SDMX.clear()
    G._PIT.clear()

    def one():
        with contextlib.redirect_stdout(io.StringIO()):       # gm prints full-sample counts: discarded unread
            R, _src, _flag, _rf = P.build()
            D = DL.build()
            gspc = DL.yahoo_daily("^GSPC")
            S = {"E": G.econ_scores(R), "C": G.carry_values(R), "V": G.value_values(R)}
        G._SDMX.clear()
        G._PIT.clear()
        return R, D, S, gspc

    T = SL.resolve(SL.DESIGN)
    with GE.Cut(M, str(T.date())):
        Rd, Dd, Sd, gd = one()
    after_empty = bool(Rd.loc[Rd.index > pd.Period(T, "M")].isna().all().all()) and \
        bool(Dd.loc[Dd.index > T].isna().all().all())
    if not after_empty:
        raise SL.SealBreach("design inputs: a value dated after %s reached the engine" % T.date())
    Rd, Dd, Sd, gd = SL.cut_inputs(T, Rd, Dd, Sd, gd)
    days_d = EX.nyse_days(seal="design", gspc=gd)
    Rl, Dl, Sl, gl = one()
    days_l = EX.nyse_days(seal=None, gspc=gl)
    agree = {"R": _ndiff(Rd, SL.cut_inputs(T, Rl)), "D": _ndiff(Dd, SL.cut_inputs(T, Dl))}
    for k in Sd:
        agree["S." + k] = _ndiff(Sd[k], SL.cut_inputs(T, Sl[k]))
    agree["days"] = int(len(days_d.symmetric_difference(days_l[days_l <= T])))
    return {"design": (Rd, Dd, Sd, days_d), "live": (Rl, Dl, Sl, days_l), "agree": agree, "M": M}


def _ndiff(a, b):
    b = b.reindex(index=a.index, columns=a.columns)
    x, y = a.to_numpy(dtype="float64"), b.to_numpy(dtype="float64")
    na, nb = np.isnan(x), np.isnan(y)
    return int(((na != nb) | (~na & ~nb & (x != y))).sum())


def run_books(inputs, seal):
    """Five books at k = 1, costs x 1, wrappers installed. -> {label: {"bk": run output, "rec": capture record}}."""
    from gm import execution as EX
    R, D, S, days = inputs
    out = {}
    with RK.installed():
        for lab, cfg in configs().items():
            with RK.capture() as cap, contextlib.redirect_stdout(io.StringIO()):
                bk = EX.run_k1(R, cfg, D, S, days, seal=seal)
            if len(cap) != 1 or cap[0].get("pos_after_cap") is None:
                raise RuntimeError("capture: expected one gm.book.run record with the capped positions, got %d" %
                                   len(cap))
            out[lab] = {"bk": bk, "rec": cap[0], "cfg": cfg}
    if RK.is_installed():
        raise RuntimeError("wrappers still installed after the runs")
    return out


# ===================================================================================================================
# 5 measures (pure functions of run outputs)
# ===================================================================================================================
def _months(s, a, b):
    s = s.loc[pd.Period(a, "M"):pd.Period(b, "M")]
    return s.index[s.notna()]


def contributions(bk):
    """position_i (decided at m-1) x the k = 1 return of i in m, before costs (fraction of capital)."""
    RE = bk["R_earn"].reindex(index=bk["pos"].index, columns=bk["pos"].columns)
    return bk["pos"].shift(1) * RE


def largest_loss(bk, a, b, k=5):
    """(i): min over earning months m in a..b (net present) and markets. -> (value or nan, [(market, month, value)])."""
    m = _months(bk["net"], a, b)
    c = contributions(bk).reindex(m)
    st = c.stack()
    if not len(st):
        return float("nan"), []
    st = st.sort_values()
    worst = [(str(i[1]), str(i[0]), float(v)) for i, v in st.head(k).items()]
    return float(st.iloc[0]), worst


def limit_share(bk, rec, a, b):
    """(ii): share of earning months m in a..b (net present) whose position decided at m-1 was cut by the gross limit
    (the config's own weighted gross after the per-market cap > gross_cap). -> (share or nan, months, cut months)."""
    cut, _g = RK.limit_cut(rec)
    m = _months(bk["net"], a, b)
    if not len(m):
        return float("nan"), 0, 0
    c = cut.shift(1).reindex(m).fillna(False).astype(bool)
    return float(c.mean()), int(len(m)), int(c.sum())


def cost_per_risk(bk, a, b):
    """(iii): (mean monthly cost charged x 12) / (std of monthly gross x sqrt 12) over earning months a..b; cost charged
    = gross - net (the cost the engine subtracts in that month). -> (ratio or nan, cost in % of capital a year)."""
    m = _months(bk["net"], a, b)
    if len(m) < 2:
        return float("nan"), float("nan")
    g = bk["gross"].reindex(m)
    ch = (bk["gross"] - bk["net"]).reindex(m)
    sd = float(g.std() * np.sqrt(12))
    cy = float(ch.mean() * 12)
    return (cy / sd if sd > 0 else float("nan")), cy * 100


def net2x(bk):
    """The net return at twice the costs: gross - 2 x cost charged = 2 x net - gross (gm.book._finish line
    net = gross - cost_mult x cost; positions do not depend on cost_mult)."""
    return 2 * bk["net"] - bk["gross"]


def era_stats(r):
    r = r.dropna()
    if len(r) < 12:
        return None
    cum = (1 + r).cumprod()
    return {"n": len(r), "ret": r.mean() * 12, "vol": r.std() * np.sqrt(12),
            "sr": r.mean() / r.std() * np.sqrt(12) if r.std() > 0 else float("nan"), "worst_month": r.min(),
            "worst_fall": float((cum / cum.cummax() - 1).min()), "skew": float(r.skew()), "kurt": float(r.kurt())}


def fmt_stats(s):
    if s is None:
        return "n/a (fewer than 12 months)"
    return ("months %d | return %.2f%%/yr | volatility %.2f%% | Sharpe %.3f | worst month %.2f%% | worst fall %.1f%% | "
            "skew %.2f | excess kurtosis %.2f" % (s["n"], s["ret"] * 100, s["vol"] * 100, s["sr"],
                                                 s["worst_month"] * 100, s["worst_fall"] * 100, s["skew"], s["kurt"]))


def touched(mask, a, b):
    """Market-months set in mask within decision months a..b: total and per market (nonzero only)."""
    if mask is None:
        return 0, {}
    x = mask.loc[pd.Period(a, "M"):pd.Period(b, "M")].fillna(False).astype(bool)
    per = x.sum()
    return int(per.sum()), {k: int(v) for k, v in per.items() if v > 0}


def exits_reentries(excl, pos, a, b):
    """F2 exits (excluded at t, not at t-1) and re-entries (not excluded at t, excluded at t-1) in decision months
    a..b, with the one-way cost of the trade out (|position at t-1|) and back in (|position at t|), % of capital."""
    from gm import book as B
    if excl is None:
        return 0, 0, 0.0, 0.0
    e = excl.fillna(False).astype(bool)
    prev = e.shift(1).fillna(False).astype(bool)
    ex = (e & ~prev).loc[pd.Period(a, "M"):pd.Period(b, "M")]
    re_ = (~e & prev).loc[pd.Period(a, "M"):pd.Period(b, "M")]
    ow = pd.Series({k: B.cost_bp(k)[0] / 1e4 for k in pos.columns})
    p = pos.reindex(index=e.index, columns=e.columns)
    c_out = float((p.shift(1).abs().reindex(ex.index).where(ex) * ow).sum().sum())
    c_in = float((p.abs().reindex(re_.index).where(re_) * ow).sum().sum())
    return int(ex.sum().sum()), int(re_.sum().sum()), c_out * 100, c_in * 100


def gross_notional(bk, a, b, weights=None):
    """Gross notional held in earning months a..b (|position decided at m-1| summed; weighted by `weights` if given):
    (mean, largest)."""
    m = _months(bk["net"], a, b)
    p = bk["pos"].shift(1).reindex(m).abs()
    if weights is not None:
        p = p * pd.Series({k: weights.get(k, 1.0) for k in p.columns})
    g = p.sum(axis=1)
    return (float(g.mean()), float(g.max())) if len(g) else (float("nan"), float("nan"))


def era_excl(h, mx, form_mult):
    """F2 under the R13 era-cost table: h x the era multiplier of the month the trade's cost is charged (the month
    after the decision month, repairs2's convention) > max."""
    return (h.mul(form_mult, axis=0) > mx).fillna(False).astype(bool)


def decide(m):
    """Consequence (7a / 7b / 7c) from the measures dict; a RISK measure that cannot be computed fails (7f), a RETURN
    that cannot be computed does not hold (7f)."""
    ri = m["i"]
    i_ok = np.isfinite(ri["cand"]) and np.isfinite(ri["inc"]) and ri["cand"] > ri["inc"]
    ii_ok = True
    for era in m["ii"]:
        x = m["ii"][era]
        if not (np.isfinite(x["inc"]) and np.isfinite(x["cand"])):
            ii_ok = False
        elif x["inc"] == 0:
            x["na"] = True
        elif not x["cand"] < x["inc"]:
            ii_ok = False
    r3 = m["iii"]
    iii_ok = np.isfinite(r3["cand"]) and np.isfinite(r3["inc"]) and r3["cand"] <= r3["inc"]
    r = m["ret"]
    from gm import config as CF
    ret_ok = bool(r.get("identical", False)) or (np.isfinite(r.get("lb95", float("nan"))) and
                                                 r["lb95"] > CF.NI_MARGIN)
    risk_ok = i_ok and ii_ok and iii_ok
    cons = "7a" if risk_ok and ret_ok else ("7b" if risk_ok else "7c")
    return {"i": i_ok, "ii": ii_ok, "iii": iii_ok, "risk": risk_ok, "return": ret_ok, "consequence": cons}


# ===================================================================================================================
# 5 the report
# ===================================================================================================================
def report(runs_d, runs_l, out, pc_series=None, era_mult_fn=None):
    """Prints the design block, the consequence, then the 2011-2026 block. Returns (decision, measures)."""
    from gm import book as B
    from gm import config as CF
    from gm import stats as ST
    a, b = DESIGN
    inc, cand = runs_d["incumbent"], runs_d["candidate"]
    m = {"ii": {}}
    out("")
    out("=" * 100)
    out("DESIGN BLOCK: sealed runs (seal='design'), k = 1, costs x 1, earning months %s..%s" % (a, b))
    out("=" * 100)
    # (i)
    vi, wi = largest_loss(inc["bk"], a, b)
    vc, wc = largest_loss(cand["bk"], a, b)
    m["i"] = {"inc": vi, "cand": vc}
    out("RISK (i) largest single-market loss (position decided at m-1 x k = 1 return in m, before costs, fraction of "
        "capital): incumbent %.5f | candidate %.5f | holds if the candidate's is strictly above: %s" % (
            vi, vc, "HOLDS" if np.isfinite(vi) and np.isfinite(vc) and vc > vi else "DOES NOT HOLD"))
    for lab, w in (("incumbent", wi), ("candidate", wc)):
        out("   five largest losses %-9s: %s" % (lab, "; ".join("%s %s %.5f" % x for x in w)))
    # (ii)
    for era, ea, eb in ERAS:
        si, ni, ci = limit_share(inc["bk"], inc["rec"], ea, eb)
        sc, nc, cc = limit_share(cand["bk"], cand["rec"], ea, eb)
        m["ii"][era] = {"inc": si, "cand": sc}
        verdict = ("NOT APPLICABLE (incumbent 0), counts as held" if si == 0 else
                   ("HOLDS" if np.isfinite(si) and np.isfinite(sc) and sc < si else "DOES NOT HOLD"))
        out("RISK (ii) %s share of earning months cut by the 5x limit (own weighted gross after the per-market cap > "
            "5.0): incumbent %.4f (%d of %d) | candidate %.4f (%d of %d) | %s" % (era, si, ci, ni, sc, cc, nc, verdict))
    # (iii)
    ri, ci_ = cost_per_risk(inc["bk"], a, b)
    rc, cc_ = cost_per_risk(cand["bk"], a, b)
    m["iii"] = {"inc": ri, "cand": rc}
    out("RISK (iii) cost per unit of risk (mean cost charged x 12 / std of monthly gross x sqrt 12): incumbent %.5f "
        "(cost %.3f%% of capital a year) | candidate %.5f (cost %.3f%% a year) | holds if not higher: %s" % (
            ri, ci_, rc, cc_, "HOLDS" if np.isfinite(ri) and np.isfinite(rc) and rc <= ri else "DOES NOT HOLD"))
    # RETURN
    ni_ = inc["bk"]["net"].loc[pd.Period(a, "M"):pd.Period(b, "M")]
    nc_ = cand["bk"]["net"].loc[pd.Period(a, "M"):pd.Period(b, "M")]
    r = ST.paired_sr_test(ni_, nc_, n=10000, block=6, seed=CF.TEST_SEED)
    m["ret"] = r
    out("RETURN 7.7 H1: gm.stats.paired_sr_test(incumbent net, candidate net, n=10000, block=6, seed=%d) on common "
        "earning months: n %d (432 expected) | dSR %.4f | lb95 %s | p %.4f%s | holds if identical or lb95 > %.2f "
        "strictly: %s" % (CF.TEST_SEED, r["n"], r["dsr"], "%.4f" % r["lb95"] if np.isfinite(r["lb95"]) else "nan",
                          r["p"], " | IDENTICAL" if r.get("identical") else "", CF.NI_MARGIN,
                          "HOLDS" if (r.get("identical") or (np.isfinite(r["lb95"]) and r["lb95"] > CF.NI_MARGIN))
                          else "DOES NOT HOLD"))
    i2 = net2x(inc["bk"]).loc[pd.Period(a, "M"):pd.Period(b, "M")]
    c2 = net2x(cand["bk"]).loc[pd.Period(a, "M"):pd.Period(b, "M")]
    nf = ST.noninferiority(ni_, nc_, i2, c2)
    t = nf["tail"]
    out("   printed, not gating: gm.stats.noninferiority H1 %s, H2 dSR at twice the costs %.4f, H3 (tail test 5) %s "
        "[%s]" % (nf["H1"], nf.get("H2_dsr_2x", float("nan")), nf["H3"], _tail_txt(t)))
    j = pd.concat([ni_, nc_], axis=1).dropna()
    ki = 0.10 / (j.iloc[:, 0].std() * np.sqrt(12))
    kc = 0.10 / (j.iloc[:, 1].std() * np.sqrt(12))
    t10 = ST.tail_test(j.iloc[:, 0] * ki, j.iloc[:, 1] * kc)
    out("   H3 with both books rescaled to 10%% realised volatility over %s..%s (factors %.3f / %.3f): %s [%s]" % (
        a, b, ki, kc, t10["pass"], _tail_txt(t10)))
    dec = decide(m)
    out("")
    out("DECISION | (i) %s | (ii) %s | (iii) %s | RISK %s | RETURN %s | CONSEQUENCE %s" % (
        _hold(dec["i"]), _hold(dec["ii"]), _hold(dec["iii"]), _hold(dec["risk"]), _hold(dec["return"]),
        dec["consequence"]))
    out({"7a": "7a: RISK and RETURN hold -> gm-3.0.0-risk becomes the live line 'risk' beside the frozen book (no test "
               "behind it; the frozen book stays the headline and the book of record).",
         "7b": "7b: RISK holds, RETURN does not -> the live line 'risk' labelled 'shadow: lowered the 1975-2010 Sharpe "
               "by more than the 0.10 margin'; headline unchanged.",
         "7c": "7c: a RISK measure fails -> no live line; the entry closes as 'did not do what it is for'; nothing "
               "changes."}[dec["consequence"]])
    out("   (applied only after the independent check of this run, CHECK_RISK_RUN.md, 7e step 6)")
    # reported lines, design
    out("")
    out("REPORTED, NO GATE (design months)")
    for lab in runs_d:
        for era, ea, eb in ERAS:
            out("  %-9s %s net  %s" % (lab, era, fmt_stats(era_stats(runs_d[lab]["bk"]["net"].loc[ea:eb]))))
    for lab in runs_d:
        if lab in ("incumbent", "candidate"):
            continue
        x = runs_d[lab]
        v_, _w = largest_loss(x["bk"], a, b)
        sh = [limit_share(x["bk"], x["rec"], ea, eb) for _e, ea, eb in ERAS]
        r_, cy_ = cost_per_risk(x["bk"], a, b)
        out("  %-9s RISK measures, described only (never chosen between): (i) %.5f | (ii) %s | (iii) %.5f (cost "
            "%.3f%%/yr)" % (lab, v_, " / ".join("%s %.4f" % (e[0], s[0]) for e, s in zip(ERAS, sh)), r_, cy_))
    if pc_series is not None:
        pc = pc_series.loc[pd.Period(a, "M"):pd.Period(b, "M")]
        jj = pd.concat([inc["bk"]["net"].rename("cloud"), pc.rename("pc")], axis=1).dropna()
        for era, ea, eb in ERAS:
            out("  PC record %s (gm/site_data/series.csv book) %s" % (era, fmt_stats(era_stats(pc.loc[ea:eb]))))
        out("  incumbent (this run) vs PC record 1975-2010: correlation %.4f over %d common months" % (
            jj.corr().iloc[0, 1] if len(jj) > 2 else float("nan"), len(jj)))
    _touch_lines(runs_d, ERAS, out, era_mult_fn)
    # late block
    out("")
    out("=" * 100)
    out("2011-01..2026-09 (seal=None runs; described only: the holdout is spent; these lines change no consequence)")
    out("=" * 100)
    la, lb = LATE[1], LATE[2]
    for lab in runs_l:
        out("  %-9s %s net  %s" % (lab, LATE[0], fmt_stats(era_stats(runs_l[lab]["bk"]["net"].loc[la:lb]))))
    vi, wi = largest_loss(runs_l["incumbent"]["bk"], la, lb)
    vc, wc = largest_loss(runs_l["candidate"]["bk"], la, lb)
    out("  largest single-market loss: incumbent %.5f | candidate %.5f" % (vi, vc))
    for lab in runs_l:
        s_, n_, c_ = limit_share(runs_l[lab]["bk"], runs_l[lab]["rec"], la, lb)
        r_, cy_ = cost_per_risk(runs_l[lab]["bk"], la, lb)
        out("  %-9s limit binding %.4f (%d of %d) | cost per unit of risk %.5f | cost %.3f%%/yr" % (
            lab, s_, c_, n_, r_, cy_))
    _touch_lines(runs_l, (LATE,), out, None)
    return dec, m


def _hold(x):
    return "HOLDS" if x else "FAILS"


def _tail_txt(t):
    keys = [k for k in t if k != "pass"]
    return ", ".join("%s %s" % (k, ("%.4f" % t[k]) if isinstance(t[k], (float, np.floating)) else t[k]) for k in keys)


def _touch_lines(runs, eras, out, era_mult_fn):
    from gm import book as B
    for lab in runs:
        bk = runs[lab]["bk"]
        cfg = runs[lab]["cfg"]
        for era, ea, eb in eras:
            if cfg.get("vol_floor"):
                n1, per1 = touched(bk.get("f1_floor"), ea, eb)
                out("  %-9s %s F1 market-months floored %d | per market %s" % (lab, era, n1, _per(per1)))
            if cfg.get("cost_ceiling"):
                n2, per2 = touched(bk.get("f2_excl"), ea, eb)
                ne, nr, co, ci = exits_reentries(bk.get("f2_excl"), bk["pos"], ea, eb)
                out("  %-9s %s F2 market-months excluded %d | exits %d (cost out %.4f%% of capital in total), "
                    "re-entries %d (cost in %.4f%%) | per market %s" % (lab, era, n2, ne, co, nr, ci, _per(per2)))
                if era_mult_fn is not None:
                    h = bk.get("f2_h")
                    mult = era_mult_fn(h.index)
                    xe = era_excl(h, cfg["cost_ceiling"]["max"], mult)
                    n3, per3 = touched(xe, ea, eb)
                    out("  %-9s %s F2 under the R13 era-cost table (repairs2 form 'a': x6 to 1992-12, x2 "
                        "1993-01..2002-12, by the month the cost is charged) would exclude %d market-months | per "
                        "market %s" % (lab, era, n3, _per(per3)))
            if cfg.get("gross_weights") or lab == "incumbent":
                mu, mx = gross_notional(bk, ea, eb)
                wmu, wmx = gross_notional(bk, ea, eb, cfg.get("gross_weights"))
                out("  %-9s %s gross notional unweighted mean %.2f largest %.2f | weighted (own weights) mean %.2f "
                    "largest %.2f" % (lab, era, mu, mx, wmu, wmx))
    if era_mult_fn is None and any(runs[l]["cfg"].get("cost_ceiling") for l in runs) and eras is ERAS:
        out("  F2 under the R13 era-cost table: not printed (tools/bbgq/lib/repairs2.py could not be read unchanged)")


def _per(d):
    return ", ".join("%s %d" % kv for kv in sorted(d.items(), key=lambda kv: -kv[1])) or "none"


def era_mult_reader(out):
    """The R13 era-cost multipliers read from tools/bbgq/lib/repairs2.py unchanged (era_mult, form 'a'), placed on the
    decision month t by the month the cost is charged (t + 1). -> function(index) -> Series, or None."""
    try:
        import repairs2 as R2
        p = os.path.join(REPO, "tools", "bbgq", "lib", "repairs2.py")
        out("R13 era table: tools/bbgq/lib/repairs2.py sha256 %s, read unchanged (ERA_MULT %s)" % (
            sha_file(p), [(str(x), y) for x, y in R2.ERA_MULT]))

        def f(index):
            charged = pd.PeriodIndex(index, freq="M") + 1
            return pd.Series(R2.era_mult(charged, "a").to_numpy(), index=index)
        return f
    except Exception as e:  # noqa: BLE001
        out("R13 era table: not read (%s)" % type(e).__name__)
        return None


# ===================================================================================================================
# trial log, GATE R series
# ===================================================================================================================
def trial_rows(runs, when, tag):
    from gm import config as CF
    from gm import stats as ST
    rows = []
    for lab, x in runs.items():
        bk, cfg = x["bk"], x["cfg"]
        d, e = ST.summary(bk["net"]), ST.summary(bk["net"], *ST.EXTRA)
        rows.append({"when": when, "trial": "risk:%s:%s" % (lab.replace(" ", "-"), tag), "family": "risk",
                     "hash": CF.cfg_hash(cfg), "sr_9010": round(d["sr"], 3), "t_9010": round(d["t"], 2),
                     "maxdd_9010": round(d["maxdd"], 3), "sr_7589": round(e["sr"], 3),
                     "turnover": round(float(ST.cut(bk["turnover"], *ST.DESIGN).mean() * 12), 1),
                     "note": "%s; k=1; costs x1; %s" % (RK.VERSION, "seal=design" if tag == "design" else
                                                         "seal=None run (2011-2026 lines)"),
                     "config": json.dumps(cfg, sort_keys=True, default=list)})
    return rows


def append_trials(rows, path, out):
    """Appends through gm.trials.log_row (LOG pointed at `path` for the call); checks the frozen book / pod digest."""
    import diag_a2 as DG
    from gm import trials as TR
    before = DG.trial_rows_digest(path)[:2]
    old = TR.LOG
    TR.LOG = path
    try:
        for r in rows:
            TR.log_row(r)
    finally:
        TR.LOG = old
    after = DG.trial_rows_digest(path)[:2]
    out("TRIAL LOG %s: %d rows appended with family 'risk' | book / pod digest before %s (%d rows), after %s (%d rows): "
        "%s" % (os.path.relpath(path, REPO) if path.startswith(REPO) else path, len(rows), before[0][:16], before[1],
                after[0][:16], after[1], "UNCHANGED" if before == after else "CHANGED (FAULT)"))
    return before == after


def save_gate_r(bk, folder, out):
    s = bk["net"].loc[pd.Period(LATE[1], "M"):pd.Period(LATE[2], "M")]
    p = os.path.join(folder, GATE_R_NAME)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write("month,net\n")
        for k, v in s.items():
            f.write("%s,%s\n" % (k, "" if pd.isna(v) else "%.10f" % v))
    out("GATE R reference (candidate monthly net %s..%s, seal=None run, %d months, %d present): %s sha256 %s" % (
        LATE[1], LATE[2], len(s), int(s.notna().sum()), os.path.relpath(p, REPO) if p.startswith(REPO) else p,
        sha_file(p)))
    return p


# ===================================================================================================================
# synthetic panel (--dry; also used by tests/gm_risk_smoke.py)
# ===================================================================================================================
SYN_MK = ["eq_us_spx", "eq_jp_nikkei", "eq_gb_ftse", "eq_de_dax", "bd_us_2y", "st_de_2y", "st_jp_2y", "bd_us_5y",
          "st_gb_5y", "bd_us_10y", "bd_us_30y", "bd_de_10y", "bd_jp_10y", "fx_eur", "fx_jpy", "fx_gbp", "fx_brl",
          "cm_wti", "cm_natgas", "cm_gasoline", "cm_gold", "cm_aqr_ew", "sp_us_2s10s"]
SYN_DAILY = ["eq_us_spx", "eq_jp_nikkei", "bd_us_10y", "fx_eur", "fx_brl", "cm_wti"]


def synth(seed=5, end="2026-11"):
    """Small synthetic panel with real names (so the F1 groups and F2 cost classes apply): R, S (E, C, V), D, gspc.
    fx_brl is pinned (tiny volatility) in 1995-1998, eq_us_spx is calm throughout (F2 excludes it), bd_us_2y is calm
    from 2000 (F1 floors it, F2 may exclude it)."""
    rng = np.random.default_rng(seed)
    idx = pd.period_range("1975-01", end, freq="M")
    sd = {k: (0.012 if k.startswith(("bd_", "st_")) else 0.035) for k in SYN_MK}
    sd["eq_us_spx"] = 0.0015
    R = pd.DataFrame({k: rng.normal(0.002, sd[k], len(idx)) for k in SYN_MK}, index=idx)
    pin = (idx >= pd.Period("1995-01", "M")) & (idx <= pd.Period("1998-12", "M"))
    R.loc[pin, "fx_brl"] = rng.normal(0.0, 0.0008, pin.sum())
    R.loc[pd.Period("1999-01", "M"), "fx_brl"] = -0.35
    calm = idx >= pd.Period("2000-01", "M")
    R.loc[calm, "bd_us_2y"] = rng.normal(0.0002, 0.0004, calm.sum())
    R.loc[:pd.Period("1979-12", "M"), "cm_gold"] = np.nan
    S = {k: pd.DataFrame(rng.normal(0, 1, (len(idx), len(SYN_MK))), index=idx, columns=SYN_MK) for k in "ECV"}
    S["E"] = np.tanh(S["E"] / 2)
    days = pd.bdate_range("1980-01-01", (idx[-1] + 1).to_timestamp() - pd.Timedelta(days=1))
    D = pd.DataFrame(rng.normal(0, 0.008, (len(days), len(SYN_DAILY))), index=days, columns=SYN_DAILY)
    gspc = pd.Series(np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(days)))) * 100, index=days)
    return R, S, D, gspc


def synth_inputs(seed=5):
    from gm import execution as EX
    from gm import seal as SL
    R, S, D, gspc = synth(seed)
    T = SL.resolve(SL.DESIGN)
    Rd, Dd, Sd, gd = SL.cut_inputs(T, R, D, S, gspc)
    return {"design": (Rd, Dd, Sd, EX.nyse_days(seal="design", gspc=gd)),
            "live": (R, D, S, EX.nyse_days(seal=None, gspc=gspc))}


def synth_configs():
    """The registered configs with F1 / F3 name lists cut to the synthetic columns (same values)."""
    cols = set(SYN_MK)
    out = {}
    for lab, cfg in configs().items():
        c = json.loads(json.dumps(cfg, default=list))
        if c.get("vol_floor"):
            c["vol_floor"]["groups"] = {g: [k for k in n if k in cols] for g, n in c["vol_floor"]["groups"].items()}
        if c.get("gross_weights"):
            c["gross_weights"] = {k: v for k, v in c["gross_weights"].items() if k in cols}
        c["x1_seasonal"] = list(cfg.get("x1_seasonal") or [])
        out[lab] = c
    return out


# ===================================================================================================================
# main
# ===================================================================================================================
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.path.join(REPO, "cache", "macro", "raw"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--trials", default=os.path.join(REPO, "gm", "trials.csv"))
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args(argv)
    if os.path.abspath(os.getcwd()) != REPO:
        print("STOP: run from the repository root (%s)" % REPO)
        return 2
    lines = []

    def out(s=""):
        lines.append(str(s))
        print(s, flush=True)

    t0 = time.time()
    out("%s | started %s UTC | mode %s" % (JOB_VERSION, dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                                          "dry (synthetic)" if a.dry else ("check-only" if a.check_only else "REAL")))
    try:
        check_manifest(os.path.abspath(a.raw), out)
        print_config(out)
    except Stop as e:
        out("STOP: %s. Nothing was run." % e)
        return 1
    if a.check_only:
        out("CHECK-ONLY: stopped after the manifest check and the configuration print; no book was built.")
        return 0
    folder = a.out or (tempfile.mkdtemp(prefix="gm_risk_dry_") if a.dry else OUT_DEFAULT)
    os.makedirs(folder, exist_ok=True)
    trials = a.trials
    if a.dry:
        tmp_tr = os.path.join(folder, "trials_copy.csv")
        shutil.copy(a.trials, tmp_tr)
        trials = tmp_tr
    from gm import seal as SL
    try:
        if a.dry:
            inputs = synth_inputs()
            _OVERRIDE[:] = [synth_configs()]
            out("DRY: synthetic panel %d markets x %d months; name lists cut to its columns" % (
                inputs["live"][0].shape[1], inputs["live"][0].shape[0]))
        else:
            inputs = build_inputs(a.raw)
            out("INPUTS built (%.0fs): design inputs cut at the seal vs uncut inputs on design months, cells that "
                "differ (expected 0): %s" % (time.time() - t0, ", ".join("%s %d" % kv for kv in inputs["agree"].items())))
        check_names(out, list(inputs["design"][0].columns))
        runs_d = run_books(inputs["design"], "design")
        runs_l = run_books(inputs["live"], None)
    except SL.SealBreach as e:
        out("STOP: SealBreach (%s). Nothing is printed (7f): fix the code and re-run every gate." % e)
        return 1
    except Stop as e:
        out("STOP: %s. Nothing is printed." % e)
        return 1
    except Exception:  # noqa: BLE001
        out("STOP: a run failed; no number is printed (7f).")
        out(traceback.format_exc(limit=6))
        return 1
    out("RUNS done: 5 books x (design, 2011-2026) at k = 1 (%.0fs)" % (time.time() - t0))
    pc = None
    if not a.dry and os.path.exists(SER_PC):
        s = pd.read_csv(SER_PC)
        pc = pd.Series(s["book"].values, index=pd.PeriodIndex(s["month"], freq="M"))
    emf = era_mult_reader(out)
    dec, _m = report(runs_d, runs_l, out, pc, emf)
    out("")
    gp = save_gate_r(runs_l["candidate"]["bk"], folder, out)
    when = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    rows = trial_rows(runs_d, when, "design") + trial_rows(runs_l, when, "2011-2026")
    ok = append_trials(rows, trials, out)
    del _OVERRIDE[:]
    out("")
    out("IN PLAIN WORDS: %s" % {
        "7a": "the three rules made the book's single worst losses smaller, let the 5x limit bind less often and did "
              "not raise cost per unit of risk, and the 1975-2010 Sharpe did not fall by more than the allowed 0.10. "
              "The new version is shown beside the frozen book as an untested live line; the frozen book stays the "
              "headline.",
        "7b": "the three rules did what they are for on risk, but they lowered the 1975-2010 Sharpe by more than the "
              "allowed 0.10. The new version is shown as a shadow line only; the frozen book stays the headline.",
        "7c": "at least one of the three risk checks failed, so the rules did not do what they are for. Nothing "
              "changes; the entry is closed."}[dec["consequence"]] + " This consequence waits for the independent "
        "check of the run (CHECK_RISK_RUN.md).%s" % ("" if ok else " TRIAL LOG FAULT: see above."))
    out("JOB DONE %.0fs" % (time.time() - t0))
    with open(os.path.join(folder, REPORT_NAME), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("report written: %s" % os.path.join(folder, REPORT_NAME))
    return 0


if __name__ == "__main__":
    sys.exit(main())
