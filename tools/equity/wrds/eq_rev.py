"""eq_rev (runs on WRDS Cloud): purchase study (V04_REGISTRATION.md addendum A19; spec
docs/research/equity/purchases/PURCHASE_STUDY_SPEC_v1.md). Seal-exempt job 13 `purchase_study`
(tools/equity/seal_exempt.json, SEAL_LOG.md, TRIAL_LOG.md entry T005 written before the first run).

What the roster bought (13F), what each stock's screening measures were at the quarter-end before the purchase
quarter, and how the purchase turned out against matched stocks (same quarter-end, GICS sector and size fifth).
Exploratory and descriptive: it adopts no screen and labels nothing 'shown' (spec section 8).

pull(sql, save, load, out, budget=N)   stores rev_s34 (13F first versions of the listed filers), rev_fac (CRSP
                                       quarter-end price and share factor of every common line) and rev_names
                                       (CRSP names and tickers, for the user's own file only); checks that the
                                       stored ref_* / rc_* data sets of eq_ref / eq_recall are there
report(load, save, out, part=k)        builds everything (same numbers in every part: fixed seeds) and prints part k:
                                       1 plumbing, coverage and the pooled tables; 2.. the roster investors in the
                                       order of the input list (BLOCK investors per part): T1 activity, T2 profile
                                       and winners, T3 outcomes, T4 look-alike score, T5 style and selection.
                                       Counts, shares, medians, means, intervals and p-values only: no company, no
                                       identifier, no row
positions(load, save, out)             stores one row per purchase with company name, ticker, measures and outcomes
                                       on WRDS as eq_rev_positions (the user's own file; exported by a separate job
                                       to the user's PC, never read by Claude); prints counts only

Seal-exempt modules may import no lib module, so the engine parts needed here are COPIED unchanged from the reviewed
modules (the smoke test checks that each copy equals its source): from eq_recall 1.2.1 ym_add, ym_end, keynorm,
to_bool, cusip8, quarterly_table, recall_quarter_measures, recall_quarter_measures2, annual_table, price_direction,
_ibes_match; from eq_ref 1.1.0 account_measures; from eq_score 1.2.0 months, quarter_ends, nw_se, _cut_date,
_cut_ym, ibes_revision, class Rets. Everything else is new and is described in the spec.

Dates. 13F quarter-ends 2009-12 .. 2025-12; purchase quarters q 2010-03 .. 2025-12; measures at q - 3 months;
outcomes over months after q (or after q + 2 months, or after q + 3 months for stocks that are not purchases), never
past 2025-12. Every input is cut at 2025-12-31 on load. A measure at quarter-end t uses prices up to t, accounts
announced by t and estimates dated by t; the smoke test re-computes the measures with every input cut at an earlier
date and requires the same numbers.

1.0.0 (2026-12-10): first version.
1.0.1 (2026-12-15): corrections of the independent check (purchases/CHECK_EQ_REV_1.0.0.md; A19 item 11), made
before report() ran on any real data. M1: the count of looks adds the control pool's tries. M2: when any cell of a
sector and date is small, the whole sector at that date is one matched group (the groups are a partition, so 'the
other stocks of its sector' needs all of them together). S1: 'filed' and 'held the quarter before' are read from the
13F rows themselves, before a CRSP price is required (a holding without a quarter-end price for one quarter is not a
new position afterwards and its spell is not closed); the count of flags this changes is printed. S2: quarters in
which one of an investor's filer numbers starts or stops beside another are printed, and no new position or addition
is counted in a start quarter. S3: unchanged and recorded (a weighted family with no measure present counts as the
peer median, zero); the share of look-alikes it touches is printed. S4: 'while held' uses the place inside the
matched group like every other window (beat, winner, loser). N5: the lift interval's limit is printed. N6: the user's
file separates 'still held at the last filing' from a spell that breaks off. N9: the share factor's direction is
read from the data like the price factor's. Also: a 13F row without a CUSIP matches no share line. pull() is
unchanged.

1.1.0 (2026-12-22, V04_REGISTRATION A20 item 4; registered before it ran): one function added, industries(), for
the verified-criteria step: per investor the share of his profile-set purchases by GICS sector, industry group and
industry beside the stock set's own shares (early and late purchases apart), and the quartiles of the purchases'
raw measure values and of their places. Counts and shares only: no return, no company, no row; a cell of fewer
than 3 purchases is not printed. pull(), report() and positions() are unchanged (the header line prints 1.1.0).
"""
import json
import math
import time

import numpy as np
import pandas as pd

# >>> FROZEN INPUT
CFG = json.loads("{\"y0\": 2007, \"y1\": 2025, \"top_b\": 3000, \"min_price_b\": 1.0, \"top_r3\": 1500, \"min_price_r3\": 5.0, \"min_dv_r3\": 2000000.0, \"stale_days\": 270, \"q_lag_days\": 45, \"ibes_tol_days\": 35}")
INVESTORS = json.loads("[{\"name\": \"William Harnisch\", \"group\": \"roster\", \"mgrnos\": [10678], \"note\": \"Peconic Partners\"}, {\"name\": \"Val Zlatev\", \"group\": \"roster\", \"mgrnos\": [7142], \"note\": \"Analog Century; files from 2020-12\"}, {\"name\": \"Paul Singer\", \"group\": \"roster\", \"mgrnos\": [78988], \"note\": \"Elliott; the 13F is the US-listed long part of a multi-strategy book\"}, {\"name\": \"Nathaniel August\", \"group\": \"roster\", \"mgrnos\": [13534], \"note\": \"Mangrove Partners; files from 2012-12\"}, {\"name\": \"Stan Druckenmiller\", \"group\": \"roster\", \"mgrnos\": [13021, 23704], \"note\": \"Duquesne Capital to 2010-12, family office from 2011-12, no filing in between\"}, {\"name\": \"Bob Robotti\", \"group\": \"roster\", \"mgrnos\": [10247], \"note\": \"Robotti & Co\"}, {\"name\": \"Glenn Greenberg\", \"group\": \"roster\", \"mgrnos\": [16080], \"note\": \"Brave Warrior\"}, {\"name\": \"Murray Stahl\", \"group\": \"roster\", \"mgrnos\": [44850, 49373], \"note\": \"Horizon Kinetics, firm-wide; two filers summed (Kinetics to 2018-12), some holdings may be counted in both\"}, {\"name\": \"Alex Sacerdote\", \"group\": \"roster\", \"mgrnos\": [11405], \"note\": \"Whale Rock\"}, {\"name\": \"Bill Nygren and Alex Fitch\", \"group\": \"roster\", \"mgrnos\": [43485], \"note\": \"Harris Associates, firm-wide\"}, {\"name\": \"Dev Kantesaria\", \"group\": \"roster\", \"mgrnos\": [14460], \"note\": \"Valley Forge; files from 2016-12\"}, {\"name\": \"Li Lu\", \"group\": \"roster\", \"mgrnos\": [14546], \"note\": \"Himalaya; files from 2016-12\"}, {\"name\": \"Chris Hohn\", \"group\": \"roster\", \"mgrnos\": [11194], \"note\": \"TCI\"}, {\"name\": \"Cliff Sosin\", \"group\": \"roster\", \"mgrnos\": [21801], \"note\": \"CAS; files from 2017-12\"}, {\"name\": \"Derek Pilecki\", \"group\": \"roster\", \"mgrnos\": [8799], \"note\": \"Gator; files from 2014-12 with gaps\"}, {\"name\": \"Robert Vinall\", \"group\": \"roster\", \"mgrnos\": [26263], \"note\": \"RV Capital; files from 2018-12; much of the fund is outside the US\"}, {\"name\": \"Warren Buffett\", \"group\": \"control\", \"mgrnos\": [8350], \"note\": \"Berkshire Hathaway\"}, {\"name\": \"Henry Ellenbogen\", \"group\": \"control\", \"mgrnos\": [9442], \"note\": \"Durable; files from 2019-12\"}, {\"name\": \"Jim Chanos\", \"group\": \"control\", \"mgrnos\": [12867], \"note\": \"Kynikos; the long book of a short seller, 2011-03 to 2023-09\"}, {\"name\": \"John Lennon\", \"group\": \"control\", \"mgrnos\": [9090], \"note\": \"Pleasant Lake; files from 2014-12\"}, {\"name\": \"Peter Keefe\", \"group\": \"control\", \"mgrnos\": [5300], \"note\": \"Avenir\"}, {\"name\": \"Arnold Van Den Berg\", \"group\": \"control\", \"mgrnos\": [15095], \"note\": \"Century Management\"}]")
CONV_V2 = json.loads("{\"Dev Kantesaria\": [12, 31], \"Chris Hohn\": [72, 82], \"Glenn Greenberg\": [135, 97], \"Val Zlatev\": [46, 115], \"Derek Pilecki\": [189, 128], \"Bill Nygren and Alex Fitch\": [492, 955], \"Alex Sacerdote\": [589, 329], \"Bob Robotti\": [347, 238], \"Li Lu\": [10, 7], \"Warren Buffett\": [134, 118], \"Henry Ellenbogen\": [189, 219], \"Jim Chanos\": [121, 64], \"John Lennon\": [276, 128], \"Peter Keefe\": [190, 178], \"Arnold Van Den Berg\": [681, 481]}")
# <<< FROZEN INPUT

VERSION = "eq_rev-1.1.0"
COM = ("securitytype = 'EQTY' and securitysubtype = 'COM' and sharetype = 'NS' and primaryexch in ('N','A','Q')")

# registered constants (A19; spec v1)
SEAL_YM, SEAL_DATE = 202512, pd.Timestamp("2025-12-31")
Q0, Q1 = 200912, 202512            # 13F quarter-ends read
P0, P1 = 201003, 202512            # purchase quarters
FIT_END, CHECK_START = 201612, 201803
NPLACEBO, NBOOT, SEED = 2000, 2000, 20261210
MIN_N, MIN_PROFILE, MIN_HALF = 20, 40, 10
MIN_GROUP, MIN_GMEAS = 10, 5       # other stocks a cell needs; stocks with the measure a matched group needs
NEW1_W = 0.01
W_MIN, W_SE, TOP = 0.10, 0.36, 0.8  # W_SE / sqrt(n) = standard error of a median of n places (1.2533 x 0.29)
GATE = {"lift": 2.0, "lo": 1.25}
POOL_MIN = {"roster": 4, "control": 3}
BLOCK = 4                           # roster investors per report part
ANN_LAG_DAYS, ANN_STALE_DAYS = 90, 550
FUNDA_COLS = ["revt", "ni", "epsfx", "epspx", "oiadp", "oibdp", "capx", "oancf", "stkco", "aqc", "at", "intan", "dltt",
              "dlc", "che", "csho", "cshfd", "ajex"]
FQX_COLS = ["capxy", "oibdpq", "intanq", "stkcoq", "stkcoy"]
FQX2_COLS = ["cshfdq", "ppentq", "dvpsxq"]
FUNDA2_COLS = ["seq", "mib", "txt", "pi"]
SEC_YEARS = list(range(2009, 2026))
MEAS = [("ey", "value"), ("fcfy", "value"), ("ep", "value"), ("fep", "value"), ("bp", "value"), ("sp", "value"),
        ("dy", "value"),
        ("roe", "quality"), ("roc", "quality"), ("gm", "quality"), ("opm", "quality"), ("fcfm", "quality"),
        ("acc", "quality"), ("pio", "quality"),
        ("s01", "stability"), ("s02", "stability"),
        ("sg", "growth"), ("gr3", "growth"), ("g02", "growth"), ("dgm", "growth"), ("dopm", "growth"),
        ("e04", "growth"), ("ltg", "growth"),
        ("lev", "capital"), ("b01", "capital"), ("c04q", "capital"), ("c01", "capital"), ("ag", "capital"),
        ("mom", "price"), ("p02", "price"), ("p03", "price"), ("r36", "price"), ("vol", "price"),
        ("rev", "attention"), ("nown", "attention"), ("n1", "attention"),
        ("size", "size")]
KEYS = [k for k, _ in MEAS]
FAM = dict(MEAS)
SCORE_FAMS = ["value", "quality", "stability", "growth", "capital", "price", "attention"]   # size is matched, not scored
SCORE_KEYS = [k for k, f in MEAS if f in SCORE_FAMS]
# outcome windows: name -> (months after the quarter-end at which the window starts, length in months)
OUTC = {"3": (0, 3), "12": (0, 12), "36": (0, 36), "12f": (2, 12), "36f": (2, 36), "12L": (3, 12), "36L": (3, 36)}
ERAS = [(201003, 201412, "2010-14"), (201503, 201912, "2015-19"), (202003, 202412, "2020-24")]
SECTOR_NAMES = {"10": "Energy", "15": "Materials", "20": "Industrials", "25": "Consumer discretionary",
                "30": "Consumer staples", "35": "Health care", "40": "Financials", "45": "Information technology",
                "50": "Communication services", "55": "Utilities", "60": "Real estate"}
LIMITS = ("Limits: accounts are Compustat figures as restated today, dated by the announcement date (P6); 13F shows "
          "US-listed long positions at quarter-ends; rule v3 chose these investors on their 2011-2025 holdings "
          "returns, so nothing here is out of sample; matched stocks remove sector and size, not style.")


# ----------------------------------------------------------------------------------------------------------- pulls
def _needed():
    return (["ref_msf", "ref_link", "ref_fq", "ref_gics", "ref_ibes", "ref_names", "ref_ff", "rc_funda", "rc_funda2",
             "rc_fqx", "rc_fqx2", "rc_ibes2", "rc_ibes2u", "rev_s34", "rev_fac", "rev_names"]
            + ["ref_dv_%d" % y for y in range(CFG["y0"] + 1, CFG["y1"] + 1)]
            + ["rc_s34sec_%d" % y for y in SEC_YEARS])


