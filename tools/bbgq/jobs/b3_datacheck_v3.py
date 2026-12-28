"""b3_datacheck_v3: B3 stage 1, data check of the 45 set-aside markets on the NEW stores (lock v3 / lock v6).

gm/CHANGES.md first entry "data: seal gap closed: ...", item 7 (and RESULT (f)); design docs/research/b3/STAGE1_DATA_CHECK.md;
logic = b3_datacheck_v2 (sha256 a8474fdb...607228, unchanged and still the "old" report) with these differences only:
  - pins lock v3 (Bloomberg) and lock v6 (LSEG), the NEW list hashes and the reader code hashes; REFUSES (one line
    "DATA CHECK REFUSED | <pin> | differs from the registered value", nothing else) when any pin differs (v2 printed
    MISMATCH and went on);
  - reads ONLY the stores in local\\work2 (work2\\bbg, work2\\lseg: manifest, LOCK, catalog) and the two lists the
    v3 / v6 build used, work2\\config\\untouched_markets.csv and work2\\config\\lseg_untouched.csv (sha256 = pin AND =
    the store manifest's config hash). Never local\\work, never local\\lib (which keeps the OLD lists for
    reproduction); reader versions come from the manifests (code_version, code_sha256 pinned);
  - rows of the Bloomberg list marked "(related instrument)" are kind "related", role "related" (information only,
    never a B3 candidate, never counted for a rule); LSEG KTB / 10TB / LKTB continuations map to Korea and LCC (London
    cocoa) to cocoa, also as related ROW lines (Korea's three codes fixed, the rest from the catalog);
  - seal_warning lines for every related instrument (flag yes / no) and the pattern probes (covered / NOT covered);
  - prints its candidate rows per market and kind BESIDE v2's, read from local\\results\\b3_datacheck_v2.txt if present
    (else "v2 report not found"): COMPARE lines, and a verdict whether v3's table differs from v2's beyond the lock and
    the related lines (entry item 10: if it does, not accepted, recheck).

Hard limits (as v2): stdlib only; opens no table, no workbook, no Panel; writes no file; imports no pandas, numpy,
bbgdata or lsegdata; prints names, dates (YYYY-MM), counts and status words, never a value, level, return or statistic.
The report is assembled in memory and printed only if every cell passes the self-check; otherwise only
"SELF-CHECK FAIL". A missing or unreadable input gives ONE line "DATA CHECK NOT COMPLETE | <input> | <error type>";
any other error "JOB ERROR | <error type>".

Runner: cwd = Documents\\WRDS results\\local, BBG_WORK = local\\work (only its parent is used: work2 = <parent>\\work2).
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

VERSION = "b3_datacheck-3.0.0"
MIN_MONTHS = 120                      # the B3 plan's rule: at least 120 months with a monthly observation
REG_BBG_LOCK = "72e17ccd3a6df6cb9cb20f06469a6d284e9717f6f71c05f94c823cd849e5c627"   # docs/research/bbg/LOCK_v3.json
REG_LSEG_LOCK = "6dd796ae36832ff71327dc0ac2b98490467c0b53a5df14ea8b975efbd6c46e4d"  # docs/research/lseg/LOCK_LSEG_v6.json
# the NEW set-aside lists (gm/CHANGES.md seal entry RESULT (b)); read from work2\\config, never from local\\lib
PIN_LIST_SHA = {"untouched_markets.csv": "c2b9d0a08a6a13511b68371c8629c3ccb9f6d812b0fb07624754da94d1886cdb",
                "lseg_untouched.csv": "57c828a621b65e558a3fbb126f34405f348ae93db1706b73c1ee24b8ed1e039b"}
PIN_READER_SHA = {"bbg": "0b26bb21b50671dca7c2153d3d66a2a09f7f33eeaa7c96ca536b69bbca8e6351",    # bbgdata-1.2.0
                  "lseg": "0d1b500ddb2e931ab4069ac8fd6fed0c16778da85b2665d3fcafadfae16198de"}   # lsegdata-1.0.0
SEAL_DATE = "2010-12-31"
# the v2 report as recorded (docs/research/b3/STAGE1_RESULT_2026-12-22.md); information only, never a gate
REG_V2_REPORT_SHA = "a5f0e46b792ec73062cb276869dd10483df493c506810f7678e21c0bf82eec7a"
V2_REPORT_MAX = 5 * 1024 * 1024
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
DS_CC = {"Korea": "KO", "China": "CH", "India": "IN", "Indonesia": "ID", "Thailand": "TH", "Malaysia": "MY",
         "Taiwan": "TA", "Philippines": "PH", "Brazil": "BR", "Mexico": "MX", "Colombia": "CB", "Chile": "CL",
         "Peru": "PE", "South Africa": "SA", "Poland": "PO", "Hungary": "HN", "Czech Republic": "CZ", "Turkey": "TK",
         "Russia": "RS"}                     # Datastream country codes of the registered ^BM.. pattern (ruling s4)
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
# related instruments (ruling section 3 / M4): never a B3 candidate, information only. Bloomberg: the rows of the list
# whose reason holds "(related instrument)" (KE1, KAA1, QC1-QC12 Comdty). LSEG: Korea's three continuations (fixed, so
# that an absent row is named) and any other catalog row of the related patterns below (e.g. London cocoa LCCc<n>).
RELATED_LSEG_FIXED = ["M|HP:KTBc1|CLOSE", "M|HP:10TBc1|CLOSE", "M|HP:LKTBc1|CLOSE"]
RELATED_LSEG_RX = [(re.compile(r"(KTB|10TB|LKTB)C\d+"), "bond", "Korea"),        # Korea bond futures
                   (re.compile(r"LCCC\d+"), "commodity", "cocoa")]               # London cocoa futures
RELATED_TAG = "(related instrument)"
PATTERN_PROBES = ["RUB=", "RUB3M=", "KR10YT=RR", "ZA10YT=RR", "KTBC1", "10TBC1", "LKTBC1", "BMKO10Y", "LCCC1"]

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
                            "rule", "sealed_access_log", "started", "guard", "seal_warning", "store",
                            "lseg_untouched_csv", "readers", "v2_report"}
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


class PinError(Exception):
    """A registered pin (lock id, list hash, reader hash, seal date, catalog hash) differs: v3 refuses (one line)."""

    def __init__(self, which):
        super().__init__(which)
        self.which = which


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


BBG_COLS = ("file", "sheet", "ticker", "field", "label", "status", "per", "first", "last", "count", "n_design",
            "n_sealed", "series_id", "duplicate_of", "untouched", "source", "copy_group")
LSEG_COLS = ("file", "fn", "code", "field", "per", "status", "first", "last", "n_design", "n_sealed", "series_id",
             "duplicate_of", "untouched", "copy_group")


def load_side(root, tag, cols):
    """manifest + LOCK + catalog of one reader -> (rows, manifest, recomputed lock id, LOCK file text, catalog ok).
    Raises Incomplete on anything missing or malformed (M3)."""
    if not os.path.isdir(root):
        raise Incomplete("work2/" + tag, FileNotFoundError())
    try:
        with open(os.path.join(root, "manifest.json"), encoding="utf-8") as f:
            man = json.load(f)
        lid = lock_id_of(man)
        cat_sha = man["catalog"]["sha256"]
        if not isinstance(cat_sha, str):
            raise TypeError("catalog hash")
    except Exception as e:  # noqa: BLE001
        raise Incomplete("work2/" + tag + " manifest.json", e)
    try:
        with open(os.path.join(root, "LOCK"), encoding="utf-8") as f:
            lock_file = f.read().strip()
    except Exception as e:  # noqa: BLE001
        raise Incomplete("work2/" + tag + " LOCK", e)
    try:
        with open(os.path.join(root, "catalog.csv"), "rb") as f:
            cat_bytes = f.read()
        rd = csv.DictReader(io.StringIO(cat_bytes.decode("utf-8")))
        rows = list(rd)
        missing = [c for c in cols if c not in (rd.fieldnames or [])]
        if missing:
            raise KeyError("columns")
    except Exception as e:  # noqa: BLE001
        raise Incomplete("work2/" + tag + " catalog.csv", e)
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
    if RELATED_TAG in reason:
        return cls, key, "related"       # v3: a related instrument, never a candidate kind (ruling M4)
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
        cands.append({"market": mk, "cls": cls, "kind": kind, "role": "related" if kind == "related" else "set-aside",
                      "src": "BBG",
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
    for k in RELATED_LSEG_FIXED:
        cls, mk = lseg_related_of(k.split("|")[1].split(":", 1)[1])
        cands.append(_lseg_cand(mk, cls, "related", "related", k))
    return cands, markets


def lseg_related_of(code):
    """v3: (class, market) of a related LSEG instrument (Korea bond futures, London cocoa), else None."""
    c = norm_code(code)
    for rx, cls, mk in RELATED_LSEG_RX:
        if rx.fullmatch(c):
            return cls, mk
    return None


LSEG_FIELD_OK = re.compile(r"^[A-Z][A-Z0-9_.]{0,30}$")


def related_from_catalog(lseg_rows, known):
    """v3: related LSEG rows of the catalog not yet among the candidates (names by shape only; else skipped and
    counted)."""
    out, skipped = [], 0
    for r in lseg_rows:
        rel = lseg_related_of(r.get("code", ""))
        if not rel:
            continue
        per, fn, code, field = r.get("per", ""), r.get("fn", ""), r.get("code", ""), r.get("field", "")
        k = (per, fn, norm_code(code), field)
        if k in known:
            continue
        if per not in ("M", "D") or not FN_OK.match(fn) or safe(code, LSEG_CODE_OK) != code or \
                not LSEG_FIELD_OK.match(field) or FLOATY.search(field):
            skipped += 1
            continue
        known.add(k)
        out.append(_lseg_cand(rel[1], rel[0], "related", "related", "%s|%s:%s|%s" % (per, fn, code, field)))
    return out, skipped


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
        if re.fullmatch(r"%s\d+Y[A-Z]*=RR" % iso, c):          # v3: the registered pattern's form (Y[A-Z]*)
            return country
    for country, ds in DS_CC.items():
        if re.fullmatch(r"BM%s\d+Y" % ds, c):                  # v3: Datastream benchmark yields of the 19
            return country
    rel = lseg_related_of(c)                                  # Korea bond futures, London cocoa (v3: + LCC)
    if rel:
        return rel[1]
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
           "missing": "-", "gap": "-", "identity": "not in catalog",
           "enough": "-" if (daily or cand["role"] == "related") else "no", "note": "",
           "per": "-", "file": "-", "guess_ok": False}
    if row is None:
        if cand["role"] == "related":
            out["note"] = "related instrument: information only, never a B3 candidate"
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
        elif cand["role"] in ("set-aside", "related") and str(row.get("untouched", "")).strip() != "1":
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
        elif cand["role"] in ("set-aside", "related") and str(row.get("untouched", "")).strip() != "1":
            ident = "flag missing"
        elif cand["guess"]:
            ident = "guess"
        else:
            ident = "confirmed"
    out["identity"] = ident
    long_enough = consistent and per == "M" and st == "ok" and (nd + ns) >= MIN_MONTHS
    if cand["role"] == "related":
        out["enough"] = "-"               # v3: information only, never counted for a rule
        notes.append("related instrument: information only, never a B3 candidate")
    elif per == "M":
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


# --------------------------------------------------------------------------------------------- v3 beside v2
ROW_COLS = ("market", "class", "kind", "role", "source", "where", "code", "field", "per", "status", "first", "last",
            "months", "to2010", "from2011", "missing", "gap", "identity", "enough", "note")
CMP_COLS = ROW_COLS[1:5] + ROW_COLS[8:]          # compared cells (the key is market, source, where, code, field)
IDENTITIES = {"not in catalog", "copy", "no data", "label differs", "flag missing", "guess", "confirmed",
              "wrong series"}
V2_SHAPE = {
    "market": lambda v: v in set(COMMODITIES) | set(CURRENCIES) | set(BONDS) | set(CCY_COUNTRY.values()),
    "class": lambda v: v in ("commodity", "currency", "bond", "country"),
    "kind": lambda v: re.fullmatch(r"[a-z][a-z0-9_]{0,23}", v) is not None,
    "role": lambda v: v in ("set-aside", "support", "related"),
    "source": lambda v: v in ("BBG", "LSEG"),
    "where": lambda v: re.fullmatch(r"[A-Za-z0-9-]{1,4}/[A-Za-z][A-Za-z0-9]{0,30}", v) is not None,
    "code": lambda v: safe(v, BBG_TICKER_OK) == v or safe(v, LSEG_CODE_OK) == v,
    "field": lambda v: re.fullmatch(r"[A-Z][A-Z0-9_]{0,30}", v) is not None,
    "per": lambda v: v in ("M", "D", "-"),
    "status": lambda v: v in STATUS_OK | {"absent", "other"},
    "first": lambda v: re.fullmatch(r"\d{4}-\d{2}|-", v) is not None,
    "months": lambda v: re.fullmatch(r"\d{1,6}|-", v) is not None,
    "gap": lambda v: re.fullmatch(r"0|<=\d{1,6}|-", v) is not None,
    "identity": lambda v: v in IDENTITIES,
    "enough": lambda v: v in ("yes", "no", "-"),
}
for _k in ("last",):
    V2_SHAPE[_k] = V2_SHAPE["first"]
for _k in ("to2010", "from2011", "missing"):
    V2_SHAPE[_k] = V2_SHAPE["months"]


def cellstr(v):
    """The text of a cell as Report prints it."""
    return str(v) if type(v) is int else str(v).replace("|", "/").replace("\n", " ")


def v2_cell(col, v):
    """A cell of the v2 report, reprinted only when it has its column's shape (else '[withheld]'); notes never."""
    f = V2_SHAPE.get(col)
    return v if f and f(v) and not FLOATY.search(v) else "[withheld]"


