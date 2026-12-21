"""b3_datacheck_v2: B3 stage 1, data check of the 45 set-aside markets (docs/research/b3/STAGE1_DATA_CHECK.md).

Version 2 = version 1 with the corrections of docs/research/b3/CHECK_B3_DATACHECK_V1.md (M1-M4, S1-S5, S7-S9).

Reads ONLY the two catalogs, manifests and LOCK files written by the readers (work\\bbg, work\\lseg), the registered
list lib\\untouched_markets.csv and (optional, for one seal check) lib\\lseg_untouched.csv. Opens no table, no workbook,
no Panel; writes no file; imports no pandas, numpy, bbgdata or lsegdata (their versions are read as text). Prints names,
dates (YYYY-MM), counts and status words. The report is assembled in memory and printed only if every cell passes the
self-check; otherwise only "SELF-CHECK FAIL". A missing or unreadable input gives ONE line
"DATA CHECK NOT COMPLETE | <input> | <error type>" and nothing else; any other error "JOB ERROR | <error type>".

Runner: cwd = Documents\\WRDS results\\local, BBG_WORK = local\\work (catalogs in work\\bbg and work\\lseg).
"""
import builtins
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys
import time

VERSION = "b3_datacheck-2.0.0"
MIN_MONTHS = 120                      # the B3 plan's rule: at least 120 months with a monthly observation
REG_BBG_LOCK = "d85a46cb2853646b24796f294f3ccab1d1507188c402e978fd59f5196ea41fc9"   # docs/research/bbg/LOCK_v2.json
REG_LSEG_LOCK = "90322681b9f989cc24393ae7de4fe24bf5af2f32074ffa6400b1cbed09c4074c"  # docs/research/lseg/LOCK_LSEG_v5.json
N_CLASS = {"commodity": 11, "currency": 15, "bond": 19}

# --------------------------------------------------------------------------------------------- markets and inputs
COMMODITIES = ["cocoa", "lean hogs", "feeder cattle", "KC wheat", "soybean meal", "soybean oil", "aluminium", "zinc",
               "nickel", "lead", "gasoil"]
CURRENCIES = ["CNY", "TWD", "INR", "IDR", "MYR", "THB", "PHP", "CLP", "COP", "PEN", "TRY", "PLN", "HUF", "CZK", "RUB"]
BONDS = ["Korea", "China", "India", "Indonesia", "Thailand", "Malaysia", "Taiwan", "Philippines", "Brazil", "Mexico",
         "Colombia", "Chile", "Peru", "South Africa", "Poland", "Hungary", "Czech Republic", "Turkey", "Russia"]
CCY_COUNTRY = {"CNY": "China", "TWD": "Taiwan", "INR": "India", "IDR": "Indonesia", "MYR": "Malaysia",
               "THB": "Thailand", "PHP": "Philippines", "CLP": "Chile", "COP": "Colombia", "PEN": "Peru",
               "TRY": "Turkey", "PLN": "Poland", "HUF": "Hungary", "CZK": "Czech Republic", "RUB": "Russia"}
ISO2 = {"Korea": "KR", "China": "CN", "India": "IN", "Indonesia": "ID", "Thailand": "TH", "Malaysia": "MY",
        "Taiwan": "TW", "Philippines": "PH", "Brazil": "BR", "Mexico": "MX", "Colombia": "CO", "Chile": "CL",
        "Peru": "PE", "South Africa": "ZA", "Poland": "PL", "Hungary": "HU", "Czech Republic": "CZ", "Turkey": "TR",
        "Russia": "RU"}
COMMOD_ROOT = {"cocoa": "CC", "lean hogs": "LH", "feeder cattle": "FC", "KC wheat": "KW", "soybean meal": "SM",
               "soybean oil": "BO", "aluminium": "LA", "zinc": "LX", "nickel": "LN", "lead": "LL", "gasoil": "QS"}
LME = ("aluminium", "zinc", "nickel", "lead")
# M2: the about-12-month point per root. File 1 'Curves' = the registered '~12m' generic of
# docs/data_requests/build_bloomberg.py ALT; file 5 'ComCurve' holds generics 2..12 only
# (docs/data_requests/build_bloomberg_v5.py COM_CURVE): the same generic for the six roots with 5 or 8 deliveries a
# year, 12 for the monthly roots (gasoil, LME metals). LSEG: the pulled point nearest to 12 months.
FAR_CURVES = {"CC": 6, "LH": 7, "FC": 6, "KW": 6, "SM": 8, "BO": 8, "LA": 13, "LX": 13, "LN": 13, "LL": 13, "QS": 13}
FAR_COMCURVE = {"CC": 6, "LH": 7, "FC": 6, "KW": 6, "SM": 8, "BO": 8, "LA": 12, "LX": 12, "LN": 12, "LL": 12,
                "QS": 12}
FAR_LSEG_NOTE = {"lean hogs": "LSEG pulled c1-c6 only: c6 is the nearest point to the registered generic 7"}

