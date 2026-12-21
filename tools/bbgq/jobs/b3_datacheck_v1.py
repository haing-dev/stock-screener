"""b3_datacheck_v1: B3 stage 1, data check of the 45 set-aside markets (docs/research/b3/STAGE1_DATA_CHECK.md).

Reads ONLY the two catalogs, manifests and LOCK files written by the readers (work\\bbg, work\\lseg) and the registered
list lib\\untouched_markets.csv. Opens no table, no workbook, no Panel; writes no file. Prints names, dates (YYYY-MM),
counts and status words. The report is assembled in memory and printed only if every cell passes the self-check
(int or str, no decimal-looking text); otherwise only "SELF-CHECK FAIL" is printed.

Optional presence pass (env B3_PRESENCE=design; OFF by default, see section 8 of the design): loads the DESIGN tables
only, keeps the has-an-observation mask of the needed columns, prints exact design months and the longest design gap.

Runner: cwd = Documents\\WRDS results\\local, BBG_WORK = local\\work (catalogs in work\\bbg and work\\lseg).
"""
import os
import sys

sys.path[:0] = [os.path.join(os.getcwd(), "lib"), os.path.join(os.getcwd(), "pylib")]

import builtins  # noqa: E402
import csv  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402

VERSION = "b3_datacheck-1.0.0"
MIN_MONTHS = 120                      # the B3 plan's rule: at least 120 months with a monthly observation
SEAL_YM = (2010, 12)                  # last design month; 2011-01 on = sealed years (counts only)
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
# Bloomberg support rows (file 2), labels as in docs/data_requests/bloomberg_v5/bloomberg_v5_tickers.csv
BBG_CPI = {"India": ("INFUTOTY Index", "India CPI y/y"), "Indonesia": ("IDCPIY Index", "Indonesia CPI y/y"),
           "Turkey": ("TUCPIY Index", "Turkey CPI y/y"), "Poland": ("POCPIYOY Index", "Poland CPI y/y"),
           "Russia": ("RUCPIYOY Index", "Russia CPI y/y ?")}
BBG_POLICY = {"Brazil": ("BZSTSETA Index", "Brazil Selic target"), "India": ("INRPYLD Index", "RBI repo ?"),
              "Korea": ("KORP7D Index", "Bank of Korea ?"), "China": ("CHLR12M Index", "China 1y loan prime rate ?"),
              "Turkey": ("TUBR1W Index", "Turkey 1w repo ?"), "Indonesia": ("IDBIRATE Index", "Indonesia BI rate ?"),
              "Poland": ("PORERATE Index", "Poland reference rate ?")}
# LSEG codes proposed for a later pull (NOT pulled; guesses that need a probe; lseg_untouched.csv needs patterns first)
PROPOSED = {("bond", "yield_long"): lambda m: ["%s10YT=RR" % ISO2[m]],
            ("currency", "spot"): lambda m: ["RUB="] if m == "RUB" else [],
            ("currency", "forward"): lambda m: ["RUB1M=", "RUB3M="] if m == "RUB" else []}

GATING = {"commodity": ("return_index", "front", "far"), "currency": ("spot", "forward"), "bond": ("yield_long",)}
RULES = {
    "commodity": {"trend": [("return_index",)], "carry": [("front",), ("far",)], "value": [("return_index",)],
                  "econ": [("return_index",)]},
    "currency": {"trend": [("spot",), ("forward", "local_rate_3m")], "carry": [("forward", "local_rate_3m")],
                 "value": [("spot",), ("local_cpi",)], "econ": [("spot",), ("free_themes",)]},
    "bond": {"trend": [("yield_long",), ("local_rate_3m",)], "carry": [("yield_long",), ("local_rate_3m",)],
             "value": [("yield_long",), ("local_cpi",)], "econ": [("yield_long",), ("free_themes",)]},
}
FREE_POSSIBLE = {"spot", "local_rate_3m", "local_cpi", "free_themes"}


# --------------------------------------------------------------------------------------------- self-check report
class Refused(Exception):
    """A cell that is not an int or a str, or a str that looks like a decimal number."""


FLOATY = re.compile(r"\d\.\d|(?<![A-Za-z0-9])\d+[eE][-+]?\d+(?![A-Za-z0-9])|(?<![A-Za-z])(nan|inf)(?![A-Za-z])",
                    re.I)