def read_v2(path):
    """-> (state, sha256, rows, words). state: 'not found' / 'not usable' / 'ok'. Reads the file as text; nothing
    of it is printed except cells that pass v2_cell()."""
    if not path:
        return "not found", None, [], {}
    try:
        if os.path.getsize(path) > V2_REPORT_MAX:
            return "not usable", None, [], {}
        sha = sha256_file(path)
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except (OSError, UnicodeDecodeError):
        return "not usable", None, [], {}
    if not lines or lines[0] != "=== b3_datacheck_v2 ===" or \
            not any(ln.startswith("SELF-CHECK PASS") for ln in lines):
        return "not usable", sha, [], {}
    rows, words = [], {}
    for ln in lines:
        p = ln.split(" | ")
        if p[0] == "ROW" and len(p) == len(ROW_COLS) + 1:
            rows.append(dict(zip(ROW_COLS, p[1:])))
        elif p[0] == "MARKET" and len(p) == 8:
            words[p[1]] = tuple(p[2:7])
        elif p[0] in ("ROW", "MARKET"):
            return "not usable", sha, [], {}
    return "ok", sha, rows, words


def row_key(r):
    return (r["market"], r["source"], r["where"], r["code"], r["field"])


def compare_v2(rep, path, v3_rows, v3_words):
    """Candidate rows per market and kind of v3 BESIDE v2's (entry item 7). Expected differences = rows only in v3 that
    are related instruments (role related). Anything else (a row only in v2, a row only in v3 that is not related, a
    common row with any differing cell, a differing MARKET line) = 'beyond lock and related lines' (item 10)."""
    state, sha, v2_rows, v2_words = read_v2(path)
    if state == "not found":
        rep.meta("v2_report", "not found")
        rep.add("COMPARE", "v2 report not found")
        return
    rep.meta("v2_report", "sha256", sha or "-", ("= the recorded stage-1 report" if sha == REG_V2_REPORT_SHA else
                                                 "NOT the recorded stage-1 report (information)"))
    if state != "ok":
        rep.add("COMPARE", "v2 report not usable (not a complete b3_datacheck_v2 report): nothing compared")
        return
    a, b = {}, {}
    for r in v2_rows:
        a.setdefault(row_key(r), []).append(r)
    for r in v3_rows:
        b.setdefault(row_key(r), []).append(r)
    groups, details = {}, []
    tot = {"same": 0, "differ": 0, "only v2": 0, "only v3 related": 0, "only v3 other": 0}
    for k in sorted(set(a) | set(b)):
        ra, rb = a.get(k, []), b.get(k, [])
        for i in range(max(len(ra), len(rb))):
            x = ra[i] if i < len(ra) else None
            y = rb[i] if i < len(rb) else None
            ref = y or x
            g = groups.setdefault((ref["market"], ref["kind"]), {"v2": 0, "v3": 0, "same": 0, "differ": 0,
                                                                  "only v2": 0, "only v3": 0, "expected": 0,
                                                                  "unexpected": 0})
            g["v2"] += x is not None
            g["v3"] += y is not None
            if x is not None and y is not None:
                diff = [c for c in CMP_COLS if x[c] != y[c]]
                if not diff:
                    g["same"] += 1
                    tot["same"] += 1
                    continue
                g["differ"] += 1
                g["unexpected"] += 1
                tot["differ"] += 1
                shown = ["%s: v2=%s v3=%s" % (c, v2_cell(c, x[c]) if c != "note" else "(text)",
                                             y[c] if c != "note" else "(text)") for c in diff]
                details.append((y, "differs (unexpected)", "; ".join(shown)))
            elif y is None:
                g["only v2"] += 1
                g["unexpected"] += 1
                tot["only v2"] += 1
                details.append(({c: v2_cell(c, x[c]) for c in ROW_COLS}, "only in v2 (unexpected)", "-"))
            else:
                g["only v3"] += 1
                if y["role"] == "related":
                    g["expected"] += 1
                    tot["only v3 related"] += 1
                    details.append((y, "only in v3 (expected: related instrument)", "-"))
                else:
                    g["unexpected"] += 1
                    tot["only v3 other"] += 1
                    details.append((y, "only in v3 (unexpected)", "-"))
    for (mk, kind), g in sorted(groups.items()):
        rep.add("COMPARE", v2_cell("market", mk), v2_cell("kind", kind), "v2 rows %d" % g["v2"], "v3 rows %d" % g["v3"],
                "same %d" % g["same"], "differ %d" % g["differ"], "only in v2 %d" % g["only v2"],
                "only in v3 %d" % g["only v3"], "expected %d" % g["expected"], "unexpected %d" % g["unexpected"])
    for r, what, det in details:
        rep.add("COMPARE_ROW", r["market"], r["kind"], r["source"], r["where"], r["code"], r["field"], what, det)
    words_diff = 0
    for mk in sorted(set(v2_words) | set(v3_words)):
        x, y = v2_words.get(mk), v3_words.get(mk)
        same = x is not None and y is not None and tuple(x) == tuple(y)
        words_diff += not same
        rep.add("COMPARE_MARKET", v2_cell("market", mk),
                "v2 " + (" ".join(v2_cell("class", w) if i == 0 else (w if w in WORDS else "[withheld]")
                                  for i, w in enumerate(x)) if x else "absent"),
                "v3 " + (" ".join(y) if y else "absent"), "same" if same else "DIFFERS")
    unexpected = tot["differ"] + tot["only v2"] + tot["only v3 other"] + words_diff
    rep.add("COMPARE_TOTAL", "rows same %d" % tot["same"], "differ %d" % tot["differ"],
            "only in v2 %d" % tot["only v2"], "only in v3 related %d" % tot["only v3 related"],
            "only in v3 other %d" % tot["only v3 other"], "MARKET lines differing %d" % words_diff)
    rep.add("COMPARE_VERDICT", "v3 candidate table = v2 beyond lock and related lines" if not unexpected else
            "DIFFERS from v2 beyond lock and related lines (%d): not accepted, recheck (entry item 10)" % unexpected)


