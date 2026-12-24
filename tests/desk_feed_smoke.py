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


# ------------------------------------------------------------------------------------------------- 1. constants
ok(F.VERSION == "feed-1.0.0", "version")
ok((F.NMIN, F.NMAX, F.VMIN, F.NEARLIER, F.W1, F.SPEC) == (5, 150, 1e8, 8, 0.01, 0.50), "picker constants")
ok((F.HISTORY_Q, F.UNIT_FLAG, F.DOLLARS_FROM, F.MAX_CUSIPS) == (24, 300, "2023-01-03", 400), "data constants")
ok((F.START_M, F.RUN_M, F.RUN24_M, F.TOO_FEW) == (2, 12, 24, 10), "timing constants")
ok(F.STOCK_TYPES == ("Common Stock", "REIT"), "stock types")
from triage.owners import DOLLARS_FROM as OWN_DF  # noqa: E402
ok(OWN_DF == F.DOLLARS_FROM, "unit date as in triage/owners.py")
ok(F.qend_on_or_before("2025-11-30") == "2025-09-30" and F.qend_on_or_before("2025-12-31") == "2025-12-31"
   and F.qend_on_or_before("2025-12-30") == "2025-09-30" and F.qadd("2025-09-30", -24) == "2019-09-30"
   and F.qadd("2024-12-31", 1) == "2025-03-31" and F.month_end(F.mi("2024-02-10")) == "2024-02-29", "date helpers")
print("1. constants and dates: OK")

# ------------------------------------------------------------------------------------------------- invented world
SECT = {"IT": "3674", "HC": "2834", "EN": "1311", "FI": "6022", "CS": "2011"}
INFO, NAME, CO = {}, {}, {}
MGR_NAMES = {}


def company(key, sec="IT", ty="Common Stock", k10=True, sic=None, classes=1):
    """an invented company: CIK, one CUSIP per share class, issuer name"""
    i = len(CO) + 1
    cik = "71%05d" % i
    cus = ["Q%05d%s1" % (i, "AB"[k] if k < 2 else "C") + "0" for k in range(classes)]
    cus = [c[:9] for c in cus]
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
    res = compute(m, fs)
    pk = pickers(res)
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
    # factor-300 flag: the middle of five quarters 300x above both neighbours is flagged; 299x is not
    qs5 = ["2024-03-31", "2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31"]
    for what, (each, mid), want in (("300x up", (2e7, 6e9), True), ("299x up", (2e7, 5.98e9), False),
                                    ("300x down", (6e9, 2e7), True)):
        fs = {}
        for q in qs5:
            v = mid if q == "2024-09-30" else each
            fs[q] = m.Filing.make(accn(), "9000054", q, default_filed(q),
                                  rows=rows_of({"it%d" % k: v for k in range(1, 6)}, default_filed(q)))
        _, flag, passes = m.manager_books(fs, ids)
        ok(flag["2024-09-30"] == want and sum(flag.values()) == (1 if want else 0), "unit flag %s" % what)
        ok(("2024-09-30" in passes) == (not want), "a flagged book is not a pass (%s)" % what)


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
                  ("U00000017", "Newc Widgets Corporation", 3e6, "SH", ""),            # (c) same cleaned name
                  ("U00000018", "UNRELATED THING", 3e6, "SH", ""),
                  (eA["cus"][0], eA["name"], 3e6, "SH", "")]
    fs.append(fil(m, "9000081", QS[-2], prev, extra=prev_extra))
    cur = dict(mix(), newB=3e6, newD=3e6)
    cur_extra = [(hA["cus"][0], hA["name"], 3e6, "SH", ""),
                 (CO["newC"]["cus"][0], "NEWC WIDGETS INC", 3e6, "SH", ""),
                 (eA["cus"][1], NAME[eA["cus"][1]], 3e6, "SH", ""),                           # (a) exit test: other class
                 (CO["exB"]["cus"][0][:6] + "ZZ8", "SOMETHING ELSE", 3e6, "SH", ""),  # (b) exit test
                 ("U00000020", NAME[CO["exC"]["cus"][0]].replace("INC", "CORPORATION"), 3e6, "SH", "")]   # (c)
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
    many = [("U%08d" % k, "BOND THING %d" % k, 1.0, "SH", "") for k in range(390)]
    f400 = m.Filing.make(accn(), "9000141", Q, default_filed(Q), rows=rows_of(mix(), default_filed(Q)) + many)
    f401 = m.Filing.make(accn(), "9000141", Q, default_filed(Q),
                         rows=rows_of(mix(), default_filed(Q)) + many + [("U99999999", "X", 1.0, "SH", "")])
    ok(f400.kept and f400.ncusip == 400 and not f401.kept and f401.cusips is None, "loose cut at 400 distinct CUSIPs")
    opts = m.Filing.make(accn(), "9000141", Q, default_filed(Q), rows=rows_of(mix(), default_filed(Q)) +
                         [("U%08d" % k, "X", 1.0, "SH", "PUT") for k in range(400)])
    ok(opts.kept and opts.ncusip == 10, "options do not count for the loose cut")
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


