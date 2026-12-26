"""One company's SEC files for the judgment round (registration section 22.2 to 22.6; judge-1.0.0).

  SecFacts(cache_dir, min_fetched)   company-facts file and submissions file of a company, kept in a cache folder
  .facts(cik)                        the facts in the stored shape of qs.extract.facts_subset (10-Q facts since 2000)
  .company_data(cik, scan)           (subset cut to 'filed before the scan day', CompanyData) or (None, None)
  .submissions(cik)                  the submissions file
  .filings(cik, since)               [(form, filing date, accession, primary document, report date)]; older pages
                                     of the submissions file are read when the recent block does not reach `since`
  .name_on(cik, scan)                the company's name as the SEC had it on the scan day
  .doc_bytes(cik, accn, doc)         the raw bytes of a filed document (cached for good: a filed document never changes)
  quarters(sub, cd)                  the three-month quarter figures, oldest first

A cached company-facts or submissions file is used only when it was fetched on or after `min_fetched` (an ISO day):
the pack builder asks for files fetched after the scan day, the scorer for files fetched today. So a file fetched
before a filing or a correction is never read in its place.

"Before the scan day" is strict here and everywhere: filed < scan day."""
import gzip
import json
import os
from datetime import date, datetime, timezone

QUARTERLY_SINCE = "2000-01-01"


def _d(s):
    return date.fromisoformat(s[:10])


def _now_day():
    return datetime.now(timezone.utc).date().isoformat()


class SecFacts:
    def __init__(self, cache_dir, min_fetched=None, client=None):
        self.dir = cache_dir
        self.min_fetched = min_fetched or _now_day()
        self._client = client
        self._mem = {}

    # ------------------------------------------------------------------------------------------- fetching
    def client(self):
        if self._client is None:
            from qs.config import load_config
            from qs.sec import SECClient
            # SCREENER_FIXTURES: a folder of saved SEC answers instead of the network (tests only; as screener.py)
            self._client = SECClient(load_config()["user_agent"], per_sec=4,
                                     fixtures_dir=os.environ.get("SCREENER_FIXTURES") or None)
        return self._client

    def _cached(self, kind, cik, url):
        key = (kind, int(cik))
        if key in self._mem:
            return self._mem[key]
        path = os.path.join(self.dir, kind, "%d.json.gz" % int(cik))
        obj = None
        if os.path.exists(path):
            try:
                with gzip.open(path, "rt", encoding="utf-8") as f:
                    w = json.load(f)
                if (w.get("fetched") or "") >= self.min_fetched:
                    obj = w["body"]
            except (OSError, ValueError, KeyError):
                obj = None
        if obj is None:
            body = self.client().get_json(url)
            if kind == "facts":
                from qs.extract import facts_subset
                body = facts_subset(body, quarterly_since=QUARTERLY_SINCE)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            tmp = path + ".tmp"
            with gzip.open(tmp, "wt", encoding="utf-8") as f:
                json.dump({"fetched": _now_day(), "body": body}, f)
            os.replace(tmp, path)
            obj = body
        self._mem[key] = obj
        return obj

    def facts(self, cik):
        from qs.sec import FACTS_URL, NotFound
        try:
            return self._cached("facts", cik, FACTS_URL.format(cik=int(cik)))
        except NotFound:
            return None

    def submissions(self, cik):
        from qs.sec import SUBMISSIONS_URL
        return self._cached("subs", cik, SUBMISSIONS_URL.format(cik=int(cik)))

    def filings(self, cik, since="0000"):
        """[(form, filing date, accession, primary document, report date)]. The older pages of the submissions file
        are read only when the recent block does not reach back to `since` (an ISO day)."""
        j = self.submissions(cik)
        rec = (j.get("filings") or {}).get("recent") or {}
        blocks = [rec]
        dates = rec.get("filingDate") or []
        if not dates or min(dates) > since:
            for fl in ((j.get("filings") or {}).get("files") or []):
                name = fl.get("name") if isinstance(fl, dict) else None
                if name and (fl.get("filingTo") or "9999") >= since:
                    blocks.append(self._cached("subs_" + name.replace(".json", ""), cik,
                                               "https://data.sec.gov/submissions/" + name))
        rows = []
        for blk in blocks:
            rows += list(zip(blk.get("form") or [], blk.get("filingDate") or [], blk.get("accessionNumber") or [],
                             blk.get("primaryDocument") or [], blk.get("reportDate") or []))
        seen, out = set(), []
        for r in rows:
            if r[2] not in seen:
                seen.add(r[2])
                out.append(r)
        return out

    def name_on(self, cik, scan):
        """The name in force on the scan day: a former name whose period holds the day (from <= day < to), else the
        current name."""
        j = self.submissions(cik)
        for fn in j.get("formerNames") or []:
            a, b = (fn.get("from") or "")[:10], (fn.get("to") or "")[:10]
            if a and b and a <= scan < b:
                return fn.get("name")
        return j.get("name")

    def sic(self, cik):
        return str(self.submissions(cik).get("sic") or "")

    def doc_bytes(self, cik, accn, doc):
        from qs.sec import doc_url
        path = os.path.join(self.dir, "docs", "%d" % int(cik), "%s_%s.gz" % (accn, doc.replace("/", "_")))
        if os.path.exists(path):
            with gzip.open(path, "rb") as f:
                return f.read()
        raw = self.client().get_bytes(doc_url(cik, accn, doc))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with gzip.open(path + ".tmp", "wb") as f:
            f.write(raw)
        os.replace(path + ".tmp", path)
        return raw

    # ------------------------------------------------------------------------------------------- the cut
    def company_data(self, cik, scan):
        from qs.extract import CompanyData
        from qs.pit import facts_as_of
        fs = self.facts(cik)
        if not fs or not fs.get("facts"):
            return None, None
        sub = facts_as_of(fs, scan)
        cd = CompanyData(sub)
        return (sub, cd) if cd.currency else (None, None)


