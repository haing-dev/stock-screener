"""Smoke test for tools/equity/wrds/eq_reva.py (purchase profile of the added investors, V04_REGISTRATION A22 item 4)
on invented data (the invented world of tests/eq_rev_smoke.py, sections 1-3b, plus invented 13F books of the added
filer numbers; no WRDS data).

1. eq_rev.py is the registered file (sha256 8dcf46f3...), unchanged; eq_reva pins the same hash.
2. pull(): prints present and missing stored sets by name with the jobs that make them; stores only reva_s34 with
   eq_rev's own 13F query (the query text equals eq_rev's for its own filers, filer list replaced by the 9 added
   numbers); pulls nothing else even when rev_* sets are missing; resumable; ALL PULLS COMPLETE / what is left;
   eq_rev's investor list is put back.
3. A roster investor through eq_reva's path: profile-set line, sectors line, T2 rows (n, buys, peers, gap, fit, chk)
   and the industry block equal eq_rev's own report() and industries() lines; the later-price columns are '-'.
   The same holds for an added investor against eq_rev's full path (build with outcomes, investor_block).
4. report(): only the investors named are printed (no other name, no other filer number, no identifier of the
   world); no outcome or return word or column (list made from eq_rev's outcome printing); the lead's parser reads
   the T2 rows; below 20 -> one line of counts and "below 20: nothing can be verified"; two filer numbers summed;
   counts equal eq_rev's books; save is never called; unknown / duplicate / no names refused; missing data refused;
   a different eq_rev refused.
5. No outcome code runs: add_outcomes, window_returns, outcome_line, universe_wd, boot_q, placebo_p, lookalike and
   Rets.fwd raise if called; event_table gets no return or group object and its outcome columns are empty.
6. Seal: the three jobs pass with the module's code hash and eq_rev's pin; other functions, names, arguments,
   steps are refused; earlier jobs keep their line.
7. Planted faults: copies of eq_reva.py with one fault each must fail the checks above (all caught).
1.0.1 (correction round 1, purchases/EQ_REVA_CORRECTIONS_1_2026-12-29.md) adds: the frozen list against
   docs/research/equity/inventory/frozen_investors.csv (no filer number typed in this test, F7); "filer numbers with
   rows: n of m" and ALL PULLS COMPLETE only when every number has rows (F4); each needed set loaded once per pull,
   after the pull only reva_s34 (F6); the budget; NO 13F ROWS line in the report (F4); each guard triggered (each
   outcome column of the purchase table, each of T2's five later-price columns, an eq_rev.py with the right version
   and one changed byte); every field of the counts line against an independent count; the order of the profile-set
   line; exactly 20 purchases with measures (printed) and 19 (not); the share in R3 with missing values; the limits
   text; T2 and the industry block printed by 1.0.0 (from git history, sha256 67ad8ff3...) and 1.0.1 are the same.
1.0.2 (correction round 2, purchases/EQ_REVA_CORRECTIONS_2_2026-12-30.md) adds: an invented investor (Russo) with
   profile-set purchases without measures, whose counts, profile-set, sectors lines, T2 rows and industry block equal
   eq_rev's own output line by line; eq_rev's T2 is given purchases with measures only; the T2 row-count guard; the
   investor list put back after an error inside the swap (pull and _build); the job named for each prefix; the
   seal-cut line; the header's group label and eq_rev's sha256; the per-investor "filer numbers with rows" line (R3);
   the reason line of each refusing guard; the planted-fault run counts only behaviour checks (the pin rewritten).

python3 tests/eq_reva_smoke.py   ->  REVA SMOKE OK
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "tools", "equity", "wrds")
JOBS = os.path.join(HERE, "..", "tools", "wrdsq", "jobs")
sys.path.insert(0, LIB)
sys.path.insert(0, os.path.join(HERE, "..", "tools", "equity"))
import eq_rev as V  # noqa: E402
import eq_reva as A  # noqa: E402
import seal_check as SC  # noqa: E402

REV_FILE = os.path.join(LIB, "eq_rev.py")
REVA_FILE = os.path.join(LIB, "eq_reva.py")
REV_SHA = "8dcf46f3e1879525a86a2f610f443192431d913682da8db96efbd49cd7dbb40f"
INVENTORY = os.path.join(HERE, "..", "docs", "research", "equity", "inventory", "frozen_investors.csv")
NCHK = [0]


def ok(cond, msg):
    NCHK[0] += 1
    if not cond:
        raise AssertionError(msg)


# --------------------------------------------------------------------------------------- 1. eq_rev.py unchanged
ok(hashlib.sha256(open(REV_FILE, "rb").read()).hexdigest() == REV_SHA, "eq_rev.py changed")
ok(A.REV_SHA256 == REV_SHA and V.VERSION == A.REV_VERSION == "eq_rev-1.1.0", "eq_reva pins eq_rev 1.1.0")
print("eq_rev.py unchanged (sha256 %s...): OK" % REV_SHA[:12])


# ------------------------------------------------- 1b. the frozen list against the inventory (F7; no number typed here)
def inventory_numbers(names):
    """filer numbers of each name from frozen_investors.csv: mgrnos, or known_mgrnos where mgrnos is empty"""
    inv = pd.read_csv(INVENTORY, dtype=str).fillna("")
    res = {}
    for nm in names:
        r = inv[inv.name == nm]
        ok(len(r) == 1, "inventory: one row for %s" % nm)
        txt = r.mgrnos.iloc[0].strip() or r.known_mgrnos.iloc[0].strip()
        res[nm] = sorted(int(x) for x in txt.split())
    return res


ADDED_NAMES = [r["name"] for r in A.ADDED]
INV_NUM = inventory_numbers(ADDED_NAMES)


def check_frozen_list(M):
    ok([r["name"] for r in M.ADDED] == ADDED_NAMES and len(ADDED_NAMES) == 8, "eight added investors")
    for r in M.ADDED:
        ok(sorted(int(m) for m in r["mgrnos"]) == INV_NUM[r["name"]] and len(r["mgrnos"]) == len(set(r["mgrnos"])),
           "filer numbers of %s equal the inventory" % r["name"])


check_frozen_list(A)
ok(all(INV_NUM[n] for n in ADDED_NAMES), "every added investor has filer numbers in the inventory")
print("frozen list = inventory (mgrnos / known_mgrnos) for the %d added investors: OK" % len(ADDED_NAMES))

# ------------------------------------------------------------------------------- the invented world of eq_rev_smoke
WP = os.path.join(HERE, "eq_rev_smoke.py")
_src = open(WP, encoding="utf-8").read()
_cut = _src.index("# ----------------------------------------------------------------------------------------------- "
                  "4. books and flags")
W = {"__file__": WP, "__name__": "eq_rev_world"}
exec(compile(_src[:_cut], WP, "exec"), W)          # noqa: S102  (our own test file: sections 1-3b build the world)
ROSTER_INV = V.INVESTORS                            # the original object (must be put back after every call)

N1 = {n: INV_NUM[n][0] for n in ADDED_NAMES}       # first filer number of each investor (from the inventory)
added = []
added += W["simulate"]("David Einhorn", [(N1["David Einhorn"], 200912, 202512, 1.0)], "random", 200912, 202512, 101)
added += W["simulate"]("Joel Greenblatt", [(N1["Joel Greenblatt"], 200912, 202512, 1.0)], "random", 200912, 202512,
                       102, k=120, swap=12)
added += W["simulate"]("Chris Bloomstran", [(N1["Chris Bloomstran"], 202303, 202412, 1.0)], "random", 202303, 202412,
                       103, k=12, swap=1)
ok(len(INV_NUM["Guy Spier"]) == 2, "Spier: two filer numbers in the inventory")
added += W["simulate"]("Guy Spier", [(INV_NUM["Guy Spier"][0], 200912, 201712, 1.0),
                                     (INV_NUM["Guy Spier"][1], 201803, 202512, 1.0)], "random", 200912, 202512, 104)
added += W["simulate"]("Chris Davis", [(N1["Chris Davis"], 200912, 202512, 1.0)], "momentum", 200912, 202512, 105)
# 1.0.2: Thomas Russo has profile-set purchases WITHOUT measures beside more than 20 with them: a foreign-incorporated
# line (not in the stock set) bought in five spells, and the stock listed in 2015-05 bought in 2015-06 (no measure at
# the quarter-end before)
added += W["simulate"]("Thomas Russo", [(N1["Thomas Russo"], 200912, 202512, 1.0)], "random", 200912, 202512, 106,
                       extra=[("F", 201103, 201112, 300000), ("F", 201306, 201312, 300000), ("F", 201603, 201609, 300000),
                              ("F", 201903, 201906, 300000), ("F", 202103, 202109, 300000), (13, 201506, 201612, 900000)])
# Christopher Begg, Gavin Baker: no rows in the invented reva_s34 (the NO 13F ROWS case)
REVA = pd.DataFrame(added, columns=["mgrno", "rdate", "cusip", "sh", "px34"])
STORE = dict(W["wstore"])
STORE["reva_s34"] = REVA
STORE["both_s34"] = pd.concat([STORE["rev_s34"], REVA], ignore_index=True)
_csv = {}


def load(n):
    if n not in _csv:
        _csv[n] = W["roundtrip"](STORE[n])
    return _csv[n].copy()


def load_without(*names):
    def f(n):
        if n in names:
            raise KeyError(n)
        return load(n)
    return f


def run(fn, *a, **k):
    lines = []
    fn(*a, out=lambda *x: lines.append(" ".join(str(v) for v in x)), **k)
    return lines


def block(lines, name):
    """lines of one investor's block: from '## name' to the next separator or 'done'"""
    i = next(k for k, s in enumerate(lines) if s.startswith("## " + name))
    j = next((k for k in range(i + 1, len(lines)) if lines[k].lstrip("\n").startswith("=" * 60)
              or lines[k].lstrip("\n").startswith("done")), len(lines))
    return lines[i:j]