# --------------------------------------------------------------------------------------------- the check
def paths_of(work2):
    """v3: every file the job may open, by name (the guard's allow list is built from these)."""
    cfg = os.path.join(work2, "config")
    return {"bbg": os.path.join(work2, "bbg"), "lseg": os.path.join(work2, "lseg"),
            "untouched_markets.csv": os.path.join(cfg, "untouched_markets.csv"),
            "lseg_untouched.csv": os.path.join(cfg, "lseg_untouched.csv")}


def run(work2, v2_report=None, job_sha=""):
    """-> (lines, guard). Raises Incomplete / PinError / GuardError (the caller turns them into one line).
    work2 = local\\work2 (the v3 / v6 stores and their config lists); v2_report = local\\results\\b3_datacheck_v2.txt
    or None."""
    rep = Report()
    rep.meta("job", VERSION)
    rep.meta("job_sha256", job_sha or "-")
    rep.meta("python", sys.version.split()[0])
    rep.meta("started", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    rep.meta("rule", "enough = monthly row, status ok, identity confirmed, at least %d months with an observation"
             % MIN_MONTHS)
    P = paths_of(work2)
    bbg_root, lseg_root = P["bbg"], P["lseg"]
    logs0 = (log_state(bbg_root), log_state(lseg_root))
    allowed = [os.path.join(r, n) for r in (bbg_root, lseg_root) for n in ("manifest.json", "LOCK", "catalog.csv")]
    allowed += [P["untouched_markets.csv"], P["lseg_untouched.csv"]]
    if v2_report:
        allowed.append(v2_report)
    guard = Guard(allowed)
    with guard:
        _check(rep, P, v2_report)
    logs1 = (log_state(bbg_root), log_state(lseg_root))
    rep.meta("sealed_access_log", "unchanged" if logs0 == logs1 else "CHANGED")
    rep.meta("guard", "opens %d" % len(guard.opened), "distinct files %d" % len(set(guard.opened)),
             "refused %d" % len(guard.refused))
    return rep.final() + ["=== END ==="], guard


def read_list(path, which, cols):
    try:
        sha = sha256_file(path)
        with open(path, newline="", encoding="utf-8") as f:
            text = f.read()
        rd = csv.DictReader(io.StringIO(text))
        rows = list(rd)
        if any(c not in (rd.fieldnames or []) for c in cols):
            raise KeyError("columns")
    except Exception as e:  # noqa: BLE001
        raise Incomplete(which, e)
    return sha, rows, text


def check_pins(bman, blid, block, bcat, lman, llid, llock, lcat, bsha, lsha):
    """v3: every registered pin, in a fixed order; the first that differs raises PinError (nothing is printed but
    the one REFUSED line)."""
    def cfg(m, k):
        c = m.get("config") if isinstance(m, dict) else None
        return c.get(k) if isinstance(c, dict) else None
    pins = [("bbg lock v3", blid == block == REG_BBG_LOCK),
            ("lseg lock v6", llid == llock == REG_LSEG_LOCK),
            ("bbg catalog sha256", bool(bcat)),
            ("lseg catalog sha256", bool(lcat)),
            ("bbg seal date", bman.get("seal_date") == SEAL_DATE),
            ("lseg seal date", lman.get("seal_date") == SEAL_DATE),
            ("bbg reader code sha256", bman.get("code_sha256") == PIN_READER_SHA["bbg"]),
            ("lseg reader code sha256", lman.get("code_sha256") == PIN_READER_SHA["lseg"]),
            ("work2/config/untouched_markets.csv sha256", bsha == PIN_LIST_SHA["untouched_markets.csv"]),
            ("bbg manifest list hash", cfg(bman, "untouched_markets.csv") == PIN_LIST_SHA["untouched_markets.csv"]),
            ("work2/config/lseg_untouched.csv sha256", lsha == PIN_LIST_SHA["lseg_untouched.csv"]),
            ("lseg manifest list hash", cfg(lman, "lseg_untouched.csv") == PIN_LIST_SHA["lseg_untouched.csv"])]
    for name, ok in pins:
        if not ok:
            raise PinError(name)
    return [n for n, _ in pins]


def _check(rep, P, v2_report):
    bbg_rows, bman, blid, block, bcat = load_side(P["bbg"], "bbg", BBG_COLS)
    lseg_rows, lman, llid, llock, lcat = load_side(P["lseg"], "lseg", LSEG_COLS)
    ush, unt_rows, _ = read_list(P["untouched_markets.csv"], "work2/config/untouched_markets.csv",
                                 ("file", "sheet", "ticker", "label", "reason"))
    lsh, _, lseg_list_text = read_list(P["lseg_untouched.csv"], "work2/config/lseg_untouched.csv",
                                       ("pattern", "reason"))
    pins = check_pins(bman, blid, block, bcat, lman, llid, llock, lcat, ush, lsh)
    bbg_ok = lseg_ok = True
    rep.meta("store", "local/work2 (Bloomberg lock v3 and LSEG lock v6) only: local/work and local/lib not read")
    rep.meta("readers", "pins %d of %d as registered" % (len(pins), len(pins)))
    for tag, man in (("bbg", bman), ("lseg", lman)):
        v = str(man.get("code_version", ""))
        rep.meta("bbgdata" if tag == "bbg" else "lsegdata", v if VERSIONISH.match(v) else "unreadable",
                 man.get("code_sha256"))
    for tag, lid, reg in (("bbg", blid, REG_BBG_LOCK), ("lseg", llid, REG_LSEG_LOCK)):
        rep.meta(tag + "_lock", "recomputed", lid, "LOCK file same", "AS REGISTERED", reg)
        rep.meta(tag + "_catalog", "sha256 matches the manifest",
                 "rows %d" % len(bbg_rows if tag == "bbg" else lseg_rows))
    rep.meta("untouched_csv", "work2/config sha256", ush, "as registered and = the Bloomberg manifest")
    rep.meta("lseg_untouched_csv", "work2/config sha256", lsh, "as registered and = the LSEG manifest")
    cands, markets = expected(unt_rows)
    known_l = {(c["per"], c["fn"], norm_code(c["code"]), c["field"]) for c in cands if c["src"] == "LSEG"}
    rel_l, rel_skipped = related_from_catalog(lseg_rows, known_l)
    cands += rel_l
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
    v3_rows = []
    for c, j in facts:
        where = "%s/%s" % (c["file"], c["sheet"]) if c["src"] == "BBG" else "%s/%s" % (j["file"], c["fn"])
        cells = (c["market"], c["cls"], c["kind"], c["role"], c["src"], where, c["code"], c["field"], j["per"],
                 j["status"], j["first"], j["last"], j["months"], j["to2010"], j["from2011"], j["missing"], j["gap"],
                 j["identity"], j["enough"], j["note"] or "-")
        rep.add("ROW", *cells)
        v3_rows.append(dict(zip(ROW_COLS, [cellstr(x) for x in cells])))
    # ---- MARKET lines
    served, guessable = {}, {}
    for c, j in facts:
        if c["role"] == "related":
            continue                      # v3: a related instrument never serves a rule
        if j["enough"] == "yes":
            served.setdefault(c["market"], set()).add(c["kind"])
        if j["guess_ok"]:
            guessable.setdefault(c["market"], set()).add(c["kind"])
    totals, replace, v3_words = {}, [], {}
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
            v3_words[mk] = (cls, words["trend"], words["carry"], words["value"], words["econ"])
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
    # v3: every related instrument by code (flag yes / no) and the catalog rows of the related tickers / codes
    for c, j in facts:
        if c["role"] != "related":
            continue
        code = c["code"] if c["src"] == "BBG" else "%s:%s" % (c["fn"], c["code"])
        if j["status"] == "absent":
            rep.meta("seal_warning", "related instrument %s %s %s not in catalog" % (c["src"], c["market"], code))
        else:
            r = _pick(bidx.get((c["file"], c["sheet"], c["code"], c["field"]), []) if c["src"] == "BBG" else
                      lidx.get((c["per"], c["fn"], norm_code(c["code"]), c["field"]), []))
            flag = "yes" if str(r.get("untouched", "")).strip() == "1" else "no"
            rep.meta("seal_warning", "related instrument %s %s %s in catalog status %s held-back flag %s" % (
                c["src"], c["market"], code, j["status"], flag))
    rel_tk = {c["code"] for c in cands if c["src"] == "BBG" and c["role"] == "related"}
    rb = [r for r in bbg_rows if r.get("ticker", "") in rel_tk]
    rl = [r for r in lseg_rows if lseg_related_of(r.get("code", ""))]
    for src, rows_ in (("Bloomberg", rb), ("LSEG", rl)):
        yes = sum(1 for r in rows_ if str(r.get("untouched", "")).strip() == "1")
        rep.meta("seal_warning", "related instruments %s catalog rows %d held-back flag yes %d no %d" % (
            src, len(rows_), yes, len(rows_) - yes))
    if rel_skipped:
        rep.meta("seal_warning", "related LSEG catalog rows not shown (unexpected shape) %d" % rel_skipped)
    for r in lseg_rows:
        if lseg_market_of(r.get("code", "")) and str(r.get("untouched", "")).strip() != "1":
            rep.meta("seal_warning", "LSEG %s:%s belongs to the 45 markets and is not flagged held back" % (
                safe(r.get("fn"), FN_OK), safe(r.get("code"), LSEG_CODE_OK)))
    try:
        pats = [re.compile(ln.split(",")[0]) for ln in lseg_list_text.splitlines() if ln.startswith("^")]
        for p in PATTERN_PROBES:
            covered = any(rx.search(p) for rx in pats)
            rep.meta("seal_warning", "lseg_untouched pattern check %s %s" % (
                p, "covered" if covered else "NOT covered: a pull would arrive visible"))
    except re.error:
        rep.meta("seal_warning", "lseg_untouched pattern check not done (pattern unreadable)")
    # ---- COMPARE lines (v3 beside v2)
    compare_v2(rep, v2_report, v3_rows, v3_words)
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
    rep.add("VERDICT", "locks as registered (Bloomberg lock v3 and LSEG lock v6)" if (bbg_ok and lseg_ok) else
            "NOT AS REGISTERED")


def work2_of(cwd, env_work=None):
    """v3: work2 = <parent of BBG_WORK>\\work2 (as seal_rebuild_v1 built it); BBG_WORK itself is never read."""
    work = env_work or os.path.join(cwd, "work")
    return os.path.join(os.path.dirname(os.path.abspath(work)), "work2")


def v2_report_of(cwd):
    p = os.path.join(cwd, "results", "b3_datacheck_v2.txt")
    return p if os.path.isfile(p) else None


def produce(work2, cwd, job_sha=""):
    """-> (lines to print, exit code). An Incomplete input gives ONE line, a differing pin ONE line, any other error
    ONE line."""
    try:
        lines, _ = run(work2, v2_report_of(cwd), job_sha)
        return ["=== b3_datacheck_v3 ==="] + lines, 0
    except Incomplete as e:
        return ["DATA CHECK NOT COMPLETE | %s | %s" % (e.which, e.err)], 0
    except PinError as e:
        return ["DATA CHECK REFUSED | %s | differs from the registered value" % e.which], 0
    except GuardError:
        return ["DATA CHECK NOT COMPLETE | guard | GuardError"], 0
    except Exception as e:  # noqa: BLE001
        return ["JOB ERROR | %s" % type(e).__name__], 1


def main():
    cwd = os.getcwd()
    work2 = work2_of(cwd, os.environ.get("BBG_WORK"))
    t0 = time.time()
    try:
        job_sha = sha256_file(os.path.abspath(__file__))
    except OSError:
        job_sha = ""
    lines, code = produce(work2, cwd, job_sha)
    if lines and lines[-1] == "=== END ===":
        lines[-1] = "=== END === %ds" % int(time.time() - t0)
    print("\n".join(lines))
    sys.exit(code)


if __name__ == "__main__":
    main()