# LSEG candidates already pulled (LOCK_LSEG_v5): per|fn:code|field. Monthly unless the key starts with D|.
LSEG_COMMOD = {
    "cocoa": {"return_index": ["M|DS:GSCCEXR|X"], "front": ["M|HP:CCc1|CLOSE"], "second": ["M|HP:CCc2|CLOSE"],
              "far": ["M|HP:CCc6|CLOSE"], "daily_front": ["D|HP:CCc1|CLOSE"], "daily_second": ["D|HP:CCc2|CLOSE"]},
    "lean hogs": {"return_index": ["M|DS:GSLHEXR|X"], "front": ["M|HP:LHc1|CLOSE"], "second": ["M|HP:LHc2|CLOSE"],
                  "far": ["M|HP:LHc6|CLOSE"], "daily_front": ["D|HP:LHc1|CLOSE"], "daily_second": ["D|HP:LHc2|CLOSE"]},
    "feeder cattle": {"return_index": ["M|DS:GSFCEXR|X"], "front": ["M|HP:FCc1|CLOSE"],
                      "second": ["M|HP:FCc2|CLOSE"], "far": ["M|HP:FCc6|CLOSE"]},
    "KC wheat": {"return_index": ["M|DS:GSKWEXR|X"], "front": ["M|HP:KWc1|CLOSE"], "second": ["M|HP:KWc2|CLOSE"],
                 "far": ["M|HP:KWc6|CLOSE"], "daily_front": ["D|HP:KWc1|CLOSE"], "daily_second": ["D|HP:KWc2|CLOSE"]},
    "soybean meal": {"front": ["M|HP:SMc1|CLOSE"], "second": ["M|HP:SMc2|CLOSE"], "far": ["M|HP:SMc8|CLOSE"],
                     "daily_front": ["D|HP:SMc1|CLOSE"], "daily_second": ["D|HP:SMc2|CLOSE"]},
    "soybean oil": {"front": ["M|HP:BOc1|CLOSE"], "second": ["M|HP:BOc2|CLOSE"], "far": ["M|HP:BOc8|CLOSE"],
                    "daily_front": ["D|HP:BOc1|CLOSE"], "daily_second": ["D|HP:BOc2|CLOSE"]},
    "aluminium": {"return_index": ["M|DS:GSIAEXR|X"], "front": ["M|DS:LAHCASH|X"], "far_3m": ["M|DS:LAH3MTH|X"]},
    "zinc": {"return_index": ["M|DS:GSIZEXR|X"], "front": ["M|DS:LZZCASH|X"], "far_3m": ["M|DS:LZZ3MTH|X"]},
    "nickel": {"return_index": ["M|DS:GSIKEXR|X"], "front": ["M|DS:LNICASH|X"], "far_3m": ["M|DS:LNI3MTH|X"]},
    "lead": {"return_index": ["M|DS:GSILEXR|X"], "front": ["M|DS:LEDCASH|X"], "far_3m": ["M|DS:LED3MTH|X"]},
    "gasoil": {"return_index": ["M|DS:GSGOEXR|X"], "front": ["M|HP:LGOc1|CLOSE"], "second": ["M|HP:LGOc2|CLOSE"],
               "far": ["M|HP:LGOc12|CLOSE"], "daily_front": ["D|HP:LGOc1|CLOSE"], "daily_second": ["D|HP:LGOc2|CLOSE"]},
}
_FWD = {"CNY": "CNY1MNDF= CNY3MNDF= CNH1M= CNH3M= CNH1MO= CNH3MO=", "TWD": "TWD1MNDF= TWD3MNDF=",
        "INR": "INR1MNDF= INR3MNDF= INR1MO= INR3MO=", "IDR": "IDR1MNDF= IDR3MNDF=", "MYR": "MYR1MNDF= MYR3MNDF=",
        "THB": "THB1M= THB3M=", "PHP": "PHP1MNDF= PHP3MNDF=", "CLP": "CLP1MNDF= CLP3MNDF=",
        "COP": "COP1MNDF= COP3MNDF=", "PEN": "PEN1MNDF= PEN3MNDF=", "TRY": "TRY1M= TRY3M= TRY1MO= TRY3MO=",
        "PLN": "PLN1M= PLN3M= PLN1MO= PLN3MO=", "HUF": "HUF1M= HUF3M= HUF1MO= HUF3MO=", "CZK": "CZK1M= CZK3M=",
        "RUB": ""}
LSEG_FX = {}
for _c in CURRENCIES:
    _d = {"spot": (["M|RH:%s=|BID" % _c] if _c != "RUB" else []) + (["M|RH:CNH=|BID"] if _c == "CNY" else []),
          "forward": ["M|RH:%s|BID" % x for x in _FWD[_c].split()]}
    if _c in ("CNY", "INR", "TRY", "PLN", "HUF"):
        _d["spot_daily"] = ["D|HP:%s=|BID" % _c]
    LSEG_FX[_c] = _d
LSEG_CPI = {"Korea": "M|DS:KOCONPRCF|X", "China": "M|DS:CHCONPRCF|X", "India": "M|DS:INCONPRCF|X",
            "Brazil": "M|DS:BRCONPRCF|X", "Mexico": "M|DS:MXCONPRCF|X"}
LSEG_GUESS = {"M|DS:CHCONPRCF|X"}      # Datastream country code CH assumed to be China
BBG_CPI = {"India": ("INFUTOTY Index", "India CPI y/y"), "Indonesia": ("IDCPIY Index", "Indonesia CPI y/y"),
           "Turkey": ("TUCPIY Index", "Turkey CPI y/y"), "Poland": ("POCPIYOY Index", "Poland CPI y/y"),
           "Russia": ("RUCPIYOY Index", "Russia CPI y/y ?")}
BBG_POLICY = {"Brazil": ("BZSTSETA Index", "Brazil Selic target"), "India": ("INRPYLD Index", "RBI repo ?"),
              "Korea": ("KORP7D Index", "Bank of Korea ?"), "China": ("CHLR12M Index", "China 1y loan prime rate ?"),
              "Turkey": ("TUBR1W Index", "Turkey 1w repo ?"), "Indonesia": ("IDBIRATE Index", "Indonesia BI rate ?"),
              "Poland": ("PORERATE Index", "Poland reference rate ?")}
PROPOSED = {("bond", "yield_long"): lambda m: ["%s10YT=RR" % ISO2[m]],
            ("currency", "spot"): lambda m: ["RUB="] if m == "RUB" else [],
            ("currency", "forward"): lambda m: ["RUB1M=", "RUB3M="] if m == "RUB" else []}
# S5: series related to the 45 markets that are in a lock WITHOUT the held-back flag (names only, by code)
KOREA_RELATED = [("BBG", ("3", "RatesFutExtra", "KE1 Comdty", "PX_LAST")),
                 ("BBG", ("3", "RatesFutExtra", "KAA1 Comdty", "PX_LAST")),
                 ("LSEG", ("M", "HP", "KTBC1", "CLOSE")), ("LSEG", ("M", "HP", "10TBC1", "CLOSE")),
                 ("LSEG", ("M", "HP", "LKTBC1", "CLOSE"))]
PATTERN_PROBES = ["RUB=", "RUB3M=", "KR10YT=RR", "ZA10YT=RR", "KTBC1", "10TBC1"]

