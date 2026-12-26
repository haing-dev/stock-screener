"""CUSIP -> company for the live purchase feed (PURCHASE_FEED_SPEC_v1.md sections 2 and 4.1-4.3).

  CUSIP  -> (ticker, security type, name)  OpenFIGI mapping API (key from OPENFIGI_API_KEY if set)
  ticker -> company CIK, company name       SEC company_tickers_exchange.json (fetched once a day)
  CIK    -> (SIC code, has filed a 10-K)    SEC submissions profile (data.sec.gov)

Append-only cache (cache/desks/feed/ids/*.jsonl, one JSON line per entry, each with the day it was made; amendment
1 of the spec, section 10.3):
  figi.jsonl      {"k": cusip, "d": day, "t": ticker, "ty": security type, "nm": name, "cik": company or null,
                   "it": type asked under, "ng": 1 = the name guard was applied (feed-1.3.1), "nf": true = the ticker
                   led to a company whose name shares no word with the names of the security (spec 13.12)}
                  (+ "final": true and "bad": form reason for an identifier that is no security identifier by its
                  form; {"k", "d", "ref": true, "w": phrase} records one refusal, never final, spec 13.1-13.4)
  profiles.jsonl  {"k": cik, "d": day, "sic": SIC, "k10": bool}
Only a match is final. figi (spec 13.1 and 13.11 (d)): an entry with a company that passed the name guard, or one
marked final with a reason of form that the identifier really fails, is final; the effective entry is the first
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
REFUSE_STOP = 25                     # more refusals than this in one run: stop, record none of them (spec 13.2)
CONTROL = (("037833100", "ID_CUSIP"), ("G1151C101", "ID_CINS"))   # public reference identifiers (spec 13.2 (c))
KNOWN_WORDS = ("Invalid idValue format", "request refused", "not an object")   # spec 13.4
CUSIP_RE = re.compile(r"[0-9A-Z]{9}")


FORM_REASONS = ("form", "check digit", "first letter")          # reasons of form (spec 13.1 (b))


def matched(e):
    """a match to a company: a company, found under the name guard (spec 13.12; "ng" marks entries of feed-1.3.1)"""
    return bool(e.get("cik")) and bool(e.get("ng"))


def form_final(e):
    """a "final" line honoured only with a reason of form that the identifier really fails (spec 13.11 (d))"""
    return bool(e.get("final")) and e.get("bad") in FORM_REASONS and not is_identifier(str(e.get("k") or ""))


def figi_final(e):
    return matched(e) or form_final(e)


def figi_answer(k, e):
    """does the entry count as an answer? A letter-first identifier not asked as a CINS number does not, unless the
    entry is final (spec 12.9); an entry with a company but without the name guard (made before feed-1.3.1) does not
    (spec 13.12)"""
    if e.get("cik") and not e.get("ng"):
        return False
    return figi_final(e) or not k[:1].isalpha() or e.get("it") == "ID_CINS"


def words(s):
    """the words of a name as the feed's name test makes them (qs.holders._norm_name)"""
    from qs.holders import _norm_name
    return set(_norm_name(s or "").split())


def name_guard(company, issuer_names, figi_name):
    """spec 13.12: True when the company's name in the SEC's files shares a word with an issuer name as filed or with
    OpenFIGI's name of the security. A name that gives no word cannot be compared and is left out; when the company's
    name or every other name gives no word, the test cannot be made and does not refuse the match."""
    b = words(company)
    others = [w for w in [words(n) for n in issuer_names or ()] + [words(figi_name)] if w]
    if not b or not others:
        return True
    return any(w & b for w in others)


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

    def refusals(self, k):
        """recorded refusals of k (spec 13.3; 'err' lines of earlier versions count too)"""
        return sum(1 for e in self.all.get(k, []) if e.get("ref") or e.get("err"))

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
    """what OpenFIGI said when it refused one identifier, mapped to a fixed phrase (spec 13.4): one of KNOWN_WORDS,
    else 'other'. Nothing of the raw text is kept."""
    if not isinstance(r, dict):
        return "not an object"
    w = " ".join(str(r.get("error") or "").split()).lower()
    for k in KNOWN_WORDS:
        if k.lower() in w:
            return k
    return "other"                                       # unknown wording


