"""gm_risk2_recheck_v1: the independent PC recomputation that CHECK_RISK2_RUN.md (commit 46aaf554) asks for in its MUST 1,
before consequence 8e of the entry "risk version gm-3.1.0-risk2" (gm/CHANGES.md, item 7) is applied. ONE run on the PC.

Written by an agent that neither proposed, refereed, built, code-checked nor ran gm_risk2_v2. It is a CHECK, not a repeat
of the deciding job: it appends no trial row, writes no GATE R file and changes nothing in local\\lib or local\\work. Its
only output is its report (stdout, which the runner saves as local\\results\\gm_risk2_recheck_v1.txt); a temporary
folder (the job's own copy of tools/gm_risk and a byte copy of the store in the first run's layout) is removed at the end.

MUST 1, item by item, and where this job does it:
  - "runs the addendum's input check (a)-(g) and prints the same INPUT RECORD DIGEST": step 4 (tools/gm_risk/inputs2.py,
    the job's pinned copy, as gm_risk2_v2 calls it); the digest is compared with gm_risk2_v2's printed line;
  - "builds inputs with run.build_inputs": step 6 (run.py, pinned, byte-identical to the repository);
  - "runs the incumbent and RISK2 at k = 1, costs x1, seal='design' and seal=None, inside risk.installed(), and nothing
    else": step 7 (four book runs, no reproduction book, no other config; the incumbent's seal=None run is made because
    MUST 1 lists it, and no figure is read from it). The job refuses to run unless RISK2's config
    hash is 3c0890a465 and A1_INCUMBENT's is the freeze record's 77374d7bef;
  - "computes (i) with its five largest, (ii) both eras, (iii) and the plain Sharpe difference with its OWN code":
    the functions own_* below, written from the entry's text (item 6 of the entry "risk candidate gm-3.0.0-risk", word
    for word for RISK2) and from MUST 1's three hints: contributions = pos.shift(1) x R_earn; a decision month is cut
    when the FINAL own-weighted gross equals 5.0 (the engine scales a book above the limit down to it exactly); cost
    charged = gross - net. run.py's measure functions (contributions, largest_loss, limit_share, cost_per_risk,
    era_stats), risk.py's limit_cut and gm.stats.sharpe are NOT called;
  - "calls gm.stats.paired_sr_test (n 10000, block 6, TEST_SEED) for n, dSR, lb95 and p": done (the frozen function, as
    MUST 1 says). BESIDE it, the job's own re-implementation of the paired stationary bootstrap (own_paired_sr), written
    from the definition with the same n, block, seed and the same order of random draws (the draw order can only be had
    from the frozen function: so own_paired_sr is independent code for the bootstrap index, the Sharpe rows, p and the
    bound, but NOT an independent choice of draws). Both are printed beside the report;
  - "compares RISK2's seal=None net with the committed GATE R csv (1e-10)": the csv
    docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv travels inside this job
    (PAYLOAD, sha256 40d3bab1...9c0036 pinned), 189 months, every month within 1e-10, none missing on either side;
  - "prints each number beside the report's": every figure is printed beside the figure gm_risk2_v2.txt printed (REPORT
    below, copied from tools/bbgq/results/gm_risk2_v2.txt; tests/gm_risk2_recheck_smoke.py re-reads that file with its own
    regular expressions and checks REPORT against it), PASS / DIFFERS to the printed digits;
  - "appends no trial row and writes no GATE R file": nothing is written outside the temporary folder.
Also printed and compared (not asked by MUST 1, all printed by gm_risk2_v2): the era lines (return, volatility, Sharpe,
worst month, worst fall) of both books, the incumbent's 1975-2010 Sharpe (registered 1.429), the cost in % a year beside
(iii), the dSR at twice the costs (H2, printed not gating by gm_risk2_v2), the input counts 222 / 17. Two METHOD checks
test this job's own reading of the engine output: the contributions add up to the engine's gross in every earning month,
and the cut months found from the final positions equal those found from the captured positions after the per-market
cap (the definition's own form: own-weighted gross after the cap > 5.0, computed here, not by risk.limit_cut).
LAST LINE: "AGREES" when every comparison and both method checks pass; else "DOES NOT AGREE" with the reason. A
difference in a REPORT figure or the csv is, under MUST 1, "an error found by the run check" (entry item 8 (g)); a failed
METHOD check alone means this recomputation is not valid as built and says nothing by itself about gm_risk2_v2.

The sections materialize / platform / check_engine / check_store / print_configs / recheck_risk2 / build_inputs /
check_names / run_books are gm_risk2_v2.py's (1.1.0) code, unchanged except for the job's name, its payload list, the two
books it runs and the absence of the reproduction gate and of every writing step.
Print rules: statistics, counts, market names and months, hashes. No licensed series value, no per-date return.
Needs on the PC: what gm_risk2_v2 needs (lib\\gm\\ with trials.csv, lib\\gm_engine.py, lib\\diag_a2.py,
lib\\engine_ref.json, lib\\FREEZE_2026-11-28.json, work\\free\\raw\\ + work\\free\\research\\, work\\free\\gm_free_inputs.zip).
"""
import os
import sys

sys.dont_write_bytecode = True          # importing writes no __pycache__ (also for the temporary package)

import base64  # noqa: E402
import contextlib  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
import zlib  # noqa: E402

JOB = "gm_risk2_recheck_v1"
JOB_VERSION = "gm_risk2_recheck_v1 1.0.0 (CHECK_RISK2_RUN.md MUST 1, commit 46aaf554)"
RUNNING_COUNT = 13                      # entry item 12; this job changes nothing
RISK2_HASH = "3c0890a465"               # entry, NOTE 2026-12-27 / recheck c38754b; the job refuses any other
INC_HASH = "77374d7bef"                 # A1_INCUMBENT gm-2.0.4-candidate-x1 (freeze record)
BOOK_POD_ROWS = 103

RISK_PY_SHA = "5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5"
RUN_PY_SHA = "51ca76ce75d38e22b021e45feab93b7c569845dca9f0f0b02adfb534014df5c0"
RISK2_PY_SHA = "3e10c8738c7fabfb8cb4173619a8d2f55f39d588f46e8269245bec07dd97f5b2"
INPUTS2_PY_SHA = "b8da755b14cf72370c40c80ba332da11237080a387d654c1a3c955aa53a1313b"
MANIFEST_SHA = "ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76"
GATE_R_SHA = "40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036"
GATE_R_REL = "ref/risk2_net_2011-01_2026-09.csv"
FREEZE_NAME = "FREEZE_2026-11-28.json"
FREEZE_SHA = "e0a9c597fe0b0140f5d14427861e30746807de033690d97f95a0d590ebc1396e"
REPORT_FILE_SHA = "af9501673a231e4dd6b303d4aad8907a661b0ed67ebaafc65f5767873af5a6f1"   # tools/bbgq/results/gm_risk2_v2.txt as committed (ceaa958)
CSV_TOL = 1e-10                         # MUST 1
GROSS_LIMIT = 5.0                       # the 5x limit (entry item 6 (ii))
CUT_TOL = 1e-9                          # final own-weighted gross within 1e-9 of 5.0 = cut
SUM_TOL = 1e-12                         # method check: sum of contributions vs the engine's gross

DESIGN = ("1975-01", "2010-12")
ERAS = (("1975-1989", "1975-01", "1989-12"), ("1990-2010", "1990-01", "2010-12"))
LATE = ("2011-01", "2026-09")
BOOT_N, BOOT_BLOCK = 10000, 6

INC, R2L = "incumbent", "RISK2"
BOOKS = (INC, R2L)

