"""Live purchase feed: the registered rules (PURCHASE_FEED_SPEC_v1.md sections 3 and 4; SYSTEM_REGISTRATION_v1.md 4a).

Pure functions on plain Python structures: no network, no file reading. The sha256 of this file goes into the feed's
manifest and into the registry entry of each P signal (spec section 6).

Inputs of compute():
  filings  [Filing]: every 13F submission known (originals, amendments, notices), each with its filer CIK (the
           manager), period, filing date, form and report type; the share rows of a kept original (CUSIP, issuer
           name, VALUE as filed).
  ids      {cusip: (company cik, sector)} for the CUSIPs that are stocks (classify()).
  scan     'YYYY-MM-DD', the month-end scan date t: only filings dated on or before t are used.

The rules, in the order they are applied:
  original     form 13F-HR, not a notice; one per manager and calendar quarter-end: the first by filing date (ties
               by accession number); amendments, notices and a second original are never used
  share row    SSHPRNAMTTYPE 'SH' and an empty PUTCALL
  loose cut    a filing with more than MAX_CUSIPS distinct CUSIPs among its share rows is not kept (before matching)
  unit         VALUE x 1,000 for a filing dated before DOLLARS_FROM (by FILING date)
  unit flag    a book whose share value is UNIT_FLAG times or more above or below its reference (unit_ref, spec
               10.2) is left out (not a pass, no events at that q, not an earlier book for exits)
  stock        OpenFIGI type 'Common Stock' or 'REIT', matched to a company with a sector in screens/ver.py
               broad_sector and a 10-K filed; rows of one company are added up
  pass         NMIN..NMAX stocks and VMIN dollars or more (inclusive)
  picker at q  pass at q, an original filed for q-1 (whatever it held), NEARLIER passes in the HISTORY_Q
               quarter-ends before q (fixed by q: the same at every scan; READ_Q + 1 quarter-ends are read, events
               for q from Q - EVENT_Q to Q; amendment 1 of the spec, section 10.1)
  home sector  largest mean sector share over the NEARLIER most recent of those passes; ties alphabetical;
               specialist when that share >= SPEC
  NEW1         weight >= W1 at q, not held at q-1 (three tests of spec 4.2); exit: weight >= W1 at q-1, not held at q,
               the manager a picker at q
  timing       on at month-end scans from q+START_M to q+START_M+RUN_M-1 (RUN24_M for the 24-month forms); a filing
               dated after the scan of q+START_M starts at the first month-end on or after its filing date
"""
from collections import defaultdict
from functools import lru_cache

from qs.holders import _norm_name
from screens.ver import broad_sector

VERSION = "feed-1.3.1"
NMIN, NMAX = 5, 150
VMIN = 1e8
NEARLIER = 8
W1 = 0.01
SPEC = 0.50
HISTORY_Q = 24                     # quarter-ends before q in which the 8 earlier passes and the home sector count
READ_Q = 32                        # quarter-ends read before the scan's newest quarter-end Q (and Q itself)
EVENT_Q = 8                        # events for q from Q - EVENT_Q to Q
CAND_MIN = 6                       # NEARLIER - 2 passing quarter-ends in the data sets: read from EDGAR
REF_N, REF_MIN = 5, 3              # unit flag: median of the 5 nearest earlier books, at least 3
UNIT_FLAG = 300
DOLLARS_FROM = "2023-01-03"
MAX_CUSIPS = 400
START_M = 2
RUN_M = 12
RUN24_M = 24
TOO_FEW = 10
ORIGINAL = "13F-HR"
STOCK_TYPES = ("Common Stock", "REIT")
SIGNALS = ("P0", "P1", "X0", "X1", "P0_24", "P1_24")
P2_TEXT = "cannot be computed"
_clean = lru_cache(maxsize=1 << 20)(_norm_name)          # the pipeline's own name cleaning (qs/holders.py), memoised
QEND = ("03-31", "06-30", "09-30", "12-31")


# ------------------------------------------------------------------------------------------------- dates
def mi(d):
    """month index of 'YYYY-MM-DD'"""
    return int(d[:4]) * 12 + int(d[5:7]) - 1


def month_end(m):
    y, mo = divmod(m, 12)
    mo += 1
    last = 31 if mo in (1, 3, 5, 7, 8, 10, 12) else 30 if mo != 2 else (29 if (y % 4 == 0 and y % 100) or y % 400 == 0
                                                                          else 28)
    return "%04d-%02d-%02d" % (y, mo, last)


