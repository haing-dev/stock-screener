"""sec_pack: pack the SEC's public records for the unusual-trades test (T011) into plain Python files for WRDS.

Contract: docs/research/unusual_trades/UT_BUILD_NOTES_v1.md section 2 (file names, arrays, types, sort order, status).
Records only: this program computes NO flag, no outcome and no result.

  FORM INDEX   the SEC's quarterly full index (master.gz, else master.idx), form types of the contract only
               -> OUT_DIR/lib/ut_in_forms.py
  INSIDERS     the SEC's insider-transactions data sets (quarterly zips, 2006Q1 on): Form 4 and 4/A,
               non-derivative trades with code P or S, summed per (issuer, owner, trade day, filing day, code, amendment)
               -> OUT_DIR/lib/ut_in_insider_<n>.py (split by filing year, each file under 40 MB)
  STATUS       OUT_DIR/status.md: counts only (no company name, no SEC number, no person)

The SEC's fair-access header comes from the environment (SEC_USER_AGENT). It is PRIVATE: its words are joined into one
line before use, and for a failed request only the KIND of the error and the HTTP status are kept (never the text of
an exception, never a header, never a response body). Every printed and written line is masked against its words.

usage:
  python3 tools/unusual/sec_pack.py OUT_DIR [--first 2005Q1] [--last 2025Q4] [--cache DIR]
  python3 tools/unusual/sec_pack.py --selftest        (made-up files in a temp folder, no network)
"""
import argparse
import base64
import collections
import datetime
import gzip
import hashlib
import io
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile
import zlib

import numpy as np

VERSION = "sec_pack-1.0.2"
BASE = "https://www.sec.gov"
INDEX_PATH = "/Archives/edgar/full-index/%d/QTR%d/%s"
INSIDER_PATH = "/files/structureddata/data/insider-transactions-data-sets/%dq%d_form345.zip"
INSIDER_FIRST = (2006, 1)                      # the insider data sets begin with 2006Q1
MAX_FILE_BYTES = 40_000_000                    # contract: each packed file under 40 MB
SPLIT_TARGET = 0.9                             # years are grouped to about 90% of the limit before the real pack

MFORMS = ["425", "SC TO-T", "SC TO-C", "SC 14D9", "SC14D9C", "PREM14A", "DEFM14A", "PREM14C", "DEFM14C", "SC 13E3"]
KIND = {f: (1, i + 1) for i, f in enumerate(MFORMS)}          # form = 1-based place in MFORMS (0 = other kinds)
KIND.update({"8-K": (2, 0), "8-K/A": (2, 0),
             "SC 13D": (3, 0), "SCHEDULE 13D": (3, 0),
             "SC 13D/A": (4, 0), "SCHEDULE 13D/A": (4, 0)})
KIND_NAME = {1: "merger form", 2: "8-K or 8-K/A", 3: "first 13D", 4: "13D amendment"}

FORM_COLS = [("cik", np.uint32), ("day", np.int32), ("kind", np.uint8), ("form", np.uint8)]
INS_KEYS = [("issuer", np.uint32), ("owner", np.uint32), ("tday", np.int32), ("fday", np.int32),
            ("code", np.uint8), ("amend", np.uint8)]
INS_VALS = [("usd", np.float32), ("shares", np.float32), ("rows", np.uint16),
            ("officer", np.uint8), ("director", np.uint8)]
INS_SORT = ["issuer", "fday", "owner", "tday", "code", "amend"]      # contract order, amend as the last tie-breaker

# relationship words of RPTOWNER_RELATIONSHIP (the data sets' readme lists Director, Officer, TenPercentOwner, Other;
# the "is..." forms are the XML element names of the same four). Any other word is counted, never guessed.
REL_WORDS = {"director": "D", "isdirector": "D", "officer": "O", "isofficer": "O",
             "tenpercentowner": "T", "istenpercentowner": "T", "10%owner": "T", "tenpercent": "T",
             "other": "X", "isother": "X"}
JOINED_ONE = re.compile(r"director|officer|tenpercentowner|other")
JOINED = re.compile(r"(?:director|officer|tenpercentowner|other){2,4}")
MONTHS = {m: i + 1 for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
                                          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}
TDAY_RANGE = (19900101, 20301231)              # a trade or filing day outside this is counted and left out

# ------------------------------------------------------------------------------------------------ private header
_UA_RAW = os.environ.get("SEC_USER_AGENT") or ""
SEC_UA = " ".join(_UA_RAW.split())            # the secret ends in a line end: one line, single spaces
PRIVATE = sorted({t for t in re.split(r"[^A-Za-z0-9@._-]+", _UA_RAW) if len(t) >= 3} |
                 {t for t in re.split(r"[^A-Za-z0-9]+", _UA_RAW) if len(t) >= 3}, key=len, reverse=True)
LOG = []


def mask(s):
    s = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", "[masked]", str(s))
    s = re.sub(r"header value.*", "header value [withheld]", s)
    for t in PRIVATE:
        s = re.sub(re.escape(t), "[masked]", s, flags=re.I)
    return s


def say(*a):
    s = mask(" ".join(str(x) for x in a))
    LOG.append(s)
    print(s, flush=True)


