"""CUSIP -> company for the live purchase feed (PURCHASE_FEED_SPEC_v1.md sections 2 and 4.1-4.3).

  CUSIP  -> (ticker, security type, name)  OpenFIGI mapping API (key from OPENFIGI_API_KEY if set)
  ticker -> company CIK, company name       SEC company_tickers_exchange.json (fetched once a day)
  CIK    -> (SIC code, has filed a 10-K)    SEC submissions profile (data.sec.gov)

Append-only cache (cache/desks/feed/ids/*.jsonl, one JSON line per entry, each with the day it was made):
  figi.jsonl      {"k": cusip, "d": day, "t": ticker, "ty": security type, "nm": name, "cik": company or null}
  profiles.jsonl  {"k": cik, "d": day, "sic": SIC, "k10": bool}
A CUSIP once matched to a company keeps that company: the first entry written for a key is final and no second
entry is ever written for it (also an entry without a company: OpenFIGI did not know the CUSIP, or its ticker had no
SEC company that day). A lookup that failed on the network or was refused is never written (tried again next run). Only CUSIPs that appear in kept
filings are looked up; profiles only for companies matched to a stock security type.

Network: `post(body) -> list of results` (OpenFIGI) and `net.get(url) -> bytes or None` (SEC); tests pass fakes.
Secrets are read from the environment by the real functions and never printed or written.
"""
import json
import os
import re
import time
from datetime import date

from qs.sec import SUBMISSIONS_URL, TICKERS_URL

from . import feed as F

FIGI_URL = "https://api.openfigi.com/v3/mapping"
FILES_URL = "https://data.sec.gov/submissions/{name}"


def norm_ticker(t):
    return re.sub(r"[^A-Z0-9]", "", (t or "").upper())


class Cache:
    """append-only JSON-lines file; get(k) = the first entry written for k"""

    def __init__(self, path):
        self.path, self.d = path, {}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        e = json.loads(line)
                    except ValueError:
                        continue                         # a line cut by a stopped run
                    self._take(e)

    def _take(self, e):
        k = e.get("k")
        if k is None or k in self.d:
            return
        self.d[k] = e

    def __contains__(self, k):
        return k in self.d

    def get(self, k):
        return self.d.get(k)

    def add(self, entries):
        new = [e for e in entries if e.get("k") not in self.d]
        if not new:
            return 0
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as f:
            for e in new:
                f.write(json.dumps(e, separators=(",", ":")) + "\n")
                self._take(e)
        return len(new)


# ------------------------------------------------------------------------------------------------- network (real)
def openfigi_post(body):
    """one OpenFIGI mapping request; returns the list of results, None on a refusal that ends this run's lookups"""
    import requests
    hdr = {"Content-Type": "application/json"}
    key = os.environ.get("OPENFIGI_API_KEY", "").strip()
    if key:
        hdr["X-OPENFIGI-APIKEY"] = key
    for attempt in range(6):
        try:
            r = requests.post(FIGI_URL, data=json.dumps(body), headers=hdr, timeout=60)
        except requests.RequestException:
            time.sleep(10 * (attempt + 1))
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:
            time.sleep(max(6.0, float(r.headers.get("ratelimit-reset") or 0)))
            continue
        return None
    return None


def figi_batch():
    """(jobs per request, pause between requests in seconds) for the key / no-key limits"""
    return (100, 6.0 / 25) if os.environ.get("OPENFIGI_API_KEY", "").strip() else (10, 60.0 / 25)


# ------------------------------------------------------------------------------------------------- lookups
def pick(res):
    """(ticker, security type, name) of one OpenFIGI result; ('', '', '') when it knows the CUSIP not"""
    for d in (res or {}).get("data") or []:
        if (d.get("marketSector") or "Equity") == "Equity" and d.get("ticker"):
            return d.get("ticker") or "", d.get("securityType") or "", d.get("name") or ""
    return "", "", ""


