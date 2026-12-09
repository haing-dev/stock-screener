"""Steady compounders at a fair price: the DECISIVE form of the frozen recipe kantesaria_v2
(docs/research/equity/pilot/recipe/RECIPE_v2.md, sha256 e6c4256d..., frozen 2026-12-08; CORRECTIONS_2026-12-08.md M1),
computed from public data only: SEC XBRL facts as filed (qs.extract.CompanyData on the point-in-time subset) and the
triage panel's price and market value. Nothing here reads WRDS or LSEG.

Rules (a missing measure fails its rule):
  B1  10 or more consecutive fiscal years with revenue and net income
  B2  no loss year in the last 10
  B3  revenue growth 5 years AND earnings-per-share growth 5 years, both above the universe median
  B5  operating margin of the latest fiscal year above the margin 5 years before
  B6  capital expenditure / revenue (last 12 months) below the universe median
  P1  (cash from operations - capital expenditure - share-based pay) / market value above the 10-year Treasury yield
  A1-A4 industry exclusions, A5 acquisitions above half of operating cash in BOTH of the last two 3-year windows
Ranking K1: quality score = mean universe percentile of the B3, B5, B6 measures; thirds; inside a third by the P1 gap.

Differences from the WRDS back-test, all shown on the site:
  * industries come from SEC SIC codes, not GICS history (a few companies are classed differently);
  * accounts are the figures as filed (the back-test used Compustat as restated with a lag);
  * EPS growth = net income growth divided by the split-proof change in diluted shares (the back-test: diluted EPS
    excluding extraordinary items, split-adjusted);
  * operating income = the company's own operating-income line (the back-test: Compustat's standardised line);
  * share-based pay = latest fiscal year (the back-test: last 12 months).
"""
from datetime import date

from qs.industry import in_ranges, sic_int

VERSION = "kan-live-1.0.0"
RECIPE = "kantesaria_v2"
RECIPE_SHA = "e6c4256da087640d4e766a4541292fe0434e93d938b1ca0d185e4da0f19fda23"
STALE_DAYS = 640                      # latest fiscal year end older than this: accounts not current, B1 fails

# ---- industries (SEC SIC codes standing in for the GICS codes of the recipe)
HOUSE = [(6020, 6036, "Banks"), (6311, 6411, "Insurance"), (6500, 6599, "Real estate"), (6798, 6798, "REITs"),
         (2836, 2836, "Biotechnology")]
A1 = [(2833, 2836, "Health care: pharma and biotech"), (3826, 3826, "Health care: lab instruments"),
      (3841, 3845, "Health care: medical devices"), (3851, 3851, "Health care: ophthalmic goods"),
      (5047, 5047, "Health care: medical supplies"), (5122, 5122, "Health care: drug distribution"),
      (6324, 6324, "Health care: health plans"), (8000, 8099, "Health care: services"),
      (8731, 8731, "Health care: contract research")]
A2 = [(3570, 3579, "Technology hardware: computers"), (3661, 3669, "Technology hardware: communications equipment"),
      (3670, 3673, "Technology hardware: electronic components"),
      (3675, 3679, "Technology hardware: electronic components"), (3823, 3823, "Technology hardware: instruments"),
      (3825, 3825, "Technology hardware: instruments"), (3829, 3829, "Technology hardware: instruments"),
      (5045, 5045, "Technology hardware: distributors"), (5065, 5065, "Technology hardware: distributors"),
      (1000, 1099, "Metals and mining"), (3310, 3399, "Metals and mining"), (5051, 5051, "Metals and mining")]
A3 = [(1200, 1399, "Energy"), (2900, 2999, "Energy: refining"), (3533, 3533, "Energy: oilfield equipment"),
      (4600, 4619, "Energy: pipelines"), (4922, 4924, "Energy: gas transmission"), (5171, 5172, "Energy: fuel distribution"),
      (6792, 6792, "Energy: royalties"),
      (800, 899, "Materials: forestry"), (1400, 1499, "Materials: minerals"), (2400, 2499, "Materials: wood products"),
      (2600, 2699, "Materials: paper and packaging"), (2800, 2829, "Materials: chemicals"),
      (2850, 2899, "Materials: chemicals"), (3080, 3089, "Materials: plastics"),
      (3210, 3299, "Materials: glass, cement"), (3410, 3412, "Materials: metal containers"),
      (100, 299, "Agricultural products"), (700, 799, "Agricultural services"), (2070, 2079, "Agricultural products"),
      (5150, 5159, "Agricultural products")]