# eq_rev's own reference lines (computed once with the registered module)
def _q(*a):
    pass


REF_REP = run(lambda out: V.report(load, lambda n, d: None, out, part=2))
REF_IND = run(lambda out: V.industries(load, lambda n, d: None, out, part=2))
ok(V.INVESTORS is ROSTER_INV, "world: investor list")


def ref_added_t2(name):
    """eq_rev's FULL path (build with outcomes, investor_block) for an added investor: the T2 rows it prints"""
    V.INVESTORS = A.ADDED
    try:
        def ld(n):
            return load("reva_s34" if n == "rev_s34" else n)
        B = V.build(ld, _q)
        L = []
        V.investor_block(B, name, {}, lambda *x: L.append(" ".join(str(v) for v in x)))
        g, _ = V.books(B["D"], _q)
    finally:
        V.INVESTORS = ROSTER_INV
    return L, g, B


REF_EIN, G_ADDED, FULL = ref_added_t2("David Einhorn")
REF_RUS = []
V.investor_block(FULL, "Thomas Russo", {}, lambda *x: REF_RUS.append(" ".join(str(v) for v in x)))


def _ref_ind_added():
    """eq_rev.industries itself for the added investors (their entries read as roster, so that its parts print them):
    the industry block eq_rev prints for the same purchases"""
    V.INVESTORS = [dict(r, group="roster") for r in A.ADDED]
    try:
        def ld(n):
            return load("reva_s34" if n == "rev_s34" else n)
        k = [r["name"] for r in A.ADDED].index("Thomas Russo")
        return run(lambda out: V.industries(ld, lambda n, d: None, out, part=2 + k // V.BLOCK))
    finally:
        V.INVESTORS = ROSTER_INV


REF_IND_ADDED = _ref_ind_added()


def t1_numbers(name):
    """eq_rev's own T1 line for the investor (full path): quarters and NEW / NEW1 / CONV with measures"""
    c = FULL["cov"][FULL["cov"].inv == name]
    d, ps, counts = V.investor_events(FULL["ev"], name)
    ln = V.t1_line(c.iloc[0].to_dict(), d, counts)
    m = re.search(r"(\d+) q .*NEW\s+(\d+)\s+NEW1\s+(\d+)\s+CONV\s+(\d+)", ln)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))) if m else (0, 0, 0, 0)
LEAD_ROW = re.compile(r"^(\w+)\s+(\w+)\s*\|\s*(\d+)\s*\|\s*([\-\d.]+|-)\s+([\-\d.]+|-)\s*\|\s*([+\-\d.]+|-)\s+([+\-\d.]+|-)\s+"
                      r"([+\-\d.]+|-)\s*\|\s*([+\-\d.]+|-)\s+([+\-\d.]+|-)\s+([+\-\d.]+|-)\s*\|\s*([+\-\d.]+|-)\s*\|\s*"
                      r"([+\-\d.]+|-)")     # the lead's parser (rev_private/parse_did.py), copied


def t2_fields(lines):
    out = {}
    for s in lines:
        m = LEAD_ROW.match(s)
        if m:
            out[m.group(1)] = m.groups()
    return out


# forbidden words: eq_rev's outcome printing (OUT_HEAD, T3 / HEADLINE / T4 / T5 texts, profile_table's outcome columns)
FORBID = sorted({t.strip("%") for t in V.OUT_HEAD.split() if (t.endswith("%") or "(" in t) and re.search(r"[a-z]", t)} | {
    "mean x", "med x", "interval", "window",
    "beat", "excess", "return", "returns", "outcome", "outcomes", "worked", "did not", "w-d12", "w-d36", "any stock",
    "HEADLINE", "held", "look-alike", "lift", "selection", "style and", "placebo", "winners", "win", "lose", "doubled",
    "lost half", "months from the quarter-end", "from the filing", "matched stocks over"})
NAMES_ALL = [r["name"] for r in ROSTER_INV] + [r["name"] for r in A.ADDED]
CUS = set(str(c) for c in W["cus"])


