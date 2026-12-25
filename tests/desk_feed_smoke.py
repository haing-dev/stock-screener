"""Smoke test of the live purchase feed (desks/; PURCHASE_FEED_SPEC_v1.md section 7). Invented data only, no network.

1. Constants of spec sections 3-4 and the version; the unit date is the one of triage/owners.py.
2. Hand cases (hc_*): every boundary of section 3 (5 / 150 stocks, $100 million, the filing before q, 8 earlier passes
   not consecutive, q never among them, the 24-quarter history, 1% and 50% inclusive, the unit date on both sides
   and by filing date, the factor-300 flag, first filing by date, amendments and notices ignored, options and
   principal amounts ignored, share classes added up, funds / depositary receipts / no 10-K / no sector left out),
   the loose cut and its grey zone, "held before" by each of the three tests of 4.2 for purchases and exits, exits of
   a picker whose earlier book fails the test, P1 and X1 by the home sector, the home sector from earlier quarters
   only, timing by scans (q+2 .. q+13 and q+25; a late filing starts late and ends on time; nothing before q+2),
   as-of (later filings change nothing), managers by CIK only.
3. The two sources agree: one filing written as a data-set ZIP and as EDGAR XML gives the same book; the store
   keeps amendments and notices as metadata only, drops option and principal rows and applies the loose cut.
4. End to end with a fake SEC / OpenFIGI: resumable (a zero budget reads nothing and writes no signal), the
   complete run writes signals, manifest and a counts-only status; the status and the log hold no company name,
   manager name, CIK or CUSIP of the invented data; a sector with fewer than 10 pickers prints "under 10"; a refused
   lookup leaves the run incomplete and writes no signal; error text is cleaned.
5. Mutation list: copies of desks/feed.py with one planted fault each must fail the hand cases.

python3 tests/desk_feed_smoke.py   ->  DESK FEED SMOKE OK
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from desks import feed as F  # noqa: E402
from desks import ids as I  # noqa: E402
from desks import run as RUN  # noqa: E402
from desks import sec13f as S  # noqa: E402

SRC = os.path.join(ROOT, "desks", "feed.py")
NCHECK = [0]
T0 = time.time()


def ok(cond, what):
    NCHECK[0] += 1
    if not cond:
        raise AssertionError(what)


def ck(s8):
    """s8 + its CUSIP check digit (the test's own copy of the rule)"""
    t = 0
    for i, ch in enumerate(s8):
        v = int(ch) if ch.isdigit() else ord(ch) - 55
        v = v * 2 if i % 2 else v
        t += v // 10 + v % 10
    return s8 + str((10 - t % 10) % 10)


def V(s9):
    """the same identifier with a right check digit"""
    return ck(s9[:8])


def W(s9):
    """the same identifier with a wrong check digit"""
    r = V(s9)
    return r[:8] + str((int(r[8]) + 1) % 10)


# ------------------------------------------------------------------------------------------------- 1. constants
ok(F.VERSION == "feed-1.3.2", "version")
ok((F.NMIN, F.NMAX, F.VMIN, F.NEARLIER, F.W1, F.SPEC) == (5, 150, 1e8, 8, 0.01, 0.50), "picker constants")
ok((F.HISTORY_Q, F.UNIT_FLAG, F.DOLLARS_FROM, F.MAX_CUSIPS) == (24, 300, "2023-01-03", 400), "data constants")
ok((F.READ_Q, F.EVENT_Q, F.CAND_MIN, F.REF_N, F.REF_MIN) == (32, 8, F.NEARLIER - 2, 5, 3), "amendment 1 constants")
ok((F.START_M, F.RUN_M, F.RUN24_M, F.TOO_FEW) == (2, 12, 24, 10), "timing constants")
ok(F.STOCK_TYPES == ("Common Stock", "REIT"), "stock types")
from triage.owners import DOLLARS_FROM as OWN_DF  # noqa: E402
ok(OWN_DF == F.DOLLARS_FROM, "unit date as in triage/owners.py")
ok(F.qend_on_or_before("2025-11-30") == "2025-09-30" and F.qend_on_or_before("2025-12-31") == "2025-12-31"
   and F.qend_on_or_before("2025-12-30") == "2025-09-30" and F.qadd("2025-09-30", -24) == "2019-09-30"
   and F.qadd("2024-12-31", 1) == "2025-03-31" and F.month_end(F.mi("2024-02-10")) == "2024-02-29", "date helpers")
import desks.run as _RUN_UA
ok(_RUN_UA.clean_ua(" A  B\nc@d.e \r\n") == "A B c@d.e" and _RUN_UA.clean_ua("") == "" and _RUN_UA.clean_ua(None) == "",
   "the SEC user agent is made one header line (a line break in the secret broke every request)")
print("1. constants and dates: OK")

# ------------------------------------------------------------------------------------------------- invented world
SECT = {"IT": "3674", "HC": "2834", "EN": "1311", "FI": "6022", "CS": "2011"}
INFO, NAME, CO = {}, {}, {}
MGR_NAMES = {}


def company(key, sec="IT", ty="Common Stock", k10=True, sic=None, classes=1):
    """an invented company: CIK, one CUSIP per share class, issuer name"""
    i = len(CO) + 1
    cik = "71%05d" % i
    lead = "Q" if i % 2 else "4"                    # half letter-first (CINS numbers), half digit-first (CUSIPs)
    cus = [ck("%s%05d%s1" % (lead, i, "AB"[k] if k < 2 else "C")) for k in range(classes)]
    nm = "ZETA%04d WIDGETS INC" % i
    for c in cus:
        INFO[c] = {"ty": ty, "cik": cik, "sic": sic if sic is not None else SECT.get(sec), "k10": k10}
        NAME[c] = nm
    CO[key] = {"cik": cik, "cus": cus, "name": nm}
    return CO[key]


for k in range(1, 201):
    company("it%d" % k, "IT")
    company("hc%d" % k, "HC")
for k in range(1, 61):
    company("en%d" % k, "EN")
    company("fi%d" % k, "FI")
company("fund", "IT", ty="ETP")
company("adr", "IT", ty="ADR")
company("no10k", "IT", k10=False)
company("nosec", "IT", sic="9999")
company("twoclass", "IT", classes=2)
for _k, _alt in (("heldA", "H77777A10"), ("exitA", "J88888A10")):     # a second CUSIP: other prefix, other name
    company(_k, "IT")
    INFO[_alt] = dict(INFO[CO[_k]["cus"][0]])
    NAME[_alt] = "QUITE DIFFERENT %s LTD" % _k.upper()
    CO[_k]["cus"].append(_alt)
for k in ("newB", "newC", "newD", "exB", "exC", "exD", "newOpt", "newPrn", "it_new", "hc_new", "x_it", "x_hc",
          "n1", "n099", "x1", "x099", "lateN", "earlyN"):
    company(k, "HC" if k in ("hc_new", "x_hc") else "IT")
UNKNOWN_PREFIX = "U"            # CUSIPs that OpenFIGI does not know (not in INFO)

_ACC = [0]


def accn():
    _ACC[0] += 1
    return "0009990000-25-%06d" % _ACC[0]


def default_filed(q):
    return F.month_end(F.mi(q) + 2)[:8] + "14"


def rows_of(book, filed):
    """book {key or cusip: dollars} -> raw rows (VALUE in thousands for a filing dated before the unit date)"""
    out = []
    div = 1000.0 if filed < F.DOLLARS_FROM else 1.0
    for k, v in book.items():
        if isinstance(k, tuple):                      # (cusip, name, sh type, put/call)
            cu, nm, sh, pc = k
        else:
            cu, nm, sh, pc = (CO[k]["cus"][0], CO[k]["name"], "SH", "") if k in CO else (k, NAME.get(k, k), "SH", "")
        out.append((cu, nm, v / div, sh, pc))
    return out


SPECS = []                                             # every filing made, for the end-to-end run


def fil(m, mgr, q, book, filed=None, form="13F-HR", rtype="13F HOLDINGS REPORT", extra=(), acc=None):
    filed = filed or default_filed(q)
    rows = rows_of(book, filed) + list(extra)
    a = acc or accn()
    SPECS.append({"accn": a, "mgr": mgr, "q": q, "filed": filed, "form": form, "rtype": rtype, "rows": rows})
    return m.Filing.make(a, mgr, q, filed, form, rtype, rows)


QS = ["2023-03-31", "2023-06-30", "2023-09-30", "2023-12-31", "2024-03-31", "2024-06-30", "2024-09-30", "2024-12-31",
      "2025-03-31", "2025-06-30", "2025-09-30"]
Q = "2025-09-30"
SCAN = "2025-11-30"


def mix(it=4, hc=3, en=3, each=20e6, off=0):
    """book of it + hc + en companies at `each` dollars"""
    b = {}
    for k in range(it):
        b["it%d" % (k + 1 + off)] = each
    for k in range(hc):
        b["hc%d" % (k + 1 + off)] = each
    for k in range(en):
        b["en%d" % (k + 1 + off)] = each
    return b


def history(m, mgr, quarters, book_fn, **kw):
    return [fil(m, mgr, q, book_fn(q), **kw) for q in quarters]


def compute(m, filings, scan=SCAN):
    return m.compute(filings, m.classify(INFO), scan)


def pickers(res, mgr=None):
    return {(p["mgr"], p["q"]): p for p in res["pickers"] if mgr is None or p["mgr"] == mgr}


def events(res, mgr, kind=None, q=Q):
    return {e["company"]: e for e in res["events"] if e["mgr"] == mgr and e["q"] == q
            and (kind is None or e["kind"] == kind)}


def cik(key):
    return CO[key]["cik"]


# ------------------------------------------------------------------------------------------------- 2. hand cases
def hc_picker_bounds(m):
    fs = []
    variants = {
        "9000001": ({"it%d" % k: 20e6 for k in range(1, 6)}, True),               # 5 stocks, $100m
        "9000002": ({"it%d" % k: 25e6 for k in range(1, 5)}, False),              # 4 stocks
        "9000003": ({"it%d" % k: 1e6 for k in range(1, 151)}, True),              # 150 stocks, $150m
        "9000004": ({"it%d" % k: 1e6 for k in range(1, 152)}, False),             # 151 stocks
        "9000005": (dict({"it%d" % k: 20e6 for k in range(1, 5)}, it5=20e6 - 1), False),   # $1 under $100m
    }
    for mgr, (bq, _) in variants.items():
        fs += history(m, mgr, QS[:-1], lambda q: mix())
        fs.append(fil(m, mgr, Q, bq))
    res = compute(m, fs)
    for mgr, (bq, want) in variants.items():
        ok(((mgr, Q) in pickers(res)) == want, "picker bound %s" % mgr)
    ok(pickers(res)[("9000003", Q)]["n"] == 150 and pickers(res)[("9000001", Q)]["value"] == 1e8, "count and value")


def hc_prev_filed(m):
    fs = []
    fs += history(m, "9000011", QS[:-2], lambda q: mix())                      # no filing for q-1
    fs.append(fil(m, "9000011", Q, mix()))
    fs += history(m, "9000012", QS[:-2], lambda q: mix())                      # q-1 fails the test: still filed
    fs.append(fil(m, "9000012", QS[-2], {"it1": 1e6, "it2": 1e6, "it3": 1e6}))
    fs.append(fil(m, "9000012", Q, mix()))
    fs += history(m, "9000013", QS[:-2], lambda q: mix())                      # q-1 only an amendment
    fs.append(fil(m, "9000013", QS[-2], mix(), form="13F-HR/A"))
    fs.append(fil(m, "9000013", Q, mix()))
    fs += history(m, "9000014", QS[:-2], lambda q: mix())                      # q-1 only a notice
    fs.append(fil(m, "9000014", QS[-2], {}, form="13F-NT", rtype="13F NOTICE"))
    fs.append(fil(m, "9000014", Q, mix()))
    fs += history(m, "9000015", QS[:-2], lambda q: mix())                      # a 13F-HR marked as notice
    fs.append(fil(m, "9000015", QS[-2], mix(), rtype="13F NOTICE"))
    fs.append(fil(m, "9000015", Q, mix()))
    res = compute(m, fs)
    pk = pickers(res)
    ok(("9000011", Q) not in pk, "no filing for q-1: not a picker")
    ok(("9000012", Q) in pk, "q-1 filed but failing: picker")
    ok(("9000013", Q) not in pk, "an amendment is not a filing for q-1")
    ok(("9000014", Q) not in pk and ("9000015", Q) not in pk, "a notice is not a filing for q-1")


def hc_earlier(m):
    fs = []
    small = {"it1": 1e6, "it2": 1e6}
    # 8 passes before q, not consecutive (failing quarters between)
    for i, q in enumerate(["2022-03-31", "2022-06-30", "2022-09-30"] + QS):
        good = q not in ("2023-06-30", "2023-12-31", "2024-06-30")
        fs.append(fil(m, "9000021", q, mix() if good else small))
    # exactly 7 passes before q: not a picker (q itself must not count)
    for q in QS[3:]:
        fs.append(fil(m, "9000022", q, mix()))
    # 8 passes before q but one is outside the 24 quarter-ends read
    for q in ["2019-06-30"] + QS[3:]:
        fs.append(fil(m, "9000023", q, mix()))
    # 7 passes at quarter-ends + one at a month that is not a quarter-end: not a picker
    for q in ["2024-08-31"] + QS[3:]:
        fs.append(fil(m, "9000024", q, mix()))
    res = compute(m, fs)
    pk = pickers(res)
    ok(("9000024", Q) not in pk, "a period that is not a quarter-end is never a filing")
    ok(("9000021", Q) in pk, "8 earlier passes, not consecutive: picker")
    ok(("9000022", Q) not in pk, "7 earlier passes: not a picker (q never counts)")
    ok(("9000023", Q) not in pk, "a pass older than 24 quarter-ends is not read")
    ok(("9000022", "2025-06-30") not in pk, "6 earlier passes at q-1")


def hc_weights(m):
    fs = history(m, "9000031", QS[:-2], lambda q: mix())
    b0 = mix(it=9, hc=0, en=0, each=22e6)                                        # $198m
    fs.append(fil(m, "9000031", QS[-2], dict(b0)))
    fs.append(fil(m, "9000031", Q, dict(b0, n1=2e6)))                            # exactly 1%
    fs += history(m, "9000032", QS[:-2], lambda q: mix())
    fs.append(fil(m, "9000032", QS[-2], dict(mix(it=9, hc=0, en=0, each=22e6))))
    fs.append(fil(m, "9000032", Q, dict(mix(it=9, hc=0, en=0, each=22.002222222222222e6), n099=1.98e6)))
    # exits: x1 at exactly 1% and x099 at 0.99% of the book at q-1, both gone at q
    fs += history(m, "9000033", QS[:-2], lambda q: mix())
    fs.append(fil(m, "9000033", QS[-2], dict(mix(it=9, hc=0, en=0, each=22e6), x1=2e6)))
    fs.append(fil(m, "9000033", Q, mix(it=9, hc=0, en=0, each=22e6)))
    fs += history(m, "9000034", QS[:-2], lambda q: mix())
    fs.append(fil(m, "9000034", QS[-2], dict(mix(it=9, hc=0, en=0, each=22.002222222222222e6), x099=1.98e6)))
    fs.append(fil(m, "9000034", Q, mix(it=9, hc=0, en=0, each=22e6)))
    res = compute(m, fs)
    ok(cik("n1") in events(res, "9000031", "new1"), "NEW1 at exactly 1%")
    ok(cik("n099") not in events(res, "9000032", "new1"), "no NEW1 at 0.99%")
    ok(cik("x1") in events(res, "9000033", "exit"), "exit at exactly 1%")
    ok(cik("x099") not in events(res, "9000034", "exit"), "no exit at 0.99%")


def hc_spec(m):
    fs = []
    # earlier books: health care 50%, information technology 50%: tie -> 'Health care' (alphabetical), specialist
    fs += history(m, "9000041", QS[:-1], lambda q: mix(it=5, hc=5, en=0))
    fs.append(fil(m, "9000041", Q, dict(mix(it=5, hc=5, en=0), hc_new=5e6)))
    # 45% / 45% / 10%: no specialist
    fs += history(m, "9000042", QS[:-1], lambda q: dict(mix(it=9, hc=9, en=2, each=5e6)))
    fs.append(fil(m, "9000042", Q, dict(mix(it=9, hc=9, en=2, each=5e6), hc_new=5e6)))
    res = compute(m, fs)
    p1 = pickers(res)[("9000041", Q)]
    ok(p1["home"] == "Health care" and p1["spec"] and abs(p1["share"] - 0.5) < 1e-12, "50% inclusive, tie alphabetical")
    ok(events(res, "9000041", "new1")[cik("hc_new")]["inhome"], "P1 at exactly 50%")
    p2 = pickers(res)[("9000042", Q)]
    ok(not p2["spec"] and not events(res, "9000042", "new1")[cik("hc_new")]["inhome"], "45% is not a specialist")
    sig = res["signals"]
    ok("P1" in sig.get(cik("hc_new"), {}) and sig[cik("hc_new")]["P1"] == [1, 1, 1], "P1 signal with its counts")
    ok(sig[cik("hc_new")]["P0"] == [1, 2, 2], "P0: two events by two pickers")


def hc_unit(m):
    ids = m.classify(INFO)
    b5 = {"it%d" % k: 20e6 for k in range(1, 6)}                                    # $100m
    fa = m.Filing.make(accn(), "9000051", "2022-12-31", "2023-01-02", rows=rows_of(b5, "2023-01-02"))
    fb = m.Filing.make(accn(), "9000052", "2022-12-31", "2023-01-03", rows=rows_of(b5, "2023-01-03"))
    ra, _, pa = m.manager_books({"2022-12-31": fa}, ids)
    rb, _, pb = m.manager_books({"2022-12-31": fb}, ids)
    ok(abs(ra["2022-12-31"].value - 1e8) < 1e-3 and pa == ["2022-12-31"], "filed 2023-01-02: thousands x 1,000")
    ok(abs(rb["2022-12-31"].value - 1e8) < 1e-3 and pb == ["2022-12-31"], "filed 2023-01-03: dollars, by filing date")
    # the same raw thousands filed on 2023-01-03 are dollars: $100,000, no pass
    fc = m.Filing.make(accn(), "9000053", "2022-12-31", "2023-01-03", rows=rows_of(b5, "2023-01-02"))
    rc, _, pc = m.manager_books({"2022-12-31": fc}, ids)
    ok(abs(rc["2022-12-31"].value - 1e5) < 1e-6 and pc == [], "raw thousands read as dollars after the unit date")
    # factor-300 flag against the median of the 5 nearest earlier books (spec 10.2)
    def books(sizes, start="2023-03-31"):
        fs, q = {}, start
        for v in sizes:
            fs[q] = m.Filing.make(accn(), "9000054", q, default_filed(q),
                                  rows=rows_of({"it%d" % k: v / 5 for k in range(1, 6)}, default_filed(q)))
            q = m.qadd(q, 1)
        return fs

    def flags(sizes):
        _, flag, passes = m.manager_books(books(sizes), ids)
        return [flag[q] for q in sorted(flag)], passes
    n = 1e8
    f, _ = flags([n] * 6 + [300 * n, n])                       # probe P4: one wrong quarter, then a correct newest
    ok(f == [False] * 6 + [True, False], "only the wrong-unit quarter is flagged (P4): %s" % f)
    f, _ = flags([300 * n] + [n] * 4)                          # a wrong first book: reference from either side
    ok(f == [True] + [False] * 4, "a wrong first book is flagged, its neighbours not: %s" % f)
    f, passes = flags([n] * 5 + [300 * n])
    ok(f[-1] and len(passes) == 5, "exactly 300x above: flagged, not a pass")
    f, _ = flags([n] * 5 + [299 * n])
    ok(not f[-1], "299x above: not flagged")
    f, _ = flags([300 * n] * 5 + [n])
    ok(f[-1], "300x below: flagged")
    f, _ = flags([n] * 4 + [300 * n, 300 * n])                 # two wrong in a row: the median still flags both
    ok(f[-2:] == [True, True], "median, not mean, of the earlier books: %s" % f)
    f, _ = flags([n, n])                                        # fewer than 3 books in all: no flag
    ok(f == [False, False], "fewer than 3 books: no flag")
    base = [n] * 5 + [300 * n]
    f1, _ = flags(base)
    f2, _ = flags(base + [300 * n, 300 * n, 300 * n])
    ok(f1[5] == f2[5] and f2[5], "the flag of q does not change when later quarters are added")
    # three old books beyond the 24 quarter-ends before q, two earlier inside, three later: either side decides
    qq = "2025-03-31"
    sizes = {m.qadd(qq, -30): 300 * n, m.qadd(qq, -29): 300 * n, m.qadd(qq, -28): 300 * n, m.qadd(qq, -2): n,
             m.qadd(qq, -1): n, qq: n, m.qadd(qq, 1): n, m.qadd(qq, 2): n, m.qadd(qq, 3): n}
    fs = {q: m.Filing.make(accn(), "9000055", q, default_filed(q),
                           rows=rows_of({"it%d" % k: v / 5 for k in range(1, 6)}, default_filed(q)))
          for q, v in sizes.items()}
    _, flag, _ = m.manager_books(fs, ids)
    ok(not flag[qq], "books beyond the 24 quarter-ends before q are not earlier books of the reference")

    def flag_at(sizes, q):
        fs = {x: m.Filing.make(accn(), "9000056", x, default_filed(x),
                               rows=rows_of({"it%d" % k: v / 5 for k in range(1, 6)}, default_filed(x)))
              for x, v in sizes.items()}
        return m.manager_books(fs, ids)[1][q]
    # 3 earlier books (with a gap) decide even when later books would outvote them
    sz = {m.qadd(qq, -5): n, m.qadd(qq, -4): n, m.qadd(qq, -3): n, qq: 300 * n,
          m.qadd(qq, 1): 300 * n, m.qadd(qq, 2): 300 * n, m.qadd(qq, 3): 300 * n}
    ok(flag_at(sz, qq), "3 earlier books are enough; later books never enter")
    # only 2 earlier books: the 5 nearest on either side decide
    sz = {m.qadd(qq, -2): n, m.qadd(qq, -1): n, qq: 300 * n, m.qadd(qq, 1): 300 * n, m.qadd(qq, 2): 300 * n,
          m.qadd(qq, 3): 300 * n}
    ok(not flag_at(sz, qq), "2 earlier books are not enough: either side")


def hc_first_filing(m):
    fs = history(m, "9000061", QS[:-1], lambda q: mix())
    first = fil(m, "9000061", Q, dict(mix(), newB=5e6), filed="2025-11-10", acc="0009990000-25-900002")
    second = fil(m, "9000061", Q, dict(mix(), newC=5e6), filed="2025-11-12", acc="0009990000-25-900001")
    amend = fil(m, "9000061", Q, dict(mix(), newD=5e6), filed="2025-11-05", form="13F-HR/A")
    fs += [second, amend, first]
    # same day: the smaller accession number
    fs += history(m, "9000062", QS[:-1], lambda q: mix())
    fs += [fil(m, "9000062", Q, dict(mix(), newC=5e6), filed="2025-11-10", acc="0009990000-25-800002"),
           fil(m, "9000062", Q, dict(mix(), newB=5e6), filed="2025-11-10", acc="0009990000-25-800001")]
    res = compute(m, fs)
    ev = events(res, "9000061", "new1")
    ok(cik("newB") in ev and cik("newC") not in ev, "the first original by filing date")
    ok(cik("newD") not in ev, "an amendment is never used")
    ev2 = events(res, "9000062", "new1")
    ok(cik("newB") in ev2 and cik("newC") not in ev2, "same day: smaller accession number")


def hc_rows(m):
    fs = history(m, "9000071", QS[:-1], lambda q: mix())
    opt = (CO["newOpt"]["cus"][0], CO["newOpt"]["name"], 10e6, "SH", "CALL")
    prn = (CO["newPrn"]["cus"][0], CO["newPrn"]["name"], 10e6, "PRN", "")
    tw = CO["twoclass"]
    cls = [(tw["cus"][0], tw["name"], 1.2e6, "SH", ""), (tw["cus"][1], tw["name"], 1.2e6, "SH", "")]
    others = {k: 10e6 for k in ("fund", "adr", "no10k", "nosec")}
    fs.append(fil(m, "9000071", Q, dict(mix(), **others), extra=[opt, prn] + cls))
    res = compute(m, fs)
    ev = events(res, "9000071", "new1")
    ok(cik("newOpt") not in ev and cik("newPrn") not in ev, "options and principal amounts ignored")
    ok(cik("twoclass") in ev and abs(ev[cik("twoclass")]["w"] - 2.4e6 / 202.4e6) < 1e-12, "share classes added up")
    ok(all(cik(k) not in ev for k in others), "fund, depositary receipt, no 10-K, no sector left out")
    ok(pickers(res)[("9000071", Q)]["n"] == 11, "the book counts 10 + one company of two classes")


def hc_held(m):
    hA, eA = CO["heldA"], CO["exitA"]
    fs = history(m, "9000081", QS[:-2], lambda q: mix())
    prev = dict(mix(), exB=3e6, exC=3e6, exD=3e6)
    prev_extra = [(hA["cus"][1], NAME[hA["cus"][1]], 3e6, "SH", ""),                            # (a) other class of heldA
                  (CO["newB"]["cus"][0][:6] + "ZZ9", "OTHER WORDING", 3e6, "SH", ""),   # (b) same CUSIP-6, unknown
                  (V("U00000017"), "Newc Widgets Corporation", 3e6, "SH", ""),            # (c) same cleaned name
                  (V("U00000018"), "UNRELATED THING", 3e6, "SH", ""),
                  (eA["cus"][0], eA["name"], 3e6, "SH", "")]
    fs.append(fil(m, "9000081", QS[-2], prev, extra=prev_extra))
    cur = dict(mix(), newB=3e6, newD=3e6)
    cur_extra = [(hA["cus"][0], hA["name"], 3e6, "SH", ""),
                 (CO["newC"]["cus"][0], "NEWC WIDGETS INC", 3e6, "SH", ""),
                 (eA["cus"][1], NAME[eA["cus"][1]], 3e6, "SH", ""),                           # (a) exit test: other class
                 (CO["exB"]["cus"][0][:6] + "ZZ8", "SOMETHING ELSE", 3e6, "SH", ""),  # (b) exit test
                 (V("U00000020"), NAME[CO["exC"]["cus"][0]].replace("INC", "CORPORATION"), 3e6, "SH", "")]   # (c)
    fs.append(fil(m, "9000081", Q, cur, extra=cur_extra))
    res = compute(m, fs)
    ev = events(res, "9000081", "new1")
    ok(cik("heldA") not in ev, "held before (a): the same company under another CUSIP")
    ok(cik("newB") not in ev, "held before (b): the same first six CUSIP characters")
    ok(cik("newC") not in ev, "held before (c): the same cleaned issuer name")
    ok(cik("newD") in ev, "not held before: a NEW1 purchase")
    ex = events(res, "9000081", "exit")
    ok(cik("exitA") not in ex, "still held (a): no exit")
    ok(cik("exB") not in ex, "still held (b): no exit")
    ok(cik("exC") not in ex, "still held (c): no exit")
    ok(cik("exD") in ex, "not held at q: an exit")


def hc_exit_picker(m):
    fs = []
    for q in QS[3:-1]:                                                          # 7 passes: not a picker at q
        fs.append(fil(m, "9000091", q, dict(mix(), x_it=5e6)))
    fs.append(fil(m, "9000091", Q, mix()))
    fs += history(m, "9000092", QS[:-2], lambda q: mix())                      # earlier book fails the test
    fs.append(fil(m, "9000092", QS[-2], {"it1": 20e6, "it2": 20e6, "x_it": 5e6}))
    fs.append(fil(m, "9000092", Q, mix()))
    res = compute(m, fs)
    ok(not events(res, "9000091", "exit"), "no exit when the manager is not a picker at q")
    ok(cik("x_it") in events(res, "9000092", "exit"), "exit of a picker whose earlier book fails the test")


def hc_p1(m):
    fs = history(m, "9000101", QS[:-2], lambda q: mix(it=6, hc=2, en=2))
    fs.append(fil(m, "9000101", QS[-2], dict(mix(it=6, hc=2, en=2), x_it=5e6, x_hc=5e6)))
    fs.append(fil(m, "9000101", Q, dict(mix(it=6, hc=2, en=2), it_new=5e6, hc_new=5e6)))
    res = compute(m, fs)
    p = pickers(res)[("9000101", Q)]
    ok(p["home"] == "Information technology" and p["spec"], "IT specialist")
    s = res["signals"]
    ok("P1" in s[cik("it_new")] and "P0" in s[cik("it_new")], "home-sector purchase: P1 and P0")
    ok("P1" not in s[cik("hc_new")] and "P0" in s[cik("hc_new")], "purchase outside the home sector: P0 only")
    ok("X1" in s[cik("x_it")] and "X0" in s[cik("x_it")], "home-sector exit: X1 and X0")
    ok("X1" not in s[cik("x_hc")] and "X0" in s[cik("x_hc")], "exit outside the home sector: X0 only")
    ok("P1_24" in s[cik("it_new")] and "P1_24" not in s[cik("hc_new")], "P1_24 by the home sector")


def hc_home_lookahead(m):
    qs = QS[:-1]
    fs = [fil(m, "9000111", q, dict(mix(it=5, hc=3, en=2))) for q in qs]         # IT 50% before q
    fs.append(fil(m, "9000111", Q, dict(mix(it=0, hc=3, en=7), it_new=20e6)))    # q: no IT
    fs += [fil(m, "9000111", q, mix(it=0, hc=3, en=7)) for q in ("2025-12-31", "2026-03-31")]   # later: no IT
    res = compute(m, fs, scan="2026-04-30")
    p = pickers(res)[("9000111", Q)]
    ok(p["home"] == "Information technology" and p["spec"], "home sector from the 8 earlier passes only")
    ok("P1" in res["signals"][cik("it_new")], "P1 from the earlier home sector")


def hc_timing(m):
    fs = history(m, "9000121", QS[:-1], lambda q: mix())
    fs.append(fil(m, "9000121", Q, dict(mix(), it_new=5e6), filed="2025-11-14"))
    fs += history(m, "9000122", QS[:-1], lambda q: mix())
    fs.append(fil(m, "9000122", Q, dict(mix(), lateN=5e6), filed="2026-01-20"))
    fs += history(m, "9000123", QS[:-1], lambda q: mix())
    fs.append(fil(m, "9000123", Q, dict(mix(), earlyN=5e6), filed="2025-10-15"))
    want = {  # scan -> (it_new P0, it_new P0_24, lateN P0, earlyN P0)
        "2025-10-31": (False, False, False, False), "2025-11-30": (True, True, False, True),
        "2025-12-31": (True, True, False, True), "2026-01-31": (True, True, True, True),
        "2026-10-31": (True, True, True, True), "2026-11-30": (False, True, False, False),
        "2027-10-31": (False, True, False, False), "2027-11-30": (False, False, False, False)}
    for scan, w in want.items():
        s = compute(m, fs, scan)["signals"]
        got = ("P0" in s.get(cik("it_new"), {}), "P0_24" in s.get(cik("it_new"), {}),
               "P0" in s.get(cik("lateN"), {}), "P0" in s.get(cik("earlyN"), {}))
        ok(got == w, "timing at %s: %s" % (scan, got))
    ok(m.runs(Q, "2025-11-14", "2025-11-30", 12) and not m.runs(Q, "2025-11-14", "2026-11-30", 12)
       and m.runs(Q, "2025-11-14", "2027-10-31", 24) and not m.runs(Q, "2025-11-14", "2025-10-31", 24), "runs()")
    ok(not m.runs(Q, "2026-01-20", "2025-12-31", 12) and m.runs(Q, "2026-01-20", "2026-01-31", 12)
       and not m.runs(Q, "2026-01-20", "2026-11-30", 12), "runs(): a late filing starts at its month and ends on time")


def hc_asof(m):
    base = history(m, "9000131", QS[:-1], lambda q: mix())
    base.append(fil(m, "9000131", Q, dict(mix(), it_new=5e6)))
    base += history(m, "9000132", QS[:-2], lambda q: mix())                    # q-1 filed only after the scan
    base.append(fil(m, "9000132", Q, dict(mix(), hc_new=5e6)))
    r0 = compute(m, base)
    later = [fil(m, "9000131", "2025-12-31", dict(mix(), n1=5e6), filed="2026-02-14"),
             fil(m, "9000131", Q, mix(), filed="2025-12-05"),                  # a second original, later
             fil(m, "9000131", Q, mix(), filed="2025-12-06", form="13F-HR/A"),
             fil(m, "9000132", QS[-2], mix(), filed="2025-12-20"),             # late filing for q-1
             fil(m, "9000133", Q, dict(mix(), n099=5e6), filed="2025-12-01")]
    r1 = compute(m, base + later)
    ok(r1["signals"] == r0["signals"], "signals unchanged when later filings are added")
    ok(r1["pickers"] == r0["pickers"] and len(r1["events"]) == len(r0["events"]), "pickers and events unchanged")
    ok(("9000132", Q) not in pickers(r1), "a filing dated after the scan is not used")


def hc_loose(m):
    many = [(ck("U%07d" % k), "BOND THING %d" % k, 1.0, "SH", "") for k in range(390)]
    f400 = m.Filing.make(accn(), "9000141", Q, default_filed(Q), rows=rows_of(mix(), default_filed(Q)) + many)
    f401 = m.Filing.make(accn(), "9000141", Q, default_filed(Q),
                         rows=rows_of(mix(), default_filed(Q)) + many + [(V("U99999999"), "X", 1.0, "SH", "")])
    ok(f400.kept and f400.ncusip == 400 and not f401.kept and f401.cusips is None, "loose cut at 400 distinct CUSIPs")
    opts = m.Filing.make(accn(), "9000141", Q, default_filed(Q), rows=rows_of(mix(), default_filed(Q)) +
                         [(ck("U%07d" % k), "X", 1.0, "SH", "PUT") for k in range(400)])
    ok(opts.kept and opts.ncusip == 10, "options do not count for the loose cut")
    dup = m.Filing.make(accn(), "9000141", Q, default_filed(Q), rows=rows_of(mix(), default_filed(Q)) + many +
                        [many[0]])
    ok(dup.kept and dup.ncusip == 400, "the loose cut counts distinct CUSIPs, not rows")
    fs = history(m, "9000142", QS[:-1], lambda q: mix())
    fs.append(fil(m, "9000142", Q, mix(), extra=many))
    res = compute(m, fs)
    ok(("9000142", Q) in pickers(res) and res["grey"] == 1, "grey zone: a pass with 151-400 distinct CUSIPs")


def hc_by_cik(m):
    fs = []
    for mgr, qs in (("9000151", QS[:5]), ("9000152", QS[5:])):                 # same name, different filers
        MGR_NAMES[mgr] = "SAME NAME CAPITAL"
        fs += history(m, mgr, qs, lambda q: mix())
    res = compute(m, fs)
    ok(not [p for p in res["pickers"] if p["mgr"] in ("9000151", "9000152")], "managers are never merged by name")


def hc_dates(m):
    ok(m.qend_on_or_before("2025-11-30") == "2025-09-30" and m.qend_on_or_before("2025-12-31") == "2025-12-31"
       and m.qend_on_or_before("2025-12-30") == "2025-09-30" and m.qadd("2025-09-30", -24) == "2019-09-30"
       and m.month_end(m.mi("2024-02-10")) == "2024-02-29" and m.window("2025-12-31") == ("2025-12-31", "2017-12-31"),
       "date helpers and the window")


def hc_fixed_by_q(m):
    """spec 10.1: the history of a picker at q is fixed by q (probe P3), events for q from Q-8, Q-32 read"""
    far = ["2019-09-30", "2019-12-31", "2020-03-31", "2020-06-30", "2020-09-30", "2020-12-31", "2021-03-31",
           "2021-06-30"]
    q = far[-1]
    small = {"it1": 1e6, "it2": 1e6}
    fs = [fil(m, "9000171", x, mix()) for x in far]
    while q < "2025-06-30":
        q = m.qadd(q, 1)
        fs.append(fil(m, "9000171", q, small))
    fs.append(fil(m, "9000171", Q, dict(mix(), it_new=5e6)))
    for scan, want in (("2025-11-30", True), ("2025-12-31", True), ("2026-06-30", True), ("2026-10-31", True),
                       ("2026-11-30", False)):
        on = "P0" in compute(m, fs, scan)["signals"].get(cik("it_new"), {})
        ok(on == want, "probe P3: signal at %s is %s" % (scan, on))
    # a picker at q = Q-8 whose 8th earlier pass is at q-24 = Q-32: read, counted, its events computed
    q0 = "2023-09-30"
    old = ["2017-09-30", "2018-09-30", "2019-09-30", "2020-09-30", "2021-09-30", "2022-09-30", "2022-12-31",
           "2023-03-31"]
    fs = [fil(m, "9000172", x, mix()) for x in old]
    fs.append(fil(m, "9000172", "2023-06-30", small))
    fs.append(fil(m, "9000172", q0, dict(mix(), n1=5e6)))
    res = compute(m, fs)
    ok(("9000172", q0) in pickers(res) and cik("n1") in events(res, "9000172", "new1", q=q0),
       "Q-32 read, Q-8 events computed")
    # pickers are listed only for q from Q-8 (N04c): a manager passing every quarter since 2018
    q, allq = "2018-03-31", []
    while q <= Q:
        allq.append(q)
        q = m.qadd(q, 1)
    res = compute(m, [fil(m, "9000174", x, mix()) for x in allq])
    got = sorted(p["q"] for p in res["pickers"] if p["mgr"] == "9000174")
    ok(got and got[0] == m.qadd(Q, -8), "pickers only from Q-8: first %s" % (got[:1],))
    # a pass at q-25 does not count (HISTORY_Q before q), although it is read
    fs = [fil(m, "9000173", x, mix()) for x in ["2019-06-30"] + QS[3:]]
    ok(("9000173", Q) not in pickers(compute(m, fs)), "a pass at q-25 does not count")


def hc_nonpicker(m):
    """M1: a manager that is not a picker gives no event, however large its new position"""
    fs = [fil(m, "9000181", q, dict(mix(), x_it=5e6)) for q in QS[3:-1]]     # 7 earlier passes
    fs.append(fil(m, "9000181", Q, dict(mix(), it_new=5e6)))
    fs.append(fil(m, "9000182", QS[-2], {"it1": 1e6, "it2": 1e6, "it3": 1e6}))  # 3 stocks, $3m
    fs.append(fil(m, "9000182", Q, {"it1": 1e6, "it2": 1e6, "it3": 1e6, "n1": 2e6}))
    res = compute(m, fs)
    ok(not [e for e in res["events"] if e["mgr"] in ("9000181", "9000182")], "no event from a non-picker")
    ok(not res["signals"], "no signal from non-pickers")


def hc_flagged_prev(m):
    """a flagged earlier book gives no exits; its rows still count for held-before"""
    fs = history(m, "9000191", QS[:-2], lambda q: mix())
    fs.append(fil(m, "9000191", QS[-2], {k: v * 300 for k, v in dict(mix(), x_it=5e6, heldA=5e6).items()}))
    fs.append(fil(m, "9000191", Q, dict(mix(), heldA=5e6)))
    res = compute(m, fs)
    ok(("9000191", Q) in pickers(res), "picker after a flagged q-1")
    ok(not events(res, "9000191", "exit"), "no exit from a flagged earlier book")
    ok(cik("heldA") not in events(res, "9000191", "new1"), "rows of a flagged book count for held")


def hc_repeat(m):
    """one picker, two running NEW1 purchases of one company: 2 events, 1 picker"""
    fs = history(m, "9000201", ["2022-06-30", "2022-09-30", "2022-12-31"] + QS[:-4], lambda q: mix())
    fs.append(fil(m, "9000201", QS[-4], dict(mix(), it_new=5e6)))     # new at 2024-12-31
    fs.append(fil(m, "9000201", QS[-3], mix()))                       # sold
    fs.append(fil(m, "9000201", QS[-2], mix()))
    fs.append(fil(m, "9000201", Q, dict(mix(), it_new=5e6)))          # new again
    s = compute(m, fs)["signals"]
    ok(s[cik("it_new")]["P0"] == [1, 2, 1], "events 2, distinct pickers 1: %s" % s[cik("it_new")]["P0"])


def hc_prev_beyond_cut(m):
    """q-1 beyond the loose cut: still filed (picker), its purchases not tested"""
    many = [(ck("U%07d" % k), "BOND THING %d" % k, 1.0, "SH", "") for k in range(400)]
    fs = history(m, "9000211", QS[:-2], lambda q: mix())
    fs.append(fil(m, "9000211", QS[-2], mix(), extra=many))
    fs.append(fil(m, "9000211", Q, dict(mix(), it_new=5e6)))
    res = compute(m, fs)
    ok(("9000211", Q) in pickers(res) and res["untestable"] == 1 and not events(res, "9000211"),
       "q-1 beyond the cut: picker, not tested")


def hc_oldest8(m):
    """home sector from the 8 MOST RECENT earlier passes"""
    fs = [fil(m, "9000221", q, mix(it=10, hc=0, en=0)) for q in QS[:2]]       # two oldest: 100% IT
    fs += [fil(m, "9000221", q, dict(mix(it=9, hc=9, en=2, each=10e6))) for q in QS[2:-1]]   # 45% IT
    fs.append(fil(m, "9000221", Q, dict(mix(it=9, hc=9, en=2, each=10e6), it_new=5e6)))
    p = pickers(compute(m, fs))[("9000221", Q)]
    ok(not p["spec"] and p["home"] == "Health care", "the 8 most recent earlier passes decide")


def hc_value_share(m):
    """home sector by mean share of VALUE, not of the number of stocks"""
    b = {"it1": 60e6, "it2": 60e6, "it3": 60e6}
    b.update({"hc%d" % k: 120e6 / 7 for k in range(1, 8)})
    fs = history(m, "9000231", QS[:-1], lambda q: dict(b))
    fs.append(fil(m, "9000231", Q, dict(b, it_new=5e6)))
    p = pickers(compute(m, fs))[("9000231", Q)]
    ok(p["home"] == "Information technology" and p["spec"], "value share 60% IT (stock count 30%)")


def hc_combination(m):
    fs = history(m, "9000241", QS[:-1], lambda q: mix())
    fs.append(fil(m, "9000241", Q, dict(mix(), it_new=5e6), rtype="13F COMBINATION REPORT"))
    ok(cik("it_new") in events(compute(m, fs), "9000241", "new1"), "combination reports are originals")


def hc_exit_timing(m):
    """exits: timed by q's filing (late filing), X0 12 months; the event carries q's filing date"""
    fs = history(m, "9000251", QS[:-2], lambda q: mix())
    fs.append(fil(m, "9000251", QS[-2], dict(mix(), x_it=5e6)))
    fs.append(fil(m, "9000251", Q, mix(), filed="2026-01-20"))
    r = compute(m, fs, "2026-01-31")
    ok(events(r, "9000251", "exit")[cik("x_it")]["filed"] == "2026-01-20", "exit carries q's filing date")
    for scan, want in (("2026-01-31", True), ("2026-10-31", True), ("2026-11-30", False)):
        ok(("X0" in compute(m, fs, scan)["signals"].get(cik("x_it"), {})) == want, "X0 at %s" % scan)


def hc_counts(m):
    """sector masks: exactly TOO_FEW pickers print the number, fewer print 'under 10'"""
    res = {"selected": {}, "books_q": {}, "events": [], "signals": {}, "scan": SCAN, "Q": Q, "lo": "x",
           "grey": 0, "flags": [], "untestable": 0,
           "pickers": [{"mgr": str(k), "q": Q, "home": "Energy" if k < 10 else "Financials", "spec": False}
                       for k in range(19)]}
    c = m.counts(res)
    ok(c["home"] == {"Energy": 10, "Financials": "under 10"}, "under 10: %s" % c["home"])


HAND = [hc_dates, hc_picker_bounds, hc_prev_filed, hc_earlier, hc_weights, hc_spec, hc_unit, hc_first_filing, hc_rows,
        hc_held, hc_exit_picker, hc_p1, hc_home_lookahead, hc_timing, hc_asof, hc_loose, hc_by_cik, hc_fixed_by_q,
        hc_nonpicker, hc_flagged_prev, hc_repeat, hc_prev_beyond_cut, hc_oldest8, hc_value_share, hc_combination,
        hc_exit_timing, hc_counts]
for h in HAND:
    h(F)
print("2. hand cases (%d): OK" % len(HAND))

# ------------------------------------------------------------------------------------------------- helpers 3-5
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def dmy(d):
    return "%s-%s-%s" % (d[8:10], MON[int(d[5:7]) - 1], d[:4])


def make_zip(specs, path):
    sub = ["ACCESSION_NUMBER\tFILING_DATE\tSUBMISSIONTYPE\tCIK\tPERIODOFREPORT"]
    cov = ["ACCESSION_NUMBER\tREPORTCALENDARORQUARTER\tREPORTTYPE\tFILINGMANAGER_NAME"]
    inf = ["ACCESSION_NUMBER\tINFOTABLE_SK\tNAMEOFISSUER\tTITLEOFCLASS\tCUSIP\tVALUE\tSSHPRNAMT\tSSHPRNAMTTYPE\tPUTCALL"]
    sk = 0
    for s in specs:
        sub.append("\t".join([s["accn"], dmy(s["filed"]), s["form"], s["mgr"].zfill(10), dmy(s["q"])]))
        cov.append("\t".join([s["accn"], dmy(s["q"]), s["rtype"], MGR_NAMES.get(s["mgr"], "INVENTED MGR %s" % s["mgr"][-3:])]))
        for cu, nm, v, sh, pc in s["rows"]:
            sk += 1
            inf.append("\t".join([s["accn"], str(sk), nm, "COM", cu, repr(v), "100", sh, pc]))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("SUBMISSION.tsv", "\n".join(sub) + "\n")
        z.writestr("COVERPAGE.tsv", "\n".join(cov) + "\n")
        z.writestr("INFOTABLE.tsv", "\n".join(inf) + "\n")
    return path


def xml_primary(s, total=None):
    q = s["q"]
    total = len(s["rows"]) if total is None else total
    return ('<?xml version="1.0"?><edgarSubmission xmlns="http://www.sec.gov/edgar/thirteenffiler"><headerData>'
            '<filerInfo><periodOfReport>%s-%s-%s</periodOfReport></filerInfo></headerData><formData><coverPage>'
            '<reportCalendarOrQuarter>%s-%s-%s</reportCalendarOrQuarter><filingManager><name>%s</name>'
            '</filingManager><reportType>%s</reportType></coverPage><summaryPage><tableEntryTotal>%d'
            '</tableEntryTotal></summaryPage></formData></edgarSubmission>' % (
                q[5:7], q[8:10], q[:4], q[5:7], q[8:10], q[:4], "INVENTED MGR", s["rtype"], total)).encode()


def xml_info(s):
    parts = ['<?xml version="1.0"?><informationTable xmlns="http://www.sec.gov/edgar/document/thirteenf/informationtable">']
    for cu, nm, v, sh, pc in s["rows"]:
        parts.append("<infoTable><nameOfIssuer>%s</nameOfIssuer><titleOfClass>COM</titleOfClass><cusip>%s</cusip>"
                     "<value>%s</value><shrsOrPrnAmt><sshPrnamt>100</sshPrnamt><sshPrnamtType>%s</sshPrnamtType>"
                     "</shrsOrPrnAmt>%s<investmentDiscretion>SOLE</investmentDiscretion></infoTable>" % (
                         nm.replace("&", "&amp;"), cu, repr(v), sh, ("<putCall>%s</putCall>" % pc) if pc else ""))
    parts.append("</informationTable>")
    return "".join(parts).encode()


class FakeNet:
    def __init__(self, pages=None):
        self.pages, self.calls = dict(pages or {}), []

    def get(self, url):
        self.calls.append(url)
        v = self.pages.get(url)
        return v() if callable(v) else v


def folder(s):
    return S.FOLDER.format(cik=int(s["mgr"]), nodash=s["accn"].replace("-", ""))


def edgar_pages(s, names=("primary_doc.xml", "infotable_x.xml"), info=None, total=None):
    base = folder(s)
    items = [{"name": n} for n in names] + [{"name": s["accn"] + ".txt"}]
    out = {base + "index.json": json.dumps({"directory": {"item": items}}).encode(),
           base + "primary_doc.xml": xml_primary(s, total)}
    if "infotable_x.xml" in names:
        out[base + "infotable_x.xml"] = xml_info(s) if info is None else info
    if "other.xml" in names:
        out[base + "other.xml"] = b'<?xml version="1.0"?><somethingElse><x>1</x></somethingElse>'
    return out


def load_copy(path, name):
    """a module from a file, inside package desks (relative imports resolve to the real modules)"""
    spec = importlib.util.spec_from_file_location("desks." + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Bundle:
    def __init__(self, S_=S, I_=I, R_=None):
        self.F, self.S, self.I = F, S_, I_
        self.R = R_ or load_copy(os.path.join(ROOT, "desks", "run.py"), "run_copy%d" % next(_NB))
        self.R.S, self.R.I = S_, I_
        self.R.FEED_FILE, self.R.ZLA_FILE = RUN.FEED_FILE, RUN.ZLA_FILE      # copies live in a temporary folder


_NB = iter(range(10 ** 6))
SCR = tempfile.mkdtemp(prefix="deskfeed_")

# ------------------------------------------------------------------------------------------------- 3. sources data
SPECS[:] = []
one = fil(F, "9000161", Q, dict(mix(), twoclass=3e6), extra=[(CO["newOpt"]["cus"][0], "OPT", 9e6, "SH", "CALL"),
                                                            (CO["newPrn"]["cus"][0], "PRN", 9e6, "PRN", ""),
                                                            (V("U00000099"), "A & B CO", 2e6, "SH", "")])
SPEC_ONE = dict(SPECS[-1])
AMD = fil(F, "9000161", Q, mix(), form="13F-HR/A", filed="2025-12-01")
NT = fil(F, "9000162", Q, {}, form="13F-NT", rtype="13F NOTICE")
BIG = fil(F, "9000163", Q, mix(), extra=[(ck("U%07d" % k), "B", 1.0, "SH", "") for k in range(395)])
ZP3 = make_zip(SPECS, os.path.join(SCR, "two.zip"))


def sc_sources(B):
    with zipfile.ZipFile(ZP3) as z:
        st = B.S.read_dataset(z)
    by = {f.accn: f for f in B.S.filings_of(st)}
    ok(all(x in by for x in (SPEC_ONE["accn"], AMD.accn, NT.accn, BIG.accn)), "every 13F submission in the store")
    ds = by[SPEC_ONE["accn"]]
    ed = B.S.filings_of(B.S.edgar_filing(FakeNet(edgar_pages(SPEC_ONE)), SPEC_ONE["mgr"], SPEC_ONE["accn"],
                                         SPEC_ONE["filed"]), "edgar")[0]
    ok((ds.cik, ds.period, ds.filed, ds.ncusip, ds.kept, ds.rtype) ==
       (ed.cik, ed.period, ed.filed, ed.ncusip, ed.kept, ed.rtype), "same filing metadata from both sources")
    ok(ds.cusips == ed.cusips and ds.names == ed.names and ds.values == ed.values and abs(ds.total - ed.total) < 1e-6,
       "same share rows from both sources")
    ids = F.classify(INFO)
    ok(F._Rows(ds, ids).book == F._Rows(ed, ids).book and F._Rows(ds, ids).book, "same book from both sources")
    ok(len(ds.cusips) == 12 and CO["newOpt"]["cus"][0] not in ds.cusips, "store drops option / principal rows")
    ok(abs(ds.total - 205e6) < 1e-6, "data-set total = share rows only (options, principal out): %s" % ds.total)
    ok(by[AMD.accn].form == "13F-HR/A" and by[AMD.accn].cusips is None and by[NT.accn].rtype == "13F NOTICE",
       "amendments and notices kept as metadata only")
    ok(not by[BIG.accn].kept and by[BIG.accn].ncusip == F.MAX_CUSIPS + 1 and abs(by[BIG.accn].total - 200e6 - 395) < 1e-6,
       "loose cut in the store (count stops at 401, total kept)")
    ok(B.S.parse_primary(xml_primary(SPEC_ONE))[:2] == (Q, "13F HOLDINGS REPORT"), "primary_doc period, report type")


def sc_index(B):
    idx = ("Form Type   Company Name    CIK   Date Filed  File Name\n" + "-" * 40 + "\n"
           "13F-HR      SOME FUND LLC   9000161   2025-11-14  edgar/data/9000161/0009990000-25-000777.txt\n"
           "13F-HR/A    SOME FUND LLC   9000161   2025-11-20  edgar/data/9000161/0009990000-25-000778.txt\n"
           "13F-HR      OTHER LP        9000999   2025-11-14  edgar/data/9000999/0009990000-25-000779.txt\n"
           "13F-HR      SOME FUND LLC   9000161   2025-08-31  edgar/data/9000161/0009990000-25-000780.txt\n"
           "13F-HR      SOME FUND LLC   9000161   2025-09-01  edgar/data/9000161/0009990000-25-000781.txt\n"
           "13F-HR      SOME FUND LLC   9000161   2025-12-01  edgar/data/9000161/0009990000-25-000782.txt\n")
    ok(B.S.parse_form_index(idx, "2025-08-31", "2025-11-30", {"9000161"}) ==
       [("9000161", "0009990000-25-000777", "2025-11-14"), ("9000161", "0009990000-25-000781", "2025-09-01")],
       "form index: originals of candidates, after the data sets' last day, up to the scan")
    ok(B.S.index_quarters("2025-08-31", "2026-01-31") == [(2025, 3), (2025, 4), (2026, 1)], "index quarters")
    ok(B.S.gaps([["2024-03-01", "2024-05-31"], ["2024-06-01", "2024-08-31"]]) == 0 and
       B.S.gaps([["2024-03-01", "2024-05-31"], ["2024-09-01", "2024-11-30"]]) == 1, "gaps between windows")
    links = [("a", ("2017-06-01", "2017-08-31")), ("b", ("2017-09-01", "2017-11-30")), ("c", ("2025-09-01",
                                                                                              "2025-11-30")),
             ("d", ("2025-12-01", "2026-02-28"))]
    ok([u for u, _ in B.S.needed(links, "2017-09-30", "2025-11-30")] == ["b", "c"],
       "data sets needed: ending on or after the oldest quarter-end, starting on or before the scan")


def sc_edgar(B):
    s = dict(SPEC_ONE)
    net = FakeNet(edgar_pages(s, names=("primary_doc.xml", "other.xml", "infotable_x.xml")))
    st = B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"])
    ok(st not in (None, B.S.UNREADABLE) and st["subs"] and st["subs"][0][8] and len(st["rows"].get(s["accn"], [])) == 12,
       "the table is the XML that holds infoTable elements")
    net = FakeNet(edgar_pages(s))
    net.pages[folder(s) + "index.json"] = b"<html>busy</html>"
    ok(B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"]) == "index not readable", "an unreadable folder index: next run")
    net = FakeNet(edgar_pages(s, names=("primary_doc.xml",)))
    ok(B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"]) == B.S.UNREADABLE, "no table file: not readable")
    empty = b'<?xml version="1.0"?><informationTable xmlns="x"></informationTable>'
    net = FakeNet(edgar_pages(s, info=empty))
    ok(B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"]) == B.S.UNREADABLE,
       "no row while the cover page reports rows: not readable")
    net = FakeNet(edgar_pages(s, info=empty, total=0))
    st = B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"])
    ok(st != B.S.UNREADABLE and st["subs"][0][8] and st["rows"][s["accn"]] == [], "an empty report is an empty book")
    net = FakeNet(edgar_pages(s))
    net.pages[folder(s) + "infotable_x.xml"] = None
    ok(B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"]) == "table unreachable", "table file unreachable: next run")
    net = FakeNet(edgar_pages(s))
    net.pages[folder(s) + "primary_doc.xml"] = b"<not xml"
    ok(B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"]) == "cover page not readable", "cover page unreadable: next run")
    sn = dict(s, rtype="13F NOTICE")
    f = B.S.filings_of(B.S.edgar_filing(FakeNet(edgar_pages(sn)), s["mgr"], s["accn"], s["filed"]), "edgar")[0]
    ok(f.rtype == "13F NOTICE" and not F.is_original(f), "a notice read from EDGAR is not an original")
    # update_edgar: a filing already in a data set is not read again; not readable stored; failures left
    d = os.path.join(SCR, "ue_%d" % next(_NB))
    s2 = dict(s, accn="0009990000-25-000888")
    s3 = dict(s, accn="0009990000-25-000889")
    pages = dict(edgar_pages(s2, names=("primary_doc.xml",)))
    idx = "\n".join("13F-HR  X  %s  2025-11-14  edgar/data/%s/%s.txt" % (x["mgr"], x["mgr"], x["accn"])
                    for x in (s, s2, s3))
    pages[S.FULL_INDEX.format(y=2025, q=4)] = idx.encode()
    net = FakeNet(pages)
    r = B.S.update_edgar(net, "2025-10-01", "2025-11-30", {s["mgr"]}, {s["accn"]}, d, time.time() + 60, lambda *a: 0,
                         "2025-12-01")
    ok(not [u for u in net.calls if folder(s) in u], "a filing already in a data set is not read from EDGAR")
    ok(r == (3, 1, 1) and B.S.read_gz(os.path.join(d, s2["accn"] + ".json.gz")).get("unreadable")
       and not os.path.exists(os.path.join(d, s3["accn"] + ".json.gz")), "update_edgar counts: %s" % (r,))
    ok(B.S.read_gz(os.path.join(d, s2["accn"] + ".json.gz")).get("filed") == "2025-11-14", "not readable keeps its date")
    # spec 13.5 (a): a failed read counts once a day whatever its reason; the third day stores it with the latest reason
    d = os.path.join(SCR, "ue_%d" % next(_NB))
    s4 = dict(s, accn="0009990000-25-000890")
    pages = dict(edgar_pages(s4))
    pages[folder(s4) + "primary_doc.xml"] = b"<not xml"
    pages[S.FULL_INDEX.format(y=2025, q=4)] = ("13F-HR  X  %s  2025-11-14  edgar/data/%s/%s.txt" % (
        s4["mgr"], s4["mgr"], s4["accn"])).encode()

    def run_day(day, pg=None, dd=None, mgrs=None):
        return B.S.update_edgar(FakeNet(pg or pages), "2025-10-01", "2025-11-30", mgrs or {s4["mgr"]}, set(),
                                dd or d, time.time() + 60, lambda *a: 0, day)

    def stored(accn=s4["accn"], dd=None):
        return B.S.read_gz(os.path.join(dd or d, accn + ".json.gz")) or {}
    out = [run_day("2025-12-01"), run_day("2025-12-02")]
    pages[folder(s4) + "primary_doc.xml"] = None                   # another reason later on day 2: latest kept
    again = [run_day("2025-12-02") for _ in range(3)]
    ok([o[2] for o in out + again] == [1] * 5 and not stored(), "runs repeated on one day count once: %s" % (out + again))
    fl = B.S.read_gz(os.path.join(d, "_fails.json.gz"))[s4["accn"]]
    ok(fl[:2] == ["cover page unreachable", 2], "the latest reason is kept, two days counted: %s" % fl)
    pages[folder(s4) + "primary_doc.xml"] = b"<not xml"
    r3 = run_day("2025-12-03")
    st3 = stored()
    ok(r3[2] == 0 and st3.get("unreadable") and st3.get("why") == "cover page not readable"
       and st3.get("filed") == "2025-11-14", "third day with a failure: not readable, latest reason: %s" % st3)
    # (c) any error while reading one filing = 'read error'; never ends the run
    def safe_read(net):
        try:
            return B.S._read(net, s["mgr"], s["accn"], s["filed"])
        except Exception as ex:                                     # noqa: BLE001 - a crash fails the check
            return "crash %s" % type(ex).__name__
    for bad in (b'{"directory": {"item": null}}', b'{"directory": {"item": [{"name": null}, {"name": "x.xml"}]}}'):
        net = FakeNet(edgar_pages(s))
        net.pages[folder(s) + "index.json"] = bad
        ok(safe_read(net) == "index not readable", "13.13a an index that is no folder listing (was a crash input in "
                                                   "1.3.1): index not readable: %s" % bad)

    def boom():
        raise RuntimeError("layout")
    net = FakeNet(edgar_pages(s))
    net.pages[folder(s) + "infotable_x.xml"] = boom
    ok(safe_read(net) == "read error", "a crash while one filing is read is a read error")
    pg = edgar_pages(s)
    pg[folder(s) + "primary_doc.xml"] = xml_primary(s).replace(b"<tableEntryTotal>12", b"<tableEntryTotal>inf")
    pg[folder(s) + "infotable_x.xml"] = b'<?xml version="1.0"?><informationTable xmlns="x"></informationTable>'
    ok(safe_read(FakeNet(pg)) in ("read error", B.S.UNREADABLE),
       "an infinite table total does not crash")
    # (b) outage rule on first-time tries only, with every boundary
    def outage_case(n_first, n_unreach, n_old=0, label=""):
        dd = os.path.join(SCR, "uo_%d" % next(_NB))
        fs_ = [dict(s, accn="0009990000-25-07%04d" % (k + 100 * next(_NB) % 9000)) for k in range(n_first + n_old)]
        pg = {S.FULL_INDEX.format(y=2025, q=4): "\n".join(
            "13F-HR  X  %s  2025-11-14  edgar/data/%s/%s.txt" % (x["mgr"], x["mgr"], x["accn"]) for x in fs_).encode()}
        olds, firsts = fs_[:n_old], fs_[n_old:]
        if olds:                                                    # failures already counted on an earlier day
            B.S.write_gz(os.path.join(dd, "_fails.json.gz"), {x["accn"]: ["index unreachable", 1, "2025-11-30"]
                                                              for x in olds})
        for k, x in enumerate(firsts):
            if k >= n_unreach:                                      # reachable but not readable
                pg.update(edgar_pages(x))
                pg[folder(x) + "primary_doc.xml"] = b"<not xml"
        run_day("2025-12-01", pg=pg, dd=dd, mgrs={s["mgr"]})
        fl = B.S.read_gz(os.path.join(dd, "_fails.json.gz")) or {}
        return sum(1 for x in fs_ if x["accn"] in fl and fl[x["accn"]][2] == "2025-12-01")
    ok(outage_case(4, 3) == 1, "4 first tries, 3 unreachable: outage, only the other failure counted")
    ok(outage_case(4, 2) == 4, "4 first tries, exactly half unreachable: no outage, all counted")
    ok(outage_case(3, 3) == 3, "3 first tries: no outage rule, all counted")
    ok(outage_case(5, 5) == 0, "5 first tries all unreachable: outage, none counted")
    ok(outage_case(0, 0, n_old=5) == 5, "no first-time try: no outage rule, the old failures are counted")
    ok(outage_case(2, 2, n_old=4) == 6, "outage judged on first-time tries only (2 of them, under 4): all counted")
    ok(outage_case(3, 3, n_old=2) == 5, "3 first tries + 2 old, all unreachable: no outage (old tries do not count)")
    ok(outage_case(4, 1, n_old=4) == 8, "4 first tries, 1 unreachable, 4 old unreachable: no outage (old failures do "
                                        "not count)")
    # five dead filings settle: day 1 outage, then counted on days 2-4
    dd = os.path.join(SCR, "uo_%d" % next(_NB))
    many = [dict(s, accn="0009990000-25-0009%02d" % k) for k in range(5)]
    idx = "\n".join("13F-HR  X  %s  2025-11-14  edgar/data/%s/%s.txt" % (x["mgr"], x["mgr"], x["accn"]) for x in many)
    pg = {S.FULL_INDEX.format(y=2025, q=4): idx.encode()}
    rs = [run_day("2025-12-0%d" % (k + 1), pg=pg, dd=dd, mgrs={s["mgr"]}) for k in range(4)]
    ok([r[2] for r in rs] == [5, 5, 5, 0] and all(stored(x["accn"], dd).get("unreadable") for x in many),
       "dead filings settle on the fourth day (day 1 outage): %s" % rs)
    # (d) a record stored for an unreachable reason is tried again at a later run and replaced when it reads
    pg.update(edgar_pages(many[0]))
    rs5 = run_day("2025-12-05", pg=pg, dd=dd, mgrs={s["mgr"]})
    ok(not stored(many[0]["accn"], dd).get("unreadable") and stored(many[0]["accn"], dd).get("subs")
       and stored(many[1]["accn"], dd).get("unreadable"), "a stored unreachable record is replaced when it reads")
    pg2 = dict(pages)
    pg2[folder(s4) + "primary_doc.xml"] = xml_primary(s4)
    run_day("2025-12-06", pg=pg2)
    ok(not stored().get("unreadable") and stored().get("subs"),
       "13.13c a record stored for a not-readable reason is tried again too, and replaced when it reads")


def ic_cache(B):
    path = os.path.join(SCR, "c_%d.jsonl" % next(_NB))
    c = B.I.Cache(path, B.I.figi_final)
    c.add([{"k": "900000110", "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None}])
    ok(not c.due("900000110", "2025-01-30") and c.due("900000110", "2025-01-31"), "unknown looked up after 30 days")
    c.add([{"k": "900000110", "d": "2025-01-31", "t": "AB", "ty": "Common Stock", "nm": "", "cik": "77", "ng": 1}])
    c.add([{"k": "900000110", "d": "2025-03-31", "t": "CD", "ty": "Common Stock", "nm": "", "cik": "88", "ng": 1}])
    ok(c.get("900000110")["cik"] == "77" and not c.due("900000110", "2030-01-01"), "a match is final")
    with open(path, "a") as f:
        f.write('{"k": "900000210", "d": "2025-0')            # a line cut by a stopped run
    c2 = B.I.Cache(path, B.I.figi_final)
    c2.add([{"k": "900000310", "d": "2025-02-01", "t": "", "ty": "", "nm": "", "cik": None}])
    c3 = B.I.Cache(path, B.I.figi_final)
    ok(c3.get("900000110")["cik"] == "77" and "900000310" in c3 and "900000210" not in c3,
       "reload: the match stays, an entry after a cut line is kept")
    with open(path, "a") as f:                             # two matches in the file (an older writer): first wins
        f.write(json.dumps({"k": "900000410", "d": "2025-01-01", "cik": "1", "ng": 1}) + "\n" +
                json.dumps({"k": "900000410", "d": "2025-02-01", "cik": "2", "ng": 1}) + "\n")
    ok(B.I.Cache(path, B.I.figi_final).get("900000410")["cik"] == "1", "the first match in the file stays")
    c3.add([{"k": "900000310", "d": "2025-03-05", "t": "", "ty": "ETP", "nm": "", "cik": None}])
    ok(B.I.Cache(path, B.I.figi_final).get("900000310")["ty"] == "ETP", "without a match the newest entry counts")
    pp = os.path.join(SCR, "p_%d.jsonl" % next(_NB))
    p = B.I.Cache(pp, B.I.profile_final)
    p.add([{"k": "1", "d": "2025-01-01", "sic": "3674", "k10": False},
           {"k": "2", "d": "2025-01-01", "sic": "9999", "k10": True},
           {"k": "3", "d": "2025-01-01", "sic": "3674", "k10": True}])
    ok(p.due("1", "2025-02-01") and p.due("2", "2025-02-01") and not p.due("3", "2030-01-01")
       and not p.due("1", "2025-01-20"), "profiles: final with a 10-K and a sector, else read again after 30 days")
    p.add([{"k": "1", "d": "2025-02-01", "sic": "3674", "k10": True}])
    ok(B.I.Cache(pp, B.I.profile_final).get("1")["k10"], "a profile that shows a 10-K later becomes final")


def ic_figi(B):
    path = os.path.join(SCR, "f_%d.jsonl" % next(_NB))
    c = B.I.Cache(path, B.I.figi_final)
    sent = []
    ans = {V("Q00001A10"): {"data": [{"marketSector": "Govt", "ticker": "T9", "securityType": "Bond"},
                                  {"marketSector": "Equity", "ticker": "BRK/B", "securityType": "Common Stock",
                                   "name": "BERK HATHAWAY"}]},
           V("Q00002A10"): {"error": "Invalid idValue"},
           V("Q00003A10"): {"warning": "No identifier found."}}

    def post(body):
        sent.extend(j["idValue"] for j in body)
        return [ans.get(j["idValue"], {"warning": "No identifier found."}) for j in body]
    sec = json.dumps({"fields": ["cik", "name", "ticker", "exchange"], "data": [[123, "Berk", "BRK-B", "NYSE"]]})
    tick = B.I.ticker_map(FakeNet({TICKERS_URL: sec.encode()}))
    cus = [V("Q00001A10"), V("Q00002A10"), V("Q00003A10"), "BAD-CUSIP", "q0000"]
    left = B.I.resolve_figi(cus, c, post, tick, "2025-01-01", time.time() + 60, batch=(100, 0.0))
    e = c.get(V("Q00001A10"))
    ok(e["cik"] == "123" and e["ty"] == "Common Stock", "equity result, ticker cleaned on both sides: %s" % e)
    ok("BAD-CUSIP" not in sent and "q0000" not in sent and not c.due("BAD-CUSIP", "2030-01-01"),
       "a CUSIP that is not 9 letters or digits is cached unknown for good, never sent")
    ok(c.due(V("Q00002A10"), "2025-01-01") and left == 1 and c.get(V("Q00003A10"))["cik"] is None,
       "control not answered: the refusal is not recorded, the identifier stays due")
    ans.update(CONTROL_OK)
    left = B.I.resolve_figi(cus, c, post, tick, "2025-01-02", time.time() + 60, batch=(100, 0.0))
    e2 = c.get(V("Q00002A10"))
    ok(left == 0 and not c.due(V("Q00002A10"), "2025-01-02") and e2.get("ref") and not e2.get("final")
       and e2.get("w") == "other" and c.refusals(V("Q00002A10")) == 1,
       "control answered: the refusal is recorded, unknown at this scan, never final: %s" % e2)
    ok(c.due(V("Q00002A10"), "2025-02-01") and not c.due(V("Q00002A10"), "2025-01-31"), "asked again after 30 days")
    ans[V("Q00002A10")] = {"data": [{"marketSector": "Equity", "ticker": "BRK/B", "securityType": "Common Stock"}]}
    B.I.resolve_figi([V("Q00002A10")], c, post, tick, "2025-02-01", time.time() + 60, batch=(100, 0.0))
    ok(c.get(V("Q00002A10"))["cik"] == "123", "refused, then answered: the answer stands")
    n = len(sent)
    B.I.resolve_figi([V("Q00003A10")], c, post, tick, "2025-01-30", time.time() + 60, batch=(100, 0.0))
    ok(len(sent) == n, "an unknown CUSIP is not sent again before 30 days")
    ans[V("Q00003A10")] = {"data": [{"marketSector": "Equity", "ticker": "BRK.B", "securityType": "Common Stock"}]}
    B.I.resolve_figi([V("Q00003A10")], c, post, tick, "2025-01-31", time.time() + 60, batch=(100, 0.0))
    ok(len(sent) == n + 1 and c.get(V("Q00003A10"))["cik"] == "123", "after 30 days looked up again and matched")
    c2 = B.I.Cache(os.path.join(SCR, "f_%d.jsonl" % next(_NB)), B.I.figi_final)
    B.I.resolve_figi([V("Q00001A10")], c2, lambda body: None, tick, "2025-01-01", time.time() + 60, batch=(100, 0.0))
    ok(V("Q00001A10") not in c2, "a failed request writes nothing")


CONTROL_OK = {"037833100": {"data": [{"marketSector": "Equity", "ticker": "CTLA", "securityType": "Common Stock"}]},
              "G1151C101": {"data": [{"marketSector": "Equity", "ticker": "CTLB", "securityType": "Common Stock"}]}}


def ic_profile(B):
    def subm(forms, files=()):
        return json.dumps({"sic": "3674", "filings": {"recent": {"form": forms},
                                                     "files": [{"name": n} for n in files]}}).encode()
    pages = {SUBMISSIONS_URL.format(cik=1): subm(["10-Q", "8-K"], ["p1.json", "p2.json", "p3.json", "p4.json"]),
             SUBMISSIONS_URL.format(cik=2): subm(["10-Q", "S-1"]), SUBMISSIONS_URL.format(cik=3): subm(["10-K405"]),
             SUBMISSIONS_URL.format(cik=4): subm(["10-Q"], ["q1.json"])}
    for k in range(1, 4):
        pages[B.I.FILES_URL.format(name="p%d.json" % k)] = json.dumps({"form": ["10-Q"]}).encode()
    pages[B.I.FILES_URL.format(name="p4.json")] = json.dumps({"form": ["10-KT"]}).encode()
    net = FakeNet(pages)
    ok(B.I.profile(net, "1") == {"sic": "3674", "k10": True}, "every older page is read until a 10-K is found")
    ok(B.I.profile(net, "2")["k10"] is False and B.I.profile(net, "3")["k10"] is True, "10-Q / S-1 no; 10-K405 yes")
    ok(B.I.profile(net, "4") is None and B.I.profile(net, "5") is None, "an unreachable page: no answer")
    c = B.I.Cache(os.path.join(SCR, "pr_%d.jsonl" % next(_NB)), B.I.profile_final)
    left = B.I.resolve_profiles({"3", "5"}, c, net, "2025-01-01", time.time() + 60)
    ok(left == 1 and "5" not in c and c.get("3")["k10"], "a profile that could not be read is not cached")
    figi = {"Q1": {"ty": "Common Stock", "cik": "5", "ng": 1}, "Q3": {"ty": "Common Stock", "cik": "3", "ng": 1},
            "Q4": {"ty": "ETP"}}
    inf = B.I.info(["Q1", "Q3", "Q4"], figi, c.d)
    ok(F.classify(inf) == {"Q3": ("3", "Information technology")}, "a company without a profile is not a stock")
    ok(B.I.type_counts(["Q1", "Q3", "Q4", "Q9"], figi) == {"(none)": 1, "Common Stock": 2, "ETP": 1}, "type counts")
    ok(B.I.stock_ciks(["Q1", "Q3", "Q4"], figi) == {"5", "3"}, "profiles only for stock types")


def poisoned_post(sent, poison=(V("PZZZZZ101"),), table=None):
    """a fake OpenFIGI (spec 12.1-12.2): BAD for a request holding a letter-first identifier sent as ID_CUSIP (or a
    digit-first one as ID_CINS), a job without exchCode US, or a poisoned identifier whatever its type; else the
    answers of `table` (default FIGI); the two control identifiers are always answered with a security"""
    table = FIGI if table is None else table

    def post(body):
        sent.append([(j["idValue"], j["idType"]) for j in body])
        if any(j["idValue"][:1].isalpha() and j["idType"] != "ID_CINS" for j in body) or \
                any(j["idValue"][:1].isdigit() and j["idType"] != "ID_CUSIP" for j in body) or \
                any(j.get("exchCode") != "US" for j in body) or any(j["idValue"] in poison for j in body):
            return "bad"
        return [table.get(j["idValue"]) or CONTROL_OK.get(j["idValue"]) or {"warning": "No identifier found."}
                for j in body]
    return post


def ic_split(B):
    tick = {"TK1": ("501", "A"), "TK2": ("502", "B")}
    q11, d12, pz = V("Q00011A10"), V("400012A10"), V("PZZZZZ101")
    table = {q11: {"data": [{"marketSector": "Equity", "ticker": "TK1", "securityType": "Common Stock"}]},
             d12: {"data": [{"marketSector": "Equity", "ticker": "TK2", "securityType": "REIT"}]}}
    cus = [q11, d12, pz] + [V("4%05dX10" % k) for k in range(19)] + [V("4A0000X10")] + [V("R%05dX10" % k) for k in range(20)]
    sent = []
    c = B.I.Cache(os.path.join(SCR, "s_%d.jsonl" % next(_NB)), B.I.figi_final)
    stop = {}
    left = B.I.resolve_figi(cus, c, poisoned_post(sent, table=table), tick, "2025-01-01", time.time() + 60,
                            batch=(16, 0.0), stop=stop)
    types = {v: t for req in sent for v, t in req}
    ok(all(types.get(x) == ("ID_CINS" if x[0].isalpha() else "ID_CUSIP") for x in cus),
       "every identifier sent with its type (letter first: ID_CINS)")
    ok([req for req in sent if [v for v, _ in req] == [x for x, _ in B.I.CONTROL]] == [list(B.I.CONTROL)],
       "the control identifiers sent once, in one request, after the refusal")
    ok((c.get(q11) or {}).get("cik") == "501" and (c.get(d12) or {}).get("cik") == "502",
       "letter-first and digit-first matched")
    ok(left == 0 and c.refusals(pz) == 1 and not c.due(pz, "2025-01-01") and not (c.get(pz) or {}).get("final")
       and all(not c.due(x, "2025-01-01") for x in cus), "everything else looked up; the poisoned one recorded, not final")
    ok(sum(1 for req in sent if len(req) == 1 and req[0][0] == pz) == 1 and not stop.get("why"),
       "the request is split down to the single poisoned identifier; no stop")
    # a stop that is not about the request ends the look-ups and says why
    c2 = B.I.Cache(os.path.join(SCR, "s_%d.jsonl" % next(_NB)), B.I.figi_final)
    stop = {}
    left = B.I.resolve_figi(cus, c2, lambda body: "rate-limit", tick, "2025-01-01", time.time() + 60, batch=(16, 0.0),
                            stop=stop)
    ok(stop.get("why") == "rate-limit" and left == len(cus) and not [k for k in c2.all if c2.refusals(k)],
       "a rate limit ends the look-ups, counts no refusal, says why")
    stop = {}
    B.I.resolve_figi(cus, c2, lambda body: None, tick, "2025-01-01", time.time() + 60, batch=(16, 0.0), stop=stop)
    ok(stop.get("why") == "network", "no answer: stop 'network'")
    pc = B.I.prefix_counts(cus + [V("Q99999A10")], c, {q11: ("501", "IT"), d12: ("502", "RE")}, "2025-01-03")
    ok(pc["digit"]["all"] == 21 and pc["digit"]["stock"] == 1 and pc["digit"]["unknown"] == 20 and
       pc["letter"]["all"] == 23 and pc["letter"]["stock"] == 1 and pc["letter"]["refused"] == 1 and
       pc["letter"]["not looked up"] == 1 and pc["letter"]["unknown"] == 21, "prefix counts: %s" % pc)
    good = [V("1234567A0"), V("2B4C6D8E0"), V("G7654321A"), V("K11111110"), V("A12345678")]
    ok(all(B.I.check_digit_ok(x) for x in good) and not any(B.I.check_digit_ok(W(x)) for x in good)
       and not B.I.check_digit_ok(good[0][:8]) and not B.I.check_digit_ok(""), "check digit of a CUSIP and of a CINS number")
    ok(B.I.refusal_word({"error": "Invalid idValue format."}) == "Invalid idValue format"
       and B.I.refusal_word({"error": "  INVALID IDVALUE   format for xyz123 Apple Inc"}) == "Invalid idValue format"
       and B.I.refusal_word({"error": "invalid idvalue format"}) == "Invalid idValue format"
       and B.I.refusal_word({"error": "Something about ACME CORP 4500012A1"}) == "other"
       and B.I.refusal_word(None) == "not an object" and B.I.refusal_word({"error": "Request refused"}) == "request refused",
       "what OpenFIGI said: a fixed phrase or 'other', nothing of the raw text")
    a_r, a_w, g_r, g_w, m_r = V("300001A10"), W("300002A10"), V("G00003A10"), W("G00004A10"), V("500005A10")
    c4 = B.I.Cache(os.path.join(SCR, "s_%d.jsonl" % next(_NB)), B.I.figi_final)
    c4.add([{"k": a_w, "d": "2025-01-01", "err": True, "w": "Invalid idValue format"},
            {"k": a_r, "d": "2025-01-01", "ref": True, "t": "", "ty": "", "cik": None},
            {"k": a_r, "d": "2025-01-02", "ref": True, "t": "", "ty": "", "cik": None, "w": "raw text ACME 12345"},
            {"k": g_w, "d": "2025-01-01", "t": "X", "ty": "ETP", "nm": "", "cik": None},
            {"k": m_r, "d": "2025-01-01", "t": "M", "ty": "Common Stock", "nm": "", "cik": "7"}])
    cc = B.I.check_counts([a_w, a_r, g_w, m_r, g_r, "SHORT1", "AB-123456"], c4, {m_r: ("7", "IT")}, "2025-01-03")
    ok(cc == {"digit": {"form": 0, "wrong": 1, "wrong stock": 0, "wrong known": 0, "wrong refused": 1,
                        "right refused": 1, "not cins": 0},
              "letter": {"form": 2, "wrong": 1, "wrong stock": 0, "wrong known": 1, "wrong refused": 0,
                         "right refused": 0, "not cins": 0}},
       "check digit counts (not 9 letters or digits apart): %s" % cc)
    ok(B.I.refusal_words([a_w, a_r, m_r], c4) == [("Invalid idValue format", 1), ("other", 1)],
       "what OpenFIGI said at the latest refusal: fixed phrases only")
    lc = B.I.letter_counts([g_r, V("G00006A10"), V("H00007A10"), g_w, m_r], c4, {g_r: ("7", "IT")}, "2025-01-03")
    ok(lc == {"G": [2, 1, 0, 0, 1], "H": [1, 0, 0, 0, 1]} and B.I.tally("abca") == {"a": 2, "b": 1, "c": 1},
       "letter-first identifiers by first letter: %s" % lc)
    c3 = B.I.Cache(os.path.join(SCR, "s_%d.jsonl" % next(_NB)), B.I.figi_final)
    c3.add([{"k": q11, "d": "2025-01-01", "t": "X", "ty": "ETP", "nm": "", "cik": None, "it": "ID_CINS"}])
    ok(B.I.prefix_counts([q11], c3, {}, "2025-01-02")["letter"]["not a stock"] == 1, "known but not a stock")


def ic_check(B):
    """spec 12.7: a wrong check digit is never sent, unknown for good at the first run, never keeps a run incomplete"""
    sent = []
    good = [V("700031A10"), V("R00032A10")]
    wrong = [W("700033A10"), W("R00034A10"), W("700035A10")]
    c = B.I.Cache(os.path.join(SCR, "k_%d.jsonl" % next(_NB)), B.I.figi_final)
    left = B.I.resolve_figi(good + wrong, c, poisoned_post(sent, poison=()), {}, "2025-01-01", time.time() + 60,
                            batch=(100, 0.0))
    got = {v for req in sent for v, _ in req}
    ok(got == set(good) and left == 0, "only identifiers with a right check digit are sent: %s" % sorted(got))
    ok(all(not c.due(x, "2025-01-01") and c.refusals(x) == 0 and c.get(x).get("final") for x in wrong),
       "a wrong check digit: unknown for good at once, no refusal")
    cc = B.I.check_counts(good + wrong, c, {}, "2025-01-01")
    ok(cc["digit"]["wrong"] == 2 and cc["letter"]["wrong"] == 1 and cc["digit"]["right refused"] == 0,
       "check-digit counts: %s" % cc)
    ioz = [V(x + "00031A10") for x in "IOZ"]
    sent_ioz = []
    cz = B.I.Cache(os.path.join(SCR, "s_%d.jsonl" % next(_NB)), B.I.figi_final)
    lz = B.I.resolve_figi(ioz + [V("Y00031A10")], cz, lambda body: (sent_ioz.extend(j["idValue"] for j in body),
                          [{"warning": "No identifier found."} for _ in body])[1], {}, "2025-01-01", time.time() + 60)
    ok(not any(B.I.is_identifier(x) for x in ioz) and B.I.is_identifier(V("Y00031A10"))
       and sent_ioz == [V("Y00031A10")] and lz == 0 and all(B.I.figi_final(cz.get(x)) for x in ioz)
       and B.I.check_counts(ioz, cz, {}, "2025-01-02")["letter"]["not cins"] == 3,
       "a first letter I, O or Z is no CINS number: never sent, unknown for good (12.10)")
    ok(B.I.is_identifier(V("700031A10")) and not B.I.is_identifier(W("700031A10"))
       and not B.I.is_identifier("70003-A10"), "is_identifier")
    ok(all(B.I.is_identifier(V(x + "1234567X")) for x in "ABGKXY") and
       not any(B.I.is_identifier(V(x + "1234567X")) for x in "IOZ"), "first letters: I, O, Z are no CINS letter; A, X are")


def ic_guard(B):
    """spec 13.2: refusals are recorded only for a run with no stop, at most 25 refused (all passes together) and the
    control answered after the last refusal; a refusal is never final"""
    def poster(refuse, control=True, every_bad=False):
        def post(body):
            if every_bad:
                return "bad"
            out = []
            for j in body:
                v = j["idValue"]
                if v in CONTROL_OK:
                    out.append(CONTROL_OK[v] if control else {"error": "Invalid idValue format"})
                else:
                    out.append({"error": "Invalid idValue format"} if v in refuse else {"warning": "No identifier found."})
            return out
        return post

    def ids_(n, tag):
        return [V("7%05d%s10" % (k, tag)) for k in range(n)]
    c = B.I.Cache(os.path.join(SCR, "g_%d.jsonl" % next(_NB)), B.I.figi_final)
    r25 = ids_(25, "G")
    st = {}
    B.I.resolve_figi(r25 + ids_(10, "H"), c, poster(set(r25)), {}, "2025-01-01", time.time() + 60, batch=(7, 0.0), stop=st)
    ok(st.get("refused") == 25 and not st.get("why") and all(c.refusals(x) == 1 and not c.due(x, "2025-01-01")
                                                            and not c.get(x).get("final") for x in r25),
       "25 refused in a run: recorded, unknown at this scan, never final (%s)" % st)
    c = B.I.Cache(os.path.join(SCR, "g_%d.jsonl" % next(_NB)), B.I.figi_final)
    r26 = ids_(30, "G")
    for day in ("2025-01-01", "2025-01-02", "2025-01-03"):
        st = {}
        B.I.resolve_figi(r26 + ids_(10, "H"), c, poster(set(r26)), {}, day, time.time() + 60, batch=(7, 0.0), stop=st)
        ok(st.get("why") == "refused" and st.get("refused") == 26 and not [x for x in r26 if c.refusals(x)],
           "26 refused: the look-ups stop with 'refused', none recorded (%s, %s)" % (day, st))
    ok(all(c.due(x, "2025-01-03") for x in r26), "three such days never make anything unknown")
    # the control refused: nothing recorded
    c = B.I.Cache(os.path.join(SCR, "g_%d.jsonl" % next(_NB)), B.I.figi_final)
    r3 = ids_(3, "G")
    st = {}
    B.I.resolve_figi(r3, c, poster(set(r3), control=False), {}, "2025-01-01", time.time() + 60, batch=(7, 0.0), stop=st)
    ok(st.get("why") == "refused" and not [x for x in r3 if c.refusals(x)] and all(c.due(x, "2025-01-01") for x in r3),
       "control refused: nothing recorded, the identifiers stay due")
    c = B.I.Cache(os.path.join(SCR, "g_%d.jsonl" % next(_NB)), B.I.figi_final)

    def post_warn(body):
        return [{"warning": "No identifier found."} if j["idValue"] in CONTROL_OK else {"error": "Invalid idValue format"}
                for j in body]
    st = {}
    B.I.resolve_figi(r3, c, post_warn, {}, "2025-01-01", time.time() + 60, batch=(7, 0.0), stop=st)
    ok(st.get("why") == "refused" and not [x for x in r3 if c.refusals(x)], "control answered without a security: nothing recorded")
    # five due, every request HTTP 400 on five days: nothing final, nothing recorded
    c = B.I.Cache(os.path.join(SCR, "g_%d.jsonl" % next(_NB)), B.I.figi_final)
    r5 = ids_(5, "K")
    for k in range(5):
        st = {}
        B.I.resolve_figi(r5, c, poster(set(), every_bad=True), {}, "2025-01-0%d" % (k + 1), time.time() + 60,
                         batch=(7, 0.0), stop=st)
    ok(not [x for x in r5 if c.refusals(x) or (c.get(x) or {}).get("final")] and all(c.due(x, "2025-01-05") for x in r5)
       and st.get("refused") == 5, "every request refused on five days: nothing recorded, nothing final")
    # a budget end or another stop in the run: nothing recorded
    c = B.I.Cache(os.path.join(SCR, "g_%d.jsonl" % next(_NB)), B.I.figi_final)
    calls = []

    def post_then_stop(body):
        calls.append(1)
        if len(calls) == 1 or body[0]["idValue"] in CONTROL_OK:
            return poster(set(r3))(body)
        return "rate-limit"
    st = {}
    B.I.resolve_figi(r3 + ids_(10, "H"), c, post_then_stop, {}, "2025-01-01", time.time() + 60, batch=(3, 0.0), stop=st)
    ok(st.get("why") == "rate-limit" and not [x for x in r3 if c.refusals(x)], "a stop after refusals: none recorded")
    # 26 in two passes of 13 (one run): nothing recorded; 12 + 13 = 25 in two passes: recorded once at the end
    for n1, n2, rec in ((13, 13, False), (12, 13, True)):
        c = B.I.Cache(os.path.join(SCR, "g_%d.jsonl" % next(_NB)), B.I.figi_final)
        p1, p2 = ids_(n1, "M"), ids_(n2, "N")
        sent = []
        post = poster(set(p1 + p2))

        def rec_post(body, post=post):
            sent.append(body)
            return post(body)
        run = B.I.LookupRun()
        B.I.resolve_figi(p1, c, rec_post, {}, "2025-01-01", time.time() + 60, batch=(5, 0.0), run=run)
        ok(not [x for x in p1 if c.refusals(x)], "nothing recorded before the end of the run")
        B.I.resolve_figi(p1 + p2, c, rec_post, {}, "2025-01-01", time.time() + 60, batch=(5, 0.0), run=run)
        fin = B.I.finish_run(run, c, rec_post, "2025-01-01")
        recorded = [x for x in p1 + p2 if c.refusals(x)]
        ok(len(recorded) == (n1 + n2 if rec else 0) and fin["refused"] == n1 + n2
           and (fin["why"] is None) == rec and fin["recorded"] == (n1 + n2 if rec else 0),
           "two passes, %d + %d refused: %s (%s)" % (n1, n2, "recorded" if rec else "none recorded", fin))
        ok(sum(1 for b in sent for j in b if j["idValue"] in p1) == n1, "pass 2 does not send pass 1's refusals again")


def ic_it(B):
    """spec 12.9: a letter-first identifier's old entry not asked as ID_CINS is no answer; a digit-first one is"""
    c = B.I.Cache(os.path.join(SCR, "t_%d.jsonl" % next(_NB)), B.I.figi_final)
    lf, df = V("R00041A10"), V("700042A10")
    c.add([{"k": lf, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None},
           {"k": df, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None}])
    ok(c.due(lf, "2025-01-02") and not c.due(df, "2025-01-02"), "old letter-first entry without the type is due")
    sent = []
    B.I.resolve_figi([lf, df], c, poisoned_post(sent, poison=()), {}, "2025-01-02", time.time() + 60, batch=(100, 0.0))
    ok([(v, t) for req in sent for v, t in req] == [(lf, "ID_CINS")], "asked again as ID_CINS, the digit-first one not")
    ok(c.get(lf).get("it") == "ID_CINS" and not c.due(lf, "2025-01-03"), "the new entry records its type and counts")
    pc = B.I.prefix_counts([lf, V("R00043A10")], c, {}, "2025-01-03")
    ok(pc["letter"]["unknown"] == 1 and pc["letter"]["not looked up"] == 1, "status counts use the same rule: %s" % pc)
    c2 = B.I.Cache(os.path.join(SCR, "t_%d.jsonl" % next(_NB)), B.I.figi_final)
    c2.add([{"k": lf, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "it": "ID_CUSIP"}])
    ok(c2.due(lf, "2025-01-02"), "asked as ID_CUSIP: still due")


def ic_post_reasons(B):
    """openfigi_post: answered / refused request (BAD) / stop reasons, on a fake HTTP layer"""
    import requests

    class Resp:
        def __init__(self, code, body=None):
            self.status_code, self._b, self.headers = code, body, {}

        def json(self):
            return self._b
    real, real_sleep = requests.post, B.I.time.sleep
    try:
        B.I.time.sleep = lambda s: None
        for codes, want in (([200], [{"data": []}]), ([400], "bad"), ([413], "bad"), ([401], "key"), ([403], "key"),
                            ([429] * 6, "rate-limit"), ([503] * 6, "server"), ([418], "other"),
                            ([429, 200], [{"data": []}]), (["net"] * 6, "network")):
            seq = list(codes)

            def fake(*a, **k):
                c = seq.pop(0)
                if c == "net":
                    raise requests.ConnectionError("x")
                return Resp(c, [{"data": []}])
            requests.post = fake
            got = B.I.openfigi_post([{"idType": "ID_CUSIP", "idValue": "400000A10"}])
            ok(got == want, "openfigi_post %s -> %s (got %s)" % (codes, want, got))
    finally:
        requests.post, B.I.time.sleep = real, real_sleep


# ------------------------------------------------------------------------------------------------- 4. e2e data
from triage.owners import LIST_13F  # noqa: E402
from qs.sec import TICKERS_URL, SUBMISSIONS_URL  # noqa: E402
SPECS[:] = []
_ACC[0] = 5000
DS_END = "2025-08-31"
for j in range(11):
    mgr = "93%05d" % (j + 1)
    MGR_NAMES[mgr] = "ALPHA%02d PARTNERS" % j
    shape = (lambda q: mix(it=6, hc=2, en=2)) if j < 3 else (lambda q, j=j: mix(it=3, hc=4, en=3, off=j))
    history(F, mgr, QS[:-1], shape)
    fil(F, mgr, Q, dict(shape(Q), it_new=5e6, twoclass=3e6) if j < 3 else dict(shape(Q), hc_new=5e6))
for mgr, nm in (("9400001", "BETA ONE LLC"), ("9400002", "BETA TWO LLC"), ("9400003", "BETA THREE LLC"),
                ("9400004", "BETA FOUR LLC")):
    MGR_NAMES[mgr] = nm
history(F, "9400001", QS[4:10], lambda q: mix())                  # exactly CAND_MIN passes in the data sets
fil(F, "9400001", Q, mix())
history(F, "9400002", QS[5:10], lambda q: mix())                  # one under the bound
fil(F, "9400002", Q, mix())
history(F, "9400003", QS[:-1], lambda q: mix())                   # q from EDGAR is a notice
fil(F, "9400003", Q, dict(mix(), newOpt=5e6), rtype="13F NOTICE")
history(F, "9400004", QS[:-2], lambda q: mix())                   # q-1 filed the first day after the data sets
fil(F, "9400004", QS[-2], mix(), filed="2025-09-01")
fil(F, "9400004", Q, dict(mix(), lateN=5e6))
MGR_NAMES["9400005"] = "BETA FIVE LLC"
history(F, "9400005", QS[:-1], lambda q: mix())                   # q from EDGAR has no information table
fil(F, "9400005", Q, dict(mix(), n099=5e6))
NOTAB = dict(SPECS[-1])
DS_SPECS = [s for s in SPECS if s["filed"] <= DS_END]
ED_SPECS = [s for s in SPECS if s["filed"] > DS_END]
BOTH = DS_SPECS[0]                                                # listed in the form index too (wrongly dated)
ZIPNAME = "01jul2017-31aug2025_form13f.zip"
ZBASE = "https://www.sec.gov/files/structureddata/data/form-13f-data-sets/"
ZPATH = make_zip(DS_SPECS, os.path.join(SCR, ZIPNAME))


def listing(*names):
    return "".join('<a href="/files/structureddata/data/form-13f-data-sets/%s">x</a>' % n for n in names).encode()


PAGES = {LIST_13F[0]: listing(ZIPNAME), ZBASE + ZIPNAME: lambda: open(ZPATH, "rb").read()}
TICK_ROWS, FIGI = [], {}
for key, c in CO.items():
    t = "TK%s" % c["cik"][-4:]
    TICK_ROWS.append([int(c["cik"]), c["name"].title(), t, "Nasdaq"])
    for cu in c["cus"]:
        FIGI[cu] = {"data": [{"ticker": t, "securityType": INFO[cu]["ty"], "marketSector": "Equity",
                              "name": c["name"]}]}
    PAGES[SUBMISSIONS_URL.format(cik=int(c["cik"]))] = json.dumps(
        {"sic": INFO[c["cus"][0]]["sic"] or "", "filings": {"recent": {"form": ["10-Q", "10-K" if INFO[c["cus"][0]]
                                                                                 ["k10"] else "8-K"]}}}).encode()
PAGES[TICKERS_URL] = json.dumps({"fields": ["cik", "name", "ticker", "exchange"], "data": TICK_ROWS}).encode()
IDX = ["Form Type   Company Name   CIK   Date Filed   File Name", "-" * 60]
for s in ED_SPECS + [dict(BOTH, filed="2025-11-14")]:
    IDX.append("%-10s  %s  %s  %s  edgar/data/%s/%s.txt" % (s["form"], MGR_NAMES.get(s["mgr"], "X"), s["mgr"],
                                                           s["filed"], s["mgr"], s["accn"]))
for s in ED_SPECS:
    PAGES.update(edgar_pages(s))
PAGES.update(edgar_pages(NOTAB, names=("primary_doc.xml",)))
MGR_NAMES["9400006"] = "BETA SIX LLC"
POISON_SPEC = {"accn": "0009990000-25-777777", "mgr": "9400006", "q": "2025-06-30", "filed": "2025-08-14",
               "form": "13F-HR", "rtype": "13F HOLDINGS REPORT",
               "rows": rows_of(mix(), "2025-08-14") + [(V("PZZZZZ101"), "POISONED THING", 1e6, "SH", ""),
                                                       (W("400777A10"), "NOT AN IDENTIFIER", 1e6, "SH", "")]}
ZPATH_P = make_zip(DS_SPECS + [POISON_SPEC], os.path.join(SCR, "p_" + ZIPNAME))
REF_DS = [V("5%05dR10" % k) for k in range(13)]                  # refused in the data-set pass
REF_ED = [V("6%05dR10" % k) for k in range(13)]                  # refused in the EDGAR pass
MGR_NAMES["9400007"] = "BETA SEVEN LLC"
REF_SPEC = {"accn": "0009990000-25-777778", "mgr": "9400007", "q": "2025-06-30", "filed": "2025-08-14",
            "form": "13F-HR", "rtype": "13F HOLDINGS REPORT",
            "rows": rows_of(mix(), "2025-08-14") + [(x, "SOME ISSUER", 1e6, "SH", "") for x in REF_DS]}
ZPATH_R = make_zip(DS_SPECS + [REF_SPEC], os.path.join(SCR, "r_" + ZIPNAME))

PAGES[S.FULL_INDEX.format(y=2025, q=3)] = "\n".join(IDX[:2] + [x for x in IDX[2:] if "2025-09-0" in x]).encode()
PAGES[S.FULL_INDEX.format(y=2025, q=4)] = "\n".join(IDX).encode()
PANEL = {}
for key, c in CO.items():
    PANEL[c["cik"]] = {"mc": 5e9, "px": 50.0, "adv": 5e7, "sic": INFO[c["cus"][0]]["sic"], "tk": "X", "nm": c["name"],
                       "sym": "X"}
STRAY = F.Filing.make("0009990000-25-999999", "9300004", Q, "2025-08-31", rows=rows_of(dict(mix(off=3, it=3, hc=4,
                                                                                               en=3), earlyN=5e6),
                                                                                      "2025-08-31"))
POSTS = []


_SENT = []


def post_ok(body):
    POSTS.append(len(body))
    return poisoned_post(_SENT, poison=())(body)


def post_refuse(body):
    return None


def set_root(R, d):
    R.ROOT = d
    R.STORE, R.EDGAR, R.IDS = os.path.join(d, "store"), os.path.join(d, "edgar"), os.path.join(d, "ids")
    R.OUT, R.WORK = os.path.join(d, "out"), os.path.join(d, "_work")


def run_feed(B, pages, post=post_ok, budget=5, scan=SCAN, today="2025-12-02"):
    net = FakeNet(pages)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        st = B.R.feed(scan, net=net, post=post, budget_min=budget, today=today, panel_loader=lambda sc: PANEL,
                      batch=(100, 0.0), sleep=lambda s: None)
    return st, buf.getvalue(), net


SECRETS = set()
for c in CO.values():
    SECRETS.update([c["cik"], c["name"], c["name"].title()] + c["cus"])
SECRETS.update(MGR_NAMES.values())
SECRETS.update(MGR_NAMES)


def clean_text(t):
    return not [x for x in SECRETS if x in t]


def e2e_main(B):
    R = B.R
    set_root(R, os.path.join(SCR, "e2e_%d" % next(_NB)))
    st0, log0, _ = run_feed(B, PAGES, budget=0)
    ok(not st0["complete"] and any("data sets not read" in x for x in st0["info"]["missing"]), "zero budget: incomplete")
    ok(not os.path.exists(os.path.join(R.OUT, "signals_%s.json.gz" % SCAN)), "incomplete: no signal written")
    ok("MISSING" in R.status_text(st0) and clean_text(R.status_text(st0)) and clean_text(log0), "incomplete status")
    ok("not readable" not in R.status_text(st0), "no not-readable line when the EDGAR step did not run")
    stray = {"subs": [[STRAY.accn, STRAY.cik, Q, STRAY.filed, "13F-HR", "", STRAY.ncusip, STRAY.total, True]],
             "rows": {STRAY.accn: [[c, n, v] for c, n, v in zip(STRAY.cusips, STRAY.names, STRAY.values)]}}
    B.S.write_gz(os.path.join(R.EDGAR, STRAY.accn + ".json.gz"), stray)
    B.S.write_gz(os.path.join(R.EDGAR, "0009990000-25-555555.json.gz"), dict(B.S.UNREADABLE, filed="2025-06-02"))
    st1, log1, net = run_feed(B, PAGES)
    ok(st1["complete"], "resumed run completes: %s" % st1["info"].get("missing"))
    ok(st1["info"]["edgar_candidates"] == 15, "EDGAR candidates (at least 6 passes): %s" % st1["info"]["edgar_candidates"])
    ed = {s["mgr"]: s for s in ED_SPECS if s["q"] == Q}
    ok([u for u in net.calls if folder(ed["9400001"]) in u], "a manager with exactly 6 passes is read from EDGAR")
    ok(not [u for u in net.calls if folder(ed["9400002"]) in u], "a manager with 5 passes is not")
    ok(not [u for u in net.calls if folder(BOTH) in u], "a filing in both sources is read from the data set")
    ok(st1["info"]["filings_edgar"] == 15 and st1["info"]["edgar_unreadable"] == 1
       and st1["info"]["edgar_unreadable_all"] == 2, "EDGAR filings used: %s" % st1["info"]["filings_edgar"])
    sig = B.S.read_gz(os.path.join(R.OUT, "signals_%s.json.gz" % SCAN))["signals"]
    ok(sig[cik("it_new")]["P1"] == [1, 3, 3] and sig[cik("hc_new")]["P0"] == [1, 8, 8] and "P1" not in sig[cik("hc_new")],
       "signals of the end-to-end run")
    ok(cik("lateN") in sig, "q-1 filed the first day after the data sets: used")
    ok(cik("newOpt") not in sig, "a notice read from EDGAR is not used")
    ok(cik("earlyN") not in sig, "an EDGAR file dated on or before the data sets' end is not used")
    man = json.load(open(os.path.join(R.OUT, "manifest_%s.json" % SCAN)))
    ok(man["feed_sha256"] == R.sha256(SRC) and man["version"] == F.VERSION, "manifest carries the sha256 of feed.py")
    txt = R.status_text(st1)
    ok(clean_text(txt) and clean_text(log1), "status and log hold no company, manager, CIK or CUSIP")
    ok("Health care under 10" in txt and "Information technology under 10" in txt, "sectors under 10")
    ok("| 2025-09-30 | 13 | 13 |" in txt and "- P2: cannot be computed" in txt, "status table and P2 line")
    ok("P1: panel 2, desk 2" in txt and "P0: panel 4, desk 3" in txt, "desk = ZLA companies inside the panel")
    ok("CUSIPs by OpenFIGI security type: Common Stock" in txt, "OpenFIGI type counts in the status")
    ok("left out as not readable: 1 of this scan's EDGAR days, 2 stored in all" in txt, "not readable by scan (N13)")
    ok(cik("n099") not in sig, "a filing without a table is left out")
    ok(len([x for x in txt.splitlines() if "wrong check digit:" in x]) == 2, "check digit counts in the status")
    ok("## Reading aid (aggregates only; not part of the rules)" in txt and "hard-technology desk, " in txt
       and "pickers / specialists by home sector:" in txt and "not computed" not in txt, "the reading aid is in the status")
    for shape in ({"books": 5}, {"pickers": {"q": 1}}, {"desk": {"companies": 1}}, [1], "x"):
        try:
            bad = R.status_text(dict(st1, info=dict(st1["info"], diag=shape)))
        except Exception as ex:                          # noqa: BLE001 - a raise is the failure this case looks for
            bad = "raised %s" % type(ex).__name__
        ok("reading aid: not printed (" in bad and "- P1: panel" in bad and "| quarter-end |" in bad,
           "an aid record of another shape never hides the status: %r" % (shape,))
    pre = [x for x in txt.splitlines() if x.startswith("identifiers starting with a")]
    ok(len(pre) == 2 and all("not looked up 0" in x and "refused so far 0" in x for x in pre)
       and "look-ups stopped" not in txt, "identifier counts by first character: %s" % pre)
    n = len(POSTS)
    st2, _, _ = run_feed(B, PAGES)
    ok(st2["complete"] and len(POSTS) == n and st2["counts"] == st1["counts"], "cached lookups are not repeated")


def e2e_missing(B):
    def stop(pages, want, **kw):
        set_root(B.R, os.path.join(SCR, "miss_%d" % next(_NB)))
        st, log, _ = run_feed(B, pages, **kw)
        ok(not st["complete"] and any(want in x for x in st["info"]["missing"]) and clean_text(log)
           and not os.path.exists(os.path.join(B.R.OUT, "signals_%s.json.gz" % kw.get("scan", SCAN))),
           "stop '%s': %s" % (want, st["info"].get("missing")))
    p = dict(PAGES)
    del p[SUBMISSIONS_URL.format(cik=int(cik("it1")))]
    stop(p, "company profiles still to read: ")
    p = dict(PAGES)
    del p[folder(ED_SPECS[-1]) + "index.json"]
    stop(p, "EDGAR filings still to read")
    fl = B.S.read_gz(os.path.join(B.R.EDGAR, "_fails.json.gz")) or {}
    ok(fl.get(ED_SPECS[-1]["accn"], [0, 0, 0])[2] == "2025-12-02", "EDGAR failures carry the run's day: %s" % fl)
    p = dict(PAGES)
    a, b = "01jul2017-31dec2024_form13f.zip", "01feb2025-31aug2025_form13f.zip"
    p[LIST_13F[0]] = listing(a, b)
    p[ZBASE + a] = p[ZBASE + b] = PAGES[ZBASE + ZIPNAME]
    stop(p, "break between data set windows")
    p = dict(PAGES)
    p[LIST_13F[0]] = listing("01jan2024-31aug2025_form13f.zip")
    p[ZBASE + "01jan2024-31aug2025_form13f.zip"] = PAGES[ZBASE + ZIPNAME]
    stop(p, "reach back")
    stop(PAGES, "more than 200", scan="2026-03-31", today="2026-04-02")
    p = dict(PAGES)
    del p[S.FULL_INDEX.format(y=2025, q=4)]
    stop(p, "form index not reachable")
    stop(PAGES, "CUSIPs still to look up", post=post_refuse)
    ok("look-ups stopped: network" in B.R.status_text(B.S.read_gz(os.path.join(B.R.OUT, "status.json.gz"))),
       "the status says why the look-ups stopped")


def e2e_poison(B):
    """one poisoned identifier in the data sets: everything else is looked up; the control is answered, so the
    refusal is recorded and the run is complete at once (spec 13.2); a wrong check digit is never sent"""
    set_root(B.R, os.path.join(SCR, "poison_%d" % next(_NB)))
    sent = []
    post = poisoned_post(sent)
    pages = dict(PAGES)
    pages[ZBASE + ZIPNAME] = lambda: open(ZPATH_P, "rb").read()
    st1, log1, _ = run_feed(B, pages, post=post, today="2025-12-02")
    ok(st1["complete"], "complete at the first run: %s" % st1["info"].get("missing"))
    fc = B.I.Cache(os.path.join(B.R.IDS, "figi.jsonl"), B.I.figi_final)
    pz = V("PZZZZZ101")
    ok(fc.refusals(pz) == 1 and not fc.due(pz, "2025-12-02") and fc.due(pz, "2026-01-01")
       and not (fc.get(pz) or {}).get("final"), "the refusal is recorded: unknown at this scan, asked after 30 days")
    ok(all(e.get("d") == "2025-12-02" for e in fc.d.values()), "entries carry the day of the run, not the scan date")
    ok(not [1 for req in sent for v, t in req if v == W("400777A10")] and not fc.due(W("400777A10"), "2025-12-02")
       and fc.refusals(W("400777A10")) == 0, "a wrong check digit is never sent and unknown for good at once")
    ok(all(t == ("ID_CINS" if v[0].isalpha() else "ID_CUSIP") for req in sent for v, t in req), "identifier types sent")
    txt = B.R.status_text(st1)
    ok("refused so far 1" in txt and clean_text(txt) and pz not in txt and pz not in log1,
       "the refusal is counted in the status, the identifier is not printed")
    ok("identifiers refused by OpenFIGI in this run: 1, recorded" in txt, "the status says the refusal was recorded")


def e2e_twopass(B):
    """M1: 13 refused in the data-set pass and 13 in the EDGAR pass = 26 in one run: nothing recorded, incomplete"""
    set_root(B.R, os.path.join(SCR, "twopass_%d" % next(_NB)))
    refuse = set(REF_DS + REF_ED)
    sent = []

    def post(body):
        sent.append([j["idValue"] for j in body])
        return [{"error": "Invalid idValue format"} if j["idValue"] in refuse else
                (CONTROL_OK.get(j["idValue"]) or FIGI.get(j["idValue"]) or {"warning": "No identifier found."})
                for j in body]
    pages = dict(PAGES)
    pages[ZBASE + ZIPNAME] = lambda: open(ZPATH_R, "rb").read()
    spec = dict([x for x in ED_SPECS if x["mgr"] == "9300001" and x["q"] == Q][0])
    spec["rows"] = list(spec["rows"]) + [(x, "OTHER ISSUER", 1e6, "SH", "") for x in REF_ED]
    pages.update(edgar_pages(spec))
    st, log, _ = run_feed(B, pages, post=post)
    fc = B.I.Cache(os.path.join(B.R.IDS, "figi.jsonl"), B.I.figi_final)
    ok(not st["complete"] and not [x for x in refuse if fc.refusals(x)] and st["info"]["refused_run"] == 26,
       "26 refused in two passes: nothing recorded (%s)" % st["info"].get("missing"))
    ok(any("refusals not recorded (refused): 26" in m for m in st["info"]["missing"]), "the run says why")
    txt = B.R.status_text(st)
    ok("identifiers refused by OpenFIGI in this run: 26, look-ups stopped (refused), none recorded" in txt
       and not [x for x in refuse if x in txt or x in log], "status: what happened, no identifier printed")
    ok(sum(1 for b in sent for v in b if v in REF_DS) == 13, "pass 2 does not send pass 1's refusals again")


def r_misc(B):
    e = B.R.error_line(ValueError("could not convert string to float: 'apple hospitality reit' 19617"))
    ok(e.startswith("ERROR ValueError in step ") and "apple" not in e and "19617" not in e, "error: class and step only")
    ok(B.R.check_scan("2025-11-30", "2025-12-02") is None and B.R.check_scan("2025-11-15", "2025-12-02")
       and B.R.check_scan("2025-12-31", "2025-12-02") and B.R.check_scan("2025-02-30", "2026-01-01")
       and B.R.check_scan("2024-02-29", "2025-01-01") is None, "scan: a month-end not after today")
    ok(B.R.check_budget("90") == 90.0 and B.R.check_budget("nan") == 240.0 and B.R.check_budget("abc") == 240.0
       and B.R.check_budget("-5") == 240.0 and B.R.check_budget("inf") == 240.0 and B.R.check_budget("1000") == 280.0
       and B.R.check_budget(None) == 240.0, "the budget input is checked")
    ok(B.R.last_month_end("2025-12-02") == "2025-11-30" and B.R.last_month_end("2026-03-01") == "2026-02-28",
       "default scan = last month-end")


# ------------------------------------------------------------------------------------------------- 3b. feed-1.3.1
def sc_131a_faults(B):
    """spec 13.11 (a) as replaced by 13.13 (b): every stored record without a table counts, with or without a reason
    word; more than 25 such filings AND more than 2% of those listed = incomplete; both bounds exclusive"""
    U = B.S.UNREADABLE
    kinds = ["index unreachable", "cover page unreachable", "table unreachable", "index not readable",
             "cover page not readable", "table not readable", "no cover page", "read error", "some new word"]
    ok(all(B.S.fault_record(dict(U, why=w)) for w in kinds) and B.S.fault_record(dict(U))
       and B.S.fault_record(dict(U, why="")), "13.13b every stored record without a table counts, any reason or none")
    ok(not B.S.fault_record({"why": "index unreachable"}) and not B.S.fault_record(None)
       and not B.S.fault_record({"subs": [["a"]], "rows": {}}), "13.13b a readable record or nothing: not counted")
    ok(not B.S.fault_over(25, 0) and B.S.fault_over(26, 0) and B.S.fault_over(26, 1000) and not B.S.fault_over(26, 1300)
       and B.S.fault_over(27, 1300) and not B.S.fault_over(30, 1500) and B.S.fault_over(31, 1500),
       "13.11a limit: more than 25 and more than 2% of those listed")


def sc_131b_prune(B):
    """spec 13.11 (b): the record of failed reads is pruned only of filings that a data set now holds"""
    s = dict(SPEC_ONE, accn="0009990000-25-000950")
    d = os.path.join(SCR, "pr131_%d" % next(_NB))
    pages = dict(edgar_pages(s))
    pages[S.FULL_INDEX.format(y=2025, q=4)] = ("13F-HR  X  %s  2025-11-14  edgar/data/%s/%s.txt" % (
        s["mgr"], s["mgr"], s["accn"])).encode()
    gone, held = "0009990000-25-000951", "0009990000-25-000952"
    B.S.write_gz(os.path.join(d, "_fails.json.gz"), {gone: ["index unreachable", 2, "2025-11-30"],
                                                     held: ["read error", 1, "2025-11-30"]})
    r = B.S.update_edgar(FakeNet(pages), "2025-10-01", "2025-11-30", {s["mgr"]}, {held}, d, time.time() + 60,
                         lambda *a: 0, "2025-12-01")
    fl = B.S.read_gz(os.path.join(d, "_fails.json.gz")) or {}
    ok(r == (1, 1, 0), "13.11b the listed filing is read: %s" % (r,))
    ok(fl.get(gone) == ["index unreachable", 2, "2025-11-30"], "13.11b a filing no longer listed keeps its record: %s" % fl)
    ok(held not in fl, "13.11b a filing a data set holds is pruned from the record: %s" % fl)


def ic_131c_control(B):
    """spec 13.11 (c), the control rule of 13.2 (c): both control identifiers must be answered with a security, and an
    answer of another shape is refused; then nothing is recorded"""
    r2 = [V("7%05dC10" % k) for k in range(2)]

    def run_with(control_answer):
        c = B.I.Cache(os.path.join(SCR, "cc_%d.jsonl" % next(_NB)), B.I.figi_final)

        def post(body):
            if body and body[0]["idValue"] in CONTROL_OK:
                return control_answer(body)
            return [{"error": "Invalid idValue format"} for _ in body]
        st = {}
        try:
            B.I.resolve_figi(r2, c, post, {}, "2025-01-01", time.time() + 60, batch=(7, 0.0), stop=st)
        except Exception as ex:                          # noqa: BLE001 - a crash is the failure this case looks for
            ok(False, "S6 a control answer of another shape crashed the run: %s" % type(ex).__name__)
        return c, st
    c, st = run_with(lambda body: [CONTROL_OK[j["idValue"]] for j in body])
    ok(not st.get("why") and all(c.refusals(x) == 1 for x in r2), "13.11c both controls answered: recorded")
    for which in ("037833100", "G1151C101"):
        c, st = run_with(lambda body, w=which: [CONTROL_OK[j["idValue"]] if j["idValue"] != w
                                                else {"warning": "No identifier found."} for j in body])
        ok(st.get("why") == "refused" and not [x for x in r2 if c.refusals(x)] and all(c.due(x, "2025-01-01") for x in r2),
           "13.11c one control not answered (%s): nothing recorded, the identifiers stay due" % which[0])
        c, st = run_with(lambda body, w=which: [CONTROL_OK[j["idValue"]] if j["idValue"] != w
                                                else {"error": "Invalid idValue format"} for j in body])
        ok(st.get("why") == "refused" and not [x for x in r2 if c.refusals(x)],
           "13.11c one control refused (%s): nothing recorded" % which[0])
    shapes = [("one answer for two", lambda body: [CONTROL_OK[body[0]["idValue"]]]),
              ("three answers for two", lambda body: [CONTROL_OK[j["idValue"]] for j in body] + [CONTROL_OK["037833100"]]),
              ("an object, not a list", lambda body: {"data": CONTROL_OK["037833100"]["data"]}),
              ("a list of lists", lambda body: [[CONTROL_OK[j["idValue"]]] for j in body]),
              ("a text", lambda body: "ok"),
              ("nothing", lambda body: None),
              ("an empty list", lambda body: []),
              ("data without a ticker (C1)", lambda body: [{"data": [{"marketSector": "Equity", "securityType":
                                                                      "Common Stock"}]} for _ in body]),
              ("data a text (S6)", lambda body: [{"data": "text"} for _ in body]),
              ("data a list of texts (S6)", lambda body: [{"data": ["a", "b"]} for _ in body]),
              ("data a list of nothing (S6)", lambda body: [{"data": [None]} for _ in body]),
              ("data an object (S6)", lambda body: [{"data": {"ticker": "X"}} for _ in body]),
              ("a ticker that is a number (S6)", lambda body: [{"data": [{"ticker": 5}]} for _ in body])]
    for what, bad in (("data a text", {"data": "text"}), ("data a list of texts", {"data": ["a"]}),
                      ("data an object", {"data": {"ticker": "X"}}), ("a ticker that is a number", {"data": [{"ticker": 5}]})):
        c = B.I.Cache(os.path.join(SCR, "cs_%d.jsonl" % next(_NB)), B.I.figi_final)
        st = {}
        try:
            B.I.resolve_figi(r2, c, lambda body, bad=bad: [CONTROL_OK.get(j["idValue"]) or bad for j in body],
                             {"X": ("1", "X")}, "2025-01-01", time.time() + 60, batch=(7, 0.0), stop=st)
        except Exception as ex:                          # noqa: BLE001 - a crash is the failure this case looks for
            ok(False, "S6 an answer of another shape (%s) crashed the look-ups: %s" % (what, type(ex).__name__))
        ok(not st.get("why") and all(c.refusals(x) == 1 and not c.get(x).get("final") and not c.get(x).get("cik")
                                     for x in r2) and st.get("words") == {"not an object": 2},
           "S6 an identifier answered in another shape (%s): a refusal, never a crash, never final (%s)" % (what, st))
    for what, ans in shapes:
        c, st = run_with(ans)
        ok(st.get("why") in ("refused", "network", "other") and st.get("why") and not [x for x in r2 if c.refusals(x)],
           "13.11c control answered in another shape (%s): nothing recorded (%s)" % (what, st))


def ic_131d_final(B):
    """spec 13.11 (d): a "final" line is honoured only with a match or a reason of form that the identifier really
    fails; a refusal is never final (13.1)"""
    c = B.I.Cache(os.path.join(SCR, "fd_%d.jsonl" % next(_NB)), B.I.figi_final)
    good_d, good_l, wrong, ioz = V("700061A10"), V("Q00062A10"), W("700063A10"), V("I00064A10")
    old3, nores, liar, liar2 = V("700065A10"), V("700066A10"), V("700067A10"), V("Q00068A10")
    c.add([{"k": good_d, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "err": True},
           {"k": old3, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True},
           {"k": nores, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True, "ref": True},
           {"k": liar, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True, "bad": "check digit"},
           {"k": liar2, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True, "bad": "form",
            "it": "ID_CINS"},
           {"k": wrong, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True, "bad": "check digit"},
           {"k": ioz, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True, "bad": "first letter"},
           {"k": "AB-12", "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True, "bad": "form"},
           {"k": good_l, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True,
            "bad": "something else"},
           {"k": W("700069A10"), "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True,
            "bad": "refused"},
           {"k": W("700070A10"), "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "final": True}])
    ok(c.due(old3, "2025-01-31") and not c.due(old3, "2025-01-30") and not B.I.figi_final(c.get(old3)),
       "13.11d an old 'final' line without a reason (three refusals) is not final: asked again after 30 days")
    ok(c.due(nores, "2025-01-31") and not B.I.figi_final(c.get(nores)), "13.11d a refusal marked final is not final")
    ok(c.due(liar, "2025-01-31") and not B.I.figi_final(c.get(liar)),
       "13.11d a form reason the identifier does not fail is not honoured")
    ok(not B.I.figi_final(c.get(liar2)), "13.11d a 'form' reason on a well-formed identifier is not honoured")
    ok(not B.I.figi_final(c.get(good_l)) and c.due(good_l, "2025-01-01"), "13.11d an unlisted reason is not honoured")
    ok(not B.I.figi_final(c.get(W("700069A10"))) and not B.I.figi_final(c.get(W("700070A10"))),
       "13.11d on a malformed identifier too, a 'final' line needs a listed reason of form")
    ok(all(B.I.figi_final(c.get(x)) and not c.due(x, "2030-01-01") for x in (wrong, ioz, "AB-12")),
       "13.11d a reason of form that the identifier fails is final")
    c.add([{"k": old3, "d": "2025-02-01", "t": "AB", "ty": "Common Stock", "nm": "", "cik": "77", "ng": 1,
            "it": "ID_CUSIP"}])
    ok(c.get(old3)["cik"] == "77" and not c.due(old3, "2030-01-01"), "13.11d a later match replaces a line not honoured")
    # feed-1.3.1 entries: a company found under the name guard is final; one found before 1.3.1 is asked again at once
    c.add([{"k": good_d, "d": "2025-01-01", "t": "AB", "ty": "Common Stock", "nm": "", "cik": "77", "it": "ID_CUSIP"}])
    ok(c.due(good_d, "2025-01-01") and not B.I.figi_final(c.get(good_d)) and not B.I.matched(c.get(good_d)),
       "13.12 a company found before the name guard existed is no answer: asked again at once")
    ok(B.I.info([good_d], c.d, {}).get(good_d, {}).get("cik") is None and not B.I.stock_ciks([good_d], c.d),
       "13.12 such an entry gives no company to the rules")
    c.add([{"k": good_d, "d": "2025-01-02", "t": "AB", "ty": "Common Stock", "nm": "", "cik": "78", "it": "ID_CUSIP",
            "ng": 1}])
    ok(c.get(good_d)["cik"] == "78" and not c.due(good_d, "2030-01-01") and B.I.stock_ciks([good_d], c.d) == {"78"},
       "13.12 the new answer under the name guard replaces it and is final")
    c2 = B.I.Cache(c.path, B.I.figi_final)
    ok(c2.get(good_d)["cik"] == "78" and c2.get(old3)["cik"] == "77" and c2.due(liar, "2025-01-31")
       and not c2.due(wrong, "2030-01-01"), "13.11d the same after a reload")


def ic_131e_guard(B):
    """spec 13.12: an identifier is matched to a company only when the company's SEC name shares a word with an
    issuer name as filed or with OpenFIGI's name; otherwise unknown, asked again after 30 days, never final"""
    ok(B.I.name_guard("Acme Robotics", ["ACME ROBOTICS CORP"], "") and B.I.name_guard("Acme Robotics", ["ZED"], "ACME INC")
       and B.I.name_guard("Acme Robotics", ["ZED", "ACME RBTCS"], "QUUX") and not B.I.name_guard("Acme Robotics",
                                                                                                ["ZED FOODS"], "QUUX")
       and B.I.name_guard("Acme Robotics", ["ACME"], "QUUX FOODS"), "13.12 the guard: a shared word with either name")
    ok(B.I.name_guard("Acme Robotics", [], "") and B.I.name_guard("Inc Corp", ["ZED FOODS"], "QUUX")
       and B.I.name_guard("Acme Robotics", ["THE INC"], "") and not B.I.name_guard("Acme Robotics", [""], "ZED"),
       "13.12 a name that gives no word is left out; no word on one side = the test cannot be made")
    ok(B.I.name_guard("Acme Robotics Holdings", ["ACME ROBOTICS & CO"], "") and not B.I.name_guard(
        "Holdings Group Robotics", ["HOLDINGS GROUP FOODS"], ""), "13.12 words as the feed's name test makes them")
    tick = {"AAA": ("501", "Acme Robotics"), "BBB": ("502", "Bolt Foods"), "CCC": ("503", "Cyan Mining")}
    a, b, cc, d = V("Q00071A10"), V("700072A10"), V("700073A10"), V("700074A10")
    ans = {a: {"data": [{"ticker": "AAA", "securityType": "Common Stock", "name": "ACME ROBOTICS INC"}]},
           b: {"data": [{"ticker": "BBB", "securityType": "Common Stock", "name": "DELTA DRILLING"}]},
           cc: {"data": [{"ticker": "CCC", "securityType": "Common Stock", "name": "OTHER CO"}]},
           d: {"data": [{"ticker": "ZZZ", "securityType": "Common Stock", "name": "NONE"}]}}

    def post(body):
        return [ans.get(j["idValue"]) or CONTROL_OK.get(j["idValue"]) or {"warning": "No identifier found."} for j in body]
    issuer = {a: {"ACME ROBOTICS"}, b: {"DELTA DRILLING CORP"}, cc: {"AARDVARK OTHER", "CYAN MINING CORP"}, d: {"NONE"}}
    c = B.I.Cache(os.path.join(SCR, "ng_%d.jsonl" % next(_NB)), B.I.figi_final)
    left = B.I.resolve_figi([a, b, cc, d], c, post, tick, "2025-01-01", time.time() + 60, batch=(100, 0.0), issuer=issuer)
    ea, eb, ec, ed = (c.get(x) for x in (a, b, cc, d))
    ok(left == 0 and ea["cik"] == "501" and B.I.matched(ea) and not c.due(a, "2030-01-01"),
       "13.12 names share a word: matched, final")
    ok(eb["cik"] is None and eb.get("nf") and not B.I.figi_final(eb) and not eb.get("final"),
       "13.12 the ticker led to a company whose name shares no word: no company, never final: %s" % eb)
    ok(not c.due(b, "2025-01-30") and c.due(b, "2025-01-31"), "13.12 such an identifier is asked again after 30 days")
    ok(ec["cik"] == "503", "13.12 one issuer name as filed among several is enough")
    ok(ed["cik"] is None and not ed.get("nf"), "13.12 a ticker not in the SEC's file: no company, no guard mark")
    inf = B.I.info([a, b], c.d, {"501": {"sic": "3674", "k10": True}, "502": {"sic": "3674", "k10": True}})
    ok(inf[b]["cik"] is None and B.I.stock_ciks([a, b], c.d) == {"501"} and B.I.guard_count([a, b, cc, d], c.d) == 1,
       "13.12 the guard's refusals give no company to the rules and are counted")
    pc = B.I.prefix_counts([a, b, cc, d], c, set(F.classify(inf)), "2025-01-02")
    ok(pc["digit"]["unknown"] == 1 and pc["digit"]["not a stock"] == 2 and pc["letter"]["stock"] == 1,
       "13.12 status counts: a guard refusal is unknown, not 'known but not a stock': %s" % pc)
    c.add([{"k": V("Q00075A10"), "d": "2025-01-01", "t": "QQ", "ty": "Common Stock", "nm": "", "cik": None,
            "it": "ID_CINS", "ng": 1, "nf": True}])
    lc = B.I.letter_counts([V("Q00075A10")], c, set(), "2025-01-02")
    c.add([{"k": V("700076A10"), "d": "2025-01-01", "t": "EE", "ty": "ETP", "nm": "", "cik": None, "it": "ID_CUSIP",
            "ng": 1, "nf": True}])
    ok(B.I.guard_count([b, V("700076A10")], c.d) == 2 and B.I.guard_count([b, V("700076A10")], c.d, stock=True) == 1,
       "S3/S4c guard refusals counted in all and among stock security types")
    ok(lc == {"Q": [1, 0, 0, 1, 0]}, "13.12 letter counts: a guard refusal is unknown: %s" % lc)
    ans[b] = {"data": [{"ticker": "BBB", "securityType": "Common Stock", "name": "BOLT FOODS INC"}]}
    B.I.resolve_figi([b], c, post, tick, "2025-01-31", time.time() + 60, batch=(100, 0.0), issuer=issuer)
    ok(c.get(b)["cik"] == "502" and B.I.matched(c.get(b)), "13.12 a later answer that passes the guard is matched")
    c2 = B.I.Cache(os.path.join(SCR, "ng_%d.jsonl" % next(_NB)), B.I.figi_final)
    B.I.resolve_figi([b], c2, post, tick, "2025-01-01", time.time() + 60, batch=(100, 0.0))
    ok(c2.get(b)["cik"] == "502", "13.12 without issuer names OpenFIGI's name alone can pass the guard")


def e2e_131_guard(B):
    """spec 13.12 end to end: issuer names as filed reach the guard; a company whose SEC name shares no word with the
    security's names is left unknown; the status counts it and stays clean"""
    set_root(B.R, os.path.join(SCR, "g131_%d" % next(_NB)))
    ca, cb = CO["it1"], CO["it2"]
    table = dict(FIGI)
    for cu in ca["cus"]:                                       # OpenFIGI's name differs; the issuer name as filed agrees
        table[cu] = {"data": [dict(FIGI[cu]["data"][0], name="OTHER THING")]}
    cn = CO["it_new"]                                          # held in EDGAR filings only
    for cu in cn["cus"]:
        table[cu] = {"data": [dict(FIGI[cu]["data"][0], name="OTHER THING")]}
    rows = [list(r) for r in json.loads(PAGES[TICKERS_URL])["data"]]
    first = CO["it1"]["name"].split()[0].title()               # the first word of ANOTHER row of the same filings
    for r in rows:
        if str(r[0]) == cb["cik"]:
            r[1] = "%s Unrelated" % first                      # M2: it2's own names share no word with it
        if str(r[0]) == cn["cik"]:
            r[1] = "Gamma Robotics"                            # shares a word only with a name the last EDGAR file gives
    pages = dict(PAGES)
    pages[TICKERS_URL] = json.dumps({"fields": ["cik", "name", "ticker", "exchange"], "data": rows}).encode()
    xr = [(cn["cus"][0], "GAMMA ROBOTICS CORP", 5e6, "SH", "")] + rows_of(mix(), "2025-11-20")
    xf = F.Filing.make("0009999999-25-999999", "9499999", Q, "2025-11-20", rows=xr)
    B.S.write_gz(os.path.join(B.R.EDGAR, xf.accn + ".json.gz"),
                 {"subs": [[xf.accn, xf.cik, Q, xf.filed, "13F-HR", "", xf.ncusip, xf.total, True]],
                  "rows": {xf.accn: [[c, n, v] for c, n, v in zip(xf.cusips, xf.names, xf.values)]}})
    st, log_, _ = run_feed(B, pages, post=poisoned_post([], poison=(), table=table))
    ok(st["complete"], "13.12 e2e complete: %s" % st["info"].get("missing"))
    fc = B.I.Cache(os.path.join(B.R.IDS, "figi.jsonl"), B.I.figi_final)
    ok(all(B.I.matched(fc.get(cu)) and fc.get(cu)["cik"] == ca["cik"] for cu in ca["cus"]),
       "13.12 e2e the issuer name as filed passes the guard")
    ok(all(fc.get(cu)["cik"] is None and fc.get(cu).get("nf") for cu in cb["cus"]) and st["info"]["name_guard"] == len(
        cb["cus"]), "13.12 e2e no shared word: unknown and counted (%s)" % st["info"].get("name_guard"))
    ok(cb["cik"] not in {v[0] for v in F.classify(B.I.info(cb["cus"], fc.d, {})).values()},
       "13.12 e2e the refused company is no stock of the rules")
    ok(B.I.matched(fc.get(cn["cus"][0])) and fc.get(cn["cus"][0])["cik"] == cn["cik"],
       "13.12 e2e a name as filed that only an EDGAR filing (not the first one) gives reaches the guard")
    txt = B.R.status_text(st)
    ok(("names (unknown, asked again after 30 days): %d, of them with a stock security type: %d" % (
        len(cb["cus"]), len(cb["cus"]))) in txt and clean_text(txt) and clean_text(log_),
       "13.12 e2e the status counts the guard's refusals (all, stocks) and holds no name")
    ok(("identifiers matched to a stock now: %d" % st["info"]["stock_cusips"]) in txt
       and "request 0; asked again 0 (" in txt, "S3 status: stocks matched; no old match guarded or asked")
    # S3: the same cache as feed-1.3.0 wrote it (no guard mark): every old match is asked again, all come back the same
    path = os.path.join(B.R.IDS, "figi.jsonl")
    lines = [json.loads(x) for x in open(path)]
    n_old = len({e["k"] for e in lines if e.get("cik")})
    with open(path, "w") as f:
        for e in lines:
            e.pop("ng", None)
            f.write(json.dumps(e) + "\n")
    sent = []
    inner = poisoned_post([], poison=(), table=table)

    def counting(body):
        sent.extend(j["idValue"] for j in body if j["idValue"] not in CONTROL_OK)
        return inner(body)
    st2, _, _ = run_feed(B, pages, post=counting)
    o = st2["info"]["old_matches"]
    ok(st2["complete"] and o == {"guarded": n_old, "asked": 0, "same": 0, "other company": 0, "no company": 0,
                                 "refused": 0, "no answer yet": 0} and st2["counts"] == st["counts"] and not sent,
       "13.14 old matches guarded from their own line at the first run: 0 requests, the same signals (%s, %d sent)" % (
           o, len(sent)))
    ok(("guarded from their own cache line without a request %d; asked again 0" % n_old) in B.R.status_text(st2),
       "13.16 the status prints the old matches guarded and asked again")
    st3, _, _ = run_feed(B, pages, post=counting)
    ok(st3["complete"] and not sent and st3["info"]["old_matches"]["guarded"] == 0 and st3["counts"] == st["counts"],
       "13.14 the second run: 0 requests, nothing to guard")


def e2e_131_faults(B):
    """spec 13.11 (a) with 13.13 (b) end to end: every stored record without a table of the scan's EDGAR days counts,
    whatever its reason or none; the world's own filing without a table (NOTAB, stored at once) is one of them; 26 =
    incomplete, 25 complete; records outside those days never count"""
    def run_with(n, filed="2025-10-01", why="index unreachable"):
        set_root(B.R, os.path.join(SCR, "f131_%d" % next(_NB)))
        for k in range(n):
            B.S.write_gz(os.path.join(B.R.EDGAR, "0009990001-25-%06d.json.gz" % k),
                         dict(B.S.UNREADABLE, filed=filed, why=why if k % 2 else ("read error" if why ==
                                                                                  "index unreachable" else why)))
        st, _, _ = run_feed(B, PAGES)
        return st
    st = run_with(25)
    ok(not st["complete"] and any("stored without a table: 26 of" in m for m in st["info"]["missing"])
       and st["info"]["edgar_faults"] == 26 and st["info"]["edgar_faults_reason"] == 25
       and st["info"]["edgar_faults_noreason"] == 1,
       "13.13b e2e 25 records + the world's no-table filing = 26 of the scan's EDGAR days: incomplete (%s)" % (
           st["info"].get("missing"),))
    txt = B.R.status_text(st)
    ok("stored records without a table (the limit's count): 26; with a reason word 25, without 1 (limit" in txt
       and "unreachable reason" not in txt, "13.16 e2e the limit line, by reason word, without the old words")
    st = run_with(24)
    ok(st["complete"] and st["info"]["edgar_faults"] == 25, "13.13b e2e 25 records: complete")
    st = run_with(26, filed="2025-08-01")
    ok(st["complete"] and st["info"]["edgar_faults"] == 1, "13.13b e2e records outside the scan's EDGAR days: not counted")
    for why in ("table not readable", "no cover page", "cover page not readable", "index not readable", ""):
        st = run_with(25, why=why)
        ok(not st["complete"] and st["info"]["edgar_faults"] == 26,
           "13.13b e2e records with the reason '%s' count like any other" % why)
    st = run_with(25, filed=SCAN)
    ok(not st["complete"] and st["info"]["edgar_faults"] == 26, "13.11a e2e a record filed on the scan day counts")
    st = run_with(26, filed=DS_END)
    ok(st["complete"] and st["info"]["edgar_faults"] == 1, "13.11a e2e a record filed on the data sets' last day does not")
    st = run_with(1, filed="2025-12-15", why="no cover page")
    ok(st["info"]["edgar_unreadable"] == 1 and st["info"]["edgar_unreadable_all"] == 2,
       "not readable by scan has an upper end (U02): %s" % st["info"].get("edgar_unreadable"))
    set_root(B.R, os.path.join(SCR, "f131_%d" % next(_NB)))
    st0, _, _ = run_feed(B, PAGES, budget=0)
    ok("(limit: more than" not in B.R.status_text(st0), "13.11a no limit line without the EDGAR step")


def r_131_panel(B):
    """status code: the panel of the newest panel scan day on or before the scan day (two panel files a month)"""
    loaded = []

    def load(ym):
        loaded.append(ym)
        return {"companies": {ym: 1}}
    days_ = ["2026-10-15", "2026-10-31", "2026-11-15", "2026-11-30", "2026-12-15"]
    ok(B.R.panel_companies("2026-11-30", lambda: days_, load) == {"2026-11-30": 1}
       and B.R.panel_companies("2026-12-31", lambda: days_, load) == {"2026-12-15": 1}
       and B.R.panel_companies("2026-10-31", lambda: days_ + ["2027-01-15"], load) == {"2026-10-31": 1},
       "panel: newest scan day on or before the scan (%s)" % loaded)
    ok(B.R.panel_companies("2026-09-30", lambda: days_, load) is None and B.R.panel_companies("2026-11-30", lambda: [], load)
       is None, "panel: none on or before the scan")


def ic_131f_words(B):
    """13.12 words as the feed's name test makes them: words of one or two characters count; whole words only"""
    ok(B.I.name_guard("AB Xylophone Corp", ["AB XYLO CORP"], "AB XYLO"), "13.12 a shared word of two characters")
    ok(not B.I.name_guard("QX Inc", ["ZEBRA FARMS"], "ZEBRA FARMS INC"),
       "13.12 a two-character company name is compared, not skipped")
    ok(B.I.name_guard("Q Zeta", ["Q ALPHA"], "") and not B.I.name_guard("Q Zeta", ["R ALPHA"], ""),
       "13.12 a word of one character counts")
    ok(not B.I.name_guard("Zebrafish Labs", ["ZEBRA FARMS"], "ZEBRAS"), "13.12 whole words, not their beginnings")
    ok(B.I.words("AB Xylophone Corp") == {"AB", "XYLOPHONE"}, "13.12 words: _norm_name split, nothing else")
    tick = {"AAA": ("601", "Acme Robotics")}
    x = V("700081A10")
    c = B.I.Cache(os.path.join(SCR, "w_%d.jsonl" % next(_NB)), B.I.figi_final)
    B.I.resolve_figi([x], c, lambda body: [{"data": [{"ticker": "AAA", "securityType": "Common Stock"}]}
                                           if j["idValue"] == x else CONTROL_OK.get(j["idValue"]) for j in body],
                     tick, "2025-01-01", time.time() + 60, batch=(100, 0.0), issuer={x: {"ZED FOODS"}})
    ok(c.get(x)["cik"] is None and c.get(x).get("nf"),
       "13.12 OpenFIGI without a name: the names as filed alone decide (G8)")


def ic_131g_old(B):
    """13.14: an old match (company, no guard mark) is put through the guard from its own cache line without a request:
    the company's name by the line's company number in the day's ticker file, the names as filed of the pass, the
    line's OpenFIGI name. Passed: a guarded line, final, no request. Failed or not in the ticker file: asked again like
    an identifier never asked, the answer stands as for a new one; meanwhile no company for the rules"""
    x, y, z, w, u = V("700091A10"), V("700092A10"), V("700093A10"), V("700094A10"), V("700096A10")
    tick = {"AAA": ("601", "Acme Robotics"), "BBB": ("602", "Bolt Foods"), "CCC": ("603", "Cyan Mining")}
    issuer = {u: {"ACME ROBOTICS"}, y: {"DELTA DRILLING CORP"}}
    old = [{"k": x, "d": "2025-01-01", "t": "AAA", "ty": "Common Stock", "nm": "ACME", "cik": "601", "it": "ID_CUSIP"},
           {"k": y, "d": "2025-01-01", "t": "BBB", "ty": "Common Stock", "nm": "DELTA DRILLING", "cik": "602"},
           {"k": z, "d": "2025-01-01", "t": "ZZZ", "ty": "Common Stock", "nm": "ZED", "cik": "999"},
           {"k": w, "d": "2025-01-01", "t": "CCC", "ty": "Common Stock", "nm": "BOLT", "cik": "602"},
           {"k": u, "d": "2025-01-01", "t": "AAA", "ty": "REIT", "nm": "ZED FOODS", "cik": "0601"}]
    answers = {"refused": {"error": "Invalid idValue format"}, "unknown": {"warning": "No identifier found."},
               "fails again": {"data": [{"ticker": "BBB", "securityType": "Common Stock", "name": "DELTA DRILLING"}]},
               "same": {"data": [{"ticker": "BBB", "securityType": "Common Stock", "name": "BOLT FOODS INC"}]},
               "other": {"data": [{"ticker": "AAA", "securityType": "Common Stock", "name": "ACME INC"}]}}
    for mode, ans in answers.items():
        path = os.path.join(SCR, "o_%d.jsonl" % next(_NB))
        c = B.I.Cache(path, B.I.figi_final)
        c.add([dict(e) for e in old])
        sent = []

        def post(body, ans=ans):
            sent.extend(j["idValue"] for j in body if j["idValue"] not in CONTROL_OK)
            return [CONTROL_OK.get(j["idValue"]) or (ans if j["idValue"] == y else {"warning": "No identifier found."})
                    for j in body]
        run = B.I.LookupRun()
        left = B.I.resolve_figi([x, y, z, w, u], c, post, tick, "2025-02-01", time.time() + 60, batch=(100, 0.0),
                                run=run, issuer=issuer)
        B.I.finish_run(run, c, post, "2025-02-01")
        o = B.I.old_counts(run)
        ok(sorted(sent) == sorted([y, z]), "13.14 (%s) only the old matches that fail the guard or cannot be checked "
                                           "are asked: %s" % (mode, sent))
        for cc in (c, B.I.Cache(path, B.I.figi_final)):
            for k_, ck_ in ((x, "601"), (w, "602"), (u, "0601")):
                e = cc.get(k_)
                ok(B.I.matched(e) and e["cik"] == ck_ and not cc.due(k_, "2030-01-01")
                   and B.I.info([k_], cc.d, {})[k_]["cik"] == ck_,
                   "13.14 (%s) old match that passes the guard: guarded line, final, company kept: %s" % (mode, e))
            ok(cc.get(x).get("it") == "ID_CUSIP" and cc.get(u)["ty"] == "REIT" and cc.get(u)["nm"] == "ZED FOODS"
               and cc.get(w)["t"] == "CCC" and cc.get(x)["d"] == "2025-02-01",
               "13.14 the guarded line keeps ticker, type, name and company, under the day")
            ey, ez = cc.get(y), cc.get(z)
            ok(not B.I.matched(ez) and B.I.info([z], cc.d, {})[z]["cik"] is None,
               "13.14 (%s) the company not in the ticker file: asked again, no company now: %s" % (mode, ez))
            if mode in ("same", "other"):
                want = "602" if mode == "same" else "601"
                ok(B.I.matched(ey) and ey["cik"] == want, "13.14 (%s) the new answer stands: %s" % (mode, ey))
            else:
                ok(not B.I.matched(ey) and B.I.info([y], cc.d, {})[y]["cik"] is None and not B.I.stock_ciks([y], cc.d)
                   and not B.I.figi_final(ey),
                   "13.14 (%s) a failing old match gives the rules no company, also after a reload: %s" % (mode, ey))
        want = {"guarded": 3, "asked": 2, "same": 1 if mode == "same" else 0,
                "other company": 1 if mode == "other" else 0,
                "no company": {"refused": 1, "unknown": 2, "fails again": 2, "same": 1, "other": 1}[mode],
                "refused": 1 if mode == "refused" else 0, "no answer yet": 0}
        ok(o == want, "13.16 old-match counts (%s): %s" % (mode, o))
        ok(left == 0, "13.14 (%s) nothing still due (a refusal waits for finish_run): %s" % (mode, left))
        sent2 = []
        run2 = B.I.LookupRun()
        B.I.resolve_figi([x, w, u], c, lambda body: (sent2.extend(j["idValue"] for j in body), post(body))[1], tick,
                         "2025-02-02", time.time() + 60, batch=(100, 0.0), run=run2, issuer=issuer)
        ok(not sent2 and not run2.guarded, "13.14 (%s) second run: no request, nothing to guard again" % mode)
    # without the ticker file holding the company and without names as filed, nothing passes by accident
    c = B.I.Cache(os.path.join(SCR, "o_%d.jsonl" % next(_NB)), B.I.figi_final)
    c.add([dict(e) for e in old])
    run = B.I.LookupRun()
    B.I.resolve_figi([u], c, lambda body: [CONTROL_OK.get(j["idValue"]) or {"warning": "No identifier found."}
                                           for j in body], tick, "2025-02-01", time.time() + 60, batch=(100, 0.0), run=run)
    ok(not run.guarded and u in run.old, "13.14 without the names as filed the line's own name decides (fails here)")
    c = B.I.Cache(os.path.join(SCR, "o_%d.jsonl" % next(_NB)), B.I.figi_final)
    c.add([dict(e) for e in old])
    run = B.I.LookupRun()
    B.I.resolve_figi([x, w], c, lambda body: [CONTROL_OK.get(j["idValue"]) or {"warning": "No identifier found."}
                                              for j in body], {}, "2025-02-01", time.time() + 60, batch=(100, 0.0), run=run)
    ok(not run.guarded and set(run.old) == {x, w}, "13.14 an empty ticker file checks no old match")


def ic_131h_p4(B):
    """gaps the fourth pass listed: a refusal is dated with the run's day; the first stop word stays"""
    x = V("700095A10")
    c = B.I.Cache(os.path.join(SCR, "p4_%d.jsonl" % next(_NB)), B.I.figi_final)
    c.add([{"k": x, "d": "2025-01-01", "t": "", "ty": "", "nm": "", "cik": None, "it": "ID_CUSIP"}])

    def post(body):
        return [CONTROL_OK.get(j["idValue"]) or {"error": "Invalid idValue format"} for j in body]
    B.I.resolve_figi([x], c, post, {}, "2025-03-01", time.time() + 60, batch=(100, 0.0))
    ok(c.refusals(x) == 1 and c.get(x)["d"] == "2025-03-01" and not c.due(x, "2025-03-30") and c.due(x, "2025-03-31"),
       "a recorded refusal carries the run's day, not the old answer's (N12)")
    run = B.I.LookupRun()
    run.stopped("budget")
    run.stopped("refused")
    ok(run.why == "budget", "the first stop word of a run stays (N08)")


def sc_131c_reader(B):
    """EDGAR reader gaps of the fourth pass, and the limit on the real path of update_edgar"""
    s = dict(SPEC_ONE, accn="0009990000-25-000960")
    net = FakeNet(edgar_pages(s, names=("infotable_x.xml",)))
    ok(B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"]) == "no cover page", "no cover page: tried again (E08)")
    net = FakeNet(edgar_pages(s))
    net.pages[folder(s) + "infotable_x.xml"] = b"<not xml"
    ok(B.S.edgar_filing(net, s["mgr"], s["accn"], s["filed"]) == "table not readable",
       "a malformed table: tried again (E11)")
    d = os.path.join(SCR, "rd_%d" % next(_NB))
    idx = ("13F-HR  X  %s  2025-11-14  edgar/data/%s/%s.txt" % (s["mgr"], s["mgr"], s["accn"])).encode()
    stored = dict(B.S.UNREADABLE, filed="2025-11-14", why="table unreachable")
    B.S.write_gz(os.path.join(d, s["accn"] + ".json.gz"), stored)
    pages = dict(edgar_pages(s, names=("primary_doc.xml",)))
    pages[S.FULL_INDEX.format(y=2025, q=4)] = idx
    B.S.update_edgar(FakeNet(pages), "2025-10-01", "2025-11-30", {s["mgr"]}, set(), d, time.time() + 60,
                     lambda *a: 0, "2025-12-01")
    ok(B.S.read_gz(os.path.join(d, s["accn"] + ".json.gz")) == stored,
       "a retry that finds no table keeps the stored record (N21)")
    net = FakeNet(dict(edgar_pages(s), **{S.FULL_INDEX.format(y=2025, q=4): idx}))
    B.S.update_edgar(net, "2025-10-01", "2025-11-30", {s["mgr"]}, set(), d, time.time() - 1, lambda *a: 0, "2025-12-01")
    ok(not [u for u in net.calls if folder(s) in u], "no retry after the budget's end (N28)")
    # the limit on the real path: 26 filings whose read raises on three days are stored with "read error"
    d = os.path.join(SCR, "rl_%d" % next(_NB))
    specs = [dict(SPEC_ONE, accn="0009990000-25-%06d" % (970 + k)) for k in range(26)]
    lines = "\n".join("13F-HR  X  %s  2025-11-14  edgar/data/%s/%s.txt" % (x["mgr"], x["mgr"], x["accn"]) for x in specs)

    class Boom(FakeNet):
        def get(self, url):
            if "/Archives/edgar/data/" in url:
                raise ValueError("boom")
            return FakeNet.get(self, url)
    for day in ("2025-12-01", "2025-12-02", "2025-12-03"):
        r = B.S.update_edgar(Boom({S.FULL_INDEX.format(y=2025, q=4): lines.encode()}), "2025-10-01", "2025-11-30",
                             {SPEC_ONE["mgr"]}, set(), d, time.time() + 60, lambda *a: 0, day)
    recs = [B.S.read_gz(os.path.join(d, x["accn"] + ".json.gz")) or {} for x in specs]
    n = sum(B.S.fault_record(x) for x in recs)
    ok(r == (26, 26, 0) and n == 26 and B.S.fault_over(n, r[0]),
       "13.11a real path: three days of read errors -> 26 stored faults, over the limit (%s, %d)" % (r, n))


def r_131b_limit(B):
    """13.11a: the share is taken of the filings LISTED (first value of update_edgar), where the limit is applied"""
    ok(not B.R.fault_limit(26, (1300, 0, 0)) and B.R.fault_limit(27, (1300, 0, 0)) and B.R.fault_limit(26, (1299, 0, 0))
       and not B.R.fault_limit(26, (2000, 2000, 2000)) and not B.R.fault_limit(99, None),
       "13.11a limit judged against those listed")


def r_131c_panel_default(B):
    """the default path of panel_and_desk hands the full scan day to the panel's files (M3)"""
    from triage import panel as PN
    seen = []
    old = PN.months, PN.load
    try:
        PN.months = lambda: ["2025-10-31", "2025-11-15", "2025-11-30", "2025-12-15"]
        PN.load = lambda ym: (seen.append(ym), {"companies": PANEL})[1]
        pan, desk = B.R.panel_and_desk("2025-11-30")
    finally:
        PN.months, PN.load = old
    ok(seen == ["2025-11-30"] and pan and desk is not None, "panel_and_desk loads the scan day's panel: %s" % seen)


# ------------------------------------------------------------------------------------------------- 3c. feed-1.3.2
def sc_132a_index(B):
    """spec 13.13 (a): what counts as read. A folder index is a JSON object whose directory.item is a list with at least
    one entry, every entry an object with a name; any other answer is "index not readable". A cover page without a
    period of report is "cover page not readable". "Folder read, no table" only after both (referee's t_index.py and
    t_table.py)"""
    s = dict(SPEC_ONE, accn="0009990000-25-000970")

    def read(index=None, cover=None, table=None, names=("primary_doc.xml", "infotable_x.xml")):
        pg = edgar_pages(s, names=names)
        if index is not None:
            pg[folder(s) + "index.json"] = index
        if cover is not None:
            pg[folder(s) + "primary_doc.xml"] = cover
        if table is not None:
            pg[folder(s) + "infotable_x.xml"] = table
        return B.S._read(FakeNet(pg), s["mgr"], s["accn"], s["filed"])
    shapes = {"object without directory": b'{"message": "try later"}', "empty object": b'{}',
              "directory without items": b'{"directory": {"name": "x"}}', "empty item list": b'{"directory": {"item": []}}',
              "a list": b'[1, 2]', "html": b'<html>busy</html>', "null": b'null', "a text": b'"busy"',
              "items an object": b'{"directory": {"item": {"name": "primary_doc.xml"}}}',
              "an entry not an object": b'{"directory": {"item": [{"name": "primary_doc.xml"}, "infotable_x.xml"]}}',
              "an entry without a name": b'{"directory": {"item": [{"name": "primary_doc.xml"}, {"size": 3}]}}',
              "an entry with an empty name": b'{"directory": {"item": [{"name": "primary_doc.xml"}, {"name": ""}]}}',
              "a name not a text": b'{"directory": {"item": [{"name": "primary_doc.xml"}, {"name": 7}]}}',
              "directory a list": b'{"directory": [{"name": "primary_doc.xml"}]}', "not utf-8": b'\xff\xfe{'}
    for what, b in shapes.items():
        ok(read(index=b) == "index not readable", "13.13a %s: index not readable, never a no-table record" % what)
        ok(B.S.folder_names(b) is None, "13.13a folder_names: %s is no folder index" % what)
    ok(B.S.folder_names(json.dumps({"directory": {"item": [{"name": "a.txt"}]}}).encode()) == ["a.txt"],
       "13.13a a listing with one named entry is a folder index")
    ok(read(names=("infotable_x.xml",)) == "no cover page", "13.13a listing without a cover page: no cover page")
    ok(read(index=json.dumps({"directory": {"item": [{"name": "a.txt"}]}}).encode()) == "no cover page",
       "13.13a listing without any XML: no cover page (was stored at once as no table in 1.3.1)")
    ok(read(names=("primary_doc.xml",)) == B.S.UNREADABLE, "13.13a folder index + cover page with a period, no table "
                                                           "file: folder read, no table")
    page = b"<html><body>Request Rate Threshold Exceeded</body></html>"
    ok(read(cover=page, table=page) == "cover page not readable",
       "13.13a a well-formed page in place of the cover page and the table: cover page not readable (t_table.py)")
    ok(read(cover=b"<html><body>busy<br></body></html>", table=page) == "cover page not readable",
       "13.13a a cover page that is not XML: cover page not readable")
    noper = xml_primary(s).replace(b"<periodOfReport>", b"<x>").replace(b"</periodOfReport>", b"</x>").replace(
        b"<reportCalendarOrQuarter>", b"<y>").replace(b"</reportCalendarOrQuarter>", b"</y>")
    ok(read(cover=noper) == "cover page not readable", "13.13a an edgarSubmission without a period: not readable")
    badper = xml_primary(s).replace((s["q"][5:7] + "-" + s["q"][8:10] + "-" + s["q"][:4]).encode(), b"soon")
    ok(read(cover=badper) == "cover page not readable", "13.13a a period that is no date: cover page not readable")
    ok(read(table=page) == B.S.UNREADABLE, "13.13a real folder and cover page, a page in place of the table: no-table "
                                           "record (counted and tried again by 13.13 b, c)")
    st = read()
    ok(isinstance(st, dict) and not st.get("unreadable") and st["rows"][s["accn"]], "13.13a the healthy folder reads")


def _listed(specs, filed="2025-11-14", dup=1):
    return "\n".join("13F-HR  X  %s  %s  edgar/data/%s/%s.txt" % (x["mgr"], filed, x["mgr"], x["accn"])
                     for x in specs for _ in range(dup)).encode()


RETRY_KINDS = ["", "index unreachable", "cover page unreachable", "table unreachable", "index not readable",
               "cover page not readable", "table not readable", "no cover page", "read error"]


def sc_132b_retry(B):
    """spec 13.13 (c): every stored record without a table of a listed filing, with or without a reason word, is tried
    again once at each later run inside the budget; a table replaces it; a try that fails or finds no table leaves
    the record as it is and counts nothing"""
    base = dict(SPEC_ONE)
    specs = [dict(base, accn="0009990000-25-0010%02d" % k) for k in range(len(RETRY_KINDS))]

    def setup():
        d = os.path.join(SCR, "rt_%d" % next(_NB))
        for x, why in zip(specs, RETRY_KINDS):
            rec = dict(B.S.UNREADABLE, filed="2025-11-14")
            if why:
                rec["why"] = why
            B.S.write_gz(os.path.join(d, x["accn"] + ".json.gz"), rec)
        return d

    def run(d, pg, day="2025-12-05", deadline=None, mgrs=None):
        net = FakeNet(pg)
        stt = {}
        r = B.S.update_edgar(net, "2025-10-01", "2025-11-30", mgrs or {base["mgr"]}, set(), d,
                             time.time() + 60 if deadline is None else deadline, lambda *a: 0, day, stats=stt)
        return r, stt, net

    def rec(d, x):
        return B.S.read_gz(os.path.join(d, x["accn"] + ".json.gz")) or {}

    def idx_calls(net, x):
        return sum(1 for u in net.calls if u == folder(x) + "index.json")
    healthy = {S.FULL_INDEX.format(y=2025, q=4): _listed(specs)}
    for x in specs:
        healthy.update(edgar_pages(x))
    d = setup()
    r, stt, net = run(d, healthy)
    for x, why in zip(specs, RETRY_KINDS):
        ok(not rec(d, x).get("unreadable") and rec(d, x).get("subs"),
           "13.13c a record with the reason '%s' is tried again and replaced when it gives a table" % why)
    ok(stt == {"retried": len(specs), "retry_table": len(specs)} and r[1] == len(specs) and r[2] == 0,
       "13.13c retried and gave a table counted: %s %s" % (stt, r))
    ok(not os.path.exists(os.path.join(d, "_fails.json.gz")), "13.13c a retry counts nothing in the failure record")
    # failures: unreachable, unreadable index, a raise, no table: the record stays as it is, nothing counted
    for label, mk in (("unreachable", lambda x: {}),
                      ("index not readable", lambda x: {folder(x) + "index.json": b'{"message": "busy"}'}),
                      ("a raise", lambda x: dict(edgar_pages(x), **{folder(x) + "infotable_x.xml": _raise})),
                      ("no table", lambda x: edgar_pages(x, names=("primary_doc.xml",))),
                      ("page for the table", lambda x: dict(edgar_pages(x), **{
                          folder(x) + "infotable_x.xml": b"<html><body>x</body></html>"}))):
        d = setup()
        before = [rec(d, x) for x in specs]
        pg = {S.FULL_INDEX.format(y=2025, q=4): _listed(specs)}
        for x in specs:
            pg.update(mk(x))
        r, stt, net = run(d, pg)
        ok([rec(d, x) for x in specs] == before and stt == {"retried": len(specs), "retry_table": 0} and r == (
            len(specs), 0, 0), "13.13c a retry that fails (%s) leaves every record as it is: %s %s" % (label, stt, r))
        ok(not os.path.exists(os.path.join(d, "_fails.json.gz")),
           "13.13c a failed retry (%s) counts nothing in the failure record" % label)
        ok(all(idx_calls(net, x) == 1 for x in specs), "13.13c one try a record a run (%s)" % label)
        r2, stt2, net2 = run(d, pg, day="2025-12-06")
        ok(all(idx_calls(net2, x) == 1 for x in specs) and stt2["retried"] == len(specs),
           "13.13c tried again at the next run (%s)" % label)
    # listed twice: still one try; a filing stored in this run is not tried again in the same run
    d = setup()
    pg = {S.FULL_INDEX.format(y=2025, q=4): _listed(specs, dup=2)}
    r, stt, net = run(d, pg)
    ok(all(idx_calls(net, x) == 1 for x in specs) and stt["retried"] == len(specs),
       "13.13c a filing listed twice is tried once: %s" % stt)
    d = os.path.join(SCR, "rt_%d" % next(_NB))
    nt = dict(base, accn="0009990000-25-001099")
    pg = dict(edgar_pages(nt, names=("primary_doc.xml",)))
    pg[S.FULL_INDEX.format(y=2025, q=4)] = _listed([nt], dup=2)
    r, stt, net = run(d, pg)
    ok(idx_calls(net, nt) == 1 and rec(d, nt).get("unreadable") and not rec(d, nt).get("why") and stt["retried"] == 0,
       "13.13a/c a real folder without a table is stored at once, not tried again in the same run: %s" % stt)
    r, stt, net = run(d, pg, day="2025-12-06")
    ok(idx_calls(net, nt) == 1 and stt["retried"] == 1, "13.13c the no-table record is tried at the next run")
    pg.update(edgar_pages(nt))
    r, stt, net = run(d, pg, day="2025-12-07")
    ok(not rec(d, nt).get("unreadable") and stt == {"retried": 1, "retry_table": 1},
       "13.13c the no-table record is replaced when a table appears")
    # no try after the budget's end; a filing with a table and a filing not listed are not tried
    d = setup()
    r, stt, net = run(d, healthy, deadline=time.time() - 1)
    ok(not net.calls[1:] and all(rec(d, x).get("unreadable") for x in specs) and stt["retried"] == 0,
       "13.13c none after the budget: %s" % stt)
    d = setup()
    r, stt, net = run(d, {S.FULL_INDEX.format(y=2025, q=4): _listed(specs[:3])})
    ok(stt["retried"] == 3 and all(idx_calls(net, x) == 0 for x in specs[3:]), "13.13c only listed filings are tried")
    run(d, dict(healthy, **{S.FULL_INDEX.format(y=2025, q=4): _listed(specs[:3])}), day="2025-12-06")
    r, stt, net = run(d, dict(healthy, **{S.FULL_INDEX.format(y=2025, q=4): _listed(specs[:3])}), day="2025-12-07")
    ok(stt["retried"] == 0 and idx_calls(net, specs[0]) == 0, "13.13c a stored filing with a table is not tried again")
    r = B.S.update_edgar(FakeNet(healthy), "2025-10-01", "2025-11-30", {base["mgr"]}, set(), setup(), time.time() + 60,
                         lambda *a: 0, "2025-12-05")
    ok(r == (len(specs), len(specs), 0), "update_edgar without stats: same return")


def _raise():
    raise RuntimeError("layout")


# a world of 30 more managers, each with one filing in the scan's EDGAR days (the referee's g2.py world)
_N30 = len(SPECS)
for _k in range(30):
    _m = "95%05d" % (_k + 1)
    MGR_NAMES[_m] = "GAMMA%02d HOLDINGS" % _k
    history(F, _m, QS[:-1], lambda q: mix())
    fil(F, _m, Q, dict(mix(), **{"it%d" % (50 + _k): 5e6}))
_ADD30 = SPECS[_N30:]
ED30 = [s for s in _ADD30 if s["filed"] > DS_END]
ZPATH30 = make_zip(DS_SPECS + [s for s in _ADD30 if s["filed"] <= DS_END], os.path.join(SCR, "w30_" + ZIPNAME))
IDX30 = list(IDX) + ["%-10s  %s  %s  %s  edgar/data/%s/%s.txt" % (s["form"], "X", s["mgr"], s["filed"], s["mgr"],
                                                                  s["accn"]) for s in ED30]


def pages30(mode):
    """modes of the 30 new managers' EDGAR folders: healthy | html | jsonobj | nocover | raise | coverpage (a page in
    place of the cover page and the table) | tablebad | notable (real folder and cover page, no table file)"""
    p = dict(PAGES)
    p[ZBASE + ZIPNAME] = lambda: open(ZPATH30, "rb").read()
    p[S.FULL_INDEX.format(y=2025, q=4)] = "\n".join(IDX30).encode()
    page = b"<html><body>Request Rate Threshold Exceeded</body></html>"
    for s in ED30:
        if mode == "notable":
            p.update(edgar_pages(s, names=("primary_doc.xml",)))
            continue
        p.update(edgar_pages(s))
        b = folder(s)
        if mode == "html":
            p[b + "index.json"] = page
        elif mode == "jsonobj":
            p[b + "index.json"] = b'{"message": "busy, try later"}'
        elif mode == "nocover":
            p[b + "index.json"] = json.dumps({"directory": {"item": [{"name": "infotable_x.xml"}]}}).encode()
        elif mode == "raise":
            p[b + "index.json"] = _raise
        elif mode == "coverpage":
            p[b + "primary_doc.xml"] = page
            p[b + "infotable_x.xml"] = page
        elif mode == "tablebad":
            p[b + "infotable_x.xml"] = b"<not xml"
    return p


def _signals(B):
    st = B.S.read_gz(os.path.join(B.R.OUT, "signals_%s.json.gz" % SCAN))
    return st["signals"] if st else None


def e2e_132_modes(B):
    """13.13 end to end through run.feed (30 managers with a filing in the scan's EDGAR days): each way of not reading
    them gives no complete scan once more than 25 records without a table are stored; the source healthy again gives a
    complete scan at the next run with every filing and the healthy world's signals"""
    set_root(B.R, os.path.join(SCR, "m132_%d" % next(_NB)))
    ref, _, _ = run_feed(B, pages30("healthy"))
    ok(ref["complete"] and ref["info"]["filings_edgar"] >= 30, "13.13 e2e the healthy 30-manager world is complete")
    ref_sig, ref_n = _signals(B), ref["info"]["filings_edgar"]
    for mode, settle in (("html", 3), ("jsonobj", 3), ("nocover", 3), ("raise", 3), ("coverpage", 3), ("tablebad", 3),
                         ("notable", 1)):
        set_root(B.R, os.path.join(SCR, "m132_%d" % next(_NB)))
        days_ = ["2025-12-0%d" % (k + 2) for k in range(settle)]
        for k, day in enumerate(days_):
            st, log_, _ = run_feed(B, pages30(mode), today=day)
            ok(not st["complete"], "13.13 e2e %s day %d: incomplete (%s)" % (mode, k + 1, st["info"].get("missing")))
        i = st["info"]
        ok(any("stored without a table: 31 of" in m for m in i["missing"]) and i["edgar_faults"] == 31,
           "13.13b e2e %s: 30 records + the world's own no-table filing stored = over the limit (%s)" % (
               mode, i.get("missing")))
        nr = 1 + (30 if mode == "notable" else 0)
        ok(i["edgar_faults_noreason"] == nr and i["edgar_faults_reason"] == 31 - nr,
           "13.16 e2e %s: records by reason word (%s / %s)" % (mode, i["edgar_faults_reason"], i["edgar_faults_noreason"]))
        st, log_, _ = run_feed(B, pages30("healthy"), today="2025-12-09")
        ok(st["complete"] and st["info"]["filings_edgar"] == ref_n and _signals(B) == ref_sig,
           "13.13c e2e %s then healthy: complete at the next run with every filing and the healthy signals" % mode)
        ok(st["info"]["edgar_retried"] == 31 and st["info"]["edgar_retry_table"] == 30 and st["info"]["edgar_faults"] == 1,
           "13.16 e2e %s: 31 tried again, 30 gave a table (%s, %s)" % (mode, st["info"]["edgar_retried"],
                                                                     st["info"]["edgar_retry_table"]))
        txt = B.R.status_text(st)
        ok("records without a table tried again in this run: 31; of them gave a table: 30" in txt and clean_text(txt)
           and clean_text(log_), "13.16 e2e %s: the retry line, no name" % mode)


def e2e_132_bounds(B):
    """13.11 (a) with 13.13 (b), more than 1,300 filings listed and mixed kinds of record: the 2% bound decides"""
    pg = dict(PAGES)
    both = [x for x in IDX if BOTH["accn"] in x][0]
    pg[S.FULL_INDEX.format(y=2025, q=4)] = "\n".join(IDX + [both] * 1340).encode()

    def run_with(n):
        set_root(B.R, os.path.join(SCR, "b132_%d" % next(_NB)))
        for k in range(n):
            rec = dict(B.S.UNREADABLE, filed="2025-10-0%d" % (1 + k % 9))
            w = RETRY_KINDS[k % len(RETRY_KINDS)]
            if w:
                rec["why"] = w
            B.S.write_gz(os.path.join(B.R.EDGAR, "0009990002-25-%06d.json.gz" % k), rec)
        st, _, _ = run_feed(B, pg)
        return st
    st = run_with(40)
    m = [x for x in st["info"]["missing"] if "stored without a table" in x]
    listed = int(m[0].split(" of ")[1].split()[0])
    t = max(25, int(0.02 * listed))
    ok(listed > 1300 and t > 25, "13.13b e2e bounds: %d listed, the 2%% bound is %d" % (listed, t))
    st = run_with(t - 1)
    ok(st["complete"] and st["info"]["edgar_faults"] == t, "13.13b e2e %d records of mixed kinds with %d listed: "
                                                           "complete" % (t, listed))
    st = run_with(t)
    ok(not st["complete"] and st["info"]["edgar_faults"] == t + 1, "13.13b e2e %d records with %d listed: incomplete" % (
        t + 1, listed))


def e2e_132_transition(B):
    """13.14 end to end: a cache whose matches were all made before the name guard. Old matches that pass are guarded
    without a request and keep their companies and signals whatever OpenFIGI would say now (the checker's
    t_transition cases c, d, e); an old match that fails the guard, or whose company left the ticker file, is asked
    again; the ticker file not reachable = incomplete and no old match checked"""
    X = CO["it_new"]
    xk = X["cus"][0]
    base_root = os.path.join(SCR, "t132_%d" % next(_NB))
    set_root(B.R, base_root)
    st0, _, _ = run_feed(B, PAGES)
    sig0 = _signals(B)
    ok(st0["complete"] and X["cik"] in sig0, "13.14 e2e X has a running signal in the healthy world")
    path0 = os.path.join(base_root, "ids", "figi.jsonl")
    lines = [json.loads(x) for x in open(path0)]
    with open(path0, "w") as f:
        for e in lines:
            e.pop("ng", None)
            f.write(json.dumps(e) + "\n")
    n_old = len({e["k"] for e in lines if e.get("cik")})

    def case(table=None, refuse=(), pages=None):
        root = os.path.join(SCR, "t132_%d" % next(_NB))
        shutil.copytree(base_root, root)
        set_root(B.R, root)
        sent = []
        inner = poisoned_post([], poison=(), table=table)

        def post(body):
            sent.extend(j["idValue"] for j in body if j["idValue"] not in CONTROL_OK)
            res = inner(body)
            if isinstance(res, list) and refuse:
                res = [{"error": "Invalid idValue format"} if j["idValue"] in refuse else r for j, r in zip(body, res)]
            return res
        st, _, _ = run_feed(B, pages or PAGES, post=post, today="2025-12-03")
        fc = B.I.Cache(os.path.join(root, "ids", "figi.jsonl"), B.I.figi_final)
        return st, sent, fc
    t_d = dict(FIGI)
    t_d[xk] = {"warning": "No identifier found."}
    t_e = dict(FIGI)
    t_e[xk] = {"data": [dict(FIGI[CO["hc_new"]["cus"][0]]["data"][0])]}
    for label, kw in (("c: OpenFIGI would refuse X", {"refuse": (xk,)}), ("d: OpenFIGI no longer knows X",
                                                                         {"table": t_d}),
                      ("e: OpenFIGI gives X another company's ticker", {"table": t_e})):
        st, sent, fc = case(**kw)
        ok(st["complete"] and not sent and fc.get(xk)["cik"] == X["cik"] and B.I.matched(fc.get(xk))
           and _signals(B) == sig0 and st["info"]["old_matches"]["guarded"] == n_old,
           "13.14 e2e (%s): 0 requests, X keeps its company and its signals" % label)
    rows = [list(r) for r in json.loads(PAGES[TICKERS_URL])["data"]]
    gone = dict(PAGES)
    gone[TICKERS_URL] = json.dumps({"fields": ["cik", "name", "ticker", "exchange"],
                                    "data": [r for r in rows if str(r[0]) != X["cik"]]}).encode()
    st, sent, fc = case(pages=gone)
    o = st["info"]["old_matches"]
    ok(sorted(set(sent)) == sorted(X["cus"]) and o["asked"] == len(X["cus"]) and o["guarded"] == n_old - len(X["cus"])
       and o["no company"] == len(X["cus"]) and not B.I.matched(fc.get(xk)),
       "13.14 e2e f: X's company left the ticker file: X asked again; its answer stands (no company): %s %s" % (sent, o))
    ok(st["complete"] and X["cik"] not in (_signals(B) or {}), "13.14 e2e f: complete, X gives no company to the rules")
    ren = dict(PAGES)
    ren[TICKERS_URL] = json.dumps({"fields": ["cik", "name", "ticker", "exchange"],
                                   "data": [r if str(r[0]) != X["cik"] else [r[0], "Quokka Unrelated", r[2], r[3]]
                                            for r in rows]}).encode()
    st, sent, fc = case(pages=ren)
    o = st["info"]["old_matches"]
    ok(sorted(set(sent)) == sorted(X["cus"]) and o["asked"] == len(X["cus"]) and o["no company"] == len(X["cus"])
       and fc.get(xk).get("nf") and not B.I.matched(fc.get(xk)) and st["info"]["name_guard"] >= len(X["cus"]),
       "13.14 e2e an old match that fails the guard is asked again; the guard refuses again: %s" % o)
    noti = dict(PAGES)
    noti[TICKERS_URL] = None
    st, sent, fc = case(pages=noti)
    ok(not st["complete"] and "SEC ticker file not reachable" in st["info"]["missing"] and not sent
       and st["info"]["old_matches"]["guarded"] == 0 and not B.I.matched(fc.get(xk)),
       "13.14 e2e the ticker file not reachable: incomplete, no old match checked (%s)" % st["info"].get("missing"))


def ic_132c_second_pass(B):
    """15 (d) with 13.14: the own-line check is decided once in a run. An old match that failed it in pass 1 and was
    not sent (a stop, or the budget) is asked in pass 2 even though pass 2 holds names that would pass it"""
    y = V("700097A10")
    tick = {"BBB": ("602", "Bolt Foods")}
    for how in ("stop", "budget"):
        c = B.I.Cache(os.path.join(SCR, "sp_%d.jsonl" % next(_NB)), B.I.figi_final)
        c.add([{"k": y, "d": "2025-01-01", "t": "BBB", "ty": "Common Stock", "nm": "DELTA DRILLING", "cik": "602"}])
        run = B.I.LookupRun()
        sent = []

        def post(body):
            sent.extend(j["idValue"] for j in body if j["idValue"] not in CONTROL_OK)
            return [CONTROL_OK.get(j["idValue"]) or {"data": [{"ticker": "BBB", "securityType": "Common Stock",
                                                               "name": "BOLT FOODS INC"}]} for j in body]
        B.I.resolve_figi([y], c, (lambda body: "rate-limit") if how == "stop" else post, tick, "2025-02-01",
                         time.time() + (60 if how == "stop" else -1), batch=(100, 0.0), run=run,
                         issuer={y: {"DELTA DRILLING CORP"}})
        ok(not sent and y in run.old and not run.guarded and not B.I.matched(c.get(y)),
           "15d (%s) pass 1: the own-line check fails, nothing answered" % how)
        B.I.resolve_figi([y], c, post, tick, "2025-02-01", time.time() + 60, batch=(100, 0.0), run=run,
                         issuer={y: {"BOLT FOODS CORP"}})
        o = B.I.old_counts(run)
        ok(sent == [y] and not run.guarded and B.I.matched(c.get(y)) and c.get(y)["cik"] == "602"
           and o["guarded"] == 0 and o["asked"] == 1 and o["same"] == 1,
           "15d (%s) pass 2 with names that would pass: asked, not passed without a request (%s, %s)" % (how, sent, o))
    # P06 / P11 of the re-read: refused in pass 1, names that would pass in pass 2: not guarded, not sent again, counted once
    c = B.I.Cache(os.path.join(SCR, "sp_%d.jsonl" % next(_NB)), B.I.figi_final)
    c.add([{"k": y, "d": "2025-01-01", "t": "BBB", "ty": "Common Stock", "nm": "DELTA DRILLING", "cik": "602"}])
    run, sent = B.I.LookupRun(), []

    def refuse(body):
        sent.extend(j["idValue"] for j in body if j["idValue"] not in CONTROL_OK)
        return [CONTROL_OK.get(j["idValue"]) or {"error": "Invalid idValue format"} for j in body]
    for names in ({"DELTA DRILLING CORP"}, {"BOLT FOODS CORP"}):
        B.I.resolve_figi([y], c, refuse, tick, "2025-02-01", time.time() + 60, batch=(100, 0.0), run=run,
                         issuer={y: names})
    o = B.I.old_counts(run)
    ok(sent == [y] and not run.guarded and not B.I.matched(c.get(y)) and o["asked"] == 1 and o["refused"] == 1
       and o["guarded"] == 0, "15d (P06/P11) refused in pass 1: pass 2 neither guards nor sends it; counted once (%s)" % o)


def ic_132d_first_row(B):
    """choice 10 (re-read S2/S4): a company number with several rows in the ticker file takes its FIRST row's name"""
    x = V("700098A10")
    for rows, passes in (((("XXX", ("605", "Zeta Widgets")), ("AAA", ("605", "Acme Holdings Inc"))), False),
                         ((("AAA", ("605", "Acme Holdings Inc")), ("XXX", ("605", "Zeta Widgets"))), True)):
        tick = dict(rows)
        c = B.I.Cache(os.path.join(SCR, "fr_%d.jsonl" % next(_NB)), B.I.figi_final)
        c.add([{"k": x, "d": "2025-01-01", "t": "AAA", "ty": "Common Stock", "nm": "ACME HOLDINGS", "cik": "605"}])
        run = B.I.LookupRun()
        B.I.resolve_figi([x], c, lambda body: [CONTROL_OK.get(j["idValue"]) or {"warning": "No identifier found."}
                                               for j in body], tick, "2025-02-01", time.time() + 60, batch=(100, 0.0),
                         run=run)
        ok((x in run.guarded) == passes and (x in run.old) != passes,
           "choice 10: the first row's name decides (%s first): guarded %s" % (rows[0][1][1], x in run.guarded))


def sc_132e_order(B):
    """re-read S5: the first-time reads of a run come before the retries, so retries cannot use the run's budget ahead
    of new filings; nothing changes in what is counted or stored"""
    base = dict(SPEC_ONE)
    olds = [dict(base, accn="0009990000-25-0011%02d" % k) for k in range(20)]
    new = dict(base, accn="0009990000-25-001199")

    def slow():
        time.sleep(0.05)
        return None
    for deadline_s in (60, 0.4):
        d = os.path.join(SCR, "or_%d" % next(_NB))
        for x in olds:
            B.S.write_gz(os.path.join(d, x["accn"] + ".json.gz"), dict(B.S.UNREADABLE, filed="2025-11-14",
                                                                        why="index unreachable"))
        pg = {S.FULL_INDEX.format(y=2025, q=4): _listed(olds + [new])}
        for x in olds:
            pg[folder(x) + "index.json"] = slow
        pg.update(edgar_pages(new))
        net = FakeNet(pg)
        stt = {}
        r = B.S.update_edgar(net, "2025-10-01", "2025-11-30", {base["mgr"]}, set(), d, time.time() + deadline_s,
                             lambda *a: 0, "2025-12-05", stats=stt)
        calls = [u for u in net.calls if u.endswith("index.json")]
        rec = B.S.read_gz(os.path.join(d, new["accn"] + ".json.gz")) or {}
        ok(calls and calls[0] == folder(new) + "index.json" and rec.get("subs") and not rec.get("unreadable")
           and r[2] == 0, "re-read S5 (deadline %ss): the new filing is read first and stored: %s %s" % (
               deadline_s, r, stt))
        if deadline_s == 60:
            ok(stt == {"retried": 20, "retry_table": 0} and r == (21, 1, 0)
               and all((B.S.read_gz(os.path.join(d, x["accn"] + ".json.gz")) or {}).get("why") == "index unreachable"
                       for x in olds), "re-read S5: the retries follow, counted and stored as before")
        else:
            ok(stt["retried"] < 20, "re-read S5: the small budget ends inside the retries (%s)" % stt)


def ic_132f_counts(B):
    """re-read S6: old_counts compares company numbers through _cik() on both sides"""
    run = B.I.LookupRun()
    run.old = {"a": "0601", "b": "602", "c": "603", "d": "604"}
    run.back = {"a": "601", "b": "00602", "c": "699", "d": None}
    o = B.I.old_counts(run)
    ok(o["same"] == 2 and o["other company"] == 1 and o["no company"] == 1,
       "re-read S6: leading zeros do not make another company: %s" % o)


SC = [sc_sources, sc_index, sc_edgar, sc_131a_faults, sc_131b_prune, sc_131c_reader, sc_132a_index, sc_132b_retry, sc_132e_order]
IC = [ic_cache, ic_figi, ic_profile, ic_split, ic_post_reasons, ic_check, ic_guard, ic_it, ic_131c_control,
      ic_131d_final, ic_131e_guard, ic_131f_words, ic_131g_old, ic_131h_p4, ic_132c_second_pass, ic_132d_first_row, ic_132f_counts]
EC = [e2e_main, e2e_missing, e2e_poison, e2e_twopass, r_misc, r_131_panel, r_131b_limit, r_131c_panel_default, e2e_131_guard,
      e2e_131_faults, e2e_132_transition, e2e_132_bounds, e2e_132_modes]


def e2e_engine_reads(B):
    """24.21 (d), 24.20 (merge): the desk engine reads THIS feed's real output files and status (desks/engine_cli.py
    Inputs.feed / feed_events), not a stand-in: a complete run counts; a later incomplete run of the same day does
    not; a file changed after the run does not; events of another scan's run are refused for the count of 24.20"""
    from desks import engine_cli as EC_
    from desks import run as RUNREAL
    R = B.R
    set_root(R, os.path.join(SCR, "e2e_engine_%d" % next(_NB)))
    st, _log, _ = run_feed(B, PAGES)
    ok(st["complete"], "engine reads: the feed run completes")
    keep = RUNREAL.OUT
    RUNREAL.OUT = R.OUT
    try:
        reader = EC_.Inputs.__new__(EC_.Inputs)
        sig, files = reader.feed(SCAN)
        real = B.S.read_gz(os.path.join(R.OUT, "signals_%s.json.gz" % SCAN))["signals"]
        ok(sig == real and files.get("feed.py") == R.sha256(SRC) and "manifest_%s.json" % SCAN in files,
           "24.21 (d) the engine reads the complete output of the day, with the feed's code sha256")
        ok(reader.feed("2025-10-31")[0] is None, "24.21 (d) no output for another day: not there")
        ev = reader.feed_events(SCAN)
        ok(ev is not None and len(ev) == len(B.S.read_gz(os.path.join(R.OUT, "events.json.gz"))),
           "24.20 the events of the run that made the day's output are read")
        # a later incomplete run of the same day (the feed's own status record) stands above the earlier output
        stp = os.path.join(R.OUT, "status.json.gz")
        good = B.S.read_gz(stp)
        B.S.write_gz(stp, {"complete": False, "info": dict(good["info"], missing=["CUSIPs still to look up: 1"])})
        ok(reader.feed(SCAN)[0] is None, "24.21 (d) the feed's last run for the day is incomplete: not complete")
        B.S.write_gz(stp, {"complete": False, "info": dict(good["info"], scan="2025-12-31")})
        ok(reader.feed(SCAN)[0] == real, "24.21 (d) an incomplete run for ANOTHER day leaves this day's output")
        B.S.write_gz(stp, good)
        # events.json.gz is one file for all scans: another run's events are not those of this output
        evp = os.path.join(R.OUT, "events.json.gz")
        B.S.write_gz(evp, [["m", "2025-09-30", "1", 0.02, "new1", "2025-11-14"]])
        ok(reader.feed_events(SCAN) is None and reader.feed(SCAN)[0] == real,
           "24.20 events of another run are refused for the count; the signals still count")
        # a signal file changed after the run
        spath = os.path.join(R.OUT, "signals_%s.json.gz" % SCAN)
        B.S.write_gz(spath, {"scan": SCAN, "version": F.VERSION, "signals": {}})
        ok(reader.feed(SCAN)[0] is None, "24.21 (d) a signal file that is not the manifest's: not complete")
    finally:
        RUNREAL.OUT = keep


REAL = Bundle(S, I, RUN)
for g in SC + IC + EC:
    g(REAL)
e2e_engine_reads(REAL)
print("3. sources, company cache, end to end (fake SEC / OpenFIGI): OK (%d cases + engine reads)" % len(SC + IC + EC))


# ------------------------------------------------------------------------------------------------- 4b. workflow
def wf_check(text):
    """M3 / S8: nothing under cache/desks listed, printed or copied except through wc / du totals; secrets only on
    the step that needs them; the feed's error stream not in the published log; no '|| true' on the push"""
    import yaml
    wf = yaml.safe_load(text)
    job = wf["jobs"]["feed"]
    ok(not [k for k in (job.get("env") or {}) if k in ("SEC_USER_AGENT", "OPENFIGI_API_KEY", "REPO_URL")],
       "no secret in the job's environment")
    for st in job["steps"]:
        run = st.get("run") or ""
        env = st.get("env") or {}
        for line in run.splitlines():
            if "cache/desks" in line:
                for part in line.split("$("):
                    if "cache/desks" in part:
                        ok(("wc -l" in part or "du -s" in part) and not re.search(r"\b(cp|mv|cat|head|tar|rsync)\b", part),
                           "cache/desks only through wc / du totals: %s" % line.strip())
            ok("dry_out" not in line or "cache" not in line, "nothing of the cache copied into the committed folder")
            if "desks.run feed" in line:
                ok("2>&1" not in line and "2>" in line and "feed.log" not in line.split("2>")[1].split("|")[0],
                   "the feed's error stream stays out of feed.log")
            if "git push" in line:
                ok("|| true" not in line, "a failed push is not hidden")
        if "SEC_USER_AGENT" in env or "OPENFIGI_API_KEY" in env:
            ok("desks.run feed" in run, "secrets only on the feed step")
        if "REPO_URL" in env:
            ok("git push" in run, "the push URL only on the push step")
    ok(text.count("desk-feed-v2-") == 3 and "desk-feed-v1-" not in text, "the feed cache starts again under desk-feed-v2-")
    for st in job["steps"]:
        w = st.get("with") or {}
        if w.get("path") == "cache/desks" and "restore-keys" in w:
            ok([x.strip() for x in w["restore-keys"].split("\n") if x.strip()] == ["desk-feed-v2-"],
               "the feed cache restores only desk-feed-v2- caches")
        ok("inputs." not in (st.get("run") or ""), "no input pasted into a shell script (inputs go through env)")
    ok(text.count("secrets.SEC_USER_AGENT") == 1 and text.count("secrets.OPENFIGI_API_KEY") == 1, "each secret once")


import re  # noqa: E402
WF = open(os.path.join(ROOT, ".github", "workflows", "desk_feed_dry.yml")).read()
wf_check(WF)
for bad in (WF.replace('feed cache files: $(find cache/desks -type f 2>/dev/null | wc -l)',
                       'feed cache files: $(ls -t cache/desks/feed/edgar | head -n 15)'),
            WF.replace('git push -q -f "$REPO_URL" desk-feed-dry', 'git push -q -f "$REPO_URL" desk-feed-dry || true'),
            WF.replace("          restore-keys: |\n            desk-feed-v2-", "          restore-keys: |\n            desk-feed-"),
            WF.replace('python -m desks.run feed --scan "$SCAN"', 'DESK_FEED_BUDGET_MIN=${{ github.event.inputs.budget }} python -m desks.run feed --scan "$SCAN"'),
            WF.replace('2> "$RUNNER_TEMP/feed_err.log" | tee -a feed.log', '2>&1 | tee -a feed.log'),
            WF.replace("          mkdir -p dry_out\n", "          mkdir -p dry_out\n          cp -r cache/desks/feed/out dry_out/\n")):
    ok(bad != WF, "workflow mutation applies")
    try:
        wf_check(bad)
        caught = False
    except AssertionError:
        caught = True
    ok(caught, "a workflow that publishes from the cache fails the test")
print("4b. workflow: nothing of the cache published; secrets per step: OK")

# ------------------------------------------------------------------------------------------------- 5. mutants
FEED_MUT = [
    ("home sector reads later quarters (look-ahead)", "for p in earlier[-NEARLIER:]:", "for p in passes[-NEARLIER:]:"),
    ("home sector reads quarters after q, not q", "for p in earlier[-NEARLIER:]:",
     "for p in [x for x in passes if x != q][-NEARLIER:]:"),
    ("F18 home sector from the 8 oldest earlier passes", "for p in earlier[-NEARLIER:]:", "for p in earlier[:NEARLIER]:"),
    ("q counted among the earlier quarters", "return [p for p in passes if lo <= p < q]",
     "return [p for p in passes if lo <= p <= q]"),
    ("earlier passes counted over everything read (not fixed by q)", "return [p for p in passes if lo <= p < q]",
     "return [p for p in passes if p < q]"),
    ("held-before test read at q (purchases)", "and not holds(old, cur, c):", "and not holds(cur, cur, c):"),
    ("held-at-q test read at q-1 (exits)", "and not holds(cur, old, c):", "and not holds(old, old, c):"),
    ("timing one scan early", "START_M = 2", "START_M = 1"),
    ("timing one scan long", "<= mi(q) + START_M + months - 1", "<= mi(q) + START_M + months"),
    ("late filing starts at q+2", "start = max(mi(q) + START_M, mi(filed))", "start = mi(q) + START_M"),
    ("24-month form 25 months", "RUN24_M = 24", "RUN24_M = 25"),
    ("1% exclusive (purchases)", "if round(v / cur.value, 12) >= W1", "if round(v / cur.value, 12) > W1"),
    ("1% exclusive (exits)", "if round(v / old.value, 12) >= W1", "if round(v / old.value, 12) > W1"),
    ("50% exclusive", "spec = shares[home] >= SPEC", "spec = shares[home] > SPEC"),
    ("ties to the last sector", "home = min(shares, key=lambda s: (-shares[s], s))",
     "home = max(shares, key=lambda s: (shares[s], s))"),
    ("unit date ignored", "return 1000.0 if filed < DOLLARS_FROM else 1.0", "return 1.0"),
    ("unit by period", "u = unit(f.filed)", "u = unit(f.period)"),
    ("unit flag at 301", "UNIT_FLAG = 300", "UNIT_FLAG = 301"),
    ("unit flag ignored", "flag = {q: flagged(", "flag = {q: False and flagged("),
    ("unit flag only upward", "return tot >= UNIT_FLAG * ref or ref >= UNIT_FLAG * tot", "return tot >= UNIT_FLAG * ref"),
    ("unit flag: mean instead of median", "return _median([tot[p] for p in early])",
     "return sum(tot[p] for p in early) / len(early)"),
    ("unit flag: earlier books not limited to 24 quarter-ends", "early = sorted((p for p in tot if lo <= p < q",
     "early = sorted((p for p in tot if p < q"),
    ("unit flag: either side always", "if len(early) >= REF_MIN:", "if False:"),
    ("unit flag: 2 earlier books enough", "REF_N, REF_MIN = 5, 3", "REF_N, REF_MIN = 5, 2"),
    ("unit flag: no flag without 3 earlier books", "    return _median([tot[p] for p in near]) if len(near) >= REF_MIN else None",
     "    return None"),
    ("amendment used", '(f.form or "").strip().upper() == ORIGINAL', '(f.form or "").strip().upper().startswith(ORIGINAL)'),
    ("notice used", 'and "NOTICE" not in (f.rtype or "").upper()', ""),
    ("F21 combination reports not used", 'and "NOTICE" not in (f.rtype or "").upper()',
     'and "NOTICE" not in (f.rtype or "").upper() and "COMBINATION" not in (f.rtype or "").upper()'),
    ("F03 period need not be a quarter-end", " or not is_qend(f.period):", ":"),
    ("last filing by date", "if k not in best or (f.filed, f.accn) < (best[k].filed, best[k].accn):",
     "if k not in best or (f.filed, f.accn) > (best[k].filed, best[k].accn):"),
    ("filing after the scan used", "or f.filed > scan or", "or"),
    ("F01 NEW1 for any kept book (not only pickers)", "            if q in pk:                                       # NEW1",
     "            if q in rows:                                     # NEW1"),
    ("exits without the picker condition", "if q in pk and not flag[prevq] and old.value > 0:",
     "if not flag[prevq] and old.value > 0:"),
    ("F07 exits taken from a flagged earlier book", "if q in pk and not flag[prevq] and old.value > 0:",
     "if q in pk and old.value > 0:"),
    ("F25 exit needs the earlier book to pass", "if q in pk and not flag[prevq] and old.value > 0:",
     "if q in pk and prevq in passes and not flag[prevq] and old.value > 0:"),
    ("F08 exit timed by the earlier filing", '"exit", fs[q].filed, spec', '"exit", fs[prevq].filed, spec'),
    ("F24 exit weight against the book at q", "if round(v / old.value, 12) >= W1 and not holds(cur, old, c):",
     "if round(v / max(cur.value, 1.0), 12) >= W1 and not holds(cur, old, c):"),
    ("P1 without the home-sector condition", '"inhome": bool(spec and home == sector)', '"inhome": bool(spec)'),
    ("F19 X1 without the home-sector condition", '("X1", e["kind"] == "exit" and e["inhome"], RUN_M)',
     '("X1", e["kind"] == "exit", RUN_M)'),
    ("F20 P1_24 without the home-sector condition", '("P1_24", e["kind"] == "new1" and e["inhome"], RUN24_M)',
     '("P1_24", e["kind"] == "new1", RUN24_M)'),
    ("F27 X0 runs 24 months", '("X0", e["kind"] == "exit", RUN_M)', '("X0", e["kind"] == "exit", RUN24_M)'),
    ("F28 P0_24 runs 12 months", '("P0_24", e["kind"] == "new1", RUN24_M)', '("P0_24", e["kind"] == "new1", RUN_M)'),
    ("F10 picker count = event count", "return {c: {s: [1, a[0], len(a[1])]", "return {c: {s: [1, a[0], a[0]]"),
    ("5 stocks exclusive", "NMIN <= len(rows[q].book) <= NMAX", "NMIN < len(rows[q].book) <= NMAX"),
    ("150 stocks exclusive", "NMIN <= len(rows[q].book) <= NMAX", "NMIN <= len(rows[q].book) < NMAX"),
    ("$100 million exclusive", "and rows[q].value >= VMIN", "and rows[q].value > VMIN"),
    ("no filing before q needed", "if qadd(q, -1) not in fs or len(earlier) < NEARLIER:",
     "if len(earlier) < NEARLIER:"),
    ("F12 filing before q must be kept", "if qadd(q, -1) not in fs or len(earlier) < NEARLIER:",
     "if qadd(q, -1) not in rows or len(earlier) < NEARLIER:"),
    ("7 earlier passes", "NEARLIER = 8", "NEARLIER = 7"),
    ("25 quarter-ends before q", "HISTORY_Q = 24  ", "HISTORY_Q = 25  "),
    ("F16 one quarter-end fewer read", "if lo <= k[1] <= Q}", "if lo < k[1] <= Q}"),
    ("31 quarter-ends read", "READ_Q = 32", "READ_Q = 31"),
    ("events from Q-7 only", "EVENT_Q = 8", "EVENT_Q = 7"),
    ("N04c pickers listed for q older than Q-8", "            if q < qev:\n                continue\n            earlier",
     "            earlier"),
    ("put / call rows counted", 'and not (putcall or "").strip()', ""),
    ("principal amounts counted", '(shtype or "").strip().upper() == "SH"', '(shtype or "").strip().upper() in ("SH", "PRN")'),
    ("loose cut at 399", "MAX_CUSIPS = 400", "MAX_CUSIPS = 399"),
    ("F14 loose cut counts rows", "n = len(set(cu))", "n = len(cu)"),
    ("F15 issuer test on 8 characters (held-before b)", "self.c6_of[c].add(cu[:6])", "self.c6_of[c].add(cu[:8])"),
    ("held-before test (b) dropped", "or bool(src.c6_of[c] & other.c6)", "or False"),
    ("held-before test (c) dropped", "or bool(src.nm_of[c] & other.nm)", "or False"),
    ("held-before test (a) dropped", "return c in other.book or", "return"),
    ("depositary receipts counted", 'STOCK_TYPES = ("Common Stock", "REIT")', 'STOCK_TYPES = ("Common Stock", "REIT", "ADR")'),
    ("no 10-K needed", 'or not x.get("k10"):', ":"),
    ("F13 company without a sector kept", "        if sec is None:\n            continue",
     "        if sec is None:\n            sec = 'Other'"),
    ("share classes not added up", "self.book[c] = self.book.get(c, 0.0) + v * u", "self.book[c] = v * u"),
    ("F09 home sector by dollars pooled", "shares[sec_of[c]] += v / V", "shares[sec_of[c]] += v / 1e9"),
    ("F29 home sector by number of stocks", "shares[sec_of[c]] += v / V",
     "shares[sec_of[c]] += 1.0 / len(rows[p].book)"),
    ("F17 exactly 10 pickers printed 'under 10'", "(n if n >= TOO_FEW else", "(n if n > TOO_FEW else"),
    ("F02 newest quarter-end strictly before the scan", "return e if e <= d else month_end(q - 3)",
     "return e if e < d else month_end(q - 3)"),
]
SEC_MUT = [
    ("S01 EDGAR period read as DD-MM-YYYY", "m.group(3), m.group(1), m.group(2)) if m",
     "m.group(3), m.group(2), m.group(1)) if m"),
    ("S02 EDGAR days include the data set's last day", "not (d0 < fd <= d1)", "not (d0 <= fd <= d1)"),
    ("S02b EDGAR days after the scan", "not (d0 < fd <= d1)", "not (d0 < fd)"),
    ("S03 EDGAR index takes amendments", "if len(p) < 4 or p[0] != F.ORIGINAL:", "if len(p) < 4:"),
    ("S03b EDGAR index of other managers", "or not (d0 < fd <= d1) or cik not in ciks:", "or not (d0 < fd <= d1):"),
    ("S04 rows of filings beyond the loose cut kept", "keep = {a for a in orig if F.loose_keep(ncu[a])}",
     "keep = set(orig)"),
    ("S05 data sets that start after the scan are read", "if s[1] >= lo and s[0] <= scan]", "if s[1] >= lo]"),
    ("S05b data sets that end before the oldest quarter-end are read", "if s[1] >= lo and s[0] <= scan]",
     "if s[0] <= scan]"),
    ("S06 EDGAR report type dropped", '"subs": [[accn, f.cik, f.period, filed, f.form, f.rtype, f.ncusip',
     '"subs": [[accn, f.cik, f.period, filed, f.form, "", f.ncusip'),
    ("S07 a filing already in a data set read again", "        if accn in have:\n            continue\n", ""),
    ("S08 no table file reads as an empty book", "        return UNREADABLE                                # the folder",
     "        return {'subs': [[accn, str(cik), '', filed, F.ORIGINAL, '', 0, 0.0, True]], 'rows': {accn: []}}  #"),
    ("S08b first XML taken as the table", "        if table is not None:\n            break",
     "        break"),
    ("S08c empty table with rows reported is read", "if table is None or (not table and (total or 0) > 0):",
     "if table is None:"),
    ("S08d unreadable folder index stored as not readable", '        return "index not readable"', '        return UNREADABLE'),
    ("S08e unreachable table stored as not readable", '            return "table unreachable"', '            return UNREADABLE'),
    ("S12 a failing read never stored as not readable", "        if n >= FAIL_RUNS:", "        if False:"),
    ("S13 not readable after two runs", "FAIL_RUNS = 3 ", "FAIL_RUNS = 2 "),
    ("S14 a different reason restarts the count", "n = (old[1] + 1) if old else 1", "n = (old[1] + 1) if old and old[0] == why else 1"),
    ("S15 no outage rule", "    outage = first_tried >= OUTAGE_MIN and first_unreach * 2 > first_tried", "    outage = False"),
    ("S15d outage needs 5 first tries", "OUTAGE_MIN = 4 ", "OUTAGE_MIN = 5 "),
    ("S15e outage needs 3 first tries", "OUTAGE_MIN = 4 ", "OUTAGE_MIN = 3 "),
    ("S15f exactly half unreachable is an outage", "first_unreach * 2 > first_tried", "first_unreach * 2 >= first_tried"),
    ("S15g outage judged on all tries", "        if first:\n            first_tried += 1", "        if True:\n            first_tried += 1"),
    ("S15h outage judged on all failures", 'first_unreach += first and st.endswith("unreachable")', 'first_unreach += st.endswith("unreachable")'),
    ("S15i in an outage no failure counted", '        if outage and why.endswith("unreachable"):', '        if outage:'),
    ("S15b runs repeated on one day all counted", "        if old and old[2:] == [today] and old[1] > 0:", "        if False:"),
    ("S15c a filing skipped in an outage stays first-time", '            fails[accn] = [why, old[1] if old else 0, old[2] if old else ""]   # tried, not counted',
     '            pass  #'),
    ("S19 the latest reason dropped", "            fails[accn] = [why, old[1], today]           # counted today already",
     "            fails[accn] = old  #"),
    ("S20 the stored reason word dropped", "dict(UNREADABLE, filed=fd, why=why)", "dict(UNREADABLE, filed=fd)"),
    ("S21 a crash of one filing not caught", "        return edgar_filing(net, cik, accn, fd)\n    except Exception:",
     "        return edgar_filing(net, cik, accn, fd)\n    except KeyError:"),
    ("S22 no retry of a stored record (13.13c)", 'if fault_record(old) and accn not in tried and time.time() <= deadline:', "if False:"),
    ("S23 a stored filing with a table tried again", 'if fault_record(old) and accn not in tried and time.time() <= deadline:', "if accn not in tried and time.time() <= deadline:"),
    ("S16 not-readable record without its filing date", "            st = dict(st, filed=fd)", "            st = dict(st)"),
    ("S17 report type dropped in the cover-page reader", 'return ("%s-%s-%s" % (m.group(3), m.group(1), m.group(2)) if m else _iso(per)), _find(x, "reportType").upper(), tot',
     'return ("%s-%s-%s" % (m.group(3), m.group(1), m.group(2)) if m else _iso(per)), "", tot'),
    ("S18 report type dropped in the filing", 'F.Filing.make(accn, cik, per, filed, F.ORIGINAL, rtype, table, src="edgar")',
     'F.Filing.make(accn, cik, per, filed, F.ORIGINAL, "", table, src="edgar")'),
    ("S09 data set total counts option rows", 'if a not in total or not F.share_row(r.get("SSHPRNAMTTYPE"), r.get("PUTCALL")):\n'
     '            continue\n        total[a] += _num(r.get("VALUE"))',
     'if a not in total:\n            continue\n        total[a] += _num(r.get("VALUE"))\n'
     '        if not F.share_row(r.get("SSHPRNAMTTYPE"), r.get("PUTCALL")):\n            continue'),
    ("S10 a break between data set windows not seen", "            n += 1\n        last = b", "            n += 0\n        last = b"),
    ("S11 notices dropped from the store", 'if not form.startswith("13F"):', 'if not form.startswith("13F-HR"):'),
    ("S24 13.11a limit at 26", "FAULT_MAX, FAULT_SHARE = 25, 0.02", "FAULT_MAX, FAULT_SHARE = 26, 0.02"),
    ("S25 13.11a share 3%", "FAULT_MAX, FAULT_SHARE = 25, 0.02", "FAULT_MAX, FAULT_SHARE = 25, 0.03"),
    ("S26 13.11a either bound enough", "return n > FAULT_MAX and n > FAULT_SHARE * listed",
     "return n > FAULT_MAX or n > FAULT_SHARE * listed"),
    ("S27 13.11a count bound inclusive", "return n > FAULT_MAX and n > FAULT_SHARE * listed",
     "return n >= FAULT_MAX and n > FAULT_SHARE * listed"),
    ("S28 13.11a share bound inclusive", "return n > FAULT_MAX and n > FAULT_SHARE * listed",
     "return n > FAULT_MAX and n >= FAULT_SHARE * listed"),
    ("S29 13.11a share bound ignored", "return n > FAULT_MAX and n > FAULT_SHARE * listed", "return n > FAULT_MAX"),
    ("S30 13.13b the limit counts only unreachable and read error (as 1.3.1)", '    return bool((st or {}).get("unreadable"))\n',
     '    why = str((st or {}).get("why") or "")\n    return bool((st or {}).get("unreadable")) and (why.endswith("unreachable") or why == "read error")\n'),
    ("S31 13.13b only records with a reason word counted", '    return bool((st or {}).get("unreadable"))\n',
     '    return bool((st or {}).get("unreadable")) and bool((st or {}).get("why"))\n'),
    ("S32 13.13b a readable record counted", '    return bool((st or {}).get("unreadable"))\n', '    return bool(st)\n'),
    ("S33 13.11b pruned to listed filings (as 1.3.0)",
     "fails = {a: v for a, v in fails.items() if a not in have}",
     "fails = {a: v for a, v in fails.items() if a in {x for _, x, _ in todo}}"),
    ("S34 13.11b never pruned", "fails = {a: v for a, v in fails.items() if a not in have}", "fails = dict(fails)"),
    ("S35 N21 a retry that finds no table replaces the record", '            if not isinstance(st, str) and not st.get("unreadable"):',
     '            if not isinstance(st, str):'),
    ("S36 N28 a stored record tried again after the budget's end",
     'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and accn not in tried:'),
    ("S37 E08 no cover page stored at once", '        return "no cover page"', '        return UNREADABLE'),
    ("S38 E11 a malformed table stored at once", '            return "table not readable"', '            return UNREADABLE'),
    ("S39 read error stored under another word", '        return "read error"', '        return "error while reading"'),
    ('S40 13.13c retry only for unreachable (as 1.3.1)', 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "").endswith("unreachable") and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'no reason word'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'\' and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'index unreachable'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'index unreachable\' and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'cover page unreachable'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'cover page unreachable\' and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'table unreachable'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'table unreachable\' and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'index not readable'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'index not readable\' and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'cover page not readable'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'cover page not readable\' and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'table not readable'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'table not readable\' and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'no cover page'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'no cover page\' and accn not in tried and time.time() <= deadline:'),
    ("S41 13.13c retry without the kind 'read error'", 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and str(old.get("why") or "") != \'read error\' and accn not in tried and time.time() <= deadline:'),
    ('S42 13.13a a non-folder JSON object stored as no table', '        return "index not readable"                      # any answer that is no folder index (13.13 (a))',
     '        return UNREADABLE if idx.lstrip()[:1] in (b"{", "{") else "index not readable"'),
    ('S43 13.13a a page for a cover page accepted', '    if not per:\n        return "cover page not readable"',
     '    if False:\n        return "cover page not readable"'),
    ('S44 13.13a an empty item list is a folder index', '    if not isinstance(items, list) or not items:',
     '    if not isinstance(items, list):'),
    ('S45 13.13a entries need not be named objects', '    if not all(isinstance(i, dict) and isinstance(i.get("name"), str) and i["name"] for i in items):\n        return None\n    return [i["name"] for i in items]',
     '    return [i.get("name", "") if isinstance(i, dict) else str(i) for i in items]'),
    ('S46 13.13a a non-folder JSON object read as an empty listing', '    if not isinstance(items, list) or not items:\n        return None',
     '    if not isinstance(items, list) or not items:\n        return [] if isinstance(j, dict) else None'),
    ('S47 13.13a no table checked before the cover page (as 1.3.1)', '    if not prim:\n        return "no cover page"',
     '    if not [n for n in xmls if n != prim]:\n        return UNREADABLE\n    if not prim:\n        return "no cover page"'),
    ('S48 13.13c a failed retry replaces the record', '            st = _read(net, cik, accn, fd)\n            if not isinstance(st, str) and not st.get("unreadable"):',
     '            st = _read(net, cik, accn, fd)\n            if isinstance(st, str):\n                write_gz(path, dict(old, why=st))\n            if not isinstance(st, str) and not st.get("unreadable"):'),
    ('S49 13.13c a retry that finds no table replaces the record', '            st = _read(net, cik, accn, fd)\n            if not isinstance(st, str) and not st.get("unreadable"):',
     '            st = _read(net, cik, accn, fd)\n            if not isinstance(st, str):'),
    ('S50 13.13c two tries a run', '            st = _read(net, cik, accn, fd)\n            if not isinstance(st, str) and not st.get("unreadable"):',
     '            st = _read(net, cik, accn, fd)\n            if isinstance(st, str) or st.get("unreadable"):\n                st = _read(net, cik, accn, fd)\n            if not isinstance(st, str) and not st.get("unreadable"):'),
    ('S51 13.13c a filing listed twice tried twice', 'if fault_record(old) and accn not in tried and time.time() <= deadline:',
     'if fault_record(old) and time.time() <= deadline:'),
    ('S52 13.13c a record stored in this run tried again in the same run', '        tried.add(accn)                                  # stored in this run: tried again only at a later run\n',
     ''),
    ('S53 13.16 retries not counted', '            retried += 1\n',
     ''),
    ('S54 13.16 retries that gave a table not counted', '                retry_table += 1\n',
     ''),
    ('S55 13.13c a retry counted as a failed read', '                done += 1\n    outage = ',
     '                done += 1\n            else:\n                failed.append((accn, fd, st if isinstance(st, str) else "no table"))\n    outage = '),
    ("S56 re-read S5 retries made before the first-time reads",
     "            retry.append((cik, accn, fd, path))          # tried again after the first-time reads (re-read S5)\n            continue\n",
     "            old = read_gz(path) or {}\n            if fault_record(old) and accn not in tried and time.time() <= deadline:\n                tried.add(accn)\n                retried += 1\n                st = _read(net, cik, accn, fd)\n                if not isinstance(st, str) and not st.get('unreadable'):\n                    write_gz(path, st)\n                    retry_table += 1\n                    done += 1\n            continue\n"),
]
IDS_MUT = [
    ("I01 a later match replaces the first", "if e.get(\"err\") or (cur is not None and self.final(cur)):",
     "if e.get(\"err\"):"),
    ("I01b the first non-final entry stays", "        self.d[k] = e                                    # first final",
     "        self.d.setdefault(k, e)  #"),
    ("I02 any 10- form counts as a 10-K", 'startswith("10-K")', 'startswith("10-")'),
    ("I03 a recorded refusal final", '"ref": True, "w": w} for c, w in run.refused.items()])',
     '"ref": True, "final": True, "w": w} for c, w in run.refused.items()])'),
    ("I03b the control never accepted", "            if isinstance(res, list) and len(res) == len(CONTROL) and all(",
     "            if isinstance(res, list) and len(res) == len(CONTROL) and False and all("),
    ("I04 ticker not cleaned before the SEC match", "hit = tickers.get(norm_ticker(t)) if t else None",
     "hit = tickers.get(t) if t else None"),
    ("I06 older pages never read", 'for extra in fil.get("files") or []:', 'for extra in (fil.get("files") or [])[:0]:'),
    ("I06b only three older pages", 'for extra in fil.get("files") or []:', 'for extra in (fil.get("files") or [])[:3]:'),
    ("I07 non-equity results taken", '(d.get("marketSector") or "Equity") == "Equity" and d.get("ticker")',
     'd.get("ticker")'),
    ("I08 an unread profile cached as no 10-K", "        if p is None:\n            continue\n        cache.add",
     "        if p is None:\n            p = {'sic': '', 'k10': False}\n        cache.add"),
    ("I09 retry after 29 days", "RETRY_DAYS = 30", "RETRY_DAYS = 29"),
    ("I10 unknown never retried", "return e is None or not self.answer(k, e) or (not self.final(e) and",
     "return e is None or not self.answer(k, e) or (False and"),
    ("I29 first letters I, O, Z sent as CINS numbers", "check_digit_ok(c) and c[0] not in NOT_CINS", "check_digit_ok(c)"),
    ("I30 Z taken for a CINS letter", 'NOT_CINS = "IOZ" ', 'NOT_CINS = "IO"  '),
    ("I11 a bad CUSIP sent", 'todo = [c for c in due if is_identifier(c) and c not in run.refused and cache.due(c, today)]',
     'todo = [c for c in due if c not in run.refused]'),
    ("I29 check-digit rule dropped from the look-up", "    return bool(CUSIP_RE.fullmatch(c)) and check_digit_ok(c)",
     "    return bool(CUSIP_RE.fullmatch(c))"),
    ("I30 guard at 26", "REFUSE_STOP = 25 ", "REFUSE_STOP = 26 "),
    ("I33 the type asked under not recorded", '"it": id_type(c), "ng": 1}', '"ng": 1}'),
    ("I34 old letter-first entries count as answers", '    return figi_final(e) or not k[:1].isalpha() or e.get("it") == "ID_CINS"',
     '    return True'),
    ("I35 the type rule applied to digit-first identifiers", '    return figi_final(e) or not k[:1].isalpha() or e.get("it") == "ID_CINS"',
     '    return figi_final(e) or e.get("it") == "ID_CINS"'),
    ("I32 the guard never stops the look-ups", '        if len(run.refused) > REFUSE_STOP:\n            raise _Stop("refused")',
     '        if False:\n            raise _Stop("refused")'),
    ("I36 recorded after a stop", "        if run.why:\n            why = run.why", "        if False:\n            why = run.why"),
    ("I37 the CINS control asked as a CUSIP", '("G1151C101", "ID_CINS")', '("G1151C101", "ID_CUSIP")'),
    ("I38 the control needs no security", "isinstance(r, dict) and not r.get(\"error\") and pick(r)[0] for r in res)",
     "isinstance(r, dict) and not r.get(\"error\") for r in res)"),
    ("I39 a refused single request not counted", '                refuse(chunk[0], "request refused")\n                return',
     '                return'),
    ("I27 the raw text kept", '    return "other"                                       # unknown wording', '    return w'),
    ("I27b case-sensitive phrases", "        if k.lower() in w:", "        if k in w:"),
    ("I28 not 9 characters counted as a wrong check digit", "        bad = (not form) and not check_digit_ok(c)",
     "        bad = form or not check_digit_ok(c)"),
    ("I40 not 9 characters not counted", '        d["form"] += form', '        d["form"] += 0'),
    ("I18 pass 2 sends pass 1's refusals again", "and c not in run.refused and cache.due(c, today)]", "and cache.due(c, today)]"),
    ("I22 the stop word not kept", "        run.stopped(str(e))", "        pass"),
    ("I23 prefix counts: letter and digit swapped", 'k = "digit" if c[:1].isdigit() else "letter"\n        d = out.setdefault(k, {"all": 0',
     'k = "letter" if c[:1].isdigit() else "digit"\n        d = out.setdefault(k, {"all": 0'),
    ("I41 a letter in second place sent as CINS", 'return "ID_CINS" if c[:1].isalpha() else "ID_CUSIP"',
     'return "ID_CINS" if (c[:1].isalpha() or c[1:2].isalpha()) else "ID_CUSIP"'),
    ("I42 A treated as no CINS letter", 'NOT_CINS = "IOZ"', 'NOT_CINS = "IOZA"'),
    ("I43 X treated as no CINS letter", 'NOT_CINS = "IOZ"', 'NOT_CINS = "IOZX"'),
    ("I44 exchCode US not sent", '"exchCode": "US"} for c in chunk])', '} for c in chunk])'),
    ("I15 CINS numbers sent as CUSIPs", 'return "ID_CINS" if c[:1].isalpha() else "ID_CUSIP"', 'return "ID_CUSIP"'),
    ("I16 no split: a refused request ends the look-ups", "        if res == BAD:\n            if len(chunk) == 1:",
     "        if res == BAD:\n            raise _Stop('other')\n            if len(chunk) == 1:"),
    ("I17 a refused request counted as a refusal of every identifier in it",
     "        if res == BAD:\n            if len(chunk) == 1:", "        if res == BAD:\n            if True:"),
    ("I17b a refused request refuses only its first identifier",
     '                refuse(chunk[0], "request refused")\n                return',
     '                refuse(chunk[0], "request refused")\n                return\n'
     '            refuse(chunk[0], "request refused")\n            return'),
    ("I25 check digit never checked", "    return c[8:9] == str((10 - s % 10) % 10)", "    return True"),
    ("I26 check digit without doubling every second character", "        if i % 2:\n            v *= 2", "        if False:\n            v *= 2"),
    ("I19 stop reasons mixed up: 401 read as a server error", '        if r.status_code in (401, 403):\n            return "key"',
     '        if r.status_code in (401, 403):\n            return "server"'),
    ("I20 stop reasons mixed up: 400 read as a stop", "        if r.status_code in (400, 413):\n            return BAD",
     "        if r.status_code in (400, 413):\n            return \"other\""),
    ("I21 stop reasons mixed up: rate limit read as a key refusal", '            why = "rate-limit"', '            why = "key"'),
    ("I12 profile final without a sector", 'return bool(e.get("k10")) and F.broad_sector(e.get("sic")) is not None',
     'return bool(e.get("k10"))'),
    ("I13 cut line not ended", 'lead = "" if f.read(1) == b"\\n" else "\\n"', 'lead = ""'),
    ("I14 type counts lose unknowns", 't = e.get("ty") or "(none)"', 't = e.get("ty") or "Common Stock"'),
    ("I45 13.11d any final line honoured", "    return bool(e.get(\"final\")) and e.get(\"bad\") in FORM_REASONS and not is_identifier(",
     "    return bool(e.get(\"final\")) or e.get(\"bad\") in FORM_REASONS and not is_identifier("),
    ("I46 13.11d any reason word honoured", 'e.get("bad") in FORM_REASONS and not', 'bool(e.get("bad")) and not'),
    ("I47 13.11d reason not checked against the identifier", 'and not is_identifier(str(e.get("k") or ""))', ''),
    ("I48 13.12 a company without the guard is a match", 'return bool(e.get("cik")) and bool(e.get("ng"))',
     'return bool(e.get("cik"))'),
    ("I49 13.12 old matches not asked again", '    if e.get("cik") and not e.get("ng"):\n        return False\n', ''),
    ("I50 13.12 guard never refuses", "    return any(w & b for w in others)", "    return True"),
    ("I51 13.12 OpenFIGI's name not used", "[words(n) for n in issuer_names or ()] + [words(figi_name)]",
     "[words(n) for n in issuer_names or ()]"),
    ("I52 13.12 issuer names not used", "[words(n) for n in issuer_names or ()] + [words(figi_name)]",
     "[words(figi_name)]"),
    ("I53 13.12 only the first issuer name used", "[words(n) for n in issuer_names or ()]",
     "[words(n) for n in sorted(issuer_names or ())[:1]]"),
    ("I54 13.12 the company kept when the guard refuses", '"cik": hit[0] if good else None', '"cik": hit[0] if hit else None'),
    ("I55 13.12 guard refusal made final", '                e["nf"] = True', '                e["nf"] = e["final"] = True; e["bad"] = "form"'),
    ("I56 13.12 guard refusal not marked", '                e["nf"] = True', '                pass'),
    ("I57 13.12 guard refusal counted 'not a stock'", '        elif e.get("nf"):\n            d["unknown"] += 1',
     '        elif False:\n            d["unknown"] += 1'),
    ("I58 13.12 letter counts: guard refusal 'not a stock'", '4 if (e is None or cache.due(c, today)) else 3 if e.get("nf")',
     '4 if (e is None or cache.due(c, today)) else 2 if e.get("nf")'),
    ("I59 13.12 info gives the company of an unguarded entry", 'k = e.get("cik") if matched(e) else None', 'k = e.get("cik")'),
    ("I60 13.12 profiles read for unguarded entries", 'if e and matched(e) and e.get("ty") in F.STOCK_TYPES:',
     'if e and e.get("cik") and e.get("ty") in F.STOCK_TYPES:'),
    ("I61 13.12 guard count off", '    return sum(1 for c in cusips if (figi.get(c) or {}).get("nf")\n', '    return 0 and sum(1 for c in cusips if (figi.get(c) or {}).get("nf")\n'),
    ("I62 13.11c one control enough", "isinstance(r, dict) and not r.get(\"error\") and pick(r)[0] for r in res)",
     "isinstance(r, dict) and not r.get(\"error\") and pick(r)[0] for r in res[:1])"),
    ("I63 13.11c any control enough", "            if isinstance(res, list) and len(res) == len(CONTROL) and all(",
     "            if isinstance(res, list) and len(res) == len(CONTROL) and any("),
    ("I64 13.11c answer count not checked", "            if isinstance(res, list) and len(res) == len(CONTROL) and all(",
     "            if isinstance(res, list) and len(res) >= 1 and all("),
    ("I65 M1 words of one or two characters dropped", '    return set(_norm_name(s or "").split())',
     '    return {w for w in _norm_name(s or "").split() if len(w) > 2}'),
    ("I66 G2 words of one character dropped", '    return set(_norm_name(s or "").split())',
     '    return {w for w in _norm_name(s or "").split() if len(w) > 1}'),
    ("I67 G3 words cut to four characters", '    return set(_norm_name(s or "").split())',
     '    return {w[:4] for w in _norm_name(s or "").split()}'),
    ("I68 G8 OpenFIGI's empty name replaced by the company's", "name_guard(hit[1], (issuer or {}).get(c, ()), nm)",
     "name_guard(hit[1], (issuer or {}).get(c, ()), nm or hit[1])"),
    ("I69 T1 an answer without a company does not replace an old match",
     '        if e.get("err") or (cur is not None and self.final(cur)):',
     '        if e.get("err") or (cur is not None and (self.final(cur) or (cur.get("cik") and not cur.get("ng") and not e.get("cik")))):'),
    ("I70 C1 a control with data but no ticker counts", 'isinstance(r, dict) and not r.get("error") and pick(r)[0] for r in res)',
     'isinstance(r, dict) and not r.get("error") and r.get("data") for r in res)'),
    ("I71 S6 shape not checked for an identifier", '            if not shape_ok(r):\n                refuse(c, "not an object")',
     '            if False:\n                refuse(c, "not an object")'),
    ("I72 S6 data elements not checked", "    return isinstance(data, list) and all(", "    return isinstance(data, list) or all("),
    ("I73 S6 field types not checked", "        isinstance(d, dict) and all(isinstance(d.get(f), str) or d.get(f) is None",
     "        isinstance(d, dict) and all(True"),
    ("I74 N12 a recorded refusal dated with the old answer's day",
     '                cache.add([{"k": c, "d": today, "t": "", "ty": "", "nm": "", "cik": None, "it": id_type(c),',
     '                cache.add([{"k": c, "d": (cache.get(c) or {}).get("d") or today, "t": "", "ty": "", "nm": "", "cik": None, "it": id_type(c),'),
    ("I75 N08 a later stop word replaces the first", "        if self.why is None:\n            self.why = word",
     "        self.why = word"),
    ("I76 S3 old matches asked again not noted", '        else:\n            run.old[c] = e0["cik"]',
     '        else:\n            pass'),
    ("I77 S3 same company not compared", '"same": sum(1 for c in b if b[c] and _cik(b[c]) == _cik(run.old[c]))', '"same": len(b)'),
    ("I78 S3 refused old matches not counted", '"refused": sum(1 for c in run.old if c in run.refused)', '"refused": 0'),
    ("I79 S3 guard count among stocks = all", '               and (not stock or (figi.get(c) or {}).get("ty") in F.STOCK_TYPES))',
     '               and True)'),
    ('I80 13.14 old lines marked guarded without the test', '        if k in cname and name_guard(cname[k], (issuer or {}).get(c, ()), e0.get("nm") or ""):',
     '        if k in cname:'),
    ('I81 13.14 a company not in the ticker file passes the guard', '        if k in cname and name_guard(cname[k], (issuer or {}).get(c, ()), e0.get("nm") or ""):',
     '        if name_guard(cname.get(k, ""), (issuer or {}).get(c, ()), e0.get("nm") or ""):'),
    ("I82 13.14 M3 the name taken by the line's ticker", '        if k in cname and name_guard(cname[k], (issuer or {}).get(c, ()), e0.get("nm") or ""):',
     '        if k in cname and name_guard((tickers.get(norm_ticker(e0.get("t") or "")) or ("", ""))[1], (issuer or {}).get(c, ()), e0.get("nm") or ""):'),
    ('I83 13.14 a passing old match asked again', 'and c not in run.refused and cache.due(c, today)]',
     'and c not in run.refused and (cache.due(c, today) or c in run.guarded)]'),
    ('I84 13.14 a failing old match still given to the rules', '"cik": hit[0] if good else None,',
     '"cik": hit[0] if good else run.old.get(c),'),
    ('I85 13.14 the names as filed not handed to the own-line guard', 'name_guard(cname[k], (issuer or {}).get(c, ()), e0.get("nm") or "")',
     'name_guard(cname[k], (), e0.get("nm") or "")'),
    ("I86 13.14 the guarded line without the line's type", '"ty": e0.get("ty") or "", "nm": e0.get("nm") or "",',
     '"ty": "Common Stock", "nm": e0.get("nm") or "",'),
    ('I87 13.14 company numbers compared with their leading zeros', '    return str(x or "").lstrip("0")',
     '    return str(x or "")'),
    ('I88 13.16 guarded old matches not counted', '            run.guarded.add(c)\n',
     ''),
    ('I89 13.14 old matches not guarded at all', '    guard_old(due, cache, tickers, today, run, issuer)',
     '    pass'),
    ('I90 13.14 the guarded line not written', '    cache.add(lines)\n    return len(lines)',
     '    return len(lines)'),
    ('I91 G5 choice 1: every name as filed must share the word', '    return any(w & b for w in others)',
     '    return all(w & b for w in others)'),
    ('I92 G6 choice 2: a name without words refuses', '    if not b or not others:\n        return True',
     '    if not b or not others:\n        return False'),
    ("I93 15d an old match that failed in pass 1 checked again in pass 2",
     '        if c in run.old:\n            continue                                     # decided once',
     '        if False:\n            continue                                     # decided once'),
    ("I94 P18 choice 10: the last row's name wins", "        cname.setdefault(_cik(k_), nm_)", "        cname[_cik(k_)] = nm_"),
    ("I95 re-read S6 company numbers compared as text in old_counts",
     '"same": sum(1 for c in b if b[c] and _cik(b[c]) == _cik(run.old[c]))', '"same": sum(1 for c in b if b[c] and b[c] == run.old[c])'),
]
RUN_MUT = [
    ("R01 EDGAR candidates: 5 passes", "if n >= F.CAND_MIN}", "if n >= F.CAND_MIN - 1}"),
    ("R02 EDGAR candidates: 7 passes", "if n >= F.CAND_MIN}", "if n > F.CAND_MIN}"),
    ("R03 EDGAR files dated on or before the data sets' end used", "if f.accn not in seen and d_end < f.filed <= scan:",
     "if f.accn not in seen and f.filed <= scan:"),
    ("R04 error text printed", 'return "ERROR %s in step %s" % (type(e).__name__, STEP[0])',
     'return "ERROR %s in step %s: %s" % (type(e).__name__, STEP[0], e)'),
    ("R05 profiles still to read do not stop", '    if pleft:\n        missing.append("company profiles still to read: %d" % pleft)\n', ''),
    ("R06 desk = every panel company", 'if in_ranges(r.get("sic"), rng)}', '}'),
    ("R07 EDGAR filings still to read do not stop", '        elif r[2]:\n            missing.append("EDGAR filings still to read: %d" % r[2])\n', ''),
    ("R08 a break between windows does not stop", '        missing.append("break between data set windows: %d" % S.gaps([s for _, s in sets]))\n',
     '        pass\n'),
    ("R09 more than 200 days does not stop", '        missing.append("days after the newest data set: more than %d" % EDGAR_MAX_DAYS)\n',
     '        pass\n'),
    ("R10 reach back not checked", '        missing.append("data sets do not reach back to the oldest quarter-end read")\n',
     '        pass\n'),
    ("R11 scan need not be a month-end", '    if F.month_end(F.mi(scan)) != scan:\n        return "scan date must be a month-end"\n', ''),
    ("R12 scan may be after today", '    if scan > today:\n        return "scan date is after today"\n', ''),
    ("R13 refused lookups do not stop", '    if left:\n        missing.append("CUSIPs still to look up: %d" % left)\n', ''),
    ("R14 form index unreachable does not stop", '            missing.append("EDGAR form index not reachable")', '            pass'),
    ("R16 not readable counted over all stored files (N13)", "unreadable += bool(st.get(\"filed\") and d_end < st[\"filed\"] <= scan)",
     "unreadable += 1"),
    ("R17 not readable always 0 (N13)", "unreadable += bool(st.get(\"filed\") and d_end < st[\"filed\"] <= scan)",
     "unreadable += 0"),
    ("R18 the stop reason not in the status", '        L.append("look-ups stopped: %s" % i["lookup_stop"])', '        pass'),
    ("R30 the aid's printer can hide the status", "    try:                                                 # the aid's printer never hides the status (spec 13.9)\n        L += D.text(i.get(\"diag\"))\n    except Exception as ex:                              # noqa: BLE001\n        L += [\"\", \"reading aid: not printed (%s)\" % type(ex).__name__]",
     "    L += D.text(i.get(\"diag\"))"),
    ("R19 identifier counts not in the status", '    for k, d in (i.get("prefix") or {}).items():', '    for k, d in {}.items():'),
    ("R20 check digit counts not in the status", '    for k, d in (i.get("check") or {}).items():', '    for k, d in {}.items():'),
    ("R21 the refusal line missing when nothing was recorded",
     '        L.append("identifiers refused by OpenFIGI in this run: %d, look-ups stopped (%s), none recorded" % (',
     '        (lambda *a: 0)("%d %s" % ('),
    ("R22 one refusal list per pass", "sleep=sleep, run=lrun,", "sleep=sleep, run=None,"),
    ("R23 not-readable line without the EDGAR step", '    if i.get("edgar_ran"):', '    if True:'),
    ("R24 the scan date as the run's day (look-ups)", 'I.resolve_figi(cus, figi, post, tick["m"], today, deadline,',
     'I.resolve_figi(cus, figi, post, tick["m"], scan, deadline,'),
    ("R25 the scan date as the run's day (EDGAR)", "S.update_edgar(net, d_end, scan, cands, seen, EDGAR, deadline, log, today, stats=ed_stats)",
     "S.update_edgar(net, d_end, scan, cands, seen, EDGAR, deadline, log, scan, stats=ed_stats)"),
    ("R26 refusals not recorded do not stop", '    if fin["refused"] and not fin["recorded"]:', '    if False:'),
    ("R27 budget not checked", '    if b != b or b < 0 or b == float("inf"):', '    if False:'),
    ("R28 budget not capped", '    return min(b, float(BUDGET_MAX))', '    return b'),
    ("R15 a data set not read does not stop", '        missing.append("data sets not read yet: %d of %d" % (len(sets) - len(have), len(sets)))',
     '        pass'),
    ("R31 13.11a fault limit not applied", '            if fault_limit(faults, r):', '            if False:'),
    ("R32 13.11a faults counted outside the scan's EDGAR days",
     'inday = bool(st.get("filed") and d_end < st["filed"] <= scan and S.fault_record(st))',
     'inday = bool(S.fault_record(st))'),
    ("R33 13.13b faults = records with a reason word only",
     '                    faults += inday                      # 13.13 (b)',
     '                    faults += inday and bool(st.get("why"))  #'),
    ("R34 13.11a status line without the faults", 'i.get("edgar_faults", "-"), i.get("edgar_faults_reason", "-")',
     '"-", i.get("edgar_faults_reason", "-")'),
    ("R35 13.12 issuer names not passed to the guard", "                                  issuer=issuer)",
     "                                  issuer=None)"),
    ("R36 13.12 guard count not in the status", 'I.RETRY_DAYS, i.get("name_guard", "-"), i.get("name_guard_stock", "-")))',
     'I.RETRY_DAYS, "-", i.get("name_guard_stock", "-")))'),
    ("R37 panel of the month before the scan (as 1.3.0)", "    yms = [m for m in months() if m <= scan]",
     "    yms = [m for m in months() if m <= scan[:7]]"),
    ("R38 panel: oldest scan day taken", "    return (load(yms[-1]) or {}).get(\"companies\") if yms else None",
     "    return (load(yms[0]) or {}).get(\"companies\") if yms else None"),
    ("R39 panel: scan day itself left out", "    yms = [m for m in months() if m <= scan]",
     "    yms = [m for m in months() if m < scan]"),
    ("R40 M2 every name of the filing given to each identifier",
     "                for c, n in zip(f.cusips, f.names):\n                    issuer[c].add(n)",
     "                for c in f.cusips:\n                    issuer[c].update(f.names)"),
    ("R41 M3 the month text handed to panel_companies", "panel_companies(scan, PN.months, PN.load)",
     "panel_companies(scan[:7], PN.months, PN.load)"),
    ("R42 N1 names as filed from data-set filings only", "        for f in fs:\n            if f.kept:\n                for c, n in zip(",
     "        for f in fs:\n            if f.kept and f.src == 'ds':\n                for c, n in zip("),
    ("R43 N2 only the first name as filed kept", "                    issuer[c].add(n)", "                    issuer[c] = issuer[c] or {n}"),
    ("R44 E6 share of the filings read now", "    return r is not None and S.fault_over(faults, r[0])",
     "    return r is not None and S.fault_over(faults, r[1])"),
    ("R45 E7 share of the filings still to read", "    return r is not None and S.fault_over(faults, r[0])",
     "    return r is not None and S.fault_over(faults, r[2])"),
    ("R46 E12 share bound off where applied", "    return r is not None and S.fault_over(faults, r[0])",
     "    return r is not None and S.fault_over(faults, 0)"),
    ("R47 E8 a fault filed on the scan day not counted", 'd_end < st["filed"] <= scan and S.fault_record(st))',
     'd_end < st["filed"] < scan and S.fault_record(st))'),
    ("R48 E9 a fault filed on the data sets' last day counted", 'd_end < st["filed"] <= scan and S.fault_record(st))',
     'd_end <= st["filed"] <= scan and S.fault_record(st))'),
    ("R49 limit line without the EDGAR step", '        L.append("  of this scan\'s EDGAR days, stored records without a table',
     '    if True:\n        L.append("  of this scan\'s EDGAR days, stored records without a table'),
    ("R50 U02 not readable by scan without its upper end", 'unreadable += bool(st.get("filed") and d_end < st["filed"] <= scan)',
     'unreadable += bool(st.get("filed") and d_end < st["filed"])'),
    ("R51 S3 stocks matched not in the status", '    L.append("identifiers matched to a stock now: %s" % i.get("stock_matched", "-"))',
     '    pass'),
    ("R52 S3 old matches not in the status", '    if o:\n        L.append(', '    if False:\n        L.append('),
    ('R53 13.16 retry counts not in the status', 'i.get("edgar_retried", "-"), i.get("edgar_retry_table", "-")',
     '"-", "-"'),
    ('R54 13.16 reason split inverted', '                    faults_why += inday and bool(st.get("why"))',
     '                    faults_why += inday and not st.get("why")'),
    ('R55 13.16 guarded old matches not printed', 'o.get("guarded", 0), o["asked"]',
     '0, o["asked"]'),
    ('R56 13.16 retry counts not handed back', 'deadline, log, today, stats=ed_stats)',
     'deadline, log, today)'),
    ("R57 13.13b the limit's message without its count", '                missing.append("EDGAR filings stored without a table: %d of %d listed" % (faults, r[0]))',
     '                missing.append("EDGAR filings stored without a table: of %d listed" % r[0])'),
]


def run_mutants(rel, muts, groups, bundle_of, label):
    src_ = open(os.path.join(ROOT, rel)).read()
    tmp_ = tempfile.mkdtemp(prefix="deskmut_")
    caught_n = 0
    for k, (what, a, b) in enumerate(muts):
        ok(src_.count(a) == 1, "%s mutation anchor not found once: %s" % (label, what))
        path = os.path.join(tmp_, "%s_mut%d.py" % (label, k))
        with open(path, "w") as f_:
            f_.write(src_.replace(a, b))
        mod = load_copy(path, "%s_mut%d" % (label, k))
        arg = bundle_of(mod)
        caught = False
        for h in groups:
            try:
                h(arg)
            except AssertionError:                       # only a failed check counts (not a crash of the copy)
                caught = True
                break
            except Exception as ex:                      # noqa: BLE001 - a crash is reported, never counted
                print("   CRASH (%s): %s in %s: %s" % (label, what, h.__name__, type(ex).__name__))
                break
        caught_n += caught
        if not caught:
            print("   NOT CAUGHT (%s): %s" % (label, what))
    shutil.rmtree(tmp_, ignore_errors=True)
    ok(caught_n == len(muts), "%s mutants caught %d of %d" % (label, caught_n, len(muts)))
    return caught_n


with contextlib.redirect_stdout(io.StringIO()) as _quiet:
    pass
cf = run_mutants("desks/feed.py", FEED_MUT, HAND, lambda m: m, "feed")
cs = run_mutants("desks/sec13f.py", SEC_MUT, SC + IC + EC, lambda m: Bundle(m, I), "sec13f")
ci = run_mutants("desks/ids.py", IDS_MUT, SC + IC + EC, lambda m: Bundle(S, m), "ids")
cr = run_mutants("desks/run.py", RUN_MUT, SC + IC + EC, lambda m: Bundle(S, I, m), "run")
print("5. mutants caught: feed %d of %d, sec13f %d of %d, ids %d of %d, run %d of %d: OK" % (
    cf, len(FEED_MUT), cs, len(SEC_MUT), ci, len(IDS_MUT), cr, len(RUN_MUT)))
shutil.rmtree(SCR, ignore_errors=True)
print("checks: %d (%.0f s)" % (NCHECK[0], time.time() - T0))
print("DESK FEED SMOKE OK")
