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

python3 tests/eq_reva_smoke.py   ->  REVA SMOKE OK
"""
import hashlib
import json
import os
import re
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
NCHK = [0]


def ok(cond, msg):
    NCHK[0] += 1
    if not cond:
        raise AssertionError(msg)


# --------------------------------------------------------------------------------------- 1. eq_rev.py unchanged
ok(hashlib.sha256(open(REV_FILE, "rb").read()).hexdigest() == REV_SHA, "eq_rev.py changed")
ok(A.REV_SHA256 == REV_SHA and V.VERSION == A.REV_VERSION == "eq_rev-1.1.0", "eq_reva pins eq_rev 1.1.0")
print("eq_rev.py unchanged (sha256 %s...): OK" % REV_SHA[:12])

# ------------------------------------------------------------------------------- the invented world of eq_rev_smoke
WP = os.path.join(HERE, "eq_rev_smoke.py")
_src = open(WP, encoding="utf-8").read()
_cut = _src.index("# ----------------------------------------------------------------------------------------------- "
                  "4. books and flags")
W = {"__file__": WP, "__name__": "eq_rev_world"}
exec(compile(_src[:_cut], WP, "exec"), W)          # noqa: S102  (our own test file: sections 1-3b build the world)
ROSTER_INV = V.INVESTORS                            # the original object (must be put back after every call)

added = []
added += W["simulate"]("David Einhorn", [(42315, 200912, 202512, 1.0)], "random", 200912, 202512, 101)
added += W["simulate"]("Joel Greenblatt", [(12775, 200912, 202512, 1.0)], "random", 200912, 202512, 102, k=120,
                       swap=12)
added += W["simulate"]("Chris Bloomstran", [(11757, 202303, 202412, 1.0)], "random", 202303, 202412, 103, k=12, swap=1)
added += W["simulate"]("Guy Spier", [(9118, 200912, 201712, 1.0), (14885, 201803, 202512, 1.0)], "random", 200912,
                       202512, 104)
added += W["simulate"]("Chris Davis", [(78320, 200912, 202512, 1.0)], "momentum", 200912, 202512, 105)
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
    return L, g


REF_EIN, G_ADDED = ref_added_t2("David Einhorn")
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
def mk_sql(queries):
    def sql(q):
        queries.append(q)
        if "from tfn.s34 limit 1" in q:
            return pd.DataFrame(columns=["fdate", "mgrno", "rdate", "cusip", "shares", "prc"])
        if "from tfn.s34 where" in q:
            return pd.DataFrame({"mgrno": [42315], "rdate": ["2010-03-31"], "cusip": ["X"], "sh": [1.0], "px34": [2.0]})
        if "limit 1" in q:
            return pd.DataFrame(columns=["permno", "yyyymm", "mthprc", "mthcumfacshr", "ticker", "issuernm"])
        return pd.DataFrame({"permno": [1], "yyyymm": [201003], "px": [2.0], "fac": [1.0]})
    return sql


def eqrev_query():
    qs, st = [], {}
    V.pull(mk_sql(qs), lambda n, d: st.__setitem__(n, d), lambda n: (_ for _ in ()).throw(KeyError(n)), _q)
    return [q for q in qs if "from tfn.s34 where" in q][0]


EQREV_Q = eqrev_query()
ADDED_IDS = [9118, 11757, 12775, 13616, 14885, 28301, 39925, 42315, 78320]


def check_pull(M):
    pst = {n: pd.DataFrame({"x": [1]}) for n in V._needed() if n not in ("rev_s34", "rc_fqx2", "rev_names")}
    saved, qs = [], []

    def ld(n):
        if n not in pst:
            raise KeyError(n)
        return pst[n]

    def sv(n, d):
        saved.append(n)
        pst[n] = d
    L = run(M.pull, mk_sql(qs), sv, ld)
    t = "\n".join(L)
    ok(V.INVESTORS is ROSTER_INV, "pull: eq_rev's investor list put back")
    ok(saved == ["reva_s34"], "pull stores only reva_s34: %s" % saved)
    s34q = [q for q in qs if "from tfn.s34 where" in q]
    ok(len(s34q) == 1, "one 13F query")
    ids = [int(x) for x in re.search(r"mgrno in \(([\d,]+)\)", s34q[0]).group(1).split(",")]
    ok(ids == ADDED_IDS, "the 9 added filer numbers: %s" % ids)
    ok(re.sub(r"mgrno in \([\d,]+\)", "", s34q[0]) == re.sub(r"mgrno in \([\d,]+\)", "", EQREV_Q), "eq_rev's own query")
    ok(not [q for q in qs if "msf_v2" in q or "stocknames" in q], "nothing else pulled (rev_fac, rev_names)")
    ok(re.search(r"missing: .*rc_fqx2.*rev_names", t) or re.search(r"missing: .*rev_names.*rc_fqx2", t), "missing listed")
    ok("2 missing" in t and "%d present" % (len(V._needed()) - 3) in t, "present / missing counts")
    ok("eq_rev_pull_v1" in t and "eq_recall_pull" in t, "jobs that make the missing sets named")
    ok("present: " in t and "rev_s34," not in t.replace("reva_s34", ""), "eq_rev's rev_s34 is not needed")
    ok(L[-1].startswith("left for the next run") and "rc_fqx2" in L[-1] and "rev_names" in L[-1]
       and "reva_s34" not in L[-1], "what is left: %s" % L[-1])
    ok("reva_s34" in t and not re.search(r"(?<!a_)\brev_s34\s+rows", t), "pull line names reva_s34")
    # resumable, then complete
    qs.clear()
    pst["rc_fqx2"] = pst["rev_names"] = pd.DataFrame({"x": [1]})
    L = run(M.pull, mk_sql(qs), sv, ld)
    ok(not [q for q in qs if "from tfn.s34 where" in q] and L[-1] == "ALL PULLS COMPLETE" and saved == ["reva_s34"],
       "resumable and complete: %s" % L[-1])
    ok(V.INVESTORS is ROSTER_INV, "pull: list put back (2)")
    # the 13F query fails: nothing stored, the last line says reva_s34 is left
    del pst["reva_s34"]

    def bad_sql(q):
        if "from tfn.s34 where" in q:
            raise RuntimeError("query failed")
        return mk_sql([])(q)
    L = run(M.pull, bad_sql, sv, ld)
    ok("reva_s34" in L[-1] and L[-1].startswith("left for the next run") and "FAILED" in "\n".join(L),
       "failed query: %s" % L[-1])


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


def check_report(M):
    sv = []
    L, calls = guarded(lambda: run(M.report, load, lambda n, d: sv.append(n),
                                   names=["David Einhorn", "Chris Bloomstran", "Joel Greenblatt"]))
    t = "\n".join(L)
    ok(V.INVESTORS is ROSTER_INV, "report: eq_rev's investor list put back")
    ok(not sv, "save never called")
    ok(len(calls) == 1 and calls[0][0] is None and calls[0][1] is None, "event_table without returns or groups")
    ev = calls[0][2]
    ok(all(ev[c].isna().all() for c in A.EV_OUT_COLS if c in ev.columns) and "pl12" in ev.columns,
       "outcome columns of the purchase table empty")
    heads = [s for s in L if s.startswith("## ")]
    ok([h.split("  [")[0] for h in heads] == ["## David Einhorn", "## Chris Bloomstran", "## Joel Greenblatt"],
       "only the named investors: %s" % heads)
    for nm in NAMES_ALL:
        if nm not in ("David Einhorn", "Chris Bloomstran", "Joel Greenblatt"):
            ok(nm not in t and not re.search(r"\b%s\b" % re.escape(nm.split()[-1]), t), "no line names %s" % nm)
    for r in A.ADDED + ROSTER_INV:
        if r["name"] not in ("David Einhorn", "Chris Bloomstran", "Joel Greenblatt"):
            for m in r["mgrnos"]:
                ok(not re.search(r"\b%d\b" % m, t), "no other filer number")
    ok(not [c for c in CUS if c in t], "no identifier of a security")
    for w in FORBID:
        ok(not has_word(t, w), "outcome word in the report: %r" % w)
    # Bloomstran: below 20
    bb = block(L, "Chris Bloomstran")
    ok(len(bb) == 3 and bb[1].startswith("counts: ") and bb[2] == "below 20: nothing can be verified",
       "below 20: %s" % bb)
    # Einhorn: counts, T2 and industries
    eb = block(L, "David Einhorn")
    et_ = "\n".join(eb)
    g = G_ADDED[(G_ADDED.inv == "David Einhorn") & (G_ADDED.ym >= V.P0) & (G_ADDED.ym <= V.P1)]
    nfq = int(REVA[REVA.mgrno == 42315].rdate.nunique())
    m = re.search(r"counts: filer-quarters (\d+) \(filer numbers 1\) \| book quarters (\d+) \| purchases NEW (\d+), NEW1 "
                  r"(\d+), CONV (\d+) \|", et_)
    ok(m and int(m.group(1)) == nfq and int(m.group(3)) == int(g.new.sum())
       and int(m.group(4)) == int((g.new & (g.w >= V.NEW1_W)).sum())
       and int(m.group(5)) == int((g.conv_a | g.conv_b).sum()), "Einhorn counts = eq_rev's books: %s" % (
           (m.groups() if m else None),))
    gb = "\n".join(block(L, "Joel Greenblatt"))
    g2 = G_ADDED[(G_ADDED.inv == "Joel Greenblatt") & (G_ADDED.ym >= V.P0) & (G_ADDED.ym <= V.P1)]
    m2 = re.search(r"purchases NEW (\d+), NEW1 (\d+), CONV (\d+) \|.*\| profile set (\w+):", gb)
    ok(m2 and (int(m2.group(1)), int(m2.group(2)), int(m2.group(3))) == (
        int(g2.new.sum()), int((g2.new & (g2.w >= V.NEW1_W)).sum()), int((g2.conv_a | g2.conv_b).sum()))
       and int(m2.group(1)) > int(m2.group(2)), "Greenblatt counts = eq_rev's books: %s" % ((m2.groups() if m2 else None),))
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
    nfq = int(REVA[REVA.mgrno.isin([9118, 14885])].drop_duplicates(["mgrno", "rdate"]).shape[0])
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
    check_refusals(M)
    check_pull(M)
    check_report(M)
    check_roster_path(M)


check_all(A)
print("pull(), report(), roster path equal to eq_rev, refusals, no outcome code: OK (%d checks)" % NCHK[0])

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
FAULTS = [
    ("pull passes every name through to load", "        return pd.DataFrame()\n", "        return load(name)\n"),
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
    ("final line ignores reva_s34", "    left = ([] if _has(load, S34) else [S34]) +", "    left = [] +"),
    ("report reads eq_rev's own 13F set", "        return load(s34 if name == REV_S34 else name)", "        return load(name)"),
    ("wrong job named for rev_ sets", '("rev_", "eq_rev_pull_v1 (eq_rev.pull)")', '("rev_", "eq_ref_pull_v1 (eq_ref.pull)")'),
    ("NEW count reads NEW1", "int(d.new.sum()), int(d.new1.sum())", "int(d.new1.sum()), int(d.new1.sum())"),
    ("duplicate names allowed", " or len(set(names)) != len(names)", ""),
]
caught = 0
for desc, old, new in FAULTS:
    ok(txt.count(old) == 1, "planted fault applies once: %s" % desc)
    mod = types.ModuleType("eq_reva_fault")
    mod.__file__ = REVA_FILE
    exec(compile(txt.replace(old, new), REVA_FILE, "exec"), mod.__dict__)   # noqa: S102
    V.INVESTORS = ROSTER_INV
    try:
        check_all(mod)
        print("   NOT CAUGHT: %s" % desc)
    except Exception:  # noqa: BLE001
        caught += 1
    finally:
        V.INVESTORS = ROSTER_INV
ok(caught == len(FAULTS), "planted faults caught %d of %d" % (caught, len(FAULTS)))
print("planted faults: %d of %d caught" % (caught, len(FAULTS)))
print("checks %d" % NCHK[0])
print("REVA SMOKE OK")