HAND = [hc_picker_bounds, hc_prev_filed, hc_earlier, hc_weights, hc_spec, hc_unit, hc_first_filing, hc_rows,
        hc_held, hc_exit_picker, hc_p1, hc_home_lookahead, hc_timing, hc_asof, hc_loose, hc_by_cik]
for h in HAND:
    h(F)
print("2. hand cases (%d): OK" % len(HAND))

# ------------------------------------------------------------------------------------------------- 3. two sources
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


def xml_primary(s):
    q = s["q"]
    return ('<?xml version="1.0"?><edgarSubmission xmlns="http://www.sec.gov/edgar/thirteenffiler"><headerData>'
            '<filerInfo><periodOfReport>%s-%s-%s</periodOfReport></filerInfo></headerData><formData><coverPage>'
            '<reportCalendarOrQuarter>%s-%s-%s</reportCalendarOrQuarter><filingManager><name>%s</name>'
            '</filingManager><reportType>%s</reportType></coverPage></formData></edgarSubmission>' % (
                q[5:7], q[8:10], q[:4], q[5:7], q[8:10], q[:4], "INVENTED MGR", s["rtype"])).encode()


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


def edgar_pages(s):
    base = S.FOLDER.format(cik=int(s["mgr"]), nodash=s["accn"].replace("-", ""))
    return {base + "index.json": json.dumps({"directory": {"item": [{"name": "primary_doc.xml"},
                                                                    {"name": "infotable_x.xml"},
                                                                    {"name": s["accn"] + ".txt"}]}}).encode(),
            base + "primary_doc.xml": xml_primary(s), base + "infotable_x.xml": xml_info(s)}


SCR = tempfile.mkdtemp(prefix="deskfeed_")
SPECS[:] = []
one = fil(F, "9000161", Q, dict(mix(), twoclass=3e6), extra=[(CO["newOpt"]["cus"][0], "OPT", 9e6, "SH", "CALL"),
                                                            (CO["newPrn"]["cus"][0], "PRN", 9e6, "PRN", ""),
                                                            ("U00000099", "A & B CO", 2e6, "SH", "")])
spec_one = dict(SPECS[-1])
amd = fil(F, "9000161", Q, mix(), form="13F-HR/A", filed="2025-12-01")
nt = fil(F, "9000162", Q, {}, form="13F-NT", rtype="13F NOTICE")
big = fil(F, "9000163", Q, mix(), extra=[("U%08d" % k, "B", 1.0, "SH", "") for k in range(395)])
zp = os.path.join(SCR, "two.zip")
make_zip(SPECS, zp)
with zipfile.ZipFile(zp) as z:
    st = S.read_dataset(z)
by = {f.accn: f for f in S.filings_of(st)}
ds_one = by[spec_one["accn"]]
net = FakeNet(edgar_pages(spec_one))
ed = S.edgar_filing(net, spec_one["mgr"], spec_one["accn"], spec_one["filed"])
ed_one = S.filings_of(ed, "edgar")[0]
ok((ds_one.cik, ds_one.period, ds_one.filed, ds_one.ncusip, ds_one.kept) ==
   (ed_one.cik, ed_one.period, ed_one.filed, ed_one.ncusip, ed_one.kept), "same filing metadata from both sources")
