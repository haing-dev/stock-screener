"""CUSIP -> company for the live purchase feed (PURCHASE_FEED_SPEC_v1.md sections 2 and 4.1-4.3).

  CUSIP  -> (ticker, security type, name)  OpenFIGI mapping API (key from OPENFIGI_API_KEY if set)
  ticker -> company CIK, company name       SEC company_tickers_exchange.json (fetched once a day)
  CIK    -> (SIC code, has filed a 10-K)    SEC submissions profile (data.sec.gov)

Append-only cache (cache/desks/feed/ids/*.jsonl, one JSON line per entry, each with the day it was made; amendment
1 of the spec, section 10.3):
  figi.jsonl      {"k": cusip, "d": day, "t": ticker, "ty": security type, "nm": name, "cik": company or null}
                  (+ "final": true for a CUSIP that is not 9 letters or digits, or one OpenFIGI refused three times;
                  {"k", "d", "err": true} records one refusal and is never an answer)
  profiles.jsonl  {"k": cik, "d": day, "sic": SIC, "k10": bool}
Only a match is final. figi: an entry with a company (or marked final) is final; the effective entry is the first
final one, else the newest; a non-final entry is looked up again once it is RETRY_DAYS old and the newer entry is
appended. profiles: final once k10 is true and the SIC has a sector (that day's SIC stays); otherwise read again
after RETRY_DAYS. A lookup that failed on the network is never written. Every appended line starts on a new line.
Only CUSIPs that appear in kept filings are looked up; profiles only for companies matched to a stock security type.

Network: `post(body) -> list of results` (OpenFIGI) and `net.get(url) -> bytes or None` (SEC); tests pass fakes.
Secrets are read from the environment by the real functions and never printed or written.
"""
import json
from collections import defaultdict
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


RETRY_DAYS = 30
REFUSALS = 3
REFUSE_STOP = 25                     # more refusals than this in one run: stop, write none of them (spec 12.8)
CUSIP_RE = re.compile(r"[0-9A-Z]{9}")


def figi_final(e):
    return bool(e.get("cik")) or bool(e.get("final"))


def figi_answer(k, e):
    """does the entry count as an answer? A letter-first identifier not asked as a CINS number does not, unless the
    entry is final (spec 12.9)"""
    return figi_final(e) or not k[:1].isalpha() or e.get("it") == "ID_CINS"


def profile_final(e):
    return bool(e.get("k10")) and F.broad_sector(e.get("sic")) is not None