def id_type(c):
    """OpenFIGI identifier type: a letter first = a CINS number, a digit first = a CUSIP (spec 12.1)"""
    return "ID_CINS" if c[:1].isalpha() else "ID_CUSIP"


def figi_batch():
    """(jobs per request, pause between requests in seconds) for the key / no-key limits"""
    return (100, 6.0 / 25) if os.environ.get("OPENFIGI_API_KEY", "").strip() else (10, 60.0 / 25)


# ------------------------------------------------------------------------------------------------- lookups
def shape_ok(res):
    """an answer for one identifier of the expected shape: an object whose "data", when present, is a list of objects
    with text fields. Any other shape is a refusal of that identifier (spec 13.2, 13.11 (c)): never a crash, never
    final"""
    if not isinstance(res, dict):
        return False
    if "data" not in res:
        return True
    data = res["data"]
    return isinstance(data, list) and all(
        isinstance(d, dict) and all(isinstance(d.get(f), str) or d.get(f) is None
                                    for f in ("ticker", "securityType", "name", "marketSector")) for d in data)


def pick(res):
    """(ticker, security type, name) of one OpenFIGI result; ('', '', '') when it knows the CUSIP not, or when the
    answer is not of the expected shape"""
    if not shape_ok(res):
        return "", "", ""
    for d in res.get("data") or []:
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


class LookupRun:
    """the look-ups of one run, all passes together (spec 13.2): refusals waiting to be recorded, the stop word"""

    def __init__(self):
        self.refused = {}                # identifier -> mapped word, in the order refused
        self.why = None                  # stop or budget word of any pass
        self.result = None               # set by finish_run
        self.old = {}                    # identifier -> company of its match made before the guard, when asked again
        self.guarded = set()             # old matches guarded from their own cache line without a request (13.14)
        self.back = {}                   # identifier -> company found now for such an identifier (None = none)

    def stopped(self, word):
        if self.why is None:
            self.why = word


def _cik(x):
    return str(x or "").lstrip("0")


def guard_old(due, cache, tickers, today, run, issuer=None):
    """spec 13.14: a cache line with a company and without the guard's mark (a match made before the name guard) is
    put through the guard of 13.12 without a request: ticker, security type and OpenFIGI's name from its own line, the
    company's name as the day's SEC ticker file gives it for the line's company number, the names as filed of this
    pass. Passed: a guarded line with the same ticker, type, name and company is appended under the day (final).
    Failed, or the ticker file does not hold the line's company: the identifier stays due and is asked again like
    one never asked (noted in run.old for the status); the check is decided once in a run (15 (d)): an identifier in
    run.old is never checked again at a later pass, whatever names that pass holds. Identifiers that fail the form test
    are not guarded (they are unknown for good by their form, 13.1 (b))."""
    cname = {}
    for k_, nm_ in (tickers or {}).values():
        cname.setdefault(_cik(k_), nm_)
    lines = []
    for c in due:
        if not is_identifier(c) or c in run.refused:
            continue
        if c in run.old:
            continue                                     # decided once (15 (d)): failed earlier in this run, asked again
        e0 = cache.get(c) or {}
        if not e0.get("cik") or e0.get("ng"):
            continue
        k = _cik(e0["cik"])
        if k in cname and name_guard(cname[k], (issuer or {}).get(c, ()), e0.get("nm") or ""):
            e = {"k": c, "d": today, "t": e0.get("t") or "", "ty": e0.get("ty") or "", "nm": e0.get("nm") or "",
                 "cik": e0["cik"], "ng": 1}
            if e0.get("it"):
                e["it"] = e0["it"]
            lines.append(e)
            run.guarded.add(c)
        else:
            run.old[c] = e0["cik"]                      # failed the guard or cannot be checked: asked again
    cache.add(lines)
    return len(lines)