def is_qend(d):
    return bool(d) and len(d) == 10 and d[5:] in QEND


def qadd(q, k):
    return month_end(mi(q) + 3 * k)


def qend_on_or_before(d):
    m = mi(d)
    q = m - (m % 12 + 1) % 3                       # the latest month 3, 6, 9 or 12 not after d's month
    e = month_end(q)
    return e if e <= d else month_end(q - 3)


# ------------------------------------------------------------------------------------------------- filings
def share_row(shtype, putcall):
    return (shtype or "").strip().upper() == "SH" and not (putcall or "").strip()


class Filing:
    """One 13F submission. Rows are kept only for a kept original (loose cut passed)."""
    __slots__ = ("accn", "cik", "period", "filed", "form", "rtype", "cusips", "names", "values", "ncusip", "total",
                 "kept", "src")

    def __init__(self, accn, cik, period, filed, form, rtype, cusips, names, values, ncusip, total, kept, src="ds"):
        self.accn, self.cik, self.period, self.filed, self.form, self.rtype = accn, str(cik), period, filed, form, rtype
        self.cusips, self.names, self.values = cusips, names, values
        self.ncusip, self.total, self.kept, self.src = ncusip, total, kept, src

    @classmethod
    def make(cls, accn, cik, period, filed, form=ORIGINAL, rtype="13F HOLDINGS REPORT", rows=(), src="ds"):
        """rows: (cusip, issuer name, VALUE as filed, SSHPRNAMTTYPE, PUTCALL); only share rows are kept"""
        cu, nm, va = [], [], []
        for r in rows:
            if not share_row(r[3], r[4]):
                continue
            cu.append((r[0] or "").strip().upper())
            nm.append(r[1] or "")
            va.append(float(r[2] or 0))
        n = len(set(cu))
        kept = loose_keep(n)
        return cls(accn, cik, period, filed, form, rtype, cu if kept else None, nm if kept else None,
                   va if kept else None, n, sum(va), kept, src)


def loose_keep(ncusip):
    return ncusip <= MAX_CUSIPS


def is_original(f):
    return (f.form or "").strip().upper() == ORIGINAL and "NOTICE" not in (f.rtype or "").upper()


def select(filings, scan):
    """{(manager, period): Filing} - the first original by filing date, filed on or before the scan"""
    best = {}
    for f in filings:
        if not is_original(f) or not f.filed or f.filed > scan or not is_qend(f.period):
            continue
        k = (f.cik, f.period)
        if k not in best or (f.filed, f.accn) < (best[k].filed, best[k].accn):
            best[k] = f
    return best


def unit(filed):
    return 1000.0 if filed < DOLLARS_FROM else 1.0