GATING = {"commodity": ("return_index", "front", "far"), "currency": ("spot", "forward"), "bond": ("yield_long",)}
# M1: Value holds no commodities (gm/book.py keeps Value for fx_, bd_, eq_ only; SPEC_Value item 4) -> None = n/a
RULES = {
    "commodity": {"trend": [("return_index",)], "carry": [("front",), ("far",)], "value": None,
                  "econ": [("return_index",)]},
    "currency": {"trend": [("spot",), ("forward", "local_rate_3m")], "carry": [("forward", "local_rate_3m")],
                 "value": [("spot",), ("local_cpi",)], "econ": [("spot",), ("free_themes",)]},
    "bond": {"trend": [("yield_long",), ("local_rate_3m",)], "carry": [("yield_long",), ("local_rate_3m",)],
             "value": [("yield_long",), ("local_cpi",)], "econ": [("yield_long",), ("free_themes",)]},
}
FREE_POSSIBLE = {"spot", "local_rate_3m", "local_cpi", "free_themes"}
NEW_CODE_KINDS = {"forward"}          # S3: the engine reads local 3-month rates, never forwards
WORD_ORDER = ["no licensed", "guess", "open", "new code", "yes"]      # worst first
WORDS = WORD_ORDER + ["n/a"]
FREE_NOT_CHECKED = ("free sources not checked: month-end EM 10-year yields (stooq), front futures on Yahoo (cocoa, "
                    "lean hogs, feeder cattle, KC wheat, soybean meal, soybean oil), OECD CPI and 3-month rates, BIS "
                    "exchange-rate indexes, free FX spot (FRED H10 / Yahoo / stooq)")

# --------------------------------------------------------------------------------------------- self-check report
FLOATY = re.compile(
    r"\d[.,\u00b7\u066b]\d"                       # 1.5  1,5  1.5 with a middle dot or an Arabic decimal sign
    r"|(?<![\w])[.,\u00b7\u066b]\d"               # .5  -.75
    r"|\d[.,\u00b7\u066b](?![\w])"                # 5.   5,
    r"|\d \d{3}(?!\d)"                            # 1 234
    r"|(?<![A-Za-z0-9])\d+[eE][-+]?\d+(?![A-Za-z0-9])"     # 1e5 1e+16
    r"|(?<![A-Za-z])(nan|infinity|inf)(?![A-Za-z])", re.I)
HEX64 = re.compile(r"^[0-9a-f]{64}$")
VERSIONISH = re.compile(r"^([a-z][a-z0-9_]*-)?\d+\.\d+(\.\d+)?([a-z0-9+]*)$")
VERSION_KEYS = {"job", "python", "bbgdata", "lsegdata"}
META_KEYS = VERSION_KEYS | {"job_sha256", "bbg_lock", "lseg_lock", "bbg_catalog", "lseg_catalog", "untouched_csv",
                            "rule", "sealed_access_log", "started", "guard", "seal_warning"}
META_OK = re.compile(r"^[A-Za-z0-9_.:/\\ ()=,+<>\-]*$")


class Refused(Exception):
    """A cell that is not an int or a str, or a str that looks like a decimal number."""


class Report:
    """Lines assembled in memory. Data cells: exactly int or str (no bool, float, numpy scalar, Decimal, date);
    a str cell must not look like a decimal number. META lines: fixed keys; every token is a 64-hex hash, a version
    string (version keys only) or plain text that passes the same scan."""

    def __init__(self):
        self.lines, self.refused, self.cells = [], None, 0

    def _cell(self, v, where):
        if type(v) is int:
            return str(v)
        if type(v) is str:
            if FLOATY.search(v):
                raise Refused("%s: text that looks like a number" % where)
            return v.replace("|", "/").replace("\n", " ")
        raise Refused("%s: type %s" % (where, type(v).__name__))

    def add(self, kind, *cells):
        if self.refused:
            return
        try:
            out = [self._cell(c, "%s line %d cell %d" % (kind, len(self.lines) + 1, i + 1)) for i, c in
                   enumerate(cells)]
        except Refused as e:
            self.refused = str(e)
            return
        self.cells += len(out)
        self.lines.append(" | ".join([kind] + out))

    def meta(self, key, *values):
        if self.refused:
            return
        where = "META line %d" % (len(self.lines) + 1)
        if key not in META_KEYS:
            self.refused = "%s: key not allowed" % where
            return
        txt = []
        for v in values:
            if type(v) is int:
                txt.append(str(v))
                continue
            if type(v) is not str or not META_OK.match(v):
                self.refused = "%s: value of type %s not allowed" % (where, type(v).__name__)
                return
            for tok in v.split():
                if HEX64.match(tok) or (key in VERSION_KEYS and VERSIONISH.match(tok)):
                    continue
                if FLOATY.search(tok):
                    self.refused = "%s: text that looks like a number" % where
                    return
            txt.append(v)
        self.lines.append(" | ".join(["META", key] + txt))

    def final(self):
        """Second pass over the assembled text (every line but META); returns the lines to print."""
        if not self.refused:
            for n, ln in enumerate(self.lines, 1):
                if not ln.startswith("META |") and FLOATY.search(ln):
                    self.refused = "line %d failed the final scan" % n
                    break
        if self.refused:
            return ["SELF-CHECK FAIL | %s | no table printed" % self.refused]
        return self.lines + ["SELF-CHECK PASS | %d cells | all int or str | no decimal-looking text" % self.cells]


# --------------------------------------------------------------------------------------------- guard and errors
class GuardError(Exception):
    pass


class Incomplete(Exception):
    """An input is missing or cannot be read: the check is not complete (M3). Carries a constant name and a type."""

    def __init__(self, which, err):
        super().__init__(which)
        self.which = which
        self.err = type(err).__name__ if isinstance(err, BaseException) else str(err)


class Guard:
    """While active, builtins.open and io.open accept only the listed files, read-only. Anything under a 'sealed'
    folder, any write mode and any other path raise GuardError. Libraries that open files through them (pandas, numpy,
    pathlib, zipfile, codecs) are covered; os.open, _io.open, mmap on a descriptor, os.replace / os.makedirs are not,
    and this job uses none of them."""

    def __init__(self, allowed):
        self.allowed = {os.path.normcase(os.path.realpath(p)) for p in allowed}
        self.opened, self.refused = [], []
        self._orig = None

    def check(self, file, mode):
        if not isinstance(file, (str, bytes, os.PathLike)):
            raise GuardError("open of a non-path object refused")
        p = os.path.normcase(os.path.realpath(os.fsdecode(file)))
        parts = re.split(r"[\\/]+", p.lower())
        if "sealed" in parts:
            self.refused.append(p)
            raise GuardError("sealed")
        if any(ch in mode for ch in "wax+"):
            self.refused.append(p)
            raise GuardError("write")
        if p not in self.allowed:
            self.refused.append(p)
            raise GuardError("not on the read list")
        self.opened.append(p)

    def __enter__(self):
        self._orig = builtins.open
        orig, guard = self._orig, self

        def guarded_open(file, mode="r", *a, **k):
            guard.check(file, mode)
            return orig(file, mode, *a, **k)
        builtins.open = guarded_open
        io.open = guarded_open
        return self

    def __exit__(self, *exc):
        builtins.open = self._orig
        io.open = self._orig
        return False


