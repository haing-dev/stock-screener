"""Screens from what an investor says AND does: criteria he states in his own words (documents read by agents that knew
nothing of his purchases) which his 13F purchases of 2010-2025 also show (registered purchase study on WRDS).
Registered in docs/research/equity/V04_REGISTRATION.md A20 before any reading; method and fixed rules:
docs/research/equity/verified/VERIFIED_CRITERIA_SPEC_v1.md (verdict rule section 6, screen rule section 7).

One Screen object per investor, built from screens/data/verified.json (criteria frozen by hash). Public data only: SEC
XBRL facts as filed (qs.extract.CompanyData on the point-in-time subset) and the triage panel's price, market value and
fall from the 12-month high. Nothing here reads WRDS or LSEG, and no figure of the purchase study is in this module.

The fixed screen rule:
  * stock set: the N_ELIGIBLE largest US companies of the panel with a known industry code (price $5+, $2m+ a day);
    the panel holds fewer than that (about 1,750 in December 2026, few banks, insurers and property companies), so in
    practice the set is every company of the panel above the two floors;
  * a company's place on a measure is its rank inside its broad sector (eleven sectors read from SIC codes), 0 to 1;
    a sector needs MIN_SECTOR companies with the figure, else the place is missing;
  * each criterion: the place must be on the stated side of the sector middle (above 0.50 for "high", below for
    "low"); a missing figure fails;
  * a sector rule only where the investor states a focus or an exclusion that his purchases confirm;
  * list: the companies that meet every rule, ordered by the match score = mean over the criteria of
    side x (place - 0.50); the paper portfolio is the first PORTFOLIO_N of the list, equal weight, each quarter-end.

Public forms of the measures (the WRDS study used Compustat and CRSP; differences are part of the page text):
  ey    operating income, last 12 months / (market value + net debt)         fcfy  (cash from operations - capital
  ep    net income, last 12 months / market value                                   spending), last 12 months / market value
  bp    shareholders' equity / market value                                  fcfm  the same free cash flow / sales
  roc   operating income / (current assets - cash - current liabilities + short-term debt + net plant)
  gr3   sales growth a year over three fiscal years                          dopm  operating margin now - three years ago
  g02   growth of earnings per share over five years (kan.measures g_eps)    s01   loss years in the last ten
  s02   spread of the operating margin over ten fiscal years                 c01   capital spending / sales (12 months)
  c04q  diluted share count now / three years ago (split-proof)              b01   net debt / EBITDA (12 months)
  p03   price / highest month-end close of the last 12 months - 1 (panel)    size  market value
  sg    sales of the last fiscal year / the fiscal year before - 1            opm   operating income / sales (12 months)
        (through base.cagr, as gr3: missing when the year before is zero or below; -100% when the last year is)
  roe   net income, last 12 months / shareholders' equity at the latest balance sheet (missing when equity <= 0)
  lev   net debt (as in ey) / total assets at the latest balance sheet (missing when assets are missing or <= 0)
  sp    sales, last 12 months / (market value + net debt) (missing when that sum <= 0)

Rule name and code version. RULE names the fixed screen rule and is part of every screen's hash, so the hash of a
screen says exactly which criteria, sector rule and constants decide its list. ENGINE names this code and is written
into every snapshot. Adding the form of a measure that a screen does not use changes ENGINE and leaves RULE and the
hashes of the other screens as they are (version 2 of the reading, 2026-12-23: sg and opm added, forms registered in
VERIFIED_CRITERIA_SPEC_v1.md section 10a before any verdict of that version was known; reading round 3, 2026-12-30,
A22: roe, lev and sp added, forms as registered in section 10a on 2026-12-23).
"""
import hashlib
import json
import os

from qs.industry import in_ranges, sic_int
from qs.metrics import _cash, total_debt

from . import base, kan
from .base import MINUS, pc, sector_of, spc

RULE = "ver-live-1.0.0"               # the fixed screen rule: part of every screen's hash
ENGINE = "ver-live-1.2.0"             # this code: 1.1.0 added sg and opm (2026-12-23); 1.2.0 adds roe, lev, sp (A22)
N_ELIGIBLE = 3000
MIN_SECTOR = 10
PORTFOLIO_N = 20
FIRST_FORMATION = "2026-12-31"
LIVE_FROM = "2026-12-24"
STALE_DAYS = kan.STALE_DAYS
SPEC_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "verified.json")
SKIPPED = []                          # specs of the file that could not be loaded in this run (shown in the status text)

