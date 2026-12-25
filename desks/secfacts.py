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


# ----------------------------------------------------------------------------------------- three-month quarters
# copied from tools/equity/judge/pilot.py (durations, qval, year_before, quarters), unchanged in what they compute
def durations(sub, tax, tag):
    out = {}
    for unit, ents in (((sub.get("facts") or {}).get(tax) or {}).get(tag) or {}).items():
        if unit not in ("USD", "usd"):
            continue
        for e in ents:
            s, en = e.get("start"), e.get("end")
            if not s or not en or e.get("val") is None:
                continue
            k = (s[:10], en[:10])
            cur = out.get(k)
            if cur is None or (e.get("filed") or "") > (cur.get("filed") or ""):
                out[k] = e
    return {k: float(v["val"]) for k, v in out.items()}


def qval(D, e):
    """Value of the quarter that ends on date e (within 6 days): the three-month figure, else a cumulative figure
    minus the cumulative figure with the same start that ends a quarter earlier."""
    ends = [(s, en, v) for (s, en), v in D.items() if abs((_d(en) - e).days) <= 6]
    for s, en, v in ends:
        if 77 <= (_d(en) - _d(s)).days <= 105:
            return v
    for s, en, v in sorted(ends, key=lambda x: (_d(x[1]) - _d(x[0])).days):
        if (_d(en) - _d(s)).days > 105:
            for (s2, en2), v2 in D.items():
                if abs((_d(s2) - _d(s)).days) <= 6 and 77 <= (_d(en) - _d(en2)).days <= 105:
                    return v - v2
    return None


def year_before(D, e):
    c = sorted({en for (_s, en) in D}, key=lambda x: abs((e - _d(x)).days - 365))
    return _d(c[0]) if c and abs((e - _d(c[0])).days - 365) <= 10 else None


SALES_FALLBACK = True     # FOR THE LEAD (MERGE_AS_BUILT): the pilot's 2% fallback to another sales tag; see sales_table


def sales_table(sub, cd, fallback=None):
    """The pack's reading of quarter sales (22.3), which the sector drivers read too (21.1): the one implementation.
    -> ((tax, tag) of the line read, {(start, end): value} of that line, [(quarter end, sales, growth on a year
    earlier, operating margin, margin a year earlier)] oldest first), or (None, {}, []).
    Sales line: the one the accounts use for the latest fiscal year. With fallback (default SALES_FALLBACK, the pilot's
    reading as the judge build has it) also any other sales tag whose year total agrees with it within 2%, and of all
    candidates the one whose table reaches the newest quarter-end; without it only the latest fiscal year's line."""
    fallback = SALES_FALLBACK if fallback is None else fallback
    lab = cd.latest_fy()
    if lab is None:
        return None, {}, []
    fy = cd.fact("revenue", lab)
    if fy is None or fy.tax == "derived":
        return None, {}, []
    oi = cd.fact("operating_income", lab)
    DO = durations(sub, oi.tax, oi.tag) if oi is not None and oi.tax != "derived" else {}
    best, best_line, best_D = [], None, {}
    tags = [(fy.tax, fy.tag)] + ([t for t in cd._tags("revenue") if t[1] != fy.tag] if fallback else [])
    for tax, tag in tags:
        D = durations(sub, tax, tag)
        if not D:
            continue
        if tag != fy.tag:
            tot = [v for (s, en), v in D.items() if 350 <= (_d(en) - _d(s)).days <= 380 and fy.val
                   and abs(v / fy.val - 1) <= 0.02]
            if not tot:
                continue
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
        if out and (not best or out[-1][0] > best[-1][0]):
            best, best_line, best_D = out, (tax, tag), D
    return best_line, best_D, best


def quarters(sub, cd, fallback=None):
    """[(quarter end, sales, growth on a year earlier, operating margin, margin a year earlier)], oldest first
    (sales_table's rows)."""
    return sales_table(sub, cd, fallback)[2]