# --------------------------------------------------------------------------------------------- helpers
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def lock_id_of(manifest):
    """Same as bbgdata.lock_id_of / lsegdata.lock_id_of (the data part of the manifest)."""
    m = {"seal_date": manifest["seal_date"],
         "workbooks": {k: {"sha256": w["sha256"], "size": w["size"]} for k, w in manifest["workbooks"].items()},
         "config": manifest["config"],
         "tables": {k: v["content_sha256"] for k, v in manifest["tables"].items()},
         "catalog": manifest["catalog"]["sha256"]}
    return hashlib.sha256(json.dumps(m, sort_keys=True).encode()).hexdigest()


def ym(iso):
    m = re.match(r"^(\d{4})-(\d{2})", iso or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def day(iso):
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", iso or "")
    if not m:
        return None
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def ym_txt(t):
    return "%04d-%02d" % t if t else "-"


def span(a, b):
    return (b[0] - a[0]) * 12 + (b[1] - a[1]) + 1 if a and b and b >= a else 0


def as_int(s):
    t = str(s).strip()
    return int(t) if re.fullmatch(r"\d{1,9}", t) else (0 if t == "" else -1)


def norm_label(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def norm_code(code):
    return re.sub(r"[<>\s]", "", str(code)).upper()


BBG_TICKER_OK = re.compile(r"^(?=[A-Z0-9 ]*[A-Z][A-Z0-9 ]* (Comdty|Index|Curncy|Govt|Equity|Corp)$)"
                           r"[A-Z0-9 ]{1,24} (Comdty|Index|Curncy|Govt|Equity|Corp)$")
FIELD_OK = re.compile(r"^[A-Z][A-Z0-9_]{1,30}$")
SHEET_OK = re.compile(r"^[A-Za-z][A-Za-z0-9]{1,30}$")
LSEG_CODE_OK = re.compile(r"^(?=[A-Za-z0-9=<>^#_]*[A-Za-z])[A-Za-z0-9=<>^#_]{1,30}$")
FN_OK = re.compile(r"^(RH|RD|DS|HP)$")
BBG_SOURCE_OK = re.compile(r"^(first|R\d{1,2})$")
LSEG_FILE_OK = re.compile(r"^L\d{1,2}[a-z]?$")
STATUS_OK = {"ok", "copy", "requesting", "invalid", "empty", "no-dates", "wrong-series"}


def safe(s, rx):
    """S1: a catalog string is printed only if it has the expected shape and does not look like a number."""
    s = str(s or "")
    return s if rx.match(s) and not FLOATY.search(s) else "[withheld]"


def read_version(path):
    """S7: VERSION = "..." read as text (no import of the reader, numpy or pandas)."""
    try:
        with open(path, encoding="utf-8") as f:
            for ln in f:
                m = re.match(r'^VERSION\s*=\s*"([a-z_]+-\d+\.\d+\.\d+)"\s*$', ln)
                if m:
                    return m.group(1)
    except (OSError, UnicodeDecodeError):
        pass
    return "unreadable"


BBG_COLS = ("file", "sheet", "ticker", "field", "label", "status", "per", "first", "last", "count", "n_design",
            "n_sealed", "series_id", "duplicate_of", "untouched", "source", "copy_group")
LSEG_COLS = ("file", "fn", "code", "field", "per", "status", "first", "last", "n_design", "n_sealed", "series_id",
             "duplicate_of", "untouched", "copy_group")


def load_side(root, tag, cols):
    """manifest + LOCK + catalog of one reader -> (rows, manifest, recomputed lock id, LOCK file text, catalog ok).
    Raises Incomplete on anything missing or malformed (M3)."""
    if not os.path.isdir(root):
        raise Incomplete("work/" + tag, FileNotFoundError())
    try:
        with open(os.path.join(root, "manifest.json"), encoding="utf-8") as f:
            man = json.load(f)
        lid = lock_id_of(man)
        cat_sha = man["catalog"]["sha256"]
        if not isinstance(cat_sha, str):
            raise TypeError("catalog hash")
    except Exception as e:  # noqa: BLE001
        raise Incomplete(tag + " manifest.json", e)
    try:
        with open(os.path.join(root, "LOCK"), encoding="utf-8") as f:
            lock_file = f.read().strip()
    except Exception as e:  # noqa: BLE001
        raise Incomplete(tag + " LOCK", e)
    try:
        with open(os.path.join(root, "catalog.csv"), "rb") as f:
            cat_bytes = f.read()
        rd = csv.DictReader(io.StringIO(cat_bytes.decode("utf-8")))
        rows = list(rd)
        missing = [c for c in cols if c not in (rd.fieldnames or [])]
        if missing:
            raise KeyError("columns")
    except Exception as e:  # noqa: BLE001
        raise Incomplete(tag + " catalog.csv", e)
    return rows, man, lid, lock_file, hashlib.sha256(cat_bytes).hexdigest() == cat_sha


def log_state(root):
    try:
        st = os.stat(os.path.join(root, "sealed_access.log"))
        return (st.st_size, int(st.st_mtime))
    except OSError:
        return None


# --------------------------------------------------------------------------------------------- expected candidates
def classify_bbg(row):
    """untouched_markets.csv row -> (class, market, kind) or None."""
    reason, sheet, tk = row["reason"], row["sheet"], row["ticker"]
    m = re.search(r"\(([^)]*)\)", reason)
    key = m.group(1).replace("gm ALT_COMMOD ", "").strip() if m else ""
    if reason.startswith("alternative commodity"):
        cls = "commodity"
    elif reason.startswith("emerging-market currency"):
        cls = "currency"
    elif reason.startswith("emerging-market government bond"):
        cls = "bond"
    else:
        return None
    g = re.match(r"^([A-Z]+?)(\d+) Comdty$", tk)
    root, n = (g.group(1), int(g.group(2))) if g else ("", 0)
    kind = "other"
    if sheet == "Returns":
        kind = "return_index"
    elif sheet == "DailyCommodities":
        kind = "return_index_daily"
    elif sheet == "Curves":
        kind = {1: "front", 2: "second", 3: "third"}.get(n) or ("far" if FAR_CURVES.get(root) == n else "curve_point")
    elif sheet == "ComFront":
        kind = "front"
    elif sheet == "ComCurve":
        if n == 2:
            kind = "second"
        elif FAR_COMCURVE.get(root) == n:
            kind = "far"
        elif n == 12:
            kind = "far_long"            # M2: generic 12 of a root with 5 or 8 deliveries a year (18-30 months out)
        else:
            kind = "curve_point"
    elif sheet == "ComFundamentals":
        kind = "lme_cash" if "cash" in row["label"].lower() else "lme_3m"
    elif sheet == "DailyFutures":
        kind = {1: "daily_front", 2: "daily_second"}.get(n, "daily_other")
    elif sheet == "FXSpot":
        kind = "spot"
    elif sheet == "DailyFX":
        kind = "spot_daily"
    elif sheet == "FXForwards":
        kind = "forward"
    elif sheet in ("FXVol", "DailyVol"):
        kind = "vol"
    elif sheet == "YieldsExtra":
        kind = "yield_long" if re.search(r"\b10\b", row["label"]) else "yield_short"
    elif sheet == "DailyRates":
        kind = "yield_daily"
    return cls, key, kind


def _lseg_cand(mk, cls, kind, role, key):
    per, fc, field = key.split("|")
    fn, code = fc.split(":", 1)
    return {"market": mk, "cls": cls, "kind": kind, "role": role, "src": "LSEG", "per": per, "fn": fn,
            "code": code, "field": field, "key": key, "guess": key in LSEG_GUESS}


def expected(untouched_rows):
    cands, markets = [], {}
    for r in untouched_rows:
        c = classify_bbg(r)
        if c is None:
            continue
        cls, mk, kind = c
        markets[(cls, mk)] = markets.get((cls, mk), 0) + 1
        cands.append({"market": mk, "cls": cls, "kind": kind, "role": "set-aside", "src": "BBG",
                      "file": r["file"].strip(), "sheet": r["sheet"].strip(), "code": r["ticker"].strip(),
                      "field": "PX_LAST", "label": r["label"], "guess": "?" in r["label"]})
    for mk, kinds in LSEG_COMMOD.items():
        for kind, keys in kinds.items():
            for k in keys:
                cands.append(_lseg_cand(mk, "commodity", kind, "set-aside", k))
    for mk, kinds in LSEG_FX.items():
        for kind, keys in kinds.items():
            for k in keys:
                cands.append(_lseg_cand(mk, "currency", kind, "set-aside", k))
    for country, (tk, lab) in BBG_CPI.items():
        cands.append({"market": country, "cls": "country", "kind": "local_cpi", "role": "support", "src": "BBG",
                      "file": "2", "sheet": "EconIntl", "code": tk, "field": "PX_LAST", "label": lab,
                      "guess": "?" in lab})
    for country, (tk, lab) in BBG_POLICY.items():
        cands.append({"market": country, "cls": "country", "kind": "policy_rate", "role": "support", "src": "BBG",
                      "file": "2", "sheet": "PolicyMoney", "code": tk, "field": "PX_LAST", "label": lab,
                      "guess": "?" in lab})
    for country, k in LSEG_CPI.items():
        cands.append(_lseg_cand(country, "country", "local_cpi", "support", k))
    return cands, markets


def lseg_market_of(code):
    """S9: which of the 45 markets an LSEG code belongs to (by its instrument pattern), else None."""
    c = norm_code(code)
    commod = {"cocoa": r"CCC\d+|GSCC(EXR|TOT)", "lean hogs": r"LHC\d+|GSLH(EXR|TOT)",
              "feeder cattle": r"FCC\d+|GSFC(EXR|TOT)", "KC wheat": r"KWC\d+|GSKW(EXR|TOT)", "soybean meal": r"SMC\d+",
              "soybean oil": r"BOC\d+", "gasoil": r"LGOC\d+|GSGO(EXR|TOT)", "aluminium": r"LAH(CASH|3MTH)|GSIA(EXR|TOT)",
              "zinc": r"LZZ(CASH|3MTH)|GSIZ(EXR|TOT)", "nickel": r"LNI(CASH|3MTH)|GSIK(EXR|TOT)",
              "lead": r"LED(CASH|3MTH)|GSIL(EXR|TOT)"}
    for mk, rx in commod.items():
        if re.fullmatch(rx, c):
            return mk
    for ccy in CURRENCIES:
        if re.fullmatch(r"(%s)[0-9A-Z]*=" % ("CNY|CNH" if ccy == "CNY" else ccy), c):
            return ccy
    for country, iso in ISO2.items():
        if re.fullmatch(r"%s\d+YT=RR" % iso, c):
            return country
    if re.fullmatch(r"(KTB|10TB|LKTB)C\d+", c):
        return "Korea"
    return None


# --------------------------------------------------------------------------------------------- matching and judging
def _pick(rows):
    if not rows:
        return None
    prim = [r for r in rows if r.get("status") == "ok" and r.get("series_id") and not r.get("duplicate_of")]
    if prim:
        return prim[0]
    oks = [r for r in rows if r.get("status") == "ok"]
    return oks[0] if oks else rows[0]


def judge(cand, row):
    """-> dict of printable facts (str / int) for one candidate."""
    daily = cand.get("per") == "D" or "daily" in cand["kind"] or \
        (cand["src"] == "BBG" and cand["sheet"].startswith("Daily"))
    out = {"status": "absent", "first": "-", "last": "-", "months": "-", "to2010": "-", "from2011": "-",
           "missing": "-", "gap": "-", "identity": "not in catalog", "enough": "-" if daily else "no", "note": "",
           "per": "-", "file": "-", "guess_ok": False}
    if row is None:
        return out
    st = row.get("status", "")
    st_word = st if st in STATUS_OK else "other"
    per = row.get("per", "")
    per = per if per in ("M", "D") else "-"
    out["status"], out["per"] = st_word, per
    if cand["src"] == "LSEG":
        out["file"] = safe(row.get("file"), LSEG_FILE_OK) if row.get("file") else "-"
    f, l_ = ym(row.get("first")), ym(row.get("last"))
    nd, ns = as_int(row.get("n_design")), as_int(row.get("n_sealed"))
    notes = []
    consistent = nd >= 0 and ns >= 0
    if per == "M":
        n = nd + ns
        if consistent and n > 0:
            if not f or not l_ or n > span(f, l_):
                consistent = False
            elif nd > (span(f, (2010, 12)) if f <= (2010, 12) else 0):
                consistent = False
            elif ns > (span(max(f, (2011, 1)), l_) if l_ >= (2011, 1) else 0):
                consistent = False
        if consistent:
            out["first"], out["last"] = ym_txt(f), ym_txt(l_)
            out["months"], out["to2010"], out["from2011"] = n, nd, ns
            if n:
                miss = span(f, l_) - n
                out["missing"] = miss
                out["gap"] = 0 if miss == 0 else "<=%d" % miss
    elif per == "D":
        d0, d1 = day(row.get("first")), day(row.get("last"))
        if consistent and nd + ns > 0:
            seal = dt.date(2010, 12, 31)
            if not d0 or not d1 or nd + ns > (d1 - d0).days + 1 or \
                    nd > (max((seal - d0).days + 1, 0)) or ns > max((d1 - seal).days, 0):
                consistent = False
        if consistent:
            out["first"], out["last"] = ym_txt(f), ym_txt(l_)
            notes.append("daily: %d days to 2010 / %d days from 2011" % (nd, ns))
    if not consistent:
        notes.append("counts inconsistent: not printed")
    if cand["src"] == "BBG":
        if st == "copy" or row.get("copy_group"):
            ident = "copy"
        elif st != "ok":
            ident = "no data"
        elif norm_label(row.get("label")) != norm_label(cand["label"]):
            ident = "label differs"
        elif cand["role"] == "set-aside" and str(row.get("untouched", "")).strip() != "1":
            ident = "flag missing"
        elif cand["guess"]:
            ident = "guess"
        else:
            ident = "confirmed"
        src = row.get("source", "first") or "first"
        if src != "first":
            notes.append("source " + safe(src, BBG_SOURCE_OK) if BBG_SOURCE_OK.match(src) else "source not allowed")
    else:
        if st == "wrong-series":
            ident = "wrong series"
        elif st == "copy" or row.get("copy_group"):
            ident = "copy"
        elif st != "ok":
            ident = "no data"
        elif cand["role"] == "set-aside" and str(row.get("untouched", "")).strip() != "1":
            ident = "flag missing"
        elif cand["guess"]:
            ident = "guess"
        else:
            ident = "confirmed"
    out["identity"] = ident
    long_enough = consistent and per == "M" and st == "ok" and (nd + ns) >= MIN_MONTHS
    if per == "M":
        out["enough"] = "yes" if long_enough and ident == "confirmed" else "no"
        out["guess_ok"] = long_enough and ident == "guess"
    else:
        out["enough"] = "-"
    if cand["kind"] == "far_3m":
        notes.append("3-month point, not counted as far")
    if cand["kind"] == "far_long":
        notes.append("generic 12 of a root with 5 or 8 deliveries a year: beyond 12 months, not counted as far")
    if cand["kind"] == "policy_rate":
        notes.append("policy rate, not a 3-month rate; never counted")
    if cand["kind"] == "far" and cand["market"] in FAR_LSEG_NOTE and cand["src"] == "LSEG":
        notes.append(FAR_LSEG_NOTE[cand["market"]])
    out["note"] = "; ".join(notes)
    return out


def requirement(alts, have, guessable):
    """S3, S4: state of one requirement (a tuple of alternative kinds)."""
    served = [a for a in alts if a in have]
    if served:
        return "yes" if any(a not in NEW_CODE_KINDS for a in served) else "new code"
    if any(a in guessable for a in alts):
        return "guess"
    if any(a in FREE_POSSIBLE for a in alts):
        return "open"
    return "no licensed"


# --------------------------------------------------------------------------------------------- the check
def find_untouched(env_cwd):
    for p in (os.path.join(env_cwd, "lib", "untouched_markets.csv"), os.path.join(env_cwd, "untouched_markets.csv")):
        if os.path.exists(p):
            return p
    return None


def run(work, untouched_path, job_sha="", versions=("-", "-"), lseg_untouched_path=None):
    """-> (lines, guard). Raises Incomplete / GuardError (the caller turns them into one line)."""
    rep = Report()
    rep.meta("job", VERSION)
    rep.meta("job_sha256", job_sha or "-")
    rep.meta("python", sys.version.split()[0])
    rep.meta("bbgdata", versions[0])
    rep.meta("lsegdata", versions[1])
    rep.meta("started", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    rep.meta("rule", "enough = monthly row, status ok, identity confirmed, at least %d months with an observation"
             % MIN_MONTHS)
    bbg_root, lseg_root = os.path.join(work, "bbg"), os.path.join(work, "lseg")
    logs0 = (log_state(bbg_root), log_state(lseg_root))
    allowed = [os.path.join(r, n) for r in (bbg_root, lseg_root) for n in ("manifest.json", "LOCK", "catalog.csv")]
    if untouched_path:
        allowed.append(untouched_path)
    if lseg_untouched_path:
        allowed.append(lseg_untouched_path)
    guard = Guard(allowed)
    with guard:
        _check(rep, work, untouched_path, lseg_untouched_path)
    logs1 = (log_state(bbg_root), log_state(lseg_root))
    rep.meta("sealed_access_log", "unchanged" if logs0 == logs1 else "CHANGED")
    rep.meta("guard", "opens %d" % len(guard.opened), "distinct files %d" % len(set(guard.opened)),
             "refused %d" % len(guard.refused))
    return rep.final() + ["=== END ==="], guard


def _check(rep, work, untouched_path, lseg_untouched_path):
    if not untouched_path or not os.path.exists(untouched_path):
        raise Incomplete("untouched_markets.csv", FileNotFoundError())
    bbg_rows, bman, blid, block, bcat = load_side(os.path.join(work, "bbg"), "bbg", BBG_COLS)
    lseg_rows, _, llid, llock, lcat = load_side(os.path.join(work, "lseg"), "lseg", LSEG_COLS)
    try:
        ush = sha256_file(untouched_path)
        with open(untouched_path, newline="", encoding="utf-8") as f:
            rd = csv.DictReader(f)
            unt_rows = list(rd)
        if any(c not in (rd.fieldnames or []) for c in ("file", "sheet", "ticker", "label", "reason")):
            raise KeyError("columns")
    except Exception as e:  # noqa: BLE001
        raise Incomplete("untouched_markets.csv", e)
    bbg_ok = blid == block == REG_BBG_LOCK and bcat
    lseg_ok = llid == llock == REG_LSEG_LOCK and lcat
    for tag, lid, lfile, reg, catok in (("bbg", blid, block, REG_BBG_LOCK, bcat),
                                        ("lseg", llid, llock, REG_LSEG_LOCK, lcat)):
        rep.meta(tag + "_lock", "recomputed", lid, "LOCK file " + ("same" if lfile == lid else "DIFFERENT"),
                 "AS REGISTERED" if lid == lfile == reg else "MISMATCH registered", reg)
        rep.meta(tag + "_catalog", "sha256 matches the manifest" if catok else "sha256 DOES NOT MATCH the manifest",
                 "rows %d" % len(bbg_rows if tag == "bbg" else lseg_rows))
    reg_ush = bman.get("config", {}).get("untouched_markets.csv", "") if isinstance(bman.get("config"), dict) else ""
    rep.meta("untouched_csv", "sha256", ush, "matches the Bloomberg manifest" if ush == reg_ush else
             "DIFFERS from the Bloomberg manifest")
    cands, markets = expected(unt_rows)
    by_class = {}
    for (cls, mk) in markets:
        by_class.setdefault(cls, []).append(mk)
    want = {"commodity": COMMODITIES, "currency": CURRENCIES, "bond": BONDS}
    for cls, n in N_CLASS.items():
        got = sorted(by_class.get(cls, []))
        rep.add("MARKETS", cls, len(got), "as registered" if sorted(want[cls]) == got and len(got) == n else
                "DIFFERS from the design list")
    bidx, lidx = {}, {}
    for r in bbg_rows:
        bidx.setdefault((r.get("file", ""), r.get("sheet", ""), r.get("ticker", ""), r.get("field", "")), []).append(r)
    for r in lseg_rows:
        lidx.setdefault((r.get("per", ""), r.get("fn", ""), norm_code(r.get("code", "")), r.get("field", "")),
                        []).append(r)
    facts = []
    for c in cands:
        if c["src"] == "BBG":
            rows = bidx.get((c["file"], c["sheet"], c["code"], c["field"]), [])
        else:
            rows = lidx.get((c["per"], c["fn"], norm_code(c["code"]), c["field"]), [])
        j = judge(c, _pick(rows))
        if len(rows) > 1:
            j["note"] = "; ".join(x for x in (j["note"], "%d catalog rows, primary reported" % len(rows)) if x)
        facts.append((c, j))
    # ---- FARPOINT lines (M2): the generic used per root
    for mk in COMMODITIES:
        root = COMMOD_ROOT[mk]
        lf = LSEG_COMMOD[mk].get("far", [])
        rep.add("FARPOINT", mk, root, "file 1 Curves %s%d Comdty" % (root, FAR_CURVES[root]),
                "file 5 ComCurve %s%d Comdty" % (root, FAR_COMCURVE[root]),
                "LSEG " + (" ".join(k.split("|")[1] for k in lf) if lf else "none (3-month point only, info)"),
                "registered as about 12 months in build_bloomberg (ALT); ComCurve holds generics 2 to 12")
    # ---- ROW lines
    for c, j in facts:
        where = "%s/%s" % (c["file"], c["sheet"]) if c["src"] == "BBG" else "%s/%s" % (j["file"], c["fn"])
        rep.add("ROW", c["market"], c["cls"], c["kind"], c["role"], c["src"], where, c["code"], c["field"], j["per"],
                j["status"], j["first"], j["last"], j["months"], j["to2010"], j["from2011"], j["missing"], j["gap"],
                j["identity"], j["enough"], j["note"] or "-")
    # ---- MARKET lines
    served, guessable = {}, {}
    for c, j in facts:
        if j["enough"] == "yes":
            served.setdefault(c["market"], set()).add(c["kind"])
        if j["guess_ok"]:
            guessable.setdefault(c["market"], set()).add(c["kind"])
    totals, replace = {}, []
    for cls, mks in (("commodity", COMMODITIES), ("currency", CURRENCIES), ("bond", BONDS)):
        for mk in mks:
            have = set(served.get(mk, set()))
            gs = set(guessable.get(mk, set()))
            if cls != "commodity":
                country = CCY_COUNTRY.get(mk, mk)
                have |= {k for k in served.get(country, set()) if k == "local_cpi"}
                gs |= {k for k in guessable.get(country, set()) if k == "local_cpi"}
            words = {}
            for rule in ("trend", "carry", "value", "econ"):
                reqs = RULES[cls][rule]
                if reqs is None:
                    w = "n/a"
                else:
                    states = [requirement(alts, have, gs) for alts in reqs]
                    w = min(states, key=WORD_ORDER.index)
                words[rule] = w
                totals[(cls, rule, w)] = totals.get((cls, rule, w), 0) + 1
            gat = [k for k in GATING[cls] if k in have]
            miss = [k for k in GATING[cls] if k not in have]
            note = "served " + (" ".join(gat) or "none") + "; not served " + (" ".join(miss) or "none")
            if cls == "commodity" and mk in LME:
                note += "; LME carry as cash vs 3-month possible only if registered in stage 3"
            rep.add("MARKET", mk, cls, words["trend"], words["carry"], words["value"], words["econ"], note)
            for k in miss:
                replace.append((cls, mk, k))
    rep.add("NOTE", "words: yes = served by a licensed series with confirmed identity; new code = served only by "
            "currency forwards, which the engine does not read (it reads local 3-month rates): a stage-3 decision; "
            "open = missing input that free data might supply; guess = served only by a guessed ticker or code; "
            "no licensed = no licensed series served; n/a = the rule holds no commodities")
    rep.add("NOTE", FREE_NOT_CHECKED)
    # ---- REPLACE lines
    for cls, mk, k in replace:
        tried_b = ["%s %s/%s/%s months" % (c["code"], j["status"], j["identity"], j["months"]) for c, j in facts
                   if c["market"] == mk and c["kind"] == k and c["src"] == "BBG"]
        tried_l = ["%s %s/%s/%s months" % (c["code"], j["status"], j["identity"], j["months"]) for c, j in facts
                   if c["market"] == mk and c["kind"] == k and c["src"] == "LSEG"]
        prop = PROPOSED.get((cls, k), lambda m: [])(mk)
        rep.add("REPLACE", mk, cls, k, "BBG " + ("; ".join(tried_b) or "none"),
                "LSEG " + ("; ".join(tried_l) or "none pulled"),
                "proposed (guess, not pulled) " + (" ".join(prop) or "none"))
    # ---- SUPPORT lines
    for country in sorted({CCY_COUNTRY[c] for c in CURRENCIES} | set(BONDS)):
        cpi = [c["code"] for c, j in facts if c["market"] == country and c["kind"] == "local_cpi" and
               j["enough"] == "yes"]
        pol = [c["code"] for c, j in facts if c["market"] == country and c["kind"] == "policy_rate"]
        rep.add("SUPPORT", country, "local_cpi " + ("yes " + " ".join(cpi) if cpi else "open (free OECD not checked)"),
                "local_rate_3m open (no licensed candidate; free OECD not checked)",
                "policy_rate listed " + (" ".join(pol) or "none") + " (info only)")
    # ---- EXTRA lines (S1 shapes, S9 split)
    exp_b = {(c["file"], c["sheet"], c["code"]) for c in cands if c["src"] == "BBG"}
    extra_b = sorted({(r.get("file", ""), r.get("sheet", ""), r.get("ticker", ""), r.get("field", ""))
                      for r in bbg_rows if str(r.get("untouched", "")).strip() == "1" and
                      (r.get("file", ""), r.get("sheet", ""), r.get("ticker", "")) not in exp_b})
    for x in extra_b:
        rep.add("EXTRA", "BBG", "%s/%s" % (safe(x[0], re.compile(r"^[1-7]$")), safe(x[1], SHEET_OK)),
                safe(x[2], BBG_TICKER_OK), safe(x[3], FIELD_OK))
    rep.add("EXTRA", "BBG", "held-back rows outside the registered tickers", len(extra_b))
    exp_l = {(c["per"], c["fn"], norm_code(c["code"]), c["field"]) for c in cands if c["src"] == "LSEG"}
    ours, others = set(), set()
    for r in lseg_rows:
        k = (r.get("per", ""), r.get("fn", ""), norm_code(r.get("code", "")), r.get("field", ""))
        if k in exp_l:
            continue
        name = "%s:%s" % (safe(r.get("fn"), FN_OK), safe(r.get("code"), LSEG_CODE_OK))
        if lseg_market_of(r.get("code", "")):
            ours.add(name)
        elif str(r.get("untouched", "")).strip() == "1":
            others.add(name)
    for label, s in (("codes of the 45 markets that are not candidates", ours),
                     ("held-back codes of other markets", others)):
        lst = sorted(s)
        rep.add("EXTRA", "LSEG", label, len(lst), " ".join(lst[:60]) + (" ..." if len(lst) > 60 else ""))
    # ---- seal warnings (S5): by code, names and words only
    for c, j in facts:
        if j["identity"] == "flag missing":
            rep.meta("seal_warning", "%s %s %s is not flagged held back in its catalog" % (c["src"], c["market"],
                                                                                          c["code"]))
    for src, key in KOREA_RELATED:
        if src == "BBG":
            rows = bidx.get(key, [])
            code = key[2]
        else:
            rows = lidx.get(key, [])
            code = "%s:%s" % (key[1], key[2])
        r = _pick(rows)
        if r is None:
            rep.meta("seal_warning", "Korea bond future %s %s not in catalog" % (src, code))
        else:
            st = r.get("status", "")
            flag = "yes" if str(r.get("untouched", "")).strip() == "1" else "no"
            rep.meta("seal_warning", "Korea bond future %s %s in catalog status %s held-back flag %s" % (
                src, code, st if st in STATUS_OK else "other", flag))
    for r in lseg_rows:
        c = norm_code(r.get("code", ""))
        if (re.fullmatch(r"RUB[0-9A-Z]*=", c) or re.fullmatch(r"(%s)\d+YT=RR" % "|".join(ISO2.values()), c)) and \
                str(r.get("untouched", "")).strip() != "1":
            rep.meta("seal_warning", "LSEG %s:%s belongs to the 45 markets and is not flagged held back" % (
                safe(r.get("fn"), FN_OK), safe(r.get("code"), LSEG_CODE_OK)))
    if lseg_untouched_path and os.path.exists(lseg_untouched_path):
        pats = []
        try:
            with open(lseg_untouched_path, encoding="utf-8") as f:
                for ln in f:
                    if ln.startswith("^"):
                        pats.append(re.compile(ln.split(",")[0]))
            for p in PATTERN_PROBES:
                covered = any(rx.search(p) for rx in pats)
                rep.meta("seal_warning", "lseg_untouched pattern check %s %s" % (
                    p, "covered" if covered else "NOT covered: a pull would arrive visible"))
        except Exception:  # noqa: BLE001
            rep.meta("seal_warning", "lseg_untouched pattern check not done (file unreadable)")
    else:
        rep.meta("seal_warning", "lseg_untouched pattern check not done (file not found)")
    # ---- TOTAL lines
    cnt = {}
    for c, j in facts:
        k = (c["src"], c["role"], j["status"], j["identity"])
        cnt[k] = cnt.get(k, 0) + 1
    for k in sorted(cnt):
        rep.add("TOTAL", "rows", k[0], k[1], "status " + k[2], "identity " + k[3], cnt[k])
    for cls in ("commodity", "currency", "bond"):
        for rule in ("trend", "carry", "value", "econ"):
            rep.add("TOTAL", "markets", cls, rule, *["%s %d" % (w, totals.get((cls, rule, w), 0)) for w in WORDS])
    rep.add("TOTAL", "replace lines", len(replace))
    rep.add("VERDICT", "locks as registered" if (bbg_ok and lseg_ok) else "NOT AS REGISTERED: this table is not the "
            "stage-1 table of the registered data")


def produce(work, cwd, job_sha="", versions=("-", "-")):
    """-> (lines to print, exit code). M3: an Incomplete input gives ONE line; any other error ONE line."""
    lu = os.path.join(cwd, "lib", "lseg_untouched.csv")
    try:
        lines, _ = run(work, find_untouched(cwd), job_sha, versions, lu if os.path.exists(lu) else None)
        return ["=== b3_datacheck_v2 ==="] + lines, 0
    except Incomplete as e:
        return ["DATA CHECK NOT COMPLETE | %s | %s" % (e.which, e.err)], 0
    except GuardError:
        return ["DATA CHECK NOT COMPLETE | guard | GuardError"], 0
    except Exception as e:  # noqa: BLE001
        return ["JOB ERROR | %s" % type(e).__name__], 1


def main():
    cwd = os.getcwd()
    work = os.environ.get("BBG_WORK", os.path.join(cwd, "work"))
    t0 = time.time()
    try:
        job_sha = sha256_file(os.path.abspath(__file__))
    except OSError:
        job_sha = ""
    versions = (read_version(os.path.join(cwd, "lib", "bbgdata.py")),
                read_version(os.path.join(cwd, "lib", "lsegdata.py")))
    lines, code = produce(work, cwd, job_sha, versions)
    if lines and lines[-1] == "=== END ===":
        lines[-1] = "=== END === %ds" % int(time.time() - t0)
    print("\n".join(lines))
    sys.exit(code)


if __name__ == "__main__":
    main()
