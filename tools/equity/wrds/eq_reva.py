"""eq_reva (runs on WRDS Cloud): the purchase profile of the ADDED investors (V04_REGISTRATION.md addendum A22 item 4;
method A20 item 3 / A22 item 3; spec docs/research/equity/purchases/PURCHASE_STUDY_SPEC_v1.md section 3; as built
docs/research/equity/purchases/EQ_REVA_AS_BUILT.md). Seal-exempt job `added_purchase_profile`
(tools/equity/seal_exempt.json, SEAL_LOG.md).

The registered "eq_rev 1.2.0 = 1.1.0 plus a third group, 'added'" is built as this separate module, because eq_rev.py
must stay byte for byte as it is (the forward study's seal entry pins it). eq_rev 1.1.0 is imported, never copied, and
every definition comes from it: the 13F query, the books (R2 / A4 purchase sets NEW1 / NEW / CONV), the stock set,
the measure panel (37 measures at the quarter-end before the purchase quarter, places against sector peers and
against same-size sector peers), the purchase table, the profile-set rule, table T2's rows and the industry block.

pull(sql, save, load, out, budget=N)   prints, by name only, which stored data sets of eq_rev's report are present and
                                       which are missing (with the jobs that make them); then stores ONE new data set,
                                       reva_s34, with eq_rev's own 13F query for the filer numbers of the added group
                                       (all of them, once); resumable; prints "filer numbers with rows: n of m";
                                       ends with ALL PULLS COMPLETE (every needed set present and every filer number
                                       with rows) or what is left (set names; a count of filer numbers without rows)
report(load, save, out, names=[...])   for each investor named (and only those): one line of counts, then table T2 for
                                       his profile set (the columns the verdict rule reads: n, buys, peers, gap, fit,
                                       chk; the columns of eq_rev's T2 that need later prices are left empty, '-'),
                                       then the industry block as eq_rev.industries prints it. Fewer than 20 profile-set
                                       purchases with measures: the line of counts and "below 20: nothing can be
                                       verified"; no 13F row for his filer numbers: the line of counts and "NO 13F
                                       ROWS FOR THESE FILER NUMBERS: nothing can be said". Counts, shares,
                                       medians, places and gaps only: no company, no identifier, no single filing;
                                       nothing is stored (save is never called)

No outcome of these purchases is computed. eq_rev.add_outcomes is never called; the purchase table is made by
eq_rev.event_table from a copy of the measure panel whose outcome columns (eq_rev.OUTC windows and the return index
columns pidx, ti, sec) are all empty, so its 'while held' loop skips every row before it reads a return, and it is
given no return object and no matched-group object at all. report() refuses to print when any outcome column of the
purchase table holds a number, and when a printed T2 row holds anything but '-' in the later-price columns.
The return matrix of eq_rev (class Rets) is built because the measure panel needs it for the past 36-month price
change (measure r36, as in eq_rev); nothing after the quarter-end of a measure is read from it.

The added group is never pooled with the roster or the control group, and no figure of A19 is recomputed.

1.0.0 (2026-12-29): first version (A22 item 4; registered before any pull).
1.0.1 (2026-12-30): correction round 1 (purchases/EQ_REVA_CORRECTIONS_1_2026-12-29.md; no figure of T2 or of the
      industry block changes): pull prints "filer numbers with rows: n of m" and says ALL PULLS COMPLETE only when
      every filer number has rows and every needed set is present (F4); each needed set is tried once per pull, after
      the pull only reva_s34 again (F6); report prints "NO 13F ROWS FOR THESE FILER NUMBERS: nothing can be said"
      for an investor whose filer numbers have no row (F4); the outcome guard is a named function (outcome_guard).
1.0.2 (2026-12-30): correction round 2 (purchases/EQ_REVA_CORRECTIONS_2_2026-12-30.md; no figure of T2 or of the
      industry block changes): report prints "filer numbers with rows: n of m" for an investor with several filer
      numbers of which only some have rows (R3); the header also prints eq_rev's whole-file sha256 (R8); a guard that
      refuses prints one line of reason through out before it raises (R9).
"""
import hashlib
import json
import os
import re
import time