# ---- eleven broad sectors from SEC SIC codes (first match wins; the study used GICS sectors)
BROAD = [
    (1200, 1399, "Energy"), (2900, 2999, "Energy"), (3533, 3533, "Energy"), (4600, 4619, "Energy"),
    (4922, 4923, "Energy"), (5171, 5172, "Energy"), (6792, 6792, "Energy"),
    (2833, 2836, "Health care"), (3826, 3826, "Health care"), (3840, 3851, "Health care"), (5047, 5047, "Health care"),
    (5120, 5122, "Health care"), (6324, 6324, "Health care"), (8000, 8099, "Health care"), (8731, 8731, "Health care"),
    (6500, 6599, "Real estate"), (6798, 6798, "Real estate"),
    (4900, 4949, "Utilities"), (4960, 4999, "Utilities"),
    (3559, 3559, "Information technology"), (3570, 3579, "Information technology"),
    (3660, 3679, "Information technology"), (3820, 3829, "Information technology"),
    (3861, 3861, "Information technology"), (5045, 5045, "Information technology"),
    (5065, 5065, "Information technology"), (6794, 6794, "Information technology"),
    (7370, 7379, "Information technology"),
    (2700, 2749, "Communication services"), (2770, 2799, "Communication services"),
    (4800, 4899, "Communication services"), (7310, 7319, "Communication services"),
    (7810, 7849, "Communication services"),
    (6000, 6499, "Financials"), (6700, 6799, "Financials"),
    (100, 299, "Consumer staples"), (700, 799, "Consumer staples"), (2000, 2199, "Consumer staples"),
    (2840, 2844, "Consumer staples"), (5140, 5159, "Consumer staples"), (5180, 5199, "Consumer staples"),
    (5400, 5499, "Consumer staples"), (5912, 5912, "Consumer staples"),
    (800, 899, "Materials"), (1000, 1099, "Materials"), (1400, 1499, "Materials"), (2400, 2499, "Materials"),
    (2600, 2699, "Materials"), (2800, 2899, "Materials"), (3000, 3010, "Materials"), (3012, 3099, "Materials"),
    (3200, 3399, "Materials"), (3410, 3412, "Materials"),
    (1520, 1531, "Consumer discretionary"), (2200, 2399, "Consumer discretionary"),
    (2500, 2599, "Consumer discretionary"), (3011, 3011, "Consumer discretionary"),
    (3100, 3199, "Consumer discretionary"), (3630, 3639, "Consumer discretionary"),
    (3650, 3659, "Consumer discretionary"), (3710, 3716, "Consumer discretionary"),
    (3751, 3751, "Consumer discretionary"), (3790, 3799, "Consumer discretionary"),
    (3900, 3999, "Consumer discretionary"), (5130, 5139, "Consumer discretionary"),
    (5200, 5999, "Consumer discretionary"), (7000, 7299, "Consumer discretionary"),
    (7500, 7599, "Consumer discretionary"), (7800, 7999, "Consumer discretionary"),
    (8200, 8299, "Consumer discretionary"),
    (1500, 1799, "Industrials"), (2750, 2769, "Industrials"), (3400, 3599, "Industrials"), (3600, 3699, "Industrials"),
    (3700, 3819, "Industrials"), (3830, 3899, "Industrials"), (4000, 4799, "Industrials"), (4950, 4959, "Industrials"),
    (5000, 5099, "Industrials"), (5100, 5119, "Industrials"), (5160, 5179, "Industrials"), (7300, 7399, "Industrials"),
    (7600, 7699, "Industrials"), (8100, 8199, "Industrials"), (8300, 8999, "Industrials")]

