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

Version 1.2.0 (check MUST 1, docs/research/b3/CHECK_SEAL_FOLLOWUP.md; build note BUILD_SEAL_FOLLOWUP.md "Round 2"):
FAIL CLOSED WITHOUT A LIST OF FORMS. Every code is printed by NAME (a code without a letter as "[number]") in one class:
CODE (one of the 45 or related: covered / NOT covered), CODE "unsure" (NOT covered), HELD (not recognised but held back
by a list) or OUTSIDE <rule>. A file "may be given out" only when no code is NOT covered. A code is OUTSIDE only by
one of these stated rules (in this order):
  O10 the exact name is in tools/bbgq/seal_coverage_outside.csv, reviewed one by one with its reason (file pinned by
      sha256 below; a different file = refusal, exit 1);
  never outside: roots OD (Brazil DI futures), PREDI, KRBO, and '<prefix of the 19>FR|BS|DI' (FRAs, basis, DI);
  O1 a futures code whose root is on the reviewed outside-root lists O1_BBG (root with yellow key) / O1_LSEG;
  O2 an FX code of currencies outside the 15 set-aside ones (book EM currencies included), with no rate word;
  O3 a developed rate or yield (developed swap / OIS prefix, developed-currency LSEG code without a currency token of
     the 45, <developed ISO2>nnY..=RR, BM<non-19>nnY, EC<developed code><tenor>);
  then, ONLY for a code holding no token of the 45 (country prefix of the 19 at the start, ISO2 / Datastream /
  Bloomberg forms; currency code of the 15 + 19 anywhere; commodity-index / LME code of the 11):
  O4 field or formula fragment; O5 number, US ISIN, equity RIC; O6 hard-currency credit / credit index; O9 any other
     code with no token of the 45.
Anything else is "unsure" (NOT covered).