import numpy as np
import pandas as pd

import eq_rev as R

# >>> FROZEN INPUT
ADDED = json.loads("[{\"name\": \"David Einhorn\", \"group\": \"added\", \"mgrnos\": [42315], \"note\": \"Greenlight\"}, {\"name\": \"Chris Bloomstran\", \"group\": \"added\", \"mgrnos\": [11757], \"note\": \"Semper Augustus\"}, {\"name\": \"Joel Greenblatt\", \"group\": \"added\", \"mgrnos\": [12775], \"note\": \"Gotham; a book of about 900 names; the profile-set rule decides the set\"}, {\"name\": \"Chris Davis\", \"group\": \"added\", \"mgrnos\": [78320], \"note\": \"Davis Selected Advisers; reserve; firm-wide filer\"}, {\"name\": \"Guy Spier\", \"group\": \"added\", \"mgrnos\": [9118, 14885], \"note\": \"Aquamarine; reserve; two filers summed\"}, {\"name\": \"Christopher Begg\", \"group\": \"added\", \"mgrnos\": [13616], \"note\": \"East Coast Asset Management; reserve\"}, {\"name\": \"Thomas Russo\", \"group\": \"added\", \"mgrnos\": [39925], \"note\": \"Gardner Russo & Gardner; reserve\"}, {\"name\": \"Gavin Baker\", \"group\": \"added\", \"mgrnos\": [28301], \"note\": \"Atreides; reserve; files from 2020\"}]")
# <<< FROZEN INPUT

VERSION = "eq_reva-1.0.2"
REV_VERSION = "eq_rev-1.1.0"
REV_SHA256 = "8dcf46f3e1879525a86a2f610f443192431d913682da8db96efbd49cd7dbb40f"   # eq_rev.py 1.1.0, whole file
NO_ROWS = "NO 13F ROWS FOR THESE FILER NUMBERS: nothing can be said"
S34 = "reva_s34"                     # the one new stored data set
REV_S34 = "rev_s34"                  # eq_rev's name for it (its roster and control filers)
GROUP = "added"
# outcome columns of eq_rev's measure panel (add_outcomes): emptied in the copy given to event_table
OUT_COLS = [p + n for n in R.OUTC for p in ("R", "x", "pl")] + ["pidx", "ti", "sec"]
EV_OUT_COLS = OUT_COLS + ["Rh", "xh", "ph"]
T2_ROW = re.compile(r"^(\w+)\s+(\w+)\s*\|\s*(\d+)\s*\|\s*([\-\d.]+|-)\s+([\-\d.]+|-)\s*\|\s*([+\-\d.]+|-)\s+([+\-\d.]+|-)"
                    r"\s+([+\-\d.]+|-)\s*\|\s*([+\-\d.]+|-)\s+([+\-\d.]+|-)\s+([+\-\d.]+|-)\s*\|\s*([+\-\d.]+|-)\s*\|"
                    r"\s*([+\-\d.]+|-)\s*$")
T2_FEW = re.compile(r"^(\w+)\s+(\w+)\s*\|\s*(\d+)\s*\| \(fewer than \d+ purchases with the measure\)$")
# the stored data sets eq_rev's report reads, and the jobs that make them (re-queue a fresh copy of the job)
MAKERS = [("ref_", "eq_ref_pull_v1 (eq_ref.pull)"),
          ("rc_s34sec_", "eq_recall_pull_v3 (eq_recall.pull 1.2.x)"),
          ("rc_", "eq_recall_pull_v1 .. v3 (eq_recall.pull)"),
          ("rev_", "eq_rev_pull_v1 (eq_rev.pull)")]
LIMITS = ("Limits: accounts are Compustat figures as restated today, dated by the announcement date (P6); 13F shows "
          "US-listed long positions at quarter-ends; a firm-wide filer or a book of hundreds of names shows the "
          "firm, not one manager's choices; record rule v4 chose these investors with sight of "
          "their 2011-2025 holdings records (A22 item 1); places against same-size sector peers remove sector and "
          "size, not style. Printed for the added group only (A22 item 4): profile and industries, never pooled.")


