"""The comparison of each screen with its investor's own 13F filings (V04_REGISTRATION A22 item 7; descriptive: nothing
here can promote, change or drop a screen).

  python -m screens.filings [--budget MINUTES]      after `python -m screens.run picks` (needs cache/screens/out/marks.json.gz)

Writes cache/screens/out/filings.json.gz (the feed's block `filings`; it names companies, so it is only ever published
sealed) and cache/screens/out/filings_status.md (counts only). Public data: the SEC's company search, submissions
files and 13F-HR filings on EDGAR (SEC_USER_AGENT from the environment), OpenFIGI through desks/ids.py
(OPENFIGI_API_KEY optional), the triage panel and its returns. Small cache: cache/screens/filings/.

Rules (A22 item 7; choices numbered in docs/research/equity/screens_feed/FEED_AS_BUILT.md):
  filer      CIK resolved from the SEC (company search, then its submissions file): accepted only when exactly one
             company's SEC name equals the listed name word for word (legal-form words left out) and it files 13F-HR
  book       per period: the first original 13F-HR by filing day; a later 13F-HR/A RESTATEMENT replaces it, a NEW
             HOLDINGS amendment adds to it (in filing order); share rows only (put / call rows and principal amounts
             left out); VALUE x 1,000 for a filing filed before 2023-01-03 (desks.feed.unit); weight = value / book
  company    CUSIP -> company through desks/ids.py (a match under its name guard and a stock security type), by SEC
             number; others are 'outside'; positions are added up by company
  changes    against the period before: new (not held), added (shares +20% or more), cut (shares down, still held),
             sold (not held any more); purchases = new positions of at least 1% of the book
  marks      a purchase of period q is marked on the screen as it stood at the quarter-end scan of the period BEFORE q
             (the engine's own marks, written by screens.run.replay); catch rate = passes / purchases inside the
             screen's stock set, no rate under MIN_RATE; chance = the pass share of the stock set at each purchase's
             scan, averaged over the purchases inside
  lists      S = the screen's registered list (the replay); B = his new 1%+ purchases of a filing, from the first scan
             on or after its filing day to the first scan on or after the next filing's; O = the companies of S's paper
             portfolio that he holds in his latest filing filed on or before S's day, on S's dates; equal weight,
             before costs, open-to-open period returns of the triage (screens.run.replay's arithmetic)
  companies  (filings-1.0.4) the companies known to a block are the newest panel's; for the screens of screens/fin.py
             KEYS only (v_pil), also the financial rows fin.py kept for that panel's scan day (read only: fin.on_file;
             the panel's record wins). Every other screen's block is built exactly as before.
"""
import html as htmllib
import json
import os
import re
import sys
import time
from datetime import date

from qs.backtest_support import read_json, write_json
from qs.config import CACHE_DIR, ROOT

from . import fin

VERSION = "filings-1.0.4"
DATA = os.path.join(ROOT, "screens", "data")
FILERS_FILE = os.path.join(DATA, "filers.json")
CACHE = os.path.join(CACHE_DIR, "screens", "filings")
OUT = os.path.join(CACHE_DIR, "screens", "out")
ADDED, BUY_MIN, MIN_RATE = 0.20, 0.01, 20
LIVE_AFTER = "2026-12-29"             # a B list of a filing filed after this day, an O list of a live S list: live record
SPLITS = (2, 3, 4, 5, 10, 20)          # a share ratio within 2% of one of these (or of one over it): marked as a split
OLDEST_PAGE = "2023-01-01"            # submissions pages that end before this day are not read (the panel starts later)
SEARCH = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&company={q}&type=13F-HR&dateb=&owner=include&count=40"
SUBM = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
SUBM_FILE = "https://data.sec.gov/submissions/{name}"
FOLDER = "https://www.sec.gov/Archives/edgar/data/{cik}/{nodash}/"
LEGAL = {"llc", "lp", "l", "p", "inc", "ltd", "limited", "corp", "corporation", "co", "plc", "llp", "the"}
LIMITS = ["Filings come about 45 days after the quarter ends.",
          "A 13F filing shows US-listed long positions only: no shorts, no bonds, no positions abroad.",
          "Weights are against the filed book of shares; put and call rows are left out."]
LIMIT_FIRM = "This firm files one 13F for the whole firm, not for the investor's own fund alone."
LIMIT_BIG = "This filing is a book of about 900 names."
LIMIT_SPLIT = "Share counts are not adjusted for splits: a split can show as added or cut."
LIMIT_COMB = "A combination report holds only the part this filer reports; other managers report the rest."
LIMIT_DROP = "Some filings were left out (see the counts under 'dropped'): odd periods, amendments without a type, notices."
LIMIT_PARTIAL = "Not every holding could be matched to a company in this run: the catch rate is not shown."
LIMIT_UNREAD = "Some listed filings could not be read in this run: a quarter may be missing; the catch rate is not shown."


