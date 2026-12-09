"""eq_score (runs on WRDS Cloud): history scorecard v1 (plan v0.5 section 7, build step 5b; V04_REGISTRATION.md
addenda A10 items 2-7 and 13, A14). Seal-exempt job 10 `history_scorecard` (tools/equity/seal_exempt.json, SEAL_LOG.md;
TRIAL_LOG.md T002, T003, T004 written before the first run).

run_pod(load, save, out, pod="T002")   one pod per job step (each block under the runner's 60,000-character limit):
                                       T002 reference book v1 (pass set = top tenth by book score, A8 2b),
                                       T003 kantesaria_v2 paper screen (rc_pass_kantesaria_v2, decisive pass flag),
                                       T004 nygren_v1 paper screen (rc_pass_nygren_v1, decisive pass flag).
                                       Prints W (first flags, outcomes, matched placebo, early split, W2, business
                                       winners, time to recognition, check C), R (R1, R3), C (C1 broad form, C2
                                       investor form and the concentration curve). Stores hs_res_<pod> (the decision
                                       numbers), hs_flags_<pod> and hs_series_<pod> on WRDS.
summary(load, save, out)               reads hs_res_T002..T004: Holm across the pods of each batch (T002 alone; T003 +
                                       T004), the labels each pod earns and its class (screens capped at Incubator).

Reads only stored data sets (no pull): eq_ref's ref_* (CRSP months 2007-01 .. 2025-12, daily dollar volume, links,
Compustat quarterly, GICS history, I/B/E/S FY1, CRSP names, FF factors, ref_series = T001's book), eq_recall's rc_pass_*
(pass panels), rc_funda, rc_fqx, rc_fqx2, rc_ibes2, rc_ibes2u, rc_t10 (ranking and sell measures of the two recipes) and
eq_conv_panel (source investor holdings for check C). SEAL: every input is cut at 2025-12-31 right after it is loaded;
a 36-month outcome counts only if its months end by 2025-12 (flags to 2022-12), 12 months to 2024-12, 60 to 2020-12.
Prints counts, shares, rates, p-values and intervals only: no company, ticker, permno, gvkey, CUSIP or row.

Seal-exempt modules may import no lib module: the eq_ref 1.1.0 engine parts (universe, GICS history, quarterly
accounts, book score) and the eq_recall 1.2.1 measure parts used for the recipes' ranking and sell rules are copied
here, with the changes noted at each copy.

recent(load, out, pod="T003")          A15 (user request 2026-12-02; descriptive, no verdict, no class change): the
                                       last five years as a fresh start. Formation at the 2020-12 close, months
                                       2021-01 .. 2025-12: broad form and investor form (same rules and costs as C1 /
                                       C2) by calendar year against the sector-matched universe, the reference book,
                                       the value-weighted and equal-weight eligible universe and the FF market; 1,000
                                       random portfolios / draws; first flags 2020-12 .. 2022-12 (36 months) and
                                       .. 2024-12 (12 months) against the matched placebo. Stores nothing.

audit(load, out, pod="T003")           A16 (user request 2026-12-08: correct the weaknesses of the five-year reading;
                                       descriptive, no verdict, no class change): the whole 2010-2025 record by
                                       calendar year (broad form = the stored T003 / T004 run, investor form = the C2
                                       ranked run, sector-matched universe, reference book, eligible universe, FF
                                       market); every rolling 60-month window against the market, the sector-matched
                                       universe and the reference book, with the place of 2021-2025 among them; the
                                       return left after the six Fama-French factors (NW t); the years before the
                                       window the roster rule judged investors on (A12 b: 2021-25) against that window;
                                       months after the thesis date. One JSON line per pod for the site. Stores nothing.

1.0.0 (2026-11-28): first version (A14).
1.1.0 (2026-12-02): recent() added (A15); run_pod and summary unchanged.
1.2.0 (2026-12-08): audit() added (A16); run_pod, summary and recent unchanged.
"""
import json
import math
import time

import numpy as np
import pandas as pd

# >>> FROZEN INPUT
CFG = json.loads("{\"y0\": 2007, \"y1\": 2025, \"form0\": 200901, \"form1\": 202511, \"ret0\": 201001, \"ret1\": 202512, \"top_n\": 1500, \"min_price\": 5.0, \"min_dv\": 2000000.0, \"top_frac\": 0.1, \"keep_frac\": 0.2, \"hold\": 12, \"cost_big\": 0.001, \"cost_small\": 0.0025, \"big_n\": 500, \"basket_cost\": 0.001, \"max_missing\": 3, \"stale_days\": 270, \"q_lag_days\": 45, \"ibes_tol_days\": 35, \"cap\": 0.025}")
PODS = json.loads("{\"T002\": {\"name\": \"reference book v1 (pass set = top tenth by book score, A8 2b)\", \"kind\": \"book\", \"set\": \"house\", \"step\": 1, \"flag0\": 201001, \"src\": [], \"batch\": \"T002\", \"labels\": [\"the bar every pod is shown against; plumbing test of the scorecard; no verdict (A10 item 13)\"], \"thesis\": null, \"curve_cap\": \"2.5/N\", \"filler\": \"ew\", \"trim\": \"spread\"}, \"T003\": {\"name\": \"kantesaria_v2 paper screen\", \"kind\": \"screen\", \"recipe\": \"kantesaria_v2\", \"set\": \"house\", \"step\": 3, \"flag0\": 201012, \"src\": [14460], \"batch\": \"screens\", \"labels\": [\"Incubator paper screen: recall passed after revision, not independent (kantesaria_v2)\", \"held-out failed\", \"no class above Incubator on history (plan v0.5 section 7)\"], \"thesis\": 202112, \"thesis_txt\": \"2021-10-22 (K065, cited by decisive B2 and B3)\", \"N\": 10, \"entry\": 0.1, \"cap\": 0.32, \"cap_src\": \"eq_prof_v1: 90th percentile of the largest 13F weight (32%); the recipe states no maximum\", \"filler\": \"vw\", \"trim\": \"spread\", \"max_new\": 3, \"size_src\": \"recipe SIZE Z1 N = 10, Z2 1/N at entry, no rebalancing, Z3 empty slots in the value-weighted eligible universe\"}, \"T004\": {\"name\": \"nygren_v1 paper screen\", \"kind\": \"screen\", \"recipe\": \"nygren_v1\", \"set\": \"all\", \"step\": 3, \"flag0\": 201012, \"src\": [43485], \"batch\": \"screens\", \"labels\": [\"Incubator paper screen: thin, 13F firm-wide (nygren_v1)\", \"house exclusions do not apply (recipe section 3)\", \"no class above Incubator on history (plan v0.5 section 7)\"], \"thesis\": 202506, \"thesis_txt\": \"2025-06-21 (NYG1, the only document cited by decisive B1 and B2)\", \"N\": 50, \"entry\": 0.02, \"cap\": 0.04, \"cap_src\": \"recipe S3: trim above 4% (2 x the 2% entry weight)\", \"filler\": \"cash\", \"trim\": \"cash\", \"max_new\": null, \"size_src\": \"recipe SIZE Z1 N = 50, Z2 2% at entry, empty slots in cash; S3 trim to 4%, proceeds to cash\"}}")
# <<< FROZEN INPUT

VERSION = "eq_score-1.2.0"
COM = ("securitytype = 'EQTY' and securitysubtype = 'COM' and sharetype = 'NS' and primaryexch in ('N','A','Q')")
MEASURES = ["ey", "bp", "mom", "roe", "acc", "pio", "rev"]
GROUPS = {"value": ["ey", "bp"], "momentum": ["mom"], "quality": ["roe", "acc", "pio"], "expectations": ["rev"]}
HIGH_GOOD = {"ey": 1, "bp": 1, "mom": 1, "roe": 1, "acc": -1, "pio": 1, "rev": 1}

# registered constants (A14)
SEAL_YM, SEAL_DATE = 202512, pd.Timestamp("2025-12-31")
Q0, Q1 = 200912, 202509            # quarter-ends of the stored pass panels (eq_recall T0, T1)
H_DEC, H_REP = 36, (12, 60)
LIMIT = {12: 202412, 36: 202212, 60: 202012}   # last flag month whose H months end by 2025-12
NPLACEBO, NRAND, NDRAW, NBOOT, BLOCK = 5000, 1000, 1000, 10000, 6
SEED = 20261128
HOLM = 0.025
MIN_FLAGS, MIN_ERA = 100, 30
ERAS_W = [(201001, 201412, "2010-14"), (201501, 201912, "2015-19"), (202001, 202212, "2020-22")]
ERAS_C = [(201001, 201412, "2010-14"), (201501, 201912, "2015-19"), (202001, 202512, "2020-25")]
CURVE_N = [5, 10, 20, 40]
HELD_W = 0.01                      # check C: a source investor's holding of at least 1% of its 13F portfolio
ANN_LAG_DAYS, ANN_STALE_DAYS, T10_TOL_DAYS = 90, 550, 40   # eq_recall's rules for the recipe measures
BITS = {"win": 1, "lose": 2, "bigwin": 4, "biglose": 8, "perm": 16, "double": 32}
FUNDA_COLS = ["revt", "epsfx", "epspx", "ajex", "oiadp", "stkco"]
FQX_COLS = ["capxy", "stkcoq", "stkcoy"]
FQX2_COLS = ["dvpsxq"]
C2_WARN = ("C2 describes what holding few names of this list did; it is not extra evidence of skill. Holding fewer "
           "names widens the range of results and raises the expected result only if the choice inside the list is "
           "better than chance; that choice is the investor's judgement, which only the live analyst record can test.")


