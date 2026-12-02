"""Weakness-check repairs, part 1: descriptive re-reads (TESTING_PROTOCOL 7.14 items 1-3, 7, 8; gm/CHANGES.md
"Weakness-check repairs, part 1", registered in 29d91b0 BEFORE this code).

Reads only committed inputs:
  gm/site_data/series.csv           monthly net excess returns, k = 1 (PC job gm_site_export_v1)
  branch macro-data @ 264d0a2       research/aqr_tsmom_factors.xlsx, research/aqr_century_premia.xlsx (public AQR files)
Writes:
  tools/gm_repairs/results/reread_v1.txt   the report
  gm/site_data/repairs.json                the same figures for the site
Nothing here changes a rule, weight, label (except the 7.14 item 3-4 readings it prints) or config.

    python3 tools/gm_repairs/reread.py
"""
import csv
import hashlib
import io
import json
import math
import os
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from gm.stats import _stationary_idx, alpha_boot  # noqa: E402  (registered E10 code, unchanged)

VERSION = "reread 1.1.0"   # 1.1.0: CHECK_714 corrections 1-13
SERIES = os.path.join(ROOT, "gm", "site_data", "series.csv")
OUT_TXT = os.path.join(ROOT, "tools", "gm_repairs", "results", "reread_v1.txt")
OUT_JSON = os.path.join(ROOT, "gm", "site_data", "repairs.json")
AQR_COMMIT = "264d0a2"
SEED = 20261101
NBOOT = 10000
BLOCK = 12
COLS = ["book", "base", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5"]
NAMES = {"book": "A2-final book", "base": "BASE (book of record)", "trend": "Trend alone", "carry": "Carry alone",
         "econ": "Economic trend alone", "value": "Value alone", "c2r1": "card 2 R1 (watch)",
         "c3r2": "card 3 R2 (watch)", "c4r1": "card 4 R1 year-end window (watch)", "c4r5": "card 4 R5 (watch)"}
# 7.14 item 3, reading A (used): "registered label rule passes" = the item holds the best label open to it on its
# judged months (the book: holdout PASS; shadow pods and card rules: Incubator, their best label; Core-eligible pods
# that failed Core: no). Reading B (printed beside, CHECK_714 item 1): any Incubator label counts as a pass.
# judged period, label text, passes under A, passes under B
JUDGED = {"book": ("holdout", "holdout PASS 6 of 6", True, True),
          "base": (None, "no label test (book of record)", False, False),
          "trend": ("design", "Core-eligible, Core S3 FAIL -> Incubator", False, True),
          "carry": ("design", "Core-eligible, Core S3 FAIL -> Incubator", False, True),
          "econ": ("design", "shadow pod, Incubator (its best label)", True, True),
          "value": ("design", "Core FAIL (equities Shelved)", False, False),
          "c2r1": ("design", "B2 Incubator (its best label)", True, True),
          "c3r2": ("design", "falsifier holds (7.14 item 4)", False, False),
          "c4r1": ("design", "B2 Incubator (its best label)", True, True),
          "c4r5": ("design", "falsifier holds (7.14 item 4)", False, False)}
# printed figures the reads must reproduce (gm_holdout_v1 / gm_a2_v1 reports)
REPRO = {("book", "holdout"): 0.3734, ("book", "design"): 1.439}
DESIGN_SR, INFLATIONS = 1.439, (0.26, 0.54, 1.38, 1.78)   # printed in the A2 / B2 / holdout reports
REGISTERED_EXPECTED = 1.18
SHARES = {"trend": 0.45, "carry": 0.25, "value": 0.15, "econ": 0.15}
PAIRS = [("trend", "TSMOM", "tsmom"), ("carry", "All Macro Carry", "century"), ("value", "All Macro Value", "century"),
         ("book", "All Macro Multi-style", "century")]


# ------------------------------------------------------------------------------------------------ plain statistics
def sharpe(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if len(v) < 13 or v.std(ddof=1) == 0:
        return float("nan")
    return float(v.mean() / v.std(ddof=1) * math.sqrt(12))


def worst_fall(v):
    """Compounded index from 1, the starting level counted as a peak."""
    lvl, peak, worst = 1.0, 1.0, 0.0
    for x in v:
        lvl *= 1 + x
        peak = max(peak, lvl)
        worst = min(worst, lvl / peak - 1)
    return worst


def quarters(months, v):
    """Complete calendar quarters (3 months with values) -> list of compounded returns."""
    q = {}
    for m, x in zip(months, v):
        if x is None or (isinstance(x, float) and math.isnan(x)):
            continue
        y, mm = int(m[:4]), int(m[5:7])
        q.setdefault((y, (mm - 1) // 3), []).append(x)
    return [float(np.prod([1 + x for x in xs]) - 1) for k, xs in sorted(q.items()) if len(xs) == 3]


def criteria(months, v, spx):
    """The six holdout criteria of TESTING_PROTOCOL 7.13 item 3 (values only; bars printed beside)."""
    v = np.asarray(v, float)
    yr = [x for m, x in zip(months, v) if m.startswith("2022")]
    q = quarters(months, v)
    c = np.corrcoef(v, np.asarray(spx, float))[0, 1]
    return {"sharpe": sharpe(v), "worst_fall": worst_fall(v), "corr_spx": float(c),
            "y2022": float(np.prod([1 + x for x in yr]) - 1) if len(yr) == 12 else float("nan"),
            "q_pos": sum(x > 0 for x in q) / len(q) if q else float("nan"),
            "q_worst": min(q) if q else float("nan"), "n": len(v), "nq": len(q),
            "vol": float(v.std(ddof=1) * math.sqrt(12))}


BARS = {"sharpe": (">=", 0.3), "worst_fall": (">", -0.25), "corr_spx": ("<=", 0.3), "y2022": (">", 0.0),
        "q_pos": (">=", 0.5), "q_worst": (">", -0.125)}


def passes(c):
    out = {}
    for k, (op, b) in BARS.items():
        x = c[k]
        out[k] = (not math.isnan(x)) and (x >= b if op == ">=" else x > b if op == ">" else x <= b)
    return out


def sr_range(v, block=BLOCK, n=NBOOT, seed=SEED):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    idx = _stationary_idx(len(v), n, block, seed)
    X = v[idx]
    s = X.mean(axis=1) / X.std(axis=1, ddof=1) * math.sqrt(12)
    return float(np.percentile(s, 5)), float(np.percentile(s, 95))


def band36(v, block=BLOCK, n=NBOOT, seed=SEED):
    """7.14 item 2: 10th percentile of 36-month Sharpes drawn by the stationary bootstrap from the holdout months."""
    v = np.asarray(v, float)
    idx = _stationary_idx(len(v), n, block, seed)[:, :36]
    X = v[idx]
    s = X.mean(axis=1) / X.std(axis=1, ddof=1) * math.sqrt(12)
    return float(np.percentile(s, 10))


def se_sr(sr_annual, n):
    """Monthly-form standard error of an annualised Sharpe (sr_m = sr / sqrt 12)."""
    m = sr_annual / math.sqrt(12)
    return math.sqrt((1 + m * m / 2) / n) * math.sqrt(12)


def reading(lo, hi, label_pass):
    if label_pass and lo > 0:
        return "shown"
    if hi < 0.2:
        return "shown not to work"
    return "undecided"


# ------------------------------------------------------------------------------------------------ inputs
def load(path=SERIES):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    df = pd.DataFrame(rows)
    for c in COLS + ["spx", "cash"]:
        df[c] = pd.to_numeric(df[c].replace("", np.nan))
    return df


def _git_blob(path):
    return subprocess.run(["git", "-C", ROOT, "show", f"{AQR_COMMIT}:{path}"], capture_output=True, check=True).stdout


def aqr():
    t = pd.read_excel(io.BytesIO(_git_blob("research/aqr_tsmom_factors.xlsx")), sheet_name=0, header=17)
    t = t.rename(columns={t.columns[0]: "date"}).dropna(subset=["date", "TSMOM"])
    t["month"] = pd.to_datetime(t["date"]).dt.strftime("%Y-%m")
    c = pd.read_excel(io.BytesIO(_git_blob("research/aqr_century_premia.xlsx")), sheet_name=0, header=18)
    c = c.dropna(subset=["Date"])
    c["month"] = pd.to_datetime(c["Date"], format="%m/%d/%Y", errors="coerce").dt.strftime("%Y-%m")
    c = c.dropna(subset=["month"])
    return t.set_index("month"), c.set_index("month")


# ------------------------------------------------------------------------------------------------ the report
def run(series=SERIES, out_txt=OUT_TXT, out_json=OUT_JSON, with_aqr=True):
    df = load(series)
    L, J = [], {"version": VERSION, "registration": "TESTING_PROTOCOL 7.14 / gm/CHANGES.md 29d91b0",
                "series_sha256": hashlib.sha256(open(series, "rb").read()).hexdigest()}
    P = L.append
    des, hold = df[df.period == "design"], df[df.period == "holdout"]
    P(f"--- {VERSION} | series {os.path.relpath(series, ROOT)} | design {len(des)} months | holdout {len(hold)} months")

    # reproduction checks
    for (col, per), want in REPRO.items():
        got = sharpe((des if per == "design" else hold)[col])
        ok = abs(got - want) < 0.0006 if per == "holdout" else abs(got - want) < 0.0006
        P(f"REPRO | {col} {per} Sharpe {got:.4f} | printed {want} | {'PASS' if ok else 'STOP'}")
        if not ok:
            raise SystemExit("STOP: reproduction failed")

    # item 1: planning Sharpe
    hb = hold["book"].values
    sr_h = sharpe(hb)
    lo, hi = sr_range(hb)
    sd, sh = se_sr(REGISTERED_EXPECTED, len(des)), se_sr(sr_h, len(hold))
    pw = (REGISTERED_EXPECTED / sd ** 2 + sr_h / sh ** 2) / (1 / sd ** 2 + 1 / sh ** 2)
    variants = {f"design {DESIGN_SR} minus {i:+.2f}": max(0.0, DESIGN_SR - i) for i in INFLATIONS}
    variants["design x 0.25 (house discount)"] = DESIGN_SR * 0.25
    variants[f"precision-weighted 1.18 (se {sd:.3f}) and holdout (se {sh:.3f}; monthly-form se)"] = pw
    P(f"ITEM 1 | planning Sharpe = holdout net Sharpe {sr_h:.2f} | 90% range {lo:.2f} to {hi:.2f} (stationary bootstrap, "
      f"block {BLOCK}, {NBOOT} resamples, seed {SEED})")
    for k, x in variants.items():
        P(f"ITEM 1 | beside, not used | {k} | {x:.2f}")
    P(f"ITEM 1 | beside, not used | registered expected Sharpe (7.13 item 4) | {REGISTERED_EXPECTED:.2f}")
    ratio = sr_h / DESIGN_SR
    P(f"ITEM 1 | backtest-to-holdout ratio of the A2-final book {ratio:.3f} (any other backtest figure is quoted "
      f"beside x {ratio:.2f})")
    b36 = band36(hb)
    P(f"ITEM 2 | second live band: rolling 36-month net Sharpe below {b36:.2f} = W5 review flag for the book")
    J["planning"] = {"sharpe": sr_h, "lo": lo, "hi": hi, "ratio": ratio, "band36": b36, "variants": variants,
                     "registered_expected": REGISTERED_EXPECTED, "design": DESIGN_SR}

    # item 3: three-way reading
    J["reading"] = []
    for col in COLS:
        for per, d in (("design", des), ("holdout", hold)):
            v = d[col].dropna().values
            if len(v) < 60:
                P(f"ITEM 3 | {col} | {per} | months {len(v)} | not read (< 60 months)")
                continue
            s = sharpe(v)
            lo_, hi_ = sr_range(v)
            jp, note, pa, pb = JUDGED[col]
            judged = jp == per
            if judged:
                r, rb = reading(lo_, hi_, pa), reading(lo_, hi_, pb)
            else:   # not the judged period (CHECK_714 item 2): the range alone, labelled as such
                r = rb = ("range above 0" if lo_ > 0 else "range below 0.2" if hi_ < 0.2 else "range spans 0 and 0.2")
            P(f"ITEM 3 | {col} | {per} | months {len(v)} | Sharpe {s:.2f} | 90% range {lo_:.2f} to {hi_:.2f} | "
              f"label: {note} | {'judged period' if judged else 'not the judged period'} | reading A: {r}"
              + (f" | reading B (Incubator = pass): {rb}" if judged else ""))
            J["reading"].append({"item": col, "name": NAMES[col], "period": per, "months": int(len(v)), "sharpe": s,
                                 "lo": lo_, "hi": hi_, "label": note, "judged": judged, "reading": r,
                                 "reading_b": rb})

    # item 8 R04: six criteria on holdout months
    J["r04"] = []
    m_h, spx_h = hold["month"].tolist(), hold["spx"].values
    sd_des = {p: float(des[p].dropna().std(ddof=1)) for p in SHARES}
    w_eq = {p: 1 / sd_des[p] for p in SHARES}
    mix_eq = sum(w_eq[p] * hold[p] for p in SHARES)
    mix_eq_des = sum(w_eq[p] * des[p] for p in SHARES).dropna()
    k = float(des["book"].std(ddof=1)) / float(mix_eq_des.std(ddof=1))     # same design volatility as the book
    mix_eq = mix_eq * k
    w_sh = {p: SHARES[p] / sd_des[p] for p in SHARES}
    mix_sh_des = sum(w_sh[p] * des[p] for p in SHARES).dropna()
    k2 = float(des["book"].std(ddof=1)) / float(mix_sh_des.std(ddof=1))
    mix_sh = sum(w_sh[p] * hold[p] for p in SHARES) * k2
    items = [("book", hold["book"]), ("base", hold["base"])] + [(p, hold[p]) for p in SHARES] + \
            [("equal-risk pods", mix_eq), ("45/25/15/15 risk-share pods", mix_sh)]
    for name, v in items:
        c = criteria(m_h, v.values, spx_h)
        ps = passes(c)
        P(f"R04 | {name} | holdout | Sharpe {c['sharpe']:.2f} | worst fall {c['worst_fall']*100:.1f}% | corr S&P "
          f"{c['corr_spx']:.2f} | 2022 {c['y2022']*100:+.1f}% | quarters positive {c['q_pos']*100:.0f}% | worst quarter "
          f"{c['q_worst']*100:.1f}% | vol {c['vol']*100:.1f}% | criteria met {sum(ps.values())} of 6")
        J["r04"].append({"item": name, **c, "met": int(sum(ps.values()))})
    P("R04 | note | pod series are one-part equal-risk books; the mixes are scaled to the book's design volatility "
      "(weights 1 / design sd, or share / design sd): a scaling CHOICE made in sight of the data (not in 7.14); it moves "
      "worst fall and worst quarter, not Sharpe, correlation or signs; rule-5 sub-legs need the PC job")
    for name, v in items[-2:]:
        f10 = 0.10 / (float(v.std(ddof=1)) * math.sqrt(12))
        c = criteria(m_h, (v * f10).values, spx_h)
        P(f"R04 | {name} at 10% holdout volatility (alternative scaling) | worst fall {c['worst_fall']*100:.1f}% | "
          f"worst quarter {c['q_worst']*100:.1f}% | criteria met {sum(passes(c).values())} of 6")
    J["r04_worst_month"] = {}
    for name, v in items:
        i = int(np.nanargmin(v.values))
        P(f"R04 | worst single month | {name} | {m_h[i]} | {v.values[i]*100:.1f}%")
        J["r04_worst_month"][name] = {"month": m_h[i], "ret": float(v.values[i])}
    e = hold["econ"].values
    i = int(np.nanargmin(e))
    sd_e = float(des["econ"].std(ddof=1))
    e2 = np.delete(e, i)
    P(f"R04 | flag | Economic trend alone loses {e[i]*100:.1f}% in {m_h[i]} ({abs(e[i])/sd_e:.0f} design-month standard "
      f"deviations; book that month {hold['book'].values[i]*100:+.1f}%): that month alone sets its worst fall and worst "
      f"quarter; Sharpe without it {sharpe(e2):.2f}; the PC job checks whether the stand-alone series is an artefact of "
      f"its scaler or caps")
    J["econ_flag"] = {"month": m_h[i], "ret": float(e[i]), "sds": abs(e[i]) / sd_e, "book": float(hold["book"].values[i]),
                      "sharpe_without": sharpe(e2)}

    # item 8 R06: alpha on the A2-final book, design months
    J["r06"] = []
    for col in COLS[2:]:
        j = des[["book", col]].dropna()
        if len(j) < 60:
            continue
        a = alpha_boot(j[col].values, j["book"].values)
        base_b = j["book"].values
        add = base_b + j[col].values
        dfall = (worst_fall(add) - worst_fall(base_b)) * 100
        dmon = (add.min() - base_b.min()) * 100
        note = " (the book contains this pod: completeness only)" if col in SHARES else ""
        P(f"R06 | {col} on the book | design months {len(j)} | alpha {a['alpha']*1200:+.2f} %/yr | beta {a['beta']:.2f} | "
          f"p {a['p']:.3f} (E10 stationary bootstrap, mean block 6) | add to book: max fall {dfall:+.1f} pts, worst month {dmon:+.1f} pts{note}")
        J["r06"].append({"item": col, "months": int(len(j)), "alpha_pct": a["alpha"] * 1200, "beta": a["beta"],
                         "p": a["p"], "d_fall_pts": dfall, "d_month_pts": dmon, "in_book": col in SHARES})

    bi = int(np.argmin(des["book"].values))
    P(f"R06 | note | the book's worst design month ({des['month'].values[bi]}, {des['book'].values[bi]*100:.1f}%) is also its "
      f"whole worst fall, so the add-to-book changes measure that month: a zero means flat or not yet running then, "
      f"not 'no tail effect'; the four pods are already inside the book")

    # item 8 R16: volatility units
    c = criteria(m_h, hb, spx_h)
    f = 0.10 / c["vol"]
    P(f"R16 | book holdout volatility {c['vol']*100:.1f}% | at 10%: worst fall {c['worst_fall']*f*100:.1f}% (bar -25%) | "
      f"worst quarter {c['q_worst']*f*100:.1f}% (bar -12.5%) | scale {f:.2f} (linear approximation)")
    J["r16"] = {"vol": c["vol"], "fall10": c["worst_fall"] * f, "q10": c["q_worst"] * f}

    # item 8 R17: pod correlations, mixes beside the book
    cm = hold[list(SHARES)].corr()
    pairs = [(a, b) for i, a in enumerate(SHARES) for b in list(SHARES)[i + 1:]]
    for a_, b_ in pairs:
        P(f"R17 | holdout correlation {a_} / {b_} | {cm.loc[a_, b_]:+.2f}")
    avg = float(np.mean([cm.loc[a_, b_] for a_, b_ in pairs]))
    P(f"R17 | average pairwise correlation {avg:+.2f} | Sharpe: book {sr_h:.2f} | 45/25/15/15 risk-share mix of the "
      f"pod-alone series {sharpe(mix_sh):.2f} | equal-risk mix {sharpe(mix_eq):.2f}")
    mix_sh_d = mix_sh_des * k2
    jd = pd.concat([mix_sh_d, des["book"]], axis=1).dropna()
    dsr, dcor = sharpe(jd.iloc[:, 0].values), float(np.corrcoef(jd.iloc[:, 0], jd.iloc[:, 1])[0, 1])
    keep = [m != J["econ_flag"]["month"] for m in m_h]
    xs, xb = sharpe(mix_sh.values[keep]), sharpe(hb[keep])
    P(f"R17 | design months check: the same 45/25/15/15 mix {dsr:.2f} vs book {sharpe(des['book']):.2f}, correlation "
      f"{dcor:.2f} ({len(jd)} months) | holdout without {J['econ_flag']['month']}: mix {xs:.2f} vs book {xb:.2f} | the gap "
      f"opens in the holdout only; the book scaler, caps or costs MAY account for it (PC job R17 splits the book)")
    J["r17"] = {"corr": {f"{a_}/{b_}": float(cm.loc[a_, b_]) for a_, b_ in pairs}, "avg": avg,
                "mix_share": sharpe(mix_sh), "mix_eq": sharpe(mix_eq), "book": sr_h,
                "design_mix": dsr, "design_book": sharpe(des["book"]), "design_corr": dcor,
                "ex_month": J["econ_flag"]["month"], "ex_mix": xs, "ex_book": xb}

    # item 7: AQR outside anchors
    if with_aqr:
        t, cen = aqr()
        J["aqr"] = []
        ours = {col: (sharpe(des[col]), sharpe(hold[col])) for col in ["book", "trend", "carry", "value"]}
        for col, name, src in PAIRS:
            s = t["TSMOM"] if src == "tsmom" else cen[name]
            s = pd.to_numeric(s, errors="coerce").dropna()
            d_, h_ = s.loc["1975-01":"2010-12"], s.loc["2011-01":]
            ad, ah = sharpe(d_.values), sharpe(h_.values)
            od, oh = ours[col]
            ra, ro = ah / ad, oh / od
            rd = "shared with the published factor" if abs(ro - ra) <= 0.25 else "ours only"
            first_ours = des.loc[des[col].notna(), "month"].iloc[0]
            same = des[(des.month >= d_.index[0])][col].dropna()
            os_ = sharpe(same.values)
            P(f"ITEM 7 | {col} <-> AQR {name} | AQR {d_.index[0]}..2010-12 {ad:.2f} ({len(d_)}) -> 2011-01..{h_.index[-1]} "
              f"{ah:.2f} ({len(h_)}) ratio {ra:.2f} | ours {first_ours}..2010-12 {od:.2f} -> {oh:.2f} ratio {ro:.2f} | ours "
              f"over AQR's window {os_:.2f} (ratio {oh/os_:.2f}) | reading: {rd}")
            J["aqr"].append({"ours": col, "aqr": name, "aqr_design": ad, "aqr_after": ah, "aqr_ratio": ra,
                             "aqr_first": d_.index[0], "aqr_last": h_.index[-1], "ours_first": first_ours,
                             "ours_design": od, "ours_after": oh, "ours_ratio": ro, "ours_same_window": os_,
                             "reading": rd})
        ts = pd.to_numeric(t["TSMOM"], errors="coerce").loc["2011-01":].dropna()
        sp = df.set_index("month")["spx"]
        common = [m for m in ts.index if m in sp.index]
        c = criteria(common, ts.loc[common].values, sp.loc[common].values)
        ps = passes(c)
        P(f"ITEM 7 | AQR TSMOM on the six holdout criteria, 2011-01..{common[-1]} ({len(common)}) | Sharpe "
          f"{c['sharpe']:.2f} | worst fall {c['worst_fall']*100:.1f}% | corr S&P {c['corr_spx']:.2f} | 2022 "
          f"{c['y2022']*100:+.1f}% | quarters positive {c['q_pos']*100:.0f}% | worst quarter {c['q_worst']*100:.1f}% | "
          f"vol {c['vol']*100:.1f}% | criteria met {sum(ps.values())} of 6")
        f10 = 0.10 / c["vol"]
        c10 = criteria(common, ts.loc[common].values * f10, sp.loc[common].values)
        P(f"ITEM 7 | AQR TSMOM restated at 10% volatility (like the book in R16) | worst fall {c10['worst_fall']*100:.1f}% | "
          f"worst quarter {c10['q_worst']*100:.1f}% | criteria met {sum(passes(c10).values())} of 6")
        J["tsmom_criteria"] = {**c, "met": int(sum(ps.values())), "end": common[-1],
                               "fall10": c10["worst_fall"], "q10": c10["q_worst"], "met10": int(sum(passes(c10).values()))}

    P("RULE CHANGES after a result (7.14 item 6): 5")
    P("REREAD DONE")
    os.makedirs(os.path.dirname(out_txt), exist_ok=True)
    with open(out_txt, "w") as fh:
        fh.write("\n".join(L) + "\n")
    with open(out_json, "w") as fh:
        json.dump(J, fh, indent=1, default=float)
    return L, J


if __name__ == "__main__":
    lines, _ = run()
    print("\n".join(lines))