def days(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


class Cache:
    """append-only JSON-lines file. get(k) = the first final entry, else the newest answer; due(k, today) = True
    when k has no answer or only a non-final one RETRY_DAYS old or older"""

    def __init__(self, path, final=figi_final, answer=None):
        self.path, self.final, self.all, self.d = path, final, {}, {}
        self.answer = answer or (figi_answer if final is figi_final else (lambda k, e: True))
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        e = json.loads(line)
                    except ValueError:
                        continue                         # a line cut by a stopped run
                    if isinstance(e, dict):
                        self._take(e)

    def _take(self, e):
        k = e.get("k")
        if k is None:
            return
        self.all.setdefault(k, []).append(e)
        cur = self.d.get(k)
        if e.get("err") or (cur is not None and self.final(cur)):
            return
        self.d[k] = e                                    # first final entry stays; else the newest answer

    def __contains__(self, k):
        return k in self.d

    def get(self, k):
        return self.d.get(k)

    def refused_on(self, k, day):
        return any(e.get("err") and e.get("d") == day for e in self.all.get(k, []))

    def refusals(self, k):
        return sum(1 for e in self.all.get(k, []) if e.get("err"))

    def due(self, k, today):
        e = self.d.get(k)
        return e is None or not self.answer(k, e) or (not self.final(e) and
                                                       days(e.get("d") or today, today) >= RETRY_DAYS)

    def add(self, entries):
        new = [e for e in entries if e.get("k") is not None and (e.get("err") or not (
            self.d.get(e["k"]) is not None and self.final(self.d[e["k"]])))]
        if not new:
            return 0
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        lead = ""
        if os.path.exists(self.path) and os.path.getsize(self.path):
            with open(self.path, "rb") as f:
                f.seek(-1, 2)
                lead = "" if f.read(1) == b"\n" else "\n"
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(lead)
            for e in new:
                f.write(json.dumps(e, separators=(",", ":")) + "\n")
                self._take(e)
        return len(new)


# ------------------------------------------------------------------------------------------------- network (real)
BAD = "bad"                          # OpenFIGI refused the request itself (HTTP 400 / 413): split it (spec 12.2)
STOPS = ("rate-limit", "key", "server", "network", "other")       # reasons that end this run's look-ups


def openfigi_post(body):
    """one OpenFIGI mapping request: the list of results; BAD when the request itself is refused (400, 413); else
    one of STOPS (429 after retries, 401/403, 5xx, network, anything else), which ends this run's look-ups"""
    import requests
    hdr = {"Content-Type": "application/json"}
    key = os.environ.get("OPENFIGI_API_KEY", "").strip()
    if key:
        hdr["X-OPENFIGI-APIKEY"] = key
    why = "network"
    for attempt in range(6):
        try:
            r = requests.post(FIGI_URL, data=json.dumps(body), headers=hdr, timeout=60)
        except requests.RequestException:
            why = "network"
            time.sleep(10 * (attempt + 1))
            continue
        if r.status_code == 200:
            try:
                return r.json()
            except ValueError:
                return "other"
        if r.status_code in (400, 413):
            return BAD
        if r.status_code == 429:
            why = "rate-limit"
            time.sleep(max(6.0, float(r.headers.get("ratelimit-reset") or 0)))
            continue
        if r.status_code in (401, 403):
            return "key"
        if r.status_code >= 500:
            why = "server"
            time.sleep(10 * (attempt + 1))
            continue
        return "other"
    return why


def check_digit_ok(c):
    """True when the ninth character is the CUSIP check digit of the first eight (CINS numbers follow the same rule)"""
    s = 0
    for i, ch in enumerate(c[:8]):
        v = int(ch) if ch.isdigit() else ord(ch) - 55    # A = 10 ... Z = 35
        if i % 2:
            v *= 2
        s += v // 10 + v % 10
    return c[8:9] == str((10 - s % 10) % 10)


def refusal_word(r):
    """what OpenFIGI said when it refused one identifier, safe to count in the status: at most 60 characters, every
    run of six or more capitals and digits (an identifier) replaced by #"""
    w = r.get("error") if isinstance(r, dict) else "not an object"
    return re.sub(r"[0-9A-Z]{6,}", "#", " ".join(str(w).split()))[:60]


def id_type(c):
    """OpenFIGI identifier type: a letter first = a CINS number, a digit first = a CUSIP (spec 12.1)"""
    return "ID_CINS" if c[:1].isalpha() else "ID_CUSIP"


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
    for extra in fil.get("files") or []:
        if k10:
            break
        eb = net.get(FILES_URL.format(name=extra.get("name", "")))
        if eb is None:
            return None
        k10 = has_10k(json.loads(eb).get("form") or [])
    return {"sic": str(j.get("sic") or ""), "k10": bool(k10)}


class _Stop(Exception):
    pass


NOT_CINS = "IOZ"                     # letters the CINS standard does not use as a first character (spec 12.10)


def is_identifier(c):
    """9 letters or digits whose ninth character is the check digit of the first eight, and whose first character
    is not a letter the CINS standard leaves unused (spec 10.3, 12.7, 12.10)"""
    return bool(CUSIP_RE.fullmatch(c)) and check_digit_ok(c) and c[0] not in NOT_CINS


def resolve_figi(cusips, cache, post, tickers, today, deadline, batch=(100, 0.0), sleep=time.sleep, stop=None):
    """look up every identifier that is due, until the deadline; returns the number still due. One that is not an
    identifier (not 9 letters or digits, or a wrong check digit) is unknown for good at once and never sent. A request
    refused as a whole (BAD) is split in two down to single identifiers; a single identifier refused counts one
    refusal (at most one a day). Refusals are collected and written at the end of the run, unless more than
    REFUSE_STOP were refused: then the look-ups stop with 'refused' and none is written (spec 12.8). Any other refusal
    ends the look-ups and its reason word goes into stop['why']; stop['refused'] = refused in this run"""
    due = sorted(c for c in set(cusips) if cache.due(c, today))
    bad = [c for c in due if not is_identifier(c)]
    cache.add([{"k": c, "d": today, "t": "", "ty": "", "nm": "", "cik": None, "final": True,
                "bad": "form" if not CUSIP_RE.fullmatch(c) else "check digit" if not check_digit_ok(c)
                else "first letter"} for c in bad])
    todo = [c for c in due if is_identifier(c) and not cache.refused_on(c, today)]
    size, pause = batch
    refused = []

    def refuse(c, w):
        refused.append((c, w))
        if len(refused) > REFUSE_STOP:
            raise _Stop("refused")

    def send(chunk):
        if time.time() >= deadline:
            raise _Stop("budget")
        res = post([{"idType": id_type(c), "idValue": c, "exchCode": "US"} for c in chunk])
        if pause:
            sleep(pause)
        if res == BAD:
            if len(chunk) == 1:
                refuse(chunk[0], "request refused")
                return
            half = len(chunk) // 2
            send(chunk[:half])
            send(chunk[half:])
            return
        if not isinstance(res, list) or len(res) != len(chunk):
            raise _Stop(res if res in STOPS else ("network" if res is None else "other"))
        ent = []
        for c, r in zip(chunk, res):
            if not isinstance(r, dict) or r.get("error"):
                refuse(c, refusal_word(r))
                continue
            t, ty, nm = pick(r)
            hit = tickers.get(norm_ticker(t)) if t else None
            ent.append({"k": c, "d": today, "t": t, "ty": ty, "nm": nm, "cik": hit[0] if hit else None,
                        "it": id_type(c)})
        cache.add(ent)

    try:
        for i in range(0, len(todo), size):
            send(todo[i:i + size])
    except _Stop as e:
        if stop is not None:
            stop["why"] = str(e)
    if stop is not None:
        stop["refused"] = len(refused)
        stop["words"] = tally(w for _, w in refused)              # counts only: what OpenFIGI said in this run
        stop["first"] = tally(c[:1] for c, _ in refused)          # and the first character of what it refused
    if len(refused) <= REFUSE_STOP:                      # written at the end of the run, and only within the guard
        ent = []
        for c, w in refused:
            ent.append({"k": c, "d": today, "err": True, "w": w})
            if cache.refusals(c) + 1 >= REFUSALS:        # refused on three days: unknown for good
                ent.append({"k": c, "d": today, "t": "", "ty": "", "nm": "", "cik": None, "final": True})
        cache.add(ent)
    return sum(1 for c in set(cusips) if cache.due(c, today))


def resolve_profiles(ciks, cache, net, today, deadline):
    todo = sorted(c for c in set(ciks) if cache.due(c, today))
    for c in todo:
        if time.time() > deadline:
            break
        p = profile(net, c)
        if p is None:
            continue
        cache.add([{"k": c, "d": today, "sic": p["sic"], "k10": p["k10"]}])
    return sum(1 for c in set(ciks) if cache.due(c, today))


def stock_ciks(cusips, figi):
    """companies that need a profile: matched to a CUSIP of a stock security type"""
    out = set()
    for c in cusips:
        e = figi.get(c)
        if e and e.get("cik") and e.get("ty") in F.STOCK_TYPES:
            out.add(e["cik"])
    return out


def type_counts(cusips, figi):
    """{OpenFIGI security type: CUSIPs} (type names only; '(none)' = not known)"""
    out = {}
    for c in cusips:
        e = figi.get(c) or {}
        t = e.get("ty") or "(none)"
        out[t] = out.get(t, 0) + 1
    return dict(sorted(out.items()))


def prefix_counts(cusips, cache, ids, today):
    """spec 12.3, counts only: identifiers that start with a digit / a letter, and for each: matched to a stock,
    known but not a stock, unknown (answered without a security, or unknown for good), not looked up yet, refused
    so far (at least one refusal)"""
    out = {}
    for c in cusips:
        k = "letter" if c[:1].isalpha() else "digit"
        d = out.setdefault(k, {"all": 0, "stock": 0, "not a stock": 0, "unknown": 0, "not looked up": 0, "refused": 0})
        d["all"] += 1
        e = cache.get(c)
        if c in ids:
            d["stock"] += 1
        elif e is None or cache.due(c, today):
            d["not looked up"] += 1
        elif e.get("ty") or e.get("t"):
            d["not a stock"] += 1
        else:
            d["unknown"] += 1
        d["refused"] += cache.refusals(c) > 0
    return dict(sorted(out.items()))


def check_counts(cusips, cache, ids, today):
    """counts only, by the first character: identifiers with a wrong check digit and what became of them, and
    identifiers refused so far although their check digit is right"""
    out = {}
    for c in cusips:
        k = "digit" if c[:1].isdigit() else "letter"
        d = out.setdefault(k, {"wrong": 0, "wrong stock": 0, "wrong known": 0, "wrong refused": 0, "right refused": 0,
                               "not cins": 0})
        d["not cins"] += bool(CUSIP_RE.fullmatch(c)) and check_digit_ok(c) and c[0] in NOT_CINS
        bad = not (CUSIP_RE.fullmatch(c) and check_digit_ok(c))
        ref = cache.refusals(c) > 0
        e = cache.get(c) or {}
        d["wrong"] += bad
        d["wrong stock"] += bad and c in ids
        d["wrong known"] += bad and bool(e.get("ty") or e.get("t"))
        d["wrong refused"] += bad and ref
        d["right refused"] += ref and not bad
    return dict(sorted(out.items()))


def tally(xs):
    n = defaultdict(int)
    for x in xs:
        n[x] += 1
    return dict(sorted(n.items()))


def letter_counts(cusips, cache, ids, today):
    """counts only: identifiers that start with a letter and have a right check digit, by that letter:
    [all, matched to a stock, known but not a stock, unknown, not looked up]"""
    out = {}
    for c in cusips:
        if not c[:1].isalpha() or not is_identifier(c):
            continue
        d = out.setdefault(c[0], [0, 0, 0, 0, 0])
        e = cache.get(c)
        d[0] += 1
        d[1 if c in ids else 4 if (e is None or cache.due(c, today)) else 2 if (e.get("ty") or e.get("t")) else 3] += 1
    return dict(sorted(out.items()))


def refusal_words(cusips, cache, top=6):
    """[(what OpenFIGI said, identifiers)] for the latest refusal of each identifier refused so far, most frequent first"""
    n = defaultdict(int)
    for c in cusips:
        errs = [e for e in cache.all.get(c, []) if e.get("err")]
        if errs:
            n[errs[-1].get("w") or "(no text kept)"] += 1
    return sorted(n.items(), key=lambda kv: (-kv[1], kv[0]))[:top]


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