# ---- measures: code -> (short name for the table, unit, text of a high / low figure)
MEAS = {
    "ey": ("Earnings yield", "pc", "operating earnings against the whole value of the company"),
    "fcfy": ("Cash yield", "pc", "free cash flow against market value"),
    "ep": ("Profit yield", "pc", "net profit against market value"),
    "bp": ("Book to price", "x", "book value against market value"),
    "roc": ("Return on capital", "pc", "operating earnings against the capital at work"),
    "fcfm": ("Cash margin", "pc", "free cash flow against sales"),
    "gr3": ("Sales growth", "pc", "sales growth a year over three years"),
    "sg": ("Sales growth, 1y", "pc", "sales growth over the last fiscal year"),
    "opm": ("Operating margin", "pc", "operating earnings against sales"),
    "g02": ("EPS growth", "pc", "growth of earnings per share a year over five years"),
    "dopm": ("Margin change", "pts", "operating margin against three years ago"),
    "s01": ("Loss years", "n", "loss-making years in the last ten"),
    "s02": ("Margin swings", "pts0", "spread of the operating margin over ten years"),
    "c01": ("Capital spending", "pc", "capital spending against sales"),
    "c04q": ("Share count", "chg", "share count against three years ago"),
    "b01": ("Debt load", "x", "net debt against a year's cash earnings"),
    "p03": ("From the high", "pc", "price against its 12-month high"),
    "size": ("Size", "money", "market value"),
    "roe": ("Return on equity", "pc", "net profit against shareholders' equity"),
    "lev": ("Net debt", "pc", "net debt against total assets"),
    "sp": ("Sales to value", "x", "sales against the whole value of the company"),
}
ACCOUNT_KEYS = ("op_t", "ni_t", "fcf_t", "rev_t", "equity", "nd", "roc", "fcfm", "gr3", "g02", "dopm", "s01", "s02",
                "c01", "c04q", "b01", "sg", "opm", "assets", "roe", "lev")


def broad_sector(sic):
    r = in_ranges(sic, BROAD)
    return r[2] if r else None


def _money(v):
    if v is None:
        return "n/a"
    return "$%.2fT" % (v / 1e12) if v >= 1e12 else "$%.0fB" % (v / 1e9) if v >= 1e10 else "$%.1fB" % (v / 1e9) \
        if v >= 1e9 else "$%.0fM" % (v / 1e6)


def fmt(code, v):
    if v is None:
        return "n/a"
    unit = MEAS[code][1]
    if unit == "pc":
        return pc(v)
    if unit == "pts":
        return base.pts(v)
    if unit == "pts0":
        return "%.1f pts" % (100 * v)
    if unit == "x":
        return "%s%.2fx" % (MINUS if v < 0 else "", abs(v))
    if unit == "n":
        return "%d" % v
    if unit == "chg":
        return spc(v - 1.0)
    return _money(v)


# ------------------------------------------------------------------------------------------------- accounts
_last = {"cd": None, "asof": None, "m": None}     # holds the company object itself, so its identity cannot be reused


def _bs(cd, concept, at):
    p = cd.bs_at(concept, at)
    return p.val if p else None


