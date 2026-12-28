"""seal_coverage: the coverage rule of the seal entry 2026-12-22 (gm/CHANGES.md first entry, item 8; referee's ruling
docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md M7; build note docs/research/b3/BUILD_SEAL.md).

Before ANY LSEG or Bloomberg request file is given to the user, run

    python3 tools/bbgq/seal_coverage.py FILE [FILE ...] [--bbg-list CSV] [--lseg-list CSV]

It reads every code / ticker named in the file(s) (xlsx / xlsm: every cell text and formula of every sheet, never a
computed value; csv / txt: every cell / line), applies BOTH registered set-aside lists the way the readers do
(Bloomberg: exact ticker string, bbgdata.read_untouched; LSEG: each pattern searched in the upper-case code without
< > and spaces, lsegdata._untouched) and prints, for every code that belongs to one of the 45 set-aside markets or
their related instruments (recognised by the rules below, which are wider than the lists on purpose), one line
"CODE | <BBG|LSEG> | <code> | <market> | covered" or "... | NOT covered". Names only: no value, no catalog, no data.
Exit 0 and "VERDICT | may be given out" when every recognised code is covered; exit 2 and "VERDICT | NOT TO BE GIVEN
OUT" when any is NOT covered (the file waits for a registered list change); exit 1 on an unreadable input. No pull or
probe of a held-back code happens before the gates of item 6 of the entry have passed (rule, not code).

Recognition (since seal_coverage-1.0.0; the 45 markets = tools/bbgq/untouched_markets.csv; "related instrument" =
the referee's line in section 2 of the ruling: same commodity on any exchange / contract / index, same currency against
any currency at any tenor, same government's local-currency rates at any tenor incl. futures and swaps; NOT country
statistics, equities, hard-currency credit, multi-market composites):
  Bloomberg: every ticker on the Bloomberg list; generic or specific futures of the commodity roots and the Korea bond
  futures roots (yellow key Comdty only, so 'SM1 Index' = SMI and 'QC1 Index' = OMXS30 are not recognised); LME, S&P
  GSCI and BCOM single-commodity tickers of the 11 commodities; Curncy tickers of the 15 currencies (incl. CNH and the
  NDF roots of the list); the yield ticker families of the list's 19 bond markets; generic government tickers GT<ccy>.
  LSEG: futures / continuations of the commodity roots (CC LCC LH FC KW SM BO LGO), LME cash / 3-month (L(AH|ZZ|NI|ED)),
  Workspace LME (C?M(AL|ZN|NI|PB)), GSCI GS<code>; currency codes of the 15 currencies ending in '=' (any cross,
  tenor, NDF, vol); Korea bond futures; Workspace yields <CC>nnY..=RR and Datastream benchmarks BM<cc>nnY of the 19;
  local swap / OIS / IRS codes of the 19 bond markets' currencies.
A code the rules do not recognise is not printed (it is not one of the 45 markets by these rules); the count is.

Version 1.1.0 (seal entry check M2, docs/research/b3/CHECK_SEAL_CODE.md sections 5 and 9; build note
docs/research/b3/BUILD_SEAL_FOLLOWUP.md). FAIL CLOSED for local-rate forms of the 19 bond markets, which neither list
holds (a list change for them is a separate, registered proposal: docs/research/b3/PROPOSAL_LIST_LOCAL_RATES.md):
  - case: a Bloomberg ticker is recognised in any case (yellow key, pricing source and letters folded), but it is
    COVERED only when its exact string is on the list, as bbgdata flags it (a lower-case 'ke1 comdty' is NOT covered);
  - Bloomberg swaps / OIS: <2-letter prefix>SW... / SO... + tenor (bare or with a source and yellow key); a prefix of
    the 19 (KW CC IR IH TB MR NT PP BC MP CL CH PS SA PZ HF CK TY RR) -> that market; a known developed prefix -> not
    recognised; any OTHER prefix -> "unsure" (NOT covered);
  - Bloomberg money-market roots of the 19 (WIBR TRLIB SHIF KWCD JIBA BUBOR PRIB MXIB BZDI MIBOR JIIN KLIB TAIB THFX
    MOSKP MOSPR COOV CLIC CNRR), bare or with a yellow key;
  - Datastream deposit codes EC<3 letters><tenor>: an ISO code or Datastream country code of the 19 -> that market; a
    known developed code (USD UKP EUR JAP SWF CAD AUD NZD SWE NOR DKN WGM MAM ...) -> not recognised; any other ->
    "unsure" (NOT covered);
  - LSEG / Workspace: codes of KRW / BRL / MXN / ZAR with a rate word (CD DI TIIE JIBAR KOFR IBOR DEPO FRA OIS IRS SW
    CCS NDS REPO), and the money-market roots JIBAR TIIE KOFR MOSPRIME WIBOR BUBOR PRIBOR SHIBOR MIBOR KLIBOR TAIBOR;
  - catch-all: an unrecognised code holding a currency code of the 19 bond markets AND a rate word -> "unsure"
    (NOT covered: a person looks at it, then a registered list change or a corrected request file).
"""
import argparse
import csv
import os
import re
import sys