A4 = [(4900, 4949, "Utilities"), (4960, 4991, "Utilities"), (6500, 6599, "Real estate"), (6798, 6798, "REITs"),
      (6020, 6036, "Banks"), (6111, 6111, "Mortgage finance"), (6141, 6141, "Consumer finance"),
      (6153, 6163, "Consumer and mortgage finance"), (6199, 6199, "Consumer finance")]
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

RULES = ["B1", "B2", "B3", "B5", "B6", "P1", "AX", "A5"]      # AX = industry (A1-A4)


def sector_of(sic):
    r = in_ranges(sic, SECTORS)
    return r[2] if r else "Other"


def exclusion(sic):
    """(house, 'label' or None): the house exclusion and the recipe's A1-A4 industry exclusions, from the SIC code.
    An unknown code is not excluded by A1-A4 but is not eligible either (the universe needs a known industry)."""
    if sic_int(sic) is None:
        return True, "Industry code unknown"
    h = in_ranges(sic, HOUSE)
    for rng in (A1, A2, A3, A4):
        r = in_ranges(sic, rng)
        if r:
            return bool(h), r[2]
    return bool(h), (h[2] if h else None)


def _cagr(cur, base, years):
    if cur is None or base is None or base <= 0:
        return None
    ratio = cur / base
    if ratio <= 0:
        return -1.0
    return ratio ** (1.0 / years) - 1


def _ttm(cd, c):
    try:
        p = cd.ttm(c)
    except Exception:  # noqa: BLE001 - a concept the company never tagged
        return None
    return None if p is None else p.val


def _opm(cd, lab):
    rev = cd.get("revenue", lab)
    if not rev or rev <= 0:
        return None, None
    op = cd.get("operating_income", lab)
    if op is not None:
        return op / rev, "op"
    pre, it = cd.get("pretax_income", lab), cd.get("interest_expense", lab)
    if pre is not None:
        return (pre + abs(it or 0)) / rev, "pretax"
    return None, None


def measures(cd, asof):
    """The recipe's measures for one company from its facts as known on `asof` (ISO date). None = missing."""
    m = {"fy": None, "fy_end": None, "yrs": 0, "loss": None, "g_rev": None, "g_eps": None, "d_opm": None,
         "capex": None, "fcf": None, "acq": None, "acq_prev": None, "stale": False, "notes": []}
    L = cd.latest_fy()
    if L is None:
        return m
    end = cd.label_end.get(L)
    m["fy"], m["fy_end"] = L, end
    if end and (date.fromisoformat(asof[:10]) - date.fromisoformat(end[:10])).days > STALE_DAYS:
        m["stale"] = True
    rev = lambda y: cd.get("revenue", y)            # noqa: E731
    ni = lambda y: cd.get("net_income", y)          # noqa: E731
    run, y = 0, L
    while rev(y) is not None and ni(y) is not None:
        run, y = run + 1, y - 1
    m["yrs"] = 0 if m["stale"] else run
    last10 = [ni(y) for y in range(L - 9, L + 1)]
    if all(v is not None for v in last10):
        m["loss"] = sum(1 for v in last10 if v < 0)
    m["g_rev"] = _cagr(rev(L), rev(L - 5), 5)
    # EPS growth: net income growth over the split-proof change in diluted shares
    n1, n0 = ni(L), ni(L - 5)
    if n1 is not None and n0 is not None and n0 > 0:
        ratios = [(cd.share_ratios.get(y) or {}).get("ratio") for y in range(L - 4, L + 1)]
        sh = None
        if all(r and r > 0 for r in ratios):
            sh = 1.0
            for r in ratios:
                sh *= r
        else:
            s1, s0 = cd.get("diluted_shares", L), cd.get("diluted_shares", L - 5)
            if s1 and s0 and s0 > 0 and 0.5 <= s1 / s0 <= 2.0:       # no large split in between
                sh = s1 / s0
                m["notes"].append("EPS growth from reported share counts (no split-proof chain)")
        if sh:
            ratio = (n1 / n0) / sh
            m["g_eps"] = -1.0 if ratio <= 0 else ratio ** 0.2 - 1
    if m["g_eps"] is None:
        e1, e0 = cd.get("eps_diluted", L), cd.get("eps_diluted", L - 5)
        if e1 is not None and e0 is not None and e0 > 0:
            m["g_eps"] = _cagr(e1, e0, 5)
            m["notes"].append("EPS growth from EPS as reported (not checked for share splits)")
    o1, k1 = _opm(cd, L)
    o0, k0 = _opm(cd, L - 5)
    if o1 is not None and o0 is not None and k1 == k0:
        m["d_opm"] = o1 - o0
        if k1 != "op":
            m["notes"].append("operating margin from pre-tax income plus interest (no operating-income line)")
    t_rev = _ttm(cd, "revenue")
    cp, cs = _ttm(cd, "capex_ppe"), _ttm(cd, "capex_software")
    cx = (abs(cp or 0) + abs(cs or 0)) if (cp is not None or cs is not None) else None
    if cx is not None and t_rev and t_rev > 0:
        m["capex"] = cx / t_rev
    ocf = _ttm(cd, "ocf")
    sbc = cd.get("sbc", L)
    if ocf is not None and cx is not None:
        m["fcf"] = ocf - cx - abs(sbc or 0)
        if sbc is None:
            m["notes"].append("no share-based pay reported: none deducted")

    def acq_ratio(y0):
        o = [cd.get("ocf", y) for y in range(y0, y0 + 3)]
        if any(v is None for v in o) or sum(o) <= 0:
            return None
        a = sum(abs(cd.get("acquisitions", y) or 0) for y in range(y0, y0 + 3))
        return a / sum(o)
    m["acq"], m["acq_prev"] = acq_ratio(L - 2), acq_ratio(L - 5)
    return m