def account_measures(cd, asof):
    """the accounts side of every measure, for one company as known on `asof` (None = missing). Shared by all the
    screens of this module: the last company's result is kept, so a company read for several screens is computed once."""
    if _last["cd"] is cd and _last["asof"] == asof:
        return dict(_last["m"], notes=list(_last["m"]["notes"]))
    k = kan.measures(cd, asof)                       # fiscal year, loss years, EPS growth, capital spending / sales
    m = {"fy": k["fy"], "fy_end": k["fy_end"], "stale": k["stale"], "notes": list(k["notes"])}
    m.update({x: None for x in ACCOUNT_KEYS})
    L = k["fy"]
    if L is None or k["stale"]:
        if k["stale"]:
            m["notes"].append("latest accounts are too old to use")
        _last.update(cd=cd, asof=asof, m=m)
        return dict(m, notes=list(m["notes"]))
    t = lambda c: base.ttm(cd, c)                    # noqa: E731
    rev_t, op_t, ni_t, ocf_t, da_t = t("revenue"), t("operating_income"), t("net_income"), t("ocf"), t("da")
    if op_t is None and t("pretax_income") is not None:      # no operating-income line: pre-tax income plus interest
        op_t = t("pretax_income") + abs(t("interest_expense") or 0)
        m["notes"].append("operating earnings from pre-tax income plus interest (no operating-income line)")
    cp, cs = t("capex_ppe"), t("capex_software")
    cx = (abs(cp or 0) + abs(cs or 0)) if (cp is not None or cs is not None) else None
    fcf = (ocf_t - cx) if (ocf_t is not None and cx is not None) else None
    m.update(op_t=op_t, ni_t=ni_t, fcf_t=fcf, rev_t=rev_t)
    if fcf is not None and rev_t and rev_t > 0:
        m["fcfm"] = fcf / rev_t
    m["s01"], m["g02"], m["c01"] = k["loss"], k["g_eps"], k["capex"]
    m["gr3"] = base.cagr(cd.get("revenue", L), cd.get("revenue", L - 3), 3)
    m["sg"] = base.cagr(cd.get("revenue", L), cd.get("revenue", L - 1), 1)
    if op_t is not None and rev_t and rev_t > 0:
        m["opm"] = op_t / rev_t
    o1, k1 = kan._opm(cd, L)
    o0, k0 = kan._opm(cd, L - 3)
    if o1 is not None and o0 is not None and k1 == k0:
        m["dopm"] = o1 - o0
    ten = [kan._opm(cd, y) for y in range(L - 9, L + 1)]
    if all(v[0] is not None for v in ten) and len({v[1] for v in ten}) == 1:
        mu = sum(v[0] for v in ten) / 10.0
        m["s02"] = (sum((v[0] - mu) ** 2 for v in ten) / 10.0) ** 0.5
    ratios = [(cd.share_ratios.get(y) or {}).get("ratio") for y in range(L - 2, L + 1)]
    if all(r and r > 0 for r in ratios):
        m["c04q"] = ratios[0] * ratios[1] * ratios[2]
    else:
        s1, s0 = cd.get("diluted_shares", L), cd.get("diluted_shares", L - 3)
        if s1 and s0 and s0 > 0 and 0.5 <= s1 / s0 <= 2.0:
            m["c04q"] = s1 / s0
            m["notes"].append("share count from reported figures (no split-proof chain)")
    at = cd.latest_bs_date()
    if at:
        g = lambda c, _y=None: _bs(cd, c, at)        # noqa: E731
        m["equity"] = g("equity")
        cash, debt = _cash(g), total_debt(cd, at=at)
        if cash is not None or debt is not None:
            m["nd"] = (debt or 0) - (cash or 0)
            if debt is None:
                m["notes"].append("no debt found in the filings: counted as none")
        ac, lc, ppe = g("assets_current"), g("liabilities_current"), g("ppe_net")
        if op_t is not None and ac is not None and lc is not None and ppe is not None:
            std = g("debt_current")
            if std is None:
                std = (g("lt_debt_current") or 0) + (g("st_borrowings") or 0)
            den = ac - (cash or 0) - lc + (std or 0) + ppe
            if den > 0:
                m["roc"] = op_t / den
        if m["nd"] is not None and op_t is not None and da_t is not None and (op_t + abs(da_t)) > 0:
            m["b01"] = m["nd"] / (op_t + abs(da_t))
        # VERIFIED_CRITERIA_SPEC_v1.md section 10a (registered 2026-12-23), as built in ver-live-1.2.0:
        # | roe | net income / average common equity | net income of the last 12 months / shareholders' equity at the
        #   latest balance sheet; missing when equity is not positive |
        # | lev | net debt / assets | net debt (as in `ey`) / total assets at the latest balance sheet |
        # Total assets: the concept "assets" of qs.extract, read as filed at the latest balance sheet like the others;
        # a missing figure fails the criterion (section 7), so lev is missing when total assets are missing or not
        # positive.
        m["assets"] = g("assets")
        if ni_t is not None and m["equity"] is not None and m["equity"] > 0:
            m["roe"] = ni_t / m["equity"]
        if m["nd"] is not None and m["assets"] is not None and m["assets"] > 0:
            m["lev"] = m["nd"] / m["assets"]
    _last.update(cd=cd, asof=asof, m=m)
    return dict(m, notes=list(m["notes"]))