ok(ds_one.cusips == ed_one.cusips and ds_one.names == ed_one.names and ds_one.values == ed_one.values,
   "same share rows from both sources")
ids_all = F.classify(INFO)
ok(F._Rows(ds_one, ids_all).book == F._Rows(ed_one, ids_all).book and F._Rows(ds_one, ids_all).book,
   "same book from both sources")
ok(len(ds_one.cusips) == 12 and CO["newOpt"]["cus"][0] not in ds_one.cusips, "store drops option / principal rows")
ok(by[amd.accn].form == "13F-HR/A" and by[amd.accn].cusips is None and by[nt.accn].rtype == "13F NOTICE",
   "amendments and notices kept as metadata only")
ok(not by[big.accn].kept and by[big.accn].ncusip == F.MAX_CUSIPS + 1 and abs(by[big.accn].total - 200e6 - 395) < 1e-6,
   "loose cut in the store (count stops at 401, total kept)")
prim_amend = dict(spec_one, rtype="13F HOLDINGS REPORT")
ok(S.parse_primary(xml_primary(prim_amend)) == (Q, "13F HOLDINGS REPORT"), "primary_doc period and report type")
idx = ("Form Type   Company Name    CIK   Date Filed  File Name\n" + "-" * 40 + "\n"
       "13F-HR      SOME FUND LLC   9000161   2025-11-14  edgar/data/9000161/0009990000-25-000777.txt\n"
       "13F-HR/A    SOME FUND LLC   9000161   2025-11-20  edgar/data/9000161/0009990000-25-000778.txt\n"
       "13F-HR      OTHER LP        9000999   2025-11-14  edgar/data/9000999/0009990000-25-000779.txt\n"
       "13F-HR      SOME FUND LLC   9000161   2025-08-30  edgar/data/9000161/0009990000-25-000780.txt\n")
ok(S.parse_form_index(idx, "2025-08-31", "2025-11-30", {"9000161"}) ==
   [("9000161", "0009990000-25-000777", "2025-11-14")], "form index: originals of candidates in the window")
ok(S.index_quarters("2025-08-31", "2026-01-31") == [(2025, 3), (2025, 4), (2026, 1)], "index quarters")
ok(S.gaps([["2024-03-01", "2024-05-31"], ["2024-06-01", "2024-08-31"]]) == 0 and
   S.gaps([["2024-03-01", "2024-05-31"], ["2024-09-01", "2024-11-30"]]) == 1, "gaps between windows")
print("3. two sources agree; store filters: OK")

# ------------------------------------------------------------------------------------------------- 4. end to end
SPECS[:] = []
_ACC[0] = 5000
E_FS = []
DS_END = "2025-08-31"
# eleven pickers: three IT specialists, eight mixed; everything up to 2025-06-30 in the data set, q from EDGAR
for j in range(11):
    mgr = "93%05d" % (j + 1)
    MGR_NAMES[mgr] = "ALPHA%02d PARTNERS" % j
    shape = (lambda q: mix(it=6, hc=2, en=2)) if j < 3 else (lambda q, j=j: mix(it=3, hc=4, en=3, off=j))
    E_FS += history(F, mgr, QS[:-1], shape)
    E_FS.append(fil(F, mgr, Q, dict(shape(Q), it_new=5e6, twoclass=3e6) if j < 3 else dict(shape(Q), hc_new=5e6)))
ds_specs = [s for s in SPECS if s["filed"] <= DS_END]
ed_specs = [s for s in SPECS if s["filed"] > DS_END]
ZIPNAME = "01jul2019-31aug2025_form13f.zip"
ZIPURL = "https://www.sec.gov/files/structureddata/data/form-13f-data-sets/" + ZIPNAME
zpath = os.path.join(SCR, ZIPNAME)
make_zip(ds_specs, zpath)
from triage.owners import LIST_13F  # noqa: E402
from qs.sec import TICKERS_URL, SUBMISSIONS_URL  # noqa: E402
pages = {LIST_13F[0]: ('<a href="/files/structureddata/data/form-13f-data-sets/%s">x</a>' % ZIPNAME).encode(),
         ZIPURL: lambda: open(zpath, "rb").read()}
