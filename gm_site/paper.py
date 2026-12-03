"""Site v2: the white paper's data (gm/CHANGES.md "Site v2: white paper, macro context, positions export").

Reads gm/site_data/macro.csv (public context series), positions.csv (the book's risk exposures; interim = sealed
free-data run for design months, final = PC job gm_site_export_v2) and episodes.json (the fixed episode list and its
text), fills the text tokens from the data, checks every position claim, and returns the payload parts.
Nothing here computes a new statistic of the book beyond compounded returns over the registered episode windows.
"""
import csv
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MACRO = os.path.join(REPO, "gm", "site_data", "macro.csv")
POSITIONS = os.path.join(REPO, "gm", "site_data", "positions.csv")
EPISODES = os.path.join(REPO, "gm", "site_data", "episodes.json")

CLASSES = ("eq", "bd", "fx", "cm")
PARTS = ("trend", "carry", "value", "econ")
MACRO_COLS = ("spx", "us10y", "fedfunds", "cpi_yoy", "oil", "gold", "usd", "unrate", "recession", "r3m_us", "r3m_au",
              "r3m_jp")
PCT_LEVEL = ("us10y", "fedfunds", "cpi_yoy", "unrate", "r3m_us", "r3m_au", "r3m_jp")
MINUS = "−"

MARKETS = {          # names as they read in the middle of a sentence ("long gold, short the S&P 500")
    "eq_us_spx": "the S&P 500", "eq_us_ndx": "the Nasdaq 100", "eq_us_r2k": "US small companies",
    "eq_eu_stoxx50": "euro-area stocks", "eq_de_dax": "German stocks", "eq_gb_ftse": "UK stocks",
    "eq_fr_cac": "French stocks", "eq_jp_nikkei": "Japanese stocks", "eq_ca_tsx": "Canadian stocks",
    "eq_au_asx": "Australian stocks", "eq_hk_hsi": "Hong Kong stocks", "eq_cn": "Chinese stocks",
    "eq_kr_kospi": "Korean stocks", "eq_tw": "Taiwanese stocks", "eq_in": "Indian stocks",
    "eq_br_ibov": "Brazilian stocks", "eq_mx_ipc": "Mexican stocks", "eq_za": "South African stocks",
    "bd_us_2y": "US 2-year notes", "bd_us_5y": "US 5-year notes", "bd_us_10y": "US 10-year bonds",
    "bd_us_30y": "US 30-year bonds", "bd_de_10y": "German 10-year bonds", "bd_gb_10y": "UK 10-year bonds",
    "bd_jp_10y": "Japanese 10-year bonds", "bd_ca_10y": "Canadian 10-year bonds",
    "bd_au_10y": "Australian 10-year bonds", "st_de_2y": "German 2-year notes", "st_gb_5y": "UK 5-year notes",
    "st_ca_2y": "Canadian 2-year notes", "st_au_2y": "Australian 2-year notes", "st_jp_2y": "Japanese 2-year notes",
    "fx_eur": "the euro", "fx_jpy": "the Japanese yen", "fx_gbp": "the British pound", "fx_chf": "the Swiss franc",
    "fx_aud": "the Australian dollar", "fx_nzd": "the New Zealand dollar", "fx_cad": "the Canadian dollar",
    "fx_sek": "the Swedish krona", "fx_nok": "the Norwegian krone", "fx_mxn": "the Mexican peso",
    "fx_brl": "the Brazilian real", "fx_krw": "the Korean won", "fx_zar": "the South African rand",
    "cm_wti": "crude oil (WTI)", "cm_brent": "crude oil (Brent)", "cm_natgas": "natural gas",
    "cm_heatoil": "heating oil", "cm_gasoline": "gasoline", "cm_gold": "gold", "cm_silver": "silver",
    "cm_copper": "copper", "cm_platinum": "platinum", "cm_corn": "corn", "cm_wheat": "wheat",
    "cm_soybeans": "soybeans", "cm_sugar": "sugar", "cm_coffee": "coffee", "cm_cotton": "cotton",
    "cm_cattle": "cattle", "cm_aqr_ew": "a basket of commodities",
    "cm_zinc": "zinc", "cm_soyoil": "soybean oil", "cm_soymeal": "soybean meal", "cm_nickel": "nickel",
    "cm_lead": "lead", "cm_kcwheat": "Kansas wheat", "cm_hogs": "hogs", "cm_gasoil": "gas oil",
    "cm_feeder": "feeder cattle", "cm_cocoa": "cocoa", "cm_alu": "aluminium", "st_us_3m": "US 3-month rates",
}
FALLBACK = {"eq": "a stock index", "bd": "a bond market", "st": "a short-term bond market", "fx": "a currency",
            "cm": "a commodity"}