META_KEYS = {"job", "job_sha256", "python", "bbgdata", "lsegdata", "mode", "bbg_lock", "lseg_lock",
             "bbg_catalog", "lseg_catalog", "untouched_csv", "rule", "sealed_access_log", "started", "guard",
             "seal_warning", "load"}
META_OK = re.compile(r"^[A-Za-z0-9_.:/\\ ()=,+<>-]*$")


class Report:
    """Lines assembled in memory. Data cells: exactly int or str (no bool, float, numpy scalar, Decimal, date);
    a str cell must not look like a decimal number. META lines: fixed keys, plain text only."""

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
        if key not in META_KEYS:
            self.refused = "META line %d: key %s not allowed" % (len(self.lines) + 1, key)
            return
        txt = []
        for v in values:
            if type(v) is int:
                txt.append(str(v))
            elif type(v) is str and META_OK.match(v):
                txt.append(v)
            else:
                self.refused = "META line %d: value of type %s not allowed" % (len(self.lines) + 1, type(v).__name__)
                return
        self.lines.append(" | ".join(["META", key] + txt))

    def final(self):
        """Second pass over the assembled text; returns the lines to print."""
        if not self.refused:
            for n, ln in enumerate(self.lines, 1):
                if not ln.startswith("META |") and FLOATY.search(ln):
                    self.refused = "line %d failed the final scan" % n
                    break
        if self.refused:
            return ["SELF-CHECK FAIL | %s | no table printed" % self.refused]
        return self.lines + ["SELF-CHECK PASS | %d cells | all int or str | no decimal-looking text" % self.cells]


# --------------------------------------------------------------------------------------------- open guard
class GuardError(Exception):
    pass