def resolve_figi(cusips, cache, post, tickers, today, deadline, batch=(100, 0.0), sleep=time.sleep, stop=None,
                 run=None, issuer=None):
    """look up every identifier that is due, until the deadline; returns the number still due, not counting
    identifiers refused in this run (they wait for finish_run). One that is not an identifier by its form (not 9
    letters or digits, a wrong check digit, a first letter I, O or Z) is unknown for good at once and never sent. A
    request refused as a whole (BAD) is split in two down to single identifiers; a single identifier refused is a
    refusal of it. Refusals are kept in `run` (all passes of a run together); more than REFUSE_STOP stop the look-ups
    with 'refused'. Any other refusal or the budget ends the look-ups with its word. Without `run` the call is a run
    of its own and finish_run is called at its end. A ticker leads to its company only under the name guard (spec
    13.12; issuer = {identifier: issuer names as filed}); otherwise the entry has no company and is marked "nf"."""
    own = run is None
    run = run or LookupRun()
    due = sorted(c for c in set(cusips) if cache.due(c, today))
    bad = [c for c in due if not is_identifier(c)]
    cache.add([{"k": c, "d": today, "t": "", "ty": "", "nm": "", "cik": None, "final": True,
                "bad": "form" if not CUSIP_RE.fullmatch(c) else "check digit" if not check_digit_ok(c)
                else "first letter"} for c in bad])
    guard_old(due, cache, tickers, today, run, issuer)    # spec 13.14: old matches, without a request
    todo = [c for c in due if is_identifier(c) and c not in run.refused and cache.due(c, today)]
    size, pause = batch

    def refuse(c, w):
        run.refused[c] = w
        if len(run.refused) > REFUSE_STOP:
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
            if not shape_ok(r):
                refuse(c, "not an object")               # an answer of another shape (spec 13.11 (c))
                continue
            t, ty, nm = pick(r)
            hit = tickers.get(norm_ticker(t)) if t else None
            good = bool(hit) and name_guard(hit[1], (issuer or {}).get(c, ()), nm)
            e = {"k": c, "d": today, "t": t, "ty": ty, "nm": nm, "cik": hit[0] if good else None,
                 "it": id_type(c), "ng": 1}
            if hit and not good:
                e["nf"] = True
            if c in run.old:
                run.back[c] = e["cik"]
            ent.append(e)
        cache.add(ent)

    try:
        for i in range(0, len(todo), size):
            send(todo[i:i + size])
    except _Stop as e:
        run.stopped(str(e))
    if own:
        finish_run(run, cache, post, today)
    if stop is not None:
        if run.why or (run.result and run.result.get("why")):
            stop["why"] = run.why or run.result["why"]
        stop["refused"] = len(run.refused)
        stop["words"] = tally(run.refused.values())               # counts only: what OpenFIGI said in this run
    return sum(1 for c in set(cusips) if cache.due(c, today) and (c not in run.refused or run.result is not None))