def market_name(key):
    return MARKETS.get(key) or FALLBACK.get(key.split("_")[0], "another market")


class PaperError(ValueError):
    pass


# ---------------------------------------------------------------------------------------------------------------- data
def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def prev_month(m, n=1):
    y, mo = int(m[:4]), int(m[5:7])
    k = y * 12 + (mo - 1) - n
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def load_macro(path=MACRO):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = {"months": [r["month"] for r in rows]}
    for c in MACRO_COLS:
        out[c] = [_f(r.get(c)) for r in rows]
    return out


def load_positions(path=POSITIONS):
    """-> {source, months, period, x: {col: [...]}, top: [[[key, value], ...], ...], contrib: {col: [...]} or None}.
    A month's row is the position SET at that month-end; it is held (earns) during the following month."""
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as f:
        first = f.readline()
        interim = first.startswith("#")
        if not interim:
            f.seek(0)
        rows = list(csv.DictReader(f))
    cols = ["%s_%s" % (c, p) for p in PARTS for c in CLASSES] + ["%s_net" % c for c in CLASSES]
    ccols = ["c_%s" % c for c in CLASSES] + ["p_%s" % p for p in PARTS] + ["caps", "costs"]
    top = []
    for r in rows:
        t = []
        for i in range(1, 7):
            v = r.get("top%d" % i) or ""
            if ":" in v:
                k, x = v.rsplit(":", 1)
                t.append([k, _f(x)])
        top.append(t)
    contrib = {c: [_f(r.get(c)) for r in rows] for c in ccols}
    has_contrib = any(v is not None for v in contrib["p_trend"])
    return {"source": "interim" if interim else "pc", "months": [r["month"] for r in rows],
            "period": [r["period"] for r in rows], "x": {c: [_f(r.get(c)) for r in rows] for c in cols}, "top": top,
            "contrib": contrib if has_contrib else None}


# ------------------------------------------------------------------------------------------------------------- numbers
def comp(vals):
    lvl, n = 1.0, 0
    for v in vals:
        if v is not None:
            lvl *= 1 + v
            n += 1
    return (lvl - 1) if n else None


def window(series, col, a, b):
    ms = series["months"]
    if a not in ms or b not in ms:
        raise PaperError("window %s..%s outside the series" % (a, b))
    return series[col][ms.index(a):ms.index(b) + 1]


def _pct(x, d=1):
    return ("%.*f%%" % (d, abs(x) * 100))


def _level(col, v):
    if v is None:
        raise PaperError("no value for %s" % col)
    if col in PCT_LEVEL:
        return "%.1f%%" % v
    if col in ("oil",):
        return "$%.0f" % v
    if col in ("gold",):
        return "$%s" % format(int(round(v)), ",")
    if col == "spx":
        return format(int(round(v)), ",")
    return "%.1f" % v