# ----------------------------------------------------------------------------------------- the one reader of lines
# One reader for every line the desks read from the accounts (merge round 2, the lead's answer 2): the pack's quarterly
# table (22.3), the sector drivers' sales, gross profit, capital spending and balance-sheet lines (21.1, 21.2).
#  - the same line for the same date filed more than once before the scan day: the entry filed last counts (21.1);
#  - two entries dated within 6 days of the wanted date: the one nearest to the date, then the one filed last (the
#    lead's choice where 21.2 does not decide).
class Line(dict):
    """{key: value} of one line, the entry filed last for each key; .filed = {key: filing date}"""

    def __init__(self):
        super().__init__()
        self.filed = {}


def line_from(entries, instant=False):
    """Line of duration entries {(start, end): value} or, with instant, of balance-sheet entries {end: value}"""
    best = {}
    for e in entries:
        st, en = e.get("start"), e.get("end")
        if not en or e.get("val") is None or bool(st) == instant:
            continue
        k = en[:10] if instant else (st[:10], en[:10])
        cur = best.get(k)
        if cur is None or (e.get("filed") or "") > (cur.get("filed") or ""):
            best[k] = e
    out = Line()
    for k, v in best.items():
        out[k] = float(v["val"])
        out.filed[k] = v.get("filed") or ""
    return out


def durations(sub, tax, tag):
    """the duration line of one tag in US dollars, from facts in the shape of qs.extract.facts_subset"""
    ents = []
    for unit, es in (((sub.get("facts") or {}).get(tax) or {}).get(tag) or {}).items():
        if unit in ("USD", "usd"):
            ents.extend(es)
    return line_from(ents)


def _days(a, b):
    return (_d(a) - _d(b)).days


def _best(keys, D, near_of):
    """of keys: the one nearest (near_of(k) = distance in days), then the one filed last, then the key itself"""
    F = getattr(D, "filed", {})
    return max(keys, key=lambda k: (-near_of(k), F.get(k, ""), k))


def at(I, e):
    """the value of a balance-sheet line dated within 6 days of e: nearest date, then filed last; or None"""
    ks = [k for k in I if abs((_d(k) - e).days) <= 6]
    return I[_best(ks, I, lambda k: abs((_d(k) - e).days))] if ks else None


def qval(D, e):
    """Value of the quarter that ends on date e (within 6 days): the three-month figure, else a cumulative figure
    minus the cumulative figure with the same start that ends a quarter earlier. Several entries: nearest to the date,
    then filed last; cumulative figures from the shortest; the one taken off: start nearest, then a quarter (91 days)
    nearest, then filed last."""
    near = [k for k in D if abs((_d(k[1]) - e).days) <= 6]
    three = [k for k in near if 77 <= _days(k[1], k[0]) <= 105]
    if three:
        return D[_best(three, D, lambda k: abs((_d(k[1]) - e).days))]
    F = getattr(D, "filed", {})
    longs = sorted((k for k in near if _days(k[1], k[0]) > 105), key=lambda k: (F.get(k, ""), k), reverse=True)
    longs.sort(key=lambda k: (_days(k[1], k[0]), abs((_d(k[1]) - e).days)))      # stable: filed last first in a tie
    for s, en in longs:
        subs = [k for k in D if abs(_days(k[0], s)) <= 6 and 77 <= _days(en, k[1]) <= 105]
        if subs:
            k2 = _best(subs, D, lambda k: abs(_days(k[0], s)) * 1000 + abs(_days(en, k[1]) - 91))
            return D[(s, en)] - D[k2]
    return None


def year_before(D, e):
    c = sorted({en for (_s, en) in D}, key=lambda x: abs((e - _d(x)).days - 365))
    return _d(c[0]) if c and abs((e - _d(c[0])).days - 365) <= 10 else None


def sales_table(sub, cd):
    """The pack's reading of quarter sales (22.3), which the sector drivers read too (21.1): the one implementation.
    Sales line = the line the accounts use for the latest fiscal year, and only it (22.3; the pilot's 2% fallback to
    another tag is not in the text: the lead, merge round 2). Where a company changed its line after that year, the
    later quarters are not there.
    -> ((tax, tag), Line of that tag, [(quarter end, sales, growth on a year earlier, operating margin, margin a year
    earlier)] oldest first, quarters with sales above zero), or (None, {}, [])."""
    lab = cd.latest_fy()
    if lab is None:
        return None, {}, []
    fy = cd.fact("revenue", lab)
    if fy is None or fy.tax == "derived":
        return None, {}, []
    oi = cd.fact("operating_income", lab)
    DO = durations(sub, oi.tax, oi.tag) if oi is not None and oi.tax != "derived" else {}
    D = durations(sub, fy.tax, fy.tag)
    out = []
    for en in sorted({en for (_s, en) in D}):
        e = _d(en)
        v = qval(D, e)
        if v is None or v <= 0:
            continue
        p = year_before(D, e)
        v0 = qval(D, p) if p else None
        g = (v / v0 - 1) if v0 and v0 > 0 else None
        o = qval(DO, e) if DO else None
        o0 = qval(DO, p) if DO and p else None
        out.append((en, v, g, (o / v) if o is not None else None,
                    (o0 / v0) if o0 is not None and v0 and v0 > 0 else None))
    if not out:
        return None, {}, []
    return (fy.tax, fy.tag), D, out


def quarters(sub, cd):
    """[(quarter end, sales, growth on a year earlier, operating margin, margin a year earlier)], oldest first
    (sales_table's rows)."""
    return sales_table(sub, cd)[2]