tick_rows = []
FIGI = {}
for key, c in CO.items():
    t = "TK%s" % c["cik"][-4:]
    tick_rows.append([int(c["cik"]), c["name"].title(), t, "Nasdaq"])
    for cu in c["cus"]:
        FIGI[cu] = {"data": [{"ticker": t, "securityType": INFO[cu]["ty"], "marketSector": "Equity",
                              "name": c["name"]}]}
    pages[SUBMISSIONS_URL.format(cik=int(c["cik"]))] = json.dumps(
        {"sic": INFO[c["cus"][0]]["sic"] or "", "filings": {"recent": {"form": ["10-Q", "10-K" if INFO[c["cus"][0]]
                                                                                 ["k10"] else "8-K"]}}}).encode()
pages[TICKERS_URL] = json.dumps({"fields": ["cik", "name", "ticker", "exchange"], "data": tick_rows}).encode()
idx_lines = ["Form Type   Company Name   CIK   Date Filed   File Name", "-" * 60]
for s in ed_specs:
    idx_lines.append("%-10s  %s  %s  %s  edgar/data/%s/%s.txt" % (s["form"], MGR_NAMES[s["mgr"]], s["mgr"], s["filed"],
                                                                 s["mgr"], s["accn"]))
    pages.update(edgar_pages(s))
pages[S.FULL_INDEX.format(y=2025, q=3)] = "\n".join(idx_lines[:2]).encode()
pages[S.FULL_INDEX.format(y=2025, q=4)] = "\n".join(idx_lines).encode()

POSTS = []


def post_ok(body):
    POSTS.append(len(body))
    return [FIGI.get(j["idValue"], {"warning": "No identifier found."}) for j in body]


def post_refuse(body):
    return None


PANEL = {}
for key, c in CO.items():
    PANEL[c["cik"]] = {"mc": 5e9, "px": 50.0, "adv": 5e7, "sic": INFO[c["cus"][0]]["sic"], "tk": "X", "nm": c["name"],
                       "sym": "X"}


def set_root(d):
    RUN.ROOT = d
    RUN.STORE, RUN.EDGAR, RUN.IDS = os.path.join(d, "store"), os.path.join(d, "edgar"), os.path.join(d, "ids")
    RUN.OUT, RUN.WORK = os.path.join(d, "out"), os.path.join(d, "_work")


def run_feed(post, budget):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        st = RUN.feed(SCAN, net=FakeNet(pages), post=post, budget_min=budget, today="2025-12-02",
                      panel_loader=lambda scan: PANEL, batch=(100, 0.0), sleep=lambda s: None)
    return st, buf.getvalue()


SECRETS = set()
for c in CO.values():
    SECRETS.add(c["cik"])
    SECRETS.add(c["name"])
    SECRETS.add(c["name"].title())
    SECRETS.update(c["cus"])
SECRETS.update(MGR_NAMES.values())
SECRETS.update(m for m in MGR_NAMES)


def clean_text(t):
    return not [x for x in SECRETS if x in t]


d1 = os.path.join(SCR, "run1")
set_root(d1)
st0, log0 = run_feed(post_ok, 0)
ok(not st0["complete"] and any("data sets not read" in x for x in st0["info"]["missing"]), "zero budget: incomplete")
ok(not os.path.exists(os.path.join(RUN.OUT, "signals_%s.json.gz" % SCAN)), "incomplete: no signal written")
txt0 = RUN.status_text(st0)
ok("MISSING" in txt0 and clean_text(txt0) and clean_text(log0), "incomplete status says what is missing")
st1, log1 = run_feed(post_ok, 5)
ok(st1["complete"], "resumed run completes: %s" % st1["info"].get("missing"))
ok(st1["info"]["filings_edgar"] == 11 and st1["info"]["edgar_candidates"] == 11, "q's filings read from EDGAR")
sig = S.read_gz(os.path.join(RUN.OUT, "signals_%s.json.gz" % SCAN))
ok(sig["P2"] == F.P2_TEXT and sig["signals"][cik("it_new")]["P1"] == [1, 3, 3]
   and sig["signals"][cik("hc_new")]["P0"] == [1, 8, 8] and "P1" not in sig["signals"][cik("hc_new")],
   "signals of the end-to-end run")