VERSION = "seal_coverage-1.1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DEFAULT_BBG = os.path.join(HERE, "untouched_markets.csv")
DEFAULT_LSEG = os.path.join(REPO, "tools", "lseg", "lseg_untouched.csv")

CCY15 = ["CNY", "CNH", "TWD", "INR", "IDR", "MYR", "THB", "PHP", "CLP", "COP", "PEN", "TRY", "PLN", "HUF", "CZK", "RUB"]
CCY_MARKET = {"CNH": "CNY"}
BOND_CCY = {"KRW": "Korea", "CNY": "China", "INR": "India", "IDR": "Indonesia", "THB": "Thailand", "MYR": "Malaysia",
            "TWD": "Taiwan", "PHP": "Philippines", "BRL": "Brazil", "MXN": "Mexico", "COP": "Colombia", "CLP": "Chile",
            "PEN": "Peru", "ZAR": "South Africa", "PLN": "Poland", "HUF": "Hungary", "CZK": "Czech Republic",
            "TRY": "Turkey", "RUB": "Russia"}
RIC_CC = {"KR": "Korea", "CN": "China", "IN": "India", "ID": "Indonesia", "TH": "Thailand", "MY": "Malaysia",
          "TW": "Taiwan", "PH": "Philippines", "BR": "Brazil", "MX": "Mexico", "CO": "Colombia", "CL": "Chile",
          "PE": "Peru", "ZA": "South Africa", "PL": "Poland", "HU": "Hungary", "CZ": "Czech Republic", "TR": "Turkey",
          "RU": "Russia"}
DS_CC = {"KO": "Korea", "CH": "China", "IN": "India", "ID": "Indonesia", "TH": "Thailand", "MY": "Malaysia",
         "TA": "Taiwan", "PH": "Philippines", "BR": "Brazil", "MX": "Mexico", "CB": "Colombia", "CL": "Chile",
         "PE": "Peru", "SA": "South Africa", "PO": "Poland", "HN": "Hungary", "CZ": "Czech Republic", "TK": "Turkey",
         "RS": "Russia"}
BBG_COM_ROOT = {"CC": "cocoa", "QC": "cocoa", "LH": "lean hogs", "FC": "feeder cattle", "KW": "KC wheat",
                "SM": "soybean meal", "BO": "soybean oil", "LA": "aluminium", "LX": "zinc", "LN": "nickel",
                "LL": "lead", "QS": "gasoil", "KE": "Korea", "KAA": "Korea"}
GS_CODE = {"CC": "cocoa", "LH": "lean hogs", "FC": "feeder cattle", "KW": "KC wheat", "IA": "aluminium", "IZ": "zinc",
           "IK": "nickel", "IL": "lead", "GO": "gasoil"}
BCOM_CODE = {"LH": "lean hogs", "KW": "KC wheat", "SM": "soybean meal", "BO": "soybean oil", "AL": "aluminium",
             "ZS": "zinc", "NI": "nickel"}
LME_BBG = {"AH": "aluminium", "ZS": "zinc", "NI": "nickel", "PB": "lead"}
LSEG_COM_ROOT = {"CC": "cocoa", "LCC": "cocoa", "LH": "lean hogs", "FC": "feeder cattle", "KW": "KC wheat",
                 "SM": "soybean meal", "BO": "soybean oil", "LGO": "gasoil"}
LME_DS = {"AH": "aluminium", "ZZ": "zinc", "NI": "nickel", "ED": "lead"}
LME_WS = {"AL": "aluminium", "ZN": "zinc", "NI": "nickel", "PB": "lead"}
NDF_ROOT = {"CCN": "CNY", "CHN": "CLP", "CLN": "COP", "IHN": "IDR", "IRN": "INR", "MRN": "MYR", "NTN": "TWD",
            "PPN": "PHP"}
