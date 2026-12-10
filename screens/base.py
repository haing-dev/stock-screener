"""Shared pieces of the live screens: sector names from SEC SIC codes, small statistics, and the plain-text
formats of the site (the engine writes each rule's cell and sentence, so the page code knows no recipe).

A screen module (screens/kan.py, ...) provides:
  KEY, VERSION, RECIPE, RECIPE_SHA, RULES              identity and the rule ids in table order
  N_ELIGIBLE, FIRST_FORMATION, LIVE_FROM              universe size; first list of the live record and the first scan
                                                      day that can be that quarter-end
  TOP_N, SCORE, ORDERS, UNIVERSE_NOTE, MISS_KEYS      page options (see kan.py)
  exclusion(sic) -> (outside the universe?, label)    measures(cd, asof) -> dict (None = missing; 'notes' list)
  screen(rows, ctx) -> medians                        sets house, ex, f {rule: bool}, pass, rank, q on every row
  fields(r) -> dict                                   the recipe's numbers for the payload (sorting, status counts)
  cells(r, ctx) -> [str]   sentences(r, ctx) -> [str] one short cell text and one sentence per rule, in RULES order
"""
from qs.industry import in_ranges

MINUS = "−"
SECTORS = [(100, 999, "Farming and forestry"), (1000, 1499, "Mining"), (1500, 1799, "Construction and homebuilding"),
           (2000, 2199, "Food, drink and tobacco"), (2200, 2399, "Textiles and apparel"), (2400, 2599, "Wood and furniture"),
           (2600, 2699, "Paper and packaging"), (2700, 2799, "Publishing"), (2800, 2829, "Chemicals"),
           (2830, 2836, "Pharma and biotech"), (2840, 2844, "Household and personal products"),
           (2850, 2899, "Chemicals"), (2900, 2999, "Oil refining"), (3000, 3099, "Rubber and plastics"),
           (3100, 3199, "Footwear and leather"), (3200, 3299, "Building materials"), (3300, 3399, "Metals"),
           (3400, 3499, "Metal products"), (3500, 3569, "Machinery"), (3570, 3579, "Computers and storage"),
           (3580, 3599, "Machinery"), (3600, 3659, "Electrical equipment"), (3660, 3669, "Communications equipment"),
           (3670, 3673, "Electronic components"), (3674, 3674, "Semiconductors"), (3675, 3699, "Electronic components"),
           (3700, 3799, "Vehicles and aerospace"), (3800, 3825, "Instruments"), (3826, 3826, "Lab instruments"),
           (3827, 3839, "Instruments"), (3840, 3851, "Medical devices"), (3852, 3999, "Consumer and other products"),
           (4000, 4799, "Transport"), (4800, 4899, "Telecom and media networks"), (4900, 4949, "Utilities"),
           (4950, 4959, "Waste services"), (4960, 4999, "Utilities"), (5000, 5199, "Wholesale"),
           (5200, 5999, "Retail and restaurants"), (6000, 6199, "Banks and lending"),
           (6200, 6299, "Brokers, exchanges and asset managers"), (6300, 6411, "Insurance"), (6500, 6599, "Real estate"),
           (6700, 6799, "Holding and investment"), (7000, 7099, "Hotels"), (7300, 7369, "Business services"),
           (7370, 7379, "Software and IT services"), (7380, 7399, "Business services"),
           (7400, 7999, "Leisure and services"), (8000, 8099, "Health services"), (8100, 8999, "Professional services")]


def sector_of(sic):
    r = in_ranges(sic, SECTORS)
    return r[2] if r else "Other"


def cagr(cur, base, years):
    if cur is None or base is None or base <= 0:
        return None
    ratio = cur / base
    if ratio <= 0:
        return -1.0
    return ratio ** (1.0 / years) - 1


def ttm(cd, c):
    try:
        p = cd.ttm(c)
    except Exception:  # noqa: BLE001 - a concept the company never tagged
        return None
    return None if p is None else p.val


def median(vals):
    v = sorted(x for x in vals if x is not None)
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0


def pct_rank(vals):
    """{index: share of non-missing values strictly below + half of ties} for a list with Nones"""
    have = sorted((v, i) for i, v in enumerate(vals) if v is not None)
    out, n, j = {}, len(have), 0
    while j < n:
        k = j
        while k < n and have[k][0] == have[j][0]:
            k += 1
        p = (j + (k - j - 1) / 2.0) / max(n - 1, 1)
        for q in range(j, k):
            out[have[q][1]] = p
        j = k
    return out


# ---- text formats of the site (a true minus sign; "n/a" for a missing figure)
def pc(v, d=1):
    return "n/a" if v is None else "%s%.*f%%" % (MINUS if v < 0 else "", d, abs(v * 100))


def spc(v, d=1):
    return "n/a" if v is None else "%s%.*f%%" % (MINUS if v < 0 else "+", d, abs(v * 100))


def pts(v, d=1):
    return "n/a" if v is None else "%s%.*f pts" % (MINUS if v < 0 else "+", d, abs(v * 100))


def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


class NoData:
    """stands in for a company whose accounts could not be read"""
    share_ratios, label_end, currency = {}, {}, None

    def latest_fy(self):
        return None