def log(*a):
    print(*a, flush=True)


def _r(v, n=4):
    return None if v is None else round(float(v), n)


# ------------------------------------------------------------------------------------------------- filers
def name_words(s):
    w = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower().replace("&", " ")).split()
    return tuple(x for x in w if x not in LEGAL)


def search_candidates(html):
    """[(cik, name shown)] of an EDGAR company-search answer: a list page, or the page of the one company found"""
    t = html.decode("utf-8", "replace") if isinstance(html, bytes) else (html or "")
    out = []
    for m in re.finditer(r'CIK=(\d{10})[^>]*>\s*\d{10}\s*</a>\s*</td>\s*<td[^>]*>([^<]+)', t):
        out.append((str(int(m.group(1))), htmllib.unescape(m.group(2)).strip()))     # "&amp;" -> "&" (filings-1.0.3)
    m = re.search(r'<span class="companyName">([^<]+)<acronym[^>]*>CIK</acronym>#:\s*<a[^>]*>(\d{10})', t)
    if m:
        out.append((str(int(m.group(2))), htmllib.unescape(m.group(1)).strip()))
    seen, res = set(), []
    for c, n in out:
        if c not in seen:
            seen.add(c)
            res.append((c, n))
    return res


def is_qend(p):
    return bool(re.fullmatch(r"\d{4}-(03-31|06-30|09-30|12-31)", p or ""))


def submissions(net, cik):
    """(SEC name, [{accn, form, filed, period}] of its 13F-HR and 13F-HR/A filings), or None when unreachable"""
    b = net.get(SUBM.format(cik=int(cik)))
    if not b:
        return None
    j = json.loads(b)
    parts = [(j.get("filings") or {}).get("recent") or {}]
    for extra in (j.get("filings") or {}).get("files") or []:
        if str(extra.get("filingTo") or "9999") < OLDEST_PAGE:
            continue                                    # older pages are not needed (the panel starts after)
        eb = net.get(SUBM_FILE.format(name=extra.get("name", "")))
        if eb:
            parts.append(json.loads(eb))
    fs = []
    for p in parts:
        for a, f, d, r in zip(p.get("accessionNumber") or [], p.get("form") or [], p.get("filingDate") or [],
                              p.get("reportDate") or []):
            if f in ("13F-HR", "13F-HR/A"):
                fs.append({"accn": a, "form": f, "filed": d, "period": r})
    return j.get("name") or "", sorted(fs, key=lambda x: (x["filed"], x["accn"]))


def resolve_filer(net, name):
    """{'name', 'cik', 'sec_name', 'status', 'why'}: resolved only when exactly one candidate's SEC name equals the
    listed name word for word (legal-form words left out) and it files 13F-HR; never a guess"""
    from urllib.parse import quote
    res = {"name": name, "cik": None, "sec_name": None, "status": "unresolved", "why": ""}
    page = net.get(SEARCH.format(q=quote(name)))
    if not page:
        res["why"] = "company search unreachable"
        return res
    want = name_words(name)
    allc = search_candidates(page)
    cands = [(c, n) for c, n in allc if name_words(n) == want]
    good = []
    for c, _n in cands:
        s = submissions(net, c)
        orig = [f for f in (s[1] if s else []) if f["form"] == "13F-HR"]
        if s and orig and name_words(s[0]) == want:
            last = max(orig, key=lambda f: (f["filed"], f["period"] or ""))
            good.append((c, s[0], last["filed"], max(f["period"] or "" for f in orig)))
    if len(good) == 1:
        res.update(cik=good[0][0], sec_name=good[0][1], status="resolved")
        return res
    if len(good) == 2:                  # two filers of one name: the one that filed a 13F-HR more recently,
        a, b = sorted(good, key=lambda g: g[2], reverse=True)   # unless both filed for the newest period
        res["why"] = "two filers of this name: CIK %s last 13F-HR filed %s, CIK %s last filed %s" % (a[0], a[2], b[0], b[2])
        if a[2] != b[2] and a[3] != b[3] and a[3] == max(a[3], b[3]):
            res.update(cik=a[0], sec_name=a[1], status="resolved")
        return res
    res["why"] = "search listed %d, same name %d, same name and files 13F-HR %d" % (len(allc), len(cands), len(good))
    return res