man = json.load(open(os.path.join(RUN.OUT, "manifest_%s.json" % SCAN)))
ok(man["feed_sha256"] == RUN.sha256(SRC) and man["version"] == F.VERSION, "manifest carries the sha256 of feed.py")
txt1 = RUN.status_text(st1)
ok(clean_text(txt1) and clean_text(log1), "status and log hold no company, manager, CIK or CUSIP")
ok("under 10" in txt1 and "Information technology under 10" in txt1, "a sector with fewer than 10 pickers")
ok("| 2025-09-30 | 11 | 11 |" in txt1 and "- P2: cannot be computed" in txt1, "status table and P2 line")
ok("P1: panel 2, desk 2" in txt1, "desk counts in the status: %s" % [x for x in txt1.splitlines() if "P1:" in x])
n_posts = len(POSTS)
st2, _ = run_feed(post_ok, 5)
ok(st2["complete"] and len(POSTS) == n_posts and st2["counts"] == st1["counts"], "cached lookups are not repeated")
fc = I.Cache(os.path.join(RUN.IDS, "figi.jsonl"))
ok(all(e["d"] == "2025-12-02" for e in fc.d.values()) and fc.get(CO["it1"]["cus"][0])["ty"] == "Common Stock",
   "id cache entries carry their day")
fc.add([{"k": CO["it1"]["cus"][0], "d": "2026-01-01", "t": "OTHER", "ty": "Common Stock", "nm": "", "cik": "1"}])
ok(I.Cache(os.path.join(RUN.IDS, "figi.jsonl")).get(CO["it1"]["cus"][0])["cik"] == cik("it1"),
   "a CUSIP once matched keeps its company")
d2 = os.path.join(SCR, "run2")
set_root(d2)
st3, log3 = run_feed(post_refuse, 5)
ok(not st3["complete"] and any("CUSIPs still to look up" in x for x in st3["info"]["missing"]) and
   not os.path.exists(os.path.join(RUN.OUT, "signals_%s.json.gz" % SCAN)), "refused lookups: incomplete, no signal")
late = "01jan2024-31aug2025_form13f.zip"
pages_late = dict(pages)
pages_late[LIST_13F[0]] = ('<a href="/files/structureddata/data/form-13f-data-sets/%s">x</a>' % late).encode()
pages_late[ZIPURL.replace(ZIPNAME, late)] = pages[ZIPURL]
set_root(os.path.join(SCR, "run3"))
with contextlib.redirect_stdout(io.StringIO()):
    st4 = RUN.feed(SCAN, net=FakeNet(pages_late), post=post_ok, budget_min=5, today="2025-12-02",
                   panel_loader=lambda scan: PANEL, batch=(100, 0.0), sleep=lambda s: None)
ok(not st4["complete"] and any("reach back" in x for x in st4["info"]["missing"]),
   "data sets that do not reach back to the oldest quarter-end: incomplete")
e = RUN.clean_error("HTTP 403 for https://www.sec.gov/x/0000123456 CUSIP Q00001A10 holder ACME FUND LP failed")
ok("123456" not in e and "Q00001A10" not in e and "ACME" not in e and "sec.gov" not in e, "error text cleaned")
ok(RUN.last_month_end("2025-12-02") == "2025-11-30" and RUN.last_month_end("2026-03-01") == "2026-02-28",
   "default scan = last month-end")
print("4. end to end (fake SEC and OpenFIGI): OK")