MONTHS = "FGHJKMNQUVXZ"
BBG_TICKER = re.compile(r"^[A-Z0-9][A-Z0-9 +/.\-]*\s(Comdty|Index|Curncy|Govt|Corp)$", re.I)     # 1.1.0: any case
YELLOW = {"comdty": "Comdty", "index": "Index", "curncy": "Curncy", "govt": "Govt", "corp": "Corp"}
# 1.1.0 (M2): local swap / OIS prefixes of the 19 bond markets; developed prefixes seen in the repo's requests
SW_PREFIX_EM = {"KW": "Korea", "CC": "China", "IR": "India", "IH": "Indonesia", "TB": "Thailand", "MR": "Malaysia",
                "NT": "Taiwan", "PP": "Philippines", "BC": "Brazil", "MP": "Mexico", "CL": "Colombia", "CH": "Chile",
                "PS": "Peru", "SA": "South Africa", "PZ": "Poland", "HF": "Hungary", "CK": "Czech Republic",
                "TY": "Turkey", "RR": "Russia"}
SW_PREFIX_DEV = {"US", "EU", "EE", "BP", "JY", "SF", "CD", "AD", "ND", "NK", "SK", "DK", "HD", "SD", "IS", "BB"}   # BB = BBSW (AUD)
MM_ROOT_BBG = {"WIBR": "Poland", "TRLIB": "Turkey", "SHIF": "China", "KWCD": "Korea", "JIBA": "South Africa",
               "BUBOR": "Hungary", "PRIB": "Czech Republic", "MXIB": "Mexico", "BZDI": "Brazil", "MIBOR": "India",
               "JIIN": "Indonesia", "KLIB": "Malaysia", "TAIB": "Taiwan", "THFX": "Thailand", "MOSKP": "Russia",
               "MOSPR": "Russia", "COOV": "Colombia", "CLIC": "Chile", "CNRR": "China"}
EC_EM = dict(BOND_CCY)
EC_EM.update({"KOR": "Korea", "CHN": "China", "IND": "India", "IDN": "Indonesia", "THA": "Thailand", "MAL": "Malaysia",
              "TAI": "Taiwan", "PHI": "Philippines", "BRA": "Brazil", "MEX": "Mexico", "COL": "Colombia",
              "CHL": "Chile", "PER": "Peru", "SAF": "South Africa", "POL": "Poland", "HUN": "Hungary",
              "CZE": "Czech Republic", "TUR": "Turkey", "TKL": "Turkey", "RUS": "Russia", "CNH": "China"})
EC_DEV = {"USD", "UKP", "GBP", "EUR", "JAP", "JPY", "SWF", "CHF", "CAD", "AUD", "NZD", "SWE", "SEK", "NOR", "NOK", "DKN",
          "DKK", "WGM", "MAM", "ECU", "FFR", "ITL", "ESP", "BFR", "NLG", "HKD", "SGD", "ISR"}
RATE_WORD = r"(CD|DI|TIIE|JIBAR|KOFR|IBOR|BOR|DEPO|FRA|OIS|IRS|SW|CCS|NDS|REPO)"
MM_ROOT_LSEG = {"JIBAR": "South Africa", "TIIE": "Mexico", "KOFR": "Korea", "MOSPRIME": "Russia", "WIBOR": "Poland",
                "BUBOR": "Hungary", "PRIBOR": "Czech Republic", "SHIBOR": "China", "MIBOR": "India",
                "KLIBOR": "Malaysia", "TAIBOR": "Taiwan"}
UNSURE = "unsure: local-rate form of the 45"
QUOTED = re.compile(r'"((?:[^"]|"")*)"')


def norm_code(code):
    """As lsegdata.norm_code: '<KTBc1>' and 'KTBc1' are one instrument; patterns see the upper-case form."""
    return re.sub(r"[<>\s]", "", str(code)).upper()


# ------------------------------------------------------------------------------------------- the two lists
def read_bbg_list(path):
    """As bbgdata.read_untouched: {ticker (stripped): reason}."""
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["ticker"].strip(), r["reason"].strip())
    return out


def read_lseg_list(path):
    """As lsegdata.load_config / _read_csv: rows whose first cell starts with '#' are skipped; pattern compiled."""
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (r.get(next(iter(r)), "") or "").startswith("#"):
                continue
            out.append((re.compile(r["pattern"].strip()), r["reason"].strip()))
    return out


