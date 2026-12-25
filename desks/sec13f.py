"""SEC Form 13F data sets and EDGAR filings -> the compact store of books (PURCHASE_FEED_SPEC_v1.md section 2).

Data set (one ZIP per filing window; tables SUBMISSION, COVERPAGE, INFOTABLE, tab-separated): read by streaming.
  SUBMISSION + COVERPAGE: every 13F submission (form, report type, filer CIK, period, filing date) -> 'subs'
  INFOTABLE pass 1: per original (feed.is_original), distinct CUSIPs among share rows (feed.share_row), counted only
    up to MAX_CUSIPS + 1 (a filing beyond that is not kept, feed.loose_keep, and its CUSIP set is dropped at once, so
    memory stays bounded by about MAX_CUSIPS x filers), and the sum of share-row VALUE
  INFOTABLE pass 2: the share rows of the kept originals only -> 'rows'
  -> store/<data set>.json.gz {"url", "span", "subs": [[accn, cik, period, filed, form, rtype, ncusip, total,
     kept]], "rows": {accn: [[cusip, issuer name, VALUE as filed], ...]}}
EDGAR (filing days after the newest data set's window): the quarterly form index (full-index/YYYY/QTRn/form.idx),
  then for each 13F-HR of a candidate manager its folder index, primary_doc.xml (period, report type) and its
  information table XML -> edgar/<accn>.json.gz in the same layout (one sub).
Both give feed.Filing objects with the same fields (tested: the same filing from both sources gives the same book).

Network: every call goes through `net.get(url) -> bytes or None` (None = not found); tests pass a fake.
"""
import gzip
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
import zipfile

from qs.holders import _table, guessed_links
from triage.owners import LIST_13F, ZIP13F, _abs, _iso, span_13f

from . import feed as F

FULL_INDEX = "https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx"
FOLDER = "https://www.sec.gov/Archives/edgar/data/{cik}/{nodash}/"
UNREADABLE = {"subs": [], "rows": {}, "unreadable": True}     # folder read, no information table (spec 10.7, 13.13 (a))


# ------------------------------------------------------------------------------------------------- files
def write_gz(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(obj, f, separators=(",", ":"))
    os.replace(tmp, path)


def read_gz(path):
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError, EOFError):
        return None


# ------------------------------------------------------------------------------------------------- data sets
def list_datasets(net, today):
    """[(url, [first, last filing day])] of the SEC's 13F data sets, oldest window first"""
    for u in LIST_13F:
        page = net.get(u)
        if page:
            got = sorted({_abs(h) for h in ZIP13F.findall(page.decode("utf-8", "replace"))})
            got = [(x, span_13f(x)) for x in got if span_13f(x)]
            if got:
                return sorted(got, key=lambda x: x[1])
    got = [(u, span_13f(u)) for u, _, _ in guessed_links(today) if span_13f(u)]
    return sorted(set((u, tuple(s)) for u, s in got), key=lambda x: x[1])


def needed(links, lo, scan):
    """data sets whose filing window can hold filings for periods lo.. and starts on or before the scan"""
    return [(u, list(s)) for u, s in links if s[1] >= lo and s[0] <= scan]


def gaps(spans):
    """number of breaks between consecutive filing windows (a missing data set)"""
    from datetime import date, timedelta
    n, last = 0, None
    for a, b in sorted(spans):
        if last is not None and date.fromisoformat(a) > date.fromisoformat(last) + timedelta(days=1):
            n += 1
        last = b if last is None or b > last else last
    return n