# ------------------------------------------------------------------------------------------------- 5. mutants
MUTANTS = [
    ("home sector reads later quarters (look-ahead)", "for p in earlier[-NEARLIER:]:", "for p in passes[-NEARLIER:]:"),
    ("home sector reads quarters after q, not q", "for p in earlier[-NEARLIER:]:",
     "for p in [x for x in passes if x != q][-NEARLIER:]:"),
    ("q counted among the earlier quarters", "earlier = [p for p in passes if p < q]",
     "earlier = [p for p in passes if p <= q]"),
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
    ("amendment used", '(f.form or "").strip().upper() == ORIGINAL', '(f.form or "").strip().upper().startswith(ORIGINAL)'),
    ("notice used", 'and "NOTICE" not in (f.rtype or "").upper()', ""),
    ("last filing by date", "if k not in best or (f.filed, f.accn) < (best[k].filed, best[k].accn):",
     "if k not in best or (f.filed, f.accn) > (best[k].filed, best[k].accn):"),
    ("filing after the scan used", "or f.filed > scan or", "or"),
    ("exits without the picker condition", "if q in pk and not flag[prevq] and old.value > 0:",
     "if not flag[prevq] and old.value > 0:"),
    ("P1 without the home-sector condition", '"inhome": bool(spec and home == sector)', '"inhome": bool(spec)'),
    ("5 stocks exclusive", "NMIN <= len(rows[q].book) <= NMAX", "NMIN < len(rows[q].book) <= NMAX"),
    ("150 stocks exclusive", "NMIN <= len(rows[q].book) <= NMAX", "NMIN <= len(rows[q].book) < NMAX"),
    ("$100 million exclusive", "and rows[q].value >= VMIN", "and rows[q].value > VMIN"),
    ("no filing before q needed", "if qadd(q, -1) not in fs or len(earlier) < NEARLIER:",
     "if len(earlier) < NEARLIER:"),
    ("7 earlier passes", "NEARLIER = 8", "NEARLIER = 7"),
    ("25 quarter-ends read", "HISTORY_Q = 24", "HISTORY_Q = 25"),
    ("put / call rows counted", 'and not (putcall or "").strip()', ""),
    ("principal amounts counted", '(shtype or "").strip().upper() == "SH"', '(shtype or "").strip().upper() in ("SH", "PRN")'),
    ("loose cut at 399", "MAX_CUSIPS = 400", "MAX_CUSIPS = 399"),
    ("held-before test (b) dropped", "or bool(src.c6_of[c] & other.c6)", "or False"),
    ("held-before test (c) dropped", "or bool(src.nm_of[c] & other.nm)", "or False"),
    ("held-before test (a) dropped", "return c in other.book or", "return"),
    ("depositary receipts counted", 'STOCK_TYPES = ("Common Stock", "REIT")', 'STOCK_TYPES = ("Common Stock", "REIT", "ADR")'),
    ("no 10-K needed", 'or not x.get("k10"):', ":"),
    ("share classes not added up", "self.book[c] = self.book.get(c, 0.0) + v * u", "self.book[c] = v * u"),
]
src = open(SRC).read()
tmp = tempfile.mkdtemp(prefix="deskmut_")
caught_n = 0
for k, (what, a, b) in enumerate(MUTANTS):
    ok(src.count(a) == 1, "mutation anchor not found once: " + what)
    path = os.path.join(tmp, "feed_mut%d.py" % k)
    with open(path, "w") as f_:
        f_.write(src.replace(a, b))
    spec = importlib.util.spec_from_file_location("desks.feed_mut%d" % k, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    caught = False
    for h in HAND:
        try:
            h(mod)
        except AssertionError:
            caught = True
            break
    caught_n += caught
    if not caught:
        print("   NOT CAUGHT: " + what)
ok(caught_n == len(MUTANTS), "mutants caught %d of %d" % (caught_n, len(MUTANTS)))
print("5. mutants caught %d of %d: OK" % (caught_n, len(MUTANTS)))
shutil.rmtree(SCR, ignore_errors=True)
shutil.rmtree(tmp, ignore_errors=True)
print("checks: %d (%.0f s)" % (NCHECK[0], time.time() - T0))
print("DESK FEED SMOKE OK")