def lseg_flag(pats, code):
    """As lsegdata._untouched: the first pattern found in the normalised code."""
    for rx, reason in pats:
        if rx.search(norm_code(code)):
            return reason
    return ""


# ------------------------------------------------------------------------------------------- recognition
def bbg_canon(t):
    """1.1.0: 'ke1 comdty' -> 'KE1 Comdty', 'cdsw2 cmpn curncy' -> 'CDSW2 CMPN Curncy' (recognition only; coverage
    stays the exact string, as bbgdata flags it)."""
    m = re.match(r"^(.*\S)\s+(comdty|index|curncy|govt|corp)$", t.strip(), re.I)
    if not m:
        return t.strip().upper()
    return re.sub(r"\s+", " ", m.group(1).upper()) + " " + YELLOW[m.group(2).lower()]


def bbg_name_market(name):
    """1.1.0 (M2): the name part of a Bloomberg ticker (no source, no yellow key, upper case) -> market of the 19, the
    UNSURE word, or None."""
    m = re.match(r"^([A-Z]{2})(SW|SO)[A-Z]{0,5}\d{1,2}[A-Z]?$", name)
    if m:
        if m.group(1) in SW_PREFIX_EM:
            return SW_PREFIX_EM[m.group(1)]
        return None if m.group(1) in SW_PREFIX_DEV else UNSURE
    for root, mk in MM_ROOT_BBG.items():
        if re.match(r"^%s[0-9A-Z]{0,8}$" % root, name):
            return mk
    return None


def bbg_bare_market(code):
    """1.1.0: a bare Bloomberg-style code in a list (no yellow key), any case, e.g. 'PZSWO5', 'wibr3m', 'KWCDC'."""
    c = re.sub(r"\s+", "", str(code)).upper()
    return bbg_name_market(c)


def unsure_market(code):
    """1.1.0 catch-all: an unrecognised code with a currency code of the 19 bond markets and a rate word."""
    c = re.sub(r"[<>\s]", "", str(code)).upper()
    if re.search(r"(%s)" % "|".join(BOND_CCY), c) and re.search(RATE_WORD, c):
        return UNSURE
    m = re.match(r"^EC([A-Z]{3})(\d{1,2}[DWMY]|SN|ON|TN)$", c)
    if m and m.group(1) not in EC_DEV:
        return UNSURE
    return None


def bbg_market(t, listed):
    """Bloomberg ticker -> market of the 45 (or related) or None. 1.1.0: recognised in canonical case; local swap /
    OIS / money-market forms of the 19 (M2)."""
    t = bbg_canon(t)
    if t in listed:
        m = re.search(r"\(([^)]*)\)", listed[t])
        return (m.group(1).replace("gm ALT_COMMOD ", "") if m else "listed")
    m = re.match(r"^([A-Z]{2,3}?)\s?(\d{1,2}|[%s]\d{1,2})\s+Comdty$" % MONTHS, t)
    if m and m.group(1) in BBG_COM_ROOT:
        return BBG_COM_ROOT[m.group(1)]
    m = re.match(r"^LM(AH|ZS|NI|PB)\w*\s+(Comdty|Index)$", t)
    if m:
        return LME_BBG[m.group(1)]
    m = re.match(r"^SPGS(CC|LH|FC|KW|IA|IZ|IK|IL|GO)\w*\s+Index$", t)
    if m:
        return GS_CODE[m.group(1)]
    m = re.match(r"^BCOM(LH|KW|SM|BO|AL|ZS|NI)\w*\s+Index$", t)
    if m:
        return BCOM_CODE[m.group(1)]
    m = re.match(r"^(\S+)(\s+[A-Z]{3,4})?\s+(Curncy|Index)$", t)          # 1.1.0: local swap / OIS / money market
    if m:
        mk = bbg_name_market(m.group(1))
        if mk:
            return mk
    m = re.match(r"^([A-Z]{3})?(%s)[0-9A-Z+]*\s+Curncy$" % "|".join(CCY15), t)
    if m:
        return CCY_MARKET.get(m.group(2), m.group(2))
    m = re.match(r"^(%s)[0-9A-Z+]*\s+Curncy$" % "|".join(NDF_ROOT), t)
    if m:
        return NDF_ROOT[m.group(1)]
    m = re.match(r"^GT(%s)\w*\s+(Govt|Corp|Index)$" % "|".join(BOND_CCY), t)
    if m:
        return BOND_CCY[m.group(1)]
    for fam, mk in bond_families(listed).items():
        if re.match(r"^%s\d+(YR|Y)?\s+Index$" % re.escape(fam), t):
            return mk
    return None