def finish_run(run, cache, post, today):
    """end of a run's look-ups (spec 13.2): the refusals are recorded only when (a) no pass ended on a stop or the
    budget, (b) at most REFUSE_STOP were refused, (c) the two CONTROL identifiers, sent now in one request, were both
    answered with a security. A recorded refusal = unknown at this scan, asked again after RETRY_DAYS. Returns
    {'refused': n, 'recorded': n, 'why': word or None}"""
    n = len(run.refused)
    why = None
    if n:
        if run.why:
            why = run.why
        elif n > REFUSE_STOP:
            why = "refused"
        else:
            res = post([{"idType": t, "idValue": c, "exchCode": "US"} for c, t in CONTROL])
            if isinstance(res, list) and len(res) == len(CONTROL) and all(
                    isinstance(r, dict) and not r.get("error") and pick(r)[0] for r in res):
                cache.add([{"k": c, "d": today, "t": "", "ty": "", "nm": "", "cik": None, "it": id_type(c),
                            "ref": True, "w": w} for c, w in run.refused.items()])
            else:
                why = res if res in STOPS else "refused"
    run.result = {"refused": n, "recorded": n if (n and why is None) else 0, "why": why}
    return run.result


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
        if e and matched(e) and e.get("ty") in F.STOCK_TYPES:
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
        k = "digit" if c[:1].isdigit() else "letter"
        d = out.setdefault(k, {"all": 0, "stock": 0, "not a stock": 0, "unknown": 0, "not looked up": 0, "refused": 0})
        d["all"] += 1
        e = cache.get(c)
        if c in ids:
            d["stock"] += 1
        elif e is None or cache.due(c, today):
            d["not looked up"] += 1
        elif e.get("nf"):
            d["unknown"] += 1                            # the name guard refused the match (spec 13.12)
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
        d = out.setdefault(k, {"form": 0, "wrong": 0, "wrong stock": 0, "wrong known": 0, "wrong refused": 0,
                               "right refused": 0, "not cins": 0})
        form = not CUSIP_RE.fullmatch(c)
        d["form"] += form                                # not 9 letters or digits (spec 13.6)
        d["not cins"] += (not form) and check_digit_ok(c) and c[0] in NOT_CINS
        bad = (not form) and not check_digit_ok(c)       # 9 letters or digits with a wrong check digit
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
        d[1 if c in ids else 4 if (e is None or cache.due(c, today)) else 3 if e.get("nf")
          else 2 if (e.get("ty") or e.get("t")) else 3] += 1
    return dict(sorted(out.items()))


def refusal_words(cusips, cache, top=6):
    """[(what OpenFIGI said, identifiers)] for the latest refusal of each identifier refused so far, most frequent first"""
    n = defaultdict(int)
    for c in cusips:
        errs = [e for e in cache.all.get(c, []) if e.get("ref") or e.get("err")]
        if errs:
            w = errs[-1].get("w")
            n[w if w in KNOWN_WORDS else "other"] += 1           # only a fixed phrase is ever printed (spec 13.4)
    return sorted(n.items(), key=lambda kv: (-kv[1], kv[0]))[:top]


def info(cusips, figi, prof):
    """{cusip: {'ty', 'cik', 'sic', 'k10'}} for feed.classify"""
    out = {}
    for c in cusips:
        e = figi.get(c)
        if not e:
            continue
        k = e.get("cik") if matched(e) else None
        p = prof.get(k) if k else None
        out[c] = {"ty": e.get("ty"), "cik": k, "sic": (p or {}).get("sic"), "k10": (p or {}).get("k10")}
    return out


def guard_count(cusips, figi, stock=False):
    """counts only: identifiers whose ticker led to a company the name guard refused (spec 13.12); stock=True: only
    those with a stock security type"""
    return sum(1 for c in cusips if (figi.get(c) or {}).get("nf")
               and (not stock or (figi.get(c) or {}).get("ty") in F.STOCK_TYPES))


def old_counts(run):
    """counts only (status, spec 13.14, 13.16): old matches guarded without a request, old matches asked again in this
    run and what came back"""
    b = run.back
    return {"guarded": len(run.guarded), "asked": len(run.old),
            "same": sum(1 for c in b if b[c] and _cik(b[c]) == _cik(run.old[c])),
            "other company": sum(1 for c in b if b[c] and _cik(b[c]) != _cik(run.old[c])),
            "no company": sum(1 for c in b if not b[c]), "refused": sum(1 for c in run.old if c in run.refused),
            "no answer yet": sum(1 for c in run.old if c not in b and c not in run.refused)}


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