class Guard:
    """While active, builtins.open accepts only the listed files, read-only. Anything under a 'sealed' folder, any
    write mode and any other path raise GuardError. Every attempt is recorded."""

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
            raise GuardError("sealed table refused: %s" % os.path.basename(p))
        if any(ch in mode for ch in "wax+"):
            self.refused.append(p)
            raise GuardError("write refused: %s" % os.path.basename(p))
        if p not in self.allowed:
            self.refused.append(p)
            raise GuardError("file not on the read list: %s" % os.path.basename(p))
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
    """'YYYY-MM-DD...' -> (y, m) or None."""
    m = re.match(r"^(\d{4})-(\d{2})", iso or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def ym_txt(t):
    return "%04d-%02d" % t if t else "-"


def span(a, b):
    return (b[0] - a[0]) * 12 + (b[1] - a[1]) + 1 if a and b else 0


def as_int(s):
    try:
        return int(str(s).strip() or 0)
    except ValueError:
        return 0


def norm_label(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def norm_code(code):
    return re.sub(r"[<>\s]", "", str(code)).upper()


def read_csv_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_side(root, registered, rep, tag):
    """manifest + LOCK + catalog of one reader -> (catalog rows or None, lock ok flag)."""
    try:
        with open(os.path.join(root, "manifest.json"), encoding="utf-8") as f:
            man = json.load(f)
        with open(os.path.join(root, "LOCK"), encoding="utf-8") as f:
            lock_file = f.read().strip()
        with open(os.path.join(root, "catalog.csv"), "rb") as f:
            cat_bytes = f.read()
    except (OSError, ValueError) as e:
        rep.meta("load", tag, "FAILED", type(e).__name__)
        return None, False, None
    lid = lock_id_of(man)
    ok = lid == lock_file == registered
    rep.meta(tag + "_lock", "recomputed " + lid, "LOCK file " + ("same" if lock_file == lid else "DIFFERENT"),
             "AS REGISTERED" if ok else "MISMATCH (registered " + registered + ")")
    csha = hashlib.sha256(cat_bytes).hexdigest()
    rows = list(csv.DictReader(io.StringIO(cat_bytes.decode("utf-8"))))
    rep.meta(tag + "_catalog", "sha256 " + ("matches the manifest" if csha == man["catalog"]["sha256"] else
                                            "DOES NOT MATCH the manifest"), "rows %d" % len(rows))
    return rows, ok and csha == man["catalog"]["sha256"], man


def log_state(root):
    p = os.path.join(root, "sealed_access.log")
    try:
        st = os.stat(p)
        return (st.st_size, int(st.st_mtime))
    except OSError:
        return None


# --------------------------------------------------------------------------------------------- expected candidates
def classify_bbg(row):
    """untouched_markets.csv row -> (class, market, kind, gating flag)."""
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
    n = re.search(r"(\d+) Comdty$", tk)
    n = int(n.group(1)) if n else 0
    kind = "other"
    if sheet == "Returns":
        kind = "return_index"
    elif sheet == "DailyCommodities":
        kind = "return_index_daily"
    elif sheet == "Curves":
        kind = {1: "front", 2: "second", 3: "third"}.get(n, "far")
    elif sheet == "ComFront":
        kind = "front"
    elif sheet == "ComCurve":
        kind = {2: "second", 12: "far"}.get(n, "curve_point")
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


def expected(untouched_rows):
    """-> list of candidate dicts (market, cls, kind, role, src, key...) and the market list found."""
    cands, markets = [], {}
    for r in untouched_rows:
        c = classify_bbg(r)
        if c is None:
            continue
        cls, mk, kind = c
        markets.setdefault((cls, mk), 0)
        markets[(cls, mk)] += 1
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


def _lseg_cand(mk, cls, kind, role, key):
    per, fc, field = key.split("|")
    fn, code = fc.split(":", 1)
    return {"market": mk, "cls": cls, "kind": kind, "role": role, "src": "LSEG", "per": per, "fn": fn,
            "code": code, "field": field, "key": key, "guess": key in LSEG_GUESS}


# --------------------------------------------------------------------------------------------- matching
def match_bbg(cand, idx):
    rows = idx.get((cand["file"], cand["sheet"], cand["code"], cand["field"]), [])
    return _pick(rows), len(rows)


def match_lseg(cand, idx):
    rows = idx.get((cand["per"], cand["fn"], norm_code(cand["code"]), cand["field"]), [])
    return _pick(rows), len(rows)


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
    out = {"status": "absent", "first": "-", "last": "-", "months": "-", "to2010": "-", "from2011": "-",
           "missing": "-", "gap": "-", "identity": "not in catalog", "enough": "no", "note": "", "per": "-",
           "sid": "", "file": "-"}
    if row is None:
        if cand.get("per") == "D" or "daily" in cand["kind"] or cand["sheet" if cand["src"] == "BBG" else "fn"
                                                                             ].startswith("Daily"):
            out["enough"] = "-"
        return out
    st = row.get("status", "")
    per = row.get("per", cand.get("per", "M"))
    out["status"], out["per"] = st, per
    out["sid"] = row.get("series_id", "")
    out["file"] = row.get("file", "") or "-"
    f, l_ = ym(row.get("first")), ym(row.get("last"))
    nd, ns = as_int(row.get("n_design")), as_int(row.get("n_sealed"))
    out["first"], out["last"] = ym_txt(f), ym_txt(l_)
    if per == "M":
        n = nd + ns
        out["months"], out["to2010"], out["from2011"] = n, nd, ns
        if f and l_ and n:
            miss = span(f, l_) - n
            out["missing"] = miss
            out["gap"] = 0 if miss == 0 else "<=%d" % miss
    else:
        out["note"] = "daily: %d days to 2010 / %d days from 2011" % (nd, ns)
    # identity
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
        if as_int(row.get("count")) != (nd + ns) and per == "M" and st == "ok":
            out["note"] = (out["note"] + " count column differs from n_design + n_sealed").strip()
        if row.get("source", "first") not in ("", "first"):
            out["note"] = (out["note"] + " source %s" % row.get("source")).strip()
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
    if per != "M":
        out["enough"] = "-"
    else:
        out["enough"] = "yes" if (st == "ok" and ident == "confirmed" and out["months"] >= MIN_MONTHS) else "no"
    if cand["kind"] == "far_3m":
        out["note"] = (out["note"] + " 3-month point, not counted as far").strip()
    if cand["kind"] == "policy_rate":
        out["note"] = (out["note"] + " policy rate, not a 3-month rate; never counted").strip()
    return out


# --------------------------------------------------------------------------------------------- presence pass
def presence(work, bbg_rows_needed, lseg_needed):
    """OPTIONAL (B3_PRESENCE=design). Design tables only. Returns {(src, per, sid): (months, longest gap)}.
    Values are loaded with the frame and dropped at once; only the has-an-observation mask is kept."""
    import pandas as pd
    out = {}
    for per, nm in (("M", "monthly"), ("D", "daily")):
        sids = sorted({s for (p, s) in bbg_rows_needed if p == per})
        if not sids:
            continue
        df = pd.read_pickle(os.path.join(work, "bbg", "design", nm + ".pkl"))
        cols = [s for s in sids if s in df.columns]
        mask = df[cols].notna()
        del df
        for s in cols:
            idx = mask.index[mask[s].to_numpy()]
            out[("BBG", per, s)] = _months_gap(sorted({(d.year, d.month) for d in idx}))
        del mask
    if lseg_needed:
        df = pd.read_pickle(os.path.join(work, "lseg", "design", "long.pkl"))
        keep = df["sid"].isin({s for (_, s) in lseg_needed})
        small = df.loc[keep, ["sid", "per", "key"]].copy()
        del df
        for (p, s), g in small.groupby(["per", "sid"]):
            if (p, s) in lseg_needed:
                out[("LSEG", p, s)] = _months_gap(sorted({(d.year, d.month) for d in g["key"]}))
        del small
    return out


def _months_gap(months):
    if not months:
        return 0, 0
    gap = 0
    for a, b in zip(months, months[1:]):
        gap = max(gap, span(a, b) - 2)
    return len(months), gap


# --------------------------------------------------------------------------------------------- the check
def find_untouched(env_cwd):
    for p in (os.path.join(env_cwd, "lib", "untouched_markets.csv"), os.path.join(env_cwd, "untouched_markets.csv"),
              os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "untouched_markets.csv")):
        if os.path.exists(p):
            return p
    return None


def run(work, untouched_path, mode="catalog", job_sha="", lib_versions=("-", "-")):
    """-> (lines to print, guard). Everything is read under the guard; nothing is written."""
    rep = Report()
    rep.meta("job", VERSION)
    rep.meta("job_sha256", job_sha or "-")
    rep.meta("python", sys.version.split()[0])
    rep.meta("bbgdata", lib_versions[0])
    rep.meta("lsegdata", lib_versions[1])
    rep.meta("mode", mode)
    rep.meta("started", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    rep.meta("rule", "enough = monthly row, status ok, identity confirmed, at least %d months with an observation"
             % MIN_MONTHS)
    bbg_root, lseg_root = os.path.join(work, "bbg"), os.path.join(work, "lseg")
    logs0 = (log_state(bbg_root), log_state(lseg_root))
    allowed = [os.path.join(bbg_root, n) for n in ("manifest.json", "LOCK", "catalog.csv")] + \
              [os.path.join(lseg_root, n) for n in ("manifest.json", "LOCK", "catalog.csv")]
    if untouched_path:
        allowed.append(untouched_path)
    if mode == "presence-design":
        allowed += [os.path.join(bbg_root, "design", "monthly.pkl"), os.path.join(bbg_root, "design", "daily.pkl"),
                    os.path.join(lseg_root, "design", "long.pkl")]
    guard = Guard(allowed)
    with guard:
        try:
            _check(rep, work, untouched_path, mode)
        except GuardError as e:
            rep.lines.append("GUARD STOP | %s" % str(e).replace(".", " "))
            rep.meta("guard", "STOPPED")
    logs1 = (log_state(bbg_root), log_state(lseg_root))
    rep.meta("sealed_access_log", "unchanged" if logs0 == logs1 else "CHANGED")
    rep.meta("guard", "opens %d" % len(guard.opened), "distinct files %d" % len(set(guard.opened)),
             "refused %d" % len(guard.refused))
    return rep.final() + ["=== END ==="], guard


def _check(rep, work, untouched_path, mode):
    bbg_rows, bbg_ok, bman = load_side(os.path.join(work, "bbg"), REG_BBG_LOCK, rep, "bbg")
    lseg_rows, lseg_ok, _ = load_side(os.path.join(work, "lseg"), REG_LSEG_LOCK, rep, "lseg")
    if not untouched_path:
        rep.meta("untouched_csv", "NOT FOUND")
        return
    ush = sha256_file(untouched_path)
    reg_ush = (bman or {}).get("config", {}).get("untouched_markets.csv", "")
    rep.meta("untouched_csv", "sha256 " + ush, "matches the Bloomberg manifest" if ush == reg_ush else "DIFFERS from "
             "the Bloomberg manifest")
    cands, markets = expected(read_csv_rows(untouched_path))
    by_class = {}
    for (cls, mk) in markets:
        by_class.setdefault(cls, []).append(mk)
    want = {"commodity": COMMODITIES, "currency": CURRENCIES, "bond": BONDS}
    for cls, n in N_CLASS.items():
        got = sorted(by_class.get(cls, []))
        rep.add("MARKETS", cls, len(got), "as registered" if sorted(want[cls]) == got and len(got) == n else
                "DIFFERS from the design list")
    bidx, lidx = {}, {}
    for r in bbg_rows or []:
        bidx.setdefault((r.get("file", ""), r.get("sheet", ""), r.get("ticker", ""), r.get("field", "")), []).append(r)
    for r in lseg_rows or []:
        lidx.setdefault((r.get("per", ""), r.get("fn", ""), norm_code(r.get("code", "")), r.get("field", "")),
                        []).append(r)
    facts = []
    for c in cands:
        if c["src"] == "BBG":
            row, nrows = match_bbg(c, bidx) if bbg_rows is not None else (None, 0)
        else:
            row, nrows = match_lseg(c, lidx) if lseg_rows is not None else (None, 0)
        j = judge(c, row)
        if nrows > 1:
            j["note"] = (j["note"] + " %d catalog rows, primary reported" % nrows).strip()
        facts.append((c, j))
    pres = {}
    if mode == "presence-design":
        need_b = {(j["per"], j["sid"]) for c, j in facts if c["src"] == "BBG" and j["sid"]}
        need_l = {(j["per"], j["sid"]) for c, j in facts if c["src"] == "LSEG" and j["sid"]}
        pres = presence(work, need_b, need_l)
    # ---- ROW lines
    for c, j in facts:
        where = "%s/%s" % (c["file"], c["sheet"]) if c["src"] == "BBG" else "%s/%s" % (j["file"], c["fn"])
        code = c["code"]
        pm, pg = "-", "-"
        if pres and j["sid"]:
            v = pres.get((c["src"], j["per"], j["sid"]))
            if v is not None:
                pm, pg = v
        rep.add("ROW", c["market"], c["cls"], c["kind"], c["role"], c["src"], where, code, c["field"], j["per"],
                j["status"], j["first"], j["last"], j["months"], j["to2010"], j["from2011"], j["missing"], j["gap"],
                pm, pg, j["identity"], j["enough"], j["note"] or "-")
    # ---- MARKET lines
    served = {}
    for c, j in facts:
        if j["enough"] == "yes":
            served.setdefault(c["market"], set()).add(c["kind"])
    totals = {}
    replace = []
    for cls, mks in (("commodity", COMMODITIES), ("currency", CURRENCIES), ("bond", BONDS)):
        for mk in mks:
            have = set(served.get(mk, set()))
            if cls != "commodity":
                country = CCY_COUNTRY.get(mk, mk)
                have |= {k for k in served.get(country, set()) if k == "local_cpi"}
            words = {}
            for rule, reqs in RULES[cls].items():
                states = []
                for alts in reqs:
                    if any(a in have for a in alts):
                        states.append("yes")
                    elif any(a in FREE_POSSIBLE for a in alts):
                        states.append("open")
                    else:
                        states.append("no")
                words[rule] = "no" if "no" in states else ("open" if "open" in states else "yes")
                totals[(cls, rule, words[rule])] = totals.get((cls, rule, words[rule]), 0) + 1
            gat = [k for k in GATING[cls] if k in have]
            miss = [k for k in GATING[cls] if k not in have]
            rep.add("MARKET", mk, cls, words["trend"], words["carry"], words["value"], words["econ"],
                    "served " + (" ".join(gat) or "none"), "not served " + (" ".join(miss) or "none"))
            for k in miss:
                replace.append((cls, mk, k))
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
    countries = sorted({CCY_COUNTRY[c] for c in CURRENCIES} | set(BONDS))
    for country in countries:
        cpi = [c["code"] for c, j in facts if c["market"] == country and c["kind"] == "local_cpi" and
               j["enough"] == "yes"]
        pol = [c["code"] for c, j in facts if c["market"] == country and c["kind"] == "policy_rate"]
        rep.add("SUPPORT", country, "local_cpi " + ("yes " + " ".join(cpi) if cpi else "open (free OECD not checked)"),
                "local_rate_3m open (no licensed candidate; free OECD not checked)",
                "policy_rate listed " + (" ".join(pol) or "none") + " (info only)")
    # ---- EXTRA lines: held-back catalog rows outside the expected list
    exp_b = {(c["file"], c["sheet"], c["code"]) for c in cands if c["src"] == "BBG"}
    extra_b = sorted({(r.get("file", ""), r.get("sheet", ""), r.get("ticker", ""), r.get("field", ""))
                      for r in bbg_rows or [] if str(r.get("untouched", "")).strip() == "1" and
                      (r.get("file", ""), r.get("sheet", ""), r.get("ticker", "")) not in exp_b})
    other_fields = [x for x in extra_b if (x[0], x[1], x[2]) in exp_b]
    for x in extra_b:
        rep.add("EXTRA", "BBG", "%s|%s" % (x[0], x[1]), x[2], x[3])
    rep.add("EXTRA", "BBG", "held-back rows outside the expected tickers", len(extra_b) - len(other_fields))
    exp_l = {(c["per"], c["fn"], norm_code(c["code"]), c["field"]) for c in cands if c["src"] == "LSEG"}
    extra_l = sorted({"%s:%s" % (r.get("fn", ""), r.get("code", "")) for r in lseg_rows or []
                      if str(r.get("untouched", "")).strip() == "1" and
                      (r.get("per", ""), r.get("fn", ""), norm_code(r.get("code", "")), r.get("field", "")) not in exp_l})
    rep.add("EXTRA", "LSEG", "held-back codes outside the 45-market candidates", len(extra_l),
            " ".join(extra_l[:40]) + (" ..." if len(extra_l) > 40 else ""))
    # ---- seal warnings
    for c, j in facts:
        if j["identity"] == "flag missing":
            rep.meta("seal_warning", "%s %s %s is not flagged held back in its catalog" % (c["src"], c["market"],
                                                                                          c["code"]))
    # ---- TOTAL lines
    cnt = {}
    for c, j in facts:
        k = (c["src"], c["role"], j["status"], j["identity"])
        cnt[k] = cnt.get(k, 0) + 1
    for k in sorted(cnt):
        rep.add("TOTAL", "rows", k[0], k[1], "status " + k[2], "identity " + k[3], cnt[k])
    for cls in ("commodity", "currency", "bond"):
        for rule in ("trend", "carry", "value", "econ"):
            rep.add("TOTAL", "markets", cls, rule, "yes %d" % totals.get((cls, rule, "yes"), 0),
                    "open %d" % totals.get((cls, rule, "open"), 0), "no %d" % totals.get((cls, rule, "no"), 0))
    rep.add("TOTAL", "replace lines", len(replace))
    rep.add("VERDICT", "locks as registered" if (bbg_ok and lseg_ok) else "NOT AS REGISTERED: this table is not the "
            "stage-1 table of the registered data")


def main():
    cwd = os.getcwd()
    work = os.environ.get("BBG_WORK", os.path.join(cwd, "work"))
    mode = "presence-design" if os.environ.get("B3_PRESENCE", "").strip().lower() == "design" else "catalog"
    t0 = time.time()
    try:
        job_sha = sha256_file(os.path.abspath(__file__))
    except OSError:
        job_sha = ""
    libv = []
    for name in ("bbgdata", "lsegdata"):          # imported before the guard; only their version is printed
        try:
            libv.append(getattr(__import__(name), "VERSION", "-"))
        except Exception:  # noqa: BLE001
            libv.append("not importable")
    if mode == "presence-design":
        import pandas  # noqa: F401  (imported before the guard)
    lines, _ = run(work, find_untouched(cwd), mode, job_sha, tuple(libv))
    print("=== b3_datacheck_v1 ===")
    for ln in lines[:-1]:
        print(ln)
    print("=== END === %ds" % int(time.time() - t0))


if __name__ == "__main__":
    main()