def read_dataset(zf):
    """store dict of one data set ZIP (an open zipfile.ZipFile); two streamed passes over INFOTABLE"""
    subs = {}
    for r in _table(zf, "SUBMISSION"):
        form = (r.get("SUBMISSIONTYPE") or "").strip().upper()
        if not form.startswith("13F"):
            continue
        subs[r["ACCESSION_NUMBER"].strip()] = [str(r.get("CIK") or "").strip().lstrip("0"),
                                               _iso(r.get("PERIODOFREPORT")), _iso(r.get("FILING_DATE")), form, ""]
    for r in _table(zf, "COVERPAGE"):
        a = (r.get("ACCESSION_NUMBER") or "").strip()
        if a in subs:
            subs[a][4] = (r.get("REPORTTYPE") or "").strip().upper()
    orig = {a for a, s in subs.items() if F.is_original(F.Filing(a, s[0], s[1], s[2], s[3], s[4], None, None, None,
                                                                  0, 0.0, False))}
    seen, total, big = {a: set() for a in orig}, {a: 0.0 for a in orig}, set()
    for r in _table(zf, "INFOTABLE"):
        a = (r.get("ACCESSION_NUMBER") or "").strip()
        if a not in total or not F.share_row(r.get("SSHPRNAMTTYPE"), r.get("PUTCALL")):
            continue
        total[a] += _num(r.get("VALUE"))
        if a in big:
            continue
        s = seen[a]
        s.add(sys.intern((r.get("CUSIP") or "").strip().upper()))
        if not F.loose_keep(len(s)):
            big.add(a)
            seen[a] = None
    ncu = {a: (len(s) if s is not None else F.MAX_CUSIPS + 1) for a, s in seen.items()}
    keep = {a for a in orig if F.loose_keep(ncu[a])}
    del seen
    rows = {a: [] for a in keep}
    for r in _table(zf, "INFOTABLE"):
        a = (r.get("ACCESSION_NUMBER") or "").strip()
        if a in rows and F.share_row(r.get("SSHPRNAMTTYPE"), r.get("PUTCALL")):
            rows[a].append([(r.get("CUSIP") or "").strip().upper(), (r.get("NAMEOFISSUER") or "").strip(),
                            _num(r.get("VALUE"))])
    out = []
    for a, (cik, per, fd, form, rt) in sorted(subs.items()):
        out.append([a, cik, per, fd, form, rt, ncu.get(a, 0), total.get(a, 0.0), a in keep])
    return {"subs": out, "rows": rows}


def _num(s):
    try:
        return float(str(s).replace(",", "").strip() or 0)
    except ValueError:
        return 0.0


def filings_of(store, src="ds"):
    """[feed.Filing] of a store dict (data set or EDGAR)"""
    out, rows = [], store.get("rows") or {}
    for a, cik, per, fd, form, rt, ncu, tot, kept in store.get("subs") or []:
        rr = rows.get(a) if kept else None
        cu = [sys.intern(x[0]) for x in rr] if rr is not None else None
        nm = [sys.intern(x[1]) for x in rr] if rr is not None else None
        va = [float(x[2]) for x in rr] if rr is not None else None
        out.append(F.Filing(a, cik, per, fd, form, rt, cu, nm, va, ncu, tot, bool(kept and rr is not None), src))
    return out


def update_store(net, sets, store_dir, deadline, log, work_dir):
    """read every data set of `sets` not yet in store_dir (oldest first) until the deadline; returns the number read"""
    n = 0
    for url, span in sets:
        out = os.path.join(store_dir, store_name(url))
        if os.path.exists(out):
            continue
        if time.time() > deadline:
            break
        blob = net.get(url)
        if not blob:
            log("  data set window %s..%s: not available" % tuple(span))
            continue
        os.makedirs(work_dir, exist_ok=True)
        tmp = os.path.join(work_dir, "_cur.zip")
        with open(tmp, "wb") as fh:
            fh.write(blob)
        del blob
        with zipfile.ZipFile(tmp) as zf:
            st = read_dataset(zf)
        os.remove(tmp)
        st.update({"url": url, "span": list(span)})
        write_gz(out, st)
        n += 1
        log("  data set window %s..%s: %d submissions, %d kept books" % (span[0], span[1], len(st["subs"]),
                                                                        len(st["rows"])))
    return n


def store_name(url):
    return url.rsplit("/", 1)[-1].lower().replace(".zip", ".json.gz")


# ------------------------------------------------------------------------------------------------- EDGAR
def index_quarters(d0, d1):
    """calendar quarters (y, q) whose days lie in (d0, d1]"""
    out = []
    y, q = int(d0[:4]), (int(d0[5:7]) - 1) // 3 + 1
    while (y, q) <= (int(d1[:4]), (int(d1[5:7]) - 1) // 3 + 1):
        out.append((y, q))
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)
    return out


def parse_form_index(text, d0, d1, ciks):
    """[(cik, accn, filed)] of 13F-HR lines filed in (d0, d1] by a manager in ciks"""
    out = []
    for line in text.splitlines():
        p = line.split()
        if len(p) < 4 or p[0] != F.ORIGINAL:
            continue
        cik, fd, fn = p[-3].lstrip("0"), p[-2], p[-1]
        if re.fullmatch(r"\d{8}", fd):
            fd = "%s-%s-%s" % (fd[:4], fd[4:6], fd[6:])
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fd) or not (d0 < fd <= d1) or cik not in ciks:
            continue
        accn = fn.rsplit("/", 1)[-1].replace(".txt", "")
        out.append((cik, accn, fd))
    return out