def _self_sha():
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception:  # noqa: BLE001
        return "unavailable"


def _rev_sha():
    try:
        with open(os.path.abspath(R.__file__), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception:  # noqa: BLE001
        return "unavailable"


def _rev_ok():
    """eq_rev must be the registered 1.1.0 file (version string and whole-file sha256)"""
    if R.VERSION != REV_VERSION:
        return False
    try:
        with open(os.path.abspath(R.__file__), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest() == REV_SHA256
    except Exception:  # noqa: BLE001
        return False


def needed():
    """the stored data sets of eq_rev's report that this module reads (eq_rev's own rev_s34 is replaced by reva_s34)"""
    return [n for n in R._needed() if n != REV_S34]


def maker(name):
    for pre, job in MAKERS:
        if name.startswith(pre):
            return job
    return "unknown"


class _Investors:
    """eq_rev reads its module-level investor list in pull() and books(): for the time of one call it is replaced by
    the given list and put back afterwards, whatever happens"""

    def __init__(self, investors):
        self.inv = investors

    def __enter__(self):
        self.old = R.INVESTORS
        R.INVESTORS = [dict(r) for r in self.inv]
        return self

    def __exit__(self, *exc):
        R.INVESTORS = self.old
        return False


def _has(load, name):
    try:
        load(name)
        return True
    except Exception:  # noqa: BLE001
        return False


def _filers():
    return sorted({int(m) for r in ADDED for m in r["mgrnos"]})


def filers_with_rows(df, filers):
    """the filer numbers of the list that have at least one row in the 13F data set df (none when df is None)"""
    if df is None or "mgrno" not in getattr(df, "columns", []):
        return []
    have = set(pd.to_numeric(df["mgrno"], errors="coerce").dropna().astype(int).tolist())
    return [m for m in filers if m in have]


# ------------------------------------------------------------------------------------------------------------ pull
def pull(sql, save, load, out, budget=3000):
    out("%s pull (eq_rev %s imported)" % (VERSION, R.VERSION))
    if not _rev_ok():
        out("REFUSED: eq_rev is not the registered %s file: nothing pulled" % REV_VERSION)
        return
    have = [n for n in needed() if _has(load, n)]          # 1.0.1 (F6): each needed set is tried once per pull
    miss = [n for n in needed() if n not in have]
    out("stored data sets eq_rev's report needs: %d present, %d missing" % (len(have), len(miss)))
    out("  present: %s" % ", ".join(have))
    out("  missing: %s" % (", ".join(miss) if miss else "none"))
    for job in sorted({maker(n) for n in miss}):
        out("  to make the missing sets again, the lead re-queues a fresh copy of %s: %s" % (
            job, ", ".join(n for n in miss if maker(n) == job)))
    st = {}                          # what eq_rev.pull has seen of reva_s34 in this call

    def load_(name):                 # eq_rev.pull may step only rev_s34 (stored here as reva_s34)
        if name != REV_S34:
            return pd.DataFrame()
        if "seen" not in st:         # reva_s34 is loaded once inside eq_rev.pull (its step), never twice
            st["seen"] = _has(load, S34)
        if st["seen"] or st.get("saved"):
            return pd.DataFrame()
        raise KeyError(S34)

    def save_(name, df):
        if name != REV_S34:
            raise RuntimeError("only %s may be stored" % S34)
        save(S34, df)
        st["saved"] = True

    def out_(*a):
        s = " ".join(str(x) for x in a)
        if s.startswith(R.VERSION + " pull") or s.startswith("ALL PULLS COMPLETE") or s.startswith("left for the next"):
            return
        out(s.replace(REV_S34, S34))
    filers = _filers()
    out("13F filer numbers of the added group (%d investors): %d numbers" % (len(ADDED), len(filers)))
    with _Investors(ADDED):
        R.pull(sql, save_, load_, out_, budget=budget)
    try:                             # after the pull only reva_s34 is loaded again (once)
        df = load(S34)
    except Exception:  # noqa: BLE001
        df = None
    rows = filers_with_rows(df, filers)
    out("filer numbers with rows: %d of %d" % (len(rows), len(filers)))
    left = ([] if df is not None else [S34]) + miss
    if df is not None and len(rows) == len(filers) and not left:
        out("ALL PULLS COMPLETE")
        return
    parts = []
    if left:
        parts.append("stored data set missing: %s" % ", ".join(left))
    if len(rows) < len(filers):
        parts.append("filer numbers without rows: %d of %d" % (len(filers) - len(rows), len(filers)))
    out("left for the next run, or %s" % "; ".join(parts))


# ---------------------------------------------------------------------------------------------------------- report
def _build(load, out, investors, s34):
    """inputs (eq_rev.load_inputs, its seal cut), stock set, measure panel, books of the given investors and their
    purchase table without outcomes. Returns None (and prints what is missing) when a data set is missing."""
    def load_(name):
        return load(s34 if name == REV_S34 else name)
    caught = []
    D, miss = R.load_inputs(load_, lambda *a: caught.append(" ".join(str(x) for x in a)))
    if miss:
        out("PULLS INCOMPLETE (%s): nothing computed" % ", ".join(s34 if n == REV_S34 else n for n in miss))
        return None
    for s in caught:
        out(s)
    quiet = lambda *a: None  # noqa: E731
    u, msf, s = R.base_panel(D, quiet)
    rets = R.Rets(D["msf"], u, D["ff"])
    E = R.measure_panel(D, u, msf, s, rets, quiet)
    En = E.copy()
    for c in OUT_COLS:
        En[c] = np.nan
    with _Investors(investors):
        g, cov = R.books(D, quiet)
    ev = R.event_table(g, En, None, None)
    outcome_guard(ev, out)
    G = R.industry_codes({"E": E, "D": D})
    Eg = E[["permno", "t", "gsector"]].merge(G, on=["permno", "t"], how="left")
    base = {"n": len(Eg), "sec": Eg.gsector.astype(str).value_counts().to_dict(),
            "grp": Eg.ggroup.value_counts().to_dict(), "ind": Eg.gind.value_counts().to_dict()}
    h = D["s34"]
    fq = pd.DataFrame({"mgrno": pd.to_numeric(h.mgrno, errors="coerce"), "rdate": pd.to_datetime(h.rdate)}).dropna()
    fq["ym"] = fq.rdate.dt.year * 100 + fq.rdate.dt.month
    fq = fq[(fq.ym >= R.Q0) & (fq.ym <= R.Q1)].drop_duplicates(["mgrno", "ym"])
    return dict(D=D, E=E, ev=ev, cov=cov, G=G, base=base, fq=fq)


def _refuse(out, msg):
    """1.0.2 (R9): a guard that refuses prints one line of reason (no figure) through out, then raises"""
    if out is not None:
        out("REFUSED: %s" % msg)
    raise RuntimeError(msg)


def outcome_guard(ev, out=None):
    """refuses (raises) when any outcome column of the purchase table holds a number"""
    bad = [c for c in EV_OUT_COLS if c in ev.columns and pd.to_numeric(ev[c], errors="coerce").notna().any()]
    if bad:
        _refuse(out, "an outcome column of the purchase table holds a number: nothing printed")


def t2_rows(d, out=None):
    """eq_rev.profile_table's own rows for the profile-set purchases d, the later-price columns empty"""
    d = d.copy()
    for c in ("pl12", "pl36"):
        d[c] = np.nan
    lines = []
    R.profile_table(d, {}, lambda *a: lines.append(" ".join(str(x) for x in a)))
    rows = []
    for ln in lines:
        m = T2_ROW.match(ln)
        if m:
            if any(v != "-" for v in m.groups()[8:]):
                _refuse(out, "a later-price column of T2 holds a number: nothing printed")
            rows.append(ln)
        elif T2_FEW.match(ln):
            rows.append(ln)
    if len(rows) != len(R.KEYS):
        _refuse(out, "T2 rows: %d of %d read" % (len(rows), len(R.KEYS)))
    return rows


def investor_lines(B, inv, out):
    name = inv["name"]
    ev, cov = B["ev"], B["cov"]
    out("\n" + "=" * 110)
    out("## %s  [%s; group %s]" % (name, inv.get("note") or "-", inv.get("group") or GROUP))
    d, pset, counts = R.investor_events(ev, name)
    dprof_all = d[d[R.SETCOL[pset]]]
    dprof = dprof_all[dprof_all.has_m]
    c = cov[cov.inv == name]
    bq = int(c.quarters.iloc[0]) if len(c) and c.quarters.iloc[0] == c.quarters.iloc[0] else 0
    nfq = int(B["fq"].mgrno.isin([int(m) for m in inv["mgrnos"]]).sum())
    out("counts: filer-quarters %d (filer numbers %d) | book quarters %d | purchases NEW %d, NEW1 %d, CONV %d | with "
        "measures NEW %d, NEW1 %d, CONV %d | profile set %s: %d purchases, %d with measures" % (
            nfq, len(inv["mgrnos"]), bq, int(d.new.sum()), int(d.new1.sum()), int(d.conv.sum()), counts["NEW"],
            counts["NEW1"], counts["CONV"], pset, len(dprof_all), len(dprof)))
    nums = [int(m) for m in inv["mgrnos"]]
    nwith = int(B["fq"][B["fq"].mgrno.isin(nums)].mgrno.nunique())
    if len(nums) > 1 and 0 < nwith < len(nums):    # 1.0.2 (R3): some of several filer numbers without rows
        out("filer numbers with rows: %d of %d" % (nwith, len(nums)))
    if nfq == 0:                     # 1.0.1 (F4): no 13F row at all is not "too few purchases"
        out(NO_ROWS)
        return
    if len(dprof) < R.MIN_N:
        out("below 20: nothing can be verified")
        return
    rows = t2_rows(dprof, out)
    out("profile set: %s (%d purchases, %d with measures at the quarter-end before the purchase quarter)" % (
        pset, len(dprof_all), len(dprof)))
    out("\nT2 profile")
    top = dprof.sec_m.map(R.SECTOR_NAMES).value_counts(normalize=True).head(3)
    out("sectors of the purchases: %s; in the registered test universe (R3) %.0f%%; size fifth 5 (largest) %.0f%%, "
        "fifths 1-2 %.0f%%" % (", ".join("%s %.0f%%" % (k, 100 * v) for k, v in top.items()),
                               100 * dprof.r3_m.fillna(False).astype(bool).mean(), 100 * (dprof.fifth_m == 5).mean(),
                               100 * (dprof.fifth_m <= 2).mean()))
    out("measure fam  |    n |  buys peers |   gap   fit   chk | (five columns of eq_rev's T2 not computed: - - - | - "
        "| -)")
    for ln in rows:
        out(ln)
    out("buys = median place of the purchases inside their sector (0-1; 0.5 = middle); peers = the same for their "
        "same-size sector peers (same sector and size fifth); gap = median of place minus the peers' median (fit = "
        "purchases to %d, chk = from %d). The last five columns are left empty for the added group (A22 item 4)."
        % (R.FIT_END, R.CHECK_START))
    out("\nI industries and quartiles (as eq_rev.industries)")
    R.industry_block(dprof, B["G"], B["base"], name, out)


def _report(load, out, names, investors, s34):
    t0 = time.time()
    out("%s report   sha256 of this file: %s   (eq_rev %s imported, sha256 %s)" % (VERSION, _self_sha(), R.VERSION,
                                                                                _rev_sha()))
    if not _rev_ok():
        out("REFUSED: eq_rev is not the registered %s file: nothing computed" % REV_VERSION)
        return
    known = {r["name"]: r for r in investors}
    names = list(names or [])
    if not names or any(n not in known for n in names) or len(set(names)) != len(names):
        out("REFUSED: names must be investors of the group, each once: nothing computed")
        return
    out(LIMITS)
    B = _build(load, out, investors, s34)
    if B is None:
        return
    for n in names:
        investor_lines(B, known[n], out)
    out("\ndone %.0f s" % (time.time() - t0))


def report(load, save, out, names=None):
    """table T2 (profile columns) and the industry block for the added investors named; nothing is stored"""
    _report(load, out, names, ADDED, S34)