_FAM = {}


def bond_families(listed):
    """Yield ticker families of the list's bond rows: 'GVSK10YR Index' -> 'GVSK' (Korea)."""
    key = id(listed)
    if key not in _FAM:
        fam = {}
        for t, reason in listed.items():
            if "government bond yield" in reason and t.endswith(" Index"):
                m = re.match(r"^([A-Z]+?)\d+(YR|Y)?\s+Index$", t)
                mk = re.search(r"\(([^)]*)\)", reason)
                if m and mk:
                    fam[m.group(1)] = mk.group(1)
        _FAM[key] = fam
    return _FAM[key]


def lseg_market(code):
    """LSEG code (any of the four functions) -> market of the 45 (or related) or None."""
    c = norm_code(code)
    m = re.match(r"^(LCC|LGO|CC|LH|FC|KW|SM|BO)(C\d+|[%s]\d{1,2}(\^\d)?)$" % MONTHS, c)
    if m:
        return LSEG_COM_ROOT[m.group(1)]
    m = re.match(r"^L(AH|ZZ|NI|ED)(CASH|3MTH|\d*)$", c)
    if m:
        return LME_DS[m.group(1)]
    m = re.match(r"^C?M(AL|ZN|NI|PB)\d*$", c)
    if m:
        return LME_WS[m.group(1)]
    m = re.match(r"^GS(CC|LH|FC|KW|IA|IZ|IK|IL|GO)(TOT|EXR|SPT)?$", c)
    if m:
        return GS_CODE[m.group(1)]
    m = re.match(r"^(KTB|10TB|LKTB)(C\d+|[%s]\d{1,2})$" % MONTHS, c)
    if m:
        return "Korea"
    m = re.match(r"^([A-Z]{3})?(%s)[0-9A-Z]*=[A-Z]*$" % "|".join(CCY15), c)
    if m:
        return CCY_MARKET.get(m.group(2), m.group(2))
    m = re.match(r"^(%s)\d+Y[A-Z]*=RR$" % "|".join(RIC_CC), c)
    if m:
        return RIC_CC[m.group(1)]
    m = re.match(r"^BM(%s)\d+Y$" % "|".join(DS_CC), c)
    if m:
        return DS_CC[m.group(1)]
    m = re.match(r"^(%s)[A-Z0-9]*(IRS|OIS|SW|NDS|CCS)[A-Z0-9]*=?[A-Z]*$" % "|".join(BOND_CCY), c)
    if m:
        return BOND_CCY[m.group(1)]
    m = re.match(r"^(KRW|BRL|MXN|ZAR)[A-Z0-9]*%s[A-Z0-9]*=?[A-Z]*$" % RATE_WORD, c)    # 1.1.0 (M2)
    if m:
        return BOND_CCY[m.group(1)]
    for root, mk in MM_ROOT_LSEG.items():                                       # 1.1.0 (M2)
        if re.match(r"^%s[0-9A-Z]{0,6}=?[A-Z]*$" % root, c):
            return mk
    m = re.match(r"^EC([A-Z]{3})(\d{1,2}[DWMY]|SN|ON|TN)$", c)                    # 1.1.0: Datastream deposit codes
    if m and m.group(1) in EC_EM:
        return EC_EM[m.group(1)]
    return None


# ------------------------------------------------------------------------------------------- reading request files
def cell_texts(path):
    """Every text cell and formula of an xlsx / xlsm (never a computed value), or every cell / line of a csv / txt."""
    low = path.lower()
    if low.endswith((".xlsx", ".xlsm")):
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=False)
        try:
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    for v in row:
                        if isinstance(v, str) and v.strip():
                            yield v
        finally:
            wb.close()
    else:
        with open(path, newline="", encoding="utf-8-sig") as f:
            for row in csv.reader(f):
                for v in row:
                    if v.strip():
                        yield v