class Resolver:
    """Fills the tokens of episodes.json. Sign-carrying tokens assert the sign their verb claims."""

    def __init__(self, series, macro, strict=True):
        self.s, self.m, self.strict = series, macro, strict

    def mval(self, col, month):
        ms = self.m["months"]
        if col not in self.m or month not in ms:
            raise PaperError("macro %s at %s not available" % (col, month))
        v = self.m[col][ms.index(month)]
        if v is None:
            raise PaperError("macro %s at %s is empty" % (col, month))
        return v

    def mwin(self, col, a, b):
        ms = self.m["months"]
        v = [x for x in self.m[col][ms.index(a):ms.index(b) + 1] if x is not None]
        if not v:
            raise PaperError("macro %s empty in %s..%s" % (col, a, b))
        return v

    def token(self, tok, ep=None):
        p = tok.split(".")
        k = p[0]
        a = prev_month(ep["start"]) if ep else None
        b = ep["end"] if ep else None

        def signed(x, want, what):
            if x is None or (want > 0) != (x > 0):
                if not self.strict:                      # mock series in the tests: no claim to protect
                    return "n/a" if x is None else _pct(x)
                raise PaperError("token {%s}: the text claims a %s but the figure is %r" % (tok, what, x))
            return _pct(x)

        if k in ("gain", "loss") and len(p) == 2:
            return signed(comp(window(self.s, p[1], ep["start"], ep["end"])), 1 if k == "gain" else -1, k)
        if k in ("gainret", "lossret") and len(p) == 4:
            return signed(comp(window(self.s, p[1], p[2], p[3])), 1 if k == "gainret" else -1, k)
        if k in ("start", "end", "max", "min") and len(p) == 2:
            col = p[1]
            v = {"start": lambda: self.mval(col, a), "end": lambda: self.mval(col, b),
                 "max": lambda: max(self.mwin(col, a, b)), "min": lambda: min(self.mwin(col, a, b))}[k]()
            return _level(col, v)
        if k in ("up", "down") and len(p) == 2:
            return signed(self.mval(p[1], b) / self.mval(p[1], a) - 1, 1 if k == "up" else -1, k)
        if k == "dd" and len(p) == 2:
            pk, worst = None, 0.0
            for x in self.mwin(p[1], a, b):
                pk = x if pk is None else max(pk, x)
                worst = min(worst, x / pk - 1)
            if worst >= 0 and self.strict:
                raise PaperError("token {%s}: no fall in the window" % tok)
            return "%.0f%%" % (abs(worst) * 100)
        if k == "at" and len(p) == 3:
            return _level(p[1], self.mval(p[1], p[2]))
        if k in ("rise", "fall") and len(p) == 4:
            x = self.mval(p[1], p[2]) / self.mval(p[1], prev_month(p[2], int(p[3]))) - 1
            return signed(x, 1 if k == "rise" else -1, k)
        raise PaperError("unknown token {%s}" % tok)

    def fill(self, text, ep=None):
        return re.sub(r"\{([^{}]+)\}", lambda mo: self.token(mo.group(1), ep), text)