def value_of(code, r):
    """a measure's value for one screened row: the accounts figure, or the figure against today's market value"""
    m, mc = r["m"], r.get("mc")
    if code == "size":
        return mc
    if code == "p03":
        return r.get("dd")
    if code in ("ep", "fcfy", "bp"):
        num = m.get({"ep": "ni_t", "fcfy": "fcf_t", "bp": "equity"}[code])
        return (num / mc) if (num is not None and mc) else None
    if code == "ey":
        if m.get("op_t") is None or m.get("nd") is None or not mc or mc + m["nd"] <= 0:
            return None
        return m["op_t"] / (mc + m["nd"])
    if code == "sp":
        # VERIFIED_CRITERIA_SPEC_v1.md section 10a (registered 2026-12-23):
        # | sp | sales / enterprise value | sales of the last 12 months / (market value + net debt); missing when that
        #   sum is not positive |  (net debt as in `ey`)
        if m.get("rev_t") is None or m.get("nd") is None or not mc or mc + m["nd"] <= 0:
            return None
        return m["rev_t"] / (mc + m["nd"])
    return m.get(code)


# ------------------------------------------------------------------------------------------------- one screen
class Screen:
    """the module interface of screens/base.py, for one investor's verified criteria"""
    N_ELIGIBLE, FIRST_FORMATION, LIVE_FROM, PORTFOLIO_N = N_ELIGIBLE, FIRST_FORMATION, LIVE_FROM, PORTFOLIO_N
    TOP_N = PORTFOLIO_N
    TOP_NOTE = "In the paper portfolio: the first 20 of the list"
    SCORE = {"h": "Match", "s": "to his criteria", "order": "match",
             "tip": "How far on his side of the sector middle the company sits, averaged over the criteria (50 = the middle)"}
    ORDERS = []
    UNIVERSE_NOTE = "with a known industry"

    def __init__(self, spec, need_sha=False):
        self.spec = spec
        self.KEY = spec["key"]
        self.VERSION = ENGINE
        self.RECIPE = "says_and_does_%s_v%d" % (spec["key"], spec.get("v", 1))
        self.RECIPE_SHA = spec_hash(spec)
        if (need_sha or spec.get("sha")) and spec.get("sha") != self.RECIPE_SHA:
            raise ValueError("screens/data/verified.json: the criteria of %s do not match their frozen hash" % self.KEY)
        self.crit = [(c, 1 if d == "+" else -1) for c, d in spec["criteria"]]
        for c, _d in self.crit:
            if c not in MEAS:
                raise ValueError("no public form for measure %s" % c)
        sec = spec.get("sector") or None
        self.sector = sec
        self.ranges = [tuple(x) for x in (sec or {}).get("ranges", [])]
        self.RULES = (["sector"] if sec else []) + [c for c, _d in self.crit]
        self.MISS_KEYS = tuple(c for c, _d in self.crit)

    # -- interface
    def exclusion(self, sic):
        if sic_int(sic) is None or broad_sector(sic) is None:
            return True, "Industry code unknown"
        return False, self.sector_fail(sic)

    def sector_fail(self, sic):
        """None when the company passes the sector rule (or there is none), else the reason shown"""
        if not self.sector:
            return None
        hit = in_ranges(sic, self.ranges)
        if self.sector["mode"] == "focus":
            return None if hit else "Outside %s" % self.sector["label"]
        return hit[2] if hit else None

    def measures(self, cd, asof):
        return account_measures(cd, asof)

    def screen(self, rows, ctx):
        """rows = the stock set; sets house, ex, sec, val, place, f, q, pass, rank on every row; returns the sector
        medians of the screen's measures over the whole set (for the status text)"""
        for r in rows:
            r["house"], r["ex"] = self.exclusion(r.get("sic"))
            r["bsec"] = broad_sector(r.get("sic"))
            r["val"] = {c: value_of(c, r) for c, _d in self.crit}
            r["place"] = {}
        groups = {}
        for r in rows:
            if not r["house"]:
                groups.setdefault(r["bsec"], []).append(r)
        for c, _d in self.crit:
            for g in groups.values():
                vals = [r["val"][c] for r in g]
                if sum(1 for v in vals if v is not None) < MIN_SECTOR:
                    continue
                for i, p in base.pct_rank(vals).items():
                    g[i]["place"][c] = p
        for r in rows:
            f = {}
            if self.sector:
                f["sector"] = r["ex"] is None and not r["house"]
            side = []
            for c, d in self.crit:
                p = r["place"].get(c)
                f[c] = bool(p is not None and d * (p - 0.5) > 0)
                side.append(None if p is None else d * (p - 0.5))
            r["f"] = f
            r["q"] = (0.5 + sum(side) / len(side)) if all(s is not None for s in side) else None
            r["fails"] = [k for k in self.RULES if not f[k]]
            r["pass"] = (not r["house"]) and not r["fails"]
            r["rank"] = None
        ps = sorted((r for r in rows if r["pass"]), key=lambda r: (-r["q"], str(r["cik"])))
        for i, r in enumerate(ps):
            r["rank"] = i + 1
        elig = [r for r in rows if not r["house"]]
        secs = sorted({r["bsec"] for r in elig})
        ctx["diag"] = {                      # counts only: the status text of a run
            "sectors": {s_: sum(1 for r in elig if r["bsec"] == s_) for s_ in secs},
            "pass_by_sector": {s_: sum(1 for r in ps if r["bsec"] == s_) for s_ in secs if any(r["bsec"] == s_ for r in ps)},
            "no_place": {c: sum(1 for r in elig if c not in r["place"]) for c, _d in self.crit},
            "sector_rule_pass": sum(1 for r in elig if r["f"].get("sector", True)),
            "no_debt_tag": sum(1 for r in elig if any(n.startswith("no debt found") for n in r["m"].get("notes") or [])),
            "portfolio": min(len(ps), self.PORTFOLIO_N)}
        return {c: base.median([r["val"][c] for r in elig]) for c, _d in self.crit}

    def fields(self, r):
        return dict(r["val"])

    def cells(self, r, ctx):
        out = []
        if self.sector:
            out.append(sector_of(r.get("sic")) if r["f"]["sector"] else (r.get("ex") or "Outside"))
        for c, _d in self.crit:
            v, p = r["val"][c], r["place"].get(c)
            out.append("n/a" if v is None else fmt(c, v) if p is None else "%s (%d)" % (fmt(c, v), round(100 * p)))
        return out

    def sentences(self, r, ctx):
        out, sec = [], (r.get("bsec") or "its sector").lower()
        if self.sector:
            want = ("He invests in %s." if self.sector["mode"] == "focus" else "He stays out of %s.") % self.sector["label"]
            out.append("%s: %s. %s" % (sector_of(r.get("sic")), "inside" if r["f"]["sector"] else "outside the screen", want))
        for c, d in self.crit:
            v, p = r["val"][c], r["place"].get(c)
            what = MEAS[c][2]
            if v is None:
                out.append("%s cannot be measured from its filings." % what.capitalize())
            elif p is None:
                out.append("%s: %s; too few %s companies report it to rank." % (what.capitalize(), fmt(c, v), sec))
            else:
                out.append("%s: %s, higher than %d%% of %s companies. He looks for a %s figure." % (
                    what.capitalize(), fmt(c, v), round(100 * p), sec, "high" if d > 0 else "low"))
        return out