# gm_risk2_v2's printed figures (tools/bbgq/results/gm_risk2_v2.txt, commit ceaa958), as printed. The keys are this job's.
REPORT = {
    ("input", "record digest"): "90a5a44fcf4d095b44595c8667617dd2474c1221de00f0d1b668ad4b5bd3e4e9",
    ("input", "exact"): "222", ("input", "converted by record"): "17",
    ("i", INC): "fx_brl 1999-01 -0.09893", ("i", R2L): "eq_au_asx 1987-10 -0.04508",
    ("i5", INC, 1): "fx_brl 1999-01 -0.09893", ("i5", INC, 2): "eq_au_asx 1987-10 -0.04527",
    ("i5", INC, 3): "eq_gb_ftse 1987-10 -0.03525", ("i5", INC, 4): "cm_wti 1990-08 -0.02507",
    ("i5", INC, 5): "fx_cad 1980-03 -0.02490",
    ("i5", R2L, 1): "eq_au_asx 1987-10 -0.04508", ("i5", R2L, 2): "fx_brl 1999-01 -0.04033",
    ("i5", R2L, 3): "eq_gb_ftse 1987-10 -0.03511", ("i5", R2L, 4): "fx_cad 1976-11 -0.03453",
    ("i5", R2L, 5): "fx_aud 1976-11 -0.03157",
    ("ii", INC, "1975-1989"): "0.2000 (36 of 180)", ("ii", R2L, "1975-1989"): "0.0333 (6 of 180)",
    ("ii", INC, "1990-2010"): "0.2619 (66 of 252)", ("ii", R2L, "1990-2010"): "0.0198 (5 of 252)",
    ("iii", INC): "0.10946", ("iii", R2L): "0.10340",
    ("iii cost %/yr", INC): "1.130", ("iii cost %/yr", R2L): "1.105",
    ("ret", "n"): "432", ("ret", "dsr"): "-0.0440", ("ret", "lb95"): "-0.1184", ("ret", "p"): "0.8144",
    ("own paired", "n"): "432", ("own paired", "dsr"): "-0.0440", ("own paired", "lb95"): "-0.1184",
    ("own paired", "p"): "0.8144",
    ("plain sharpe difference", "1975-2010"): "-0.0440",
    ("plain sharpe difference", "2x costs (H2)"): "-0.0384",
    ("sharpe 1975-2010", INC): "1.429",
    ("era", INC, "1975-1989"): "months 180 | return 12.48% | volatility 10.24% | Sharpe 1.219 | worst month -17.90% | "
                               "worst fall -17.9%",
    ("era", INC, "1990-2010"): "months 252 | return 16.34% | volatility 10.35% | Sharpe 1.578 | worst month -9.56% | "
                               "worst fall -16.9%",
    ("era", R2L, "1975-1989"): "months 180 | return 12.89% | volatility 10.50% | Sharpe 1.228 | worst month -17.85% | "
                               "worst fall -17.9%",
    ("era", R2L, "1990-2010"): "months 252 | return 16.12% | volatility 10.79% | Sharpe 1.494 | worst month -6.19% | "
                               "worst fall -12.7%",
}
# MUST 1's own list (the six deciding numbers and n, dSR, lb95, p of RETURN, for both books where they apply)
MUST1_KEYS = [k for k in REPORT if k[0] in ("input", "i", "i5", "ii", "iii", "ret", "plain sharpe difference")
              and k != ("plain sharpe difference", "2x costs (H2)")]

CONSEQ = {
    "pre": "consequence: none (a stop of this CHECK before any book was run; gm_risk2_v2's result is untouched): find "
           "the cause and queue the job again under a new name",
    "store": "consequence: none named by the entry for this check; the registered store no longer passes the input "
             "check gm_risk2_v2 passed on 2026-12-27: report it to the lead (the recomputation cannot be made)",
    "hash": "consequence: none (this CHECK refuses to run a config that is not the registered RISK2 or incumbent)",
    "run": "consequence: the recomputation is not complete; MUST 1 is not met; the lead decides (no number of this "
           "job is a result)",
}


class Stop(Exception):
    def __init__(self, msg, conseq="pre"):
        super().__init__(msg)
        self.conseq = conseq


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    with open(p, "rb") as f:
        return sha_bytes(f.read())


def frames(e):
    """Exception type and code frames only (no message text); numbers with 3+ decimals scrubbed anyway."""
    tb = traceback.extract_tb(e.__traceback__)[-6:]
    txt = "%s at %s" % (type(e).__name__, " <- ".join("%s:%d %s" % (os.path.basename(f.filename), f.lineno, f.name)
                                                       for f in reversed(tb)))
    return re.sub(r"-?\d+\.\d{3,}", "<num>", txt)


def payload_bytes(rel):
    return zlib.decompress(base64.b64decode("".join(PAYLOAD[rel])))


# ===================================================================================================================
# OWN MEASURES (written from the entry's text; numpy on the engine's output frames; no run.py / risk.py measure code)
# ===================================================================================================================
def _np():
    import numpy as np
    return np


def _pd():
    import pandas as pd
    return pd


def earning_months(net, a, b):
    """Earning months m in a..b where the book's net return exists (entry item 6: 'months counted where the net
    return exists'). -> list of Periods, in order."""
    pd = _pd()
    lo, hi = pd.Period(a, "M"), pd.Period(b, "M")
    return [m for m, v in zip(net.index, net.values) if lo <= m <= hi and v == v]


def _held(pos):
    """Position held INTO each month: the row of the previous decision month (pos is indexed by decision month)."""
    np, pd = _np(), _pd()
    P = pos.to_numpy(dtype="float64")
    H = np.full_like(P, np.nan)
    H[1:] = P[:-1]
    return pd.DataFrame(H, index=pos.index, columns=pos.columns)


def own_contributions(bk):
    """position_i decided at m-1 x the k = 1 return of i in m, before costs (fraction of capital): pos.shift(1) x
    R_earn, R_earn aligned to the positions' months and markets."""
    RE = bk["R_earn"].reindex(index=bk["pos"].index, columns=bk["pos"].columns)
    return _held(bk["pos"]) * RE


def own_largest(bk, a, b, k=5):
    """(i): the k most negative contributions over earning months a..b and all markets.
    -> (min value or nan, [(market, month, value)] ascending by value, then market, then month)."""
    np = _np()
    ms = earning_months(bk["net"], a, b)
    C = own_contributions(bk).reindex(ms)
    X = C.to_numpy(dtype="float64")
    cells = [(float(X[r, c]), str(C.columns[c]), str(C.index[r])) for r, c in zip(*np.where(~np.isnan(X)))]
    if not cells:
        return float("nan"), []
    cells.sort()
    return cells[0][0], [(mk, mo, v) for v, mk, mo in cells[:k]]


def weighted_gross(pos, weights):
    """Own-weighted gross per decision month: sum over markets of |position| x weight (weight 1.0 if not listed)."""
    np, pd = _np(), _pd()
    w = np.array([float((weights or {}).get(c, 1.0)) for c in pos.columns])
    A = np.abs(pos.to_numpy(dtype="float64"))
    return pd.Series(np.nansum(A * w, axis=1), index=pos.index)


def own_limit(bk, weights, a, b):
    """(ii): share of earning months m in a..b whose position, decided at m-1, was cut by the 5x limit. The engine
    scales a decision month whose own-weighted gross after the per-market cap is above 5.0 down to exactly 5.0, so a
    month was cut when its FINAL own-weighted gross equals 5.0 (within CUT_TOL). -> (share, months, cut months, cut flag
    per decision month, largest uncut final gross in the counted decision months, smallest cut one)."""
    g = weighted_gross(bk["pos"], weights)
    cut = g >= GROSS_LIMIT - CUT_TOL
    ms = earning_months(bk["net"], a, b)
    pos_i = {m: i for i, m in enumerate(bk["pos"].index)}
    dec = [bk["pos"].index[pos_i[m] - 1] for m in ms if pos_i.get(m, 0) > 0]
    n_cut = sum(bool(cut[d]) for d in dec)
    unc = [float(g[d]) for d in dec if not cut[d]]
    cc = [float(g[d]) for d in dec if cut[d]]
    share = (n_cut / len(ms)) if ms else float("nan")
    return share, len(ms), n_cut, (cut, dec), (max(unc) if unc else float("nan")), (min(cc) if cc else float("nan"))


def own_cost_per_risk(bk, a, b):
    """(iii): (mean monthly cost charged x 12) / (standard deviation of the monthly gross return x sqrt 12), earning
    months a..b; cost charged = gross - net. -> (ratio, cost in % of capital a year)."""
    np = _np()
    ms = earning_months(bk["net"], a, b)
    g = bk["gross"].reindex(ms).to_numpy(dtype="float64")
    n = bk["net"].reindex(ms).to_numpy(dtype="float64")
    if len(ms) < 2:
        return float("nan"), float("nan")
    cost = g - n
    sd = float(np.std(g, ddof=1) * math.sqrt(12))
    cy = float(np.mean(cost) * 12)
    return (cy / sd if sd > 0 else float("nan")), cy * 100


def own_sharpe(x):
    """Annualised Sharpe of monthly returns: mean / standard deviation (n - 1) x sqrt 12."""
    np = _np()
    x = np.asarray(x, dtype="float64")
    x = x[~np.isnan(x)]
    s = float(np.std(x, ddof=1)) if len(x) > 1 else float("nan")
    return float(np.mean(x) / s * math.sqrt(12)) if s and s == s and s > 0 else float("nan")


def own_era(net, a, b):
    """Era line: months, return %/yr, volatility %, Sharpe, worst month %, worst fall % (from compounded wealth)."""
    np = _np()
    ms = earning_months(net, a, b)
    x = net.reindex(ms).to_numpy(dtype="float64")
    if len(x) < 12:
        return None
    w = np.cumprod(1 + x)
    fall = float(np.min(w / np.maximum.accumulate(w) - 1))
    return {"n": len(x), "ret": float(np.mean(x) * 12), "vol": float(np.std(x, ddof=1) * math.sqrt(12)),
            "sr": own_sharpe(x), "wm": float(np.min(x)), "fall": fall}


def fmt_era(e):
    if e is None:
        return "n/a"
    return "months %d | return %.2f%% | volatility %.2f%% | Sharpe %.3f | worst month %.2f%% | worst fall %.1f%%" % (
        e["n"], e["ret"] * 100, e["vol"] * 100, e["sr"], e["wm"] * 100, e["fall"] * 100)


def common(a_ser, b_ser, a, b):
    """The months a..b where both series exist. -> (months, values of a, values of b)."""
    np, pd = _np(), _pd()
    lo, hi = pd.Period(a, "M"), pd.Period(b, "M")
    ia = {m: v for m, v in zip(a_ser.index, a_ser.values) if lo <= m <= hi and v == v}
    ib = {m: v for m, v in zip(b_ser.index, b_ser.values) if lo <= m <= hi and v == v}
    ms = sorted(set(ia) & set(ib))
    return ms, np.array([ia[m] for m in ms], dtype="float64"), np.array([ib[m] for m in ms], dtype="float64")