def _strip(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def _find(el, *names):
    for n in names:
        x = el.find(".//" + n)
        if x is not None and (x.text or "").strip():
            return x.text.strip()
    return ""


def parse_primary(b):
    """(period 'YYYY-MM-DD', report type, tableEntryTotal or None) of primary_doc.xml"""
    x = _strip(ET.fromstring(b))
    per = _find(x, "periodOfReport", "reportCalendarOrQuarter")
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", per)          # EDGAR writes MM-DD-YYYY
    tot = _find(x, "tableEntryTotal")
    try:
        tot = int(float(tot)) if tot else None
    except ValueError:
        tot = None
    return ("%s-%s-%s" % (m.group(3), m.group(1), m.group(2)) if m else _iso(per)), _find(x, "reportType").upper(), tot


def parse_infotable(b):
    """[(cusip, issuer name, VALUE, SSHPRNAMTTYPE, PUTCALL)] of an information table XML, or None when the file holds
    no information table (no informationTable root and no infoTable element)"""
    x = _strip(ET.fromstring(b))
    rows = list(x.iter("infoTable"))
    if not rows and x.tag != "informationTable":
        return None
    return [(_find(t, "cusip"), _find(t, "nameOfIssuer"), _num(_find(t, "value")), _find(t, "sshPrnamtType"),
             _find(t, "putCall")) for t in rows]


def folder_names(idx):
    """spec 13.13 (a): the file names of a folder index, or None when the answer is no folder index (a folder index is
    a JSON object whose directory.item is a list with at least one entry, every entry an object with a name)"""
    try:
        j = json.loads(idx)
    except (ValueError, TypeError):
        return None
    d = j.get("directory") if isinstance(j, dict) else None
    items = d.get("item") if isinstance(d, dict) else None
    if not isinstance(items, list) or not items:
        return None
    if not all(isinstance(i, dict) and isinstance(i.get("name"), str) and i["name"] for i in items):
        return None
    return [i["name"] for i in items]


def edgar_filing(net, cik, accn, filed):
    """store dict of one EDGAR 13F-HR filing; UNREADABLE ("folder read, no table", no reason word) only after a folder
    index and a cover page that gives a period of report were read (spec 13.13 (a)), when the folder holds no file that
    could be the table, no file of it is an information table, or the table has no row while the cover page reports
    rows; for any other failure the reason (a string), tried again at the next run (update_edgar stores it as not
    readable after FAIL_RUNS days, spec 13.5)"""
    base = FOLDER.format(cik=int(cik), nodash=accn.replace("-", ""))
    idx = net.get(base + "index.json")
    if not idx:
        return "index unreachable"
    names = folder_names(idx)
    if names is None:
        return "index not readable"                      # any answer that is no folder index (13.13 (a))
    xmls = [n for n in names if n.lower().endswith(".xml")]
    prim = next((n for n in xmls if n.lower() == "primary_doc.xml"), None)
    if not prim:
        return "no cover page"
    pb = net.get(base + prim)
    if not pb:
        return "cover page unreachable"
    try:
        per, rtype, total = parse_primary(pb)
    except ET.ParseError:
        return "cover page not readable"
    if not per:
        return "cover page not readable"                 # a cover page that gives no period of report (13.13 (a))
    if not [n for n in xmls if n != prim]:
        return UNREADABLE                                # the folder holds no file that could be the table
    table = None
    for n in xmls:
        if n == prim:
            continue
        b = net.get(base + n)
        if not b:
            return "table unreachable"
        try:
            table = parse_infotable(b)
        except ET.ParseError:
            return "table not readable"
        if table is not None:
            break
    if table is None or (not table and (total or 0) > 0):
        return UNREADABLE
    f = F.Filing.make(accn, cik, per, filed, F.ORIGINAL, rtype, table, src="edgar")
    rows = {accn: [[c, n, v] for c, n, v in zip(f.cusips, f.names, f.values)]} if f.kept else {}
    return {"subs": [[accn, f.cik, f.period, filed, f.form, f.rtype, f.ncusip, f.total, f.kept]], "rows": rows}


FAIL_RUNS = 3                        # a failed read on three days: stored as not readable (spec 13.5)
OUTAGE_MIN = 4                       # outage rule: at least 4 first-time tries, more than half unreachable
FAULT_MAX, FAULT_SHARE = 25, 0.02    # limit for stored records without a table (spec 13.11 (a), 13.13 (b))


def fault_record(st):
    """a stored record without a table, with or without a reason word (spec 13.13 (b)): counted by the limit of
    13.11 (a) and tried again at each later run (13.13 (c))"""
    return bool((st or {}).get("unreadable"))


def fault_over(n, listed):
    """True when more than FAULT_MAX filings AND more than FAULT_SHARE of those listed are stored without a table: the
    scan is incomplete (spec 13.11 (a), 13.13 (b))"""
    return n > FAULT_MAX and n > FAULT_SHARE * listed


def _read(net, cik, accn, fd):
    try:
        return edgar_filing(net, cik, accn, fd)
    except Exception:                                    # noqa: BLE001 - any error of one filing (spec 13.5 (c))
        return "read error"


def update_edgar(net, d0, d1, ciks, have, edgar_dir, deadline, log, today, stats=None):
    """read the 13F-HR filings of managers in ciks filed in (d0, d1] that are not in a data set (have = accession
    numbers already known); returns (listed, read now, still to read). Spec 13.5: (a) a failed read counts once a day,
    whatever its reason; on the FAIL_RUNS-th day with a failure the filing is stored as not readable with the latest
    reason; (b) outage rule on filings tried for the first time in this run only: at least OUTAGE_MIN first-time tries
    and more than half of them unreachable = no unreachable failure of the run is counted; (c) any error while one
    filing is read = 'read error'. Spec 13.13 (c), in place of 13.5 (d): every stored record without a table of a
    listed filing, with or without a reason word, is tried again once at each later run inside the budget, after every
    first-time read of the run (so retries cannot use the budget ahead of new filings); a try that
    gives a table replaces the record; a try that fails or finds no table leaves the record as it is and counts
    nothing. stats (a dict, optional) gets "retried" and "retry_table" of this run."""
    todo = []
    for y, q in index_quarters(d0, d1):
        b = net.get(FULL_INDEX.format(y=y, q=q))
        if b is None:
            return None
        todo += parse_form_index(b.decode("latin-1"), d0, d1, ciks)
    fpath = os.path.join(edgar_dir, "_fails.json.gz")
    fails = read_gz(fpath) or {}
    listed, done, left = len(todo), 0, 0
    failed, first_tried, first_unreach = [], 0, 0
    retried, retry_table, tried, retry = 0, 0, set(), []
    for cik, accn, fd in todo:
        if accn in have:
            continue
        path = os.path.join(edgar_dir, accn + ".json.gz")
        if os.path.exists(path):
            retry.append((cik, accn, fd, path))          # tried again after the first-time reads (re-read S5)
            continue
        if time.time() > deadline:
            left += 1
            continue
        first = accn not in fails
        st = _read(net, cik, accn, fd)
        if first:
            first_tried += 1
        if isinstance(st, str):
            failed.append((accn, fd, st))
            first_unreach += first and st.endswith("unreachable")
            continue
        if st.get("unreadable"):
            st = dict(st, filed=fd)
        write_gz(path, st)
        tried.add(accn)                                  # stored in this run: tried again only at a later run
        fails.pop(accn, None)
        done += 1
    for cik, accn, fd, path in retry:                    # 13.13 (c), after every first-time read of the run
        old = read_gz(path) or {}
        if fault_record(old) and accn not in tried and time.time() <= deadline:
            tried.add(accn)                              # 13.13 (c): one try a record a run
            retried += 1
            st = _read(net, cik, accn, fd)
            if not isinstance(st, str) and not st.get("unreadable"):
                write_gz(path, st)                       # it gives a table: the filing replaces the record
                retry_table += 1
                done += 1
    outage = first_tried >= OUTAGE_MIN and first_unreach * 2 > first_tried
    for accn, fd, why in failed:
        old = fails.get(accn)
        if outage and why.endswith("unreachable"):
            fails[accn] = [why, old[1] if old else 0, old[2] if old else ""]   # tried, not counted
            left += 1
            continue
        if old and old[2:] == [today] and old[1] > 0:
            fails[accn] = [why, old[1], today]           # counted today already; the latest reason is kept
            left += 1
            continue
        n = (old[1] + 1) if old else 1
        if n >= FAIL_RUNS:
            write_gz(os.path.join(edgar_dir, accn + ".json.gz"), dict(UNREADABLE, filed=fd, why=why))
            fails.pop(accn, None)
            done += 1
        else:
            fails[accn] = [why, n, today]
            left += 1
    fails = {a: v for a, v in fails.items() if a not in have}          # pruned only of filings a data set holds (13.11 (b))
    if fails or os.path.exists(fpath):
        write_gz(fpath, fails)
    if stats is not None:
        stats["retried"], stats["retry_table"] = retried, retry_table
    log("  EDGAR: %d filings listed, %d read now, %d still to read; records without a table tried again %d, gave a "
        "table %d" % (listed, done, left, retried, retry_table))
    return listed, done, left