Version 1.3.0 (recheck RM1 / RS1 / RS2, docs/research/b3/CHECK_SEAL_FOLLOWUP.md "RECHECK 2026-12-28"; build note
"Round 3"): a STRICT ALLOW-LIST. O9 ("no token of the 45") no longer clears a code, and a numeric code (O5 number)
no longer either: both print "unsure", NOT covered. A code clears only by (a) a registered list row / pattern
(covered, HELD), (b) its exact name in the pinned reviewed file (O10), or (c) a rule that names no instrument (O4:
an LSEG field name or formula fragment), or one of the reviewed definite rules O1 (reviewed futures roots), O2 (FX of
currencies outside the 15), O3 (developed rates / yields), O5 US ISIN / US-exchange equity RIC, O6 hard-currency
credit.
"""
import argparse
import csv
import hashlib
import os
import re
import sys

VERSION = "seal_coverage-1.3.0"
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
    m = re.match(r"^C?M(AL|ZN|NI|PB)(\d*|C\d{1,2}|[%s]\d{1,2}(\^\d)?)$" % MONTHS, c)     # 1.2.0: + MALc1 ...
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


# ------------------------------------------------------------------------------------------- 1.2.0: fail closed
# Every code a request file names is printed by NAME and lands in exactly one class:
#   CODE ... covered / NOT covered   recognised as one of the 45 markets or a related instrument (rules above)
#   CODE ... unsure ... NOT covered  not recognised as outside by any rule below, or holding a token of the 45
#   HELD                             not recognised, but held back by a registered list pattern / row anyway
#   OUTSIDE ... <rule>               recognised as clearly outside the 45 markets and their related instruments
# "may be given out" only when no code is NOT covered (check MUST 1, docs/research/b3/CHECK_SEAL_FOLLOWUP.md).
# TOKENS OF THE 45 (any one makes a code suspect unless a definite outside rule O1-O3 or the reviewed list O10 says
# otherwise): a country prefix of the 19 bond markets at the start of the name (ISO2, Datastream and Bloomberg forms),
# a currency code of the 15 set-aside currencies or of the 19 bond markets anywhere, a commodity-index or LME code of
# the 11 commodities anywhere; and, always suspect: roots OD / PREDI / KRBO, '<prefix of the 19>FR|BS|DI'.
PFX19 = ("KR", "KO", "KW", "CN", "CH", "CC", "IN", "IR", "ID", "IH", "TH", "TB", "MY", "MR", "TW", "TA", "NT", "PH",
         "PP", "BR", "BC", "MX", "MP", "CO", "CB", "CL", "PE", "PS", "ZA", "SA", "PL", "PO", "PZ", "HU", "HN", "HF", "CZ",
         "CK", "TR", "TK", "TY", "RU", "RS", "RR")
CCY_TOKENS = tuple(sorted(set(CCY15) | set(BOND_CCY)))
COM_TOKEN = re.compile(r"GS(CC|LH|FC|KW|IA|IZ|IK|IL|GO)|BCOM(LH|KW|SM|BO|AL|ZS|NI)|LM(AH|ZS|NI|PB)|"
                       r"^C?M(AL|ZN|NI|PB)|^L(AH|ZZ|NI|ED)(CASH|3MTH)|COCOA|ALUMIN|NICKEL|GASOIL|SOYMEAL|LEANHOG")
SUSPECT_ROOT = re.compile(r"^(OD[%s]?\d|PREDI|KRBO)" % MONTHS)
SUSPECT_FORM = re.compile(r"^(%s)(FR|BS|DI)" % "|".join(PFX19))
# O1: futures roots outside the 45 markets (each reviewed by the builder 2026-12-28: developed rate, bond, equity-index
# and volatility futures, the book's and other non-set-aside commodities). Bloomberg roots carry their yellow key
# ('QC|Index' = OMXS30; 'QC|Comdty' = London cocoa is on the list); a Bloomberg root of the 11 or of Korea is not here.
O1_BBG = set("""AI|Index AS|Comdty B|Index BA|Comdty BCI|Index BEL|Index BTOP|Index BTS|Comdty C|Comdty CA|Comdty
CDOR|Index CESI|Index CL|Comdty CO|Comdty CT|Comdty D|Index DA|Comdty ED|Comdty EG|Index EO|Index ER|Comdty ES|Index
F|Index FB|Comdty FBO|Comdty FEDL|Index FT|Index FVS|Index G|Comdty GC|Comdty GDBR|Index GFR|Index GJGB|Index
GUK|Index H|Index HC|Index HE|Index HI|Index HO|Comdty I|Index IB|Index IR|Comdty IS|Index IVUK|Index J|Index
JB|Comdty JBA|Comdty JO|Comdty K|Comdty KC|Comdty KO|Comdty KSE1|Index L|Comdty LB|Comdty LC|Comdty LT|Comdty
M|Index MES|Index MFS|Index MO|Comdty N|Index O|Comdty OAT|Comdty OE|Comdty PA|Comdty PL|Comdty PSI|Index PT|Index
Q|Index QC|Index QW|Comdty R|Comdty RR|Comdty RS|Comdty RTY|Index S|Comdty SB|Comdty SCO|Comdty SFI|Index SFR|Comdty
SI|Comdty SPXR|Index ST|Index T|Comdty TOP|Index TP|Index TW|Index TY|Comdty TZT|Comdty U|Comdty UB|Comdty US|Comdty
USSP|Index UXA|Comdty UXY|Comdty V|Index W|Comdty WI|Index X|Comdty XB|Comdty XP|Index XU1|Index XW|Comdty
Y|Comdty YE|Comdty Z|Index""".split())
O1_LSEG = set("""ATW BAX BL2 C CFI2Z CGB CGF CGZ CL COM CONF CT DA DCS ED EDC ES FBON FBTP FBTS FCON FCPO FDX FEI FES
FF FFI FGBL FGBM FGBS FGBX FLG FOAT FRTC FSS FV GC HG HO HSI HU JEY JGB JGBM JNI JRU KC LB LBR LC LCO LRC LSU MCU
NCFM NG NGLNM NQ O OJ PA PL RB RR RS RTY S SB SI SO SON3 SRA STXE SXF SZZF TFMBM TN TU TY UB US UX VX W YAP YBA YM
YTC YTT""".split())
FUT_BBG = re.compile(r"^([A-Z][A-Z0-9]{0,4}?) ?(\d{1,2}|[%s]\d{1,2}) (Comdty|Index)$" % MONTHS)
FUT_LSEG = re.compile(r"^([A-Z][A-Z0-9]{0,5}?)(C\d{1,2}|[%s]\d{1,2}(\^\d)?)$" % MONTHS)
# O2: currencies outside the 15 set-aside ones (developed, the book's EM currencies, legacy European, metals)
FX_OUT = ("USD", "EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD", "SEK", "NOK", "DKK", "SGD", "HKD", "ILS", "KRW", "BRL",
          "MXN", "ZAR", "DEM", "FRF", "ITL", "ESP", "NLG", "BEF", "XAU", "XAG", "XPT", "XPD")
FX_BBG = re.compile(r"^((%s){1,2})(V\d{1,2}[MWY]|25[RB]\d{1,2}[MWY]|\d{1,2}[MWY])? Curncy$" % "|".join(FX_OUT))
FX_LSEG = re.compile(r"^((%s){1,2})(\d{1,2}[MWY](O|NDF|MO|V)?|O|SW|ON|TN|SN)?=[A-Z]*$" % "|".join(FX_OUT))
# O3: developed rates and yields
DEV2 = ("US", "GB", "UK", "JP", "DE", "FR", "IT", "ES", "NL", "BE", "AT", "IE", "PT", "GR", "FI", "DK", "SE", "NO", "CH",
        "CA", "AU", "NZ", "EU", "HK", "SG", "IL")
DEV_CCY = ("USD", "EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD", "SEK", "NOK", "DKK", "SGD", "HKD", "ILS")
RIC_YIELD_DEV = re.compile(r"^(%s)\d+Y[A-Z]*=RR$" % "|".join(DEV2))
LSEG_DEV_CCY = re.compile(r"^(%s)[A-Z0-9]*=[A-Z]*$" % "|".join(DEV_CCY))
DEV_INFL = re.compile(r"^(US|EU|GB|UK|FR|JP)CPIZ\d+Y=$")
UNSURE_TOKEN = "unsure: not on a list, not in the reviewed file, no allow rule"
OUTSIDE_FILE = os.path.join(HERE, "seal_coverage_outside.csv")
# O10 = names reviewed one by one by the builder (2026-12-28), each with its reason; the file is pinned here, so a
# change to it is a new version of this script
OUTSIDE_FILE_SHA = "410cde05dbc178f7166a7bb1da7f68c34d9051047609a1305b4325bf55e0a1d4"


def name_of(src, code):
    """The name part used for tokens: Bloomberg without yellow key / source, LSEG normalised; leading '.', '@:', '<'
    dropped."""
    if src == "BBG":
        n = bbg_canon(code).rsplit(" ", 1)[0]
        n = re.sub(r"\s+(BGN|CMPN|CMPL|CMPT|ICPL|TRPU|BLC|BVLI)$", "", n)
    else:
        n = norm_code(code)
    return re.sub(r"^(\.|@:)", "", n)


def has_token(src, code):
    n = name_of(src, code)
    if SUSPECT_ROOT.match(n) or SUSPECT_FORM.match(n):
        return "suspect root or form"
    if n.startswith(PFX19):
        return "country prefix of the 19"
    if any(t in n for t in CCY_TOKENS):
        return "currency code of the 45"
    if COM_TOKEN.search(n):
        return "commodity code of the 11"
    return None


def read_outside(path=OUTSIDE_FILE):
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[(r["source"].strip(), r["code"].strip())] = r["reason"].strip()
    return out


def outside_rule(src, code, reviewed):
    """-> rule id (str) when the code is clearly outside the 45 markets and their related instruments, else None.
    O10 (the reviewed list, exact names) first; then the always-suspect roots / forms (never outside); O1-O3 are
    definite even for a code with a token of the 45; O4-O9 apply only to a code with no token."""
    s = "LSEG" if src.startswith("LSEG") else "BBG"
    n = name_of(s, code)
    raw = bbg_canon(code) if s == "BBG" else norm_code(code)
    key = (s, raw if s == "LSEG" else code.strip())
    if key in reviewed:                    # an exact name reviewed one by one wins over every token
        return "O10 reviewed: " + reviewed[key]
    if SUSPECT_ROOT.match(n) or SUSPECT_FORM.match(n):
        return None
    if s == "BBG":
        m = FUT_BBG.match(raw)
        if m and "%s|%s" % (m.group(1), m.group(3)) in O1_BBG:
            return "O1 futures root outside the 45 (%s)" % m.group(1)
        if FX_BBG.match(raw):
            return "O2 currency outside the 15"
        m = re.match(r"^([A-Z]{2})(SW|SO)", n)
        if m and m.group(1) in SW_PREFIX_DEV:
            return "O3 developed swap / OIS"
    else:
        m = FUT_LSEG.match(raw)
        if m and m.group(1) in O1_LSEG:
            return "O1 futures root outside the 45 (%s)" % m.group(1)
        if FX_LSEG.match(raw):
            return "O2 currency outside the 15"
        if RIC_YIELD_DEV.match(raw) or DEV_INFL.match(raw) or \
                (LSEG_DEV_CCY.match(raw) and not any(t in raw for t in CCY_TOKENS)):
            return "O3 developed rate or yield"
        m = re.match(r"^BM([A-Z]{2})\d+Y$", raw)
        if m and m.group(1) not in DS_CC:
            return "O3 developed benchmark yield"
        m = re.match(r"^EC([A-Z]{3})(\d{1,2}[DWMY]|SN|ON|TN)$", raw)
        if m and m.group(1) in EC_DEV:
            return "O3 developed deposit rate"
    if has_token(s, code):
        return None
    if s == "LSEG" and re.match(r"^TR\.|.*[()\"]", raw):
        return "O4 a field or formula fragment, not an instrument"
    if s == "LSEG" and re.match(r"^\d{1,10}$", raw):
        return None                        # 1.3.0 (RS1): a numeric Datastream code can name any series -> unsure
    if s == "LSEG" and re.match(r"^US[0-9A-Z]{9}\d$", raw):
        return "O5 US ISIN (equity)"
    if s == "LSEG" and re.match(r"^[A-Z0-9]{1,6}\.(N|O|OQ|P|A|K|L)$", raw):
        return "O5 equity RIC"
    if s == "BBG" and re.search(r"\bCDS\b|\bCDSI\b|^CDX|^ITRX", n):
        return "O6 hard-currency credit / credit index"
    return None                            # 1.3.0 (RM1): no default clears a code; O9 ("no token") is unsure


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
    elif re.fullmatch(r"<?[A-Za-z0-9.^=]{2,30}>?", s) and re.search(r"[A-Za-z]", s) and \
            ("=" in s or re.search(r"\d", s) or bbg_bare_market(s)):         # 1.2.0: a bare code needs a letter
        out.append(("LSEG?", s))                       # a bare code in a list: tested as LSEG and as a bare ticker
    return out


def classify(src, code, listed, pats, reviewed):
    """-> (line kind, market or rule, covered). Line kind CODE (recognised, or unsure), HELD or OUTSIDE."""
    if src == "BBG":
        mk = bbg_market(code, listed) or unsure_market(bbg_canon(code).rsplit(" ", 1)[0])
        cov = code in listed                     # exact string, as bbgdata flags it (any case is recognised)
    else:
        mk = lseg_market(code)
        if mk is None and src == "LSEG?":
            mk = bbg_bare_market(code)
        mk = mk or unsure_market(code)
        cov = bool(lseg_flag(pats, code))
    if mk:
        return "CODE", mk, cov
    if cov:
        return "HELD", "held back by a registered list", True
    rule = outside_rule(src, code, reviewed)
    if rule:
        return "OUTSIDE", rule, False
    return "CODE", UNSURE_TOKEN, False


def coverage(paths, bbg_list=DEFAULT_BBG, lseg_list=DEFAULT_LSEG, outside_csv=OUTSIDE_FILE):
    """-> (lines, exit code). Names only: every code of every file is printed by name in one class (1.2.0)."""
    listed = read_bbg_list(bbg_list)
    pats = read_lseg_list(lseg_list)
    if OUTSIDE_FILE_SHA is not None and outside_csv == OUTSIDE_FILE:
        with open(outside_csv, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != OUTSIDE_FILE_SHA:
                return ["=== seal_coverage === | %s" % VERSION,
                        "VERDICT | NOT TO BE GIVEN OUT: %s is not the pinned reviewed list" %
                        os.path.basename(outside_csv)], 1
    reviewed = read_outside(outside_csv)
    lines = ["=== seal_coverage === | %s" % VERSION,
             "LISTS | %s | %s | reviewed outside names %d" % (os.path.basename(bbg_list), os.path.basename(lseg_list),
                                                              len(reviewed))]
    bad_total = 0
    for p in paths:
        seen = {}
        try:
            for text in cell_texts(p):
                for src, code in codes_in(text):
                    key = (src.rstrip("?"), code if src == "BBG" else norm_code(code))
                    if key in seen:
                        continue
                    seen[key] = classify(src, code, listed, pats, reviewed)
        except Exception as e:  # noqa: BLE001
            lines.append("FILE | %s | UNREADABLE | %s" % (os.path.basename(p), type(e).__name__))
            return lines + ["VERDICT | NOT TO BE GIVEN OUT: a file could not be read"], 1
        lines.append("FILE | %s" % os.path.basename(p))
        rec = notcov = unsure = held = out = 0
        order = {"CODE": 0, "HELD": 1, "OUTSIDE": 2}
        for (src, code), (kind, what, cov) in sorted(seen.items(), key=lambda kv: (order[kv[1][0]], kv[0])):
            if kind == "CODE":
                rec += what != UNSURE_TOKEN
                unsure += what == UNSURE_TOKEN
                notcov += not cov
                shown = code if re.search(r"[A-Za-z]", code) and not re.search(r"\d[.,]\d", code) else "[number]"
                lines.append("CODE | %s | %s | %s | %s" % (src, shown, what, "covered" if cov else "NOT covered"))
            elif kind == "HELD":
                held += 1
                lines.append("HELD | %s | %s | %s" % (src, code, what))
            else:
                out += 1
                shown = code if re.search(r"[A-Za-z]", code) and not re.search(r"\d[.,]\d", code) else "[number]"
                lines.append("OUTSIDE | %s | %s | %s" % (src, shown, what))
        lines.append("COUNT | %s | codes %d | of the 45 markets or related %d | covered %d | NOT covered %d | "
                     "unsure %d | other codes held back %d | outside %d" % (
                         os.path.basename(p), len(seen), rec, rec + unsure - notcov, notcov, unsure, held, out))
        bad_total += notcov
    if bad_total:
        lines.append("VERDICT | NOT TO BE GIVEN OUT: %d code(s) NOT covered (of the 45 markets or unsure; a registered "
                     "list change, a reviewed outside name or a corrected request file first)" % bad_total)
        return lines, 2
    lines.append("VERDICT | may be given out: every code is covered by the registered lists or outside the 45 markets "
                 "by a stated rule")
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