# ------------------------------------------------------------------------------------------------- one filing
def _strip(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def _txt(el, *names):
    for n in names:
        x = el.find(".//" + n)
        if x is not None and (x.text or "").strip():
            return x.text.strip()
    return ""


def _f(s):
    try:
        return float(str(s).replace(",", ""))
    except ValueError:
        return 0.0


def parse_cover(b):
    """{'period', 'rtype', 'amend' ('' / 'RESTATEMENT' / 'NEW HOLDINGS')} of primary_doc.xml"""
    import xml.etree.ElementTree as ET
    from desks.sec13f import parse_primary
    per, rtype, _tot = parse_primary(b)
    x = _strip(ET.fromstring(b))
    amend = ""
    if _txt(x, "isAmendment").lower() in ("true", "y", "1"):
        amend = _txt(x, "amendmentType").upper()
    return {"period": per, "rtype": rtype, "amend": amend}


def parse_table(b):
    """[[cusip, issuer name, VALUE as filed, shares, SH/PRN, put/call]] of an information table, or None"""
    import xml.etree.ElementTree as ET
    x = _strip(ET.fromstring(b))
    rows = list(x.iter("infoTable"))
    if not rows and x.tag != "informationTable":
        return None
    return [[_txt(t, "cusip").upper(), _txt(t, "nameOfIssuer"), _f(_txt(t, "value")), _f(_txt(t, "sshPrnamt")),
             _txt(t, "sshPrnamtType").upper(), _txt(t, "putCall")] for t in rows]


def read_filing(net, cik, accn, cache_dir=None, allow_net=True):
    """{'period', 'rtype', 'amend', 'rows'} of one filing (cached once read), or None when it cannot be read now;
    allow_net False (the time budget has ended): only the cache is read"""
    from desks.sec13f import folder_names
    cache_dir = cache_dir or os.path.join(CACHE, "acc")
    path = os.path.join(cache_dir, "%s.json.gz" % accn)
    got = read_json(path)
    if got:
        return got
    if not allow_net:
        return None
    base = FOLDER.format(cik=int(cik), nodash=accn.replace("-", ""))
    names = folder_names(net.get(base + "index.json") or b"")
    if not names:
        return None
    xmls = [n for n in names if n.lower().endswith(".xml")]
    prim = next((n for n in xmls if n.lower() == "primary_doc.xml"), None)
    pb = net.get(base + prim) if prim else None
    if not pb:
        return None
    try:
        cov = parse_cover(pb)
    except Exception:  # noqa: BLE001 - a cover page that cannot be read: tried again next run
        return None
    table = None
    for n in xmls:
        if n == prim:
            continue
        b = net.get(base + n)
        if b:
            try:
                table = parse_table(b)
            except Exception:  # noqa: BLE001
                table = None
        if table is not None:
            break
    if table is None:
        return None
    cov["rows"] = table
    os.makedirs(cache_dir, exist_ok=True)
    write_json(path, cov)
    return cov


# ------------------------------------------------------------------------------------------------- books
def unit(filed):
    from desks.feed import unit as u
    return u(filed)


def share_rows(rows, filed):
    """[(cusip, issuer name, value in dollars, shares)]: share rows only, no put / call"""
    k = unit(filed)
    return [(r[0], r[1], r[2] * k, r[3]) for r in rows if (r[4] or "SH") == "SH" and not (r[5] or "").strip()]


def books(filings, counts=None):
    """filings: [{accn, form, filed, period, rtype, amend, rows}] of one filer -> {period: book}; book = {'filed' (the
    original's filing day), 'accn', 'orig' (rows of the original), 'amends' [[filed, type, rows]], 'rows' (with every
    amendment applied), 'amended' (n), 'last_amended' (filing day or None), 'kind' ('holdings' / 'combination' /
    'restatement')}. Rows = (cusip, name, value $, shares). Rules: a period that is empty or not a quarter-end is left
    out; a notice holds no book; the first original by filing day is the book; a 13F-HR/A RESTATEMENT replaces it,
    NEW HOLDINGS adds to it, in filing order; an amendment without a type is left out; a RESTATEMENT of a period
    without an original (e.g. after a notice) is the book; NEW HOLDINGS without an original is left out. Every
    filing left out is counted in `counts`."""
    cnt = counts if counts is not None else {}
    bump = lambda k: cnt.__setitem__(k, cnt.get(k, 0) + 1)          # noqa: E731
    out = {}
    for f in sorted(filings, key=lambda x: (x["filed"], x["accn"])):
        per = f.get("period")
        if not is_qend(per):
            bump("odd_period")
            continue
        rt = (f.get("rtype") or "").upper()
        if "NOTICE" in rt:
            bump("notice")
            continue
        rows = share_rows(f["rows"], f["filed"])
        kind = "combination" if "COMBINATION" in rt else "holdings"
        if f["form"] == "13F-HR":
            if per in out:
                bump("second_original")
                continue
            if kind == "combination":
                bump("combination")
            out[per] = {"filed": f["filed"], "accn": f["accn"], "orig": rows, "amends": [], "rows": list(rows),
                        "amended": 0, "last_amended": None, "kind": kind}
            continue
        typ = (f.get("amend") or "").upper()
        if typ not in ("RESTATEMENT", "NEW HOLDINGS"):
            bump("amend_untyped")
            continue
        b = out.get(per)
        if b is None:
            if typ == "RESTATEMENT":
                bump("restatement_as_book")
                out[per] = {"filed": f["filed"], "accn": f["accn"], "orig": rows, "amends": [], "rows": list(rows),
                            "amended": 0, "last_amended": None, "kind": "restatement"}
            else:
                bump("new_holdings_alone")
            continue
        b["amends"].append([f["filed"], typ, rows])
        b["rows"] = list(rows) if typ == "RESTATEMENT" else b["rows"] + list(rows)
        b["amended"] += 1
        b["last_amended"] = f["filed"]
    return out


def book_asof(b, day):
    """the book as it was known on `day`: the original plus only the amendments filed on or before `day`"""
    rows = list(b.get("orig", b["rows"]))
    for filed, typ, ar in b.get("amends") or []:
        if filed <= day:
            rows = list(ar) if typ == "RESTATEMENT" else rows + list(ar)
    return dict(b, rows=rows)


def is_split(ratio):
    if not ratio or ratio <= 0:
        return False
    for k in SPLITS:
        for t in (k, 1.0 / k):
            if abs(ratio / t - 1) <= 0.02:
                return True
    return False


def holdings(book, cmap):
    """{key: {'c', 'cusips', 'n', 'value', 'shares', 'w'}}: positions added up by company (key = SEC number) or, for a
    position matched to no company, by CUSIP ('cusip:...'); w = share of the book's value"""
    tot = sum(r[2] for r in book["rows"]) or 0.0
    out = {}
    for cu, nm, v, sh in book["rows"]:
        c = cmap.get(cu)
        k = c if c else "cusip:" + cu
        h = out.setdefault(k, {"c": c, "cusips": [], "n": nm, "value": 0.0, "shares": 0.0})
        if cu not in h["cusips"]:
            h["cusips"].append(cu)
        h["value"] += v
        h["shares"] += sh
    for h in out.values():
        h["w"] = h["value"] / tot if tot > 0 else 0.0
    return out


def changes(prev, cur):
    """{'new', 'added', 'cut', 'sold'}: lists of (key, holding, shares ratio or None)"""
    res = {"new": [], "added": [], "cut": [], "sold": []}
    for k, h in cur.items():
        p = prev.get(k)
        if p is None:
            res["new"].append((k, h, None))
            continue
        ratio = (h["shares"] / p["shares"]) if p["shares"] > 0 else None
        if ratio is not None and ratio >= 1 + ADDED:
            res["added"].append((k, h, ratio))
        elif ratio is not None and ratio < 1:
            res["cut"].append((k, h, ratio))
    for k, p in prev.items():
        if k not in cur:
            res["sold"].append((k, p, 0.0))
    return res


def purchases(prev, cur):
    return [(k, h) for k, h, _r in changes(prev, cur)["new"] if h["w"] >= BUY_MIN]


def prev_period(p):
    y, m = int(p[:4]), int(p[5:7]) - 3
    if m <= 0:
        y, m = y - 1, m + 12
    return "%04d-%02d-%02d" % (y, m, {3: 31, 6: 30, 9: 30, 12: 31}[m])


def qscan(period, qscans):
    """the quarter-end scan of the panel in the period's month, or None"""
    return next((s for s in qscans if s[:7] == period[:7]), None)


# ------------------------------------------------------------------------------------------------- lists
def held_return(ciks, span, period):
    """equal-weight return over the scans of `span` (screens.run.replay's arithmetic); None for an empty list"""
    if not ciks:
        return None
    tot = 0.0
    for c in ciks:
        w = 1.0
        for s in span:
            v = period(s).get(c)
            if v is None:
                break
            w *= 1 + v[0]
        tot += w
    return tot / len(ciks) - 1


def span_of(scans, start, end, period):
    """(span, through): scans s with start <= s < end that have a return file; through = the scan after the last"""
    span = [s for s in scans if s >= start and (end is None or s < end) and period(s)]
    if not span:
        return [], None
    j = scans.index(span[-1])
    return span, (scans[j + 1] if j + 1 < len(scans) else None)


def first_on_or_after(scans, day):
    return next((s for s in scans if s >= day), None)


# ------------------------------------------------------------------------------------------------- one screen
def screen_block(inv, filer_rows, bks, cmap, marks, out, scans, period, info, ticker_of, coverage=None, dropped=None):
    """the block of one screen (shape: FEED_AS_BUILT.md). bks = the investor's books (all amendments; the lists B and
    O rebuild each book as known on their start day); marks = the engine's marks {scan: {cik: [house, fails, rank]}}"""
    qscans = sorted(marks)
    pers = sorted(bks)
    cov = dict(coverage or {})
    partial = bool(cov.get("due") or cov.get("stop") or cov.get("budget_ended") or cov.get("tickers") is False
                   or cov.get("unread"))
    cov["partial"] = partial
    held_n = (out or {}).get("held")                   # the replay's own portfolio rule (PORTFOLIO_N); None = whole list
    blk = {"investor": inv["investor"], "filers": filer_rows, "latest": None, "book": None, "holdings": None,
           "changes": None, "purchases": [], "catch": None, "held_today": {}, "lists": {"S": [], "B": [], "O": []},
           "coverage": cov, "dropped": dict(dropped or {}),
           "limits": list(LIMITS) + ([LIMIT_FIRM] if inv.get("firm_wide") else []) + ([LIMIT_BIG] if inv.get("big_book") else [])
           + [LIMIT_SPLIT]}
    if any(v for k, v in (dropped or {}).items() if k != "combination"):
        blk["limits"].append(LIMIT_DROP)
    if (dropped or {}).get("combination"):
        blk["limits"].append(LIMIT_COMB)
    if partial:
        blk["limits"].append(LIMIT_UNREAD if cov.get("unread") else LIMIT_PARTIAL)

    def s_members(d):
        mrk = marks.get(d) or {}
        return sorted(c for c, v in mrk.items() if not v[0] and not v[1] and v[2] and (not held_n or v[2] <= held_n))
    rq = ((out or {}).get("replay") or {}).get("quarters") or []
    for q in rq:                                   # S: the registered list (the replay)
        blk["lists"]["S"].append({"from": q["from"], "to": q["to"], "through": q["through"], "n": q["n"], "ret": q["picks"],
                                  "live": bool(q.get("live")), "members": s_members(q["from"]) if q["from"] in marks else None})
    if not pers:
        blk["limits"].append("No 13F filing could be read for this investor.")
        return blk
    H = {p: holdings(bks[p], cmap) for p in pers}

    def row(h, ratio, scan):
        c = h["c"]
        m = (marks.get(scan) or {}).get(c) if (scan and c) else None
        inf = info.get(c) or {}
        inside = bool(m and not m[0])
        r = {"c": c, "t": inf.get("t") or ticker_of(h["cusips"][0]), "n": inf.get("n") or h["n"],
             "sector": inf.get("sector"), "weight": _r(h["w"], 5), "shares_change": _r(ratio, 4),
             "inside": inside, "pass": int(not m[1]) if inside else None, "fails": list(m[1]) if inside else None}
        if ratio is not None and ratio > 0 and ratio != 1:
            r["split"] = is_split(ratio)
        return r
    last = pers[-1]
    b, hl = bks[last], H[last]
    tot = sum(r[2] for r in b["rows"])
    lscan = qscan(last, qscans)
    blk["latest"] = {"period": last, "filed": b["filed"], "amendments": b["amended"], "last_amended": b.get("last_amended"),
                     "kind": b.get("kind", "holdings"), "scan": lscan}
    blk["book"] = {"positions": len(hl), "value": _r(tot, 0),
                   "matched_share": _r(sum(h["value"] for h in hl.values() if h["c"]) / tot, 4) if tot else None,
                   "panel_share": _r(sum(h["value"] for h in hl.values() if h["c"] and h["c"] in info) / tot, 4) if tot else None}
    hrows = sorted(([dict(row(h, None, lscan), shares=_r(h["shares"], 0))] for h in hl.values()), key=lambda x: -(x[0]["weight"] or 0))
    hrows = [x[0] for x in hrows]
    for x in hrows:
        x.pop("shares_change", None)
    blk["holdings"] = {"period": last, "scan": lscan, "positions": len(hrows),
                       "weight_sum": _r(sum(x["weight"] or 0 for x in hrows), 5), "rows": hrows}
    pp = prev_period(last)
    if pp in H:
        ch = changes(H[pp], hl)
        sc = qscan(pp, qscans)
        blk["changes"] = {"period": last, "against": pp, "scan": sc}
        for g in ("new", "added", "cut", "sold"):
            blk["changes"][g] = sorted((row(h, r_, sc) for _k, h, r_ in ch[g]), key=lambda x: -(x["weight"] or 0))
    n_in = n_pass = n_out = n_noscan = 0
    chance, quarters = [], []
    for p in pers:                                 # purchases, marked at the scan of the period before
        pp = prev_period(p)
        if pp not in H:
            continue
        sc = qscan(pp, qscans)
        buys = purchases(H[pp], H[p])
        if sc is None:
            n_noscan += len(buys)
            continue
        quarters.append(p)
        el = [v for v in marks[sc].values() if not v[0]]
        share = (sum(1 for v in el if not v[1]) / len(el)) if el else None
        for _k, h in sorted(buys, key=lambda kh: -kh[1]["w"]):
            r = row(h, None, sc)
            r.update(q=p, filed=bks[p]["filed"], scan=sc)
            blk["purchases"].append(r)
            if r["inside"]:
                n_in += 1
                n_pass += r["pass"]
                if share is not None:
                    chance.append(share)
            else:
                n_out += 1
    why = None
    if n_in < MIN_RATE:
        why = "fewer than %d purchases inside the stock set" % MIN_RATE
    elif partial:
        why = ("not every listed filing could be read in this run" if cov.get("unread")
               else "not every holding could be matched to a company in this run")
    blk["catch"] = {"quarters": quarters, "purchases": n_in + n_out, "inside": n_in, "passed": n_pass,
                    "outside": n_out, "no_scan": n_noscan, "min": MIN_RATE,
                    "rate": _r(n_pass / n_in, 4) if why is None else None,
                    "chance": _r(sum(chance) / len(chance), 4) if (why is None and chance) else None, "why_none": why}
    for co in (out or {}).get("companies") or []:  # today's passers: held or not in the latest filing
        if co.get("rank"):
            h = hl.get(str(co["c"]))
            blk["held_today"][str(co["c"])] = _r(h["w"], 5) if h else 0
    for q in rq:                                   # O: S's paper portfolio held in his latest filing known on S's day
        d = q["from"]
        known = [p for p in pers if bks[p]["filed"] <= d]
        if not known or d not in marks:
            continue
        hk = holdings(book_asof(bks[known[-1]], d), cmap)
        o = [c for c in s_members(d) if c in hk]
        span, through = span_of(scans, d, q["to"], period)
        blk["lists"]["O"].append({"from": d, "to": q["to"], "through": through, "filing": known[-1], "n": len(o),
                                  "members": o, "live": bool(q.get("live")),
                                  "ret": _r(held_return(o, span, period)) if span else None})
    for i, p in enumerate(pers):                   # B: each filing's new 1%+ purchases, filing day to the next filing's
        pp = prev_period(p)
        if pp not in H:
            continue
        start = first_on_or_after(scans, bks[p]["filed"])
        nxt = pers[i + 1] if i + 1 < len(pers) else None
        end = first_on_or_after(scans, bks[nxt]["filed"]) if nxt else None
        day = start or bks[p]["filed"]
        bp, bc = holdings(book_asof(bks[pp], day), cmap), holdings(book_asof(bks[p], day), cmap)
        cands = sorted(h["c"] for _k, h in purchases(bp, bc) if h["c"])
        if start:                                  # in the panel at the start scan (it has a return then), whatever
            buys = [c for c in cands if period(start).get(c) is not None]     # the latest panel holds
        else:
            buys = cands
        span, through = span_of(scans, start, end, period) if start else ([], None)
        blk["lists"]["B"].append({"filing": p, "filed": bks[p]["filed"], "from": start, "to": end, "through": through,
                                  "n": len(buys), "members": buys, "live": bks[p]["filed"] > LIVE_AFTER,
                                  "ret": _r(held_return(buys, span, period)) if span else None})
    return blk


# ------------------------------------------------------------------------------------------------- the run
def run(net, figi_post, today, budget_s=900, keys=None):
    """({screen key: block}, status counts); keys = the screens to build (default: those with picks output)"""
    from desks import ids as I
    from desks.feed import STOCK_TYPES
    from screens import base, run as R
    from triage import panel as PN
    from triage import paths as P
    deadline = time.time() + budget_s
    cfg = json.load(open(FILERS_FILE, encoding="utf-8"))["investors"]
    outs = {m.KEY: read_json(os.path.join(OUT, "%s.json.gz" % m.KEY)) for m in R.SCREENS}
    marks = read_json(os.path.join(OUT, "marks.json.gz")) or {}
    keys = keys or [k for k, v in outs.items() if v]
    scans = PN.months()
    rets = {}

    def period(s):
        if s not in rets:
            rets[s] = read_json(os.path.join(P.RETURNS, "%s.json.gz" % s)) or {}
        return rets[s]
    os.makedirs(CACHE, exist_ok=True)
    fpath = os.path.join(CACHE, "filers.json")
    fcache = read_json(fpath) or {}
    resolved = {}
    for inv in cfg.values():                       # filers: resolved from the SEC (kept for the day)
        for fe in inv["filers"]:
            r = fcache.get(fe["name"])
            if not r or r.get("day") != today or r.get("v") != VERSION:   # resolved again each day and on a new rule
                r = dict(resolve_filer(net, fe["name"]), day=today, v=VERSION)
                fcache[fe["name"]] = r
            resolved[fe["name"]] = r
    write_json(fpath, fcache)
    need = {ik: inv for ik, inv in cfg.items() if any(k in keys for k in inv["screens"])}
    not_running = sorted(k for inv in cfg.values() for k in inv["screens"] if k not in keys)   # named, not running: skipped
    qs_ = sorted({s for m in marks.values() for s in m})
    lo = prev_period(qs_[0]) if qs_ else "2024-01-01"
    per_inv, cusips, issuer, budget_ended = {}, set(), {}, False
    for ik, inv in need.items():
        merged, frows, dropped = {}, [], {}
        for fe in inv["filers"]:
            r = resolved[fe["name"]]
            row = {"name": fe["name"], "sec_name": r.get("sec_name"), "cik": r.get("cik"), "status": r["status"],
                   "why": r.get("why") or None, "periods": [], "books": {}, "listed": 0, "read": 0, "unread": 0}
            frows.append(row)
            if r["status"] != "resolved":
                continue
            sub = submissions(net, r["cik"])
            fl = [f for f in (sub[1] if sub else []) if (f["period"] or "9999") >= lo]   # an empty period is read and counted
            got, unread = [], 0
            for f in fl:
                net_ok = time.time() <= deadline            # the budget stops network reads only: the cache is still read
                x = read_filing(net, r["cik"], f["accn"], allow_net=net_ok)
                if x:
                    got.append(dict(f, rtype=x["rtype"], amend=x["amend"], rows=x["rows"], period=x["period"] or f["period"]))
                else:
                    unread += 1
                    budget_ended = budget_ended or not net_ok
            bk = books(got, dropped)
            row.update(listed=len(fl), read=len(got), unread=unread, periods=sorted(bk),
                       books={p: {"filed": b["filed"], "amendments": b["amended"], "last_amended": b["last_amended"],
                                  "kind": b["kind"]} for p, b in sorted(bk.items())})
            for p, b in bk.items():                # a period comes from the first filer of the list that filed for it
                merged.setdefault(p, b)
        for b in merged.values():
            for cu, nm, _v, _s in b["rows"]:
                cusips.add(cu)
                issuer.setdefault(cu, set()).add(nm)
        per_inv[ik] = (merged, frows, dropped)
    cache = I.Cache(os.path.join(CACHE, "figi.jsonl"))     # CUSIP -> company: desks/ids.py with its own rules
    due, why, treach = 0, None, None
    if cusips:
        tickers = I.ticker_map(net)
        treach = tickers is not None
        tickers = tickers or {}
        key_ = bool(os.environ.get("OPENFIGI_API_KEY", "").strip())
        try:
            due = I.resolve_figi(sorted(cusips), cache, figi_post, tickers, today, deadline,
                                 batch=(100, 0.25) if key_ else (10, 2.5), issuer={c: sorted(v) for c, v in issuer.items()})
        except Exception as e:  # noqa: BLE001 - the look-ups end; what is cached is used
            why = type(e).__name__
    cmap, tick = {}, {}
    for cu in cusips:
        e = cache.get(cu) or {}
        tick[cu] = e.get("t") or ""
        if I.matched(e) and e.get("ty") in STOCK_TYPES:
            cmap[cu] = str(e["cik"])
    pan = PN.load(scans[-1]) if scans else {}
    info = {str(c): {"t": v.get("tk"), "n": v.get("nm"), "sector": base.sector_of(v.get("sic"))}
            for c, v in ((pan or {}).get("companies") or {}).items()}
    fscan = (pan or {}).get("d")
    finrows = fin.on_file(fscan) if any(k in fin.KEYS for k in keys) else None     # read only; never built here
    info_fin = dict({str(c): {"t": v.get("tk"), "n": v.get("nm"), "sector": base.sector_of(v.get("sic"))}
                     for c, v in (finrows or {}).items()}, **info)                    # the panel's record wins
    res = {}
    for ik, inv in need.items():                   # one investor's books, a block for each of his screens
        merged, frows, dropped = per_inv[ik]
        hc = {cu for b in merged.values() for cu, _n, _v, _s in b["rows"]}
        cov = {"cusips": len(hc), "matched": sum(1 for cu in hc if cu in cmap), "due": sum(1 for cu in hc if cache.due(cu, today)),
               "stop": why, "budget_ended": budget_ended, "tickers": treach, "unread": sum(r["unread"] for r in frows)}
        for k in inv["screens"]:
            if k in keys:
                res[k] = screen_block(inv, frows, merged, cmap, marks.get(k) or {}, outs.get(k), scans, period,
                                      info_fin if k in fin.KEYS else info, lambda cu: tick.get(cu, ""), cov, dropped)
    st = {"not_running": not_running, "filers": [{"name": fe["name"], "sec_name": resolved[fe["name"]].get("sec_name"),
                      "cik": resolved[fe["name"]].get("cik"), "status": resolved[fe["name"]]["status"],
                      "why": resolved[fe["name"]].get("why")} for inv in cfg.values() for fe in inv["filers"]],
          "read": [{"name": r["name"], "listed": r["listed"], "read": r["read"], "unread": r["unread"], "periods": len(r["periods"])}
                   for _m, rows, _d in per_inv.values() for r in rows],
          "dropped": {ik: d for ik, (_m, _r, d) in per_inv.items() if d},
          "cusips": len(cusips), "matched": len(cmap), "due": due, "stop": why, "budget_ended": budget_ended,
          "tickers": treach, "screens": {},
          "fin": {"version": fin.VERSION, "scan": fscan, "keys": [k for k in keys if k in fin.KEYS],
                  "on_file": finrows is not None, "rows": len(finrows or {}), "added": len(set(info_fin) - set(info))}}
    for k, blk in res.items():
        st["screens"][k] = {"quarters": len((blk["catch"] or {}).get("quarters") or []),
                            "positions": (blk["book"] or {}).get("positions"),
                            "matched_share": (blk["book"] or {}).get("matched_share"),
                            "purchases": (blk["catch"] or {}).get("purchases"), "inside": (blk["catch"] or {}).get("inside"),
                            "partial": blk["coverage"]["partial"], "latest": (blk["latest"] or {}).get("period")}
    return res, st


def status_lines(st):
    """counts only: public filer names, counts of filings, quarters, positions; no catch rate, no pass, no company"""
    L = ["## 13F comparison (%s)" % VERSION]
    for f in st["filers"]:
        L.append("- filer %s: %s%s" % (f["name"], ("CIK %s, SEC name %s" % (f["cik"], f["sec_name"])) if f["status"] == "resolved"
                                         else "UNRESOLVED", (" (%s)" % f["why"]) if f.get("why") else ""))
    for r in st["read"]:
        L.append("- read %s: filings listed %d, read %d, not readable now %d, periods %d" % (
            r["name"], r["listed"], r["read"], r.get("unread", 0), r["periods"]))
    if st.get("not_running"):
        L.append("screens named in filers.json that do not run: %d (skipped)" % len(st["not_running"]))
    for ik, d in sorted((st.get("dropped") or {}).items()):
        L.append("- left out or handled by rule (%s): %s" % (ik, ", ".join("%s %d" % kv for kv in sorted(d.items()))))
    L.append("CUSIPs %d, matched to a company %d, look-ups still due %d%s%s%s" % (
        st["cusips"], st["matched"], st["due"], (", look-ups ended by %s" % st["stop"]) if st.get("stop") else "",
        ", THE TIME BUDGET ENDED BEFORE EVERY FILING WAS READ" if st.get("budget_ended") else "",
        ", ticker map NOT reachable" if st.get("tickers") is False else ""))
    fr = st.get("fin") or {}
    if fr.get("keys"):
        L.append(("financial rows for %s (%s, scan %s): %d on file, %d not in the panel" % (
            ", ".join(fr["keys"]), fr["version"], fr["scan"], fr["rows"], fr["added"])) if fr.get("on_file") else
            "financial rows for %s: none on file for scan %s; the panel's companies only" % (", ".join(fr["keys"]), fr["scan"]))
    for k, s in st["screens"].items():
        L.append("- %s: latest filing %s, quarters judged %d, positions %s, matched share %s, purchases counted %s, "
                 "inside the stock set %s%s" % (k, s["latest"], s["quarters"], s["positions"], s["matched_share"],
                                                s["purchases"], s["inside"], ", PARTIAL" if s.get("partial") else ""))
    return L


def main(argv):
    from desks.ids import openfigi_post
    from desks.run import SecNet
    budget = int(float(argv[argv.index("--budget") + 1]) * 60) if "--budget" in argv else 900
    res, st = run(SecNet(), openfigi_post, date.today().isoformat(), budget)
    write_json(os.path.join(OUT, "filings.json.gz"), res)
    text = "\n".join(status_lines(st)) + "\n"
    with open(os.path.join(OUT, "filings_status.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