def pull(sql, save, load, out, budget=3000):
    t0 = time.time()

    def have(name):
        try:
            load(name)
            return True
        except Exception:  # noqa: BLE001
            return False

    def step(name, fn):
        if have(name):
            return
        if time.time() - t0 > budget:
            out("budget reached before %s" % name)
            return
        try:
            df = fn()
            save(name, df)
            out("%-14s rows %9d  cols %2d  %5.0f s" % (name, len(df), df.shape[1], time.time() - t0))
        except Exception as e:  # noqa: BLE001
            out("%-14s FAILED: %s" % (name, str(e)[:300]))

    out("%s pull" % VERSION)
    ids = sorted({int(m) for r in INVESTORS for m in r["mgrnos"]})

    def s34():
        cols = [str(c).lower() for c in sql("select * from tfn.s34 limit 1").columns]
        px = ", max(prc)::float8 as px34" if "prc" in cols else ""
        return sql("select mgrno, rdate, cusip, sum(shares)::float8 as sh%s from tfn.s34 where fdate = rdate and "
                   "rdate between '%s' and '%s' and mgrno in (%s) and shares > 0 group by mgrno, rdate, cusip"
                   % (px, "%d-%02d-31" % (Q0 // 100, Q0 % 100), "%d-%02d-31" % (Q1 // 100, Q1 % 100),
                      ",".join(map(str, ids))))
    step("rev_s34", s34)

    def fac():
        cols = [str(c).lower() for c in sql("select * from crsp.msf_v2 limit 1").columns]
        f = next((c for c in ("mthcumfacshr", "cumfacshr", "cfacshr") if c in cols), None)
        return sql("select permno, yyyymm, abs(mthprc)::float8 as px%s from crsp.msf_v2 where mod(yyyymm, 100) in "
                   "(3, 6, 9, 12) and yyyymm between %d and %d and %s"
                   % ((", %s::float8 as fac" % f) if f else "", Q0, Q1, COM))
    step("rev_fac", fac)

    def names():
        cols = [str(c).lower() for c in sql("select * from crsp.stocknames_v2 limit 1").columns]
        nm = next((c for c in ("issuernm", "comnam", "securitynm") if c in cols), None)
        tk = "ticker" if "ticker" in cols else None
        return sql("select distinct permno, %s as ticker, %s as name, namedt, coalesce(nameenddt, date '2099-12-31') "
                   "as nend from crsp.stocknames_v2" % (tk or "null::text", nm or "null::text"))
    step("rev_names", names)
    left = [n for n in _needed() if not have(n)]
    out("ALL PULLS COMPLETE" if not left else "left for the next run, or stored data set missing: %s" % ", ".join(left))


# ------------------------------------------------------------------- helpers and engine parts (copied unchanged)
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


def cusip8(s):
    """1.1.0: CUSIP as 8 characters (a CUSIP read back as a number loses its leading zeros)"""
    return s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(8)


def _cut_date(df, col):
    d = pd.to_datetime(df[col], errors="coerce")
    keep = ~(d > SEAL_DATE)
    return df[keep.values].copy(), int((~keep).sum())


def _cut_ym(df, col):
    v = pd.to_numeric(df[col], errors="coerce")
    keep = ~(v > SEAL_YM)
    return df[keep.values].copy(), int((~keep).sum())


def quarterly_table(fq):
    """copied from eq_ref 1.1.0 (unchanged): one row per gvkey-quarter with TTM flows, balances, year-ago values"""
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
    num = ["saleq", "cogsq", "oiadpq", "niq", "oancfy", "atq", "ceqq", "cheq", "dlcq", "dlttq", "pstkq", "mibq",
           "actq", "lctq", "cshoq", "ajexq"]
    for c in num:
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
    """measures from one quarter row (vectorised); money in Compustat millions"""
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
    # descriptive extras (say-do tables only; not in the reference book)
    m["gm"] = (q.gp_ttm / q.sale_ttm).where(q.sale_ttm > 0)
    m["opm"] = (q.oiadp_ttm / q.sale_ttm).where(q.sale_ttm > 0)
    m["sg"] = (q.sale_ttm / q.sale_ttm_l4 - 1).where(q.sale_ttm_l4 > 0)
    m["ag"] = (q.atq / q.atq_l4 - 1).where(q.atq_l4 > 0)
    m["lev"] = (m.netdebt / q.atq).where((q.atq > 0) & m.netdebt_ok)
    return m


def recall_quarter_measures(q):
    """recipe inputs from the quarterly table (TTM = four consecutive quarters, as eq_ref): capex (capxy year to date,
    differenced inside the fiscal year), share-based pay (stkcoq one quarter; else stkcoy differenced), EBITDA
    (oibdpq), tangible assets (atq - intanq, now and four quarters earlier), net debt for B01 (dlcq + dlttq - cheq)"""
    f = q
    for c in FQX_COLS:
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
    m = pd.DataFrame(index=f.index)
    m["rq_sale_ttm"] = f.sale_ttm
    m["rq_cfo_ttm"] = f.cfo_ttm
    m["rq_capx_ttm"] = ttm("rq_capq")
    m["rq_sbc_ttm"] = ttm("rq_sbcq")
    m["rq_oibdp_ttm"] = ttm("oibdpq")
    m["rq_tang"] = f.atq - f.intanq
    m["rq_tang_l4"] = lag("atq", 4) - lag("intanq", 4)
    m["rq_nd"] = f.dlcq.fillna(0) + f.dlttq.fillna(0) - f.cheq.fillna(0)
    m["rq_nd_ok"] = f[["dlcq", "dlttq", "cheq"]].notna().any(axis=1)
    return m


def recall_quarter_measures2(f):
    """1.1.0: quarterly inputs of the other recipes (TTM flows from quarterly_table; lags need consecutive fiscal
    quarters): 3-year revenue growth (DRU B1), gross margin and its change over 4 quarters (ZLA B3a, B3b), diluted
    shares against 12 quarters before (STA C04), tangible book per share growth with dividends (PIL B2), dividends per
    share of the last 4 quarters on the latest quarter's share basis (NYG V10), revenue and revenue per diluted share
    growth over 12 quarters (NYG A2), Greenblatt return on capital (LIL Q02), operating margin against the median of
    its last 20 quarters (LIL A2), net income TTM, tangible equity"""
    for c in FQX2_COLS:
        f[c] = pd.to_numeric(f[c], errors="coerce") if c in f.columns else np.nan
    g = f.groupby("gvkey", sort=False)

    def lagk(s, k):
        return s.groupby(f.gvkey, sort=False).shift(k).where(g.qi.shift(k) == f.qi - k)

    m = pd.DataFrame(index=f.index)
    sale = f.sale_ttm
    s12 = lagk(sale, 12)
    ratio = (sale / s12).where(s12 > 0)
    m["rq_gr3"] = (np.sign(ratio) * np.abs(ratio) ** (1.0 / 3) - 1).where(ratio > 0, -1.0).where(ratio.notna())
    m["rq_gr1"] = (sale / f.sale_ttm_l4 - 1).where(f.sale_ttm_l4 > 0)
    m["rq_saleg12"] = (sale / s12 - 1).where(s12 > 0)
    gm = (f.gp_ttm / sale).where(sale > 0)
    m["rq_gm"] = gm
    m["rq_dgm"] = gm - (f.gp_ttm_l4 / f.sale_ttm_l4).where(f.sale_ttm_l4 > 0)
    shd = f.cshfdq * f.ajexq
    shd12 = lagk(shd, 12)
    m["rq_c04q"] = (shd / shd12).where(shd12 > 0)
    rps = (sale / shd).where(shd > 0)
    rps12 = lagk(rps, 12)
    m["rq_rpsg"] = (rps / rps12 - 1).where(rps12 > 0)
    tbv = f.ceqq - f.intanq
    shs = f.cshoq * f.ajexq
    tbvps = (tbv / shs).where(shs > 0)
    tb12 = lagk(tbvps, 12)
    dpsa = f.dvpsxq.fillna(0) / f.ajexq.where(f.ajexq > 0)       # no dividend reported = 0; latest-basis per share
    d12 = sum(lagk(dpsa, k) for k in range(12))
    m["rq_tbg"] = ((tbvps + d12) / tb12 - 1).where(tb12 > 0)
    m["rq_dps4q"] = f.ajexq * sum(lagk(dpsa, k) for k in range(4))  # on the share basis of the latest quarter
    den = f.actq - f.cheq.fillna(0) - f.lctq + f.dlcq.fillna(0) + f.ppentq
    m["rq_q02"] = (f.oiadp_ttm / den).where(den > 0)
    opm = (f.oiadp_ttm / sale).where(sale > 0)
    O = pd.concat([lagk(opm, k) for k in range(20)], axis=1)
    m["rq_opmdev"] = opm - O.median(axis=1).where(O.notna().sum(axis=1) >= 12)
    m["rq_ni_ttm"] = f.ni_ttm
    m["rq_tbv"] = tbv
    return m


def annual_table(fa):
    """one row per gvkey-fiscal year with the recipe's history measures (lags require consecutive fiscal years)"""
    a = fa.copy()
    a["gvkey"] = keynorm(a.gvkey)
    a["datadate"] = pd.to_datetime(a.datadate).astype("datetime64[ns]")
    a["fyear"] = pd.to_numeric(a.fyear, errors="coerce")
    for c in FUNDA_COLS:
        a[c] = pd.to_numeric(a[c], errors="coerce") if c in a.columns else np.nan
    for c in FUNDA2_COLS:  # 1.1.0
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
    ok = a.revt.notna() & a.ni.notna()
    cont = ok & lag(ok.astype(float), 1).eq(1.0)
    seg = (~cont).cumsum()
    m["fy_run"] = (a.groupby(seg).cumcount() + 1).where(ok, 0)                    # B1
    ni_l = [lag("ni", k) for k in range(10)]
    N = pd.concat(ni_l, axis=1)
    m["s01"] = (N < 0).sum(axis=1).where(N.notna().all(axis=1))                   # S01 (B2)
    m["g01"] = cagr(a.revt, lag("revt", 5), 5)                                    # G01 (B3)
    eps = a.epsfx.where(a.epsfx.notna(), a.epspx)
    eps_adj = (eps / a.ajex).where(a.ajex > 0)
    m["g02"] = cagr(eps_adj, lag(eps_adj, 5), 5)                                  # G02 (B3)
    rev_l = [lag("revt", k) for k in range(10)]
    gr = pd.concat([(rev_l[k] / rev_l[k + 1] - 1).where(rev_l[k + 1] > 0) for k in range(9)], axis=1)
    m["s03"] = gr.std(axis=1, ddof=0).where(gr.notna().all(axis=1))               # S03 (B4): 9 growth rates, 10 FY
    opm = (a.oiadp / a.revt).where(a.revt > 0)
    m["g06"] = opm - lag(opm, 3)                                                  # G06 (B5)
    O = pd.concat([lag(opm, k) for k in range(10)], axis=1)
    m["s02"] = O.std(axis=1, ddof=0).where(O.notna().all(axis=1))                 # S02 (B8)
    sh = a.cshfd.where(a.cshfd.notna(), a.csho) * a.ajex
    sh_l3 = lag(sh, 3)
    m["c04"] = (sh / sh_l3).where(sh_l3 > 0)                                      # C04 (B9)
    A = pd.concat([lag("aqc", k) for k in range(3)], axis=1)
    C = pd.concat([lag("oancf", k) for k in range(3)], axis=1)
    cfo3 = C.sum(axis=1).where(C.notna().all(axis=1))
    m["c06"] = (A.fillna(0).sum(axis=1) / cfo3).where(cfo3 > 0)                   # C06 (A5), missing aqc = none
    m["c06_strict"] = m.c06.where(A.notna().all(axis=1))
    m["aqc_filled"] = A.isna().any(axis=1) & cfo3.gt(0)
    m["sbc_ann"] = a.stkco
    # 1.1.0: kantesaria_v2 (B5 on 5 fiscal years, B13 grid 3 / 5 / 9, A5 on two 3-year windows)
    m["g06_5"] = opm - lag(opm, 5)
    m["g06_9"] = opm - lag(opm, 9)
    m["c06_prev"] = lag(m.c06, 3)
    m["c06_strict_prev"] = lag(m.c06_strict, 3)
    # 1.1.0: hohn_v1 S04* = years of the last 10 with Q01 > 15% (or Q01 denominator <= 0 and EBIT > 0). Q01 = EBIT x
    # (1 - income tax / pre-tax income) / average over the year of (total equity incl. minorities + total debt - cash);
    # tax rate missing when pre-tax income <= 0; missing debt / cash / minorities = 0; equity missing = Q01 missing
    den = a.seq + a.mib.fillna(0) + a.dltt.fillna(0) + a.dlc.fillna(0) - a.che.fillna(0)
    avg = (den + lag(den, 1)) / 2
    tax = (a.txt / a.pi).where(a.pi > 0)
    q01 = (a.oiadp * (1 - tax) / avg).where(avg > 0)
    yok = (((avg > 0) & (q01 > 0.15)) | ((avg <= 0) & (a.oiadp > 0))).astype(float)
    Y = pd.concat([lag(yok, k) for k in range(10)], axis=1)
    m["s04star"] = Y.sum(axis=1).where(Y.notna().all(axis=1))
    m["q01_ann"] = q01
    # 1.2.0: hohn_v2 B1 = median of the 10 yearly Q01 values (denominator <= 0: +inf if EBIT > 0, else -inf; Q01
    # missing otherwise: -inf); all 10 consecutive fiscal years present; +inf / -inf as +-1e9 (a 5th / 6th pair of
    # -inf and +inf gives 0, at or below 15%)
    yv = q01.where(avg > 0)
    yv = yv.where(~(avg <= 0), np.where(a.oiadp > 0, 1e9, -1e9)).fillna(-1e9)
    V = pd.concat([lag(yv, k) for k in range(10)], axis=1)
    m["q01_med10"] = V.median(axis=1).where(V.notna().all(axis=1))
    return m


def price_direction(msf, out):
    """copied from eq_ref 1.1.0 ibes_revision (unchanged logic): CRSP price factor direction from AAPL's 2020-08 split"""
    a = msf[(msf.permno == 14593) & msf.yyyymm.isin([202007, 202009])].set_index("yyyymm").cfpr
    s = 1.0
    if len(a) == 2 and a.loc[202007] > 0:
        s = 1.0 if a.loc[202009] / a.loc[202007] > 1 else -1.0
        out("CRSP price factor direction check: %+d" % s)  # 1.0.1: no company or value printed
    else:
        out("AAPL factor check not available; direction +1 assumed")
    return s


def _ibes_match(ib, names, E, fpis):
    """1.1.0 matching (moved here in 1.1.1, unchanged): by CUSIP through CRSP names, latest statistic within 35 days
    before t, per fpi"""
    ib = ib.copy()
    if "curcode" in ib:
        ib = ib[ib.curcode.astype(str).str.upper().isin(["USD", "NONE", "NAN"])]
    ib["statpers"] = pd.to_datetime(ib.statpers)
    ib["fpedats"] = pd.to_datetime(ib.fpedats, errors="coerce")
    ib["fpi"] = ib.fpi.astype(str).str.replace(r"\.0$", "", regex=True)
    nm = names.copy()
    nm["namedt"], nm["nend"] = pd.to_datetime(nm.namedt), pd.to_datetime(nm.nend)
    ib["cusip"], nm["cusip"] = cusip8(ib.cusip), cusip8(nm.cusip)
    x = ib.merge(nm, on="cusip", how="inner")
    x = x[(x.statpers >= x.namedt) & (x.statpers <= x.nend)].sort_values(["permno", "fpi", "statpers"])
    x = x.drop_duplicates(["permno", "fpi", "statpers"], keep="last")
    ends = pd.to_datetime([ym_end(int(v)) for v in E.yyyymm]).values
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


# ----------------------------------------------------------------------------------------------- inputs and seal
def load_inputs(load, out):
    """loads the stored data sets and cuts every one at 2025-12-31 (SEAL) before anything else reads it; joins the
    extra quarterly and annual items as eq_recall 1.2.1 load_inputs (left joins: no row added or dropped)"""
    D, miss = {}, []
    for n in _needed():
        try:
            D[n] = load(n)
        except Exception:  # noqa: BLE001
            miss.append(n)
    if miss:
        return None, miss
    dropped = 0
    for n in list(D):
        df = D[n]
        for col, kind in (("yyyymm", "ym"), ("datadate", "d"), ("statpers", "d"), ("date", "d"), ("rdate", "d")):
            if col in df.columns:
                df, k = (_cut_ym if kind == "ym" else _cut_date)(df, col)
                dropped += k
        D[n] = df
    out("seal: every input cut at 2025-12-31 on load (%d rows dated later dropped unread)" % dropped)
    B = {"msf": D["ref_msf"], "link": D["ref_link"], "gics": D["ref_gics"], "ibes": D["ref_ibes"],
         "names": D["ref_names"], "ff": D["ref_ff"], "ibes2": D["rc_ibes2"], "ibes2u": D["rc_ibes2u"],
         "s34": D["rev_s34"], "fac": D["rev_fac"], "cnames": D["rev_names"]}
    B["dv"] = pd.concat([D["ref_dv_%d" % y] for y in range(CFG["y0"] + 1, CFG["y1"] + 1)], ignore_index=True)
    B["s34sec"] = pd.concat([D["rc_s34sec_%d" % y] for y in SEC_YEARS], ignore_index=True)
    fq, fx, fx2 = D["ref_fq"].copy(), D["rc_fqx"].copy(), D["rc_fqx2"].copy()
    for f_ in (fq, fx, fx2):
        f_["gvkey"] = keynorm(f_.gvkey)
        f_["datadate"] = pd.to_datetime(f_.datadate)
        for c in ("fyearq", "fqtr"):
            f_[c] = pd.to_numeric(f_[c], errors="coerce")
    k = ["gvkey", "datadate", "fyearq", "fqtr"]
    fx = fx.sort_values(["gvkey", "datadate"]).drop_duplicates(k, keep="last")
    fx2 = fx2.sort_values(["gvkey", "datadate"]).drop_duplicates(k, keep="last")
    fq = fq.merge(fx[k + [c for c in FQX_COLS if c in fx.columns]], on=k, how="left")
    B["fq"] = fq.merge(fx2[k + [c for c in FQX2_COLS if c in fx2.columns]], on=k, how="left")
    fa, fa2 = D["rc_funda"].copy(), D["rc_funda2"].copy()
    for f_ in (fa, fa2):
        f_["gvkey"] = keynorm(f_.gvkey)
        f_["datadate"] = pd.to_datetime(f_.datadate)
        f_["fyear"] = pd.to_numeric(f_.fyear, errors="coerce")
    ka = ["gvkey", "datadate", "fyear"]
    fa2 = fa2.sort_values(["gvkey", "datadate"]).drop_duplicates(ka, keep="last")
    B["funda"] = fa.merge(fa2[ka + [c for c in FUNDA2_COLS if c in fa2.columns]], on=ka, how="left")
    return B, []


# --------------------------------------------------------------------------------------------------------- panel
def base_panel(D, out):
    """monthly lines of US-incorporated common shares with market value, momentum, liquidity and size rank; the stock
    set B (3,000 largest, price >= $1) and the R3 flag; gvkey and GICS at each month-end. Modelled on eq_score 1.2.0
    build_panel (same link, GICS and momentum code); the set is wider and no industry is excluded."""
    msf = D["msf"].copy()
    for c in ("permno", "permco", "yyyymm", "ret", "prc", "shrout", "cfpr"):
        msf[c] = pd.to_numeric(msf[c], errors="coerce")
    msf = msf.dropna(subset=["permno", "yyyymm"])
    msf["permno"], msf["yyyymm"] = msf.permno.astype(int), msf.yyyymm.astype(int)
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
    for c in ("permno", "yyyymm", "mdv"):
        dv[c] = pd.to_numeric(dv[c], errors="coerce")
    dv = dv.dropna(subset=["permno", "yyyymm"]).sort_values(["permno", "yyyymm"])
    dv["mi"] = (dv.yyyymm // 100) * 12 + dv.yyyymm % 100 - 1
    gd = dv.groupby("permno", sort=False)
    a = [dv.mdv] + [gd.mdv.shift(k).where(gd.mi.shift(k) == dv.mi - k) for k in (1, 2)]
    dv["mdv3"] = pd.concat(a, axis=1).median(axis=1, skipna=True)
    msf = msf.merge(dv[["permno", "yyyymm", "mdv3"]], on=["permno", "yyyymm"], how="left")
    msf["size_rank"] = msf.groupby("yyyymm").mcap.rank(ascending=False, method="first")
    u = msf[(msf.size_rank <= CFG["top_b"]) & (msf.yyyymm >= ym_add(Q0, -3)) & (msf.yyyymm <= SEAL_YM)].copy()
    u["in_univ"] = u.prc >= CFG["min_price_b"]
    u["in_r3"] = (u.size_rank <= CFG["top_r3"]) & (u.prc >= CFG["min_price_r3"]) & (u.mdv3 >= CFG["min_dv_r3"])
    u["excluded"] = False                      # no house exclusion in this study (class Rets reads the column)
    u["t_end"] = u.yyyymm.map({int(x): ym_end(int(x)) for x in u.yyyymm.unique()})
    lk = D["link"].copy()
    lk["gvkey"] = keynorm(lk.gvkey)
    lk["permno"] = pd.to_numeric(lk.permno, errors="coerce")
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
    u = u.merge(y[["permno", "yyyymm", "gsector"]], on=["permno", "yyyymm"], how="left")
    u["gsector"] = u.gsector.astype(str).str.replace(r"\.0$", "", regex=True).replace({"nan": np.nan, "None": np.nan})
    s = price_direction(msf, out)
    out("GICS source: %s; stock-set months %d..%d; lines per month: median %d" % (
        src, int(u.yyyymm.min()), int(u.yyyymm.max()), int(u.groupby("yyyymm").size().median())))
    return u, msf, s


def price_panel(msf, s):
    """per line-month, from the line's own prices and returns up to that month (modelled on eq_recall 1.2.1
    price_measures / price_measures2): p03 = split-adjusted close / highest month-end close of the twelve months
    t-11 .. t, minus 1 (0 at a new high);
    p02 = compound return of months t-5 .. t-1 (at least 4 of the 5); vol = standard deviation of the monthly returns
    of months t-11 .. t (at least 9 of the 12)"""
    m = msf[["permno", "yyyymm", "mi", "ret", "prc", "cfpr"]].copy()
    m = m.sort_values(["permno", "mi"]).reset_index(drop=True)
    m["padj"] = m.prc * np.power(m.cfpr.where(m.cfpr > 0), s)
    hi = m.padj.copy()
    pc = m.padj.notna().astype(int)
    acc = pd.Series(0.0, index=m.index)
    rc = pd.Series(0, index=m.index)
    W = [m.ret]
    for k in range(1, 12):
        ok = (m.permno.shift(k) == m.permno) & (m.mi.shift(k) == m.mi - k)
        v = m.padj.shift(k).where(ok)
        hi = np.fmax(hi, v)
        pc = pc + v.notna().astype(int)
        rv = m.ret.shift(k).where(ok)
        W.append(rv)
        if k <= 5:
            acc = acc + np.log1p(rv.clip(lower=-0.9999)).fillna(0.0)
            rc = rc + rv.notna().astype(int)
    W = pd.concat(W, axis=1)
    m["p03"] = (m.padj / hi - 1).where((pc >= 9) & m.padj.notna() & (hi > 0))
    m["p02"] = np.expm1(acc).where(rc >= 4)
    m["vol"] = W.std(axis=1, ddof=1).where(W.notna().sum(axis=1) >= 9)
    return m[["permno", "yyyymm", "p03", "p02", "vol"]]


def nown_at(D, E):
    """number of 13F filers holding the stock at the quarter-end three months before t (reports filed by t)"""
    sec = D["s34sec"].copy()
    sec["rdate"] = pd.to_datetime(sec.rdate)
    nm = D["names"].copy()
    nm["namedt"], nm["nend"] = pd.to_datetime(nm.namedt), pd.to_datetime(nm.nend)
    sec["cusip"], nm["cusip"] = cusip8(sec.cusip), cusip8(nm.cusip)
    x = sec.merge(nm, on="cusip", how="inner")
    x = x[(x.rdate >= x.namedt) & (x.rdate <= x.nend)]
    x["ym"] = x.rdate.dt.year * 100 + x.rdate.dt.month
    x["nmgr"] = pd.to_numeric(x.nmgr, errors="coerce")
    g = x.groupby(["permno", "ym"], as_index=False).nmgr.max()
    k = pd.DataFrame({"permno": E.permno.values, "ym": [ym_add(int(v), -3) for v in E.yyyymm]})
    return k.merge(g, on=["permno", "ym"], how="left").nmgr.to_numpy(float)


def measure_panel(D, u, msf, s, rets, out):
    """stocks of B at each quarter-end t with the 37 measures (known at t), their places inside the sector (p_), the
    matched group, the group median place (c_) and the place against the group (r_)"""
    qe = quarter_ends(Q0, Q1)
    E = u[u.yyyymm.isin(qe) & u.in_univ & u.gsector.notna()].copy().reset_index(drop=True)
    E["t"] = E.yyyymm
    # quarterly accounts announced by t (as eq_score 1.2.0 build_panel)
    q = quarterly_table(D["fq"])
    q = pd.concat([q[["gvkey", "datadate", "avail"]], account_measures(q), recall_quarter_measures(q),
                   recall_quarter_measures2(q)], axis=1).dropna(subset=["avail"])
    q = q[q.avail <= SEAL_DATE].sort_values("avail").rename(columns={"avail": "avail_key"})
    left = E[["permno", "yyyymm", "t_end", "gvkey"]].dropna(subset=["gvkey"]).sort_values("t_end")
    left = left.rename(columns={"t_end": "avail_key"})
    left["gvkey"], q["gvkey"] = left.gvkey.astype(str), q.gvkey.astype(str)
    left["avail_key"] = left.avail_key.astype("datetime64[ns]")
    q["avail_key"] = q.avail_key.astype("datetime64[ns]")
    q["datadate"] = q.datadate.astype("datetime64[ns]")
    out("account join: %d of %d stock-quarters have a gvkey; %d keys in the quarterly table, %d shared" % (
        len(left), len(E), q.gvkey.nunique(), len(set(left.gvkey) & set(q.gvkey))))
    j = pd.merge_asof(left, q, on="avail_key", by="gvkey", direction="backward")
    j = j[(j.avail_key - j.datadate).dt.days <= CFG["stale_days"]]
    E = E.merge(j.drop(columns=["avail_key", "gvkey"]), on=["permno", "yyyymm"], how="left")
    # annual accounts known at t (as eq_recall 1.2.1 recall_panel)
    A = annual_table(D["funda"])
    A = A[A.avail <= SEAL_DATE].sort_values("avail")
    A["avail"] = A.avail.astype("datetime64[ns]")
    A["gvkey"] = A.gvkey.astype(str)
    left = E[["permno", "yyyymm", "t_end", "gvkey"]].dropna(subset=["gvkey"]).rename(columns={"t_end": "avail"})
    left["avail"] = left.avail.astype("datetime64[ns]")
    left["gvkey"] = left.gvkey.astype(str)
    left = left.sort_values("avail")
    j = pd.merge_asof(left, A.rename(columns={"datadate": "fy_datadate"}), on="avail", by="gvkey", direction="backward")
    j = j[(j.avail - j.fy_datadate).dt.days <= ANN_STALE_DAYS]
    E = E.merge(j[["permno", "yyyymm", "s01", "s02", "g02", "g06"]], on=["permno", "yyyymm"], how="left")
    # prices
    pm = price_panel(msf, s)
    E = E.merge(pm, on=["permno", "yyyymm"], how="left")
    pidx = rets.pi.reindex(E.permno.to_numpy()).to_numpy()
    ti = E.t.map(rets.mi).to_numpy()
    okp = ~np.isnan(pidx) & ~pd.isna(ti)
    r36 = np.full(len(E), np.nan)
    if okp.any():
        r36[okp] = rets.past(pidx[okp].astype(int), np.asarray(ti[okp], dtype=int), 36)
    E["r36"] = r36
    # estimates (as eq_recall 1.2.1 ibes2_at: FY1, FY2 and long-term growth dated within 35 days before t)
    res = _ibes_match(D["ibes2"], D["names"], E, ("1", "2", "0"))
    E["fy1"] = res["1"].meanest.to_numpy(float)
    E["n1"] = pd.to_numeric(res["1"].numest, errors="coerce").to_numpy(float)
    E["fy2"] = res["2"].meanest.to_numpy(float)
    E["ltg"] = res["0"].meanest.to_numpy(float) / 100.0
    last = D["msf"].sort_values("yyyymm").groupby("permno").cfpr.last()       # split factor only, no return
    cf_last = E.permno.map(last).to_numpy(float)
    cf = msf[["permno", "yyyymm", "cfpr"]]
    cf_t = E[["permno", "yyyymm"]].merge(cf, on=["permno", "yyyymm"], how="left").cfpr.to_numpy(float)
    padj = E.prc.to_numpy(float) * np.power(cf_t / cf_last, s)
    padj[~np.isfinite(padj) | (padj <= 0)] = np.nan
    u_ = D["ibes2u"]
    if u_ is not None and "unreadable" not in u_.columns:
        ru = _ibes_match(u_, D["names"], E, ("1", "2"))
        fy1b, px_ib, basis = ru["1"].meanest.to_numpy(float), E.prc.where(E.prc > 0).to_numpy(float), "unadjusted"
    else:
        fy1b, px_ib, basis = E.fy1.to_numpy(float), padj, "provisional (split basis)"
    E["fep"] = fy1b / px_ib
    E["e04"] = (E.fy2 / E.fy1 - 1).where(E.fy1 > 0)
    E["rev"] = ibes_revision(D, E, msf, s)
    E["nown"] = nown_at(D, E)
    # value, quality, growth and capital measures from the joined accounts (money in Compustat millions)
    mc = E.mcap_co.where(E.mcap_co > 0)
    nd_ok = E.netdebt_ok.fillna(False).astype(bool)
    ev = E.mcap_co + E.netdebt * 1e6
    E["ey"] = (E.ebit_ttm * 1e6 / ev).where((ev > 0) & nd_ok)
    E["sp"] = (E.rq_sale_ttm * 1e6 / ev).where((ev > 0) & nd_ok)
    E["bp"] = (E.ceq * 1e6 / E.mcap_co).where(E.mcap_co > 0)
    fcf = E.rq_cfo_ttm - E.rq_capx_ttm
    E["fcfy"] = fcf * 1e6 / mc
    E["ep"] = E.rq_ni_ttm * 1e6 / mc
    E["fcfm"] = (fcf / E.rq_sale_ttm).where(E.rq_sale_ttm > 0)
    E["roc"] = E.rq_q02
    E["gr3"] = E.rq_gr3
    E["dgm"] = E.rq_dgm
    E["dopm"] = E.g06
    E["c04q"] = E.rq_c04q
    E["c01"] = (E.rq_capx_ttm / E.rq_sale_ttm).where(E.rq_sale_ttm > 0)
    E["b01"] = (E.rq_nd / E.rq_oibdp_ttm).where((E.rq_oibdp_ttm > 0) & E.rq_nd_ok.fillna(False).astype(bool))
    # dividend yield (as eq_recall 1.2.1 v10): dividends per share of the last 4 quarters on the latest quarter's
    # share basis / price at t on that basis
    dd = pd.to_datetime(E.datadate)
    ym_dd = (dd.dt.year * 100 + dd.dt.month).astype("Int64")
    cf_dd = pd.DataFrame({"permno": E.permno.values, "yyyymm": ym_dd.values}).merge(
        cf, on=["permno", "yyyymm"], how="left").cfpr.to_numpy(float)
    p_dd = E.prc.to_numpy(float) * np.power(cf_t / cf_dd, s)
    p_dd[~np.isfinite(p_dd) | (p_dd <= 0)] = np.nan
    E["dy"] = E.rq_dps4q.to_numpy(float) / p_dd
    E["size"] = E.mcap_co
    for k in KEYS:
        E[k] = pd.to_numeric(E[k], errors="coerce").replace([np.inf, -np.inf], np.nan)
    out("estimates basis of the forward earnings yield: %s" % basis)
    add_groups(E)
    cols = {}
    gk = [E.t, E.gsector]
    for k in KEYS:
        p = E[k].groupby(gk).rank(pct=True)
        med = p.groupby(E.gid).transform("median")
        cnt = p.groupby(E.gid).transform("count")
        cols["p_" + k] = p
        cols["c_" + k] = med.where(cnt >= MIN_GMEAS)
        cols["r_" + k] = (p - med).where(cnt >= MIN_GMEAS)
    keep = ["permno", "permco", "yyyymm", "t", "t_end", "gvkey", "gsector", "prc", "mcap", "mcap_co", "in_r3", "fifth",
            "cell", "grp", "gid"] + KEYS
    E = pd.concat([E[keep], pd.DataFrame(cols, index=E.index)], axis=1)
    return E


def add_groups(E):
    """cell = quarter-end x sector x size fifth (company market value inside the sector at that date); the matched
    group of a stock is its cell. When any cell of a sector at that date has fewer than MIN_GROUP other stocks, the
    whole sector at that date is one group (1.0.1, M2: the groups are a partition, so 'the other stocks of its
    sector' needs every stock of that sector and date in the same group; the five cells of a sector differ by at most
    one stock, so this only matters for sectors of 51 to 54 stocks)"""
    pct = E.groupby(["t", "gsector"]).mcap_co.rank(pct=True, method="first")
    E["fifth"] = np.ceil(pct * 5).clip(1, 5).fillna(3).astype(int)
    sd = E.t.astype(str) + "|" + E.gsector.astype(str)
    E["cell"] = sd + "|" + E.fifth.astype(str)
    n = E.groupby("cell").permno.transform("size")
    small = (n < MIN_GROUP + 1).groupby(sd).transform("any")
    E["grp"] = E.cell.where(~small, sd)
    E["gid"] = pd.factorize(E.grp)[0]
    return E


def add_outcomes(E, rets):
    """per stock-quarter and outcome window: total return R (own monthly returns; a month without one takes the
    equal-weight return of the stock's sector, A10 2d), excess x over the mean R of the other stocks of the matched
    group, and place pl = (rank of R inside the group, the stock included, - 0.5) / stocks in the group, so that
    beat (above 0.5), winner (above 0.8) and loser (below 0.2) are symmetric for any group size. Windows that would
    end after 2025-12 give no figure."""
    pidx = rets.pi.reindex(E.permno.to_numpy()).to_numpy()
    ti = E.t.map(rets.mi).to_numpy(float)
    sec = E.gsector.astype(str).map(rets.sc).to_numpy(float)
    base = ~np.isnan(pidx) & ~np.isnan(ti) & ~np.isnan(sec)
    last = rets.T - 1
    cols = {}
    for name, (st, H) in OUTC.items():
        ok = base & (np.nan_to_num(ti, nan=1e9) + st + H <= last)
        R = np.full(len(E), np.nan)
        if ok.any():
            R[ok], _ = rets.fwd(pidx[ok].astype(int), ti[ok].astype(int) + st, sec[ok].astype(int), H, "all")
        R = pd.Series(R, index=E.index)
        g = R.groupby(E.gid)
        s_, n_ = g.transform("sum"), g.transform("count")
        cols["R" + name] = R
        cols["x" + name] = (R - (s_ - R) / (n_ - 1).where(n_ >= 2)).where(n_ >= 2)
        cols["pl" + name] = ((g.rank() - 0.5) / n_).where(n_ >= 2)
    E = pd.concat([E, pd.DataFrame(cols, index=E.index)], axis=1)
    E["pidx"], E["ti"], E["sec"] = pidx, ti, sec
    return E


# ------------------------------------------------------------------------------------------------ books and events
NO_CUSIP = ("00000nan", "0000None", "0000<NA>", "00000000", "0000NULL")     # what cusip8() makes of a missing CUSIP


def qi_of(ym):
    return (ym // 100) * 4 + (ym % 100) // 3 - 1


def share_direction(fac, out):
    """1.0.1 (N9): direction of the CRSP share factor in rev_fac, read from the data like the price factor's
    (price_direction): the line with the known 4:1 split of 2020-08. +1 = the factor is larger before a split
    (split-adjusted shares = shares x factor); -1 = the reverse (shares / factor)"""
    a = fac[(fac.permno == 14593) & fac.yyyymm.isin([202006, 202009])].drop_duplicates("yyyymm").set_index("yyyymm").fac
    if len(a) == 2 and a.loc[202006] > 0 and a.loc[202009] > 0 and a.loc[202006] != a.loc[202009]:
        s = 1.0 if a.loc[202006] / a.loc[202009] > 1 else -1.0
        out("CRSP share factor direction check: %+d" % s)
        return s
    out("share factor check not available; factor taken as larger before a split (+1)")
    return 1.0


def books(D, out):
    """one book per investor and 13F quarter-end (all its filer numbers summed): holdings matched to a CRSP common
    line with a quarter-end price, weights, weight rank, new positions, additions, conviction purchases (R2 / A4, as
    eq_conv 1.1.0) and holding spells. Returns (book rows, per-investor coverage table).

    1.0.1. S1: whether the investor filed a quarter, and whether it held a stock the quarter before, are read from
    the 13F rows themselves (any CUSIP that CRSP has given the share line), before a quarter-end price is required:
    a holding that lacks a price for one quarter is not a new position the quarter after, and its spell is not
    closed. S2: in a quarter in which a filer number reports that did not report the quarter before (while the
    investor did), no new position or addition is counted: a change in reporting cannot be told from a purchase.
    N9: the share factor's direction is read from the data."""
    inv_of, grp_of = {}, {}
    for r in INVESTORS:
        grp_of[r["name"]] = r["group"]
        for m in r["mgrnos"]:
            inv_of[int(m)] = r["name"]
    h = D["s34"].copy()
    h["mgrno"] = pd.to_numeric(h.mgrno, errors="coerce")
    h["sh"] = pd.to_numeric(h.sh, errors="coerce")
    h = h.dropna(subset=["mgrno", "sh"])
    h["inv"] = h.mgrno.astype(int).map(inv_of)
    h = h[h.inv.notna() & (h.sh > 0)].copy()
    h["rdate"] = pd.to_datetime(h.rdate)
    h["ym"] = h.rdate.dt.year * 100 + h.rdate.dt.month
    h = h[(h.ym % 100).isin([3, 6, 9, 12]) & (h.ym >= Q0) & (h.ym <= Q1)]
    h["cusip"] = cusip8(h.cusip)
    h["v34"] = h.sh * pd.to_numeric(h.px34, errors="coerce") if "px34" in h.columns else np.nan
    fset = {}                                   # (investor, quarter) -> the filer numbers that report (S2)
    for a_, b_, c_ in zip(h.inv, qi_of(h.ym), h.mgrno.astype(int)):
        fset.setdefault((a_, int(b_)), set()).add(int(c_))
    filed = set(fset)                           # S1: every quarter with a 13F row, priced or not
    h = h.groupby(["inv", "ym", "rdate", "cusip"], as_index=False).agg(sh=("sh", "sum"), v34=("v34", "sum"))
    nm = D["names"].copy()
    nm["namedt"], nm["nend"] = pd.to_datetime(nm.namedt), pd.to_datetime(nm.nend)
    nm["cusip"] = cusip8(nm.cusip)
    nm["permno"] = pd.to_numeric(nm.permno, errors="coerce")
    nm = nm[~nm.cusip.isin(NO_CUSIP)]           # 1.0.1: a 13F row without a CUSIP matches no share line
    hm = h[["inv", "ym", "cusip"]].merge(nm[["cusip", "permno"]].dropna().drop_duplicates(), on="cusip", how="inner")
    held_raw = set(zip(hm.inv, qi_of(hm.ym).astype(int), hm.permno.astype(int)))     # S1
    m = h.merge(nm[["cusip", "permno", "namedt", "nend"]], on="cusip", how="inner")
    m = m[(m.rdate >= m.namedt) & (m.rdate <= m.nend)].sort_values("permno").drop_duplicates(["inv", "ym", "cusip"])
    fac = D["fac"].copy()
    for c in fac.columns:
        fac[c] = pd.to_numeric(fac[c], errors="coerce")
    if "fac" not in fac.columns:
        fac["fac"] = 1.0
    fac = fac.dropna(subset=["permno", "yyyymm"]).drop_duplicates(["permno", "yyyymm"], keep="last")
    s_sh = share_direction(fac, out)
    m = m.merge(fac.rename(columns={"yyyymm": "ym"})[["permno", "ym", "px", "fac"]], on=["permno", "ym"], how="inner")
    m = m[m.px > 0].copy()
    m["fac"] = np.power(m.fac.where(m.fac > 0, 1.0).fillna(1.0), s_sh)      # multiply shares by this to adjust
    m["v"] = m.sh * m.px
    m["shadj"] = m.sh * m.fac
    g = m.groupby(["inv", "ym", "permno"], as_index=False).agg(v=("v", "sum"), shadj=("shadj", "sum"), px=("px", "first"),
                                                              fac=("fac", "first"))
    g["permno"] = g.permno.astype(int)
    g["qi"] = qi_of(g.ym)
    g["tot"] = g.groupby(["inv", "qi"]).v.transform("sum")
    g["w"] = g.v / g.tot
    g["rank"] = g.groupby(["inv", "qi"]).w.rank(ascending=False, method="first")
    g["nhold"] = g.groupby(["inv", "qi"]).permno.transform("size")
    filed_p = set(zip(g.inv, g.qi))             # quarters with a priced holding (the reading of eq_conv 1.1.0)
    prev = g[["inv", "permno", "qi", "shadj"]].rename(columns={"shadj": "shadj0"})
    prev = prev.assign(qi=prev.qi + 1)
    g = g.merge(prev, on=["inv", "permno", "qi"], how="left")
    havep = np.array([(a, b - 1) in filed for a, b in zip(g.inv, g.qi)], dtype=bool)
    heldp = np.array([(a, b - 1, c) in held_raw for a, b, c in zip(g.inv, g.qi, g.permno)], dtype=bool)
    nopx = g.shadj0.isna().to_numpy()
    new_priced = np.array([(a, b - 1) in filed_p for a, b in zip(g.inv, g.qi)], dtype=bool) & nopx
    new = havep & ~heldp & nopx
    add = havep & ~nopx & (g.shadj >= 1.2 * g.shadj0).to_numpy()
    n_s1 = (int((new_priced & ~new).sum()), int((~new_priced & new).sum()))
    # S2: quarters in which a filer number starts (it did not report the quarter before, the investor did), and
    # quarters in which one stops beside another that goes on
    start_q, stop_q = set(), set()
    for (a_, b_), cur in fset.items():
        prv = fset.get((a_, b_ - 1))
        if prv is None or cur == prv:
            continue
        if cur - prv:
            start_q.add((a_, b_))
        elif prv - cur:
            stop_q.add((a_, b_))
    in_start = np.array([(a, b) in start_q for a, b in zip(g.inv, g.qi)], dtype=bool)
    in_stop = np.array([(a, b) in stop_q for a, b in zip(g.inv, g.qi)], dtype=bool)
    n_start = (int((new & in_start).sum()), int((add & in_start).sum()))
    n_stop = (int((new & in_stop).sum()), int((add & in_stop).sum()))
    g["new"], g["add"] = new & ~in_start, add & ~in_start
    out("13F books: 'filed' and 'held the quarter before' are read from the 13F rows before a price is required "
        "(S1): %d new-position flags dropped and %d added against the reading from priced rows (eq_conv 1.1.0)" % n_s1)
    out("filer numbers (S2): %d investors report under more than one number; quarters in which a number starts: %d "
        "(new / addition flags not counted there: %d / %d); quarters in which a number stops beside another: %d "
        "(flags there, counted: %d / %d; additions can be understated in such a quarter)" % (
            sum(1 for r in INVESTORS if len(r["mgrnos"]) > 1), len(start_q), n_start[0], n_start[1], len(stop_q),
            n_stop[0], n_stop[1]))
    for kind, qs in (("starts", start_q), ("stops", stop_q)):
        for a_, b_ in sorted(qs)[:12]:
            out("   a filer number %s: %s, %d" % (kind, a_, (b_ // 4) * 100 + (b_ % 4 + 1) * 3))
    g["bought_v"] = np.where(g.new, g.v, np.where(g["add"], (g.shadj - g.shadj0) / g.fac * g.px, 0.0))
    g["conv_a"] = (g.new | g["add"]) & (g["rank"] <= 5)
    g["conv_b"] = (g.new | g["add"]) & (g.bought_v >= 0.01 * g.tot)
    g = g.sort_values(["inv", "permno", "qi"]).reset_index(drop=True)
    brk = (g.inv != g.inv.shift(1)) | (g.permno != g.permno.shift(1)) | (g.qi != g.qi.shift(1) + 1)
    g["spell"] = brk.cumsum()
    sp = g.groupby("spell")
    g["s_qi"], g["x_qi"], g["w_max"] = sp.qi.transform("min"), sp.qi.transform("max"), sp.w.transform("max")
    g["closed"] = np.array([((a, b + 1) in filed) and ((a, b + 1, c) not in held_raw)
                            for a, b, c in zip(g.inv, g.x_qi, g.permno)], dtype=bool)
    g["x_ym"] = (g.x_qi // 4) * 100 + (g.x_qi % 4 + 1) * 3
    last_qi = {}
    for a_, b_ in filed:
        last_qi[a_] = max(last_qi.get(a_, b_), b_)
    g["last_qi"] = g.inv.map(last_qi)           # the investor's last filing (N6: 'still held' against 'breaks off')
    g["group"] = g.inv.map(grp_of)
    # coverage per investor (counts and value shares; no holding is printed)
    cov = []
    tot34 = h.groupby("inv").v34.sum()
    mat34 = m.groupby("inv").v34.sum()
    for name in [r["name"] for r in INVESTORS]:
        d = g[g.inv == name]
        if not len(d):
            cov.append(dict(inv=name, quarters=0))
            continue
        per = d.groupby("qi")
        starts = d[d.new]
        sp_new = d[d.spell.isin(starts.spell)].drop_duplicates("spell")
        cl = sp_new[sp_new.closed]
        cov.append(dict(
            inv=name, quarters=per.ngroups, first=int(d.ym.min()), last=int(d.ym.max()),
            nhold=float(per.size().median()), top5=float(per.apply(lambda x: x.nlargest(5, "w").w.sum()).median()),
            new=int(d.new.sum()), add=int(d["add"].sum()), conv=int((d.conv_a | d.conv_b).sum()),
            new1=int((d.new & (d.w >= NEW1_W)).sum()), w_new=float(starts.w.median()) if len(starts) else np.nan,
            held=float((cl.x_qi - cl.s_qi + 1).median()) if len(cl) else np.nan,
            open=float(1 - sp_new.closed.mean()) if len(sp_new) else np.nan,
            v34=float(mat34.get(name, np.nan) / tot34.get(name, np.nan)) if tot34.get(name, 0) > 0 else np.nan))
    return g, pd.DataFrame(cov)


def window_returns(rets, pidx, sec, t0, t1):
    """total return over months t0 + 1 .. t1 (month positions; scalars) of the lines pidx, all of sector sec: own
    monthly returns, a month without one takes the sector's equal-weight return (as class Rets, fwd)"""
    own = rets.CL[pidx, t1 + 1] - rets.CL[pidx, t0 + 1]
    miss = ~rets.has[pidx, t0 + 1:t1 + 1]
    part = (miss * rets.LS["all"][sec][None, t0 + 1:t1 + 1]).sum(axis=1)
    return np.expm1(own + part)


class Groups:
    """rows of the stock panel by matched group: members of a row's group, and random draws of another member"""

    def __init__(self, gid):
        gid = np.asarray(gid, dtype=np.int64)
        self.gid = gid
        self.order = np.argsort(gid, kind="stable")
        self.cnt = np.bincount(gid)
        self.start = np.concatenate([[0], np.cumsum(self.cnt)[:-1]])
        pos = np.empty(len(gid), dtype=np.int64)
        pos[self.order] = np.arange(len(gid)) - self.start[gid[self.order]]
        self.pos = pos

    def members(self, row):
        g = self.gid[row]
        return self.order[self.start[g]:self.start[g] + self.cnt[g]]

    def draw(self, rows, nsets, rng):
        """nsets x len(rows) row numbers: for each row one other member of its group, uniformly at random; a row
        alone in its group draws itself (flagged in the second return value)"""
        rows = np.asarray(rows, dtype=np.int64)
        g = self.gid[rows]
        ct, st, ps = self.cnt[g], self.start[g], self.pos[rows]
        alone = ct < 2
        u_ = np.floor(rng.random((nsets, len(rows))) * np.maximum(ct - 1, 1)).astype(np.int64)
        j = u_ + (u_ >= ps)
        j = np.where(alone, ps, np.minimum(j, ct - 1))
        return self.order[st + j], alone


def event_table(g, E, rets, groups):
    """one row per purchase (investor, stock, purchase quarter q): the sets, the measures at q - 3 months, the
    outcomes from q, and the result while held"""
    ev = g[(g.new | g.conv_a | g.conv_b) & (g.ym >= P0) & (g.ym <= P1)].copy()
    ev["q"] = ev.ym.astype(int)
    ev["tm"] = [ym_add(int(x), -3) for x in ev.q]
    ev["new1"] = ev.new & (ev.w >= NEW1_W)
    ev["conv"] = ev.conv_a | ev.conv_b
    mcols = (["permno", "t", "gsector", "fifth", "in_r3", "mcap_co", "x3", "pl3"] + KEYS + ["p_" + k for k in KEYS]
             + ["c_" + k for k in KEYS] + ["r_" + k for k in KEYS])
    Em = E[mcols].rename(columns={"t": "tm", "gsector": "sec_m", "fifth": "fifth_m", "in_r3": "r3_m",
                                  "mcap_co": "mcap_m"})
    Em = Em.assign(has_m=True, row_m=np.arange(len(E)))
    ev = ev.merge(Em, on=["permno", "tm"], how="left")
    ocols = ["permno", "t", "gsector", "in_r3", "pidx", "ti", "sec"] + [p + n for n in OUTC if n != "3"
                                                                      for p in ("R", "x", "pl")]
    Eq = E[ocols].rename(columns={"t": "q", "gsector": "sec_q", "in_r3": "r3_q"})
    Eq = Eq.assign(has_q=True, row_q=np.arange(len(E)))
    ev = ev.merge(Eq, on=["permno", "q"], how="left")
    ev["has_m"] = ev.has_m.fillna(False).astype(bool)
    ev["has_q"] = ev.has_q.fillna(False).astype(bool)
    # while held: from q to the quarter-end after the last one at which the position is reported (closed spells);
    # open spells: to the last quarter-end at which it is reported; never past 2025-12
    Rh = np.full(len(ev), np.nan)
    xh = np.full(len(ev), np.nan)
    ph = np.full(len(ev), np.nan)
    mh = np.zeros(len(ev))
    end = np.where(ev.closed, [ym_add(int(x), 3) for x in ev.x_ym], ev.x_ym.astype(int))
    end = np.minimum(end, SEAL_YM)
    rq = ev.row_q.to_numpy(float)
    ep, es = E.pidx.to_numpy(float), E.sec.to_numpy(float)
    for i in range(len(ev)):
        if not ev.has_q.iat[i] or np.isnan(rq[i]) or end[i] <= ev.q.iat[i]:
            continue
        row = int(rq[i])
        if np.isnan(ep[row]) or np.isnan(es[row]):
            continue
        t0, t1 = rets.mi[int(ev.q.iat[i])], rets.mi[int(end[i])]
        mem = groups.members(row)
        mem = mem[~np.isnan(ep[mem])]
        R = window_returns(rets, ep[mem].astype(int), int(es[row]), t0, t1)
        own = R[mem == row]
        oth = R[mem != row]
        if len(own) != 1 or len(oth) < 1:
            continue
        Rh[i], xh[i], mh[i] = own[0], own[0] - oth.mean(), t1 - t0
        # 1.0.1 (S4): the place inside the matched group, as add_outcomes: (rank - 0.5) / stocks in the group
        ph[i] = ((oth < own[0]).sum() + 0.5 * (oth == own[0]).sum() + 0.5) / (len(oth) + 1.0)
    ev["Rh"], ev["xh"], ev["ph"], ev["mh"] = Rh, xh, ph, mh
    ev["end_ym"] = end
    return ev.reset_index(drop=True)


def profile_set(d):
    """spec section 3: NEW1 if it has MIN_PROFILE events with measures, else CONV, else NEW, else the largest"""
    n = {k: int((d[c] & d.has_m).sum()) for k, c in (("NEW1", "new1"), ("CONV", "conv"), ("NEW", "new"))}
    for k in ("NEW1", "CONV", "NEW"):
        if n[k] >= MIN_PROFILE:
            return k, n
    return max(("NEW1", "CONV", "NEW"), key=lambda k: n[k]), n


SETCOL = {"NEW1": "new1", "NEW": "new", "CONV": "conv"}


# ---------------------------------------------------------------------------------------------------- statistics
def fnum(x, d=2, sign=False):
    if x is None or not np.isfinite(x):
        return "-"
    return (("%+." if sign else "%.") + str(d) + "f") % x


def fpct(x, d=1, sign=False):
    if x is None or not np.isfinite(x):
        return "-"
    return (("%+." if sign else "%.") + str(d) + "f") % (100 * x)


def med(v, nmin=1):
    v = pd.to_numeric(pd.Series(v), errors="coerce").dropna()
    return float(v.median()) if len(v) >= nmin else float("nan")


def boot_q(x, q, n=NBOOT, seed=SEED):
    """90% interval of the mean of x from resampling whole purchase quarters (purchases of one quarter stay together)"""
    x, q = np.asarray(x, float), np.asarray(q)
    qs = np.unique(q)
    if len(qs) < 4:
        return float("nan"), float("nan")
    inv = np.searchsorted(qs, q)
    sums, cnts = np.bincount(inv, weights=x, minlength=len(qs)), np.bincount(inv, minlength=len(qs))
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(qs), size=(n, len(qs)))
    m = sums[pick].sum(axis=1) / cnts[pick].sum(axis=1)
    return float(np.quantile(m, 0.05)), float(np.quantile(m, 0.95))


def placebo_p(vals, rows, groups, seed=SEED):
    """one-sided p-value of the mean of vals over the events (rows of the stock panel) against NPLACEBO sets of one
    random other stock of each event's matched group: (1 + sets with a mean >= the events' mean) / (sets + 1)"""
    rows = np.asarray(rows, dtype=np.int64)
    rows = rows[~np.isnan(vals[rows])]
    if len(rows) < MIN_N:
        return float("nan")
    obs = float(vals[rows].mean())
    rng = np.random.default_rng(seed)
    null = np.empty(NPLACEBO)
    for c0 in range(0, NPLACEBO, 250):
        d, _ = groups.draw(rows, min(250, NPLACEBO - c0), rng)
        null[c0:c0 + d.shape[0]] = np.nanmean(vals[d], axis=1)
    return float((1 + int((null >= obs).sum())) / (NPLACEBO + 1))


OUT_HEAD = ("window                              n   beat%  mean x  med x   win%  lose%  x2%   half%   p(draws)  "
            "90% interval of mean x")


def outcome_line(label, d, name, E, groups, with_p=False):
    """one line of T3. name = outcome window of OUTC, or 'h' (while held). x in points (percentage points of return)"""
    if name == "h":
        x, R, pl = d.xh, d.Rh, d.ph
    elif name == "3":
        x, R, pl = d.x3, None, d.pl3
    else:
        x, R, pl = d["x" + name], d["R" + name], d["pl" + name]
    beat = (pl > 0.5).astype(float).where(pl.notna())
    ok = x.notna().to_numpy()
    n = int(ok.sum())
    if n < MIN_N:
        return "%-32s %4d   (fewer than %d purchases with this outcome)" % (label, n, MIN_N), None
    xv = x.to_numpy(float)[ok]
    lo, hi = boot_q(xv, d.q.to_numpy()[ok])
    p = float("nan")
    if with_p and name in ("12", "36"):
        p = placebo_p(E["x" + name].to_numpy(float), d.row_q.to_numpy(float)[ok].astype(np.int64), groups)
    win, lose = float((pl[ok] > 0.8).mean()), float((pl[ok] < 0.2).mean())
    dbl = float((R[ok] >= 1.0).mean()) if R is not None else float("nan")
    hlf = float((R[ok] <= -0.5).mean()) if R is not None else float("nan")
    res = dict(n=n, beat=float(beat[ok].mean()), mean=float(xv.mean()), median=float(np.median(xv)), p=p, lo=lo, hi=hi)
    line = "%-32s %4d  %5s  %6s  %6s  %5s  %5s  %5s  %5s   %8s  [%s, %s]" % (
        label, n, fpct(res["beat"]), fpct(res["mean"], sign=True), fpct(res["median"], sign=True), fpct(win), fpct(lose),
        fpct(dbl), fpct(hlf), fnum(p, 4), fpct(lo, sign=True), fpct(hi, sign=True))
    return line, res


def universe_wd(E):
    """for every measure: median place-against-peers (r) of the stocks of the whole set that beat their matched
    stocks over the 12 months starting three months later, minus the median r of those that did not"""
    b = E.pl12L
    ok = b.notna()
    up, dn = ok & (b > 0.5), ok & (b <= 0.5)
    return {k: med(E.loc[up, "r_" + k]) - med(E.loc[dn, "r_" + k]) for k in KEYS}


def wd(r, beat, mask):
    """worked minus did not: median r of the purchases that beat their matched stocks minus the median r of those
    that did not, inside mask; needs MIN_HALF purchases with the measure on each side"""
    a = r[mask & (beat == 1.0)].dropna()
    b = r[mask & (beat == 0.0)].dropna()
    if len(a) < MIN_HALF or len(b) < MIN_HALF:
        return float("nan")
    return float(a.median() - b.median())


def profile_table(d, U, out):
    """T2. d = the profile-set purchases that have measures"""
    fit, chk, allm = (d.q <= FIT_END), (d.q >= CHECK_START), pd.Series(True, index=d.index)
    b12 = (d.pl12 > 0.5).astype(float).where(d.pl12.notna())
    b36 = (d.pl36 > 0.5).astype(float).where(d.pl36.notna())
    out("measure fam  |    n |  buys peers |   gap   fit   chk | w-d12   fit   chk | w-d36 | any stock")
    for k in KEYS:
        p, c, r = d["p_" + k], d["c_" + k], d["r_" + k]
        n = int(p.notna().sum())
        if n < MIN_N:
            out("%-5s %-5s | %4d | (fewer than %d purchases with the measure)" % (k, FAM[k][:5], n, MIN_N))
            continue
        out("%-5s %-5s | %4d | %5s %5s | %5s %5s %5s | %5s %5s %5s | %5s | %5s" % (
            k, FAM[k][:5], n, fnum(med(p)), fnum(med(c)), fnum(med(r), sign=True), fnum(med(r[fit], MIN_HALF), sign=True),
            fnum(med(r[chk], MIN_HALF), sign=True), fnum(wd(r, b12, allm), sign=True), fnum(wd(r, b12, fit), sign=True),
            fnum(wd(r, b12, chk), sign=True), fnum(wd(r, b36, allm), sign=True), fnum(U.get(k, np.nan), sign=True)))
    out("buys = median place of the purchases inside their sector (0-1; 0.5 = middle); peers = the same for their "
        "matched stocks (same sector and size fifth); gap = median of place minus the peers' median (fit = purchases to "
        "%d, chk = from %d). w-d12 = worked minus did not: gap of the purchases that beat their matched stocks over "
        "12 months minus the gap of those that did not (w-d36: over 36 months); any stock = the same over the whole "
        "stock set." % (FIT_END, CHECK_START))


def w_floor(n):
    """smallest median that counts as a weight: W_MIN, and at least twice the standard error of a median of n places"""
    return max(W_MIN, 2.0 * W_SE / math.sqrt(max(n, 1)))


def weights_from(d, min_n=MIN_N):
    """profile weights: median place-against-peers (r) per measure over the purchases d; zero if fewer than min_n
    purchases have the measure or the median is smaller than w_floor(n). Returns (weights, raw medians)."""
    a, raw = {}, {}
    for k in SCORE_KEYS:
        v = d["r_" + k].dropna()
        raw[k] = float(v.median()) if len(v) >= min_n else float("nan")
        a[k] = raw[k] if (np.isfinite(raw[k]) and abs(raw[k]) >= w_floor(len(v))) else 0.0
    return a, raw


def score_rows(E, a, info=None):
    """score of every stock-quarter: average over the families of the mean of weight x r over the family's measures
    with a nonzero weight (a missing r is left out of its family's mean; a family with none present adds zero). No
    score with fewer than two nonzero weights, or when fewer than half of the nonzero-weight measures are present.

    1.0.1 (S3, reading recorded in A19 item 11): a weighted family with no measure present for a stock counts as the
    peer median (zero) and stays in the divisor. The other reading (average over the families present) spreads the
    scores of stocks with missing data more widely and so puts more of them among the look-alikes; this one puts
    fewer. info, when given, receives 'famiss': scored stock-quarters with such a family."""
    nz = [k for k in SCORE_KEYS if a.get(k, 0.0) != 0.0]
    if len(nz) < 2:
        return None
    tot, present, nfam = np.zeros(len(E)), np.zeros(len(E)), 0
    empty = np.zeros(len(E), dtype=bool)
    for f in SCORE_FAMS:
        ks = [k for k in nz if FAM[k] == f]
        if not ks:
            continue
        nfam += 1
        M = np.column_stack([a[k] * E["r_" + k].to_numpy(float) for k in ks])
        cnt = (~np.isnan(M)).sum(axis=1)
        present += cnt
        empty |= cnt == 0
        tot += np.where(cnt > 0, np.nansum(M, axis=1) / np.maximum(cnt, 1), 0.0)
    sc = tot / nfam
    sc[present < math.ceil(len(nz) / 2.0)] = np.nan
    if info is not None:
        info["famiss"] = empty & np.isfinite(sc)
    return sc


def lookalike(E, sc):
    """look-alike = score in the top fifth of its cell (cells with fewer than MIN_GROUP scored stocks: of its sector
    at that date). Returns (flag 1 / 0 / missing, share of look-alikes among the scored stocks of the same cell or
    sector)"""
    s = pd.Series(sc, index=E.index)
    sd = E.t.astype(str) + "|" + E.gsector.astype(str)
    ncell = s.groupby(E.cell).transform("count")
    pctl = s.groupby(E.cell).rank(pct=True).where(ncell >= MIN_GROUP, s.groupby(sd).rank(pct=True))
    look = pd.Series(np.where(s.notna(), (pctl > TOP).astype(float), np.nan), index=E.index)
    base = look.groupby(E.cell).transform("mean").where(ncell >= MIN_GROUP, look.groupby(sd).transform("mean"))
    return look, base


def recall_of(rows, look, base, seed=SEED):
    """share of the purchases (rows of the stock panel at the quarter-end before the purchase quarter) that were
    look-alikes, the base rate in their cells, the lift and its 90% interval (NBOOT resamples of the purchases)"""
    rows = np.asarray(rows, dtype=np.int64)
    lk, bs = look.to_numpy(float)[rows], base.to_numpy(float)[rows]
    ok = ~np.isnan(lk) & ~np.isnan(bs)
    lk, bs = lk[ok], bs[ok]
    n = len(lk)
    if n < MIN_N or bs.mean() <= 0:
        return dict(n=n, measurable=False)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, n, size=(NBOOT, n))
    num, den = lk[pick].mean(axis=1), bs[pick].mean(axis=1)
    lifts = num[den > 0] / den[den > 0]
    return dict(n=n, measurable=True, recall=float(lk.mean()), base=float(bs.mean()), lift=float(lk.mean() / bs.mean()),
                lo=float(np.quantile(lifts, 0.05)), hi=float(np.quantile(lifts, 0.95)))


def sector_shares(d):
    """share of the purchases d in each GICS sector (sector at the quarter-end before the purchase quarter)"""
    v = d.sec_m.dropna().astype(str).value_counts(normalize=True)
    return {k: float(x) for k, x in v.items()}


def look_outcome(E, look, H, secw):
    """look-alike stocks at each check date (quarter-ends from three months before CHECK_START), outcome over the H
    months that start three months later. Per date: the mean excess of the look-alikes of each sector, averaged over
    sectors with the weights secw (the sector shares of the fit purchases: 'where he buys'); then the mean over
    dates, a Newey-West t and the share of dates above zero; the beat share is weighted the same way."""
    name = "%dL" % H
    m = (look == 1.0) & (E.t >= ym_add(CHECK_START, -3)) & E["x" + name].notna()
    d = E.loc[m, ["t", "gsector", "x" + name, "pl" + name]].copy()
    d["sw"] = d.gsector.astype(str).map(secw).fillna(0.0)
    d = d[d.sw > 0]
    if d.t.nunique() < 4:
        return None
    d["w"] = d.sw / d.groupby(["t", "gsector"]).sw.transform("size")
    d["wx"], d["wb"] = d.w * d["x" + name], d.w * (d["pl" + name] > 0.5)
    gt = d.groupby("t")
    ser, bt = gt.wx.sum() / gt.w.sum(), gt.wb.sum() / gt.w.sum()
    se = nw_se(ser.to_numpy(), lags=max(1, H // 3 - 1))
    return dict(dates=int(len(ser)), stocks=float(gt.size().median()), mean=float(ser.mean()),
                t=float(ser.mean() / se) if se and np.isfinite(se) and se > 0 else float("nan"),
                pos=float((ser > 0).mean()), beat=float(bt.mean()))


def wline(tag, a, raw):
    nz = sorted([k for k in SCORE_KEYS if a.get(k, 0.0) != 0.0], key=lambda k: -abs(a[k]))
    if not nz:
        return "%s: no measure reaches %.2f" % (tag, W_MIN)
    return "%s: %s" % (tag, ", ".join("%s %+.2f" % (k, a[k]) for k in nz))


def score_block(tag, a, E, d_fit_rows, d_chk_rows, secw, out):
    """recall and look-alike outcome of one weight vector; returns the dict the candidate rule reads"""
    info = {}
    sc = score_rows(E, a, info)
    if sc is None:
        out("%s score: fewer than two nonzero weights; no score" % tag)
        return None
    look, base = lookalike(E, sc)
    rf, rc = recall_of(d_fit_rows, look, base), recall_of(d_chk_rows, look, base)
    scored, lk = np.isfinite(sc), (look == 1.0).to_numpy()
    out("%s score: stock-quarters scored %.0f%%; a weighted family with no measure present counts as the peer median: "
        "%.0f%% of the scored stock-quarters, %.0f%% of the look-alikes" % (
            tag, 100 * float(scored.mean()), 100 * float(info["famiss"][scored].mean()) if scored.any() else float("nan"),
            100 * float(info["famiss"][lk].mean()) if lk.any() else float("nan")))
    for nm_, r in (("fit purchases (in sample)", rf), ("check purchases", rc)):
        if not r["measurable"]:
            out("   recall, %-26s n %d: fewer than %d scored purchases" % (nm_, r["n"], MIN_N))
        else:
            out("   recall, %-26s n %d: look-alikes %s%%, base %s%%, lift %s [%s, %s]" % (
                nm_, r["n"], fpct(r["recall"]), fpct(r["base"]), fnum(r["lift"]), fnum(r["lo"]), fnum(r["hi"])))
    res = dict(recall=rc)
    for H in (12, 36):
        o = look_outcome(E, look, H, secw)
        res["o%d" % H] = o
        if o is None:
            out("   look-alike stocks, %d months: fewer than 4 check dates" % H)
        else:
            out("   look-alike stocks in his sectors, %2d months: dates %d, stocks per date %.0f, mean excess %s pts (NW "
                "t %s), dates above zero %s%%, beat share %s%%" % (H, o["dates"], o["stocks"], fpct(o["mean"], sign=True),
                                                                  fnum(o["t"]), fpct(o["pos"], 0), fpct(o["beat"])))
    return res


def candidate(res):
    """spec 8.3: recall lift at least 2.0 with the 90% interval above 1.25 AND mean 12-month excess of the
    look-alikes above zero, both in the check years"""
    if not res or not res["recall"].get("measurable") or res.get("o12") is None:
        return False
    r = res["recall"]
    return bool(r["lift"] >= GATE["lift"] and r["lo"] > GATE["lo"] and res["o12"]["mean"] > 0)


def style_selection(d, a, E):
    """T5. Splits the 12-month excess of the purchases d into a style part and a selection part with the profile
    weights a: the style benchmark of a purchase is the mean 12-month excess, over the same twelve months, of the
    look-alike stocks of its sector at the quarter-end before the purchase quarter (fewer than 3 such stocks: of all
    look-alikes at that date). Returns a frame with q, x (the purchase's excess) and b (its benchmark), or None."""
    sc = score_rows(E, a)
    if sc is None:
        return None
    look, _ = lookalike(E, sc)
    L = E.loc[(look == 1.0) & E.x12L.notna(), ["t", "gsector", "x12L"]]
    if not len(L):
        return None
    bs = L.groupby(["t", "gsector"]).x12L.agg(["mean", "size"]).reset_index()
    bs = bs.rename(columns={"t": "tm", "gsector": "sec_m", "mean": "b_sec", "size": "n_sec"})
    bd = L.groupby("t").x12L.mean().rename("b_all").reset_index().rename(columns={"t": "tm"})
    dd = d.loc[d.x12.notna() & d.has_m, ["q", "tm", "sec_m", "x12"]].copy()
    dd["sec_m"] = dd.sec_m.astype(str)
    bs["sec_m"] = bs.sec_m.astype(str)
    dd = dd.merge(bs, on=["tm", "sec_m"], how="left").merge(bd, on="tm", how="left")
    dd["b"] = dd.b_sec.where(dd.n_sec >= 3, dd.b_all)
    dd = dd[dd.b.notna()]
    return dd[["q", "x12", "b"]].rename(columns={"x12": "x"})


def style_line(label, ss):
    if ss is None:
        return "  %-52s no profile score (fewer than two weights), so no benchmark" % label
    if len(ss) < MIN_N:
        return "  %-52s fewer than %d purchases with a 12-month outcome and a benchmark" % (label, MIN_N)
    dif = (ss.x - ss.b).to_numpy(float)
    lo, hi = boot_q(dif, ss.q.to_numpy())
    return "  %-52s n %4d: purchases %s pts = same-profile stocks %s (style) + difference %s [%s, %s] (selection)" % (
        label, len(ss), fpct(ss.x.mean(), sign=True), fpct(ss.b.mean(), sign=True), fpct(dif.mean(), sign=True),
        fpct(lo, sign=True), fpct(hi, sign=True))


def lookalike_section(d, E, out, label):
    """T4 for one investor's profile-set purchases d (those with measures). Returns the number of look-alike outcome
    lines printed (tries)."""
    fit, chk = d[d.q <= FIT_END], d[d.q >= CHECK_START]
    if len(fit) < MIN_N or len(chk) < MIN_N:
        a, raw = weights_from(d)
        out("not checkable (%d purchases to %d, %d from %d; %d needed in each): profile from all purchases, no check" % (
            len(fit), FIT_END, len(chk), CHECK_START, MIN_N))
        out(wline("P weights, all years (what %s buys, against same-size sector peers)" % label, a, raw))
        return 0, None, dict(all=style_selection(d, a, E), chk=None)
    aP, rawP = weights_from(fit)
    won = fit[(fit.pl12 > 0.5)]
    lost = fit[(fit.pl12 <= 0.5)]
    aW, rawW = weights_from(won)
    _, rawL = weights_from(lost)
    out("a weight counts from %.2f, and from twice the standard error of the median when purchases are few (%.2f at "
        "n = 20, %.2f at n = 40)" % (W_MIN, w_floor(20), w_floor(40)))
    out(wline("P weights (fit purchases, n %d)" % len(fit), aP, rawP))
    out(wline("W weights (fit purchases that beat their matched stocks over 12 months, n %d)" % len(won), aW, rawW))
    dfl = math.sqrt(2.0) * w_floor(min(len(won), len(lost)))        # a difference of two medians
    dk = sorted([k for k in SCORE_KEYS if np.isfinite(rawW[k]) and np.isfinite(rawL[k])
                 and abs(rawW[k] - rawL[k]) >= dfl], key=lambda k: -abs(rawW[k] - rawL[k]))
    out("D (worked minus did not in the fit years; printed only): %s" % (
        ", ".join("%s %+.2f" % (k, rawW[k] - rawL[k]) for k in dk) or "no measure differs by %.2f" % dfl))
    rf, rc = fit.row_m.to_numpy(float).astype(np.int64), chk.row_m.to_numpy(float).astype(np.int64)
    secw = sector_shares(fit)
    resP = score_block("P", aP, E, rf, rc, secw, out)
    resW = score_block("W", aW, E, rf, rc, secw, out)
    cP, cW = candidate(resP), candidate(resW)
    out("paper candidate by the registered rule (lift >= %.1f, interval above %.2f, look-alike 12-month excess above "
        "zero): W %s; P %s -> %s" % (GATE["lift"], GATE["lo"], "yes" if cW else "no", "yes" if cP else "no",
                                     "W" if cW else ("P" if cP else "none")))
    a_all, _ = weights_from(d)
    return (int(resP is not None) + int(resW is not None), dict(aP=aP, aW=aW, rawP=rawP, rawW=rawW),
            dict(all=style_selection(d, a_all, E), chk=style_selection(chk, aP, E)))


# ------------------------------------------------------------------------------------------------------------ run
def build(load, out):
    D, miss = load_inputs(load, out)
    if miss:
        out("PULLS INCOMPLETE (%s): nothing computed" % ", ".join(miss))
        return None
    u, msf, s = base_panel(D, out)
    rets = Rets(D["msf"], u, D["ff"])
    E = measure_panel(D, u, msf, s, rets, out)
    E = add_outcomes(E, rets)
    groups = Groups(E.gid.to_numpy())
    g, cov = books(D, out)
    ev = event_table(g, E, rets, groups)
    return dict(D=D, u=u, E=E, rets=rets, groups=groups, g=g, cov=cov, ev=ev)


def investor_events(ev, name):
    d = ev[ev.inv == name]
    pset, counts = profile_set(d)
    return d, pset, counts


def t1_line(c, d, counts):
    if not c.get("quarters"):
        return "%-28s no 13F holding matched" % c["inv"]
    nw = d[d.new]
    return ("%-28s %2d q %d-%d | hold %4.0f | top5 %3.0f%% | NEW %4d  NEW1 %4d  CONV %4d | with measures %3.0f%% | in "
            "set at q %3.0f%% | R3 %3.0f%% | 13F value matched %s%% | first weight %s%% | held %s q | open %s%%" % (
                c["inv"][:28], c["quarters"], c["first"], c["last"], c["nhold"], 100 * c["top5"], counts["NEW"],
                counts["NEW1"], counts["CONV"], 100 * nw.has_m.mean() if len(nw) else float("nan"),
                100 * nw.has_q.mean() if len(nw) else float("nan"),
                100 * nw.r3_q.fillna(False).astype(bool).mean() if len(nw) else float("nan"), fpct(c["v34"], 0),
                fpct(c["w_new"]), fnum(c["held"], 0), fpct(c["open"], 0)))


def investor_block(B, name, U, out):
    """T1-T4 for one investor (or a pooled group when name is a list of investor names). Returns a dict of the
    headline and the profile medians for the pooled profiles."""
    E, ev, groups = B["E"], B["ev"], B["groups"]
    pooled = isinstance(name, (list, tuple))
    label = name if not pooled else "the group"
    if pooled:
        parts = []
        for nm_ in name:
            d_, ps_, _ = investor_events(ev, nm_)
            parts.append(d_[d_[SETCOL[ps_]]])
        dprof_all = pd.concat(parts, ignore_index=True) if parts else ev.iloc[0:0]
        d = ev[ev.inv.isin(name)]
        pset = "each investor's own profile set"
    else:
        d, pset, counts = investor_events(ev, name)
        dprof_all = d[d[SETCOL[pset]]]
    dprof = dprof_all[dprof_all.has_m]
    out("profile set: %s (%d purchases, %d with measures at the quarter-end before the purchase quarter)" % (
        pset, len(dprof_all), len(dprof)))
    res = dict(name=name if not pooled else "pool", n=len(dprof), tries=0)
    # T2
    out("\nT2 profile and winners")
    if len(dprof) < MIN_N:
        out("too few purchases with measures (%d, %d needed)" % (len(dprof), MIN_N))
    else:
        top = dprof.sec_m.map(SECTOR_NAMES).value_counts(normalize=True).head(3)
        out("sectors of the purchases: %s; in the registered test universe (R3) %.0f%%; size fifth 5 (largest) %.0f%%, "
            "fifths 1-2 %.0f%%" % (", ".join("%s %.0f%%" % (k, 100 * v) for k, v in top.items()),
                                   100 * dprof.r3_m.fillna(False).astype(bool).mean(), 100 * (dprof.fifth_m == 5).mean(),
                                   100 * (dprof.fifth_m <= 2).mean()))
        profile_table(dprof, U, out)
    # T3
    out("\nT3 outcomes against matched stocks (x = excess return in points; beat = share ahead of the middle matched "
        "stock; win / lose = top / bottom fifth of the matched group; x2 = at least doubled; half = lost half or more)")
    out(OUT_HEAD)
    head = None
    for sname in ("NEW1", "NEW", "CONV"):
        dd = d[d[SETCOL[sname]]]
        out("%s: %d purchases" % (sname, len(dd)))
        for lab, nm_ in (("in the purchase quarter itself", "3"), ("12 months from the quarter-end", "12"),
                         ("36 months from the quarter-end", "36"), ("12 months from the filing", "12f"),
                         ("36 months from the filing", "36f"), ("while held", "h")):
            line, r = outcome_line("  " + lab, dd, nm_, E, groups, with_p=True)
            out(line)
    out("profile set by purchase years:")
    for nm_ in ("12", "36"):
        line, r = outcome_line("  all years, %s months" % nm_, dprof_all, nm_, E, groups, with_p=True)
        out(line)
        if nm_ == "12":
            head = r
        for e0, e1, lab in ERAS:
            line, _ = outcome_line("  %s, %s months" % (lab, nm_), dprof_all[(dprof_all.q >= e0) & (dprof_all.q <= e1)],
                                   nm_, E, groups)
            out(line)
    if head:
        out("HEADLINE (spec 8.2): mean 12-month excess of the profile set from the quarter-end %s pts, p %s (bar "
            "0.0015 = 0.025 / 17 looks), 90%% interval [%s, %s]" % (fpct(head["mean"], sign=True), fnum(head["p"], 4),
                                                                   fpct(head["lo"], sign=True), fpct(head["hi"], sign=True)))
    else:
        out("HEADLINE (spec 8.2): fewer than %d profile-set purchases with a 12-month outcome; not measured" % MIN_N)
    res["head"] = head
    # T4
    out("\nT4 look-alike score (fit = purchases to %d; check = purchases from %d; weights = median place against "
        "same-size sector peers; the lift's interval resamples single purchases, which come in clusters, so it is on "
        "the narrow side)" % (FIT_END, CHECK_START))
    if len(dprof) < MIN_N:
        out("too few purchases with measures")
        res["w"] = None
    elif pooled:
        out("(the pooled profile follows)")
        res["w"] = None                    # the pooled profile is printed by pooled_profile()
    else:
        tries, w, ss = lookalike_section(dprof, E, out, label)
        res["tries"], res["w"], res["ss"] = tries, w, ss
        out("\nT5 style and selection, 12 months from the quarter-end (did a stock with the same profile, in the same "
            "sector and quarter, do as well as the purchase?)")
        out(style_line("all years, profile from all purchases (in sample)", ss["all"]))
        out(style_line("check years, profile from the fit years", ss["chk"]))
    res["dprof"] = dprof
    return res


def pooled_style(tag, results, out):
    """T5 over a group: the investors' purchases and their own style benchmarks, put together"""
    out("\npooled %s, style and selection (each purchase against stocks with its own investor's profile):" % tag)
    for key, label in (("all", "all years, profile from all purchases (in sample)"),
                       ("chk", "check years, profile from the fit years")):
        parts = [r["ss"][key] for r in results if r.get("ss") and r["ss"].get(key) is not None]
        out(style_line(label, pd.concat(parts, ignore_index=True) if parts else None))


def pooled_profile(tag, results, E, out):
    """spec section 7: pooled weights = mean of the investors' fit-period medians (investors with a measurable fit
    set, at least POOL_MIN), then the same score, recall (on those investors' check purchases) and look-alike lines"""
    use = [r for r in results if r.get("w")]
    out("\npooled %s profile: %d investors with a fit and a check set (%d needed)" % (tag, len(use), POOL_MIN[tag]))
    if len(use) < POOL_MIN[tag]:
        out("not enough investors: no pooled profile")
        return 0
    tries = 0
    fit = pd.concat([r["dprof"][r["dprof"].q <= FIT_END] for r in use], ignore_index=True)
    chk = pd.concat([r["dprof"][r["dprof"].q >= CHECK_START] for r in use], ignore_index=True)
    rf, rc = fit.row_m.to_numpy(float).astype(np.int64), chk.row_m.to_numpy(float).astype(np.int64)
    secw = sector_shares(fit)
    for kind in ("P", "W"):
        a = {}
        for k in SCORE_KEYS:
            v = [r["w"]["raw" + kind][k] for r in use if np.isfinite(r["w"]["raw" + kind][k])]
            m = float(np.mean(v)) if len(v) >= POOL_MIN[tag] else float("nan")
            a[k] = m if (np.isfinite(m) and abs(m) >= W_MIN) else 0.0
        out(wline("pooled %s weights" % kind, a, None))
        res = score_block("pooled " + kind, a, E, rf, rc, secw, out)
        tries += int(res is not None)
        out("   paper candidate by the registered rule: %s" % ("yes" if candidate(res) else "no"))
    return tries


def report(load, save, out, part=1):
    t0 = time.time()
    out("%s  purchase study, part %d  config %s" % (VERSION, part, json.dumps(CFG, sort_keys=True)))
    out(LIMITS)
    B = build(load, out)
    if B is None:
        return
    E, ev, cov = B["E"], B["ev"], B["cov"]
    U = universe_wd(E)
    roster = [r["name"] for r in INVESTORS if r["group"] == "roster"]
    control = [r["name"] for r in INVESTORS if r["group"] == "control"]
    out("built %.0f s: stock-quarters %d, purchases %d" % (time.time() - t0, len(E), len(ev)))
    if part == 1:
        out("\n## 1. Stock set, matched groups and measures (plumbing)")
        out("quarter-end  stocks  in R3  sectors  cells  median cell  in sector-wide groups %")
        for t in [y * 100 + 12 for y in range(Q0 // 100, Q1 // 100 + 1)]:
            a = E[E.t == t]
            if len(a):
                out("%d  %6d  %5d  %7d  %5d  %11d  %6.1f" % (
                    t, len(a), int(a.in_r3.sum()), a.gsector.nunique(), a.cell.nunique(),
                    int(a.groupby("cell").size().median()), 100 * (a.grp != a.cell).mean()))
        out("share of stock-quarters with each measure (%):")
        for f in SCORE_FAMS + ["size"]:
            out("  %-10s %s" % (f, "  ".join("%s %.0f" % (k, 100 * E[k].notna().mean()) for k in KEYS if FAM[k] == f)))
        out("check of the outcome figures over the whole stock set (by construction about 50 / 20 / 20 / 0):")
        for nm_ in ("12", "36", "12L"):
            v = E["pl" + nm_].dropna()
            out("  window %-3s stock-quarters %6d  beat %.1f%%  win %.1f%%  lose %.1f%%  mean excess %+.2f pts" % (
                nm_, len(v), 100 * (v > 0.5).mean(), 100 * (v > 0.8).mean(), 100 * (v < 0.2).mean(),
                100 * E["x" + nm_].mean()))
        out("\n## 2. Books: coverage and activity (T1)")
        out("check against eq_conv_v2 (2026-11-21; per filer number there, per investor here): new positions, additions")
        for nm_, (n0, a0) in CONV_V2.items():
            c = cov[cov.inv == nm_]
            if len(c) and c.quarters.iloc[0]:
                out("  %-28s here %5d, %5d   eq_conv_v2 %5d, %5d" % (nm_[:28], int(c["new"].iloc[0]), int(c["add"].iloc[0]),
                                                                  n0, a0))
        out("columns: quarters filed, first-last | median holdings | median top-5 weight | purchases 2010-03..2025-12 by "
            "set | share of NEW with measures / inside the stock set at q / in R3 | share of 13F value matched to a CRSP "
            "common line | median weight of a new position | median quarters held (closed spells) | spells still open")
        for nm_ in roster + control:
            d, pset, counts = investor_events(ev, nm_)
            out(t1_line(cov[cov.inv == nm_].iloc[0].to_dict(), d, counts))
        res_r, res_c = [], []
        quiet = lambda *a: None  # noqa: E731
        for nm_ in roster:
            res_r.append(investor_block(B, nm_, U, quiet))
        for nm_ in control:
            res_c.append(investor_block(B, nm_, U, quiet))
        out("\n## 3. Roster pooled (16 investors; every purchase counts once)")
        investor_block(B, roster, U, out)
        hs = [r["head"]["mean"] for r in res_r if r.get("head")]
        out("equal-investor view: mean of the investors' own headline excess (investors with a measured headline: %d): "
            "%s pts; investors above zero: %d" % (len(hs), fpct(float(np.mean(hs)), sign=True) if hs else "-",
                                                  int(sum(1 for h in hs if h > 0))))
        tr = pooled_profile("roster", res_r, E, out)
        pooled_style("roster", res_r, out)
        out("\n## 4. Control pooled (6 investors not picked on their record)")
        investor_block(B, control, U, out)
        hs = [r["head"]["mean"] for r in res_c if r.get("head")]
        out("equal-investor view: mean of the investors' own headline excess (measured: %d): %s pts; above zero: %d" % (
            len(hs), fpct(float(np.mean(hs)), sign=True) if hs else "-", int(sum(1 for h in hs if h > 0))))
        tc = pooled_profile("control", res_c, E, out)
        pooled_style("control", res_c, out)
        ntr = sum(r["tries"] for r in res_r)
        nall = 10 + ntr + tr + tc               # 1.0.1 (M1): the control pool's lines are tries too (spec 8.2)
        out("\n## 5. Count of looks (spec 8.2)")
        out("headline lines: %d roster investors measured + 1 pool; look-alike outcome lines (tries under P1): roster "
            "investors %d, roster pool %d, control pool %d (control investors' own lines are not printed). With the ten "
            "investors read so far the bar for any of them is 0.025 / %d = %.5f" % (
                sum(1 for r in res_r if r.get("head")), ntr, tr, tc, nall, 0.025 / nall))
    else:
        names = roster[(part - 2) * BLOCK:(part - 1) * BLOCK]
        if not names:
            out("no investor in part %d (parts 2 .. %d)" % (part, 1 + int(math.ceil(len(roster) / float(BLOCK)))))
        for nm_ in names:
            inv = [r for r in INVESTORS if r["name"] == nm_][0]
            out("\n" + "=" * 110)
            out("## %s%s" % (nm_, ("  [%s]" % inv["note"]) if inv.get("note") else ""))
            d, pset, counts = investor_events(ev, nm_)
            out("T1 " + t1_line(cov[cov.inv == nm_].iloc[0].to_dict(), d, counts))
            investor_block(B, nm_, U, out)
    out("\ndone %.0f s" % (time.time() - t0))


# ------------------------------------------------------------------------------------- the user's own file (named)
def positions(load, save, out):
    """one row per purchase with company name and ticker, for the user's own eyes (spec section 9). Stored on WRDS as
    eq_rev_positions; prints counts only."""
    out("%s  positions (the user's own file; rows are stored, not printed)" % VERSION)
    B = build(load, out)
    if B is None:
        return
    ev, D = B["ev"], B["D"]
    cn = D["cnames"].copy()
    cn["permno"] = pd.to_numeric(cn.permno, errors="coerce")
    cn["namedt"], cn["nend"] = pd.to_datetime(cn.namedt), pd.to_datetime(cn.nend)
    cn = cn.dropna(subset=["permno"]).sort_values(["permno", "namedt"])
    k = ev[["permno", "q"]].drop_duplicates()
    k["d"] = k.q.map({int(x): ym_end(int(x)) for x in k.q.unique()})
    x = k.merge(cn, on="permno", how="left")
    hit = x[(x.d >= x.namedt) & (x.d <= x.nend)].drop_duplicates(["permno", "q"], keep="last")
    lastn = cn.drop_duplicates("permno", keep="last")[["permno", "ticker", "name"]]
    k = k.merge(hit[["permno", "q", "ticker", "name"]], on=["permno", "q"], how="left")
    k = k.merge(lastn.rename(columns={"ticker": "ticker_l", "name": "name_l"}), on="permno", how="left")
    k["ticker"], k["name"] = k.ticker.where(k.ticker.notna(), k.ticker_l), k["name"].where(k["name"].notna(), k.name_l)
    ev = ev.merge(k[["permno", "q", "ticker", "name"]], on=["permno", "q"], how="left")

    def inv(v):                       # a multiple from a yield; blank when the yield is not positive
        v = pd.to_numeric(v, errors="coerce")
        return (1.0 / v).where(v > 0)

    def pc(v):
        return 100.0 * pd.to_numeric(v, errors="coerce")

    P = pd.DataFrame({
        "investor": ev.inv, "group": ev.group, "company": ev["name"], "ticker": ev.ticker,
        "purchase_quarter": ["%dQ%d" % (int(q) // 100, (int(q) % 100) // 3) for q in ev.q],
        "first_seen_quarter_end": ev.q, "measures_as_of": ev.tm,
        "new_position": ev.new, "new_position_1pct": ev.new1, "addition": ev["add"], "conviction_purchase": ev.conv,
        "weight_pct": pc(ev.w), "rank_in_book": ev["rank"], "holdings_in_book": ev.nhold, "largest_weight_pct": pc(ev.w_max),
        "quarters_held": ev.x_qi - ev.qi + 1,
        "still_held_at_last_filing": ~ev.closed & (ev.x_qi >= ev.last_qi),        # 1.0.1 (N6)
        "reports_break_off": ~ev.closed & (ev.x_qi < ev.last_qi),                 # no sale seen: a gap in the reports
        "last_reported_quarter_end": ev.x_ym,
        "sector": ev.sec_q.where(ev.sec_q.notna(), ev.sec_m).map(SECTOR_NAMES),
        "market_value_bn": pd.to_numeric(ev.mcap_m, errors="coerce") / 1e9, "size_fifth_in_sector": ev.fifth_m,
        "in_test_universe": ev.r3_m,
        "pe": inv(ev.ep), "forward_pe": inv(ev.fep), "ev_ebit": inv(ev.ey), "ev_sales": inv(ev.sp),
        "price_to_book": inv(ev.bp), "fcf_yield_pct": pc(ev.fcfy), "dividend_yield_pct": pc(ev.dy),
        "roe_pct": pc(ev.roe), "return_on_capital_pct": pc(ev.roc), "gross_margin_pct": pc(ev.gm),
        "operating_margin_pct": pc(ev.opm), "fcf_margin_pct": pc(ev.fcfm), "piotroski": ev.pio,
        "loss_years_of_10": ev.s01, "sales_growth_1y_pct": pc(ev.sg), "sales_growth_3y_pct": pc(ev.gr3),
        "eps_growth_5y_pct": pc(ev.g02), "expected_eps_growth_pct": pc(ev.e04), "analyst_long_term_growth_pct": pc(ev.ltg),
        "net_debt_to_ebitda": ev.b01, "net_debt_to_assets_pct": pc(ev.lev),
        "share_count_3y_change_pct": pc(pd.to_numeric(ev.c04q, errors="coerce") - 1),
        "capex_to_sales_pct": pc(ev.c01), "return_12m_before_pct": pc(ev.mom), "return_6m_before_pct": pc(ev.p02),
        "vs_12m_high_pct": pc(ev.p03), "return_3y_before_pct": pc(ev.r36), "analysts": ev.n1, "holders_13f": ev.nown,
        "excess_in_purchase_quarter_pts": pc(ev.x3),
        "return_12m_pct": pc(ev.R12), "excess_12m_pts": pc(ev.x12), "place_12m": pc(ev.pl12),
        "return_36m_pct": pc(ev.R36), "excess_36m_pts": pc(ev.x36), "place_36m": pc(ev.pl36),
        "return_12m_from_filing_pct": pc(ev.R12f), "excess_12m_from_filing_pts": pc(ev.x12f),
        "return_36m_from_filing_pct": pc(ev.R36f), "excess_36m_from_filing_pts": pc(ev.x36f),
        "return_while_held_pct": pc(ev.Rh), "excess_while_held_pts": pc(ev.xh), "place_while_held": pc(ev.ph),
        "months_in_held_window": ev.mh,
    })
    for kk in KEYS:
        P["place_" + kk] = pc(ev["p_" + kk])
    P["result_12m"] = np.where(ev.pl12 > 0.8, "winner", np.where(ev.pl12 < 0.2, "loser", np.where(ev.pl12.notna(), "middle", "")))
    P["result_36m"] = np.where(ev.pl36 > 0.8, "winner", np.where(ev.pl36 < 0.2, "loser", np.where(ev.pl36.notna(), "middle", "")))
    P = P.sort_values(["group", "investor", "first_seen_quarter_end", "weight_pct"], ascending=[False, True, True, False])
    save("eq_rev_positions", P)
    out("stored on WRDS: eq_rev_positions, %d rows, %d columns; purchases per group: %s; with a company name %.0f%%; "
        "with measures %.0f%%; with a 12-month outcome %.0f%%" % (
            len(P), P.shape[1], ", ".join("%s %d" % (a, b) for a, b in P.group.value_counts().items()),
            100 * P.company.notna().mean(), 100 * ev.has_m.mean(), 100 * ev.x12.notna().mean()))
    out("ALL DONE")


# ------------------------------------------------------------------ industries and quartiles (1.1.0, A20 item 4)
MIN_CELL = 3
GROUP_NAMES = {"1010": "Energy", "1510": "Materials", "2010": "Capital goods", "2020": "Commercial and professional services",
               "2030": "Transportation", "2510": "Automobiles and components", "2520": "Consumer durables and apparel",
               "2530": "Consumer services", "2540": "Media (to 2018)", "2550": "Retailing (discretionary)",
               "3010": "Food and staples retailing", "3020": "Food, beverage and tobacco",
               "3030": "Household and personal products", "3510": "Health care equipment and services",
               "3520": "Pharma, biotech and life sciences", "4010": "Banks", "4020": "Diversified financials",
               "4030": "Insurance", "4040": "Real estate (to 2016)", "4510": "Software and services",
               "4520": "Technology hardware and equipment", "4530": "Semiconductors and equipment",
               "5010": "Telecommunication services", "5020": "Media and entertainment", "5510": "Utilities",
               "6010": "Equity REITs", "6020": "Real estate management and development"}
IND_NAMES = {"101010": "Energy equipment and services", "101020": "Oil, gas and consumable fuels", "151010": "Chemicals",
             "151020": "Construction materials", "151030": "Containers and packaging", "151040": "Metals and mining",
             "151050": "Paper and forest products", "201010": "Aerospace and defense", "201020": "Building products",
             "201030": "Construction and engineering", "201040": "Electrical equipment",
             "201050": "Industrial conglomerates", "201060": "Machinery", "201070": "Trading companies and distributors",
             "202010": "Commercial services and supplies", "202020": "Professional services",
             "203010": "Air freight and logistics", "203020": "Airlines", "203030": "Marine", "203040": "Road and rail",
             "203050": "Transportation infrastructure", "251010": "Auto components", "251020": "Automobiles",
             "252010": "Household durables", "252020": "Leisure products", "252030": "Textiles, apparel and luxury",
             "253010": "Hotels, restaurants and leisure", "253020": "Diversified consumer services", "254010": "Media (to 2018)",
             "255010": "Distributors", "255020": "Internet and direct marketing retail", "255030": "Multiline or broadline retail",
             "255040": "Specialty retail", "301010": "Food and staples retailing", "302010": "Beverages",
             "302020": "Food products", "302030": "Tobacco", "303010": "Household products", "303020": "Personal products",
             "351010": "Health care equipment and supplies", "351020": "Health care providers and services",
             "351030": "Health care technology", "352010": "Biotechnology", "352020": "Pharmaceuticals",
             "352030": "Life sciences tools and services", "401010": "Banks", "401020": "Thrifts and mortgage finance",
             "402010": "Diversified financial services", "402020": "Consumer finance", "402030": "Capital markets",
             "402040": "Mortgage REITs", "403010": "Insurance", "404010": "REITs (to 2016)",
             "404020": "REITs (to 2016)", "404030": "Real estate management (to 2016)",
             "451010": "Internet software and services (to 2018)", "451020": "IT services", "451030": "Software",
             "452010": "Communications equipment", "452020": "Technology hardware, storage and peripherals",
             "452030": "Electronic equipment and components", "452040": "Office electronics",
             "453010": "Semiconductors and equipment", "501010": "Diversified telecommunication",
             "501020": "Wireless telecommunication", "502010": "Media", "502020": "Entertainment",
             "502030": "Interactive media and services", "551010": "Electric utilities", "551020": "Gas utilities",
             "551030": "Multi-utilities", "551040": "Water utilities", "551050": "Independent power producers",
             "601010": "Equity REITs", "601020": "Real estate management and development",
             "602010": "Real estate management and development"}


def industry_codes(B):
    """GICS industry group and industry of every stock-quarter of E, dated as base_panel dates the sector"""
    E, gi = B["E"], B["D"]["gics"].copy()
    gi["gvkey"] = keynorm(gi.gvkey)
    x = E[["permno", "t", "t_end", "gvkey"]].dropna(subset=["gvkey"]).copy()
    x["gvkey"] = keynorm(x.gvkey)
    src = str(gi.src.iloc[0]) if len(gi) else "none"
    if src == "co_hgic":
        gi["indfrom"] = pd.to_datetime(gi.indfrom)
        gi["indthru"] = pd.to_datetime(gi.indthru).fillna(pd.Timestamp("2099-12-31"))
        y = x.merge(gi, on="gvkey", how="inner")
        y = y[(y.indfrom <= y.t_end) & (y.t_end <= y.indthru)].drop_duplicates(["permno", "t"], keep="last")
    else:
        y = x.merge(gi.drop_duplicates("gvkey"), on="gvkey", how="inner")
    y = y[["permno", "t", "ggroup", "gind"]].copy()
    for c in ("ggroup", "gind"):
        y[c] = y[c].astype(str).str.replace(r"\.0$", "", regex=True).replace({"nan": np.nan, "None": np.nan, "": np.nan})
    return y


def _share(v, base):
    return "%5.1f" % (100.0 * v / base) if base else "    -"


def industry_block(d, G, base, label, out):
    """d: profile-set purchases with measures (one investor or a pool); G: codes per (permno, t); base: the stock
    set's own counts {'sec': Series, 'grp': Series, 'ind': Series, 'n': int}"""
    out("profile-set purchases with measures: %d" % len(d))
    if len(d) < MIN_N:
        out("too few purchases (%d, %d needed): nothing printed" % (len(d), MIN_N))
        return
    x = d[["permno", "tm", "q", "sec_m"]].merge(G.rename(columns={"t": "tm"}), on=["permno", "tm"], how="left")
    early, late = x.q <= FIT_END, x.q >= CHECK_START
    ne, nl, n = int(early.sum()), int(late.sum()), len(x)
    era = lambda m, k: ("%5.1f" % (100.0 * k / m)) if m >= MIN_N else "    -"      # noqa: E731
    out("I1 sectors (share of purchases %%; early = purchases to %d, n %d; late = from %d, n %d; set = the stock set)" % (
        FIT_END, ne, CHECK_START, nl))
    out("  sector                          n    all  early   late    set")
    sec = x.sec_m.astype(str)
    for code, name in SECTOR_NAMES.items():
        m = sec == code
        k = int(m.sum())
        if k < MIN_CELL:
            continue
        out("  %-28s %4d  %s  %s  %s  %s" % (name[:28], k, _share(k, n), era(ne, int((m & early).sum())),
                                           era(nl, int((m & late).sum())), _share(base["sec"].get(code, 0), base["n"])))
    out("I2 industry groups with %d or more purchases (ratio = his share / the stock set's share)" % MIN_CELL)
    out("  group                                        n    all  early   late    set  ratio")
    shown = 0
    for code, k in x.ggroup.value_counts().items():
        if k < MIN_CELL:
            continue
        m = x.ggroup == code
        b = base["grp"].get(code, 0)
        ratio = (k / float(n)) / (b / float(base["n"])) if b else float("nan")
        out("  %s %-36s %4d  %s  %s  %s  %s  %5.1f" % (code, GROUP_NAMES.get(code, "")[:36], k, _share(k, n),
                                                    era(ne, int((m & early).sum())), era(nl, int((m & late).sum())),
                                                    _share(b, base["n"]), ratio))
        shown += k
    out("  in groups not printed or without a code: %s%%" % _share(n - shown, n).strip())
    out("I3 industries with %d or more purchases" % MIN_CELL)
    out("  industry                                       n    all    set  ratio")
    shown = 0
    for code, k in x.gind.value_counts().items():
        if k < MIN_CELL:
            continue
        b = base["ind"].get(code, 0)
        ratio = (k / float(n)) / (b / float(base["n"])) if b else float("nan")
        out("  %s %-36s %4d  %s  %s  %5.1f" % (code, IND_NAMES.get(code, "")[:36], k, _share(k, n), _share(b, base["n"]),
                                              ratio))
        shown += k
    out("  in industries not printed or without a code: %s%%" % _share(n - shown, n).strip())
    out("Q quartiles of the purchases (raw value as the measure is defined; place = inside the sector, 0-100)")
    out("  measure   n |      raw p25       p50       p75 | place p25  p50  p75")
    for k_ in KEYS:
        v = pd.to_numeric(d[k_], errors="coerce").dropna()
        pl = pd.to_numeric(d["p_" + k_], errors="coerce").dropna()
        if len(v) < MIN_N:
            out("  %-5s %5d |  (fewer than %d purchases with this measure)" % (k_, len(v), MIN_N))
            continue
        q = v.quantile([0.25, 0.5, 0.75]).to_numpy()
        qp = (100 * pl.quantile([0.25, 0.5, 0.75]).to_numpy()) if len(pl) >= MIN_N else [float("nan")] * 3
        out("  %-5s %5d | %12.4g %9.4g %9.4g |      %4.0f %4.0f %4.0f" % (k_, len(v), q[0], q[1], q[2], qp[0], qp[1], qp[2]))


def industries(load, save, out, part=1):
    """descriptive step of the verified-criteria work (A20 item 4): no return is read or printed"""
    t0 = time.time()
    out("%s  industries and quartiles of the purchases, part %d  (counts and shares only; cells of fewer than %d "
        "purchases are not printed; no return)" % (VERSION, part, MIN_CELL))
    quiet = lambda *a: None  # noqa: E731
    B = build(load, quiet)
    if B is None:
        out("PULLS INCOMPLETE: nothing computed")
        return
    E, ev = B["E"], B["ev"]
    G = industry_codes(B)
    Eg = E[["permno", "t", "gsector"]].merge(G, on=["permno", "t"], how="left")
    base = {"n": len(Eg), "sec": Eg.gsector.astype(str).value_counts().to_dict(),
            "grp": Eg.ggroup.value_counts().to_dict(), "ind": Eg.gind.value_counts().to_dict()}
    roster = [r["name"] for r in INVESTORS if r["group"] == "roster"]
    control = [r["name"] for r in INVESTORS if r["group"] == "control"]
    out("stock-quarters %d; with an industry group %.1f%%; with an industry %.1f%%; purchases %d" % (
        len(Eg), 100 * Eg.ggroup.notna().mean(), 100 * Eg.gind.notna().mean(), len(ev)))

    def prof(names):
        parts = []
        for nm_ in names:
            d_, ps_, _ = investor_events(ev, nm_)
            parts.append(d_[d_[SETCOL[ps_]] & d_.has_m])
        return pd.concat(parts, ignore_index=True) if parts else ev.iloc[0:0]
    if part == 1:
        out("\n## 0. The stock set (all stock-quarters): quartiles of the raw values")
        out("  measure        n |      raw p25       p50       p75")
        for k_ in KEYS:
            v = pd.to_numeric(E[k_], errors="coerce").dropna()
            q = v.quantile([0.25, 0.5, 0.75]).to_numpy() if len(v) else [float("nan")] * 3
            out("  %-5s %9d | %12.4g %9.4g %9.4g" % (k_, len(v), q[0], q[1], q[2]))
        out("\n## 1. Roster pooled (each investor's own profile set)")
        industry_block(prof(roster), G, base, "roster", out)
        out("\n## 2. Control pooled")
        industry_block(prof(control), G, base, "control", out)
    else:
        names = roster[(part - 2) * BLOCK:(part - 1) * BLOCK]
        if not names:
            out("no investor in part %d" % part)
        for nm_ in names:
            d_, ps_, _ = investor_events(ev, nm_)
            out("\n" + "=" * 110)
            out("## %s  (profile set %s)" % (nm_, ps_))
            industry_block(d_[d_[SETCOL[ps_]] & d_.has_m], G, base, nm_, out)
    out("\ndone %.0f s" % (time.time() - t0))