# ------------------------------------------------------------------------------------------------------- helpers
def ym_add(ym, k):
    i = (ym // 100) * 12 + (ym % 100 - 1) + k
    return (i // 12) * 100 + i % 12 + 1


def ym_end(ym):
    return pd.Timestamp(year=ym // 100, month=ym % 100, day=1) + pd.offsets.MonthEnd(0)


def months(a, b):
    r, x = [], a
    while x <= b:
        r.append(x)
        x = ym_add(x, 1)
    return r


def quarter_ends(a, b):
    return [x for x in months(a, b) if x % 100 in (3, 6, 9, 12)]


def nw_se(x, lags=6):
    """Newey-West standard error of the mean (Bartlett, 6 lags, as eq_ref's nw_t)"""
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    if n < 12:
        return float("nan")
    e = x - x.mean()
    v = (e @ e) / n
    for k in range(1, lags + 1):
        v += 2 * (1 - k / (lags + 1)) * (e[k:] @ e[:-k]) / n
    return float(math.sqrt(v / n)) if v > 0 else float("nan")


def keynorm(s):
    """copied from eq_ref 1.1.0 (unchanged)"""
    n = pd.to_numeric(s, errors="coerce")
    if len(s) and n.notna().mean() > 0.99:
        return n.map(lambda v: "%d" % v if pd.notna(v) else None)
    return s.astype(object).where(s.notna(), None).map(lambda v: None if v is None else str(v))


def to_bool(s):
    return s.astype(str).str.lower().isin(["true", "1", "1.0"])


def cusip8(s):
    """copied from eq_recall 1.2.1"""
    return s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(8)


def path_stats(r):
    """annual return, worst fall and worst month of a monthly return path; end wealth"""
    r = np.asarray(r, float)
    w = np.cumprod(1 + r)
    dd = float((w / np.maximum.accumulate(w) - 1).min()) if len(w) else float("nan")
    return dict(ann=float(w[-1] ** (12.0 / len(r)) - 1) if len(r) else float("nan"), fall=dd,
                worst=float(r.min()) if len(r) else float("nan"), end=float(w[-1]) if len(r) else float("nan"))


def pct(x, d=1):
    return ("%." + str(d) + "f%%") % (100 * x) if x is not None and np.isfinite(x) else "-"


def num(x, d=3):
    return ("%." + str(d) + "f") % x if x is not None and np.isfinite(x) else "-"


# ----------------------------------------------------------------------------------------------- inputs and seal
def _cut_date(df, col):
    d = pd.to_datetime(df[col], errors="coerce")
    keep = ~(d > SEAL_DATE)
    return df[keep.values].copy(), int((~keep).sum())


def _cut_ym(df, col):
    v = pd.to_numeric(df[col], errors="coerce")
    keep = ~(v > SEAL_YM)
    return df[keep.values].copy(), int((~keep).sum())


def load_inputs(load, pod, out):
    """loads the stored data sets the pod needs and cuts every one at 2025-12-31 (SEAL) before anything else reads it"""
    need = ["ref_msf", "ref_link", "ref_fq", "ref_gics", "ref_ibes", "ref_names", "ref_ff", "ref_series",
            "eq_conv_panel"] + ["ref_dv_%d" % y for y in range(CFG["y0"] + 1, CFG["y1"] + 1)]
    if PODS[pod]["kind"] == "screen":
        need += ["rc_pass_" + PODS[pod]["recipe"], "rc_funda", "rc_fqx", "rc_fqx2", "rc_t10", "rc_ibes2", "rc_ibes2u"]
    D, miss = {}, []
    for n in need:
        try:
            D[n] = load(n)
        except Exception:  # noqa: BLE001
            miss.append(n)
    if miss:
        return None, miss
    dropped = 0
    for n in list(D):
        df = D[n]
        for col, kind in (("yyyymm", "ym"), ("ym", "ym"), ("datadate", "d"), ("statpers", "d"), ("date", "d"),
                          ("rdate", "d")):
            if col in df.columns:
                df, k = (_cut_ym if kind == "ym" else _cut_date)(df, col)
                dropped += k
        D[n] = df
    out("seal: every input cut at 2025-12-31 on load (%d rows dated later dropped unread)" % dropped)
    msf = D["ref_msf"]
    dv = pd.concat([D.pop("ref_dv_%d" % y) for y in range(CFG["y0"] + 1, CFG["y1"] + 1)], ignore_index=True)
    B = {"msf": msf, "dv": dv, "link": D["ref_link"], "fq": D["ref_fq"], "gics": D["ref_gics"], "ibes": D["ref_ibes"],
         "names": D["ref_names"], "ff": D["ref_ff"], "series": D["ref_series"], "conv": D["eq_conv_panel"]}
    if PODS[pod]["kind"] == "screen":
        B["pass"] = D["rc_pass_" + PODS[pod]["recipe"]]
        B["t10"], B["ibes2"], B["ibes2u"] = D["rc_t10"], D["rc_ibes2"], D["rc_ibes2u"]
        fq, fx, fx2 = B["fq"].copy(), D["rc_fqx"].copy(), D["rc_fqx2"].copy()
        for f_ in (fq, fx, fx2):                         # as eq_recall 1.2.1 load_inputs (left joins, no row added)
            f_["gvkey"] = keynorm(f_.gvkey)
            f_["datadate"] = pd.to_datetime(f_.datadate)
            for c in ("fyearq", "fqtr"):
                f_[c] = pd.to_numeric(f_[c], errors="coerce")
        k = ["gvkey", "datadate", "fyearq", "fqtr"]
        fx = fx.sort_values(["gvkey", "datadate"]).drop_duplicates(k, keep="last")
        fx2 = fx2.sort_values(["gvkey", "datadate"]).drop_duplicates(k, keep="last")
        fq = fq.merge(fx[k + [c for c in FQX_COLS if c in fx.columns]], on=k, how="left")
        B["fq"] = fq.merge(fx2[k + [c for c in FQX2_COLS if c in fx2.columns]], on=k, how="left")
        B["funda"] = D["rc_funda"]
    return B, []


# ---------------------------------------------------------------------------------------------- accounts (Compustat)
def quarterly_table(fq):
    """copied from eq_ref 1.1.0 quarterly_table (unchanged)"""
    f = fq.copy()
    f["gvkey"] = keynorm(f.gvkey)
    f["datadate"] = pd.to_datetime(f.datadate)
    f["rdq"] = pd.to_datetime(f.rdq)
    for c in ("fyearq", "fqtr"):
        f[c] = pd.to_numeric(f[c], errors="coerce")
    f = f.dropna(subset=["fyearq", "fqtr"]).sort_values(["gvkey", "datadate"])
    f = f.drop_duplicates(["gvkey", "fyearq", "fqtr"], keep="last")
    f["qi"] = (f.fyearq * 4 + f.fqtr).astype(int)
    if "oancfy" not in f.columns:
        f["oancfy"] = np.nan
    num_ = ["saleq", "cogsq", "oiadpq", "niq", "oancfy", "atq", "ceqq", "cheq", "dlcq", "dlttq", "pstkq", "mibq",
            "actq", "lctq", "cshoq", "ajexq"]
    for c in num_:
        f[c] = pd.to_numeric(f[c], errors="coerce")
    g = f.groupby("gvkey", sort=False)
    prev_ytd = g.oancfy.shift(1)
    prev_same_year = (g.fyearq.shift(1) == f.fyearq) & (g.qi.shift(1) == f.qi - 1)
    if "cfoq" in f.columns:
        f["cfoq"] = pd.to_numeric(f.cfoq, errors="coerce")
    else:
        f["cfoq"] = np.where(f.fqtr == 1, f.oancfy, np.where(prev_same_year, f.oancfy - prev_ytd, np.nan))
    f["gpq"] = f.saleq - f.cogsq
    g = f.groupby("gvkey", sort=False)

    def lag(col, k):
        v = g[col].shift(k)
        ok = g.qi.shift(k) == f.qi - k
        return v.where(ok)

    for c in ("saleq", "gpq", "oiadpq", "niq", "cfoq"):
        s = f[c].copy()
        for k in (1, 2, 3):
            s = s + lag(c, k)
        f[c[:-1] + "_ttm"] = s
    for c in ("sale_ttm", "gp_ttm", "ni_ttm", "cfo_ttm"):
        f[c + "_l4"] = lag(c, 4)
    for c in ("atq", "ceqq", "dlttq", "actq", "lctq"):
        f[c + "_l4"] = lag(c, 4)
    f["atq_l8"] = lag("atq", 8)
    f["shares_adj"] = f.cshoq * f.ajexq
    f["shares_adj_l4"] = lag("shares_adj", 4)
    f["avail"] = (f.rdq + pd.Timedelta(days=1)).where(f.rdq.notna(), f.datadate + pd.Timedelta(days=CFG["q_lag_days"]))
    return f


def account_measures(q):
    """copied from eq_ref 1.1.0 account_measures (book measures only; the say-do extras are left out)"""
    m = pd.DataFrame(index=q.index)
    avg_ceq = (q.ceqq + q.ceqq_l4) / 2
    avg_at = (q.atq + q.atq_l4) / 2
    m["roe"] = (q.ni_ttm / avg_ceq).where(avg_ceq > 0)
    m["acc"] = ((q.ni_ttm - q.cfo_ttm) / avg_at).where(avg_at > 0)
    roa = (q.ni_ttm / q.atq_l4).where(q.atq_l4 > 0)
    roa_l4 = (q.ni_ttm_l4 / q.atq_l8).where(q.atq_l8 > 0)
    cfo_a = (q.cfo_ttm / q.atq_l4).where(q.atq_l4 > 0)
    avg_at_l4 = (q.atq_l4 + q.atq_l8) / 2
    lev = (q.dlttq / avg_at).where(avg_at > 0)
    lev_l4 = (q.dlttq_l4 / avg_at_l4).where(avg_at_l4 > 0)
    cr = (q.actq / q.lctq).where(q.lctq > 0)
    cr_l4 = (q.actq_l4 / q.lctq_l4).where(q.lctq_l4 > 0)
    gm = (q.gp_ttm / q.sale_ttm).where(q.sale_ttm > 0)
    gm_l4 = (q.gp_ttm_l4 / q.sale_ttm_l4).where(q.sale_ttm_l4 > 0)
    tu = (q.sale_ttm / q.atq_l4).where(q.atq_l4 > 0)
    tu_l4 = (q.sale_ttm_l4 / q.atq_l8).where(q.atq_l8 > 0)

    def sig(cond, *inputs):
        ok = pd.concat(inputs, axis=1).notna().all(axis=1)
        return cond.astype(float).where(ok)

    parts = [sig(roa > 0, roa), sig(q.cfo_ttm > 0, q.cfo_ttm), sig(roa > roa_l4, roa, roa_l4),
             sig(cfo_a > roa, cfo_a, roa), sig(lev < lev_l4, lev, lev_l4), sig(cr > cr_l4, cr, cr_l4),
             sig(q.shares_adj <= q.shares_adj_l4, q.shares_adj, q.shares_adj_l4), sig(gm > gm_l4, gm, gm_l4),
             sig(tu > tu_l4, tu, tu_l4)]
    P = pd.concat(parts, axis=1)
    nok = P.notna().sum(axis=1)
    m["pio"] = (P.sum(axis=1) / nok * 9).where(nok >= 7)
    m["ebit_ttm"] = q.oiadp_ttm
    m["ceq"] = q.ceqq
    m["netdebt"] = q.dlcq.fillna(0) + q.dlttq.fillna(0) + q.pstkq.fillna(0) + q.mibq.fillna(0) - q.cheq.fillna(0)
    m["netdebt_ok"] = q[["dlcq", "dlttq", "cheq"]].notna().any(axis=1)
    m["atq0"] = q.atq                      # eq_score: total assets of the quarter (business outcome scale)
    return m


def score_quarter_measures(f):
    """copied from eq_recall 1.2.1 recall_quarter_measures / recall_quarter_measures2 (only the inputs of the two
    recipes' ranking and sell rules): capex TTM (capxy year to date, differenced inside the fiscal year), share-based
    pay TTM (stkcoq; else stkcoy differenced), dividends per share of the last 4 quarters on the latest quarter's share
    basis (NYG V10)"""
    for c in FQX_COLS + FQX2_COLS:
        f[c] = pd.to_numeric(f[c], errors="coerce") if c in f.columns else np.nan

    def lag(col, k):
        g = f.groupby("gvkey", sort=False)
        return g[col].shift(k).where(g.qi.shift(k) == f.qi - k)

    prev_same_year = (lag("fyearq", 1) == f.fyearq)

    def ytd_to_q(col):
        return pd.Series(np.where(f.fqtr == 1, f[col], np.where(prev_same_year, f[col] - lag(col, 1), np.nan)),
                         index=f.index)
    f["rq_capq"] = ytd_to_q("capxy")
    sbc_y = ytd_to_q("stkcoy")
    f["rq_sbcq"] = f.stkcoq.where(f.stkcoq.notna(), sbc_y)

    def ttm(col):
        s = f[col].copy()
        for k in (1, 2, 3):
            s = s + lag(col, k)
        return s
    g = f.groupby("gvkey", sort=False)

    def lagk(s, k):
        return s.groupby(f.gvkey, sort=False).shift(k).where(g.qi.shift(k) == f.qi - k)
    m = pd.DataFrame(index=f.index)
    m["rq_sale_ttm"] = f.sale_ttm
    m["rq_cfo_ttm"] = f.cfo_ttm
    m["rq_capx_ttm"] = ttm("rq_capq")
    m["rq_sbc_ttm"] = ttm("rq_sbcq")
    dpsa = f.dvpsxq.fillna(0) / f.ajexq.where(f.ajexq > 0)
    m["rq_dps4q"] = f.ajexq * sum(lagk(dpsa, k) for k in range(4))
    return m


def annual_subset(fa):
    """copied from eq_recall 1.2.1 annual_table (only G01, G02, the 5-year margin change G06_5 and annual share pay):
    one row per gvkey-fiscal year; lags need consecutive fiscal years; known 90 days after datadate"""
    a = fa.copy()
    a["gvkey"] = keynorm(a.gvkey)
    a["datadate"] = pd.to_datetime(a.datadate).astype("datetime64[ns]")
    a["fyear"] = pd.to_numeric(a.fyear, errors="coerce")
    for c in FUNDA_COLS:
        a[c] = pd.to_numeric(a[c], errors="coerce") if c in a.columns else np.nan
    a = a.dropna(subset=["gvkey", "fyear", "datadate"]).sort_values(["gvkey", "fyear", "datadate"])
    a = a.drop_duplicates(["gvkey", "fyear"], keep="last").reset_index(drop=True)

    def lag(col, k):
        v = a[col] if isinstance(col, str) else col
        ok = (a.gvkey.shift(k) == a.gvkey) & (a.fyear.shift(k) == a.fyear - k)
        return v.shift(k).where(ok)

    def cagr(cur, base, years):
        ratio = (cur / base).where(base > 0)
        g = np.sign(ratio) * np.abs(ratio) ** (1.0 / years) - 1
        return g.where(ratio > 0, -1.0).where(ratio.notna())

    m = pd.DataFrame({"gvkey": a.gvkey, "datadate": a.datadate, "fyear": a.fyear})
    m["avail"] = a.datadate + pd.Timedelta(days=ANN_LAG_DAYS)
    m["g01"] = cagr(a.revt, lag("revt", 5), 5)
    eps = a.epsfx.where(a.epsfx.notna(), a.epspx)
    eps_adj = (eps / a.ajex).where(a.ajex > 0)
    m["g02"] = cagr(eps_adj, lag(eps_adj, 5), 5)
    opm = (a.oiadp / a.revt).where(a.revt > 0)
    m["g06_5"] = opm - lag(opm, 5)
    m["sbc_ann"] = a.stkco
    return m


# --------------------------------------------------------------------------------------------------------- panel
def price_direction(msf, out):
    """copied from eq_recall 1.2.1 (direction only is printed)"""
    a = msf[(msf.permno == 14593) & msf.yyyymm.isin([202007, 202009])].set_index("yyyymm").cfpr
    s = 1.0
    if len(a) == 2 and a.loc[202007] > 0:
        s = 1.0 if a.loc[202009] / a.loc[202007] > 1 else -1.0
        out("CRSP price factor direction check: %+d" % s)
    else:
        out("price factor check not available; direction +1 assumed")
    return s


def build_panel(D, out, extra=False):
    """copied from eq_ref 1.1.0 build_panel. Changes: (1) the next-month return is not computed here (forward returns
    come from the return matrix, class Rets); (2) as-of keys cast to datetime64[ns] (as eq_recall); (3) the quarterly
    frame keeps total assets (business outcome) and, with extra=True, the recipe inputs of score_quarter_measures;
    (4) quarters known after 2025-12-31 are dropped (SEAL); (5) the price-factor direction is passed in (eq_recall)."""
    msf = D["msf"].copy()
    msf["mcap"] = msf.prc * msf.shrout * 1000.0
    msf = msf[msf.usincflg.astype(str).str.upper() == "Y"]
    msf = msf.sort_values(["permno", "yyyymm"]).drop_duplicates(["permno", "yyyymm"], keep="last")
    msf["mi"] = (msf.yyyymm // 100) * 12 + msf.yyyymm % 100 - 1
    co = msf.groupby(["permco", "yyyymm"]).mcap.sum().rename("mcap_co")
    msf = msf.join(co, on=["permco", "yyyymm"])
    g = msf.groupby("permno", sort=False)
    cnt = pd.Series(0.0, index=msf.index)
    acc = pd.Series(0.0, index=msf.index)
    for k in range(1, 12):
        v = g.ret.shift(k)
        ok = (g.mi.shift(k) == msf.mi - k) & v.notna()
        acc = acc + np.log1p(v.clip(lower=-0.9999)).where(ok, 0.0)
        cnt = cnt + ok.astype(float)
    msf["mom"] = np.expm1(acc).where(cnt >= 9)
    dv = D["dv"].copy()
    dv = dv.sort_values(["permno", "yyyymm"])
    dv["mi"] = (dv.yyyymm // 100) * 12 + dv.yyyymm % 100 - 1
    gd = dv.groupby("permno", sort=False)
    a = [dv.mdv] + [gd.mdv.shift(k).where(gd.mi.shift(k) == dv.mi - k) for k in (1, 2)]
    dv["mdv3"] = pd.concat(a, axis=1).median(axis=1, skipna=True)
    msf = msf.merge(dv[["permno", "yyyymm", "mdv3"]], on=["permno", "yyyymm"], how="left")
    msf["size_rank"] = msf.groupby("yyyymm").mcap.rank(ascending=False, method="first")
    u = msf[(msf.size_rank <= CFG["top_n"]) & (msf.yyyymm >= ym_add(CFG["form0"], -3)) & (msf.yyyymm <= CFG["form1"])].copy()
    u["in_univ"] = (u.prc >= CFG["min_price"]) & (u.mdv3 >= CFG["min_dv"])
    u["t_end"] = [ym_end(x) for x in u.yyyymm]
    lk = D["link"].copy()
    lk["gvkey"] = keynorm(lk.gvkey)
    lk["linkdt"] = pd.to_datetime(lk.linkdt)
    lk["linkenddt"] = pd.to_datetime(lk.linkenddt).fillna(pd.Timestamp("2099-12-31"))
    lk["pri"] = (lk.linkprim == "P").astype(int)
    x = u[["permno", "yyyymm", "t_end"]].merge(lk, on="permno", how="inner")
    x = x[(x.linkdt <= x.t_end) & (x.t_end <= x.linkenddt)].sort_values(["permno", "yyyymm", "pri"])
    x = x.drop_duplicates(["permno", "yyyymm"], keep="last")[["permno", "yyyymm", "gvkey"]]
    u = u.merge(x, on=["permno", "yyyymm"], how="left")
    gi = D["gics"].copy()
    gi["gvkey"] = keynorm(gi.gvkey)
    src = str(gi.src.iloc[0]) if len(gi) else "none"
    if src == "co_hgic":
        gi["indfrom"] = pd.to_datetime(gi.indfrom)
        gi["indthru"] = pd.to_datetime(gi.indthru).fillna(pd.Timestamp("2099-12-31"))
        y = u[["permno", "yyyymm", "t_end", "gvkey"]].dropna(subset=["gvkey"]).merge(gi, on="gvkey", how="inner")
        y = y[(y.indfrom <= y.t_end) & (y.t_end <= y.indthru)].drop_duplicates(["permno", "yyyymm"], keep="last")
    else:
        y = u[["permno", "yyyymm", "gvkey"]].dropna(subset=["gvkey"]).merge(gi.drop_duplicates("gvkey"), on="gvkey", how="inner")
    u = u.merge(y[["permno", "yyyymm", "gsector", "ggroup", "gind", "gsubind"]], on=["permno", "yyyymm"], how="left")
    for c in ("gsector", "ggroup", "gind", "gsubind"):
        u[c] = u[c].astype(str).str.replace(r"\.0$", "", regex=True).replace({"nan": np.nan, "None": np.nan})
    excl = (u.ggroup.isin(["4010", "4030", "4040"]) | (u.gsector == "60") | (u.gsubind == "35201010"))
    u["excluded"] = excl
    q = quarterly_table(D["fq"])
    parts = [q[["gvkey", "datadate", "avail"]], account_measures(q)]
    if extra:
        parts.append(score_quarter_measures(q))
    q = pd.concat(parts, axis=1).dropna(subset=["avail"])
    q = q[q.avail <= SEAL_DATE].sort_values("avail")
    left = u[["permno", "yyyymm", "t_end", "gvkey"]].dropna(subset=["gvkey"]).sort_values("t_end")
    left = left.rename(columns={"t_end": "avail_key"})
    q = q.rename(columns={"avail": "avail_key"})
    left["gvkey"] = left.gvkey.astype(str)
    q["gvkey"] = q.gvkey.astype(str)
    left["avail_key"] = left.avail_key.astype("datetime64[ns]")
    q["avail_key"] = q.avail_key.astype("datetime64[ns]")
    q["datadate"] = q.datadate.astype("datetime64[ns]")
    j = pd.merge_asof(left, q, on="avail_key", by="gvkey", direction="backward")
    j = j[(j.avail_key - j.datadate).dt.days <= CFG["stale_days"]]
    u = u.merge(j.drop(columns=["avail_key", "gvkey"]), on=["permno", "yyyymm"], how="left")
    ev = u.mcap_co + u.netdebt * 1e6
    u["ey"] = (u.ebit_ttm * 1e6 / ev).where((ev > 0) & u.netdebt_ok.fillna(False).astype(bool))
    u["bp"] = (u.ceq * 1e6 / u.mcap_co).where(u.mcap_co > 0)
    s = price_direction(D["msf"], out)
    u["rev"] = ibes_revision(D, u, msf, s)
    u["t_end"] = u.t_end.astype("datetime64[ns]")
    out("GICS source: %s; universe months %d..%d" % (src, int(u.yyyymm.min()), int(u.yyyymm.max())))
    return u, msf, s, src, q


def ibes_revision(D, u, msf, s):
    """copied from eq_recall 1.2.1 (= eq_ref 1.1.0 with the factor direction passed in; last factor from all months)"""
    ib = D["ibes"].copy()
    if "curcode" in ib:
        ib = ib[ib.curcode.astype(str).str.upper().isin(["USD", "NONE", "NAN"])]
    ib["statpers"] = pd.to_datetime(ib.statpers)
    nm = D["names"].copy()
    nm["namedt"], nm["nend"] = pd.to_datetime(nm.namedt), pd.to_datetime(nm.nend)
    x = ib.merge(nm, on="cusip", how="inner")
    x = x[(x.statpers >= x.namedt) & (x.statpers <= x.nend)].sort_values(["permno", "statpers"])
    x = x.drop_duplicates(["permno", "statpers"], keep="last")[["permno", "statpers", "meanest"]]
    x = x.sort_values("statpers")
    x["statpers"] = x.statpers.astype("datetime64[ns]")

    def at(ends):
        k = pd.DataFrame({"permno": u.permno.values, "key": ends, "row": np.arange(len(u))}).sort_values("key")
        k["key"] = k.key.astype("datetime64[ns]")
        r = pd.merge_asof(k, x.rename(columns={"statpers": "key"}), on="key", by="permno", direction="backward",
                          tolerance=pd.Timedelta(days=CFG["ibes_tol_days"]))
        return r.sort_values("row").meanest.to_numpy()

    e_now = at(pd.to_datetime([ym_end(v) for v in u.yyyymm]).values)
    e_l3 = at(pd.to_datetime([ym_end(ym_add(v, -3)) for v in u.yyyymm]).values)
    last = D["msf"].sort_values("yyyymm").groupby("permno").cfpr.last()
    cf_last = u.permno.map(last).to_numpy(float)
    cf_t = pd.merge(u[["permno", "yyyymm"]], msf[["permno", "yyyymm", "cfpr"]], on=["permno", "yyyymm"], how="left").cfpr.to_numpy(float)
    padj = u.prc.to_numpy(float) * np.power(cf_t / cf_last, s)
    rev = (e_now - e_l3) / padj
    rev[~np.isfinite(rev) | (padj <= 0)] = np.nan
    return rev


def rank_panel(u):
    """copied from eq_ref 1.1.0 (unchanged): sector ranks, group and book scores, inside-sector and overall book
    percentile"""
    r = u[u.in_univ & ~u.excluded & u.gsector.notna()].copy()
    for m in MEASURES:
        v = r[m] * HIGH_GOOD[m]
        r["rk_" + m] = v.groupby([r.yyyymm, r.gsector]).rank(pct=True)
    miss = r[["rk_" + m for m in MEASURES]].isna().sum(axis=1)
    r["n_missing"] = miss
    for m in MEASURES:
        r["rk_" + m] = r["rk_" + m].fillna(0.5)
    for gname, ms in GROUPS.items():
        r["g_" + gname] = r[["rk_" + m for m in ms]].mean(axis=1)
    r["score"] = r[["g_" + gn for gn in GROUPS]].mean(axis=1)
    r = r[r.n_missing <= CFG["max_missing"]].copy()
    r["sec_pct"] = r.groupby(["yyyymm", "gsector"]).score.rank(pct=True)
    r["all_pct"] = r.groupby("yyyymm").score.rank(pct=True)
    return r


def add_cells(E):
    """copied from eq_recall 1.2.1 add_cells: size thirds inside sector and month (company market value)"""
    p_ = E.groupby(["t", "gsector"]).mcap_co.rank(pct=True, method="first")
    E["third"] = np.ceil(p_ * 3).clip(1, 3)
    E["cell"] = E.t.astype(str) + "|" + E.gsector.astype(str) + "|" + E.third.astype(int).astype(str)
    return E


# ----------------------------------------------------------------------------------------------- return matrix
class Rets:
    """monthly total returns 2007-01 .. 2025-12 (CRSP msf_v2 mthret, delisting returns included) of every common line,
    with the A10 2d fill: a month without the stock's own return takes the equal-weight return of the eligible stocks of
    its sector (eligible at the month-end before) in the pod's set"""

    def __init__(self, msf, u, ff):
        m = msf[["permno", "yyyymm", "ret"]].copy()
        m["ret"] = pd.to_numeric(m.ret, errors="coerce")
        m = m.drop_duplicates(["permno", "yyyymm"], keep="last")
        self.M = months(CFG["y0"] * 100 + 1, SEAL_YM)
        self.mi = {x: i for i, x in enumerate(self.M)}
        perms = np.sort(m.permno.unique())
        self.pi = pd.Series(np.arange(len(perms)), index=perms)
        T, P = len(self.M), len(perms)
        self.T, self.P = T, P
        R = np.full((P, T), np.nan)
        jj = m.yyyymm.map(self.mi)
        ok = jj.notna().to_numpy()
        R[self.pi.loc[m.permno[ok]].to_numpy(), jj[ok].astype(int).to_numpy()] = m.ret[ok].to_numpy(float)
        self.has = ~np.isnan(R)
        L = np.log1p(np.clip(np.nan_to_num(R, nan=0.0), -0.9999, None))
        L[~self.has] = 0.0
        self.L = L
        self.CL = np.concatenate([np.zeros((P, 1)), np.cumsum(L, axis=1)], axis=1)
        self.CH = np.concatenate([np.zeros((P, 1)), np.cumsum(self.has, axis=1)], axis=1)
        self.R = R
        secs = sorted(u.gsector.dropna().astype(str).unique())
        self.sc = {s_: i for i, s_ in enumerate(secs)}
        self.S, self.LS, self.CS, self.VW, self.EW = {}, {}, {}, {}, {}
        for name in ("house", "all"):
            mask = u.in_univ & u.gsector.notna() & ((~u.excluded) if name == "house" else True)
            e = u[mask][["permno", "yyyymm", "gsector", "mcap"]].copy()
            e["m"] = e.yyyymm.map(lambda v: self.mi.get(ym_add(int(v), 1), -1))
            e = e[e.m >= 0]
            e["r"] = R[self.pi.loc[e.permno].to_numpy(), e.m.to_numpy()]
            e = e.dropna(subset=["r"])
            e["s"] = e.gsector.astype(str).map(self.sc)
            S = np.full((len(secs), T), np.nan)
            gs = e.groupby(["s", "m"]).r.mean()
            S[gs.index.get_level_values(0).to_numpy(int), gs.index.get_level_values(1).to_numpy(int)] = gs.to_numpy()
            self.S[name] = S
            LS = np.log1p(np.nan_to_num(S, nan=0.0))
            self.LS[name] = LS
            self.CS[name] = np.concatenate([np.zeros((len(secs), 1)), np.cumsum(LS, axis=1)], axis=1)
            vw = np.zeros(T)
            ew = np.zeros(T)
            e["wr"] = e.mcap * e.r
            gm = e.groupby("m")
            vv = gm.wr.sum() / gm.mcap.sum()
            vw[vv.index.to_numpy(int)] = vv.to_numpy()
            ee = gm.r.mean()
            ew[ee.index.to_numpy(int)] = ee.to_numpy()
            self.VW[name], self.EW[name] = vw, ew
        f = ff.copy()
        f["ym"] = [int(d.year * 100 + d.month) for d in pd.to_datetime(f.date)]
        rf = np.zeros(T)
        for ym, x in zip(f.ym, pd.to_numeric(f.rf, errors="coerce")):
            if ym in self.mi and np.isfinite(x):
                rf[self.mi[ym]] = x
        self.rf = rf

    def fwd(self, pidx, tidx, sec, H, setname):
        """total return over months t+1 .. t+H (own return, else the sector fill) and the sector's compounded return"""
        own = self.CL[pidx, tidx + H + 1] - self.CL[pidx, tidx + 1]
        part = np.zeros(len(pidx))
        miss = ~self.has
        for s_ in np.unique(sec):
            mk = sec == s_
            up, inv = np.unique(pidx[mk], return_inverse=True)
            Z = np.concatenate([np.zeros((len(up), 1)), np.cumsum(miss[up] * self.LS[setname][s_][None, :], axis=1)], axis=1)
            part[mk] = Z[inv, tidx[mk] + H + 1] - Z[inv, tidx[mk] + 1]
        rsec = np.expm1(self.CS[setname][sec, tidx + H + 1] - self.CS[setname][sec, tidx + 1])
        return np.expm1(own + part), rsec

    def past(self, pidx, tidx, H=36):
        """own compounded return of months t-H+1 .. t; missing unless all H months are present"""
        cnt = self.CH[pidx, tidx + 1] - self.CH[pidx, tidx + 1 - H]
        v = np.expm1(self.CL[pidx, tidx + 1] - self.CL[pidx, tidx + 1 - H])
        return np.where(cnt >= H, v, np.nan)

    def grow(self, pidx, sec, ti, k, setname):
        """cumulative growth over months t+1 .. t+k of positions (pidx, entry sector); any array shape"""
        cols = np.arange(ti + 1, ti + 1 + k)
        p_ = np.asarray(pidx)[..., None]
        s_ = np.asarray(sec)[..., None]
        F = np.where(self.has[p_, cols], self.L[p_, cols], self.LS[setname][s_, cols])
        return np.exp(np.cumsum(F, axis=-1))


# ----------------------------------------------------------------------------------------- recipe measures (copied)
def treasury_at(t10, ts):
    """copied from eq_recall 1.2.1: last 10-year yield on or before each date (decimal); at most 40 days old"""
    y = t10.copy()
    y["date"] = pd.to_datetime(y.date).astype("datetime64[ns]")
    y["y10"] = pd.to_numeric(y.y10, errors="coerce")
    y = y.dropna(subset=["date", "y10"]).sort_values("date")
    scale = 100.0 if y.y10.median() > 0.5 else 1.0
    k = pd.DataFrame({"date": pd.to_datetime(ts).astype("datetime64[ns]")}).sort_values("date")
    r = pd.merge_asof(k, y[["date", "y10"]], on="date", direction="backward", tolerance=pd.Timedelta(days=T10_TOL_DAYS))
    return dict(zip(r.date, r.y10 / scale))


def _ibes_match(ib, names, E, fpis):
    """copied from eq_recall 1.2.1: by CUSIP through CRSP names, latest statistic within 35 days before t, per fpi"""
    ib = ib.copy()
    if "curcode" in ib:
        ib = ib[ib.curcode.astype(str).str.upper().isin(["USD", "NONE", "NAN"])]
    ib["statpers"] = pd.to_datetime(ib.statpers)
    ib["fpedats"] = pd.to_datetime(ib.fpedats, errors="coerce") if "fpedats" in ib else pd.NaT
    ib["fpi"] = ib.fpi.astype(str).str.replace(r"\.0$", "", regex=True)
    nm = names.copy()
    nm["namedt"], nm["nend"] = pd.to_datetime(nm.namedt), pd.to_datetime(nm.nend)
    ib["cusip"], nm["cusip"] = cusip8(ib.cusip), cusip8(nm.cusip)
    x = ib.merge(nm, on="cusip", how="inner")
    x = x[(x.statpers >= x.namedt) & (x.statpers <= x.nend)].sort_values(["permno", "fpi", "statpers"])
    x = x.drop_duplicates(["permno", "fpi", "statpers"], keep="last")
    ends = pd.to_datetime([ym_end(int(v)) for v in E.t]).values
    k = pd.DataFrame({"permno": E.permno.values, "key": ends, "row": np.arange(len(E))}).sort_values("key")
    k["key"] = k.key.astype("datetime64[ns]")
    res = {}
    for f_ in fpis:
        y = x[x.fpi == f_][["permno", "statpers", "meanest", "numest", "fpedats"]].rename(columns={"statpers": "key"})
        y["key"] = y.key.astype("datetime64[ns]")
        r = pd.merge_asof(k, y.sort_values("key"), on="key", by="permno", direction="backward",
                          tolerance=pd.Timedelta(days=CFG["ibes_tol_days"])).sort_values("row")
        res[f_] = r
    return res


def kan_measures(D, E, out):
    """kantesaria_v2 ranking K1 (RECIPE_v2 section 6) and the stored-flag checks: G01, G02, G06_5 (annual, as-of 90
    days after the fiscal year end, at most 550 days old), C01 = capex / revenue TTM, P1 gap = (FCF after share pay) /
    company market value - 10-year Treasury (eq_recall 1.2.1 formulas). Quality = mean of the universe percentiles of
    G01, G02, G06_5 and C01 reversed (a missing part counts 0)."""
    A = annual_subset(D["funda"])
    A = A[A.avail <= SEAL_DATE].sort_values("avail")
    left = E[["permno", "t", "t_end", "gvkey"]].dropna(subset=["gvkey"]).rename(columns={"t_end": "avail"})
    left["avail"] = left.avail.astype("datetime64[ns]")
    left = left.sort_values("avail")
    left["gvkey"] = left.gvkey.astype(str)
    A["gvkey"] = A.gvkey.astype(str)
    A["avail"] = A.avail.astype("datetime64[ns]")
    j = pd.merge_asof(left, A.rename(columns={"datadate": "fy_datadate"}), on="avail", by="gvkey", direction="backward")
    j = j[(j.avail - j.fy_datadate).dt.days <= ANN_STALE_DAYS]
    E = E.merge(j[["permno", "t", "g01", "g02", "g06_5", "sbc_ann"]], on=["permno", "t"], how="left")
    yt = treasury_at(D["t10"], [ym_end(t) for t in sorted(E.t.unique())])
    E["y10"] = [yt.get(ym_end(int(t)), np.nan) for t in E.t]
    E["c01"] = (E.rq_capx_ttm / E.rq_sale_ttm).where(E.rq_sale_ttm > 0)
    sbc = E.rq_sbc_ttm.where(E.rq_sbc_ttm.notna(), E.sbc_ann)
    fcf = E.rq_cfo_ttm - E.rq_capx_ttm
    mc = E.mcap_co.where(E.mcap_co > 0)
    E["p1gap"] = ((fcf - sbc.fillna(0)) * 1e6 / mc) - E.y10
    parts = []
    for c, hi in (("g01", 1), ("g02", 1), ("g06_5", 1), ("c01", -1)):
        parts.append((E[c] * hi).groupby(E.t).rank(pct=True).fillna(0.0))
    E["quality"] = sum(parts) / 4.0

    def better(col, q, high=True):
        v = E[col]
        thr = v.groupby(E.t).transform(lambda x: x.quantile(q if high else 1 - q))
        return ((v > thr) if high else (v < thr)).fillna(False)
    chk = {"B3": better("g01", 0.5) & better("g02", 0.5), "B5": (E.g06_5 > 0).fillna(False),
           "B6": better("c01", 0.5, high=False), "P1": (E.p1gap > 0).fillna(False)}
    agree = {k: float((v.astype(bool) == E["f_" + k].astype(bool)).mean()) for k, v in chk.items() if "f_" + k in E}
    out("ranking measures (K1) recomputed: agreement of the recomputed decisive flags with the stored recall flags: " +
        ", ".join("%s %s" % (k, pct(v, 2)) for k, v in agree.items()))
    E["rank_key1"] = E.quality
    E["rank_key2"] = E.p1gap
    return E, agree


def nyg_measures(D, E, msf, s, out):
    """nygren_v1 ranking (ascending PV, tie higher V10 + g) and sell rule S1 (PV >= 0.90): eq_recall 1.2.1 formulas
    (ibes2_at, ntm_eps, nygren_value with r = max(8%, 10-year Treasury), V10 from dividends of the last 4 quarters)"""
    res = _ibes_match(D["ibes2"], D["names"], E, ("1", "2", "0"))
    E["fy1"] = res["1"].meanest.to_numpy(float)
    E["fpe1"] = pd.to_datetime(res["1"].fpedats).values
    E["fy2"] = res["2"].meanest.to_numpy(float)
    E["ltg"] = res["0"].meanest.to_numpy(float) / 100.0
    E["e04"] = (E.fy2 / E.fy1 - 1).where(E.fy1 > 0)
    u_ = D.get("ibes2u")
    if u_ is not None and "unreadable" not in u_.columns:
        ru = _ibes_match(u_, D["names"], E, ("1", "2"))
        E["fy1b"] = ru["1"].meanest.to_numpy(float)
        E["fy2b"] = ru["2"].meanest.to_numpy(float)
        E["px_ib"] = E.prc.where(E.prc > 0).astype(float)
        basis = "unadjusted"
    else:
        last = D["msf"].sort_values("yyyymm").groupby("permno").cfpr.last()
        cf_last = E.permno.map(last).to_numpy(float)
        cf_t = E[["permno", "t"]].rename(columns={"t": "yyyymm"}).merge(msf[["permno", "yyyymm", "cfpr"]],
                                                                         on=["permno", "yyyymm"], how="left").cfpr.to_numpy(float)
        padj = E.prc.to_numpy(float) * np.power(cf_t / cf_last, s)
        padj[~np.isfinite(padj) | (padj <= 0)] = np.nan
        E["fy1b"], E["fy2b"], E["px_ib"] = E.fy1, E.fy2, padj
        basis = "provisional (split basis)"
    t_end = pd.to_datetime([ym_end(int(v)) for v in E.t])
    w1 = ((pd.to_datetime(E.fpe1).values - t_end.values) / np.timedelta64(1, "D")) / 365.25
    w1 = pd.Series(np.clip(w1, 0.0, 1.0), index=E.index)
    e1 = w1 * E.fy1b + (1 - w1) * E.fy2b
    yt = treasury_at(D["t10"], [ym_end(t) for t in sorted(E.t.unique())])
    E["y10"] = [yt.get(ym_end(int(t)), np.nan) for t in E.t]
    graw = E.ltg.where(E.ltg.notna(), E.e04)
    g = graw.clip(lower=0.0, upper=0.10)
    r = np.maximum(0.08, E.y10)
    V = sum(e1 * (1 + g) ** (k - 1) / (1 + r) ** k for k in range(1, 8)) + e1 * (1 + g) ** 6 / r / (1 + r) ** 7
    V = V.where((e1 > 0) & graw.notna())
    E["pv"] = E.px_ib / V
    dd = pd.to_datetime(E.datadate)
    ym_dd = (dd.dt.year * 100 + dd.dt.month).astype("Int64")
    cf = msf[["permno", "yyyymm", "cfpr"]]
    cf_dd = pd.DataFrame({"permno": E.permno.values, "yyyymm": ym_dd.values}).merge(
        cf, on=["permno", "yyyymm"], how="left").cfpr.to_numpy(float)
    cf_t = pd.DataFrame({"permno": E.permno.values, "yyyymm": E.t.values}).merge(
        cf, on=["permno", "yyyymm"], how="left").cfpr.to_numpy(float)
    p_dd = E.prc.to_numpy(float) * np.power(cf_t / cf_dd, s)
    p_dd[~np.isfinite(p_dd) | (p_dd <= 0)] = np.nan
    E["v10"] = E.rq_dps4q.to_numpy(float) / p_dd
    E["yg"] = E.v10 + g
    chk = {"P4": (E.pv < 0.70).fillna(False), "B2": (E.yg >= 0.08).fillna(False)}
    agree = {k: float((v.astype(bool) == E["f_" + k].astype(bool)).mean()) for k, v in chk.items() if "f_" + k in E}
    out("ranking measures (PV) recomputed on the %s I/B/E/S basis: agreement of the recomputed decisive flags with the "
        "stored recall flags: " % basis + ", ".join("%s %s" % (k, pct(v, 2)) for k, v in agree.items()))
    E["rank_key1"] = -E.pv                # ascending PV = descending -PV
    E["rank_key2"] = E.yg
    return E, agree


# ------------------------------------------------------------------------------------------------- pod panels
def pod_panel(D, pod, out):
    """the pod's eligible set at each evaluation date (A10 2a) with its pass flag, sector code, size cells, the
    reference-book fifth (W2), the large-stock cost flag and the ranking / sell inputs"""
    spec = PODS[pod]
    t0 = time.time()
    u, msf, s, src, q = build_panel(D, out, extra=spec["kind"] == "screen")
    if src != "co_hgic":
        raise RuntimeError("STOP: GICS history (comp.co_hgic) not available")
    rets = Rets(D["msf"], u, D["ff"])
    house = spec["set"] == "house"
    r = rank_panel(u if house else u.assign(excluded=False))
    out("panel built %.0f s" % (time.time() - t0))
    keepu = ["permno", "yyyymm", "gsector", "mcap", "mcap_co", "gvkey", "prc", "datadate", "t_end", "ebit_ttm", "atq0"]
    if spec["kind"] == "book":
        mask = u.in_univ & ~u.excluded & u.gsector.notna() & (u.yyyymm >= CFG["form0"])
        E = u[mask][keepu].merge(r[["permno", "yyyymm", "sec_pct", "all_pct"]], on=["permno", "yyyymm"], how="left")
        E = E.rename(columns={"yyyymm": "t"})
        E["pass"] = (E.all_pct >= 1 - CFG["top_frac"]).fillna(False)
        E = add_cells(E)
        E["rank_key1"], E["rank_key2"] = E.all_pct.fillna(-1.0), 0.0
        agree = {}
    else:
        P = D["pass"].copy()
        P["permno"] = pd.to_numeric(P.permno, errors="coerce").astype(int)
        P["yyyymm"] = pd.to_numeric(P.yyyymm, errors="coerce").astype(int)
        P = P[(P.yyyymm >= Q0) & (P.yyyymm <= Q1)]
        for c in [c for c in P.columns if c == "dec" or c.startswith("f_")]:
            P[c] = to_bool(P[c])
        extra = [c for c in u.columns if c.startswith("rq_")]
        E = P.merge(u[keepu + extra], on=["permno", "yyyymm"], how="inner")
        E = E.merge(r[["permno", "yyyymm", "sec_pct"]], on=["permno", "yyyymm"], how="left")
        E = E.rename(columns={"yyyymm": "t"})
        out("stored pass panel rc_pass_%s: %d eligible stock-quarters (%d joined to the panel), %d quarter-ends; decisive "
            "passes %d" % (spec["recipe"], len(P), len(E), E.t.nunique(), int(E.dec.sum())))
        E["pass"] = E.dec.astype(bool)
        E["cell"] = E.cell.astype(str)
        if spec["recipe"] == "kantesaria_v2":
            E, agree = kan_measures(D, E, out)
        else:
            E, agree = nyg_measures(D, E, D["msf"], s, out)
    E["sec"] = E.gsector.astype(str).map(rets.sc).astype(int)
    E["pidx"] = rets.pi.loc[E.permno].to_numpy()
    E["ti"] = E.t.map(rets.mi).astype(int)
    E["big"] = E.groupby("t").mcap.rank(ascending=False, method="first") <= CFG["big_n"]
    E["fifth"] = np.ceil(E.sec_pct * 5).fillna(0).clip(0, 5).astype(int)
    E = E.sort_values(["t", "permno"]).reset_index(drop=True)
    return E, rets, q, agree


# -------------------------------------------------------------------------------------------------- first flags
def first_flags(E, step, flag0):
    """A10 2c: a stock in the pass set at t that was in it at none of the evaluation dates of the 12 months before
    (monthly pass sets: 12 month-ends; quarterly pass sets: the 4 quarter-ends); counted from flag0 (the first date
    with a full 12-month look-back); a further first flag of the same stock earlier than 36 months after a counted one
    is not counted"""
    P = E[E["pass"]][["permno", "t"]]
    have = set(zip(P.permno.tolist(), P.t.tolist()))
    lb = 12 // step
    cand = []
    for p, t in sorted(have):
        if t < flag0:
            continue
        if any((p, ym_add(t, -step * k)) in have for k in range(1, lb + 1)):
            continue
        cand.append((p, t))
    last, keep = {}, []
    for p, t in cand:                   # sorted by permno, then date
        if p in last and t < ym_add(last[p], 36):
            continue
        last[p] = t
        keep.append((p, t))
    return pd.DataFrame(keep, columns=["permno", "t"])


# ----------------------------------------------------------------------------------------------------- outcomes
def outcomes(E, rets, setname, H, dates):
    """forward H-month return of every eligible stock at the flag dates, ranked inside sector and date; outcome bits"""
    X = E[E.t.isin(dates)][["permno", "t", "pidx", "ti", "sec", "cell", "gsector", "fifth"]].copy()
    R, Rs = rets.fwd(X.pidx.to_numpy(), X.ti.to_numpy(), X.sec.to_numpy(), H, setname)
    X["R"], X["Rsec"] = R, Rs
    pr = X.groupby(["t", "gsector"]).R.rank(pct=True, method="average")
    X["pr"] = pr
    code = np.zeros(len(X), dtype=np.uint8)
    code |= np.where(pr > 0.8, BITS["win"], 0).astype(np.uint8)
    code |= np.where(pr <= 0.2, BITS["lose"], 0).astype(np.uint8)
    code |= np.where(pr > 0.9, BITS["bigwin"], 0).astype(np.uint8)
    code |= np.where(pr <= 0.1, BITS["biglose"], 0).astype(np.uint8)
    code |= np.where(R <= -0.5, BITS["perm"], 0).astype(np.uint8)
    code |= np.where(R >= 1.0, BITS["double"], 0).astype(np.uint8)
    X["code"] = code
    return X.reset_index(drop=True)


def _groups(X, keys):
    k = X[keys[0]].astype(str)
    for c in keys[1:]:
        k = k + "|" + X[c].astype(str)
    gid = pd.factorize(k)[0]
    order = np.argsort(gid, kind="stable")
    cnt = np.bincount(gid)
    start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    pos = np.empty(len(X), dtype=np.int64)
    pos[order] = np.arange(len(X)) - start[gid[order]]
    return gid, order, cnt, start, pos


def placebo(X, rows, chain, nsets, seed):
    """matched placebo (A10 2g): for each flag (row of X) one stock drawn at random from the other stocks of its cell;
    chain = list of (key columns, minimum number of other stocks) tried in order (the last level always has one);
    returns the outcome codes of the drawn stocks, nsets x flags (uint8). Seed fixed."""
    rows = np.asarray(rows, dtype=np.int64)
    G = [(_groups(X, keys), mn) for keys, mn in chain]
    st = np.zeros(len(rows), dtype=np.int64)
    ct = np.zeros(len(rows), dtype=np.int64)
    ps = np.zeros(len(rows), dtype=np.int64)
    od = [None] * len(rows)
    done = np.zeros(len(rows), dtype=bool)
    lvl = np.full(len(rows), -1)
    for li, ((gid, order, cnt, start, pos), mn) in enumerate(G):
        g = gid[rows]
        ok = (~done) & (cnt[g] - 1 >= max(mn, 1))
        st[ok], ct[ok], ps[ok], lvl[ok] = start[g[ok]], cnt[g[ok]], pos[rows[ok]], li
        done |= ok
    orders = [g_[0][1] for g_ in G]
    code = X.code.to_numpy()
    rng = np.random.default_rng(seed)
    outc = np.zeros((nsets, len(rows)), dtype=np.uint8)
    if not len(rows):
        return outc, lvl
    for li in range(len(G)):
        mk = lvl == li
        if not mk.any():
            continue
        for c0 in range(0, nsets, 500):                 # chunks of 500 sets (memory)
            c1 = min(nsets, c0 + 500)
            u_ = np.floor(rng.random((c1 - c0, int(mk.sum()))) * (ct[mk] - 1)).astype(np.int64)
            j = u_ + (u_ >= ps[mk])
            outc[c0:c1, np.flatnonzero(mk)] = code[orders[li][st[mk] + j]]
    nm = ~done
    if nm.any():                        # no other stock at any level: the flag's own outcome is not compared (code 0)
        outc[:, nm] = 0
    return outc, lvl


def wtest(codes, plac, eras_of=None, eras=ERAS_W):
    """net hit rate of the flags against the placebo sets: one-sided p = (1 + sets >= pod) / (sets + 1); per era with
    >= 30 flags: not below the era placebo mean by more than one placebo standard deviation"""
    w, l_ = BITS["win"], BITS["lose"]
    n = len(codes)
    if n == 0:
        return dict(n=0, nhr=np.nan, pm=np.nan, psd=np.nan, p=np.nan, eras=[], eras_ok=False)
    nhr = float(((codes & w) > 0).mean() - ((codes & l_) > 0).mean())
    pl = ((plac & w) > 0).mean(axis=1) - ((plac & l_) > 0).mean(axis=1)
    p = float((1 + (pl >= nhr - 1e-12).sum()) / (len(pl) + 1))
    res = dict(n=n, nhr=nhr, pm=float(pl.mean()), psd=float(pl.std()), p=p, win=float(((codes & w) > 0).mean()),
               lose=float(((codes & l_) > 0).mean()), pwin=float(((plac & w) > 0).mean()),
               plose=float(((plac & l_) > 0).mean()), eras=[], eras_ok=True)
    if eras_of is not None:
        for e0, e1, nm in eras:
            mk = (eras_of >= e0) & (eras_of <= e1)
            ne = int(mk.sum())
            if ne == 0:
                res["eras"].append((nm, 0, np.nan, np.nan, np.nan, None))
                continue
            c = codes[mk]
            v = float(((c & w) > 0).mean() - ((c & l_) > 0).mean())
            pe = ((plac[:, mk] & w) > 0).mean(axis=1) - ((plac[:, mk] & l_) > 0).mean(axis=1)
            ok = bool(v >= pe.mean() - pe.std()) if ne >= MIN_ERA else None  # 1.0.2: plain bool (np.False_ is not False)
            if ok is False:
                res["eras_ok"] = False
            res["eras"].append((nm, ne, v, float(pe.mean()), float(pe.std()), ok))
    return res


def share_test(codes, plac, bit, lower=True):
    """share of flags with an outcome bit against the placebo; one-sided p (lower = fewer is the claim)"""
    v = float(((codes & bit) > 0).mean()) if len(codes) else np.nan
    pl = ((plac & bit) > 0).mean(axis=1)
    if lower:
        p = float((1 + (pl <= v + 1e-12).sum()) / (len(pl) + 1))
    else:
        p = float((1 + (pl >= v - 1e-12).sum()) / (len(pl) + 1))
    return v, float(pl.mean()), p


def _wline(lbl, res, out):
    out("%-34s n %5d  net hit %s  (winners %s, losers %s)  placebo mean %s sd %s  p %s" % (
        lbl, res["n"], pct(res["nhr"]), pct(res.get("win")), pct(res.get("lose")), pct(res["pm"]), pct(res["psd"]),
        num(res["p"], 4)))


def held_set(conv, mgrs):
    """(permno, 13F quarter-end) where a source investor held the stock at >= 1% of its portfolio"""
    if not mgrs:
        return {}
    c = conv.copy()
    c["mgrno"] = pd.to_numeric(c.mgrno, errors="coerce")
    c["w"] = pd.to_numeric(c.w, errors="coerce")
    c = c[c.mgrno.isin([int(m) for m in mgrs]) & (c.w >= HELD_W)]
    d = {}
    for p, ym in zip(pd.to_numeric(c.permno, errors="coerce").astype(int), pd.to_numeric(c.yyyymm).astype(int)):
        d.setdefault(int(p), []).append(int(ym))
    return {k: np.array(sorted(set(v))) for k, v in d.items()}


def held_around(F, held, before=12, after=36):
    """True where the source investor held the flagged stock at >= 1% at any quarter-end from t-12 to t+36 (A10 6)"""
    outv = np.zeros(len(F), dtype=bool)
    for i, (p, t) in enumerate(zip(F.permno.to_numpy(), F.t.to_numpy())):
        a = held.get(int(p))
        if a is None:
            continue
        lo, hi = ym_add(int(t), -before), ym_add(int(t), after)
        outv[i] = bool(((a >= lo) & (a <= hi)).any())
    return outv


# ------------------------------------------------------------------------------------------------------ W and R
def w_block(E, rets, F, spec, held, busf, out, res):
    setname = spec["set"]
    step = spec["step"]
    out("\n## W. Winners early (A10 item 3)")
    out("first flags (A10 2c; look-back %s, 36-month spacing): %d counted from %d; with a 36-month outcome (flags to "
        "%d): %d; 12-month (to %d): %d; 60-month (to %d): %d" % (
            "12 month-ends" if step == 1 else "4 quarter-ends", len(F), spec["flag0"], LIMIT[36],
            int((F.t <= LIMIT[36]).sum()), LIMIT[12], int((F.t <= LIMIT[12]).sum()), LIMIT[60],
            int((F.t <= LIMIT[60]).sum())))
    pas = E[E["pass"]]
    out("pass set: median %d names per evaluation date (min %d, max %d); eligible: median %d" % (
        int(pas.groupby("t").size().median()), int(pas.groupby("t").size().min()), int(pas.groupby("t").size().max()),
        int(E.groupby("t").size().median())))
    by_year = F.groupby(F.t // 100).size()
    out("counted first flags by year: " + ", ".join("%d %d" % (y, n) for y, n in by_year.items()))
    chain = [(["cell"], 1), (["t", "gsector"], 1), (["t"], 1)]
    outs = {}
    for H in (36, 12, 60):
        dates = sorted(F.t[F.t <= LIMIT[H]].unique())
        X = outcomes(E, rets, setname, H, dates)
        Fi = F[F.t <= LIMIT[H]].merge(X[["permno", "t"]].reset_index(), on=["permno", "t"], how="left")
        Fi = Fi.dropna(subset=["index"]).reset_index(drop=True)
        rows = Fi["index"].to_numpy().astype(np.int64)
        outs[H] = (X, Fi, rows)
    X, Fi, rows = outs[36]
    if not len(rows):
        out("no counted first flag with a 36-month outcome: W not computed")
        res.update(w1_n=0)
        return outs
    codes = X.code.to_numpy()[rows]
    plac, lvl = placebo(X, rows, chain, NPLACEBO, SEED)
    out("placebo cells: month x sector x size third %d flags, month x sector %d, month %d (fallbacks when the cell holds "
        "no other stock)" % tuple(int((lvl == k).sum()) for k in range(3)))
    w1 = wtest(codes, plac, Fi.t.to_numpy())
    out("\n### W1 (decisive): 36-month outcome, ranked inside sector and month; matched placebo, %d sets, seed %d" % (
        NPLACEBO, SEED))
    _wline("W1 all first flags", w1, out)
    for nm, ne, v, pm, psd, ok in w1["eras"]:
        out("   era %s: n %4d  net hit %s  placebo mean %s sd %s  %s" % (
            nm, ne, pct(v), pct(pm), pct(psd), "not below (ok)" if ok else ("BELOW by more than 1 sd" if ok is False
                                                                              else "fewer than 30 flags: not judged")))
    out("W1 conditions: counted flags >= %d: %s; no era below: %s; p (Holm across the batch in the summary step): %s" % (
        MIN_FLAGS, "yes" if w1["n"] >= MIN_FLAGS else "NO", "yes" if w1["eras_ok"] else "NO", num(w1["p"], 4)))
    res.update(w1_n=w1["n"], w1_nhr=w1["nhr"], w1_pm=w1["pm"], w1_p=w1["p"], w1_eras_ok=float(w1["eras_ok"]))
    sh = {}
    for k in ("bigwin", "biglose", "perm", "double"):
        sh[k] = share_test(codes, plac, BITS[k], lower=(k in ("biglose", "perm")))
    out("shares: big winners %s (placebo %s), big losers %s (placebo %s), permanent loss <= -50%% %s (placebo %s), "
        "doubles %s (placebo %s)" % (pct(sh["bigwin"][0]), pct(sh["bigwin"][1]), pct(sh["biglose"][0]),
                                     pct(sh["biglose"][1]), pct(sh["perm"][0]), pct(sh["perm"][1]), pct(sh["double"][0]),
                                     pct(sh["double"][1])))
    # W2: factor-matched placebo (screens only)
    if spec["kind"] == "screen":
        chain2 = [(["cell", "fifth"], 5), (["t", "gsector", "fifth"], 1), (["t", "gsector"], 1), (["t"], 1)]
        plac2, lvl2 = placebo(X, rows, chain2, NPLACEBO, SEED + 2)
        w2 = wtest(codes, plac2, Fi.t.to_numpy())
        out("\n### W2 (label 'beyond the reference book'): placebo also matched on the reference-book score fifth inside "
            "sector and month (no score = own group)")
        out("cells used: full %d, size third dropped %d, sector-month %d, month %d" % tuple(
            int((lvl2 == k).sum()) for k in range(4)))
        _wline("W2 factor-matched", w2, out)
        for nm, ne, v, pm, psd, ok in w2["eras"]:
            out("   era %s: n %4d  net hit %s  placebo mean %s  %s" % (nm, ne, pct(v), pct(pm), "ok" if ok else (
                "BELOW" if ok is False else "not judged")))
        res.update(w2_p=w2["p"], w2_eras_ok=float(w2["eras_ok"]), w2_nhr=w2["nhr"], w2_pm=w2["pm"])
    else:
        out("\nW2: not applicable (the pass set is the reference book's own top tenth)")
    # early label
    past = rets.past(X.pidx.to_numpy(), X.ti.to_numpy(), 36)
    X["past"] = past
    pp = X.groupby(["t", "gsector"]).past.rank(pct=True)
    early = ~(pp > 0.8)                            # less than 36 months of history counts as early
    Xe = X[early.to_numpy()].copy()
    Xe["orig"] = np.flatnonzero(early.to_numpy())
    mp = pd.Series(np.arange(len(Xe)), index=Xe.orig.to_numpy())
    em = early.to_numpy()[rows]
    rows_e = mp.loc[rows[em]].to_numpy()
    if len(rows_e):
        plac_e, _ = placebo(Xe.reset_index(drop=True), rows_e, chain, NPLACEBO, SEED + 3)
        we = wtest(Xe.code.to_numpy()[rows_e], plac_e, Fi.t.to_numpy()[em])
    else:
        we = dict(n=0, nhr=np.nan, pm=np.nan, psd=np.nan, p=np.nan, eras=[], eras_ok=False)
    out("\n### Early (label 'finds them early'): flags whose 36-month past return was not in the sector's top fifth (%d "
        "of %d; early placebo draws early stocks only)" % (int(em.sum()), len(rows)))
    _wline("early flags", we, out)
    res.update(early_n=we["n"], early_p=we["p"], early_eras_ok=float(we["eras_ok"]))
    # H = 12 and 60 (reported)
    out("\n### Reported horizons (same placebo rule)")
    for H in (12, 60):
        Xh, Fh, rh = outs[H]
        if not len(rh):
            out("H = %d: no flag" % H)
            continue
        ph, _ = placebo(Xh, rh, chain, NPLACEBO, SEED + H)
        wh = wtest(Xh.code.to_numpy()[rh], ph)
        _wline("H = %d months" % H, wh, out)
    # time to recognition
    X12, F12, r12 = outs[12]
    k12 = X12.set_index(["permno", "t"])
    wmask = (codes & BITS["win"]) > 0
    ex36 = (X.R - X.Rsec).to_numpy()[rows][wmask]
    keys = list(zip(Fi.permno.to_numpy()[wmask], Fi.t.to_numpy()[wmask]))
    e12 = (k12.R - k12.Rsec).reindex(keys).to_numpy()
    okk = np.isfinite(e12) & (ex36 > 0)
    if okk.any():
        share = float((ex36[okk] - e12[okk]).sum() / ex36[okk].sum())
        med = float(np.median((ex36[okk] - e12[okk]) / ex36[okk]))
        out("\ntime to recognition: winners caught %d; share of their 36-month excess over the sector earned in months "
            "13-36: %s of the summed excess (median per flag %s)" % (int(okk.sum()), pct(share), pct(med)))
    else:
        out("\ntime to recognition: no winner caught")
    # business winners
    bus = busf(X) if busf is not None else None
    if bus is not None:
        bw, bl_ = bus["win"].to_numpy()[rows], bus["lose"].to_numpy()[rows]
        has = bus["has"].to_numpy()[rows]
        pw = wmask
        nb = int(has.sum())
        if nb:
            bwin, bloss = float(bw[has].mean()), float(bl_[has].mean())
            both = float(pw[has & bw].mean()) if (has & bw).any() else np.nan
            ctx = bus["ctx"]
            out("business winners (top fifth inside sector and month of the change in TTM operating income after "
                "depreciation from t to t+36 over total assets at t; Compustat as restated, NOT first-reported, A8 item 4): "
                "flags with the measure %d of %d; business winners %s, business losers %s, business net hit %s; business "
                "winners that were price winners %s (all eligible stocks: %s)" % (
                    nb, len(rows), pct(bwin), pct(bloss), pct(bwin - bloss), pct(both), pct(ctx)))
            res.update(bus_nhr=bwin - bloss)
    # after the thesis date
    if spec.get("thesis"):
        mk = Fi.t.to_numpy() >= spec["thesis"]
        if mk.sum() >= MIN_ERA:
            wt = wtest(codes[mk], plac[:, mk])
            _wline("flags after the thesis date", wt, out)
        else:
            out("after the thesis date %s: %d flags with a 36-month outcome (fewer than %d: W1 not computed on them)" % (
                spec["thesis_txt"], int(mk.sum()), MIN_ERA))
    # checks B and C
    out("\n### Checks")
    out("check B: not applicable to a fixed screen (screens are not investor-specific; no control pods)" if
        spec["kind"] == "screen" else "check B: not applicable (the reference book has no source investor)")
    if spec["src"]:
        drop = held_around(Fi, held)
        keepm = ~drop
        if keepm.any():
            wc = wtest(codes[keepm], plac[:, keepm])
            full_ex = w1["nhr"] - w1["pm"]
            c_ex = wc["nhr"] - wc["pm"]
            okc = bool(np.sign(c_ex) == np.sign(full_ex) and abs(c_ex) >= abs(full_ex) / 2)
            out("check C: flags left out where the source investor held the stock at >= 1%% at any quarter-end from t-12 "
                "to t+36: %d of %d; excess over placebo without them %s (all flags %s): keeps sign and half: %s" % (
                    int(drop.sum()), len(drop), pct(c_ex), pct(full_ex), "yes" if okc else "NO"))
            res.update(w_checkC=float(okc))
        else:
            out("check C: every flag was held by the source investor; not computable")
            res.update(w_checkC=0.0)
    else:
        out("check C: not applicable (no source investor)")
    # R1
    out("\n## R. Risk (A10 item 4)")
    v, pm, p = sh["biglose"]
    out("R1: big-loser share (bottom tenth inside sector and month, 36 months) %s against the placebo's %s; one-sided p "
        "%s -> %s" % (pct(v), pct(pm), num(p, 4), "PASS (p <= 0.05)" if p <= 0.05 else "not passed"))
    v2, pm2, p2 = sh["perm"]
    out("permanent loss (36-month return <= -50%%): %s against the placebo's %s (p %s, reported)" % (pct(v2), pct(pm2),
                                                                                                    num(p2, 4)))
    out("R2: not applicable (no avoid-rule pod in this batch)")
    res.update(r1_p=p, r1_share=v, r1_pm=pm)
    return outs


def business_measure(X, u_gv, Q):
    """helper of w_block: X rows with gvkey -> (has, win, lose)"""
    L0 = X[["permno", "t"]].merge(u_gv, on=["permno", "t"], how="left").reset_index()
    L0 = L0.dropna(subset=["gvkey"])
    vals = {}
    for H in (0, 36):
        left = L0[["index", "gvkey", "t"]].copy()
        left["avail_key"] = pd.to_datetime([ym_end(ym_add(int(t), H)) for t in left.t]).astype("datetime64[ns]")
        left["gvkey"] = left.gvkey.astype(str)
        left = left.sort_values("avail_key")
        j = pd.merge_asof(left, Q, on="avail_key", by="gvkey", direction="backward")
        j = j[(j.avail_key - j.datadate).dt.days <= CFG["stale_days"]]
        vals[H] = j.set_index("index")
    a0 = vals[0].atq0.reindex(L0["index"])
    e0 = vals[0].ebit_ttm.reindex(L0["index"])
    e36 = vals[36].ebit_ttm.reindex(L0["index"])
    m = ((e36 - e0) / a0).where(a0 > 0)
    bm = pd.Series(np.nan, index=X.index)
    bm.loc[L0["index"].to_numpy()] = m.to_numpy()
    return bm


def r3_tail(pod_r, book_r, out, lbl):
    """R3 = R5 test 5: worst fall of (reference book + pod at equal risk) not worse than the book's by more than 2
    points; worst month not worse by more than 1 point (equal risk = weights proportional to 1 / volatility, monthly)"""
    j = pd.concat([pd.Series(pod_r), pd.Series(book_r)], axis=1).dropna()
    p_, b_ = j.iloc[:, 0].to_numpy(), j.iloc[:, 1].to_numpy()
    sp, sb = p_.std(), b_.std()
    wp = (1 / sp) / (1 / sp + 1 / sb) if sp > 0 and sb > 0 else 0.5
    comb = wp * p_ + (1 - wp) * b_
    sc, sb_ = path_stats(comb), path_stats(b_)
    ok = (sc["fall"] >= sb_["fall"] - 0.02) and (sc["worst"] >= sb_["worst"] - 0.01)
    out("R3 tail (%s): book + pod at equal risk (pod weight %.2f): worst fall %s vs book %s, worst month %s vs %s -> %s" % (
        lbl, wp, pct(sc["fall"]), pct(sb_["fall"]), pct(sc["worst"]), pct(sb_["worst"]), "PASS" if ok else "FAIL"))
    return ok


# ------------------------------------------------------------------------------------------------- C1 broad form
def _stationary_idx(T, n, block, seed):
    """copied from gm/stats.py (stationary bootstrap index matrix, mean block length `block`)"""
    rng = np.random.default_rng(seed)
    idx = np.empty((n, T), dtype=np.int64)
    idx[:, 0] = rng.integers(T, size=n)
    jump = rng.random((n, T)) < 1.0 / block
    fresh = rng.integers(T, size=(n, T))
    for t in range(1, T):
        idx[:, t] = np.where(jump[:, t], fresh[:, t], (idx[:, t - 1] + 1) % T)
    return idx


def ols_alpha(y, X):
    """intercept and slopes of y on [1, X]; y may be a matrix (columns = series)"""
    Z = np.column_stack([np.ones(len(X)), X])
    b = np.linalg.lstsq(Z, y, rcond=None)[0]
    return b


def alpha_boot(y, X, n=NBOOT, block=BLOCK, seed=SEED):
    """R5 test 1: intercept of the regression of the pod's monthly net return on the reference book and the
    sector-matched universe; one-sided p for alpha <= 0 from the centred stationary bootstrap of whole months (mean
    block 6, 10,000 resamples, regression re-fitted in every resample): p = share with (alpha_b - alpha) >= alpha"""
    Z = np.column_stack([np.ones(len(X)), X])
    a = float(np.linalg.lstsq(Z, y, rcond=None)[0][0])
    idx = _stationary_idx(len(y), n, block, seed)
    Zb, yb = Z[idx], y[idx]
    ZtZ = np.einsum("nti,ntj->nij", Zb, Zb)
    Zty = np.einsum("nti,nt->ni", Zb, yb)
    ab = np.linalg.solve(ZtZ + 1e-12 * np.eye(Z.shape[1])[None], Zty[..., None])[:, 0, 0]
    return a, float(np.mean(ab - a >= a))


def sim_broad(E, rets, setname, dates, names, S=1, rng=None, cost_mult=1.0):
    """broad form (A14): at each quarter-end t the pass set, equal weight min(1/n, 2.5%) per name (R4 cap), the rest in
    the sector baskets of the names (in proportion to the names per sector; no name: the equal-weight eligible
    universe); bought at the month-end close of t, drifting until the next quarter-end; costs of the eq_ref model (10 /
    25 bp per side by size, baskets 10 bp). With rng: S random portfolios in which every name is replaced by a random
    eligible stock of its sector, kept while the name stays in the pass set and the substitute stays eligible in that
    sector (same names per sector, same holding spells). Returns monthly net returns (S x months) and, for S = 1, the
    sector-matched universe (A8 2f) and turnover."""
    T = len(dates)
    nsec = len(rets.sc)
    cap = CFG["cap"]
    cb, cs, bc = CFG["cost_big"] * cost_mult, CFG["cost_small"] * cost_mult, CFG["basket_cost"] * cost_mult
    by_t = {t: d for t, d in E.groupby("t")}
    secof, bigof, elig = {}, {}, {}
    for t, d in by_t.items():
        a = np.full(rets.P, -1, dtype=np.int64)
        a[d.pidx.to_numpy()] = d.sec.to_numpy()
        secof[t] = a
        b = np.zeros(rets.P, dtype=bool)
        b[d.pidx.to_numpy()[d.big.to_numpy()]] = True
        bigof[t] = b
        elig[t] = {s_: g.pidx.to_numpy() for s_, g in d.groupby("sec")}
    R_out, SM = [], []
    prev_keys = np.array([], dtype=np.int64)
    prev_sub = np.zeros((S, 0), dtype=np.int64)
    prev_wd = np.zeros((S, 0))
    prev_bd = np.zeros((S, nsec + 1))
    for qi, t in enumerate(dates):
        ti = rets.mi[t]
        k = min(3, rets.T - 1 - ti) if qi == T - 1 else rets.mi[dates[qi + 1]] - ti
        keys, secs = names[qi]
        n = len(keys)
        sa = secof[t]
        # substitutes
        if rng is None:
            sub = np.broadcast_to(keys, (S, n)).copy()
        else:
            sub = np.zeros((S, n), dtype=np.int64)
            pos = {kk: i for i, kk in enumerate(prev_keys.tolist())}
            for i, (kk, s_) in enumerate(zip(keys.tolist(), secs.tolist())):
                pool = elig[t].get(s_)
                draw = pool[rng.integers(0, len(pool), size=S)]
                if kk in pos:
                    old = prev_sub[:, pos[kk]]
                    keep = sa[old] == s_
                    sub[:, i] = np.where(keep, old, draw)
                else:
                    sub[:, i] = draw
        # targets
        b_new = np.zeros(nsec + 1)
        if n:
            w = min(1.0 / n, cap)
            rem = 1 - n * w
            cnt = np.bincount(secs, minlength=nsec).astype(float)
            b_new[:nsec] = rem * cnt / n
        else:
            w = 0.0
            b_new[nsec] = 1.0                                     # whole book in the equal-weight eligible universe
        # turnover and costs
        rate_new = np.where(bigof[t][sub], cb, cs) if n else np.zeros((S, 0))
        cost = np.zeros(S)
        pos = {kk: i for i, kk in enumerate(prev_keys.tolist())}
        matched_old = np.zeros(prev_sub.shape, dtype=bool)
        for i, kk in enumerate(keys.tolist()):
            if kk in pos:
                j = pos[kk]
                same = prev_sub[:, j] == sub[:, i]
                old_rate = np.where(bigof[t][prev_sub[:, j]] & (sa[prev_sub[:, j]] >= 0), cb, cs)
                cost += np.where(same, np.abs(w - prev_wd[:, j]) * rate_new[:, i],
                                 prev_wd[:, j] * old_rate + w * rate_new[:, i])
                matched_old[:, j] = True
            else:
                cost += w * rate_new[:, i]
        if prev_sub.shape[1]:
            old_rate = np.where(bigof[t][prev_sub] & (sa[prev_sub] >= 0), cb, cs)
            cost += (prev_wd * old_rate * (~matched_old)).sum(axis=1)
        cost += np.abs(b_new[None, :] - prev_bd).sum(axis=1) * bc
        # growth over the holding months
        if k <= 0:
            break
        G = rets.grow(sub, np.broadcast_to(secs, (S, n)), ti, k, setname) if n else np.zeros((S, 0, k))
        cols = np.arange(ti + 1, ti + 1 + k)
        Gb = np.exp(np.cumsum(rets.LS[setname][:, cols], axis=1))           # nsec x k
        Gu = np.cumprod(1 + rets.EW[setname][cols])
        GB = np.vstack([Gb, Gu[None, :]])                                    # (nsec + 1) x k
        Vn = w * G.sum(axis=1) if n else np.zeros((S, k))                    # S x k
        Vb = b_new @ GB                                                      # k
        V = (1 - cost)[:, None] * (Vn + Vb[None, :])
        prevV = np.concatenate([np.ones((S, 1)), V[:, :-1]], axis=1)
        R_out.append(V / prevV - 1)
        if S == 1:
            # sector-matched universe: sector weights at the start of each month
            Ws = np.zeros((nsec + 1, k))
            for j_ in range(k):
                gprev = np.ones(n) if j_ == 0 else G[0, :, j_ - 1]
                ws = np.bincount(secs, weights=w * gprev, minlength=nsec) if n else np.zeros(nsec)
                bp = b_new * (np.ones(nsec + 1) if j_ == 0 else GB[:, j_ - 1])
                tot = ws.sum() + bp.sum()
                Ws[:nsec, j_] = (ws + bp[:nsec]) / tot
                Ws[nsec, j_] = bp[nsec] / tot
            Sm = np.nan_to_num(rets.S[setname][:, cols])
            SM.append((Ws[:nsec] * Sm).sum(axis=0) + Ws[nsec] * rets.EW[setname][cols])
        end = V[:, -1] / (1 - cost)
        prev_wd = (w * G[:, :, -1]) / end[:, None] if n else np.zeros((S, 0))
        prev_bd = (b_new[None, :] * GB[:, -1][None, :]) / end[:, None]
        prev_keys, prev_sub = keys, sub
    R_ = np.concatenate(R_out, axis=1)
    return R_, (np.concatenate(SM) if S == 1 else None)


def c1_block(E, rets, spec, dates, book, held, out, res):
    """C1 = R5 tests 1-4 on the broad form (A10 item 5), check C"""
    setname = spec["set"]
    out("\n## C. Construction (A10 item 5)")
    out("### C1 broad form: all passers, equal weight min(1/n, 2.5%%) at each quarter-end (rest in the names' sector "
        "baskets), drifting between quarter-ends; eq_ref costs; %d..%d" % (CFG["ret0"], CFG["ret1"]))
    by_t = {t: d for t, d in E.groupby("t")}

    def names_for(drop=None):
        L = []
        for t in dates:
            d = by_t[t]
            d = d[d["pass"]]
            if drop is not None:
                d = d[[not drop(p, t) for p in d.permno]]
            L.append((d.pidx.to_numpy(), d.sec.to_numpy()))
        return L
    nm = names_for()
    net, secm = sim_broad(E, rets, setname, dates, nm)
    gross, _ = sim_broad(E, rets, setname, dates, nm, cost_mult=0.0)
    dbl, _ = sim_broad(E, rets, setname, dates, nm, cost_mult=2.0)
    ms = months(CFG["ret0"], CFG["ret1"])
    net, gross, dbl = net[0], gross[0], dbl[0]
    bk = book.reindex(ms).to_numpy(float)
    X = np.column_stack([bk, secm])
    ok = np.isfinite(X).all(axis=1) & np.isfinite(net)
    for lbl, s_, diff in (("pod net", net, 0), ("pod gross", gross, 0), ("sector-matched universe", secm, 0),
                          ("reference book (T001)", bk, 0), ("pod net minus sector-matched", net - secm, 1),
                          ("pod net minus reference book", net - bk, 1)):
        st = path_stats(s_[ok]) if not diff else None
        m_ = np.nanmean(s_[ok]) * 12
        se = nw_se(s_[ok]) * 12
        if st:
            out("%-28s ann %s  vol %s  worst fall %s  worst month %s" % (lbl, pct(st["ann"]), pct(np.std(s_[ok]) * math.sqrt(12)),
                                                                     pct(st["fall"]), pct(st["worst"])))
        else:
            out("%-28s mean %s a year (NW se %s)" % (lbl, pct(m_), pct(se)))
            for e0, e1, en in ERAS_C:
                mk = ok & (np.array(ms) >= e0) & (np.array(ms) <= e1)
                out("   era %s: mean %s a year" % (en, pct(np.nanmean(s_[mk]) * 12)))
    y = net[ok]
    a, p1 = alpha_boot(y, X[ok])
    b = ols_alpha(y, X[ok])
    add = y - X[ok] @ b[1:]
    out("added return (R5: intercept + residual of the regression on the reference book and the sector-matched universe;"
        " betas %.2f, %.2f): %s a year" % (b[1], b[2], pct(a * 12)))
    out("test 1: alpha > 0, centred stationary bootstrap of whole months (mean block %d, %d resamples, seed %d): p %s "
        "(Holm across the batch in the summary step)" % (BLOCK, NBOOT, SEED, num(p1, 4)))
    eok = True
    for e0, e1, en in ERAS_C:
        mk = (np.array(ms)[ok] >= e0) & (np.array(ms)[ok] <= e1)
        m_, se = add[mk].mean(), nw_se(add[mk])
        o = m_ >= -se
        eok &= bool(o)
        out("test 2 era %s: added %s a year, NW se %s -> %s" % (en, pct(m_ * 12), pct(se * 12), "ok" if o else "FAIL"))
    yd = dbl[ok]
    bd = ols_alpha(yd, X[ok])
    t3 = bd[0] > 0
    out("test 3: added return at doubled costs %s a year -> %s" % (pct(bd[0] * 12), "ok" if t3 else "FAIL"))
    rng = np.random.default_rng(SEED + 4)
    RR, _ = sim_broad(E, rets, setname, dates, nm, S=NRAND, rng=rng)
    Bb = ols_alpha(RR[:, ok].T, X[ok])
    ar = Bb[0]
    q95 = float(np.percentile(ar, 95))
    t4 = a > q95
    out("test 4: %d random portfolios (each name replaced by a random eligible stock of its sector, kept for the name's "
        "spell; same costs): their added return median %s, 95th percentile %s a year; pod %s -> %s" % (
            NRAND, pct(np.median(ar) * 12), pct(q95 * 12), pct(a * 12), "ok" if t4 else "FAIL"))
    out("check B: not applicable to a fixed screen")
    cc = None
    if spec["src"]:
        nmc = names_for(drop=lambda p, t: int(t) in set(held.get(int(p), np.array([])).tolist()))
        nc, _ = sim_broad(E, rets, setname, dates, nmc)
        ac = ols_alpha(nc[0][ok], X[ok])[0]
        cc = bool(np.sign(ac) == np.sign(a) and abs(ac) >= abs(a) / 2)
        out("check C: source investor's holdings of >= 1%% removed at the quarter-ends held: added %s a year (all %s) -> "
            "keeps sign and half: %s" % (pct(ac * 12), pct(a * 12), "yes" if cc else "NO"))
    res.update(c1_alpha=a * 12, c1_p=p1, c1_eras_ok=float(eok), c1_t3=float(t3), c1_t4=float(t4),
               c1_checkC=float(cc) if cc is not None else np.nan)
    r3 = r3_tail(net[ok], bk[ok], out, "broad form, net")
    sm = path_stats(secm[ok])
    po = path_stats(net[ok])
    out("paper portfolio vs the sector-matched universe (brief item 4): worst fall %s vs %s, worst month %s vs %s" % (
        pct(po["fall"]), pct(sm["fall"]), pct(po["worst"]), pct(sm["worst"])))
    res.update(r3=float(r3))
    return net, secm, ok


# ------------------------------------------------------------------------------------------------ C2 investor form
def inv_inputs(E, spec, dates):
    """per review date: passers in ranked order, sell set, quality (K1), sector and cost flags"""
    D = {}
    for t, d in E.groupby("t"):
        if t not in dates:
            continue
        pas = d[d["pass"]].copy()
        if spec["kind"] == "screen" and spec["recipe"] == "kantesaria_v2":
            # K1: thirds of the pass set by quality (best first), inside a third the P1 gap (largest first)
            tq = np.ceil(pas.rank_key1.rank(pct=True, method="first") * 3).fillna(1)
            pas = pas.assign(_a=-tq, _b=pas.rank_key2.fillna(-np.inf)).sort_values(["_a", "_b"], ascending=[True, False])
        else:
            pas = pas.sort_values(["rank_key1", "rank_key2"], ascending=[False, False], na_position="last")
        if spec["kind"] == "book":
            sell = set(d.pidx[~(d.sec_pct >= 1 - CFG["keep_frac"])].tolist())
        elif spec["recipe"] == "kantesaria_v2":
            bad = ~(d.f_B2 & d.f_B6 & d.f_A1 & d.f_A2 & d.f_A3 & d.f_A4 & d.f_A5)
            sell = set(d.pidx[bad].tolist())
        else:
            sell = set(d.pidx[(d.pv >= 0.90).fillna(False)].tolist())
        D[t] = dict(pas=pas.pidx.to_numpy(), sell=sell, elig=set(d.pidx.tolist()),
                    sec=dict(zip(d.pidx.tolist(), d.sec.tolist())), big=set(d.pidx[d.big].tolist()),
                    qual=dict(zip(d.pidx.tolist(), d.rank_key1.fillna(0.0).tolist())))
    return D


def sim_inv(rets, spec, dates, I, N, entry, cap, rng=None):
    """investor form (A10 5c-d with the recipe's SIZE and SELL parts, A14): reviews at quarter-ends, trades at the
    month-end close; sold when the stated sell rule fires (eligible names), when the stock leaves the data, or (KAN S3)
    swapped for a better-quality passer (at most 3 new names in any 12 months after the first formation); new names
    enter at `entry` of the book, funded from the filler first, then pro rata from the holdings; no rebalancing; above
    the cap trimmed (KAN: excess spread over the other holdings, A10 5d; NYG: to cash, recipe S3). rng: every purchase
    is drawn at random from the passers not held (C2 draws). Returns monthly net returns 2010-01 .. 2025-12."""
    setname = spec["set"]
    cb, cs, bc = CFG["cost_big"], CFG["cost_small"], CFG["basket_cost"]
    fcost = 0.0 if spec["filler"] == "cash" else bc
    book_kind = spec["kind"] == "book"
    hold = {}
    fil = 1.0
    buys = []
    first = True
    rets_out = []
    for qi, t in enumerate(dates):
        ti = rets.mi[t]
        k = (rets.mi[dates[qi + 1]] - ti) if qi + 1 < len(dates) else min(3, rets.T - 1 - ti)
        d = I[t]
        Vb = fil + sum(v for v, _ in hold.values())

        def rate(p):
            return cb if p in d["big"] else cs
        # exits: left the data; sell rule (eligible names; the book's rule also sells names no longer ranked)
        for p in list(hold):
            gone = not rets.has[p, ti]
            fire = (p in d["sell"]) or (book_kind and p not in d["elig"])
            if gone or fire:
                v, _ = hold.pop(p)
                fil += v * (1 - rate(p)) * (1 - fcost)

        def buy(p):
            nonlocal fil
            book = fil + sum(v for v, _ in hold.values())
            amt = entry * book
            take = min(fil, amt)
            fil -= take
            got = take * (1 - fcost)
            rest = amt - take
            if rest > 0 and hold:
                tot = sum(v for v, _ in hold.values())
                for q_ in hold:
                    cut = rest * hold[q_][0] / tot
                    hold[q_][0] -= cut
                    got += cut * (1 - rate(q_))
            hold[p] = [got * (1 - rate(p)), d["sec"].get(p, 0)]
            if not first:                                   # the cap starts after the first formation (KAN S3)
                buys.append(ti)

        def recent():
            return sum(1 for b in buys if b > ti - 12)
        cand = [p for p in d["pas"] if p not in hold]
        if rng is not None and cand:
            cand = list(rng.permutation(cand))
        slots = N - len(hold)
        allow = slots if (first or not spec.get("max_new")) else min(slots, max(spec["max_new"] - recent(), 0))
        for p in cand[:allow]:
            buy(p)
        cand = [p for p in cand if p not in hold]
        if spec.get("max_new") and len(hold) == N:          # KAN S3: swap the lowest-quality holding for a better passer
            q_ = d["qual"]
            while cand and recent() < spec["max_new"]:
                pmin = min(hold, key=lambda x: q_.get(x, 0.0))
                best = max(cand, key=lambda x: q_.get(x, 0.0))
                if not q_.get(best, 0.0) > q_.get(pmin, 0.0):
                    break
                v, _ = hold.pop(pmin)
                fil += v * (1 - rate(pmin)) * (1 - fcost)
                newp = best if rng is None else cand[int(rng.integers(0, len(cand)))]
                buy(newp)
                cand = [p for p in cand if p not in hold]
        first = False
        # cap
        book = fil + sum(v for v, _ in hold.values())
        for p in list(hold):
            v = hold[p][0]
            if v > cap * book:
                ex = v - cap * book
                hold[p][0] = cap * book
                got = ex * (1 - rate(p))
                others = [q_ for q_ in hold if q_ != p]
                if spec["trim"] == "spread" and others:
                    tot = sum(hold[q_][0] for q_ in others)
                    for q_ in others:
                        hold[q_][0] += got * hold[q_][0] / tot * (1 - rate(q_))
                else:
                    fil += got * (1 - fcost)
        if k <= 0:
            break
        cols = np.arange(ti + 1, ti + 1 + k)
        if spec["filler"] == "cash":
            gf = np.cumprod(1 + rets.rf[cols])
        elif spec["filler"] == "vw":
            gf = np.cumprod(1 + rets.VW[setname][cols])
        else:
            gf = np.cumprod(1 + rets.EW[setname][cols])
        ps = list(hold)
        if ps:
            G = rets.grow(np.array(ps), np.array([hold[p][1] for p in ps]), ti, k, setname)
            vals = np.array([hold[p][0] for p in ps])
            V = vals @ G + fil * gf
            for i, p in enumerate(ps):
                hold[p][0] = vals[i] * G[i, -1]
        else:
            V = fil * gf
        fil *= gf[-1]
        prev = np.concatenate([[Vb], V[:-1]])
        rets_out.append(V / prev - 1)
    return np.concatenate(rets_out)


def c2_block(E, rets, spec, dates, secm_bench, out, res, pod):
    """C2 investor form (A10 item 5): the ranked run, 1,000 random draws, the concentration curve"""
    I = inv_inputs(E, spec, dates)
    sb = path_stats(secm_bench)
    if spec["kind"] == "screen":
        N, entry, cap = spec["N"], spec["entry"], spec["cap"]
        out("\n### C2 investor form: %s; cap %s (%s)" % (spec["size_src"], pct(cap, 0), spec["cap_src"]))
        sells = ("KAN S1 (loss year B2, capex B6, excluded GICS A1-A4), S2 (acquisitions A5), S3 quality swap; at most 3 "
                 "new names in any 12 months, counting refills of slots S1/S2 emptied too (1.0.1, A14 item 13a), S4 never "
                 "on price; ranking K1 (quality thirds, then P1 gap)"
                 if spec["recipe"] == "kantesaria_v2" else
                 "NYG S1 (PV >= 0.90), S3 trim at 4%; S2 (EPS shortfall re-test) NOT IMPLEMENTED (needs the consensus of a "
                 "tracked fiscal year); ranking ascending PV, tie higher V10 + g")
        out("sell and rank rules run: " + sells)
        out("NOT RUN (A14 item 13a, review S2): the A10 item 4 line 'stated sell rule vs never selling vs the R4 rank rule'")
        rr = sim_inv(rets, spec, dates, I, N, entry, cap)
        st = path_stats(rr)
        out("ranked run: ann %s, worst fall %s, end wealth %.2f vs sector-matched universe of the broad form %.2f (ann "
            "%s, worst fall %s)" % (pct(st["ann"]), pct(st["fall"]), st["end"], sb["end"], pct(sb["ann"]), pct(sb["fall"])))
        rng = np.random.default_rng(SEED + 5)
        D_ = [path_stats(sim_inv(rets, spec, dates, I, N, entry, cap, rng=rng)) for _ in range(NDRAW)]
        ends = np.array([x["end"] for x in D_])
        falls = np.array([x["fall"] for x in D_])
        ahead = float((ends > sb["end"]).mean())
        deeper = float((falls < sb["fall"] - 0.15).mean())
        sound = ahead >= 0.60 and deeper <= 0.10
        helps = st["end"] > float(np.percentile(ends, 95))
        out("%d draws (each purchase drawn at random from the passers not held; same sell rules): ahead of the "
            "sector-matched universe at 2025-12 %s (bar 60%%), worst fall more than 15 points deeper %s (bar 10%%) -> "
            "'concentration sound at N = %d': %s" % (NDRAW, pct(ahead), pct(deeper), N, "yes" if sound else "no"))
        out("ranked run end wealth %.2f vs the draws' 95th percentile %.2f (median %.2f) -> 'the ranking helps': %s" % (
            st["end"], float(np.percentile(ends, 95)), float(np.median(ends)), "yes" if helps else "no"))
        res.update(c2_sound=float(sound), c2_helps=float(helps), c2_ahead=ahead, c2_deeper=deeper)
        caps = {n_: (spec["cap"] if spec["recipe"] == "kantesaria_v2" else 2.0 / n_) for n_ in CURVE_N}
    else:
        out("\n### C2 curve of the reference book's pass set (A10 item 13; descriptive): quarterly reviews, entry 1/N, "
            "sold when the inside-sector book percentile is below 0.8 or the stock is not ranked (A8 2b), cap 2.5/N, "
            "empty slots in the equal-weight eligible universe; benchmark = T001's sector-matched universe")
        caps = {n_: 2.5 / n_ for n_ in CURVE_N}
    out("concentration curve (%d draws per N; annual return and worst fall: median [10th, 90th percentile]); N is set "
        "by the recipe, never from this curve:" % NDRAW)
    for n_ in CURVE_N:
        rng = np.random.default_rng(SEED + 100 + n_)
        D_ = [path_stats(sim_inv(rets, spec, dates, I, n_, 1.0 / n_, caps[n_], rng=rng)) for _ in range(NDRAW)]
        an = np.array([x["ann"] for x in D_])
        fa = np.array([x["fall"] for x in D_])
        out("   N = %2d: ann %s [%s, %s]  worst fall %s [%s, %s]" % (
            n_, pct(np.median(an)), pct(np.percentile(an, 10)), pct(np.percentile(an, 90)), pct(np.median(fa)),
            pct(np.percentile(fa, 10)), pct(np.percentile(fa, 90))))
    out("   all passers = the broad form (C1)" if spec["kind"] == "screen" else
        "   all passers = the reference book itself (T001)")
    out(C2_WARN)


# --------------------------------------------------------------------------------------- A15: the last five years
REC0, REC1 = 202012, 202512        # formation at the 2020-12 close; months 2021-01 .. 2025-12
REC_FLAG = {36: 202212, 12: 202412}


def _years_line(lbl, r, ms, out):
    r = np.asarray(r, float)
    if not np.isfinite(r).all():
        out("%-46s not available for all %d months" % (lbl, len(ms)))
        return None
    st = path_stats(r)
    yy = np.array(ms) // 100
    ys = [float(np.prod(1 + r[yy == y]) - 1) for y in sorted(set(yy.tolist()))]
    out("%-46s %s | 100 -> %4.0f  %6s a year  worst fall %6s  worst month %6s" % (
        lbl, " ".join("%7s" % pct(v) for v in ys), 100 * st["end"], pct(st["ann"]), pct(st["fall"]), pct(st["worst"])))
    return st


def recent(load, out, pod="T003"):
    """A15: the screen followed from the 2020-12 close to 2025-12 as a fresh start (descriptive; no verdict)"""
    t0 = time.time()
    spec = PODS[pod]
    if spec["kind"] != "screen":
        out("recent: screens only")
        return
    out("%s  A15 the last five years (formation at the %d close, months %d..%d): %s %s" % (
        VERSION, REC0, ym_add(REC0, 1), REC1, pod, spec["name"]))
    out("labels: descriptive slice of %s (already run on 2010-2025); no verdict, no class change; the recipe was written "
        "in 2026-11 with sight of the investor's words and purchases to 2025, so this is NOT an out-of-sample test; "
        "accounts are Compustat as restated with the registered reporting lags" % pod)
    D, miss = load_inputs(load, pod, out)
    if D is None:
        out("PULLS INCOMPLETE (%s): nothing computed" % ", ".join(miss))
        return
    E, rets, q, agree = pod_panel(D, pod, out)
    setname = spec["set"]
    dates = [int(t) for t in sorted(E.t.unique()) if int(t) >= REC0]
    ms = months(ym_add(REC0, 1), REC1)
    idx = np.array([rets.mi[m] for m in ms])
    by_t = {t: d for t, d in E.groupby("t")}
    nm = []
    for t in dates:
        d = by_t[t]
        d = d[d["pass"]]
        nm.append((d.pidx.to_numpy(), d.sec.to_numpy()))
    sizes = [len(k) for k, _ in nm]
    allp = set()
    for k, _ in nm:
        allp |= set(k.tolist())
    newc = [len(set(nm[i][0].tolist()) - set(nm[i - 1][0].tolist())) for i in range(1, len(nm))]
    out("review dates %d (quarter-ends %d..%d); names passing per review: median %d (min %d, max %d); different names "
        "over the five years %d; names entering per review: median %d" % (
            len(dates), dates[0], dates[-1], int(np.median(sizes)), min(sizes), max(sizes), len(allp),
            int(np.median(newc)) if newc else 0))
    net, secm = sim_broad(E, rets, setname, dates, nm)
    net = net[0]
    if len(net) != len(ms):
        out("STOP: %d months simulated, %d expected" % (len(net), len(ms)))
        return
    I = inv_inputs(E, spec, dates)
    N, entry, cap = spec["N"], spec["entry"], spec["cap"]
    inv = sim_inv(rets, spec, dates, I, N, entry, cap)
    book = D["series"].copy()
    book["ym"] = pd.to_numeric(book.ym).astype(int)
    bk = pd.to_numeric(book.set_index("ym").book, errors="coerce").reindex(ms).to_numpy(float)
    f = D["ff"].copy()
    f["ym"] = [int(d.year * 100 + d.month) for d in pd.to_datetime(f.date)]
    f = f.drop_duplicates("ym").set_index("ym")
    mkt = (pd.to_numeric(f.mktrf, errors="coerce") + pd.to_numeric(f.rf, errors="coerce")).reindex(ms).to_numpy(float)
    vw, ew = rets.VW[setname][idx], rets.EW[setname][idx]
    out("\n## Portfolios by calendar year (net of the registered costs; total returns)")
    out("%-46s %s" % ("", " ".join("%7d" % y for y in sorted(set((np.array(ms) // 100).tolist())))))
    s_b = _years_line("broad form: all passers, equal weight", net, ms, out)
    try:                                   # plumbing check: the same months of the stored full run (2010 start)
        hs = load("hs_series_" + pod)
        hs["ym"] = pd.to_numeric(hs.ym).astype(int)
        full = pd.to_numeric(hs.set_index("ym").net, errors="coerce").reindex(ms).to_numpy(float)
        _years_line("  check: same months of the 2010-2025 run", full, ms, out)
        out("  check: largest monthly gap to the fresh start after its first quarter %.4f (expected 0: the broad form "
            "is reset every quarter-end)" % float(np.nanmax(np.abs(full[3:] - net[3:]))))
    except Exception:  # noqa: BLE001
        out("  check: stored full run hs_series_%s not available" % pod)
    s_i = _years_line("investor form: N = %d, ranked" % N, inv, ms, out)
    s_s = _years_line("sector-matched universe (same sectors)", secm, ms, out)
    _years_line("reference book (plain quant portfolio)", bk, ms, out)
    s_v = _years_line("eligible universe, value-weighted (market)", vw, ms, out)
    _years_line("eligible universe, equal weight", ew, ms, out)
    _years_line("FF market (all US stocks, value-weighted)", mkt, ms, out)
    yy = np.array(ms) // 100
    for lbl, a, b in (("broad form minus sector-matched", net, secm), ("broad form minus market (value-weighted)", net, vw),
                      ("investor form minus sector-matched", inv, secm), ("investor form minus market (value-weighted)", inv, vw)):
        dlt = a - b
        ya = sum(1 for y in sorted(set(yy.tolist())) if np.prod(1 + a[yy == y]) > np.prod(1 + b[yy == y]))
        out("%-46s mean %s a year (NW se %s); ahead in %d of %d years, %s of months" % (
            lbl, pct(dlt.mean() * 12), pct(nw_se(dlt) * 12), ya, len(set(yy.tolist())), pct(float((dlt > 0).mean()), 0)))
    # luck checks
    rng = np.random.default_rng(SEED + 15)
    RR, _ = sim_broad(E, rets, setname, dates, nm, S=NRAND, rng=rng)
    endr = np.prod(1 + RR, axis=1)
    out("\n## Luck checks")
    out("broad form against %d random portfolios (each name replaced by a random eligible stock of its sector, same "
        "holding spells and costs): end value 100 -> %.0f; random median %.0f, 5th-95th percentile %.0f-%.0f; the screen "
        "is ahead of %s of them" % (NRAND, 100 * s_b["end"], 100 * np.median(endr), 100 * np.percentile(endr, 5),
                                    100 * np.percentile(endr, 95), pct(float((endr < s_b["end"]).mean()), 0)))
    rng = np.random.default_rng(SEED + 16)
    dr = np.array([path_stats(sim_inv(rets, spec, dates, I, N, entry, cap, rng=rng))["end"] for _ in range(NDRAW)])
    out("investor form against %d draws (each purchase drawn at random from the passers not held; same sell rules): "
        "ranked run 100 -> %.0f; draws median %.0f, 5th-95th percentile %.0f-%.0f; ranked run ahead of %s of the draws; "
        "draws ahead of the sector-matched universe %s, ahead of the market %s" % (
            NDRAW, 100 * s_i["end"], 100 * np.median(dr), 100 * np.percentile(dr, 5), 100 * np.percentile(dr, 95),
            pct(float((dr < s_i["end"]).mean()), 0), pct(float((dr > s_s["end"]).mean()), 0),
            pct(float((dr > s_v["end"]).mean()), 0)))
    # winners
    out("\n## New names flagged in the window (first flags, A10 2c) against the matched placebo (%d sets)" % NPLACEBO)
    F = first_flags(E, spec["step"], spec["flag0"])
    chain = [(["cell"], 1), (["t", "gsector"], 1), (["t"], 1)]
    for H in (36, 12):
        Fh = F[(F.t >= REC0) & (F.t <= REC_FLAG[H])]
        ds = sorted(Fh.t.unique())
        if not len(ds):
            out("H = %d months: no first flag" % H)
            continue
        X = outcomes(E, rets, setname, H, ds)
        Fi = Fh.merge(X[["permno", "t"]].reset_index(), on=["permno", "t"], how="left").dropna(subset=["index"])
        rows = Fi["index"].to_numpy().astype(np.int64)
        if len(rows) < MIN_ERA:
            out("H = %d months: %d first flags (fewer than %d: not computed)" % (H, len(rows), MIN_ERA))
            continue
        codes = X.code.to_numpy()[rows]
        plac, _lv = placebo(X, rows, chain, NPLACEBO, SEED + H)
        w = wtest(codes, plac)
        ex = (X.R.to_numpy() - X.Rsec.to_numpy())[rows]
        out("H = %d months (flags %d..%d): n %d; winners (top fifth of their sector) %s, losers (bottom fifth) %s, net "
            "hit %s; placebo net hit mean %s sd %s; p %s" % (H, REC0, REC_FLAG[H], w["n"], pct(w["win"]), pct(w["lose"]),
                                                              pct(w["nhr"]), pct(w["pm"]), pct(w["psd"]), num(w["p"], 3)))
        bw = share_test(codes, plac, BITS["bigwin"], lower=False)
        bl = share_test(codes, plac, BITS["biglose"])
        out("   return over the %d months minus the sector's: mean %s, median %s, share ahead of the sector %s; big "
            "winners %s (placebo %s), big losers %s (placebo %s), lost half or more %s" % (
                H, pct(float(np.mean(ex))), pct(float(np.median(ex))), pct(float((ex > 0).mean()), 0), pct(bw[0]),
                pct(bw[1]), pct(bl[0]), pct(bl[1]), pct(float(((codes & BITS["perm"]) > 0).mean()))))
    out("\nnothing stored")
    out("done %.0f s" % (time.time() - t0))


# ------------------------------------------------------------------- A16: the whole record, read without the window
A16_SEL0 = 202101                  # roster rule v3 (A12 b) judged investors on 2021-2025: the selection window
A16_WIN = 60                       # rolling window, months
A16_FAC = ["mktrf", "smb", "hml", "rmw", "cma", "umd"]


def ols_nw(y, X, lags=6):
    """OLS of y on [1, X] with Newey-West (Bartlett) standard errors: coefficients, t statistics, R squared"""
    y = np.asarray(y, float)
    Z = np.column_stack([np.ones(len(y)), np.asarray(X, float)])
    b = np.linalg.lstsq(Z, y, rcond=None)[0]
    e = y - Z @ b
    G = Z * e[:, None]
    S = G.T @ G
    for l in range(1, min(lags, len(y) - 1) + 1):
        w = 1.0 - l / (lags + 1.0)
        C = G[l:].T @ G[:-l]
        S += w * (C + C.T)
    A = np.linalg.pinv(Z.T @ Z)
    V = A @ S @ A
    se = np.sqrt(np.maximum(np.diag(V), 0))
    tss = float(((y - y.mean()) ** 2).sum())
    return b, b / np.where(se > 0, se, np.nan), (1 - float((e ** 2).sum()) / tss) if tss > 0 else float("nan")


def _ann(r):
    r = np.asarray(r, float)
    return float(np.prod(1 + r) ** (12.0 / len(r)) - 1)


def audit(load, out, pod="T003"):
    """A16: the whole 2010-2025 record of a screen read without picking a window (descriptive; no verdict)"""
    t0 = time.time()
    spec = PODS[pod]
    if spec["kind"] != "screen":
        out("audit: screens only")
        return
    out("%s  A16 the whole record without the window (%d..%d): %s %s" % (VERSION, CFG["ret0"], CFG["ret1"], pod, spec["name"]))
    out("labels: descriptive re-reading of %s (already run); no new trial, no verdict, no class change; the recipe was "
        "written in 2026-11 with sight of the investor's words and purchases to 2025 (every month here is a backcast); "
        "accounts are Compustat as restated with the registered reporting lags" % pod)
    D, miss = load_inputs(load, pod, out)
    if D is None:
        out("PULLS INCOMPLETE (%s): nothing computed" % ", ".join(miss))
        return
    try:
        hs = load("hs_series_" + pod)
    except Exception:  # noqa: BLE001
        out("STOP: hs_series_%s (the stored registered run) is not on WRDS" % pod)
        return
    E, rets, q, agree = pod_panel(D, pod, out)
    setname = spec["set"]
    ms = months(CFG["ret0"], CFG["ret1"])
    hs["ym"] = pd.to_numeric(hs.ym).astype(int)
    hs = hs.drop_duplicates("ym").set_index("ym")
    net = pd.to_numeric(hs.net, errors="coerce").reindex(ms).to_numpy(float)
    secm = pd.to_numeric(hs.secm, errors="coerce").reindex(ms).to_numpy(float)
    if not (np.isfinite(net).all() and np.isfinite(secm).all()):
        out("STOP: the stored run does not cover %d..%d" % (ms[0], ms[-1]))
        return
    dates = sorted(E.t.unique())
    I = inv_inputs(E, spec, dates)
    N, entry, cap = spec["N"], spec["entry"], spec["cap"]
    inv = np.asarray(sim_inv(rets, spec, dates, I, N, entry, cap), float)
    if len(inv) != len(ms):
        out("STOP: investor form has %d months, %d expected" % (len(inv), len(ms)))
        return
    idx = np.array([rets.mi[m] for m in ms])
    vw, ew = rets.VW[setname][idx], rets.EW[setname][idx]
    book = D["series"].copy()
    book["ym"] = pd.to_numeric(book.ym).astype(int)
    bk = pd.to_numeric(book.drop_duplicates("ym").set_index("ym").book, errors="coerce").reindex(ms).to_numpy(float)
    f = D["ff"].copy()
    f["ym"] = [int(d.year * 100 + d.month) for d in pd.to_datetime(f.date)]
    f = f.drop_duplicates("ym").set_index("ym")
    F = np.column_stack([pd.to_numeric(f[c], errors="coerce").reindex(ms).to_numpy(float) for c in A16_FAC])
    rf = pd.to_numeric(f.rf, errors="coerce").reindex(ms).to_numpy(float)
    mkt = F[:, 0] + rf
    ffok = bool(np.isfinite(F).all() and np.isfinite(rf).all())
    bkok = bool(np.isfinite(bk).all())
    out("months %d; factors complete: %s; reference book complete: %s" % (len(ms), ffok, bkok))
    yy = np.array(ms) // 100
    years = sorted(set(yy.tolist()))
    S = [("broad", "broad form: all passers, equal weight", net), ("inv", "investor form: N = %d, ranked" % N, inv),
         ("secm", "sector-matched universe (same sectors)", secm), ("book", "reference book (plain quant portfolio)", bk),
         ("vw", "eligible universe, value-weighted", vw), ("ew", "eligible universe, equal weight", ew),
         ("mkt", "FF market (all US stocks, value-weighted)", mkt)]
    js = {"pod": pod, "name": spec["name"], "years": years, "series": {}, "N": N}
    out("\n## 1. Every calendar year (net of the registered costs; total returns)")
    half = len(years) // 2
    for part in (years[:half], years[half:]):
        out("%-46s %s" % ("", " ".join("%7d" % y for y in part)))
        for key, lbl, r in S:
            if not np.isfinite(r).all():
                out("%-46s not available for all months" % lbl)
                continue
            out("%-46s %s" % (lbl, " ".join("%7s" % pct(float(np.prod(1 + r[yy == y]) - 1)) for y in part)))
    out("%-46s %8s %8s %9s %9s %8s" % ("whole period", "100 ->", "a year", "worst fall", "worst mo", "Sharpe"))
    for key, lbl, r in S:
        if not np.isfinite(r).all():
            continue
        st = path_stats(r)
        ex = r - rf if ffok else r
        sh = float(ex.mean() / ex.std(ddof=1) * np.sqrt(12)) if ex.std(ddof=1) > 0 else float("nan")
        out("%-46s %8.0f %8s %9s %9s %8s" % (lbl, 100 * st["end"], pct(st["ann"]), pct(st["fall"]), pct(st["worst"]), num(sh, 2)))
        js["series"][key] = {"y": [round(float(np.prod(1 + r[yy == y]) - 1), 4) for y in years],
                             "end": round(100 * st["end"], 1), "ann": round(st["ann"], 4), "fall": round(st["fall"], 4),
                             "worst": round(st["worst"], 4), "sharpe": round(sh, 3) if np.isfinite(sh) else None}
    bench = [("mkt", "the market (FF)", mkt, ffok), ("secm", "the sector-matched universe", secm, True),
             ("book", "the reference book", bk, bkok)]
    forms = [("broad", "broad form", net), ("inv", "investor form", inv)]
    js["years_ahead"], js["roll"], js["split"], js["alpha"] = {}, {}, {}, {}
    out("\n## 2. Calendar years ahead")
    for fk, fl, a in forms:
        for bkey, bl, b, ok in bench:
            if not ok:
                continue
            ya = int(sum(1 for y in years if np.prod(1 + a[yy == y]) > np.prod(1 + b[yy == y])))
            js["years_ahead"][fk + "_" + bkey] = [ya, len(years)]
            out("%-14s ahead of %-30s in %2d of %d years" % (fl, bl, ya, len(years)))
    nwin = len(ms) - A16_WIN + 1
    out("\n## 3. Every rolling %d-month window (%d overlapping windows = about %d separate ones; the last is %d..%d)" % (
        A16_WIN, nwin, len(ms) // A16_WIN, ms[-A16_WIN], ms[-1]))
    for fk, fl, a in forms:
        for bkey, bl, b, ok in bench:
            if not ok:
                continue
            g = np.array([_ann(a[i:i + A16_WIN]) - _ann(b[i:i + A16_WIN]) for i in range(nwin)])
            place = int((g > g[-1]).sum()) + 1
            js["roll"][fk + "_" + bkey] = {"ahead": round(float((g > 0).mean()), 3), "median": round(float(np.median(g)), 4),
                                           "worst": round(float(g.min()), 4), "best": round(float(g.max()), 4),
                                           "last": round(float(g[-1]), 4), "last_place": place, "n": nwin}
            out("%-14s vs %-30s ahead in %s of windows; gap a year: median %s, worst %s, best %s; the last window %s = "
                "place %d of %d (1 = best)" % (fl, bl, pct(float((g > 0).mean()), 0), pct(float(np.median(g))),
                                               pct(float(g.min())), pct(float(g.max())), pct(float(g[-1])), place, nwin))
    out("\n## 4. Before and inside the window the investors were chosen on (roster rule A12 b: 2021-2025)")
    pre = np.array(ms) < A16_SEL0
    thm = np.array(ms) > spec["thesis"] if spec.get("thesis") else np.zeros(len(ms), bool)
    for fk, fl, a in forms:
        for bkey, bl, b, ok in bench:
            if not ok:
                continue
            d = a - b
            row = {}
            for nm_, mk in (("before", pre), ("inside", ~pre), ("after_thesis", thm)):
                if mk.sum() >= 6:
                    row[nm_] = [round(float(d[mk].mean() * 12), 4), round(float(nw_se(d[mk]) * 12), 4), int(mk.sum())]
            js["split"][fk + "_" + bkey] = row
            out("%-14s minus %-30s %d..%d: %s a year (NW se %s, %d months); %d..%d: %s a year (NW se %s, %d months)%s" % (
                fl, bl, ms[0], ym_add(A16_SEL0, -1), pct(row["before"][0]), pct(row["before"][1]), row["before"][2],
                A16_SEL0, ms[-1], pct(row["inside"][0]), pct(row["inside"][1]), row["inside"][2],
                ("; after the thesis date %s: %s a year (NW se %s, %d months)" % (
                    spec.get("thesis_txt", ""), pct(row["after_thesis"][0]), pct(row["after_thesis"][1]),
                    row["after_thesis"][2])) if "after_thesis" in row else "; months after the thesis date: fewer than 6"))
    out("\n## 5. What is left after the six Fama-French factors (market, size, value, profitability, investment, momentum)")
    if not ffok:
        out("factors incomplete: not computed")
    else:
        out("%-30s %-10s %9s %6s  %s  %5s" % ("series", "months", "alpha/yr", "t", "betas " + " ".join("%5s" % c for c in A16_FAC), "R2"))
        per = [("all", np.ones(len(ms), bool)), ("before", pre), ("inside", ~pre)]
        for key, lbl, r in [("broad", "broad form", net), ("inv", "investor form", inv),
                            ("secm", "sector-matched universe", secm), ("book", "reference book", bk),
                            ("broad_secm", "broad minus sector-matched", net - secm + rf),
                            ("inv_secm", "investor minus sector-matched", inv - secm + rf)]:
            if not np.isfinite(r).all():
                continue
            for pn, mk in per:
                b, tt, r2 = ols_nw((r - rf)[mk], F[mk])
                js["alpha"][key + "_" + pn] = {"a": round(float(b[0] * 12), 4), "t": round(float(tt[0]), 2),
                                               "b": [round(float(x), 2) for x in b[1:]], "r2": round(float(r2), 3),
                                               "n": int(mk.sum())}
                out("%-30s %-10s %9s %6s  %s  %5s" % (lbl, "%s %d" % (pn, int(mk.sum())), pct(float(b[0] * 12)),
                                                     num(float(tt[0]), 2), "      " + " ".join("%5.2f" % x for x in b[1:]),
                                                     num(float(r2), 2)))
    out("\nJSON " + json.dumps(js, sort_keys=True))
    out("\nnothing stored")
    out("done %.0f s" % (time.time() - t0))


# ------------------------------------------------------------------------------------------------------------ run
def run_pod(load, save, out, pod="T002"):
    t0 = time.time()
    spec = PODS[pod]
    out("%s  history scorecard v1 (plan v0.5 section 7; V04_REGISTRATION A10, A14): %s %s" % (VERSION, pod, spec["name"]))
    out("labels: " + "; ".join(spec["labels"]))
    D, miss = load_inputs(load, pod, out)
    if D is None:
        out("PULLS INCOMPLETE (%s): nothing computed" % ", ".join(miss))
        return
    E, rets, q, agree = pod_panel(D, pod, out)
    res = {"pod": pod}
    for k, v in agree.items():
        res["agree_" + k] = v
    held = held_set(D["conv"], spec["src"])
    F = first_flags(E, spec["step"], spec["flag0"])
    # business measure prepared once (gvkey at t from the panel)
    ugv = E[["permno", "t", "gvkey"]].dropna(subset=["gvkey"]).drop_duplicates(["permno", "t"]).copy()
    ugv["gvkey"] = ugv.gvkey.astype(str)
    Q = q[["gvkey", "avail_key", "datadate", "ebit_ttm", "atq0"]].copy()
    Q["gvkey"] = Q.gvkey.astype(str)
    Q = Q.sort_values("avail_key")

    def busf(X):
        bm = business_measure(X, ugv, Q)
        X2 = X.assign(bm=bm.to_numpy())
        pr = X2.groupby(["t", "gsector"]).bm.rank(pct=True)
        has = X2.bm.notna()
        win, lose = (pr > 0.8) & has, (pr <= 0.2) & has
        pw = (X2.code.to_numpy() & BITS["win"]) > 0
        ctx = float(pw[win.to_numpy()].mean()) if win.any() else np.nan
        return dict(has=has, win=win, lose=lose, ctx=ctx)
    w_block(E, rets, F, spec, held, busf, out, res)
    book = D["series"].copy()
    book["ym"] = pd.to_numeric(book.ym).astype(int)
    book = book.set_index("ym")
    if spec["kind"] == "book":
        out("R3 tail: pointer to T001 (BATCH0_REFERENCE_BOOK_2026-11-22.md: the book's own worst fall and worst month "
            "against its sector-matched universe); nothing recomputed")
        out("\n## C. Construction")
        out("C1 for the book itself = T001 (already logged; BATCH0_REFERENCE_BOOK_2026-11-22.md); nothing recomputed")
        dates = [t for t in quarter_ends(Q0, Q1) if t in set(E.t)]
        sec_b = book.reindex(months(CFG["ret0"], CFG["ret1"])).secm.to_numpy(float)
        c2_block(E, rets, spec, dates, np.nan_to_num(sec_b), out, res, pod)
    else:
        dates = sorted(E.t.unique())
        net, secm, ok = c1_block(E, rets, spec, dates, pd.to_numeric(book.book, errors="coerce"), held, out, res)
        c2_block(E, rets, spec, dates, secm, out, res, pod)
        save("hs_series_" + pod, pd.DataFrame({"ym": months(CFG["ret0"], CFG["ret1"]), "net": net, "secm": secm}))
    save("hs_flags_" + pod, F)
    save("hs_res_" + pod, pd.DataFrame({"key": list(res), "val": [str(v) for v in res.values()]}))
    out("\nstored on WRDS: hs_res_%s (the decision numbers), hs_flags_%s%s" % (
        pod, pod, "" if spec["kind"] == "book" else ", hs_series_" + pod))
    out("done %.0f s" % (time.time() - t0))


def _holm(ps):
    """Holm step-down at HOLM: {key: rejected}"""
    items = sorted(ps.items(), key=lambda kv: kv[1] if np.isfinite(kv[1]) else np.inf)  # 1.0.1 (review S4)
    m = len(items)
    rej, go = {}, True
    for i, (k, p) in enumerate(items):
        thr = HOLM / (m - i)
        go = go and (np.isfinite(p) and p <= thr)
        rej[k] = go
    return rej


def summary(load, save, out):
    out("%s  history scorecard v1: summary (Holm %.3f across the pods of each batch; A14)" % (VERSION, HOLM))
    R = {}
    for pod in PODS:
        try:
            d = load("hs_res_" + pod)
        except Exception:  # noqa: BLE001
            out("%s: no result stored (step not run)" % pod)
            continue
        v = {}
        for k, x in zip(d.key.astype(str), d.val.astype(str)):
            try:
                v[k] = float(x)
            except ValueError:
                v[k] = x
        R[pod] = v
    batches = {}
    for pod, v in R.items():
        batches.setdefault(PODS[pod]["batch"], []).append(pod)
    rows = []
    for b, pods in batches.items():
        w1 = _holm({p: R[p].get("w1_p", np.nan) for p in pods})
        t1 = _holm({p: R[p].get("c1_p", np.nan) for p in pods if np.isfinite(R[p].get("c1_p", np.nan))})
        out("\nbatch %s (%d pod%s; Holm thresholds %s)" % (b, len(pods), "s" if len(pods) > 1 else "",
                                                           ", ".join("%.4f" % (HOLM / (len(pods) - i)) for i in range(len(pods)))))
        for p in pods:
            v = R[p]
            n_ok = v.get("w1_n", 0) >= MIN_FLAGS
            e_ok = v.get("w1_eras_ok", 0) == 1.0
            W1 = bool(w1.get(p) and n_ok and e_ok)
            lab = []
            if W1:
                lab.append("W1")
            if (v.get("w2_p", 1) <= 0.05 and v.get("w2_n", v.get("w1_n", 0)) >= MIN_FLAGS
                    and v.get("w2_eras_ok", 0) == 1.0):  # 1.0.1 (review S1): own label, as A10
                lab.append("beyond the reference book")
            if v.get("early_p", 1) <= 0.05 and v.get("early_n", 0) >= MIN_FLAGS and v.get("early_eras_ok", 0) == 1.0:
                lab.append("finds them early")
            if v.get("r1_p", 1) <= 0.05:
                lab.append("R1")
            c1 = bool(t1.get(p)) and v.get("c1_eras_ok", 0) == 1.0 and v.get("c1_t3", 0) == 1.0 and v.get("c1_t4", 0) == 1.0

            def okf(k_):
                x = v.get(k_, np.nan)
                return "-" if not (isinstance(x, float) and np.isfinite(x)) else ("ok" if x == 1.0 else "FAIL")
            c1_txt = "not run" if not np.isfinite(v.get("c1_p", np.nan)) else ("passes" if c1 else "not passed")
            out("%s: W1 p %s (n %d, eras %s) -> %s; C1 test 1 p %s, tests 2 / 3 / 4 %s / %s / %s -> %s; R1 p %s; R3 %s; "
                "check C on W %s, on C1 %s" % (
                    p, num(v.get("w1_p"), 4), int(v.get("w1_n", 0)), "ok" if e_ok else "NO",
                    "passes" if W1 else "not passed", num(v.get("c1_p"), 4), okf("c1_eras_ok"), okf("c1_t3"),
                    okf("c1_t4"), c1_txt, num(v.get("r1_p"), 4), okf("r3"), okf("w_checkC"), okf("c1_checkC")))
            if PODS[p]["kind"] == "book":
                out("   %s: no verdict, no class (the bar every pod is shown against); labels it would carry: %s" % (
                    p, ", ".join(lab) or "none"))
                cls = "no class (bar)"
            else:
                inc = (v.get("w1_p", 1) <= 0.05) or (v.get("c1_t4", 0) == 1.0)
                cls = "Incubator" if inc else "Shelved"
                out("   %s labels earned on history: %s. Winner list and Portfolio need check B (not applicable to a fixed "
                    "screen: fewer than 20 control pods) -> capped; class: %s (Incubator = W1 placebo p <= 0.05 unadjusted "
                    "or C1 test 4 passed; plan v0.5 section 7: no class above Incubator on history)" % (
                        p, ", ".join(lab) or "none", cls))
            rows.append(dict(pod=p, batch=b, w1_p=v.get("w1_p"), w1=W1, c1=c1, labels="; ".join(lab), cls=cls))
    save("hs_summary", pd.DataFrame(rows))
    out("\nstored on WRDS: hs_summary")