def own_paired_sr(b, c, n=BOOT_N, block=BOOT_BLOCK, seed=20261101):
    """Paired stationary (Politis-Romano) bootstrap of the Sharpe difference c minus b, mean block length `block`:
    one-sided p for H0 dSR <= 0 (centred), one-sided 95% lower bound d - 95th percentile of (ds - d). The random draws
    are taken in the frozen function's order (start points (n), jump draws (n x T), fresh points (n x T)) so that the
    same seed gives the same resamples; the index paths are built here by blocks, not by its loop."""
    np = _np()
    b, c = np.asarray(b, "float64"), np.asarray(c, "float64")
    T = len(b)
    if T < 24:
        return {"dsr": float("nan"), "p": 1.0, "lb95": float("nan"), "n": T}
    d = own_sharpe(c) - own_sharpe(b)
    if float(np.max(np.abs(b - c))) < 1e-10:
        return {"dsr": 0.0, "p": 1.0, "lb95": 0.0, "n": T, "identical": True}
    rng = np.random.default_rng(seed)
    start = rng.integers(T, size=n)
    jump = rng.random((n, T)) < 1.0 / block
    fresh = rng.integers(T, size=(n, T))
    new = jump.copy()
    new[:, 0] = True                                   # every path starts a block at t = 0
    first = fresh.copy()
    first[:, 0] = start                                # ... at its own start point
    t = np.arange(T)
    bs = np.maximum.accumulate(np.where(new, t[None, :], 0), axis=1)      # month where the current block began
    idx = (np.take_along_axis(first, bs, axis=1) + (t[None, :] - bs)) % T
    del jump, fresh, new, first, bs                    # memory: about 35 MB each at n 10000, T 432
    cb = b[idx]
    srb = cb.mean(axis=1) / cb.std(axis=1, ddof=1) * math.sqrt(12)
    del cb
    cc = c[idx]
    src = cc.mean(axis=1) / cc.std(axis=1, ddof=1) * math.sqrt(12)
    del cc, idx
    ds = src - srb
    p = float((np.sum(ds - d >= d) + 1) / (n + 1))
    lb = float(d - np.percentile(ds - d, 95))
    return {"dsr": float(d), "p": p, "lb95": lb, "n": T}


def csv_values(text):
    """The GATE R csv ('month,net' + one line per month) -> {month: float or None}."""
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    if not lines or lines[0] != "month,net":
        raise ValueError("not a GATE R csv (header)")
    out = {}
    for line in lines[1:]:
        m, v = line.split(",", 1)
        if m in out:
            raise ValueError("month listed twice")
        out[m] = float(v) if v != "" else None
    return out


def csv_compare(net, ref, a=LATE[0], b=LATE[1], tol=CSV_TOL):
    """RISK2's seal=None net over a..b vs the csv values: every month present on both sides, set on both or on neither,
    and within tol. -> (ok, months compared, months that differ, largest absolute difference)."""
    pd = _pd()
    lo, hi = pd.Period(a, "M"), pd.Period(b, "M")
    got = {str(m): (None if v != v else float(v)) for m, v in zip(net.index, net.values) if lo <= m <= hi}
    months = sorted(set(got) | set(ref))
    bad, mx = 0, 0.0
    for m in months:
        if m not in got or m not in ref:
            bad += 1
            continue
        x, y = got[m], ref[m]
        if x is None or y is None:
            bad += int((x is None) != (y is None))
            continue
        dd = abs(x - y)
        mx = max(mx, dd)
        bad += dd > tol
    return (bad == 0 and len(months) > 0), len(months), bad, mx


def mine_figures(rd, cfgs, ST, CF):
    """Every figure this job compares, formatted as gm_risk2_v2 printed it (keys as REPORT, without the input keys),
    plus the method checks. rd: {label: {"bk": sealed design run, "rec": capture record}}."""
    np = _np()
    a, b = DESIGN
    fig, meth, info = {}, {}, {}
    for lab in BOOKS:
        bk = rd[lab]["bk"]
        v, w = own_largest(bk, a, b)
        fig[("i", lab)] = ("%s %s %.5f" % w[0]) if w else "n/a"
        for j in range(5):
            fig[("i5", lab, j + 1)] = ("%s %s %.5f" % w[j]) if j < len(w) else "n/a"
        wts = cfgs[lab].get("gross_weights") or {}
        for era, ea, eb in ERAS:
            s, nm, nc, (cut, dec), umax, cmin = own_limit(bk, wts, ea, eb)
            fig[("ii", lab, era)] = "%.4f (%d of %d)" % (s, nc, nm)
            info[("ii", lab, era)] = "largest uncut final own-weighted gross %.4f, smallest cut %.4f" % (umax, cmin)
            rec = rd[lab].get("rec") or {}
            pac = rec.get("pos_after_cap")
            if pac is not None:
                ga = weighted_gross(pac.reindex(index=bk["pos"].index, columns=bk["pos"].columns), wts)
                dis = sum(bool(cut[d]) != bool(ga[d] > GROSS_LIMIT) for d in dec)
                meth[("cut months, final positions vs after-cap gross > 5.0", lab, era)] = (dis == 0, "%d of %d "
                                                                                             "decision months "
                                                                                             "disagree" % (dis, len(dec)))
            else:
                meth[("cut months, final positions vs after-cap gross > 5.0", lab, era)] = (False, "no capture record")
        r3, cy = own_cost_per_risk(bk, a, b)
        fig[("iii", lab)] = "%.5f" % r3
        fig[("iii cost %/yr", lab)] = "%.3f" % cy
        for era, ea, eb in ERAS:
            fig[("era", lab, era)] = fmt_era(own_era(bk["net"], ea, eb))
        ms = earning_months(bk["net"], a, b)
        csum = own_contributions(bk).reindex(ms).sum(axis=1, min_count=1).to_numpy(dtype="float64")
        gr = bk["gross"].reindex(ms).to_numpy(dtype="float64")
        dmax = float(np.nanmax(np.abs(csum - gr))) if len(ms) else float("nan")
        ok = len(ms) > 0 and bool(np.all(np.isnan(csum) == np.isnan(gr))) and dmax <= SUM_TOL
        meth[("sum of contributions = engine gross, earning months", lab)] = (ok, "%d months, largest difference "
                                                                                  "%.1e" % (len(ms), dmax))
    ni, nc = rd[INC]["bk"]["net"], rd[R2L]["bk"]["net"]
    ms, xb, xc = common(ni, nc, a, b)
    s_inc = own_sharpe(ni.reindex(earning_months(ni, a, b)).to_numpy(dtype="float64"))     # the book alone, as gated
    s_r2 = own_sharpe(nc.reindex(earning_months(nc, a, b)).to_numpy(dtype="float64"))
    fig[("sharpe 1975-2010", INC)] = "%.3f" % s_inc
    info[("sharpe 1975-2010", INC)] = "%.4f" % s_inc
    info[("sharpe 1975-2010", R2L)] = "%.4f (not printed by gm_risk2_v2)" % s_r2
    info[("common earning months", "1975-2010")] = "%d (incumbent %d, RISK2 %d)" % (
        len(ms), len(earning_months(ni, a, b)), len(earning_months(nc, a, b)))
    fig[("plain sharpe difference", "1975-2010")] = "%.4f" % (own_sharpe(xc) - own_sharpe(xb))
    gi, gc = rd[INC]["bk"]["gross"], rd[R2L]["bk"]["gross"]
    _m2, gb_, gc_ = common(gi, gc, a, b)
    _m3, nb2, nc2 = common(2 * ni - gi, 2 * nc - gc, a, b)          # net at twice the costs = gross - 2 x cost
    fig[("plain sharpe difference", "2x costs (H2)")] = "%.4f" % (own_sharpe(nc2) - own_sharpe(nb2))
    info["identical"] = bool(len(ms) and float(np.max(np.abs(xb - xc))) == 0.0)
    # RETURN: the frozen function, as MUST 1 says (on the book's own net over the design months, as gm_risk2_v2 called it)
    pd = _pd()
    sl = slice(pd.Period(a, "M"), pd.Period(b, "M"))
    r = ST.paired_sr_test(ni.loc[sl], nc.loc[sl], n=BOOT_N, block=BOOT_BLOCK, seed=CF.TEST_SEED)
    fig[("ret", "n")] = "%d" % r["n"]
    fig[("ret", "dsr")] = "%.4f" % r["dsr"]
    fig[("ret", "lb95")] = "%.4f" % r["lb95"] if r["lb95"] == r["lb95"] else "nan"
    fig[("ret", "p")] = "%.4f" % r["p"]
    info["ret_identical"] = bool(r.get("identical"))
    o = own_paired_sr(xb, xc, n=BOOT_N, block=BOOT_BLOCK, seed=CF.TEST_SEED)
    fig[("own paired", "n")] = "%d" % o["n"]
    fig[("own paired", "dsr")] = "%.4f" % o["dsr"]
    fig[("own paired", "lb95")] = "%.4f" % o["lb95"] if o["lb95"] == o["lb95"] else "nan"
    fig[("own paired", "p")] = "%.4f" % o["p"]
    return fig, meth, info