# ------------------------------------------------------------------------------------------------ parsing helpers
def shape(s):
    """the text form of a date with its digits and letters hidden (e.g. 99-AAA-9999): safe to print"""
    return re.sub(r"[A-Za-z]", "A", re.sub(r"[0-9]", "9", s))[:20]


def _ymd(y, m, d):
    try:
        v = datetime.date(y, m, d)
    except ValueError:
        return None
    return v.year * 10000 + v.month * 100 + v.day


def parse_day(s):
    """-> int yyyymmdd or None. Forms read: DD-MON-YYYY, DD-MON-YY, YYYY-MM-DD, YYYY/MM/DD, MM/DD/YYYY, YYYYMMDD,
    each optionally followed by a time of day (' 00:00:00' or 'T00:00:00')."""
    s = (s or "").strip().strip('"')
    if not s:
        return None
    m = re.match(r"^(\S*\d)[ T]\d{1,2}:\d{2}", s)         # a time of day: only after a digit (not the T of OCT)
    if m:
        s = m.group(1)
    m = re.match(r"^(\d{1,2})-([A-Za-z]{3})-(\d{4}|\d{2})$", s)
    if m:
        mon = MONTHS.get(m.group(2).upper())
        if not mon:
            return None
        y = int(m.group(3))
        if len(m.group(3)) == 2:
            y += 2000 if y < 50 else 1900
        return _ymd(y, mon, int(m.group(1)))
    m = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", s)
    if m:
        return _ymd(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m:
        return _ymd(int(m.group(3)), int(m.group(1)), int(m.group(2)))
    m = re.match(r"^(\d{4})(\d{2})(\d{2})$", s)
    if m:
        return _ymd(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


def parse_cik(s):
    s = (s or "").strip().strip('"')
    if not s.isdigit():
        return None
    v = int(s)
    return v if 0 < v < 2 ** 32 else None


def parse_num(s):
    """-> (value, state): state 'ok', 'empty' or 'bad'"""
    s = (s or "").strip().strip('"').replace(",", "")
    if not s:
        return None, "empty"
    try:
        v = float(s)
    except ValueError:
        return None, "bad"
    if not np.isfinite(v) or v < 0:
        return None, "bad"
    return v, "ok"


def parse_rel(s):
    """-> (set of role letters, list of unknown words, normalised form)"""
    words = [re.sub(r"[^a-z0-9%]", "", w.lower()) for w in re.split(r"[,;|/]", s or "")]
    words = [w for w in words if w]
    roles, unknown = set(), []
    for w in words:
        r = REL_WORDS.get(w)
        if r:
            roles.add(r)
        elif JOINED.fullmatch(w):                             # the four words written without a separator between
            roles.update(REL_WORDS[x] for x in JOINED_ONE.findall(w))     # them (seen in the real files: lengths 12, 13, 20)
        else:
            unknown.append(w)
    return roles, unknown, "+".join(sorted(roles)) or "-"


def in_range(d):
    return d is not None and TDAY_RANGE[0] <= d <= TDAY_RANGE[1]


# ------------------------------------------------------------------------------------------------ fetching
class Fetcher:
    """HTTP (declared header, polite) or a local mirror folder (selftest). Failures keep the kind and status only."""

    def __init__(self, base, cache=None, mirror=None, min_interval=0.25, wait=2.0, tries=3, timeout=180):
        self.base, self.cache, self.mirror = base.rstrip("/"), cache, mirror
        self.min_interval, self.wait, self.tries, self.timeout = min_interval, wait, tries, timeout
        self.last = 0.0
        self.fails = collections.Counter()
        self.requests = 0
        self.session = None

    def _one(self, url):
        import requests                                       # only on the network path
        if self.session is None:
            self.session = requests.Session()
            self.session.trust_env = True
        gap = self.min_interval - (time.monotonic() - self.last)
        if gap > 0:
            time.sleep(gap)
        self.last = time.monotonic()
        self.requests += 1
        try:
            r = self.session.get(url, headers={"User-Agent": SEC_UA, "Accept-Encoding": "gzip, deflate"},
                                 timeout=self.timeout)
        except Exception as e:                                # noqa: BLE001  (kind only, never its text)
            return None, type(e).__name__, None
        if r.status_code == 200:
            return r.content, None, 200
        return None, "HTTPStatus", r.status_code

    def get(self, rel):
        """-> bytes or None (and a short label of what happened: counts and kinds only)"""
        if self.cache:
            cp = os.path.join(self.cache, rel.strip("/").replace("/", "_"))
            if os.path.exists(cp):
                with open(cp, "rb") as f:
                    return f.read(), "cache"
        if self.mirror is not None:
            p = os.path.join(self.mirror, rel.strip("/"))
            if not os.path.exists(p):
                self.fails[("missing", 404)] += 1
                return None, "missing (404)"
            with open(p, "rb") as f:
                data = f.read()
        else:
            data, label = None, ""
            for k in range(self.tries):
                data, kind, status = self._one(self.base + rel)
                if data is not None:
                    break
                self.fails[(kind, status)] += 1
                label = "%s %s" % (kind, status if status is not None else "-")
                if status == 404:                             # not served: no retry
                    break
                if k + 1 < self.tries:
                    time.sleep(self.wait * (k + 1))           # growing wait
            if data is None:
                return None, label
        if self.cache:
            os.makedirs(self.cache, exist_ok=True)
            with open(cp, "wb") as f:
                f.write(data)
        return data, "ok"


# ------------------------------------------------------------------------------------------------ form index
def read_index(text, q_counts):
    """-> list of (cik, day, kind, form) of the kept form types; counts go into q_counts"""
    out = []
    for line in text.splitlines():
        parts = line.split("|")
        if len(parts) < 5:
            continue
        ft = parts[-3].strip()
        head = parts[0].strip()
        if not head.isdigit():
            continue                                          # the column header line
        q_counts["index lines"] += 1
        k = KIND.get(ft)
        if not k:
            continue
        cik, day = parse_cik(head), parse_day(parts[-2])
        if cik is None or not in_range(day):
            q_counts["kept form, unreadable cik or date"] += 1
            q_counts["index date forms unread: " + shape(parts[-2].strip())] += 1
            continue
        q_counts["kind %d" % k[0]] += 1
        out.append((cik, day, k[0], k[1]))
    return out


def get_index(fx, y, q, q_counts):
    data, lab = fx.get(INDEX_PATH % (y, q, "master.gz"))
    src = "master.gz"
    if data is None:
        q_counts["master.gz refused: " + lab] += 1
        data, lab = fx.get(INDEX_PATH % (y, q, "master.idx"))
        src = "master.idx"
        if data is None:
            q_counts["master.idx refused: " + lab] += 1
            return None, "missing"
    if data[:2] == b"\x1f\x8b":
        try:
            data = gzip.decompress(data)
        except Exception as e:                                # noqa: BLE001
            q_counts["gzip unreadable: " + type(e).__name__] += 1
            return None, "unreadable"
    return data.decode("latin-1"), src


# ------------------------------------------------------------------------------------------------ insider data sets
NEED = {"SUBMISSION": ["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERCIK"],
        "REPORTINGOWNER": ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP"],
        "NONDERIV_TRANS": ["ACCESSION_NUMBER", "TRANS_DATE", "TRANS_CODE", "TRANS_SHARES", "TRANS_PRICEPERSHARE"]}


def _member(z, stem):
    for nm in z.namelist():
        if os.path.basename(nm).upper() == stem + ".TSV":
            return nm
    return None


def _rows(z, nm, cols, c):
    """yield lists of the wanted columns of a tab-separated member; malformed lines are counted"""
    with z.open(nm) as fb:
        f = io.TextIOWrapper(fb, encoding="utf-8-sig", errors="replace", newline="")
        hdr = [h.strip().strip('"').upper() for h in f.readline().rstrip("\r\n").split("\t")]
        idx = [hdr.index(x) if x in hdr else -1 for x in cols]
        if min(idx) < 0:
            raise KeyError("column")
        n = len(hdr)
        for line in f:
            line = line.rstrip("\r\n")
            if not line:
                continue
            p = line.split("\t")
            if len(p) != n:
                c["malformed lines (%s)" % os.path.basename(nm).split(".")[0]] += 1
                continue
            yield [p[i] for i in idx]


def readme_extract(z):
    """what the zip's own readme says about the relationship words and the date forms, as yes / no and pattern names
    only (no text of the readme is copied: it could hold an example name)"""
    for nm in z.namelist():
        low = nm.lower()
        if ("readme" in low or "metadata" in low) and not low.endswith(".tsv"):
            try:
                txt = z.read(nm)[:5_000_000].decode("utf-8", "replace")
            except Exception:                                 # noqa: BLE001
                return "%s (unreadable)" % os.path.basename(nm)
            txt = re.sub(r"<[^>]+>", " ", txt)
            i = txt.find("RPTOWNER_RELATIONSHIP")
            seg = txt[i:i + 1500] if i >= 0 else ""
            words = ["%s %s" % (w, "yes" if re.search(w, seg, re.I) else "no")
                     for w in ("Director", "Officer", "TenPercentOwner", "Other")]
            pats = sorted(set(re.findall(r"\b(?:DD-MON-YYYY|DD-MON-YY|YYYY-MM-DD|MM/DD/YYYY|YYYYMMDD|DD/MM/YYYY)\b",
                                         txt, re.I)))
            return "%s: RPTOWNER_RELATIONSHIP described %s; near it: %s; date patterns named: %s" % (
                re.sub(r"[^A-Za-z0-9._-]", "", os.path.basename(nm))[:60], "yes" if i >= 0 else "no",
                ", ".join(words), ", ".join(p.upper() for p in pats) or "none")
    return None


def read_insider_zip(data, c, info):
    """-> dict of arrays (unaggregated per owner) or None when the quarter is incomplete or unreadable; counts into c.
    Any error while reading one quarter's zip makes that quarter missing (counted by the KIND of the error only)."""
    try:
        return _read_insider_zip(data, c, info)
    except Exception as e:                                    # noqa: BLE001  (kind only, never its text)
        c["quarter unreadable: " + type(e).__name__] += 1
        return None


def _read_insider_zip(data, c, info):
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except Exception as e:                                    # noqa: BLE001
        c["zip unreadable: " + type(e).__name__] += 1
        return None
    info.setdefault("members", sorted(os.path.basename(n) for n in z.namelist()))
    rx = readme_extract(z)
    if rx and "readme" not in info:
        info["readme"] = rx
    names = {}
    for stem in NEED:
        nm = _member(z, stem)
        if nm is None:
            c["incomplete: no %s file" % stem] += 1
            return None
        names[stem] = nm
    try:
        sub, doc_other = {}, set()
        for acc, fd, dt, iss in _rows(z, names["SUBMISSION"], NEED["SUBMISSION"], c):
            acc, dt = acc.strip(), dt.strip().strip('"').upper()
            c["submissions read"] += 1
            if dt not in ("4", "4/A"):
                doc_other.add(acc)
                continue
            fday, icik = parse_day(fd), parse_cik(iss)
            c["date forms seen: " + shape(fd.strip())] += 1
            if icik is None:
                sub[acc] = "bad issuer"
            elif fday is None:
                sub[acc] = "bad filing date"
            elif not in_range(fday):
                sub[acc] = "filing date out of range"
            else:
                sub[acc] = (icik, fday, 1 if dt == "4/A" else 0)
        own = {}
        for acc, ocik, rel in _rows(z, names["REPORTINGOWNER"], NEED["REPORTINGOWNER"], c):
            acc = acc.strip()
            if not isinstance(sub.get(acc), tuple):
                continue
            c["owner rows of form 4 read"] += 1
            o = parse_cik(ocik)
            if o is None:
                c["owner rows: unreadable owner number"] += 1
                continue
            roles, unknown, form = parse_rel(rel)
            c["relationship form: " + form] += 1
            for w in unknown:
                c["relationship: unknown word (length %d)" % len(w)] += 1
            d = own.setdefault(acc, {})
            prev = d.get(o, (0, 0))
            d[o] = (prev[0] | ("O" in roles), prev[1] | ("D" in roles))   # the same owner twice: roles joined
        cols = {k: [] for k, _ in INS_KEYS + INS_VALS}
        for acc, td, code, sh, pr in _rows(z, names["NONDERIV_TRANS"], NEED["NONDERIV_TRANS"], c):
            acc = acc.strip()
            c["insider rows read"] += 1
            code = code.strip().strip('"').upper()
            if code not in ("P", "S"):
                c["left out: code not P or S"] += 1
                continue
            s = sub.get(acc)
            if s is None:
                c["left out: " + ("not Form 4 or 4/A" if acc in doc_other else "no submission row")] += 1
                continue
            if not isinstance(s, tuple):
                c["left out: " + s] += 1
                continue
            owners = own.get(acc)
            if not owners:
                c["left out: no owner row"] += 1
                continue
            tday = parse_day(td)
            c["date forms seen: " + shape(td.strip())] += 1
            if tday is None:
                c["left out: bad trade date"] += 1
                continue
            if not in_range(tday):
                c["left out: trade date out of range"] += 1
                continue
            shares, st = parse_num(sh)
            if st != "ok":
                c["left out: shares %s" % ("missing" if st == "empty" else "unreadable")] += 1
                continue
            if shares == 0:
                c["left out: shares zero"] += 1
                continue
            price, st = parse_num(pr)
            if st == "bad":
                c["left out: price unreadable"] += 1
                continue
            if st == "empty":
                c["kept without a price (adds 0 dollars)"] += 1
                price = 0.0
            c["insider rows kept"] += 1
            for o, (off, dire) in owners.items():
                cols["issuer"].append(s[0]); cols["owner"].append(o); cols["tday"].append(tday)
                cols["fday"].append(s[1]); cols["code"].append(1 if code == "P" else 2); cols["amend"].append(s[2])
                cols["usd"].append(shares * price); cols["shares"].append(shares); cols["rows"].append(1)
                cols["officer"].append(int(off)); cols["director"].append(int(dire))
    except KeyError:
        c["incomplete: a needed column is missing"] += 1
        return None
    return {k: np.asarray(cols[k], dtype=np.float64 if k in ("usd", "shares") else np.int64)
            for k, _ in INS_KEYS + INS_VALS}


def aggregate(d, c, final=False):
    """sum per key (issuer, owner, tday, fday, code, amend); officer / director joined; sorted by INS_SORT.
    final=False keeps wide types for a later sum; final=True gives the contract's types."""
    n = len(d["issuer"])
    wide = {k: (np.float64 if k in ("usd", "shares") else np.int64) for k, _ in INS_KEYS + INS_VALS}
    types = dict(INS_KEYS + INS_VALS) if final else wide
    if n == 0:
        return {k: np.zeros(0, dtype=types[k]) for k in types}
    order = np.lexsort([d[k] for k in reversed(INS_SORT)])
    s = {k: np.asarray(v)[order] for k, v in d.items()}
    brk = np.zeros(n, dtype=bool)
    brk[0] = True
    for k in INS_SORT:
        brk[1:] |= s[k][1:] != s[k][:-1]
    start = np.flatnonzero(brk)
    out = {k: s[k][start] for k, _ in INS_KEYS}
    out["usd"] = np.add.reduceat(s["usd"].astype(np.float64), start)
    out["shares"] = np.add.reduceat(s["shares"].astype(np.float64), start)
    rows = np.add.reduceat(s["rows"].astype(np.int64), start)
    if (rows > 65535).any():
        c["rows count capped at 65535"] += int((rows > 65535).sum())
    out["rows"] = np.minimum(rows, 65535)
    out["officer"] = np.maximum.reduceat(s["officer"].astype(np.int64), start)
    out["director"] = np.maximum.reduceat(s["director"].astype(np.int64), start)
    return {k: out[k].astype(types[k]) for k in types}


# ------------------------------------------------------------------------------------------------ packing
def pack(arrays):
    """-> (raw npz bytes, sha256, payload text)"""
    b = io.BytesIO()
    np.savez(b, **arrays)
    raw = b.getvalue()
    comp = zlib.compress(raw, 9)
    txt = base64.b64encode(comp).decode("ascii")
    return raw, hashlib.sha256(raw).hexdigest(), txt


FILE_TEMPLATE = '''"""Packed SEC records for the unusual-trades test (T011): %(what)s.
Made by tools/unusual/sec_pack.py from the SEC's public files; numbers only (contract: UT_BUILD_NOTES_v1.md
section 2). load() returns a dict of numpy arrays of equal length and refuses data whose SHA256 does not match."""
import base64
import hashlib
import io
import zlib

import numpy

VERSION = %(version)r
MADE = %(made)r
SPAN = %(span)r
MISSING = %(missing)r
ROWS = %(rows)d
SHA256 = %(sha)r
%(extra)s
PAYLOAD = """
%(payload)s
"""


def load():
    try:
        raw = zlib.decompress(base64.b64decode(PAYLOAD))
    except Exception:
        raise ValueError("packed data damaged")
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("packed data refused: SHA256 does not match")
    with numpy.load(io.BytesIO(raw), allow_pickle=False) as z:
        d = {k: z[k] for k in z.files}
    if {len(v) for v in d.values()} != {ROWS}:
        raise ValueError("packed data refused: array lengths differ from ROWS")
    return d
'''


def file_text(what, span, arrays, made, extra="", missing=()):
    raw, sha, txt = pack(arrays)
    lines = "\n".join(txt[i:i + 100] for i in range(0, len(txt), 100))
    rows = len(next(iter(arrays.values())))
    return FILE_TEMPLATE % {"what": what, "missing": list(missing), "version": VERSION, "made": made, "span": span, "rows": rows,
                            "sha": sha, "extra": extra, "payload": lines}, sha, rows


def quarters(first, last):
    y, q = first
    while (y, q) <= last:
        yield y, q
        y, q = (y, q + 1) if q < 4 else (y + 1, 1)


def parse_q(s):
    m = re.match(r"^(\d{4})Q([1-4])$", s.strip().upper())
    if not m:
        raise SystemExit("quarter must look like 2005Q1")
    return int(m.group(1)), int(m.group(2))


def qname(yq):
    return "%dQ%d" % yq


# ------------------------------------------------------------------------------------------------ main
def run(out_dir, first, last, fx, max_bytes=MAX_FILE_BYTES):
    made = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lib = os.path.join(out_dir, "lib")
    os.makedirs(lib, exist_ok=True)
    for f in os.listdir(lib):
        if f.startswith("ut_in_") and f.endswith(".py"):
            os.remove(os.path.join(lib, f))
    st = {"stage": "start", "qform": collections.OrderedDict(), "qins": collections.OrderedDict(),
          "files": [], "info": {}, "missing_forms": [], "missing_ins": [], "agg": collections.Counter()}
    try:
        _run(st, lib, first, last, fx, made, max_bytes)
        nf, ni = len(st["missing_forms"]), len(st["missing_ins"])
        st["stage"] = "done" if nf + ni == 0 else \
            "done with %d missing quarters (form index %d, insider data sets %d)" % (nf + ni, nf, ni)
    except Exception as e:                                    # noqa: BLE001  (kind only, never its text)
        st["stage"] = "stopped at stage '%s' (%s)" % (st["stage"], type(e).__name__)
    write_status(out_dir, st, first, last, fx)
    return st["stage"]


def _run(st, lib, first, last, fx, made, max_bytes):
    st["stage"] = "form index"
    rows = []
    for y, q in quarters(first, last):
        c = collections.Counter()
        text, src = get_index(fx, y, q, c)
        c["source: " + src] += 1
        got = read_index(text, c) if text is not None else []
        if text is not None and c["index lines"] == 0:        # a 200 answer that is not an index (e.g. a web page)
            del c["source: " + src]
            src = src + " without index lines"
            c["source: " + src] += 1
            text = None
        if text is None:
            st["missing_forms"].append(qname((y, q)))
        else:
            rows.extend(got)
        st["qform"][qname((y, q))] = c
        say("form index %s: %s, kept %d" % (qname((y, q)), src, sum(c["kind %d" % k] for k in range(1, 5))))
    a = np.asarray(sorted(set(rows)), dtype=np.int64).reshape(-1, 4)
    forms = {k: a[:, i].astype(t) for i, (k, t) in enumerate(FORM_COLS)}
    txt, sha, n = file_text("form index lines of the kept form types", (qname(first), qname(last)), forms, made,
                            extra="MFORMS = %r\nKINDS = %r\n" % (MFORMS, KIND_NAME), missing=st["missing_forms"])
    if len(txt.encode()) >= max_bytes:
        raise OverflowError("forms file too large")
    _write(st, lib, "ut_in_forms.py", txt, sha, n)

    st["stage"] = "insider data sets"
    ins_first = max(first, INSIDER_FIRST)
    by_year = collections.defaultdict(list)
    for y, q in quarters(ins_first, last):
        c = collections.Counter()
        data, lab = fx.get(INSIDER_PATH % (y, q))
        if data is None:
            c["zip not served: " + lab] += 1
            st["missing_ins"].append(qname((y, q)))
        else:
            d = read_insider_zip(data, c, st["info"])
            if d is None:
                st["missing_ins"].append(qname((y, q)))
            else:
                d = aggregate(d, c)
                yrs = d["fday"] // 10000
                for yr in np.unique(yrs):
                    m = yrs == yr
                    by_year[int(yr)].append({k: v[m] for k, v in d.items()})
        st["qins"][qname((y, q))] = c
        say("insider data set %s: read %d, kept %d" % (qname((y, q)), c["insider rows read"], c["insider rows kept"]))

    st["stage"] = "insider packing"
    years = {}
    for yr, parts in sorted(by_year.items()):
        d = {k: np.concatenate([p[k] for p in parts]) for k, _ in INS_KEYS + INS_VALS}
        years[yr] = aggregate(d, st["agg"], final=True)
    if not years:
        return
    est = {yr: len(file_text("x", ("", ""), v, made)[0].encode()) for yr, v in years.items()}
    groups, cur, size = [], [], 0
    for yr in sorted(years):
        if cur and size + est[yr] > max_bytes * SPLIT_TARGET:
            groups.append(cur)
            cur, size = [], 0
        cur.append(yr)
        size += est[yr]
    groups.append(cur)
    what = "insider trades (Form 4 and 4/A, codes P and S), filing years %d to %d"
    final = []
    while groups:
        g = groups.pop(0)
        arr = _concat_sorted([years[yr] for yr in g])
        txt, sha, n = file_text(what % (g[0], g[-1]), (qname(ins_first), qname(last)), arr, made,
                                missing=st["missing_ins"])           # the widest SPAN and MISSING: an upper bound
        if len(txt.encode()) >= max_bytes:
            if len(g) == 1:
                raise OverflowError("one filing year alone is over the size limit")
            h = len(g) // 2
            groups[0:0] = [g[:h], g[h:]]
            continue
        final.append((g, arr))
    # spans follow each other without a gap from the first quarter to the last, so every missing quarter is named
    # in the MISSING list of the file whose span holds it
    start = ins_first
    for i, (g, arr) in enumerate(final, 1):
        end = last if i == len(final) else min(last, (g[-1], 4))
        miss = [m for m in st["missing_ins"] if qname(start) <= m <= qname(end)]
        txt, sha, n = file_text(what % (g[0], g[-1]), (qname(start), qname(end)), arr, made, missing=miss)
        if len(txt.encode()) >= max_bytes:
            raise OverflowError("insider file over the size limit")
        _write(st, lib, "ut_in_insider_%d.py" % i, txt, sha, n)
        start = (end[0] + 1, 1) if end[1] == 4 else (end[0], end[1] + 1)


def _concat_sorted(parts):
    d = {k: np.concatenate([p[k] for p in parts]) for k, _ in INS_KEYS + INS_VALS}
    order = np.lexsort([d[k] for k in reversed(INS_SORT)])
    return {k: v[order] for k, v in d.items()}


def _write(st, lib, name, txt, sha, n):
    b = txt.encode("ascii")
    with open(os.path.join(lib, name), "wb") as f:
        f.write(b)
    st["files"].append((name, n, len(b), hashlib.sha256(b).hexdigest(), sha))
    say("wrote %s: %d rows, %d bytes" % (name, n, len(b)))


def write_status(out_dir, st, first, last, fx):
    L = ["# SEC records packed for the unusual-trades test (counts only)", "",
         "%s | span %s to %s | state: %s" % (VERSION, qname(first), qname(last), st["stage"]), "",
         "## Files", "| file | rows | bytes | sha256 of the file | SHA256 of the packed arrays |", "|---|---|---|---|---|"]
    for name, n, b, fsha, psha in st["files"]:
        L.append("| %s | %d | %d | %s | %s |" % (name, n, b, fsha, psha))
    if not st["files"]:
        L.append("| (none) | - | - | - | - |")
    L += ["", "## Requests", "requests sent: %d" % fx.requests,
          "failed tries by kind and HTTP status: " +
          (", ".join("%s %s: %d" % (k, s if s is not None else "-", v) for (k, s), v in sorted(
              fx.fails.items(), key=lambda x: (x[0][0], str(x[0][1])))) or "none"),
          "quarters without a form index: %s" % (", ".join(st["missing_forms"]) or "none"),
          "quarters without a usable insider data set: %s" % (", ".join(st["missing_ins"]) or "none")]
    L += ["", "## Form index by quarter (lines kept by kind: 1 merger form, 2 8-K, 3 first 13D, 4 13D amendment)",
          "| quarter | source | index lines | kind 1 | kind 2 | kind 3 | kind 4 | kept form, unreadable |",
          "|---|---|---|---|---|---|---|---|"]
    for qn, c in st["qform"].items():
        src = ",".join(k.split(": ", 1)[1] for k in c if k.startswith("source: "))
        L.append("| %s | %s | %d | %d | %d | %d | %d | %d |" % (qn, src, c["index lines"], c["kind 1"], c["kind 2"],
                                                               c["kind 3"], c["kind 4"],
                                                               c["kept form, unreadable cik or date"]))
    L += ["", "## Insider data sets by quarter (transaction rows read, kept, left out by reason)",
          "| quarter | read | kept | left out (reason: count) |", "|---|---|---|---|"]
    for qn, c in st["qins"].items():
        why = "; ".join("%s: %d" % (k[10:], v) for k, v in sorted(c.items()) if k.startswith("left out: "))
        other = "; ".join("%s: %d" % (k, v) for k, v in sorted(c.items())
                          if k.startswith(("incomplete", "zip ", "quarter unreadable", "malformed", "kept without")))
        L.append("| %s | %d | %d | %s |" % (qn, c["insider rows read"], c["insider rows kept"],
                                            "; ".join(x for x in (why, other) if x) or "-"))
    tot = collections.Counter()
    for c in list(st["qins"].values()) + list(st["qform"].values()) + [st.get("agg", {})]:
        tot.update(c)
    L += ["", "## Text forms seen (digits shown as 9, letters as A) and relationship forms (D director, O officer, "
          "T ten-percent owner, X other, - none)"]
    L += ["- %s: %d" % (k, v) for k, v in sorted(tot.items())
          if k.startswith(("date forms seen", "index date forms", "relationship", "owner rows", "rows count"))]
    if st["info"].get("members"):
        L.append("- files in an insider zip: " + ", ".join(st["info"]["members"])[:400])
    if st["info"].get("readme"):
        L.append("- the zip's own readme: " + st["info"]["readme"][:900])
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "status.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(mask(x) for x in L) + "\n")


# ------------------------------------------------------------------------------------------------ selftest
def _tsv(rows):
    return ("\n".join("\t".join(str(x) for x in r) for r in rows) + "\n").encode()


SUB_H = ["ACCESSION_NUMBER", "FILING_DATE", "PERIOD_OF_REPORT", "DATE_OF_ORIG_SUB", "NO_SECURITIES_OWNED",
         "NOT_SUBJECT_SEC16", "FORM3_HOLDINGS_REPORTED", "FORM4_TRANS_REPORTED", "DOCUMENT_TYPE", "ISSUERCIK",
         "ISSUERNAME", "ISSUERTRADINGSYMBOL", "REMARKS"]
OWN_H = ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNERNAME", "RPTOWNER_RELATIONSHIP", "RPTOWNER_TITLE",
         "RPTOWNER_TXT", "RPTOWNER_STREET1", "RPTOWNER_STREET2", "RPTOWNER_CITY", "RPTOWNER_STATE",
         "RPTOWNER_ZIPCODE", "RPTOWNER_STATE_DESC", "FILE_NUMBER"]
TR_H = ["ACCESSION_NUMBER", "NONDERIV_TRANS_SK", "SECURITY_TITLE", "SECURITY_TITLE_FN", "TRANS_DATE", "TRANS_DATE_FN",
        "DEEMED_EXECUTION_DATE", "DEEMED_EXECUTION_DATE_FN", "TRANS_FORM_TYPE", "TRANS_CODE", "EQUITY_SWAP_INVOLVED",
        "EQUITY_SWAP_TRANS_CD_FN", "TRANS_TIMELINESS", "TRANS_TIMELINESS_FN", "TRANS_SHARES", "TRANS_SHARES_FN",
        "TRANS_PRICEPERSHARE", "TRANS_PRICEPERSHARE_FN", "TRANS_ACQUIRED_DISP_CD", "TRANS_ACQUIRED_DISP_CD_FN",
        "SHRS_OWND_FOLWNG_TRANS", "SHRS_OWND_FOLWNG_TRANS_FN", "VALU_OWND_FOLWNG_TRANS", "VALU_OWND_FOLWNG_TRANS_FN",
        "DIRECT_INDIRECT_OWNERSHIP", "DIRECT_INDIRECT_OWNERSHIP_FN", "NATURE_OF_OWNERSHIP", "NATURE_OF_OWNERSHIP_FN"]


def sub_row(acc, fdate, doc, issuer, name="Madeup Issuer Co"):
    r = dict.fromkeys(SUB_H, "")
    r.update(ACCESSION_NUMBER=acc, FILING_DATE=fdate, DOCUMENT_TYPE=doc, ISSUERCIK=issuer, ISSUERNAME=name)
    return [r[h] for h in SUB_H]


def own_row(acc, owner, rel, name="Madeup Person"):
    r = dict.fromkeys(OWN_H, "")
    r.update(ACCESSION_NUMBER=acc, RPTOWNERCIK=owner, RPTOWNERNAME=name, RPTOWNER_RELATIONSHIP=rel)
    return [r[h] for h in OWN_H]


def tr_row(acc, tdate, code, shares, price):
    r = dict.fromkeys(TR_H, "")
    r.update(ACCESSION_NUMBER=acc, TRANS_DATE=tdate, TRANS_CODE=code, TRANS_SHARES=shares, TRANS_PRICEPERSHARE=price)
    return [r[h] for h in TR_H]


def make_zip(parts):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for nm, data in parts.items():
            z.writestr(nm, data)
    return b.getvalue()


def index_text(lines):
    head = ("Description:           Master Index of EDGAR Dissemination Feed\nLast Data Received:    made up\n\n"
            "CIK|Company Name|Form Type|Date Filed|Filename\n"
            "--------------------------------------------------------------------------------\n")
    return head + "\n".join("%s|%s|%s|%s|edgar/data/%s/x.txt" % (c, n, f, d, c) for c, n, f, d in lines) + "\n"


def selftest():
    tmp = tempfile.mkdtemp(prefix="sec_pack_selftest_")
    try:
        mir = os.path.join(tmp, "mirror")
        p = os.path.join(mir, (INDEX_PATH % (2006, 1, "master.gz")).strip("/"))
        os.makedirs(os.path.dirname(p))
        with open(p, "wb") as f:
            f.write(gzip.compress(index_text([
                (1234567, "Madeup Co", "425", "2006-01-05"), (1234567, "Madeup Co", "425/A", "2006-01-06"),
                (1234567, "Madeup Co", "8-K", "2006-01-05"), (1234567, "Madeup Co", "SC 13D", "2006-02-01"),
                (7654321, "Other Co", "SC 13D/A", "2006-03-01"), (7654321, "Other Co", "4", "2006-03-01")]).encode()))
        p = os.path.join(mir, (INSIDER_PATH % (2006, 1)).strip("/"))
        os.makedirs(os.path.dirname(p))
        with open(p, "wb") as f:
            f.write(make_zip({
                "SUBMISSION.tsv": _tsv([SUB_H, sub_row("a1", "15-FEB-2006", "4", 1234567)]),
                "REPORTINGOWNER.tsv": _tsv([OWN_H, own_row("a1", 2222222, "Director,Officer")]),
                "NONDERIV_TRANS.tsv": _tsv([TR_H, tr_row("a1", "10-FEB-2006", "P", 100, 10),
                                            tr_row("a1", "10-FEB-2006", "P", 50, ""),
                                            tr_row("a1", "13-FEB-2006", "A", 5, 1)])}))
        out = os.path.join(tmp, "out")
        ok = run(out, (2006, 1), (2006, 1), Fetcher(BASE, mirror=mir)) == "done"
        sys.path.insert(0, os.path.join(out, "lib"))
        import ut_in_forms                                    # noqa: E402
        import ut_in_insider_1                                # noqa: E402
        f, i = ut_in_forms.load(), ut_in_insider_1.load()
        good = (ok and f["kind"].tolist() == [1, 2, 3, 4] and f["form"].tolist() == [1, 0, 0, 0]
                and i["rows"].tolist() == [2] and abs(float(i["usd"][0]) - 1000.0) < 1e-6
                and i["officer"].tolist() == [1] and i["director"].tolist() == [1])
        print("SEC PACK SELFTEST %s" % ("OK" if good else "FAILED"))
        return good
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?")
    ap.add_argument("--first", default="2005Q1")
    ap.add_argument("--last", default="2025Q4")
    ap.add_argument("--cache")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--base", default=BASE, help=argparse.SUPPRESS)            # tests: a local server
    ap.add_argument("--mirror", help=argparse.SUPPRESS)                        # tests: a local folder
    ap.add_argument("--max-bytes", type=int, default=MAX_FILE_BYTES, help=argparse.SUPPRESS)
    ap.add_argument("--wait", type=float, default=2.0, help=argparse.SUPPRESS)
    ap.add_argument("--min-interval", type=float, default=0.25, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.selftest:
        return 0 if selftest() else 1
    if not a.out:
        ap.error("OUT_DIR is needed")
    first, last = parse_q(a.first), parse_q(a.last)
    fx = Fetcher(a.base, cache=a.cache, mirror=a.mirror, min_interval=a.min_interval, wait=a.wait)
    if a.mirror is None and not SEC_UA:
        st = {"stage": "not started: no SEC user agent in the environment", "qform": {}, "qins": {}, "files": [],
              "info": {}, "missing_forms": [], "missing_ins": []}
        write_status(a.out, st, first, last, fx)
        say(st["stage"])
        return 4
    state = run(a.out, first, last, fx, max_bytes=a.max_bytes)
    say("state: " + state)
    if state == "done":
        return 0                                              # nothing missing
    return 3 if state.startswith("done with") else 2          # 3: files written with gaps; 2: stopped


def entry(argv=None):
    """exit codes: 0 done, nothing missing; 3 files written with missing quarters; 2 stopped; 4 no SEC header"""
    try:
        return main(argv)
    except SystemExit:
        raise
    except BaseException as e:                                # noqa: BLE001  (kind only, never its text)
        print(mask("sec_pack stopped: %s" % type(e).__name__), flush=True)
        return 2


if __name__ == "__main__":
    sys.exit(entry())