def _median(vals):
    v = sorted(x for x in vals if x is not None)
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0


def _pct_rank(vals):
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


def screen(rows, y10):
    """rows: [{'cik', 'sic', 'mc', 'm': measures(), ...}] = the 1,500 largest; adds 'house', 'ex', 'f' (rule -> bool),
    'gap', 'q' (quality percentile), 'pass', 'rank'. Medians and percentiles are taken over the eligible universe
    (the 1,500 largest less the house exclusions). Returns the medians used."""
    for r in rows:
        r["house"], r["ex"] = exclusion(r.get("sic"))
    elig = [r for r in rows if not r["house"]]
    med = {k: _median([r["m"][k] for r in elig]) for k in ("g_rev", "g_eps", "capex")}
    pr = {k: _pct_rank([r["m"][k] for r in elig]) for k in ("g_rev", "g_eps", "d_opm", "capex")}
    for i, r in enumerate(elig):
        ps = [pr["g_rev"].get(i), pr["g_eps"].get(i), pr["d_opm"].get(i),
              (1 - pr["capex"][i]) if i in pr["capex"] else None]
        r["q"] = (sum(ps) / 4.0) if all(p is not None for p in ps) else None
    for r in rows:
        m = r["m"]
        r.setdefault("q", None)
        fcfy = (m["fcf"] / r["mc"]) if (m["fcf"] is not None and r.get("mc")) else None
        r["fcfy"] = fcfy
        r["gap"] = (fcfy - y10) if (fcfy is not None and y10 is not None) else None
        a5 = (m["acq"] is not None and m["acq_prev"] is not None and not (m["acq"] > 0.5 and m["acq_prev"] > 0.5))
        r["f"] = {
            "B1": m["yrs"] >= 10,
            "B2": m["loss"] == 0,
            "B3": bool(m["g_rev"] is not None and m["g_eps"] is not None and med["g_rev"] is not None
                       and med["g_eps"] is not None and m["g_rev"] > med["g_rev"] and m["g_eps"] > med["g_eps"]),
            "B5": bool(m["d_opm"] is not None and m["d_opm"] > 0),
            "B6": bool(m["capex"] is not None and med["capex"] is not None and m["capex"] < med["capex"]),
            "P1": bool(r["gap"] is not None and r["gap"] > 0),
            "AX": r["ex"] is None,
            "A5": bool(a5),
        }
        r["fails"] = [k for k in RULES if not r["f"][k]]
        r["pass"] = (not r["house"]) and not r["fails"]
        r["rank"] = None
    ps = [r for r in rows if r["pass"]]
    ps.sort(key=lambda r: (-(r["q"] if r["q"] is not None else -1), str(r["cik"])))
    n = len(ps)
    for i, r in enumerate(ps):
        r["third"] = 0 if i < (n + 2) // 3 else (1 if i < (2 * n + 2) // 3 else 2)
    ps.sort(key=lambda r: (r["third"], -(r["gap"] if r["gap"] is not None else -9), str(r["cik"])))
    for i, r in enumerate(ps):
        r["rank"] = i + 1
    return med