def compare(fig, ref):
    """-> [(key, report figure, recomputed figure, pass)] in the order of ref."""
    return [(k, want, fig.get(k, "missing"), fig.get(k) == want) for k, want in ref.items()]


def key_txt(k):
    return " ".join(str(x) for x in k)


def verdict(rows, csv_ok, meth):
    """The last line. -> (agrees, text)."""
    bad = [key_txt(k) for k, _w, _g, ok in rows if not ok]
    mbad = [key_txt(k) for k, (ok, _t) in meth.items() if not ok]
    if not bad and csv_ok and not mbad:
        return True, "AGREES"
    why = []
    if bad:
        why.append("%d figure(s) differ from gm_risk2_v2.txt: %s" % (len(bad), "; ".join(bad)))
    if not csv_ok:
        why.append("RISK2's seal=None net 2011-01..2026-09 differs from the committed GATE R csv")
    if mbad:
        why.append("own METHOD check(s) failed (this recomputation is not valid as built; not by itself an error of "
                   "gm_risk2_v2): %s" % "; ".join(mbad))
    return False, "DOES NOT AGREE (%s)" % " | ".join(why)


# ===================================================================================================================
# the job
# ===================================================================================================================
class Job:
    def __init__(self, local=None, out=None, ref=None, cfgs=None, inputs=None, csv_path=None, keep_tmp=False):
        self.local = local or os.getcwd()
        self.lib = os.path.join(self.local, "lib")
        self.work = os.environ.get("BBG_WORK", os.path.join(self.local, "work"))
        self.free = os.path.join(self.work, "free")
        self.out = out or (lambda s="": print(s, flush=True))
        self.ref = REPORT if ref is None else ref
        self._cfgs = cfgs                 # tests: configs cut to a synthetic panel
        self._inputs = inputs             # tests: synthetic inputs
        self.csv_path = csv_path          # tests: another reference csv (None = the job's pinned copy)
        self.csv_sha = GATE_R_SHA         # tests: the sha256 of their own csv
        self.keep_tmp = keep_tmp
        self.risk2_hash = RISK2_HASH      # tests: a planted other hash must make the job refuse
        self.inc_hash = INC_HASH
        self.manifest_path = None         # tests only: a fake manifest (None = the job's registered copy)
        self.manifest_sha = None
        self.freeze_digest = None
        self.tmp = None
        self.ran = []
        self.phase = "checks"
        self.t0 = time.time()
        self.start = dt.datetime.now(dt.timezone.utc)
        self.input_record = None
        self.input_counts = (None, None)

    # ---- 1. the job's own files (gm_risk2_v2 materialize; payload list and pins of this job)
    def materialize(self):
        o = self.out
        self.tmp = tempfile.mkdtemp(prefix="gm_risk2_recheck_")
        root = os.path.join(self.tmp, "pkg")
        bad = []
        for rel in sorted(PAYLOAD):
            data = payload_bytes(rel)
            p = os.path.join(root, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(data)
            got = sha_file(p)
            ok = got == PAYLOAD_SHA[rel]
            o("JOB FILE %s | sha256 %s | registered %s | %s" % (rel, got, PAYLOAD_SHA[rel], "PASS" if ok else "FAIL"))
            bad += [rel] if not ok else []
        for rel, want in (("tools/gm_risk/risk.py", RISK_PY_SHA), ("tools/gm_risk/run.py", RUN_PY_SHA),
                          ("tools/gm_risk/risk2.py", RISK2_PY_SHA), ("tools/gm_risk/inputs2.py", INPUTS2_PY_SHA),
                          ("tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt", MANIFEST_SHA), (GATE_R_REL, GATE_R_SHA)):
            if PAYLOAD_SHA.get(rel) != want:
                bad.append(rel + " (not the registered file)")
        if bad:
            raise Stop("the job file is damaged (%s); nothing run" % ", ".join(bad))
        if root not in sys.path:
            sys.path.insert(0, root)
        from tools.gm_risk import risk as RK
        from tools.gm_risk import run as RUN
        from tools.gm_risk import risk2 as R2
        from tools.gm_risk import inputs2 as I2
        self.RK, self.RUN, self.R2, self.I2 = RK, RUN, R2, I2
        imp = {"tools/gm_risk/__init__.py": sys.modules["tools.gm_risk"].__file__, "tools/gm_risk/risk.py": RK.__file__,
               "tools/gm_risk/run.py": RUN.__file__, "tools/gm_risk/risk2.py": R2.__file__,
               "tools/gm_risk/inputs2.py": I2.__file__,
               "tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt": RUN.MANIFEST}
        for rel, p in imp.items():
            got = sha_file(p)
            ok = got == PAYLOAD_SHA[rel]
            o("IMPORTED %s | sha256 %s | %s | from %s" % (rel, got, "PASS" if ok else "FAIL",
                                                         "the job's copy" if p.startswith(root) else "elsewhere"))
            bad += [rel] if not ok else []
        if RUN.MANIFEST_SHA != MANIFEST_SHA:
            bad.append("run.MANIFEST_SHA")
        if bad:
            raise Stop("an imported tools/gm_risk file is not the registered one (%s); nothing run" % ", ".join(bad))
        o("risk.py %s | run.py %s | risk2.py %s | byte-identical to the repository files (sha256 above)" % (
            RK.VERSION, RUN.JOB_VERSION, R2.VERSION))
        if self.csv_path is None:
            self.csv_path = os.path.join(root, *GATE_R_REL.split("/"))

    # ---- 2. platform
    def platform(self):
        import platform as PF
        import numpy
        import pandas
        try:
            import scipy
            sv = scipy.__version__
        except Exception:  # noqa: BLE001
            sv = "missing"
        self.out("PLATFORM now (this PC): python %s, numpy %s, pandas %s, scipy %s | gm_risk2_v2 on 2026-12-27: python "
                 "3.15.0, numpy 2.5.4, pandas 3.1.1, scipy 1.18.1" % (PF.python_version(), numpy.__version__,
                                                                      pandas.__version__, sv))

    # ---- 3. gm code vs the freeze record and engine_ref.json (gm_risk2_v2 check_engine, unchanged)
    def check_engine(self):
        o = self.out
        import gm
        import gm_engine as GE
        import diag_a2 as DG
        from gm import config as CF
        fp = os.path.join(self.lib, FREEZE_NAME)
        ep = os.path.join(self.lib, "engine_ref.json")
        bad = []
        if not (os.path.exists(fp) and os.path.exists(ep)):
            raise Stop("lib\\%s or lib\\engine_ref.json not found" % FREEZE_NAME)
        fs = sha_file(fp)
        o("FREEZE lib\\%s sha256 %s | registered %s | %s" % (FREEZE_NAME, fs, FREEZE_SHA,
                                                            "PASS" if fs == FREEZE_SHA else "FAIL"))
        if fs != FREEZE_SHA:
            raise Stop("the freeze record is not the registered one")
        fr = json.load(open(fp, encoding="utf-8"))
        ref = json.load(open(ep, encoding="utf-8"))
        gm_dir = os.path.dirname(os.path.abspath(gm.__file__))
        here = GE.gm_code_hashes(gm_dir)
        same_f = here == fr["engine"]["gm_files_sha256"]
        same_r = here == ref["code"]["gm_files_sha256"]
        es = sha_file(ep)
        same_e = es == fr["engine"]["engine_ref_json_sha256"]
        gd = GE.gm_data_hashes(gm_dir)
        same_d = gd == ref["code"].get("gm_data_sha256", {})
        o("GM CODE (%d files, %s) vs freeze record %s: %s | vs engine_ref.json: %s | gm\\data (%d files) vs "
          "engine_ref.json: %s | engine_ref.json sha256 %s vs freeze: %s" % (
              len(here), gm_dir, FREEZE_NAME, "IDENTICAL" if same_f else "DIFFERS", "IDENTICAL" if same_r else "DIFFERS",
              len(gd), "IDENTICAL" if same_d else "DIFFERS", es[:16], "IDENTICAL" if same_e else "DIFFERS"))
        for k in sorted(set(here) | set(fr["engine"]["gm_files_sha256"])):
            if here.get(k) != fr["engine"]["gm_files_sha256"].get(k):
                o("   gm file differs: %s" % k)
        bad += [] if (same_f and same_r and same_d and same_e) else ["gm code / data / engine_ref.json"]
        ev, ih = CF.ENGINE_VERSION, CF.cfg_hash(CF.A1_INCUMBENT)
        o("ENGINE %s (freeze %s) | A1_INCUMBENT %s hash %s (freeze %s; this job requires %s)" % (
            ev, fr["engine"]["version"], CF.A1_INCUMBENT["name"], ih, fr["book_judged"]["cfg_hash"], self.inc_hash))
        bad += [] if (ev == fr["engine"]["version"] and ih == fr["book_judged"]["cfg_hash"] and
                      ih == self.inc_hash) else ["engine / A1"]
        pins = fr["lib_sha256_existing"]
        for n, mod in (("gm_engine.py", GE), ("diag_a2.py", DG)):
            got = sha_file(mod.__file__)
            ok = got == pins.get(n)
            o("LIB %s (imported from %s) sha256 %s | freeze %s | %s" % (n, os.path.dirname(mod.__file__), got[:16],
                                                                       str(pins.get(n))[:16], "PASS" if ok else "FAIL"))
            bad += [] if ok else [n]
        self.freeze = fr
        self.gm_dir = gm_dir
        tp = os.path.join(gm_dir, "trials.csv")
        want = (fr["trial_log"]["digest"], fr["trial_log"]["book_pod_rows"])
        if not os.path.exists(tp):
            o("TRIAL LOG PREFLIGHT %s not found | FAIL" % tp)
            bad.append("lib\\gm\\trials.csv missing")
        else:
            try:
                got = tuple(DG.trial_rows_digest(tp)[:2])
            except Exception as e:  # noqa: BLE001
                got = ("not readable (%s)" % type(e).__name__, -1)
            tok = got == want and want[1] == BOOK_POD_ROWS
            o("TRIAL LOG PREFLIGHT %s book / pod digest %s (%d rows) | freeze %s (%d rows) | %s (read only; this job "
              "appends no row)" % (tp, str(got[0])[:16], got[1], want[0][:16], want[1], "PASS" if tok else "FAIL"))
            bad += [] if tok else ["lib\\gm\\trials.csv book / pod digest"]
        if bad:
            raise Stop("not the registered engine (%s); nothing run" % ", ".join(bad))

    # ---- 4. the store (gm_risk2_v2 check_store, unchanged; the copy goes to the temporary folder only)
    def check_store(self):
        o = self.out
        I2 = self.I2
        try:
            res = I2.check(self.free, self.manifest_path or self.RUN.MANIFEST, self.freeze_digest or
                           self.freeze["data"]["free_inputs_original_digest"], o,
                           manifest_sha=self.manifest_sha or I2.MANIFEST_SHA)
        except I2.InputStop as e:
            raise Stop("input check %s; nothing was built" % e, "store")
        self.input_counts = (res["exact"], res["converted"])
        self.input_record = res.get("record_digest")
        o("INPUTS exact %d, converted by record %d | gm_free_inputs.zip sha256 %s | input record digest %s" % (
            res["exact"], res["converted"], res["zip_sha"], self.input_record))
        store = os.path.join(self.tmp, "store", "raw")
        bad = 0
        for rel, src in sorted(res["files"].items()):
            sub, rest = rel.split("/", 1)
            dst = os.path.join(store, *rest.split("/")) if sub == "raw" else os.path.join(store, "research",
                                                                                          *rest.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            bad += sha_file(dst) != res["sha"].get(rel)
        o("STORE the %d checked files copied byte for byte into the first run's layout (raw/, raw/research/) in the "
          "temporary folder: copies equal to the sha256 accepted by input step (f) %d of %d" % (
              len(res["files"]), len(res["files"]) - bad, len(res["files"])))
        if bad:
            raise Stop("a copy of the store differs from the sha256 the input check accepted (nothing was built)",
                       "store")
        self.store = store

    # ---- 5. configurations: the incumbent and RISK2 only
    def configs(self):
        if self._cfgs is not None:
            return self._cfgs
        from gm import config as CF
        return {INC: CF.A1_INCUMBENT, R2L: self.R2.RISK2}

    def print_configs(self):
        from gm import config as CF
        o, RK, R2 = self.out, self.RK, self.R2
        for lab, cfg in self.configs().items():
            o("CONFIG %-10s %s" % (lab, R2.describe(cfg)))
            RK.check_supported(cfg)
        pr = R2.check_definition()
        o("RISK2 DEFINITION (item 1) %s | config hash %s | %s" % (
            R2.NAME, R2.config_hash(), "PASS: A1_INCUMBENT + deep copies of risk.VOL_FLOOR and risk.GROSS_WEIGHTS, no "
            "cost_ceiling key" if not pr else "FAIL " + "; ".join(pr)))
        if pr:
            raise Stop("RISK2 is not the registered definition; nothing run", "hash")
        h = CF.cfg_hash(R2.RISK2)
        o("RISK2 config hash %s | required %s | %s" % (h, self.risk2_hash, "PASS" if h == self.risk2_hash else "FAIL"))
        if h != self.risk2_hash:
            raise Stop("RISK2's config hash %s is not %s; this job refuses to run" % (h, self.risk2_hash), "hash")

    def recheck_risk2(self):
        from gm import config as CF
        R2 = self.R2
        c = self.configs()[R2L]
        pr = R2.check_definition()
        h = CF.cfg_hash(R2.RISK2)
        if "cost_ceiling" in c:
            pr.append("the config about to run holds a cost_ceiling key")
        if self._cfgs is None and c is not R2.RISK2:
            pr.append("the config about to run is not risk2.RISK2")
        if h != self.risk2_hash:
            pr.append("config hash %s is not %s" % (h, self.risk2_hash))
        self.out("RISK2 RECHECK right before the books run: definition, hash %s, config to run | %s" % (
            h, "PASS" if not pr else "FAIL " + "; ".join(pr)))
        if pr:
            raise Stop("RISK2 is not the registered definition right before the runs; nothing run", "hash")

    # ---- 6. inputs (run.py build_inputs, unchanged)
    def build_inputs(self):
        if self._inputs is not None:
            return self._inputs
        t = time.time()
        inp = self.RUN.build_inputs(self.store)
        self.out("INPUTS built by run.py build_inputs (free-data form, no A1 panel cells) (%.0fs): design inputs cut "
                 "at the seal vs uncut inputs on design months, cells that differ (expected 0): %s" % (
                     time.time() - t, ", ".join("%s %d" % kv for kv in inp["agree"].items())))
        if any(v != 0 for v in inp["agree"].values()):
            raise Stop("the design inputs and the uncut inputs disagree on design months (nothing run)", "run")
        return inp

    def check_names(self, columns):
        o = self.out
        bad = []
        for lab, cfg in self.configs().items():
            pr = self.R2.validate_names(cfg, columns) if cfg.get("vol_floor") or cfg.get("gross_weights") else []
            o("NAMES %-10s vs %d panel columns: %s" % (lab, len(columns), "PASS" if not pr else "FAIL " + "; ".join(pr)))
            bad += pr
        if bad:
            raise Stop("config names do not fit the panel columns", "run")

    # ---- 7. runs (gm_risk2_v2 run_books, unchanged)
    def run_books(self, inputs, seal, labels):
        from gm import execution as EX
        RK = self.RK
        R, D, S, days = inputs
        cfgs = self.configs()
        out = {}
        with RK.installed():
            for lab in labels:
                self.ran.append((lab, seal))
                with RK.capture() as cap, contextlib.redirect_stdout(io.StringIO()):
                    bk = EX.run_k1(R, cfgs[lab], D, S, days, seal=seal)
                if len(cap) != 1 or cap[0].get("pos_after_cap") is None:
                    raise RuntimeError("capture: expected one gm.book.run record with the capped positions, got %d" %
                                       len(cap))
                out[lab] = {"bk": bk, "rec": cap[0], "cfg": cfgs[lab]}
        if RK.is_installed():
            raise RuntimeError("wrappers still installed after the runs")
        return out

    # ---- 8. own measures, beside the report
    def recompute(self, rd, rl):
        from gm import config as CF
        from gm import stats as ST
        o = self.out
        cfgs = self.configs()
        fig, meth, info = mine_figures(rd, cfgs, ST, CF)
        fig[("input", "record digest")] = str(self.input_record)
        fig[("input", "exact")] = str(self.input_counts[0])
        fig[("input", "converted by record")] = str(self.input_counts[1])
        rows = compare(fig, self.ref)
        o("")
        o("=" * 100)
        o("RECOMPUTATION (CHECK_RISK2_RUN.md MUST 1): own code on the sealed design runs (k = 1, costs x1, earning months "
          "%s..%s); gm_risk2_v2.txt's figure beside the recomputed figure, to its printed digits" % DESIGN)
        o("=" * 100)
        for k, want, got, ok in rows:
            tag = "MUST 1" if k in MUST1_KEYS else "also  "
            o("%s %-48s | gm_risk2_v2 %-60s | recomputed %-60s | %s" % (tag, key_txt(k), want, got,
                                                                       "PASS" if ok else "DIFFERS"))
        from gm import book as B
        for lab in BOOKS:
            gc = cfgs[lab].get("gross_cap", B.GROSS_CAP)
            info[("gross limit of the config", lab)] = "%s (the measure counts a month cut at a final own-weighted " \
                "gross of %.1f; a config limit other than 5.0 would make (ii) not the registered measure)" % (gc, GROSS_LIMIT)
            if float(gc) != GROSS_LIMIT:
                meth[("config gross limit = 5.0", lab)] = (False, "the config's limit is %s" % gc)
        for k, txt in info.items():
            if isinstance(k, tuple):
                o("INFO  %-48s | %s" % (key_txt(k), txt))
        o("INFO  RISK2's design net identical to the incumbent's: %s | paired test 'identical': %s" % (
            "yes" if info["identical"] else "no", "yes" if info["ret_identical"] else "no"))
        for k, (ok, txt) in meth.items():
            o("METHOD %-60s | %s | %s" % (key_txt(k), txt, "PASS" if ok else "FAIL"))
        # GATE R csv
        csv_ok, nm, nb, mx = False, 0, -1, float("nan")
        try:
            h = sha_file(self.csv_path)
            text = open(self.csv_path, encoding="utf-8").read()
            refc = csv_values(text)
            csv_ok, nm, nb, mx = csv_compare(rl[R2L]["bk"]["net"], refc)
            pinned = h == self.csv_sha
            o("GATE R csv %s sha256 %s | committed file's sha256 %s | %s" % (
                os.path.basename(self.csv_path), h, self.csv_sha, "PASS" if pinned else "DIFFERS (not the committed "
                                                                                         "file)"))
            csv_ok = csv_ok and pinned
        except Exception as e:  # noqa: BLE001
            o("GATE R csv not read (%s)" % type(e).__name__)
            csv_ok = False
        o("GATE R RISK2 seal=None net %s..%s vs the committed csv: months %d | months differing (> %.0e, or set on one "
          "side only) %d | largest abs difference %.1e | %s" % (LATE[0], LATE[1], nm, CSV_TOL, nb, mx,
                                                                "PASS" if csv_ok else "DIFFERS"))
        return rows, csv_ok, meth, fig

    # ---- main
    def run(self):
        o = self.out
        o("=== %s === %s | started %s UTC | checks gm_risk2_v2 (its figures as printed in tools/bbgq/results/"
          "gm_risk2_v2.txt, sha256 %s) | writes nothing but this report | RUNNING COUNT of rule changes made after a "
          "result: %d (unchanged by this check)" % (JOB, JOB_VERSION, self.start.strftime("%Y-%m-%d %H:%M:%S"),
                                                     REPORT_FILE_SHA, RUNNING_COUNT))
        try:
            self.materialize()
            self.platform()
            self.check_engine()
            self.check_store()
            self.print_configs()
            self.phase = "inputs"
            inputs = self.build_inputs()
            self.check_names(list(inputs["design"][0].columns))
            self.recheck_risk2()
            self.phase = "runs"
            rd = self.run_books(inputs["design"], "design", BOOKS)
            rl = self.run_books(inputs["live"], None, BOOKS)
            o("RUNS done: incumbent and RISK2, sealed (seal='design') and seal=None, k = 1, costs x1, wrappers "
              "installed; nothing else (%.0fs). The incumbent's seal=None run is made as MUST 1 lists it; no figure "
              "is read from it" % (time.time() - self.t0))
            self.phase = "measures"
            rows, csv_ok, meth, _fig = self.recompute(rd, rl)
            agrees, txt = verdict(rows, csv_ok, meth)
            npass = sum(1 for r in rows if r[3])
            o("")
            o("COUNTS figures PASS %d of %d (MUST 1's own %d of %d) | GATE R csv %s | method checks PASS %d of %d" % (
                npass, len(rows), sum(1 for r in rows if r[3] and r[0] in MUST1_KEYS),
                sum(1 for r in rows if r[0] in MUST1_KEYS), "PASS" if csv_ok else "DIFFERS",
                sum(1 for v in meth.values() if v[0]), len(meth)))
            o("NOTHING WRITTEN: no trial row, no GATE R file, no change to local\\lib or local\\work (temporary folder "
              "removed)")
            o("%s DONE %.0fs" % (JOB, time.time() - self.t0))
            o(txt)
            return agrees
        except Stop as e:
            o("STOP: %s. %s." % (e, CONSEQ[e.conseq]))
            o("%s STOPPED %.0fs" % (JOB, time.time() - self.t0))
            o("DOES NOT AGREE (the recomputation did not run to the end: see STOP)")
            return None
        except Exception as e:  # noqa: BLE001
            o("STOP during %s: %s. %s." % (self.phase, frames(e), CONSEQ["run"]))
            o("%s STOPPED %.0fs" % (JOB, time.time() - self.t0))
            o("DOES NOT AGREE (the recomputation did not run to the end: see STOP)")
            return None
        finally:
            if self.tmp and not self.keep_tmp:
                root = os.path.join(self.tmp, "pkg")
                if root in sys.path:
                    sys.path.remove(root)
                shutil.rmtree(self.tmp, ignore_errors=True)


def main():
    local = os.getcwd()
    sys.path[:0] = [os.path.join(local, "lib"), os.path.join(local, "pylib")]
    Job(local).run()
    return 0


# ==== PAYLOAD (generated by tools/gm_risk/build_risk2_job.py from the repository files; do not edit by hand) ====
PAYLOAD_SHA = {
    'ref/risk2_net_2011-01_2026-09.csv': '40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036',
    'tools/__init__.py': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    'tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt': 'ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76',
    'tools/gm_risk/__init__.py': '925bdf9bdb8d417f3051dec8945b30c3a8a9b96ffc8714e10a44d9aba8f9944c',
    'tools/gm_risk/inputs2.py': 'b8da755b14cf72370c40c80ba332da11237080a387d654c1a3c955aa53a1313b',
    'tools/gm_risk/risk.py': '5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5',
    'tools/gm_risk/risk2.py': '3e10c8738c7fabfb8cb4173619a8d2f55f39d588f46e8269245bec07dd97f5b2',
    'tools/gm_risk/run.py': '51ca76ce75d38e22b021e45feab93b7c569845dca9f0f0b02adfb534014df5c0',
}
PAYLOAD = {
    'ref/risk2_net_2011-01_2026-09.csv': [
        'eNpFV8vSXjcI2/dZ0o7NxcADdaabppu8/1Q24mSRRfT7YMBC6Pv3v5+//vnx8+9ff8ja+8+1f6y/lmzxs1KToFxwh5vtsw5BfSAQ',
        'LdVF0C6oKmFrpRP0H38CXafyZKkRPY1GrZBYSjReVDXPozpX5YtqsZbkme+rv6+zV+Ivje71UHHFP/NNdPfZVShMkhE2yzriq/Id',
        'FTZgp1atY0HwnVy4qbbbIagv6N4h22oVUeNVK8JzL6J+A5iUVojM0e5AqNrepnOUHXDZJ3wSSN4lqpWmROsdPb5dYxJgB5D8PruS',
        'AXaXddLKqpzgKws3SXn4K0vZABU9iiQ2QXlB78O6rQqiyicQ0UhfRJsDx+TmPwGaA24CYlQq0dMc8pUnThJkA/B1+Z6g3YBluD3X',
        'd7Q5gJh4cJaltwM3gJwTO4VX/aYAuLKUFXQH0IJ3/8vVbgdesYYO7F1CtFuwPRTPGovom4JLWI2SIGhdFpISzfmeU+AWmIM1R08z',
        'y/GG1dS224F3VW0F376jbwpQVRmYOGB3ACnhDVS9UXYAuWOM5/umAJiqIGwegq8BhU4hQOfvpABedTmGcMCuH+XjCY4V0Ve/xDmO',
        'bDfBngHUnxmyjCgbkIrQqwfWZwj0FEJETITmQKYf0TUgh+CevApDtIcAPbkJeIMcAtDPS2oz2e6AICmMm83RpoCEQjNacc6oQEXt',
        'IK/OqEDiCUA2JdgzoFAVP6FC9DFgGcQm1pmg3QDwYhX+EkRPK65m+O76D+uHNmp5tV6dbwbQpwV0Ee36l6nYXjzK+qGMByM/UTkD',
        'YimR4iyrGyAoNrJa3GJm4I7GhrososK0MC9oI0GqgCOm8l1jOnD1ImwP+GRQ0BE5qx8gvkXg7niP72h3AI0CKWSOJneOQYm+pCgC',
        'kMAFIYlGRwYFcmeU/PhUIAzw2gzLRaB1FaPBJAXAk8uK1racIUCnLOLsJMoOKDgEdhhR4xucVMyhECUJ0CkRFpYkAdaoQdx64nJa',
        'YMvwiDEZZPe1FIvLJ2hxPWA2RgXy24XgUCqyJfrqWp6Y7/iOvg74hrRga76yajiQ4CaepnWwhgNgDiarl0ZRBrAysPTxXAQfBXAI',
        'jwK+EmT9J1Ogj5tocwANWXqFl+hrACQ0DA0wgm0GTmCMpBdJTQPsgG/3ERudKYCGIgUZlBwQbIeNKERfWZgMvHf5DStrOnA3Ecbl',
        '9eWi3ARYvOUtbxd9LYC9uaP5FOeCVMKzoRk9GxftHkiiWijZBDhcMI7W9ua/6BgiJKY5YUmCY4lBEIIkAVho6sbvZw5WGlqoDMAe',
        'wM1l4X1ZGP0AxivBmJfs/pQAUpbwJEW0RcNP3hyCYC/Dy3e4jEOwhSASPgNzQ9D7JkNWpybmmdEQLJM193MZ5k4sr+/+7gCsE8xX',
        'zv3VUbEhsaJ5Ve9CXQfMbkMnnyEMKA7U8RlV+QwhxiAVa/aCYwjBYUe/+63GEDpkv9yfTRZh+bB9daRyPn/lJ67BMlnzOVchWGG7',
        'N5HIuCFMhuIPQrDL97uezXQCUAgx2kAXwS6/7vPHIfi9Pz7HPmVWrP/cXQKfO2epgzDaaMJrlc77CxyiV4+m6OeIL4H8WU/5/CAW',
        'dkDJ9hxtAmCVYWvZJug/qM6vWwTbDNkOrC1ZBIPeG3qXPp/TCujGaMWXVLVeBEoVyQZHBLCJQ0jVzw7iesMyCN41XkCgjbnes3x2',
        'EA97Be6JmxgboLtew+eocj9i3rML+Nwglghetrn+uUG4GPx2yK1EuQpNN4z6magxyxzfR7PNPjcA41CYozlbre4wWDApzHUWgZlc',
        'W88UPh3E/WaHYckBpAvCPDskYwiRgWCOc0Dh1sMAYEEq0XEDgl86/n4pyOcI72AtGiL57Qhh3hIs2ETnR8EGk55JkTGE8LnY2nsN',
        '2FMQ0EGBVSf4OuB3DYgas2oRwP+B+5N8GTu4ISD41+M+dlBTsYnteXf57ODKu/Wa7WMHsfHgGSBMBDkCUDpw48zR/knk4CoWrxPs',
        'EYBFw7Q2hc+ngWg+du4ZtBkg1zxfHSGaXaldsu4Bi/4APbnt/x8tIPyI',
    ],
    'tools/__init__.py': [
        'eNoDAAAAAAE=',
    ],
    'tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt': [
        'eNqF3N2WHdWxJeB7P4Wf4HT+/1xKIEAgSrJKOgjd1Mhfm9MY3IDPsfvp+5t776raWdIYzYWNjYiduVasiDlnzJUv39bvXj4vyi+e',
        'fV+23c1/LL//95+nZp7avSzateqqvW3qfh3nut+6uVjaoh7bqqrarayWfuq3Yaj6smyLtajadl6mrij+9PI+6DePQdtu2odh6Odp',
        'Kuap3Mppqqpm2sZ+q4ZmXLuy3ZZ2ada5HretHsdhK+a+6dpyXfp5XR6CfvniMWi1F+M2l/NeNcs2tsXQlFvdbNveV0sxDk3f73Pb',
        '1kvT7mPl4cdlLLe+Lra+7+ZymR6Cvvj4GHRbl2rv274au3mbiqVol7Kqy7HZ631vu7qZh35Y6nIZ132Zh2pZPWrTl/PYDfU+jQ9B',
        'v37+GLQbymXotnGv+3rbLOm0DeMwW7+mmppxsH6NJWqHafZ8ZdVWe9WvdbuMQ1sU8+OafvvmMejurUZLWG/zMDTt1HvApaunui3H',
        'trEO3nWzgOu0+D/7ycuX2zi1U7Vu6zatD0Fvr9a0KMpyWJpm6YZh6oei3mf7kHfd52JYvWG/LX5ha7ammZtpn5d9nKd5q6pxmJps',
        '1O27L14ed78obVFfVbs374aiH5MHnrhcJFa5F305DmVRVMNUFJ5sK/dlqMZy8qe61dY+BL1+/a0dy9FO11W9FoNdGixvV+zrOFZd',
        '0dd1U6xTcmgo5qYs67KuJekyrPK5sKF/+vHu9s2Pp1CWeuvarur6vtjmfWzGtivHYt/abqn33pM0k1ySbKK3qy1vu3Xr+nHoZXy3',
        '/+m37fdt+m352/969v721etXL9+9vnl9++722ffnPO0m52Sqy9br2qmy7/xVW9xxkl+TlWuade0Wq1msvWQe9q2v+l1GFXtZPoZ/',
        '/uxZWfx4jrr1Q1lvwzo0s7+bhtY62uR1bbqisfVO2dru1TQt3dqWQ7+0tXRtp6VfG2dqvor69tmnD731krxflmbc7L0V6fe6Kme5',
        '6e9rDz90xbyNxbzvfd0M+z7Xe7u1WzN03TZXV+G/eHbzafh2LaxwU41j3zXjuJTzWpZyrNmLdd+WaqwbP+QH5knCyGvJ6Az6275f',
        'trm+Cv/Ni88s+dgtbTtWVTfsNr4sq3ndu7Ua1iaLsW7tWu6z1+vzOyrFUqpQ6yIzLHl/CP+Zp++HqphVE7lXqSZKV7/1So1yuUzz',
        'XPWjtOv6ppWa1SajnZGuqWx4v/Zz31+Ff/Ps1bt3Rfn87fddO94fl7Zv96nNCevKOguyNQ5OX+zDuNTb5P9vrUQ3qn2lgjGWS905',
        'fms71NO6fhpdfX+I3hT7tM5j0y/yRO1sy2paLfdstdZSyo2FwNVY7Ur01G1yXJI7mfs+FU09fSb6N4/R266v16kvunUoxB92Z7h3',
        'cJQ3/WSdB+XFPy3nZe6qsp9Lq60tyDCHtyuWz0S/eYzu9edlGDSLdayWptYZ6rkZmnWZxrooRkfVUtnxymHqnWSNZW4Eb6ein+bh',
        '0+j6yUP0qmuGdi7btZ76vuq2vtmk+VbWct877Hu514ueMDli07LUQ90WKepl16nkS/Vp9K8OuyqH+8G/OHSyp+nKdDbHXT8ah2ro',
        'JjVnLpqm9PxzVVSFstGnG69T4QB+Gl2HeYje71s5KPkKVFGtnWa4bGpaK+9LIYe2TbrW8yhFp6qURsO+2KxhtxvVtH8a/eXVuuuk',
        'baHkF9Oudulys7KzVM02jzWEsO+1UM0qOzY1ot5rR3rUSMtdYeuua819dJX8IboCNTZzUU1OZtNW9dhph52229UpsXO9VprH6MRq',
        'H301e7GtUcr9GfVt/sxp+u5q3fWBVvfXIvd9lTRbV5T1vowq8DoANWmW+zbL+Xbdp3ntR2mztmNX9mtpWz6N/v2Hx+h7ObeNqqK/',
        'WWkRNMgxj94VaoyapTw3g7Kpp5dV3zcTzDJatkJVaJbPZOTN66voq3LYdWXZOIpN3amvSlm5AQr7XtU61iK99c1dWs2Wv3Hamnm1',
        'hJBL+ZnTdHuV74NjoiN4pJydpap38AjEmWu9xNKAfTr/0ixLK5vard+LSrKvTiw8UH4m39/fXtWZaZjF6GrlFqjT8ut92Bq5U0kX',
        'vRrym6GCYVPrduu07P7cpBcAastefxr941UVKxW6fSr7ct3XVLNVKMCyLTtPmU5YV8U4Vacnbda6aOdirut9HOdhB9euMvLLF+8/',
        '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',
    ],
    'tools/gm_risk/__init__.py': [
        'eNpTUlJKz40vyizOtlIoyUhVALEUkhPzUjJTEktSFdJzdY31DPQMdMHiGum5+s4ejn7ursF6uSk6Cql5JUWVCvlpCkYGRma6hka6',
        'hgaaOgpJpZk5JQr+oSHBni6uQBP0FTQyS1JzFQw19ZSUlLgA8GchPA==',
    ],
    'tools/gm_risk/inputs2.py': [
        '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',
    ],
    'tools/gm_risk/risk.py': [
        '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',
        'rZU8J504Ut5Rkb8M5+ggM3Ghdd2ERd2DUi/7US4MZ4OieWmohhKzHTE1sVLHgZd7pylkzY0MhOVWCkkKWbDF/clABjl3Da2OLC+r',
        'e8X7B9qm28Rp3f5qmlymFhHotAsLzgPfaCTpZWo2dqSZYbDfuAJlnTvKkujigwxqFfTGTABvzO0Qj0pBigBdiPboSjUCk8wSVo5V',
        'OlvYR+3yN+qmkrpx1roIZt7/UpGMRp2me/JmljV1lPFlftyYxQl5i2rv9lVtg2VuyJe+Xpo3u6BtKvevL4DZ9S0rdakKd5jkxSmu',
        'Y6heC6HSvT8HTHBTp82to7GFhhPhxQf+PqWeBUFtTZu0gAMCqz8he/NX08mCkdMhK+jaNgta7dh+OpSVSsUxflWeai+TJ+Lg7kOx',
        'Ccj4cJOT6OEhlIDmj3GTg6mEflt9xOQWe0/l8smtLHx/cHkjnqsZd9NEvwCBphJQv1UjDdiTAkpWxRwErUB7cqszny+m9E2HWjbo',
        'Oo7lO2LWWAbfxXXNPKQK3Uw9YkeuYPt1MEBfeWjWDPGVIRSupL905UUdTODXvUKMYIcpy0WOoGq8/1z8Mjv+ca+9oANEj0Gg16hM',
        'EZg9YZ/6ZWfLUsv+ZHz15GF6hTGCZYZN6fo7ZemUTzH9y1T9S66gdjIUU0CUU7oKNVbpspQY+OHEtNhf62l2vsvKNz7/XIfd5HTA',
        'IXTd3r2dTg6Wy+xj3qCL5r4LnDaYmUiZ6Eg+7VVIay2a7ttO6rjJi1cumD23MlSGrax06Uaz+zmLUutn9/rTLemZuuear2OSln4x',
        '0yX54x5cAc8uWQPf8SjPrWvHDHqDxijsuf4GL5WD1mWTlldHNN0sUmkPQXN8ORb98cJLA2q7Dtkcp6J1kqEDiTTAbS18MAwV+vXU',
        'nDzigcj/HMBOHefUy6WmKDXiafCYuk2gg8kRUUF60BFv8UXujV9nmFJdNtJwRKgbkabjf69Y8+3c2DiKQMyz3GrHDGxuAYXM/ImA',
        'e5XnG/hKNGnbxdxRtwR/+HKqcmKo2Kk74Lgy5OPSpN30bmQKYMDJ7xR/6BsZ6grueEvNc3VVQIraMymjUBdwx5wg4hz5r9ElYoX6',
        'Q2L6lWNX41XLBYC8jYFuXc+18OTQXVtHdS1NC9uKAFvLIBjdhR1ysiPRSQxVMg5GEw2p7/vY0OOIhyBkV07nPxP5ybyHM9t49+bA',
        '7eDDDSmQAFkRCzYpaQJhGPMt8Oe9FEKveNyfh2RW6UaDh9+9pIc9WE5NPvls8qnjxhy6uY5fjDz9L5waAUVfpx8VrkHTE5e01UYB',
        'nw5of4vDoIpSeE2XPYdG52ncTTvAGJsmoEbumC2QwDXm4Lg//roQNRM0thzwAmV1hSYwGrH23u2ZQ41dB1R8VsvMe0mQ1/YuJMCO',
        'OKOCVK0Wh0IKIxZXJoZvuCoTw8/ShqjHVb9zg4EqwxyKA1cVttffOYr+6KrrLhaxzjYD/dtnAvyPrgxK5I8Q+EaaOuoPgEyHqdXG',
        'iV+epy5FMLptR4J5oLv8381FdVc9Jn7qL8OC9dz4FV6d0l3Kse6lf/0zPjIiSbaVxTL8ZoQaUnGZ8Rs5nzrrUuqnqiydIRV4dUZB',
        'rVqiSd9+l5MzrhQV9HMyaj3vGswUVeAzwfuS72LJk8jv6wjNMQs9dMVKQU386fp751AEv68HxhatsobTLbio4xRFqHNr1BGcblL7',
        '3DkkA46y3W0k2o7J2XNxSgXn8laYuoTUsoIk07iVKo0FfgfE3XxJ07ZeSENJs/iiTogidlVY9dL2lZSy+xk7t2cQSNpiGbs0k3ZR',
        'GM8PG9AWzNwMoX4mIhJr3niTZ0AxUGnO40E3QHOkMDpxc+RNylGPHtqjKNOMdK0tKr09lTNTUN7c/rre1nVKoxDD9c5uUfZosXOk',
        'cGyZdKcx1tI51bGGvEhSy4tsER35SRKy7nCRqR/a8obyp9CcODutqq70j/SLuZd11EiP0jzKp1VtUdB/4rSs8WW9jm87IrwsI3vr',
        '9h1uayM6TbGNwfeCDfvLhubv8Xsqvr6h+gqyY99UsR+pFYZV+veRBi1G7UuEdI9G8oBYxdNq6krU2z/6+rFhlKrbveafcak2G8mS',
        'mKLrFIKlnX3lcFMcy6Vn3Istm3tdiL7lIvZxhWqQG4HAg3SrDreXGu+X61Bc5VTUobdQNpmhroSGFC5I7bWslS4s6zaRcRpDRZFJ',
        '738AWtlUfw==',
    ],
    'tools/gm_risk/risk2.py': [
        'eNqVV21vm0gQ/s6vmONkBSRMavfudHKVk3o5J7Xa2pLT9j5UESKw4K15u12IG13vv9/MLLbBIVFrRRGww7w888wLtm2n+filP/Ff',
        'jJXU2+kMriYQFjFcvYSdrDdlU0O9ERCVuoZIyEwWKThpfn755vXyen7j57EHiVR4KopaPYBNauBeKC3LAvrKbc9SIpW6FkrEMH0x',
        '/W08mY6nE7bEZpRI8EycaTSolIhqVKI9iMtInyuhRaiizflOhNtCaB1EGxFtz/m/Pl/Pr+br+TxYL27eToPlKricL94tltfooetb',
        '1qIWOUxmwMdwgZ75UVkkMvXvQyXDonaOT15PgsXy8uP7P+fLDx4UYS4u7NNI4L7MgiQrS4XKYiEq9Lh6gDKx6rLMtJ/mAUn6/O/T',
        '6l1w9W61WnuQqhI93wmZbmp98ioMvHq9Xt3cBH/PF9dvPty46E3JuQj2udiKB98Eh7nDvHhGyXmr5JyVoHbK6clJU/CBEqgU0xfL',
        'WsSvWoDwUGNGVNmkG2h1YFbKXQE7FVYV5tdy+LksdB1mmYgd9xXnED3SrFWJMIZElXnLIMLW9YlgzgE8F8KoPloiQaM/pgyhmC90',
        'LfOwFhSBlYS5zB6CqtSSqQHiK76fYRQaEkwFZ+lFm6VXcDUFib7caeSmB7rs6Fca8hCZinhq5JoAh87E1yhrmLlIvlLF/HphYXzj',
        'qzDTAsNBNjCYZ8k02JyRwLIsBMaOFSM1W6iyUBZYD6ksGI5+0pGMy7LeUPI2SHYEJq+aWqAhKJr8TqgZKkFNeRk3mYCywPBikaAu',
        '3QGSfTDUB4kIsgSDAg7GFId1SO5QDpD+tm1bMq9KVTPX9tdfdFlYlklRl3rQnvM1Qrt+a1mf5uubxWqJlD2pBQ9VxgImhLttLV+/',
        'nz+Wsa3L1V/zoKOjFV9/XC6xSIPL1cflB3w+eQmH389tS5FcukhvRXhEm7BIBWUPjYYJ9hIEDntDk2GKW7Zh4PyqZVmICwQGMsed',
        'WaSXhdIcDoAYPDVcXvG5EnWjCrw7tAa8HOgJFGqnD1wQsj7VM10467fHsnc9CwZ/PWI8VtAvfhfD2bevQ0htiOY22IR640RJesGc',
        '/NFw8UWjwViRqDZJ9wwHQfzHBweTRL7gyLtTu8i58R+QYbun1lap8i4TuQZH5FX9gCG0uo2tTh2bdGOZSioKWbszpr0sIqqOosY2',
        'xC2mKQwVcADROaXEwDzQIrvtWvzThBnyHRwqoXDffF14vlU/9ZrB8FGr9kzHPdZrFWqN8bCkgU43FWVExD6V5/ekKkLYns0NSyFS',
        'KHfCWT6haX4Bn2+NGKrwU1E7NkFnu/DTBRClZweuorhPvbKIjQyMFFmkaTFSNozA6Snw+HXX3Wu3u1mw0S2IhnWHj/JFZioa+EUN',
        'DnbxvEEW3Ym2lbu2exLBIbsmjG7tDZs80iGWSULT4HEXPJndrVGRDZslKv+A2XZUaIK1vPuCqw7luW8RqdbZD7ib77enxxD02HqA',
        'ocfJYZ/6NDdwPIlGT98AIqdeGFR+2Itn0Onp+g6EuFdcgEbvIhe+8QVWiDmknWFLzNRciA4Lj+Ffw2gPOhnGm35w/7nHSA4AbBl4',
        '1L+/QwOOwyYiPjLX5EDn9VMwqAJGuk/N4fWUqnB7EovznNd9p/fOPO1K1xiEGe0TD7Aps1iTh047IWFXNlkMuVCp8LhBIMxuxzkc',
        'xkcbyIiTDui0+cD9S1Q19rR6kVc4LrDYRTxXCkPD/Ith6gy1VPqSaDTPjxk6Sp4ItzvuUEE7x+7DTOK6JALKuaYpRhtN1uSFPk4y',
        'tnGQbBuzg6ssottUGu7bzS8sRHZ4GxfBpt3ZyDs47OJVlUn0jVc7nChsGHCNVjX2PzbJX0S9bXZ2Mo9oPtaCsgdJk2Wc/v0URZM0',
        'D4wb4Mj22+cMV9S9CD/75cw9zB4zGzA1J1H2AWHRdGfG92DJ79sSCrWzgicUTUMqvXTHZcDl2AP5+YZAeoYiPok0l1rTCBnhR6P4',
        'WqsQr5iGTo/gbbV3ncCqb91zP89+vfW6MuTzuOcyy7hPECoWOlLyTgwsRCtEolKyqENchnA3KsTMLC5Ae5dnmpVDrY4/znDVuVwt',
        'rxbXLKqPyfq+RcDk6ekstZ7bo/H0d80eUE1/6+xKfNsbzvyknxtTXkeEo8+mfd56/bUUFwT7QaDw8ABl1+2itI/LMn2f+HGTV1iW',
        'n/vrxK37xIoxpMc+pY4zivekMe0KP0dmB65koqCco7v4538pZdGnj40gjPxJwsJb3C1d03zxiiykO5+qSzvs4j3RHdW7blsVB/9c',
        '638UhoT+',
    ],
    'tools/gm_risk/run.py': [
        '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',
        'xWNvHokyJ47X/i9m4EcM',
    ],
}
# ==== END PAYLOAD ====

if __name__ == "__main__":
    sys.exit(main())