def codes_in(text):
    """-> list of (source, code). LSEG codes from the four functions' formulas (lsegdata.parse_formula's rules, re-stated:
    first argument, comma-separated for RDP.Data / DSGRID); Bloomberg tickers from text cells and quoted arguments."""
    out = []
    t = re.sub(r"^\s*formula:\s*", "", text.strip()).lstrip("=").strip()
    m = re.match(r"([A-Za-z][A-Za-z0-9_.]*)\s*\(", t)
    if m:
        fn = m.group(1).upper()
        q = QUOTED.findall(t)
        if fn in ("RHISTORY", "RDP.HISTORICALPRICING") and q:
            out.append(("LSEG", q[0].replace('""', '"').strip()))
        elif fn in ("RDP.DATA", "TR", "DSGRID") and q and t[m.end():].lstrip().startswith('"'):
            out += [("LSEG", c.strip()) for c in q[0].split(",") if c.strip()]
        for s in q:                                   # BDH / BDP / BDS and any quoted Bloomberg ticker
            s = s.strip()
            if BBG_TICKER.match(s):
                out.append(("BBG", s))
        return out
    s = text.strip()
    if BBG_TICKER.match(s):
        out.append(("BBG", s))
    elif re.fullmatch(r"(RH|RD|DS|HP):[^\s|]+(\|[A-Za-z0-9_.]+)?", s):    # series ids as in the readers' catalogs
        out.append(("LSEG", s.split(":", 1)[1].split("|")[0]))
    elif re.fullmatch(r"<?[A-Za-z0-9.^=]{2,30}>?", s) and ("=" in s or re.search(r"\d", s) or bbg_bare_market(s)):
        out.append(("LSEG?", s))                       # a bare code in a list: tested as LSEG and as a bare ticker
    return out


def coverage(paths, bbg_list=DEFAULT_BBG, lseg_list=DEFAULT_LSEG):
    """-> (lines, exit code). Names only."""
    listed = read_bbg_list(bbg_list)
    pats = read_lseg_list(lseg_list)
    lines = ["=== seal_coverage === | %s" % VERSION,
             "LISTS | %s | %s" % (os.path.basename(bbg_list), os.path.basename(lseg_list))]
    bad_total = 0
    for p in paths:
        seen, n_codes, rec, notcov = {}, 0, 0, 0
        try:
            for text in cell_texts(p):
                for src, code in codes_in(text):
                    key = (src.rstrip("?"), code if src == "BBG" else norm_code(code))
                    if key in seen:
                        continue
                    n_codes += 1
                    if src == "BBG":
                        mk = bbg_market(code, listed) or unsure_market(bbg_canon(code).rsplit(" ", 1)[0])
                        cov = code in listed                 # exact string, as bbgdata flags it (1.1.0: any case)
                    else:
                        mk = lseg_market(code)
                        if mk is None and src == "LSEG?":
                            mk = bbg_bare_market(code)
                        mk = mk or unsure_market(code)
                        cov = bool(lseg_flag(pats, code))
                    seen[key] = (mk, cov)
        except Exception as e:  # noqa: BLE001
            lines.append("FILE | %s | UNREADABLE | %s" % (os.path.basename(p), type(e).__name__))
            return lines + ["VERDICT | NOT TO BE GIVEN OUT: a file could not be read"], 1
        lines.append("FILE | %s" % os.path.basename(p))
        for (src, code), (mk, cov) in sorted(seen.items(), key=lambda kv: (kv[1][0] is None, kv[0])):
            if mk is None:
                continue
            rec += 1
            notcov += not cov
            lines.append("CODE | %s | %s | %s | %s" % (src, code, mk, "covered" if cov else "NOT covered"))
        held_other = sum(1 for (mk, cov) in seen.values() if mk is None and cov)
        lines.append("COUNT | %s | codes %d | of the 45 markets or related %d | covered %d | NOT covered %d | "
                     "other codes held back %d" % (os.path.basename(p), n_codes, rec, rec - notcov, notcov, held_other))
        bad_total += notcov
    if bad_total:
        lines.append("VERDICT | NOT TO BE GIVEN OUT: %d code(s) of the 45 markets NOT covered by the registered lists "
                     "(a registered list change must cover them first)" % bad_total)
        return lines, 2
    lines.append("VERDICT | may be given out: every code of the 45 markets is covered by the registered lists")
    return lines, 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--bbg-list", default=DEFAULT_BBG)
    ap.add_argument("--lseg-list", default=DEFAULT_LSEG)
    a = ap.parse_args(argv)
    lines, code = coverage(a.files, a.bbg_list, a.lseg_list)
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    sys.exit(main())