def has_word(text, w):
    if re.fullmatch(r"[\w\- ]+", w):
        return re.search(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", text, re.I) is not None
    return w.lower() in text.lower()


# ------------------------------------------------------------------------------------------------------- 2. pull()
def mk_sql(queries, ids=None):
    """invented WRDS: the 13F query returns one row for each filer number in ids (default: every number it asks for)"""
    def sql(q):
        queries.append(q)
        if "from tfn.s34 limit 1" in q:
            return pd.DataFrame(columns=["fdate", "mgrno", "rdate", "cusip", "shares", "prc"])
        if "from tfn.s34 where" in q:
            asked = [int(x) for x in re.search(r"mgrno in \(([\d,]+)\)", q).group(1).split(",")]
            got = [m for m in asked if ids is None or m in ids]
            return pd.DataFrame({"mgrno": got, "rdate": ["2010-03-31"] * len(got), "cusip": ["X"] * len(got),
                                 "sh": [1.0] * len(got), "px34": [2.0] * len(got)})
        if "limit 1" in q:
            return pd.DataFrame(columns=["permno", "yyyymm", "mthprc", "mthcumfacshr", "ticker", "issuernm"])
        return pd.DataFrame({"permno": [1], "yyyymm": [201003], "px": [2.0], "fac": [1.0]})
    return sql


def eqrev_query():
    qs, st = [], {}
    V.pull(mk_sql(qs), lambda n, d: st.__setitem__(n, d), lambda n: (_ for _ in ()).throw(KeyError(n)), _q)
    return [q for q in qs if "from tfn.s34 where" in q][0]


EQREV_Q = eqrev_query()
ADDED_IDS = sorted({m for n in ADDED_NAMES for m in INV_NUM[n]})


def check_pull(M):
    pst = {n: pd.DataFrame({"x": [1]}) for n in V._needed() if n not in ("rev_s34", "rc_fqx2", "rev_names")}
    saved, qs, log = [], [], []
    NEED = [n for n in V._needed() if n != "rev_s34"]

    def ld(n):
        log.append(("load", n))
        if n not in pst:
            raise KeyError(n)
        return pst[n]

    def sv(n, d):
        saved.append(n)
        pst[n] = d

    def sql_log(sq):
        def f(q):
            log.append(("sql", q))
            return sq(q)
        return f
    L = run(M.pull, sql_log(mk_sql(qs)), sv, ld)
    t = "\n".join(L)
    ok(V.INVESTORS is ROSTER_INV, "pull: eq_rev's investor list put back")
    ok(saved == ["reva_s34"], "pull stores only reva_s34: %s" % saved)
    s34q = [q for q in qs if "from tfn.s34 where" in q]
    ok(len(s34q) == 1, "one 13F query")
    ids = [int(x) for x in re.search(r"mgrno in \(([\d,]+)\)", s34q[0]).group(1).split(",")]
    ok(ids == ADDED_IDS and len(ids) == 9, "the 9 added filer numbers: %s" % ids)
    ok(re.sub(r"mgrno in \([\d,]+\)", "", s34q[0]) == re.sub(r"mgrno in \([\d,]+\)", "", EQREV_Q), "eq_rev's own query")
    ok(not [q for q in qs if "msf_v2" in q or "stocknames" in q], "nothing else pulled (rev_fac, rev_names)")
    ok(re.search(r"missing: .*rc_fqx2.*rev_names", t) or re.search(r"missing: .*rev_names.*rc_fqx2", t), "missing listed")
    ok("2 missing" in t and "%d present" % (len(V._needed()) - 3) in t, "present / missing counts")
    ok("eq_rev_pull_v1" in t and "eq_recall_pull" in t, "jobs that make the missing sets named")
    ok("present: " in t and "rev_s34," not in t.replace("reva_s34", ""), "eq_rev's rev_s34 is not needed")
    ok(L[-1].startswith("left for the next run") and "rc_fqx2" in L[-1] and "rev_names" in L[-1]
       and "reva_s34" not in L[-1] and "without rows" not in L[-1], "what is left: %s" % L[-1])
    ok("filer numbers with rows: 9 of 9" in L, "filer numbers with rows (all)")
    ok("reva_s34" in t and not re.search(r"(?<!a_)\brev_s34\s+rows", t), "pull line names reva_s34")
    # F6: each needed set loaded once, all before the 13F query; reva_s34 once inside eq_rev's step, once after
    loads = [n for k, n in log if k == "load"]
    for n in NEED:
        ok(loads.count(n) == 1, "F6: %s loaded once (%d)" % (n, loads.count(n)))
    ok(set(loads) <= set(NEED) | {"reva_s34"}, "F6: nothing else loaded: %s" % sorted(set(loads) - set(NEED)))
    iq = next(i for i, (k, q) in enumerate(log) if k == "sql" and "from tfn.s34 where" in q)
    ok(all(i < iq for i, (k, n) in enumerate(log) if k == "load" and n in NEED), "F6: needed sets looked at first")
    ok(loads.count("reva_s34") == 2 and log[-1] == ("load", "reva_s34"), "F6: reva_s34 loaded twice: %d" %
       loads.count("reva_s34"))
    # resumable, then complete
    qs.clear()
    log.clear()
    pst["rc_fqx2"] = pst["rev_names"] = pd.DataFrame({"x": [1]})
    L = run(M.pull, mk_sql(qs), sv, ld)
    loads = [n for k, n in log if k == "load"]
    ok(not [q for q in qs if "from tfn.s34 where" in q] and L[-1] == "ALL PULLS COMPLETE" and saved == ["reva_s34"]
       and L[-2] == "filer numbers with rows: 9 of 9", "resumable and complete: %s" % L[-2:])
    ok(all(loads.count(n) == 1 for n in NEED) and loads.count("reva_s34") == 2, "F6 (resumed): %s" % loads)
    ok(V.INVESTORS is ROSTER_INV, "pull: list put back (2)")
    # F4: two filer numbers bring no row: not complete; a count, never a number
    del pst["reva_s34"]
    saved.clear()
    some = ADDED_IDS[:3] + ADDED_IDS[5:]
    L = run(M.pull, mk_sql([], ids=some), sv, ld)
    t = "\n".join(L)
    ok(saved == ["reva_s34"] and "filer numbers with rows: 7 of 9" in L, "F4: 7 of 9: %s" % L[-2:])
    ok(L[-1] == "left for the next run, or filer numbers without rows: 2 of 9", "F4: what is left: %s" % L[-1])
    ok("ALL PULLS COMPLETE" not in t, "F4: not complete")
    for m in ADDED_IDS:
        ok(not re.search(r"(?<!\d)%d(?!\d)" % m, t), "F4: no filer number printed")
    L = run(M.pull, mk_sql([]), sv, ld)
    ok(L[-1] == "left for the next run, or filer numbers without rows: 2 of 9", "F4: stored set kept: %s" % L[-1])
    # the 13F query fails: nothing stored, the last line says reva_s34 is left
    del pst["reva_s34"]
    saved.clear()

    def bad_sql(q):
        if "from tfn.s34 where" in q:
            raise RuntimeError("query failed")
        return mk_sql([])(q)
    L = run(M.pull, bad_sql, sv, ld)
    ok("reva_s34" in L[-1] and L[-1].startswith("left for the next run") and "FAILED" in "\n".join(L)
       and "filer numbers with rows: 0 of 9" in L and not saved, "failed query: %s" % L[-1])
    # the budget reaches eq_rev.pull
    L = run(M.pull, mk_sql([]), sv, ld, budget=-1)
    ok(not saved and any(s_.startswith("budget reached before reva_s34") for s_ in L) and "reva_s34" in L[-1],
       "budget -1: nothing pulled: %s" % L[-2:])
    got = []
    real = V.pull
    try:
        V.pull = lambda sql, save, load, out, budget=3000: got.append(budget)
        run(M.pull, mk_sql([]), sv, ld, budget=1234)
        run(M.pull, mk_sql([]), sv, ld)
    finally:
        V.pull = real
    ok(got == [1234, 3000], "budget passed to eq_rev.pull: %s" % got)


# ----------------------------------------------------------------------------------------------- 3-5. report()
class Boom(Exception):
    pass


GUARDED = ["add_outcomes", "window_returns", "outcome_line", "universe_wd", "boot_q", "placebo_p", "lookalike",
           "lookalike_section", "look_outcome", "style_selection", "investor_block"]


def guarded(fn):
    """run fn with every outcome function of eq_rev raising; record event_table's arguments and result"""
    saved = {k: getattr(V, k) for k in GUARDED}
    fwd, et = V.Rets.fwd, V.event_table
    calls = []

    def boom(*a, **k):
        raise Boom("an outcome function was called")

    def et_spy(g, E, rets, groups):
        r = et(g, E, rets, groups)
        calls.append((rets, groups, r))
        return r
    try:
        for k in GUARDED:
            setattr(V, k, boom)
        V.Rets.fwd = boom
        V.event_table = et_spy
        return fn(), calls
    finally:
        for k, f in saved.items():
            setattr(V, k, f)
        V.Rets.fwd = fwd
        V.event_table = et


NAMED = ["David Einhorn", "Chris Bloomstran", "Joel Greenblatt", "Christopher Begg", "Thomas Russo"]
COUNTS = re.compile(r"^counts: filer-quarters (\d+) \(filer numbers (\d+)\) \| book quarters (\d+) \| purchases NEW (\d+), "
                    r"NEW1 (\d+), CONV (\d+) \| with measures NEW (\d+), NEW1 (\d+), CONV (\d+) \| profile set (\w+): (\d+) "
                    r"purchases, (\d+) with measures$")
# the registered limits text (typed here on purpose: a change in the module must show)
EXPECTED_LIMITS = (
    "Limits: accounts are Compustat figures as restated today, dated by the announcement date (P6); 13F shows "
    "US-listed long positions at quarter-ends; a firm-wide filer or a book of hundreds of names shows the firm, not "
    "one manager's choices; record rule v4 chose these investors with sight of their 2011-2025 holdings records (A22 "
    "item 1); places against same-size sector peers remove sector and size, not style. Printed for the added group "
    "only (A22 item 4): profile and industries, never pooled.")
NO_ROWS = "NO 13F ROWS FOR THESE FILER NUMBERS: nothing can be said"


def independent_counts(name, s34, full_ev, g_all):
    """every field of the counts line, counted here from the invented 13F rows, eq_rev's own books (g) and eq_rev's
    full-path purchase table (with outcomes), with the profile-set rule of PURCHASE_STUDY_SPEC_v1 section 3"""
    nums = INV_NUM[name]
    h = s34[pd.to_numeric(s34.mgrno).isin(nums)].copy()
    rd = pd.to_datetime(h.rdate)
    ym = rd.dt.year * 100 + rd.dt.month
    h = h[(ym >= V.Q0) & (ym <= V.Q1)]
    nfq = int(h.assign(rd=pd.to_datetime(h.rdate)).drop_duplicates(["mgrno", "rd"]).shape[0])
    g = g_all[g_all.inv == name]
    bq = int(g.qi.nunique())
    gp = g[(g.ym >= V.P0) & (g.ym <= V.P1)]
    new, new1, conv = int(gp.new.sum()), int((gp.new & (gp.w >= 0.01)).sum()), int((gp.conv_a | gp.conv_b).sum())
    e = full_ev[full_ev.inv == name]
    col = {"NEW1": "new1", "CONV": "conv", "NEW": "new"}
    m = {k: int((e[c].astype(bool) & e.has_m.astype(bool)).sum()) for k, c in col.items()}
    pset = next((k for k in ("NEW1", "CONV", "NEW") if m[k] >= 40), None) or max(("NEW1", "CONV", "NEW"),
                                                                              key=lambda k: m[k])
    return (nfq, len(nums), bq, new, new1, conv, m["NEW"], m["NEW1"], m["CONV"], pset, int(e[col[pset]].sum()),
            m[pset])


def counts_of(lines):
    c = [COUNTS.match(x) for x in lines if x.startswith("counts: ")]
    ok(len(c) == 1 and c[0], "one counts line, every field read: %s" % [x for x in lines if x.startswith("counts")])
    gr = c[0].groups()
    return tuple(gr[9] if i == 9 else int(v) for i, v in enumerate(gr))


def check_report(M):
    sv, pts = [], []
    real_pt = V.profile_table

    def pt_spy(d, U, out):
        pts.append((sorted(set(d.inv)), len(d), bool(d.has_m.all())))
        return real_pt(d, U, out)
    try:
        V.profile_table = pt_spy
        L, calls = guarded(lambda: run(M.report, load, lambda n, d: sv.append(n), names=NAMED))
    finally:
        V.profile_table = real_pt
    t = "\n".join(L)
    # header: this file's and eq_rev's whole-file sha256; the seal-cut line of eq_rev.load_inputs before the first block
    ok(re.fullmatch(r"eq_reva-\d+\.\d+\.\d+ report   sha256 of this file: [0-9a-f]{64}   \(eq_rev eq_rev-1\.1\.0 "
                    r"imported, sha256 %s\)" % REV_SHA, L[0]) is not None, "header: %s" % L[0][:160])
    seal_l = [i for i, x in enumerate(L) if x.startswith("seal: every input cut at 2025-12-31 on load (")]
    ok(len(seal_l) == 1 and seal_l[0] < min(i for i, x in enumerate(L) if x.startswith("## ")), "seal-cut line")
    # eq_rev's T2 gets only purchases with measures, one call per investor with 20 or more
    ok([p_[0] for p_ in pts] == [["David Einhorn"], ["Joel Greenblatt"], ["Thomas Russo"]] and all(p_[2] for p_ in pts),
       "T2 input: purchases with measures only: %s" % pts)
    ok(V.INVESTORS is ROSTER_INV, "report: eq_rev's investor list put back")
    ok(not sv, "save never called")
    ok(len(calls) == 1 and calls[0][0] is None and calls[0][1] is None, "event_table without returns or groups")
    ev = calls[0][2]
    ok(all(ev[c].isna().all() for c in OUTCOME_COLS if c in ev.columns) and "pl12" in ev.columns,
       "outcome columns of the purchase table empty")
    ok([c for c in OUTCOME_COLS if c not in ev.columns] == ["R3"], "the guard's columns are the table's")
    heads = [s for s in L if s.startswith("## ")]
    ok([h.split("  [")[0] for h in heads] == ["## " + n for n in NAMED], "only the named investors: %s" % heads)
    notes = {r["name"]: r["note"] for r in A.ADDED}
    ok(heads == ["## %s  [%s; group added]" % (n, notes[n]) for n in NAMED], "header lines and group label: %s" % heads)
    for nm in NAMES_ALL:
        if nm not in NAMED:
            ok(nm not in t and not re.search(r"\b%s\b" % re.escape(nm.split()[-1]), t), "no line names %s" % nm)
    for r in A.ADDED + ROSTER_INV:
        if r["name"] not in NAMED:
            for m in r["mgrnos"]:
                ok(not re.search(r"\b%d\b" % m, t), "no other filer number")
    ok(not [c for c in CUS if c in t], "no identifier of a security")
    for w in FORBID:
        ok(not has_word(t, w), "outcome word in the report: %r" % w)
    # the limits text, once, before the first investor
    ok(L.count(EXPECTED_LIMITS) == 1 and L.index(EXPECTED_LIMITS) < L.index(heads[0]), "limits text")
    # every field of every counts line against an independent count
    for nm in NAMED:
        mine = counts_of(block(L, nm))
        ref = independent_counts(nm, REVA, FULL["ev"], G_ADDED)
        ok(mine == ref, "counts line of %s: %s against %s" % (nm, mine, ref))
    cg, ce = counts_of(block(L, "Joel Greenblatt")), counts_of(block(L, "David Einhorn"))
    ok(cg[3] > cg[4] and cg[6] > cg[7] and ce[5] > ce[3] > 0 and ce[8] > ce[6] and ce[2] > 0,
       "counts: the world tells the fields apart: %s %s" % (cg, ce))
    # Bloomstran: below 20; Begg: no 13F row
    bb = block(L, "Chris Bloomstran")
    ok(len(bb) == 3 and bb[1].startswith("counts: ") and bb[2] == "below 20: nothing can be verified",
       "below 20: %s" % bb)
    gb_ = block(L, "Christopher Begg")
    ok(len(gb_) == 3 and gb_[1].startswith("counts: filer-quarters 0 (filer numbers 1)") and gb_[2] == NO_ROWS
       and "below 20" not in "\n".join(gb_), "no 13F rows: %s" % gb_)
    ok(NO_ROWS not in "\n".join(bb + block(L, "David Einhorn") + block(L, "Joel Greenblatt")), "no-rows line only there")
    # counts line against eq_rev's own T1 line (quarters; NEW, NEW1, CONV with measures)
    for nm in NAMED:
        c_ = counts_of(block(L, nm))
        ok((c_[2], c_[6], c_[7], c_[8]) == t1_numbers(nm), "counts of %s = eq_rev's T1 line" % nm)
    # Russo: profile-set purchases without measures beside more than 20 with them; every line = eq_rev's own
    rb = block(L, "Thomas Russo")
    cr = counts_of(rb)
    ok(cr[10] > cr[11] >= 20, "Russo: purchases without measures in the profile set: %s" % (cr,))
    ref_ib = block(REF_IND_ADDED, "Thomas Russo")[1:]
    for pat in (r"^profile set: ", r"^sectors of the purchases: "):
        a_ = [x for x in rb if re.match(pat, x)]
        b_ = [x for x in REF_RUS if re.match(pat, x)]
        ok(a_ == b_ and len(a_) == 1, "Russo %s equals eq_rev's own: %s / %s" % (pat, a_, b_))
    mine, ref = t2_fields(rb), t2_fields(REF_RUS)
    ok(len(mine) >= 30 and set(mine) == set(ref), "Russo T2 rows")
    for k in mine:
        ok(mine[k][:8] == ref[k][:8], "Russo T2 %s equals eq_rev's own" % k)
    few = re.compile(r"^\w+\s+\w+\s*\|\s*\d+\s*\| \(fewer than \d+ purchases with the measure\)$")
    ok([x for x in rb if few.match(x)] == [x for x in REF_RUS if few.match(x)], "Russo short rows")
    i0 = rb.index(next(x for x in rb if x.startswith("profile-set purchases with measures:")))
    ok(rb[i0:] == ref_ib and len(ref_ib) > 10 and ref_ib[0] == "profile-set purchases with measures: %d" % cr[11],
       "Russo industry block equals eq_rev.industries, line by line")
    # Einhorn: T2 and industries
    eb = block(L, "David Einhorn")
    et_ = "\n".join(eb)
    ok(re.search(r"profile set: (\w+) \((\d+) purchases, (\d+) with measures", et_), "parser: profile set line")
    ok(re.search(r"sectors of the purchases: (.*?); in the registered test universe \(R3\) (\d+)%; size fifth 5 "
                 r"\(largest\) (\d+)%, fifths 1-2 (\d+)%", et_), "parser: sectors line")
    mine, ref = t2_fields(eb), t2_fields(REF_EIN)
    ok(len(mine) >= 30 and set(mine) == set(ref), "Einhorn T2 rows read by the lead's parser: %d" % len(mine))
    for k in mine:
        ok(mine[k][:8] == ref[k][:8], "Einhorn T2 %s equals eq_rev's full path" % k)
        ok(all(v == "-" for v in mine[k][8:]), "Einhorn T2 %s later-price columns empty" % k)
    ok("I1 sectors" in et_ and "I2 industry groups" in et_ and "Q quartiles" in et_, "industry block")
    ok("T2 profile" in t and re.search(r"done \d+ s", L[-1]), "complete")


# --------------------------------------------------------------------------------- 4b. guards, hash, boundary
OUTCOME_COLS = [p + n for n in V.OUTC for p in ("R", "x", "pl")] + ["pidx", "ti", "sec", "Rh", "xh", "ph"]
B0 = A._build(load, _q, A.ADDED, "reva_s34")                 # built once by 1.0.2; investor_lines is tested on it
_d0, _p0, _ = V.investor_events(B0["ev"], "David Einhorn")
DPROF = _d0[_d0[V.SETCOL[_p0]] & _d0.has_m]
ok(len(DPROF) >= 40, "Einhorn's profile set in the invented world: %d" % len(DPROF))


def raises(fn):
    try:
        fn()
    except RuntimeError:
        return True
    return False


def check_guards(M):
    """each guard triggered: a number in each outcome column of the purchase table; in each of T2's five later-price
    columns, one at a time"""
    base = pd.DataFrame({c: [np.nan, np.nan, np.nan] for c in OUTCOME_COLS})
    base["inv"], base["w"], base["pl12m"] = ["a", "b", "c"], [0.1, 0.2, 0.3], [0.5, 0.5, 0.5]
    ok(not raises(lambda: M.outcome_guard(base)), "outcome guard: empty outcome columns pass")
    for c in OUTCOME_COLS:
        e = base.copy()
        e.loc[2, c] = 0.25
        ok(raises(lambda: M.outcome_guard(e)), "outcome guard: a number in %s refused" % c)
        e[c] = e[c].astype(object)
        e.loc[2, c] = "0.25"
        ok(raises(lambda: M.outcome_guard(e)), "outcome guard: a number as text in %s refused" % c)
    rows = M.t2_rows(DPROF)
    ok(len(rows) == len(V.KEYS), "T2: %d rows" % len(rows))
    real = V.profile_table
    for j in range(5):
        for which in ("first", "last"):
            def pt(d, U, out, j=j, which=which):
                lines = []
                real(d, U, lambda *a: lines.append(" ".join(str(x) for x in a)))
                hit = [i for i, x in enumerate(lines) if LEAD_ROW.match(x)]
                i = hit[0] if which == "first" else hit[-1]
                m = LEAD_ROW.match(lines[i])
                ok(m.group(9 + j) == "-", "T2 later-price column %d empty before the change" % j)
                lines[i] = lines[i][:m.start(9 + j)] + "0.12" + lines[i][m.end(9 + j):]
                for x in lines:
                    out(x)
            V.profile_table = pt
            msgs = []
            try:
                ok(raises(lambda: M.t2_rows(DPROF, msgs.append)), "T2 guard: a number in later-price column %d (%s row) "
                   "refused" % (j + 1, which))
            finally:
                V.profile_table = real
            ok(msgs == ["REFUSED: a later-price column of T2 holds a number: nothing printed"], "T2 guard: reason %s"
               % msgs)
    # fewer T2 rows than measures
    for drop in ("first", "last", "short"):
        def pt2(d, U, out, drop=drop):
            lines = []
            real(d, U, lambda *a: lines.append(" ".join(str(x) for x in a)))
            if drop == "short":
                lines = [x for x in lines if not LEAD_ROW.match(x)] + [x for x in lines if LEAD_ROW.match(x)][1:]
            else:
                hit = [i for i, x in enumerate(lines) if LEAD_ROW.match(x)]
                del lines[hit[0] if drop == "first" else hit[-1]]
            for x in lines:
                out(x)
        V.profile_table = pt2
        msgs = []
        try:
            ok(raises(lambda: M.t2_rows(DPROF, msgs.append)), "T2 rows: one row fewer (%s) refused" % drop)
        finally:
            V.profile_table = real
        ok(len(msgs) == 1 and re.fullmatch(r"REFUSED: T2 rows: %d of %d read" % (len(V.KEYS) - 1, len(V.KEYS)),
                                           msgs[0]), "T2 rows: reason %s" % msgs)
    msgs = []
    e = base.copy()
    e.loc[0, "Rh"] = 1.0
    ok(raises(lambda: M.outcome_guard(e, msgs.append)) and msgs == [
        "REFUSED: an outcome column of the purchase table holds a number: nothing printed"], "outcome guard: reason")


MAKER_EXPECTED = {"ref_msf": "eq_ref_pull_v1 (eq_ref.pull)", "rc_s34sec_2015": "eq_recall_pull_v3 (eq_recall.pull 1.2.x)",
                  "rc_fqx2": "eq_recall_pull_v1 .. v3 (eq_recall.pull)", "rev_names": "eq_rev_pull_v1 (eq_rev.pull)",
                  "zz_other": "unknown"}


def check_mappings(M):
    """the job named for a missing set of each prefix; the investor list put back after an error inside the swap;
    the per-investor 'filer numbers with rows' line (R3)"""
    for n, job in MAKER_EXPECTED.items():
        ok(M.maker(n) == job, "maker(%s) = %s: %s" % (n, job, M.maker(n)))
    need = M.needed()
    ok(any(n.startswith("rc_s34sec_") for n in need) and any(n.startswith("ref_") for n in need)
       and any(n.startswith("rev_") for n in need) and any(n.startswith("rc_") and not n.startswith("rc_s34sec_")
                                                           for n in need), "every prefix among the needed sets")
    for n in [x for x in need if x.startswith("rc_s34sec_")][:1] + ["ref_msf"]:
        L = run(M.pull, mk_sql([]), lambda a, d: None, load_without(n))
        lines = [x for x in L if x.startswith("  to make the missing sets again")]
        ok(len(lines) == 1 and lines[0].endswith("%s: %s" % (MAKER_EXPECTED["rc_s34sec_2015" if n.startswith("rc_s34sec_")
                                                                            else "ref_msf"], n)),
           "pull names the job for missing %s: %s" % (n, lines))
    # an error inside the swap: eq_rev's list is put back (pull, and _build through report)
    seen = []
    real_pull, real_books = V.pull, V.books

    def bad_pull(*a, **k):
        seen.append([r["name"] for r in V.INVESTORS])
        raise ValueError("invented error inside eq_rev.pull")

    def bad_books(*a, **k):
        seen.append([r["name"] for r in V.INVESTORS])
        raise ValueError("invented error inside eq_rev.books")
    try:
        V.pull = bad_pull
        try:
            run(M.pull, mk_sql([]), lambda a, d: None, load)
            e1 = False
        except ValueError:
            e1 = True
        ok(V.INVESTORS is ROSTER_INV, "error inside pull: list put back")
        V.books = bad_books
        try:
            run(M.report, load, lambda a, d: None, names=["David Einhorn"])
            e2 = False
        except ValueError:
            e2 = True
        ok(V.INVESTORS is ROSTER_INV, "error inside _build: list put back")
    finally:
        V.pull, V.books = real_pull, real_books
        V.INVESTORS = ROSTER_INV
    ok(e1 and e2 and seen == [ADDED_NAMES, ADDED_NAMES], "the swap was in force when the error came: %s" % seen)
    # R3: several filer numbers, only some with rows -> one line of counts before the profile; all with rows -> none
    spier = [r for r in A.ADDED if r["name"] == "Guy Spier"][0]
    B1 = dict(B0)
    B1["fq"] = B0["fq"][B0["fq"].mgrno != INV_NUM["Guy Spier"][1]]
    for BB, want in ((B0, None), (B1, "filer numbers with rows: 1 of 2")):
        Lx = []
        M.investor_lines(BB, spier, lambda *a: Lx.append(" ".join(str(x) for x in a)))
        got = [x for x in Lx if x.startswith("filer numbers with rows")]
        ok(got == ([want] if want else []), "R3: %s" % got)
        if want:
            ok(Lx.index(want) == next(i for i, x in enumerate(Lx) if x.startswith("counts: ")) + 1
               and Lx.index(want) < next(i for i, x in enumerate(Lx) if x.startswith("profile set: ")), "R3: place")
            for m in INV_NUM["Guy Spier"]:
                ok(str(m) not in "\n".join(Lx), "R3: no filer number printed")
    for nm in ("David Einhorn", "Christopher Begg"):
        Lx = []
        M.investor_lines(B0, [r for r in A.ADDED if r["name"] == nm][0], lambda *a: Lx.append(" ".join(str(x) for x in a)))
        ok(not [x for x in Lx if x.startswith("filer numbers with rows")], "R3: no line for one filer number")


def check_guard_run(M):
    """the outcome guard inside report(): a number in one outcome column of the purchase table stops the report"""
    et = V.event_table
    L = []

    def spy(g, E, rets, groups):
        ev = et(g, E, rets, groups)
        ev.loc[ev.index[0], "xh"] = 0.01
        return ev
    try:
        V.event_table = spy
        r = raises(lambda: M.report(load, lambda n, d: None, lambda *a: L.append(" ".join(str(x) for x in a)),
                                    names=["David Einhorn"]))
    finally:
        V.event_table = et
    ok(r and not any(x.startswith("## ") for x in L), "report stopped by the outcome guard")
    ok(L[-1] == "REFUSED: an outcome column of the purchase table holds a number: nothing printed",
       "guard run: reason printed: %s" % L[-1:])
    ok(V.INVESTORS is ROSTER_INV, "guard run: list put back")


def check_hash(M):
    """an eq_rev.py with the right version string and one changed byte is refused (report and pull)"""
    tmpd = tempfile.mkdtemp()
    try:
        fp = os.path.join(tmpd, "eq_rev.py")
        b = bytearray(open(REV_FILE, "rb").read())
        i = b.index(b"# ----")
        b[i + 3] = ord("=")
        open(fp, "wb").write(bytes(b))
        old = V.__file__
        saved = []
        try:
            V.__file__ = fp
            L = run(M.report, load, lambda n, d: None, names=["David Einhorn"])
            L2 = run(M.pull, mk_sql([]), lambda n, d: saved.append(n), load_without("reva_s34"))
            shutil.copyfile(REV_FILE, fp)
            L3 = run(M.pull, mk_sql([]), lambda n, d: saved.append(n), load)
        finally:
            V.__file__ = old
        ok(V.VERSION == "eq_rev-1.1.0", "version string right")
        ok(any(x.startswith("REFUSED") for x in L) and not any(x.startswith("## ") for x in L), "changed byte: report")
        ok(any(x.startswith("REFUSED") for x in L2) and not any("filer numbers" in x for x in L2), "changed byte: pull")
        nrow = len(set(REVA.mgrno.astype(int)) & set(ADDED_IDS))
        ok(not any(x.startswith("REFUSED") for x in L3) and "filer numbers with rows: %d of 9" % nrow in L3
           and L3[-1] == "left for the next run, or filer numbers without rows: %d of 9" % (9 - nrow) and not saved
           and nrow == 7, "an exact copy passes: %s" % L3[-2:])
    finally:
        shutil.rmtree(tmpd)


def trimmed(k, r3=None):
    """eq_rev.investor_events, with exactly k profile-set purchases left with measures (and, if given, their R3 flags)"""
    real = V.investor_events

    def ie(ev, name):
        d, pset, counts = real(ev, name)
        d = d.copy()
        idx = d.index[d[V.SETCOL[pset]] & d.has_m]
        d.loc[idx[k:], "has_m"] = False
        if r3 is not None:
            d["r3_m"] = d["r3_m"].astype(object)
            for i_, v in zip(idx[:k], r3):
                d.at[i_, "r3_m"] = v
        return d, pset, counts
    return ie


def check_boundary(M):
    """exactly 20 purchases with measures: printed; 19: not. The profile-set line's two numbers in order; the share in
    the registered universe with missing values (missing = not in R3)"""
    inv = [r for r in A.ADDED if r["name"] == "David Einhorn"][0]
    real = V.investor_events
    res = {}
    r3 = [True] * 10 + [False] * 5 + [None] * 5
    try:
        for k in (20, 19):
            V.investor_events = trimmed(k, r3[:k])
            L = []
            M.investor_lines(B0, inv, lambda *a: L.append(" ".join(str(x) for x in a)))
            res[k] = L
    finally:
        V.investor_events = real
    nall = int(_d0[V.SETCOL[_p0]].sum())
    b20, b19 = block(res[20], "David Einhorn"), block(res[19], "David Einhorn")
    t20 = "\n".join(b20)
    m = re.search(r"^profile set: (\w+) \((\d+) purchases, (\d+) with measures", t20, re.M)
    ok(m and (m.group(1), int(m.group(2)), int(m.group(3))) == (_p0, nall, 20) and nall > 20,
       "20: profile-set line in order: %s" % (m.groups() if m else None,))
    ok(counts_of(b20)[10:] == (nall, 20) and counts_of(b19)[10:] == (nall, 19), "counts line: profile set sizes")
    rows = t2_fields(b20)
    ok(len(rows) + t20.count("(fewer than") == len(V.KEYS) and "T2 profile" in t20 and "I1 sectors" in t20,
       "20: T2 and industries printed")
    ok(all(int(v[2]) <= 20 for v in rows.values()), "20: rows count at most 20 purchases")
    mr = re.search(r"in the registered test universe \(R3\) (\d+)%", t20)
    ok(mr and int(mr.group(1)) == 50, "R3 share with missing values: %s (10 of 20)" % (mr.group(1) if mr else None))
    ok(len(b19) == 3 and b19[2] == "below 20: nothing can be verified", "19: not printed: %s" % b19[-1:])
    ok(V.INVESTORS is ROSTER_INV, "boundary: list put back")


def check_roster_path(M):
    """a roster investor and a two-filer added investor through eq_reva's internal path"""
    inv = ROSTER_INV + A.ADDED
    L, _ = guarded(lambda: run(lambda out: M._report(load, out, ["William Harnisch", "Guy Spier"], inv, "both_s34")))
    ok(V.INVESTORS is ROSTER_INV, "roster path: list put back")
    hb, rb = block(L, "William Harnisch"), block(REF_REP, "William Harnisch")
    ok(len(hb) > 40, "Harnisch block printed")
    for pat in (r"^profile set: ", r"^sectors of the purchases: "):
        a_ = [s for s in hb if re.match(pat, s)]
        b_ = [s for s in rb if re.match(pat, s)]
        ok(a_ == b_ and len(a_) == 1, "Harnisch %s equals eq_rev's report" % pat)
    mine, ref = t2_fields(hb), t2_fields(rb)
    ok(len(mine) >= 30 and set(mine) == set(ref), "Harnisch T2 rows")
    for k in mine:
        ok(mine[k][:8] == ref[k][:8], "Harnisch T2 %s equals eq_rev's own" % k)
        ok(all(v == "-" for v in mine[k][8:]), "Harnisch T2 %s later-price columns empty" % k)
    few_m = [s for s in hb if "(fewer than" in s]
    few_r = [s for s in rb if "(fewer than" in s]
    ok(few_m == few_r, "Harnisch rows with too few purchases")
    ib = block(REF_IND, "William Harnisch")[1:]
    i0 = hb.index(next(s for s in hb if s.startswith("profile-set purchases with measures:")))
    ok(hb[i0:i0 + len(ib)] == ib and len(ib) > 10, "Harnisch industry block equals eq_rev.industries")
    sb = "\n".join(block(L, "Guy Spier"))
    nfq = int(REVA[REVA.mgrno.isin(INV_NUM["Guy Spier"])].drop_duplicates(["mgrno", "rdate"]).shape[0])
    ok(re.search(r"counts: filer-quarters %d \(filer numbers 2\)" % nfq, sb), "two filers summed: %s" % sb[:200])


def check_refusals(M):
    for nm in (["William Harnisch"], [], None, ["David Einhorn", "David Einhorn"], ["david einhorn"]):
        L = run(M.report, load, lambda n, d: None, names=nm)
        ok(any(s.startswith("REFUSED") for s in L) and not any(s.startswith("## ") for s in L), "refused %r" % (nm,))
    L = run(M.report, load_without("reva_s34"), lambda n, d: None, names=["David Einhorn"])
    ok(any(s.startswith("PULLS INCOMPLETE (reva_s34") for s in L) and not any(s.startswith("## ") for s in L),
       "missing data refused")
    old = V.VERSION
    try:
        V.VERSION = "eq_rev-1.1.1"
        L = run(M.report, load, lambda n, d: None, names=["David Einhorn"])
        L2 = run(M.pull, mk_sql([]), lambda n, d: None, load)
    finally:
        V.VERSION = old
    ok(any(s.startswith("REFUSED") for s in L) and not any(s.startswith("## ") for s in L), "other eq_rev refused")
    ok(any(s.startswith("REFUSED") for s in L2), "pull: other eq_rev refused")
    ok(V.INVESTORS is ROSTER_INV, "refusals: list put back")


def check_all(M):
    check_frozen_list(M)
    check_refusals(M)
    check_hash(M)
    check_pull(M)
    check_guards(M)
    check_mappings(M)
    check_boundary(M)
    check_report(M)
    check_roster_path(M)
    check_guard_run(M)


check_all(A)
print("pull(), report(), roster path equal to eq_rev, refusals, no outcome code, guards, counts, boundary: OK (%d checks)"
      % NCHK[0])

# ------------------------------------------------- 5b. T2 and the industry block: 1.0.0 and 1.0.2 print the same rows
OLD_REF, OLD_SHA = "d727577a", "67ad8ff306307573506faf8c5be73e0b33a085ed3695049318f8e86b35f142b1"
try:
    _old = subprocess.run(["git", "-C", HERE, "show", OLD_REF + ":tools/equity/wrds/eq_reva.py"], capture_output=True,
                          check=True).stdout
except Exception:  # noqa: BLE001
    _old = None
if _old is None:
    print("1.0.0 against 1.0.2: NOT RUN (no git history of %s here)" % OLD_REF)
else:
    ok(hashlib.sha256(_old).hexdigest() == OLD_SHA, "the 1.0.0 file from git history")
    _tmp = tempfile.mkdtemp()
    try:
        _fp = os.path.join(_tmp, "eq_reva.py")
        open(_fp, "wb").write(_old)
        OLD = types.ModuleType("eq_reva_100")
        OLD.__file__ = _fp
        exec(compile(_old.decode("utf-8"), _fp, "exec"), OLD.__dict__)   # noqa: S102
    finally:
        shutil.rmtree(_tmp)
    ok(OLD.VERSION == "eq_reva-1.0.0" and A.VERSION == "eq_reva-1.0.2", "versions")
    three = ["David Einhorn", "Chris Bloomstran", "Joel Greenblatt"]
    L0 = run(OLD.report, load, lambda n, d: None, names=three)
    L1 = run(A.report, load, lambda n, d: None, names=three)
    R0 = run(lambda out: OLD._report(load, out, ["William Harnisch", "Guy Spier"], ROSTER_INV + OLD.ADDED, "both_s34"))
    R1 = run(lambda out: A._report(load, out, ["William Harnisch", "Guy Spier"], ROSTER_INV + A.ADDED, "both_s34"))
    ok(L0[0].startswith("eq_reva-1.0.0 report") and L1[0].startswith("eq_reva-1.0.2 report"), "headers")
    ok(L0[1:-1] == L1[1:-1] and R0[1:-1] == R1[1:-1], "1.0.0 and 1.0.2: every line after the header the same")
    ok(re.match(r"\ndone \d+ s", L0[-1]) and re.match(r"\ndone \d+ s", L1[-1]), "last lines: timing only")
    n_t2 = sum(1 for x in L1 + R1 if LEAD_ROW.match(x))
    i0 = [i for i, x in enumerate(L1) if "I1 sectors" in x]
    n_ind = sum(1 for x in L1 + R1 if re.match(r"^(I1|I2|I3|Q) ", x))
    ok(n_t2 >= 100 and len(i0) == 2, "T2 rows %d, industry blocks %d" % (n_t2, len(i0)))
    _e0 = [x for x in block(L0, "David Einhorn") if LEAD_ROW.match(x)]
    _e1 = [x for x in block(L1, "David Einhorn") if LEAD_ROW.match(x)]
    print("1.0.0 against 1.0.2 on the invented data: %d of %d report lines the same after the header (T2 rows %d, "
          "industry block heads %d); Einhorn's first T2 rows:" % (len(L1) + len(R1) - 4, len(L1) + len(R1) - 4, n_t2,
                                                                  n_ind))
    for a_, b_ in list(zip(_e0, _e1))[:3]:
        print("   1.0.0  " + a_)
        print("   1.0.2  " + b_)

# ---------------------------------------------------------------------------------------------------------- 6. seal
JN = ("eq_reva_pull_v1.json", "eq_reva_pull_v1b.json", "eq_reva_v1.json")
ent = [e for e in SC.load_exempt() if e["registered_job"] == "added_purchase_profile"]
ok(len(ent) == 1 and ent[0]["module"] == "eq_reva", "one seal entry")
rev_ent = [e for e in SC.load_exempt() if e["registered_job"] == "purchase_study"][0]
wf_ent = [e for e in SC.load_exempt() if e["registered_job"] == "forward_purchase_study"][0]
txt = open(REVA_FILE, encoding="utf-8").read()
rtxt = open(REV_FILE, encoding="utf-8").read()
ok(ent[0]["code_sha256"] == SC.code_hash(txt), "entry pins eq_reva's code hash")
ok(ent[0]["imports_exempt"] == wf_ent["imports_exempt"] == {"eq_rev": {"code_sha256": SC.code_hash(rtxt),
                                                                       "input_sha256": SC.input_hash(rtxt)}}
   and rev_ent["code_sha256"] == SC.code_hash(rtxt), "eq_rev pinned as eq_wf pins it")
for jn in JN:
    good, msgs, extra = SC.check_job(os.path.join(JOBS, jn), [LIB])
    ok(good and extra.get("code_sha256") == ent[0]["code_sha256"], (jn, msgs))
job = json.load(open(os.path.join(JOBS, "eq_reva_v1.json")))
ok([s["code"].split("names=")[1] for s in job["steps"]] == ['["David Einhorn"])', '["Chris Bloomstran"])',
                                                             '["Joel Greenblatt"])'], "report job: three steps")
for jn in ("eq_rev_pull_v1.json", "eq_rev_v1.json", "eq_ind_v1.json", "eq_wf_pull_v1.json", "eq_wf_v1.json"):
    good, msgs, _ = SC.check_job(os.path.join(JOBS, jn), [LIB])
    ok(good, "earlier job keeps its line: %s %s" % (jn, msgs))


def refused(j):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(j, f)
    good, _, _ = SC.check_job(f.name, [LIB])
    os.unlink(f.name)
    return not good


S = lambda c: {"do": "python", "code": "import eq_reva\neq_reva." + c}  # noqa: E731
ok(refused({"name": "eq_reva_v2", "steps": [S('report(load, save, out, names=["Warren Buffett"])')]}), "roster name")
ok(refused({"name": "eq_reva_v2", "steps": [S("report(load, save, out)")]}), "no names")
ok(refused({"name": "eq_reva_v2", "steps": [S("_report(load, out, [], [], 'x')")]}), "internal function")
ok(refused({"name": "eq_reva_v2", "steps": [S('report(load, save, out, names=["David Einhorn"], x=1)')]}), "argument")
ok(refused({"name": "eq_reva_v2", "steps": [S("pull(sql, save, load, out, budget=3000)")]}), "pull in report job")
ok(refused({"name": "eq_reva_pull_v2", "steps": [S("pull(sql, save, load, out)")]}), "pull without budget")
ok(refused({"name": "eq_reva_v2", "steps": [{"do": "export", "names": ["reva_s34"]}]}), "export")
ok(refused({"name": "eq_reva_v2", "steps": [{"do": "pull", "name": "x", "sql": "select 1"}]}), "pull step")
ok(refused({"name": "eq_rev_v9", "steps": [S('report(load, save, out, names=["David Einhorn"])')]}), "eq_rev job name")
ok(not refused({"name": "eq_reva_v2", "steps": [S('report(load, save, out, names=["Chris Davis", "Guy Spier"])')]}),
   "reserves may be named in a later job")
print("seal: three jobs pass, earlier jobs keep their line, other steps refused: OK")

# ------------------------------------------------------------------------------------------- 7. planted faults
_SECT = txt[txt.index("    top = dprof.sec_m.map("):txt.index("100 * (dprof.fifth_m <= 2).mean()))") +
            len("100 * (dprof.fifth_m <= 2).mean()))")]
FAULTS = [
    ("pull passes every name through to load", "        if name != REV_S34:\n            return pd.DataFrame()\n",
     "        if name != REV_S34:\n            return load(name)\n"),
    ("pull uses only three investors' filers", "    with _Investors(ADDED):\n        R.pull(", "    with _Investors(ADDED[:3]):\n        R.pull("),
    ("pull stores under eq_rev's name", "        save(S34, df)", "        save(name, df)"),
    ("pull hides the missing sets", "    miss = [n for n in needed() if n not in have]", "    miss = []"),
    ("needed() keeps rev_s34", "    return [n for n in R._needed() if n != REV_S34]", "    return list(R._needed())"),
    ("investor list not put back", "        R.INVESTORS = self.old\n", "        pass\n"),
    ("outcomes computed for the purchase table", "    ev = R.event_table(g, En, None, None)",
     "    ev = R.event_table(g, R.add_outcomes(E, rets), rets, R.Groups(E.gid.to_numpy()))"),
    ("outcome columns not emptied", "        En[c] = np.nan", "        pass"),
    ("below-20 bar lowered", "    if len(dprof) < R.MIN_N:", "    if len(dprof) < 5:"),
    ("profile from all purchases", "    dprof = dprof_all[dprof_all.has_m]", "    dprof = d[d.has_m]"),
    ("all investors printed", "    for n in names:\n        investor_lines", "    for n in known:\n        investor_lines"),
    ("unknown names not refused", "any(n not in known for n in names)", "False and any(n not in known for n in names)"),
    ("sectors line reads the wrong size fifth", "(dprof.fifth_m == 5).mean()", "(dprof.fifth_m == 4).mean()"),
    ("industry base of the wrong size", '    base = {"n": len(Eg),', '    base = {"n": len(Eg) // 2,'),
    ("filer-quarters of the first filer only", 'isin([int(m) for m in inv["mgrnos"]])', 'isin([int(inv["mgrnos"][0])])'),
    ("eq_rev check always passes", "    if R.VERSION != REV_VERSION:\n        return False", "    if False:\n        return False"),
    ("eq_rev's T2 header printed", "(five columns of eq_rev's T2 not computed: - - - | - \"\n        \"| -)",
     "w-d12   fit   chk | w-d36 | any stock \"\n        \""),
    ("final line ignores reva_s34", "    left = ([] if df is not None else [S34]) + miss", "    left = miss"),
    ("report reads eq_rev's own 13F set", "        return load(s34 if name == REV_S34 else name)", "        return load(name)"),
    ("wrong job named for rev_ sets", '("rev_", "eq_rev_pull_v1 (eq_rev.pull)")', '("rev_", "eq_ref_pull_v1 (eq_ref.pull)")'),
    ("NEW count reads NEW1", "int(d.new.sum()), int(d.new1.sum())", "int(d.new1.sum()), int(d.new1.sum())"),
    ("duplicate names allowed", " or len(set(names)) != len(names)", ""),
    # 1.0.1: correction round 1 (new faults of the builder)
    ("C1 outcome guard reads the shorter list", "    bad = [c for c in EV_OUT_COLS if", "    bad = [c for c in OUT_COLS if"),
    ("C2 T2 guard skips the first later-price column", "m.groups()[8:]", "m.groups()[9:]"),
    ("C3 T2 guard skips the last later-price column", "m.groups()[8:]", "m.groups()[8:12]"),
    ("C4 outcome guard not called in the report", "    outcome_guard(ev, out)\n", "    pass\n"),
    ("C5 eq_rev hash not compared", "hexdigest() == REV_SHA256", "hexdigest() != ''"),
    ("C6 with-measures NEW and NEW1 swapped", 'counts["NEW"],\n            counts["NEW1"]',
     'counts["NEW1"],\n            counts["NEW"]'),
    ("C7 book quarters off by one", "    bq = int(c.quarters.iloc[0]) if", "    bq = int(c.quarters.iloc[0]) + 1 if"),
    ("C8 filer numbers field fixed at 1", 'nfq, len(inv["mgrnos"]), bq', "nfq, 1, bq"),
    ("C9 profile-set line numbers swapped", "before the purchase quarter)\" % (\n        pset, len(dprof_all), len(dprof))",
     "before the purchase quarter)\" % (\n        pset, len(dprof), len(dprof_all))"),
    ("C10 counts line profile set sizes swapped", 'counts["CONV"], pset, len(dprof_all), len(dprof)))',
     'counts["CONV"], pset, len(dprof), len(dprof_all)))'),
    ("C11 boundary: 20 not printed", "    if len(dprof) < R.MIN_N:", "    if len(dprof) <= R.MIN_N:"),
    ("C12 R3 share ignores missing values", "100 * dprof.r3_m.fillna(False).astype(bool).mean()",
     "100 * dprof.r3_m.dropna().astype(bool).mean()"),
    ("C13 limits text shortened", "Printed for the added group only (A22 item 4)", "Printed for the added group"),
    ("C14 budget not passed to eq_rev.pull", "R.pull(sql, save_, load_, out_, budget=budget)",
     "R.pull(sql, save_, load_, out_)"),
    ("C15 needed sets loaded again after the pull", "    left = ([] if df is not None else [S34]) + miss",
     "    left = ([] if df is not None else [S34]) + [n for n in needed() if not _has(load, n)]"),
    ("C16 complete although a filer number has no row", "and len(rows) == len(filers) and not left", "and not left"),
    ("C17 the numbers without rows are named", '"filer numbers without rows: %d of %d" % (len(filers) - len(rows), len(filers))',
     '"filer numbers without rows: %d of %d %s" % (len(filers) - len(rows), len(filers), [m for m in filers if m not in rows])'),
    ("C18 no-rows line never printed", "    if nfq == 0:", "    if False:"),
    ("C19 reva_s34 loaded again inside eq_rev.pull", '        if "seen" not in st:', "        if True:"),
    ("C20 any row counts for every filer number", "    return [m for m in filers if m in have]",
     "    return list(filers) if have else []"),
    ("C21 two digits of a reserve's filer number swapped", "[13616]", "[16316]"),
    ("C22 Spier's second filer number left out", "[9118, 14885]", "[9118]"),
    ("C23 below-20 read before the no-rows case",
     "    if nfq == 0:" + " " * 21 + "# 1.0.1 (F4): no 13F row at all is not \"too few purchases\"\n        out(NO_ROWS)\n"
     "        return\n    if len(dprof) < R.MIN_N:\n        out(\"below 20: nothing can be verified\")\n        return\n",
     "    if len(dprof) < R.MIN_N:\n        out(\"below 20: nothing can be verified\")\n        return\n    if nfq == 0:\n"
     "        out(NO_ROWS)\n        return\n"),
    ("C24 filer-quarters counted without the duplicate drop", '.drop_duplicates(["mgrno", "ym"])', ""),
    # 1.0.2: the lead's three faults of the 1.0.1 check, the reader's uncaught ones, and round 2's own
    ("L1 sectors line over all profile-set purchases (lead)", _SECT, _SECT.replace("dprof.", "dprof_all.")),
    ("L2 investor list put back only without an error (lead)", "        R.INVESTORS = self.old\n        return False",
     "        if exc[0] is None:\n            R.INVESTORS = self.old\n        return False"),
    ("L3 rc_ tested before rc_s34sec_ (lead)",
     '("rc_s34sec_", "eq_recall_pull_v3 (eq_recall.pull 1.2.x)"),\n          ("rc_", "eq_recall_pull_v1 .. v3 (eq_recall.pull)"),',
     '("rc_", "eq_recall_pull_v1 .. v3 (eq_recall.pull)"),\n          ("rc_s34sec_", "eq_recall_pull_v3 (eq_recall.pull 1.2.x)"),'),
    ("D7 seal-cut line dropped (reader)", "    for s in caught:\n        out(s)\n", "    for s in caught:\n        pass\n"),
    ("D8 header group label changed (reader)", '"## %s  [%s; group %s]"', '"## %s  [%s; %s]"'),
    ("D9 T2 row-count guard off", "    if len(rows) != len(R.KEYS):", "    if False:"),
    ("D10 R3 share over all profile-set purchases", "100 * dprof.r3_m.fillna(False)", "100 * dprof_all.r3_m.fillna(False)"),
    ("D11 size shares over all profile-set purchases", "100 * (dprof.fifth_m == 5).mean(),\n",
     "100 * (dprof_all.fifth_m == 5).mean(),\n"),
    ("D12 industry block over all profile-set purchases", "R.industry_block(dprof, ", "R.industry_block(dprof_all, "),
    ("D13 T2 over all profile-set purchases", "rows = t2_rows(dprof, out)", "rows = t2_rows(dprof_all, out)"),
    ("D14 counts line: with measures = all", 'counts["CONV"], pset, len(dprof_all), len(dprof)))',
     'counts["CONV"], pset, len(dprof_all), len(dprof_all)))'),
    ("D15 profile-set line: with measures = all", "before the purchase quarter)\" % (\n        pset, len(dprof_all), len(dprof))",
     "before the purchase quarter)\" % (\n        pset, len(dprof_all), len(dprof_all))"),
    ("D16 R3 line never printed", "    if len(nums) > 1 and 0 < nwith < len(nums):", "    if False:"),
    ("D17 R3 line also for all-with-rows", "    if len(nums) > 1 and 0 < nwith < len(nums):",
     "    if len(nums) > 1 and 0 < nwith <= len(nums):"),
    ("D18 header without eq_rev's sha256", "                                                                                _rev_sha()))",
     "                                                                                REV_SHA256[:12]))"),
    ("D19 a refusing guard prints no reason", '        out("REFUSED: %s" % msg)', "        pass"),
    ("D20 R3 line names the filer numbers", '"filer numbers with rows: %d of %d" % (nwith, len(nums)))',
     '"filer numbers with rows: %d of %d %s" % (nwith, len(nums), nums))'),
]
# 1.0.2 (correction round 2, point 3): a fault counts only when a BEHAVIOUR check catches it. The faulted copy runs
# through check_all only: the seal section (6), with its code-hash pin, is not part of it, and for each fault the seal
# entry is read as if its code_sha256 were seal_check.code_hash of the changed file (shown: the job still passes the
# seal check with that hash, so the pin is no help). The check that caught each fault is printed.
caught, by_assert = 0, 0
_ent_file = SC.EXEMPT
for desc, old, new in FAULTS:
    ok(txt.count(old) == 1, "planted fault applies once: %s" % desc)
    ftxt = txt.replace(old, new)
    ok(SC.code_hash(ftxt) != ent[0]["code_sha256"] or SC.input_hash(ftxt) != SC.input_hash(txt),
       "fault changes the code hash or the frozen input: %s" % desc)
    mod = types.ModuleType("eq_reva_fault")
    mod.__file__ = REVA_FILE
    exec(compile(ftxt, REVA_FILE, "exec"), mod.__dict__)   # noqa: S102
    V.INVESTORS = ROSTER_INV
    try:
        check_all(mod)
        print("   NOT CAUGHT: %s" % desc)
    except AssertionError as ex:
        caught += 1
        by_assert += 1
        print("   caught  %-58s by: %s" % (desc[:58], str(ex)[:90]))
    except Exception as ex:  # noqa: BLE001
        caught += 1
        print("   caught  %-58s by: %s %s" % (desc[:58], type(ex).__name__, str(ex)[:80]))
    finally:
        V.INVESTORS = ROSTER_INV
# the pin rewritten: a faulted file with its own code hash in a copy of the entry passes the seal check
_tmpd = tempfile.mkdtemp()
try:
    _ftxt = txt.replace(FAULTS[-1][1], FAULTS[-1][2])
    _J = json.load(open(SC.EXEMPT))
    for _e in _J["jobs"]:
        if _e["registered_job"] == "added_purchase_profile":
            _e["code_sha256"] = SC.code_hash(_ftxt)
    open(os.path.join(_tmpd, "eq_reva.py"), "w", encoding="utf-8").write(_ftxt)
    shutil.copyfile(REV_FILE, os.path.join(_tmpd, "eq_rev.py"))
    _jf = os.path.join(_tmpd, "seal_exempt.json")
    json.dump(_J, open(_jf, "w"), indent=1)
    _old_ex = SC.EXEMPT
    SC.EXEMPT = _jf
    try:
        _g, _m, _ = SC.check_job(os.path.join(JOBS, "eq_reva_v1.json"), [_tmpd], verbose=False)
    finally:
        SC.EXEMPT = _old_ex
    ok(_g, "a faulted copy passes the seal with its own hash written into the entry: %s" % _m)
finally:
    shutil.rmtree(_tmpd)
ok(caught == len(FAULTS), "planted faults caught %d of %d" % (caught, len(FAULTS)))
print("planted faults: %d of %d caught by behaviour checks (%d by a named check, %d by an error raised in the run); "
      "the code-hash pin rewritten for each: OK" % (caught, len(FAULTS), by_assert, caught - by_assert))
print("checks %d" % NCHK[0])
print("REVA SMOKE OK")