def spec_hash(spec):
    """sha256 of the part of a spec that decides the list: key, version, criteria, sector rule, the rule constants,
    the rule name (RULE) and the sector map. The measure formulas are code: tests/screens_smoke.py pins the hash of
    this file and of the frozen modules it uses, so a change there cannot pass unnoticed."""
    sec = spec.get("sector") or None
    core = {"key": spec["key"], "v": spec.get("v", 1), "criteria": [list(x) for x in spec["criteria"]],
            "sector": sec and {"mode": sec["mode"], "ranges": [[int(r[0]), int(r[1])] for r in sec["ranges"]]},
            "rule": "sector-middle-1", "n": N_ELIGIBLE, "top": PORTFOLIO_N, "min_sector": MIN_SECTOR,
            "engine": RULE, "sectors": hashlib.sha256(json.dumps(BROAD).encode()).hexdigest()[:16]}
    return hashlib.sha256(json.dumps(core, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load(path=None):
    """[Screen] for every live spec of screens/data/verified.json, in file order"""
    with open(path or SPEC_FILE, encoding="utf-8") as f:
        d = json.load(f)
    every = bool(os.environ.get("SCREENS_VER_ALL"))             # rehearsal runs (screens_dry.yml): no site, no record
    out = []
    del SKIPPED[:]
    for s in d.get("screens", []):
        if not (every or s.get("live", True)):
            continue
        try:
            out.append(Screen(s, need_sha=True))
        except (ValueError, KeyError) as e:                    # one bad spec must not stop the other screens
            SKIPPED.append("%s: %s" % (s.get("key"), e))
            print("SCREEN SKIPPED - %s" % SKIPPED[-1], flush=True)
    return out