def ticker_map(net):
    """{normalised ticker: (company cik, company name)} from the SEC's ticker file, or None when unreachable"""
    b = net.get(TICKERS_URL)
    if not b:
        return None
    j = json.loads(b)
    fl = j.get("fields") or []
    ic, it, iname = fl.index("cik"), fl.index("ticker"), fl.index("name")
    out = {}
    for r in j.get("data") or []:
        t = norm_ticker(r[it])
        if t and t not in out:
            out[t] = (str(int(r[ic])), r[iname] or "")
    return out


def has_10k(forms):
    return any(str(f).upper().startswith("10-K") for f in forms)


def profile(net, cik):
    """{'sic', 'k10'} from the SEC profile, or None when unreachable now"""
    b = net.get(SUBMISSIONS_URL.format(cik=int(cik)))
    if not b:
        return None
    j = json.loads(b)
    fil = j.get("filings") or {}
    k10 = has_10k((fil.get("recent") or {}).get("form") or [])
    for extra in (fil.get("files") or [])[:3]:
        if k10:
            break
        eb = net.get(FILES_URL.format(name=extra.get("name", "")))
        if eb is None:
            return None
        k10 = has_10k(json.loads(eb).get("form") or [])
    return {"sic": str(j.get("sic") or ""), "k10": bool(k10)}


def resolve_figi(cusips, cache, post, tickers, today, deadline, batch=(100, 0.0), sleep=time.sleep):
    """look up every CUSIP not in the cache, until the deadline; returns the number still to look up"""
    todo = sorted(c for c in set(cusips) if c not in cache)
    size, pause = batch
    i = 0
    while i < len(todo) and time.time() < deadline:
        chunk = todo[i:i + size]
        res = post([{"idType": "ID_CUSIP", "idValue": c, "exchCode": "US"} for c in chunk])
        if res is None or len(res) != len(chunk):
            break
        ent = []
        for c, r in zip(chunk, res):
            if not isinstance(r, dict) or r.get("error"):
                continue                                 # a refused job is tried again next run
            t, ty, nm = pick(r)
            hit = tickers.get(norm_ticker(t)) if t else None
            ent.append({"k": c, "d": today, "t": t, "ty": ty, "nm": nm, "cik": hit[0] if hit else None})
        cache.add(ent)
        i += size
        if pause:
            sleep(pause)
    return sum(1 for c in set(cusips) if c not in cache)


def resolve_profiles(ciks, cache, net, today, deadline):
    todo = sorted(c for c in set(ciks) if c not in cache)
    for c in todo:
        if time.time() > deadline:
            break
        p = profile(net, c)
        if p is None:
            continue
        cache.add([{"k": c, "d": today, "sic": p["sic"], "k10": p["k10"]}])
    return sum(1 for c in set(ciks) if c not in cache)


def stock_ciks(cusips, figi):
    """companies that need a profile: matched to a CUSIP of a stock security type"""
    out = set()
    for c in cusips:
        e = figi.get(c)
        if e and e.get("cik") and e.get("ty") in F.STOCK_TYPES:
            out.add(e["cik"])
    return out


def info(cusips, figi, prof):
    """{cusip: {'ty', 'cik', 'sic', 'k10'}} for feed.classify"""
    out = {}
    for c in cusips:
        e = figi.get(c)
        if not e:
            continue
        p = prof.get(e.get("cik")) if e.get("cik") else None
        out[c] = {"ty": e.get("ty"), "cik": e.get("cik"), "sic": (p or {}).get("sic"), "k10": (p or {}).get("k10")}
    return out


def name_mismatch(ids, issuer_names, figi, company_names):
    """CUSIPs matched to a stock whose issuer name and matched company name share no word (spec section 9)"""
    from qs.holders import _norm_name
    n = 0
    for c in ids:
        a = set(_norm_name(issuer_names.get(c, "")).split())
        b = set(_norm_name(company_names.get((figi.get(c) or {}).get("cik"), "")).split())
        if a and b and not (a & b):
            n += 1
    return n


def today_iso():
    return date.today().isoformat()