def _median(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2.0


def unit_ref(q, tot):
    """reference size of the book at q: median dollar size (all share rows) of the REF_N nearest earlier books inside
    the HISTORY_Q quarter-ends before q (at least REF_MIN); with fewer, the REF_N nearest books on either side (at
    least REF_MIN); else None (no flag)"""
    lo = qadd(q, -HISTORY_Q)
    early = sorted((p for p in tot if lo <= p < q and tot[p] > 0), reverse=True)[:REF_N]
    if len(early) >= REF_MIN:
        return _median([tot[p] for p in early])
    near = sorted((p for p in tot if p != q and tot[p] > 0), key=lambda p: (abs(mi(p) - mi(q)), p))[:REF_N]
    return _median([tot[p] for p in near]) if len(near) >= REF_MIN else None


def flagged(tot, ref):
    """True when the book is UNIT_FLAG times or more above or below its reference"""
    if ref is None or tot <= 0:
        return False
    return tot >= UNIT_FLAG * ref or ref >= UNIT_FLAG * tot


# ------------------------------------------------------------------------------------------------- stocks
def classify(info):
    """{cusip: (company, sector)} for stock CUSIPs. info = {cusip: {'ty': OpenFIGI security type, 'cik': company
    CIK or None, 'sic': SIC code, 'k10': True when the company has filed a 10-K}}"""
    out = {}
    for cu, x in info.items():
        if (x.get("ty") or "") not in STOCK_TYPES or not x.get("cik") or not x.get("k10"):
            continue
        sec = broad_sector(x.get("sic"))
        if sec is None:
            continue
        out[cu] = (str(x["cik"]), sec)
    return out


class _Rows:
    """Per kept filing: book {company: dollars}, all CUSIP-6 and cleaned names, and those of each company"""
    __slots__ = ("book", "c6", "nm", "c6_of", "nm_of", "value")

    def __init__(self, f, ids):
        u = unit(f.filed)
        self.book, self.c6, self.nm = {}, set(), set()
        self.c6_of, self.nm_of = defaultdict(set), defaultdict(set)
        for cu, name, v in zip(f.cusips, f.names, f.values):
            n = _clean(name)
            self.c6.add(cu[:6])
            if n:
                self.nm.add(n)
            hit = ids.get(cu)
            if hit:
                c = hit[0]
                self.book[c] = self.book.get(c, 0.0) + v * u
                self.c6_of[c].add(cu[:6])
                if n:
                    self.nm_of[c].add(n)
        self.value = sum(self.book.values())


def holds(other, src, c):
    """Does filing `other` hold company c, whose rows are taken from filing `src`: (a) a row of `other` matches c,
    (b) a row of `other` has the CUSIP-6 of a row of c in `src`, (c) the same cleaned issuer name"""
    return c in other.book or bool(src.c6_of[c] & other.c6) or bool(src.nm_of[c] & other.nm)


# ------------------------------------------------------------------------------------------------- the feed
def runs(q, filed, scan, months):
    """True when an event of quarter-end q filed on `filed` is on at the month-end scan `scan`"""
    start = max(mi(q) + START_M, mi(filed))
    return start <= mi(scan) <= mi(q) + START_M + months - 1


def manager_books(fs, ids):
    """one manager's selected filings {q: Filing} -> (rows {q: _Rows} of kept filings, unit flag {q: bool}, passes [q])"""
    qs = sorted(fs)
    tot = {q: fs[q].total * unit(fs[q].filed) for q in qs}
    rows = {q: _Rows(fs[q], ids) for q in qs if fs[q].kept}
    flag = {q: flagged(tot[q], unit_ref(q, tot)) for q in qs}
    passes = [q for q in qs if q in rows and not flag[q] and NMIN <= len(rows[q].book) <= NMAX
              and rows[q].value >= VMIN]
    return rows, flag, passes


def earlier_passes(passes, q):
    """passes inside the HISTORY_Q quarter-ends before q (q itself never)"""
    lo = qadd(q, -HISTORY_Q)
    return [p for p in passes if lo <= p < q]


def window(scan):
    """(newest quarter-end on or before the scan, oldest quarter-end read)"""
    Q = qend_on_or_before(scan)
    return Q, qadd(Q, -READ_Q)


def pass_counts(filings, ids, scan):
    """{manager: passing quarter-ends} inside the scan's window (used to pick the managers read from EDGAR)"""
    Q, lo = window(scan)
    by_m = defaultdict(dict)
    for (cik, per), f in select(filings, scan).items():
        if lo <= per <= Q:
            by_m[cik][per] = f
    return {cik: len(manager_books(fs, ids)[2]) for cik, fs in by_m.items()}


def compute(filings, ids, scan):
    Q, lo = window(scan)
    qev = qadd(Q, -EVENT_Q)
    sel = {k: f for k, f in select(filings, scan).items() if lo <= k[1] <= Q}
    sec_of = {c: s for c, s in ids.values()}
    by_m = defaultdict(dict)
    for (cik, per), f in sel.items():
        by_m[cik][per] = f
    pickers, events = [], []
    flags, untestable, grey = [], 0, 0
    books_q = defaultdict(lambda: [0, 0, 0.0, 0.0])          # q -> kept filings, passes, matched $, share-row $
    for cik in sorted(by_m):
        fs = by_m[cik]
        qs = sorted(fs)
        rows, flag, passes = manager_books(fs, ids)
        for q in qs:
            if flag[q]:
                flags.append(q)
            if q not in rows:
                continue
            b = books_q[q]
            b[0] += 1
            b[2] += rows[q].value
            b[3] += fs[q].total * unit(fs[q].filed)
        for q in passes:
            books_q[q][1] += 1
            grey += fs[q].ncusip > NMAX
        pk = {}
        for q in passes:
            if q < qev:
                continue
            earlier = earlier_passes(passes, q)
            if qadd(q, -1) not in fs or len(earlier) < NEARLIER:
                continue
            shares = defaultdict(float)
            for p in earlier[-NEARLIER:]:
                V = rows[p].value
                for c, v in rows[p].book.items():
                    shares[sec_of[c]] += v / V
            for s in shares:
                shares[s] = round(shares[s] / NEARLIER, 12)
            home = min(shares, key=lambda s: (-shares[s], s))
            spec = shares[home] >= SPEC
            pk[q] = (home, spec)
            pickers.append({"mgr": cik, "q": q, "n": len(rows[q].book), "value": rows[q].value, "home": home,
                            "share": shares[home], "spec": spec, "filed": fs[q].filed})
        for q in qs:
            prevq = qadd(q, -1)
            if q < qev or q not in rows or prevq not in fs:
                continue
            if prevq not in rows:
                untestable += q in pk
                continue
            cur, old = rows[q], rows[prevq]
            home, spec = pk.get(q, (None, False))
            if q in pk:                                       # NEW1 needs a picker at q (not only a kept book)
                for c, v in cur.book.items():
                    if round(v / cur.value, 12) >= W1 and not holds(old, cur, c):
                        events.append(_event(cik, q, c, v / cur.value, "new1", fs[q].filed, spec, home, sec_of[c]))
            if q in pk and not flag[prevq] and old.value > 0:  # exits need a picker at q
                for c, v in old.book.items():
                    if round(v / old.value, 12) >= W1 and not holds(cur, old, c):
                        events.append(_event(cik, q, c, v / old.value, "exit", fs[q].filed, spec, home, sec_of[c]))
    sig = signals(events, scan)
    return {"version": VERSION, "scan": scan, "Q": Q, "lo": lo, "selected": sel, "pickers": pickers,
            "events": events, "signals": sig, "flags": flags, "untestable": untestable, "grey": grey,
            "books_q": dict(books_q)}


def _event(mgr, q, c, w, kind, filed, spec, home, sector):
    return {"mgr": mgr, "q": q, "company": c, "w": w, "kind": kind, "filed": filed, "spec": spec, "home": home,
            "sector": sector, "inhome": bool(spec and home == sector)}


def signals(events, scan):
    """{company: {signal: [value, events, distinct pickers]}} at the scan; only companies with a running event"""
    acc = defaultdict(lambda: defaultdict(lambda: [0, set()]))
    for e in events:
        tests = (("P0", e["kind"] == "new1", RUN_M), ("P1", e["kind"] == "new1" and e["inhome"], RUN_M),
                 ("X0", e["kind"] == "exit", RUN_M), ("X1", e["kind"] == "exit" and e["inhome"], RUN_M),
                 ("P0_24", e["kind"] == "new1", RUN24_M), ("P1_24", e["kind"] == "new1" and e["inhome"], RUN24_M))
        for name, cond, months in tests:
            if cond and runs(e["q"], e["filed"], scan, months):
                a = acc[e["company"]][name]
                a[0] += 1
                a[1].add(e["mgr"])
    return {c: {s: [1, a[0], len(a[1])] for s, a in d.items()} for c, d in acc.items()}


# ------------------------------------------------------------------------------------------------- counts
def counts(res, panel=(), desk=()):
    """Counts only (no company, no manager): per quarter and for the scan"""
    panel, desk = set(map(str, panel)), set(map(str, desk))
    perq = defaultdict(lambda: {"filings": 0, "kept": 0, "passes": 0, "pickers": 0, "specialists": 0, "new1": 0,
                                "exits": 0, "matched": None})
    for (_cik, q), _f in res["selected"].items():
        perq[q]["filings"] += 1
    for q, (k, p, mv, tv) in res["books_q"].items():
        perq[q]["kept"], perq[q]["passes"] = k, p
        perq[q]["matched"] = round(mv / tv, 4) if tv else None
    for p in res["pickers"]:
        perq[p["q"]]["pickers"] += 1
        perq[p["q"]]["specialists"] += p["spec"]
    for e in res["events"]:
        perq[e["q"]]["new1" if e["kind"] == "new1" else "exits"] += 1
    latest = max((p["q"] for p in res["pickers"]), default=None)
    home = defaultdict(int)
    for p in res["pickers"]:
        if p["q"] == latest:
            home[p["home"]] += 1
    scan = {}
    for s in SIGNALS:
        on = {c for c, d in res["signals"].items() if s in d}
        scan[s] = {"panel": len(on & panel), "desk": len(on & desk), "all": len(on)}
    return {"version": VERSION, "scan": res["scan"], "Q": res["Q"], "lo": res["lo"],
            "per_quarter": {q: perq[q] for q in sorted(perq)}, "home_quarter": latest,
            "home": {s: (n if n >= TOO_FEW else "under %d" % TOO_FEW) for s, n in sorted(home.items())},
            "grey": res["grey"], "unit_flags": len(res["flags"]), "untestable": res["untestable"],
            "signals": scan, "P2": P2_TEXT}