# ------------------------------------------------------------------------------------------------------------ episodes
def held_rows(pos, a, b):
    """Row indexes of the positions held during months a..b (set at the month-end before each), or None if any is
    missing."""
    if pos is None:
        return None
    ms = pos["months"]
    need, m = [], a
    while True:
        need.append(prev_month(m))
        if m == b:
            break
        y, mo = int(m[:4]), int(m[5:7])
        m = "%04d-%02d" % (y + mo // 12, mo % 12 + 1)
    if any(x not in ms for x in need):
        return None
    idx = [ms.index(x) for x in need]
    if any(pos["x"]["eq_net"][i] is None for i in idx):
        return None
    return idx


def check_claims(ep, pos):
    """-> list of failures (text). A claim on months without positions is a failure: no text without data.
    A claim = {"cls", "sign", "from", "to", "share"} and optionally "part" (trend / carry / value / econ): in at least
    `share` of the months from..to, the exposure held (set at the month-end before) has that sign."""
    bad = []
    for c in ep.get("claims", []):
        idx = held_rows(pos, c["from"], c["to"])
        if idx is None:
            bad.append("%s: no positions for %s..%s" % (ep["id"], c["from"], c["to"]))
            continue
        col = "%s_%s" % (c["cls"], c.get("part", "net"))       # the class's net exposure, or one rule's part of it
        v = [pos["x"][col][i] for i in idx]
        share = sum(1 for x in v if x is not None and (x > 0) == (c["sign"] > 0) and x != 0) / len(v)
        if share + 1e-12 < c["share"]:
            bad.append("%s: %s %s in %s..%s holds in %.0f%% of months (claimed >= %.0f%%)" % (
                ep["id"], col, "long" if c["sign"] > 0 else "short", c["from"], c["to"], share * 100,
                c["share"] * 100))
    return bad


def stance(pos, idx):
    """Per class: the share of held months long and short and the average exposure."""
    out = {}
    for c in CLASSES:
        v = [pos["x"]["%s_net" % c][i] for i in idx]
        out[c] = {"long": sum(1 for x in v if x > 0) / len(v), "short": sum(1 for x in v if x < 0) / len(v),
                  "mean": sum(v) / len(v)}
    return out


SUM_TOL = 2e-4      # 6-decimal monthly fields added over an episode against the series' 8-decimal monthly net


def episode_sources(pos, series, a, b):
    """Monthly in-book contributions added up over the months a..b (PC export only): by rule, by type of market,
    position limits (caps) and costs, in return units; None when a month has no contribution on file. The check value
    is |sum of parts + caps - costs - sum of the book's monthly net returns|."""
    if pos is None or pos.get("contrib") is None:
        return None
    ms = pos["months"]
    if a not in ms or b not in ms:
        return None
    i0, i1 = ms.index(a), ms.index(b)
    C = pos["contrib"]
    cols = ["p_%s" % p for p in PARTS] + ["c_%s" % c for c in CLASSES] + ["caps", "costs"]
    if any(C[k][i] is None for k in cols for i in range(i0, i1 + 1)):
        return None
    tot = {k: sum(C[k][i0:i1 + 1]) for k in cols}
    net = sum(v for v in window(series, "book", a, b) if v is not None)
    return {"by_part": {p: tot["p_%s" % p] for p in PARTS}, "by_class": {c: tot["c_%s" % c] for c in CLASSES},
            "caps": tot["caps"], "costs": tot["costs"], "net_sum": net,
            "check": abs(sum(tot["p_%s" % p] for p in PARTS) + tot["caps"] - tot["costs"] - net)}


def build(series, macro_path=MACRO, positions_path=POSITIONS, episodes_path=EPISODES, strict=True):
    """-> (macro, positions, paper) for the payload. Raises PaperError on an unfilled token or a failed claim.
    strict=False (tests on an invented series only): sign-carrying tokens are filled without their check and failed
    position claims are returned in paper["claim_failures"] instead of raised."""
    macro = load_macro(macro_path)
    pos = load_positions(positions_path)
    with open(episodes_path, encoding="utf-8") as f:
        spec = json.load(f)
    R = Resolver(series, macro, strict)
    eps, bad = [], []
    for e in spec["episodes"]:
        idx = held_rows(pos, e["start"], e["end"])
        bad += check_claims(e, pos)
        if e.get("held") and idx is None:
            bad.append("%s: 'held' text without positions for the whole episode" % e["id"])
        o = {"id": e["id"], "title": e["title"], "start": e["start"], "end": e["end"], "featured": bool(e["featured"]),
             "one": e["one"], "indicators": e["indicators"],
             "book": comp(window(series, "book", e["start"], e["end"])),
             "spx": comp(window(series, "spx", e["start"], e["end"])),
             "stance": stance(pos, idx) if idx is not None else None,
             "sources": episode_sources(pos, series, e["start"], e["end"])}
        for c in e.get("source_claims", []):          # text about where the result came from (PC export only)
            src = o["sources"]
            if src is None:
                bad.append("%s: a claim about the sources of the result without contributions on file" % e["id"])
                continue
            grp = src["by_class" if c["by"] == "class" else "by_part"]
            v = grp[c["key"]]
            if (v > 0) != (c["sign"] > 0) or v == 0:
                bad.append("%s: %s %s contributed %+.4f (claimed sign %+d)" % (e["id"], c["by"], c["key"], v, c["sign"]))
            if c.get("largest") and max(grp, key=lambda k: grp[k] * c["sign"]) != c["key"]:
                bad.append("%s: %s %s is not the largest %s" % (e["id"], c["by"], c["key"],
                                                              "gain" if c["sign"] > 0 else "loss"))
        if o["sources"] and o["sources"]["check"] > SUM_TOL * max(1, len(window(series, "book", e["start"], e["end"]))):
            bad.append("%s: the contributions on file do not add up to the book's monthly returns (off by %.6f)" % (
                e["id"], o["sources"]["check"]))
        for k in ("happening", "saw", "held", "result"):
            o[k] = R.fill(e[k], e) if e.get(k) else None
        eps.append(o)
    if bad and strict:
        raise PaperError("episodes.json does not match the data:\n  " + "\n  ".join(bad))
    paper = {"claim_failures": bad, "episodes": eps, "examples": {k: R.fill(v) for k, v in spec["examples"].items()}, "markets": {k: market_name(k) for t in (pos["top"] if pos else []) for k, _ in t},
             "positions_source": pos["source"] if pos else None}
    return macro, pos, paper
