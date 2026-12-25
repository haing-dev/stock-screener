"""Sector drivers of the hard-technology desk (SYSTEM_REGISTRATION_v1.md section 21), from the SEC's company-facts
file of each desk company, fetched at the run (qs.sec FACTS_URL through qs.sec.SECClient, user agent from
qs.config.load_config). Only entries filed before the scan day count; where the same line for the same date was
filed more than once before the scan day, the entry filed last counts; only values in US dollars are read.

  sales_reading(raw, scan)   quarter sales as the pack's table reads them (21.1): desks/secfacts.py sales_table
  flat(raw, scan)            {(taxonomy, tag): [entries in USD filed before the scan day]} (balance-sheet lines,
                             gross profit, capital spending)
  durations(F, tax, tag)     {(start, end): value}, the entry filed last for each (start, end)
  qval(D, e)                 the quarter ending on e (within 6 days): a three-month figure, else a cumulative figure
                             minus the cumulative figure with the same start that ends a quarter earlier
  company(raw, scan)         S1..S5 and the form of S2 for one company (None where it has no value)
  desk(ciks, scan, fetch)    every desk company, with the count of files read
  cannot(values, n, read)    21.7: which S signals cannot be computed at the scan, and why
"""
from datetime import date

VERSION = "drivers-1.0.1"
IN_DAYS = 200                # q no more than 200 days before the scan day (21.2)
YEAR_TOL = 10                # y within 10 days of 365 days before q
AT_TOL = 6                   # a balance-sheet value "at q" is dated within 6 days
READ_SHARE = 0.90            # 21.7: files of at least 90% of the desk read
VALUE_SHARE = 0.25           # 21.7: at least a quarter of the desk with a value
UNITS = ("USD",)
GAAP, IFRS = "us-gaap", "ifrs-full"
S1_TAGS = [(GAAP, "InventoryNet"), (GAAP, "InventoryGross"), (IFRS, "Inventories"), (IFRS, "CurrentInventories")]
S5_TAGS = [(GAAP, "AccountsReceivableNetCurrent"), (GAAP, "ReceivablesNetCurrent"),
           (IFRS, "TradeAndOtherCurrentReceivables"), (IFRS, "CurrentTradeReceivables")]
S2_FORMS = [  # (current or whole tag, non-current tag or None)
    ((GAAP, "RevenueRemainingPerformanceObligation"), None),
    ((GAAP, "ContractWithCustomerLiability"), None),
    ((GAAP, "ContractWithCustomerLiabilityCurrent"), (GAAP, "ContractWithCustomerLiabilityNoncurrent")),
    ((GAAP, "DeferredRevenue"), None),
    ((GAAP, "DeferredRevenueCurrent"), (GAAP, "DeferredRevenueNoncurrent")),
]
GP_TAGS = [(GAAP, "GrossProfit"), (IFRS, "GrossProfit")]
CAPEX_TAGS = [(GAAP, "PaymentsToAcquirePropertyPlantAndEquipment"), (GAAP, "PaymentsToAcquireProductiveAssets"),
              (IFRS, "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities")]
SIGNALS = ("S1", "S2", "S3", "S4", "S5")


def _d(s):
    return date.fromisoformat(s[:10])


# ------------------------------------------------------------------------------------------------- the file
def fetch(cik, client=None):
    """the company-facts file of one company (raw JSON), or None"""
    from qs.sec import FACTS_URL
    if client is None:
        from qs.config import load_config
        from qs.sec import SECClient
        client = SECClient(load_config()["user_agent"], per_sec=8)
    try:
        return client.get_json(FACTS_URL.format(cik=int(cik)))
    except Exception:  # noqa: BLE001 - a file that cannot be read counts against the 90% of 21.7
        return None


def flat(raw, scan):
    """{(tax, tag): [entries]} with only US-dollar entries filed before the scan day (strict)"""
    out = {}
    for tax, tags in ((raw or {}).get("facts") or {}).items():
        for tag, body in (tags or {}).items():
            for unit, ents in ((body or {}).get("units") or {}).items():
                if unit not in UNITS:
                    continue
                keep = [e for e in ents if e.get("val") is not None and e.get("end")
                        and (e.get("filed") or "9999") < scan]
                if keep:
                    out.setdefault((tax, tag), []).extend(keep)
    return out


def durations(F, tax, tag):
    """{(start, end): value} of a duration line; the entry filed last counts"""
    best = {}
    for e in F.get((tax, tag)) or []:
        s, en = e.get("start"), e.get("end")
        if not s:
            continue
        k = (s[:10], en[:10])
        cur = best.get(k)
        if cur is None or (e.get("filed") or "") > (cur.get("filed") or ""):
            best[k] = e
    return {k: float(v["val"]) for k, v in best.items()}


def instants(F, tax, tag):
    """{end: value} of a balance-sheet line; the entry filed last counts"""
    best = {}
    for e in F.get((tax, tag)) or []:
        if e.get("start"):
            continue
        k = e["end"][:10]
        cur = best.get(k)
        if cur is None or (e.get("filed") or "") > (cur.get("filed") or ""):
            best[k] = e
    return {k: float(v["val"]) for k, v in best.items()}


def at(I, e):
    """the value dated within 6 days of e (the nearest date; equal distance: the earlier date)"""
    c = sorted((abs((_d(k) - e).days), k) for k in I if abs((_d(k) - e).days) <= AT_TOL)
    return I[c[0][1]] if c else None


def qval(D, e):
    ends = [(s, en, v) for (s, en), v in D.items() if abs((_d(en) - e).days) <= 6]
    for s, en, v in sorted(ends):
        if 77 <= (_d(en) - _d(s)).days <= 105:
            return v
    for s, en, v in sorted(ends, key=lambda x: ((_d(x[1]) - _d(x[0])).days, x[0], x[1])):
        if (_d(en) - _d(s)).days > 105:
            for (s2, en2), v2 in sorted(D.items()):
                if abs((_d(s2) - _d(s)).days) <= 6 and 77 <= (_d(en) - _d(en2)).days <= 105:
                    return v - v2
    return None


def sales_reading(raw, scan):
    """21.1: quarter sales read as the pack's quarterly table reads them (22.3), by the pack's own reader
    (desks/secfacts.py sales_table) on the same cut: the company-facts file in the shape the pack builder stores
    (qs.extract.facts_subset, 10-Q facts since secfacts.QUARTERLY_SINCE), entries filed before the scan day.
    -> ((tax, tag), {(start, end): value} of that line, {quarter end: quarter sales > 0}) or None"""
    from qs.extract import CompanyData, facts_subset
    from qs.pit import facts_as_of
    from . import secfacts as SF
    try:
        sub = facts_as_of(facts_subset(raw, quarterly_since=SF.QUARTERLY_SINCE), scan)
        cd = CompanyData(sub)
        if not cd.currency:
            return None
        line, D, rows = SF.sales_table(sub, cd)
    except Exception:  # noqa: BLE001 - a file that cannot be read gives no value
        return None
    if line is None:
        return None
    return line, D, {r[0]: r[1] for r in rows}


def sales_line(raw, scan):
    """(tax, tag) of the sales line read (sales_reading), or None"""
    r = sales_reading(raw, scan)
    return r[0] if r else None


def quarter_ends(D):
    """{end date: quarter value} for every end of a duration line with a quarter value"""
    out = {}
    for en in sorted({en for (_s, en) in D}):
        v = qval(D, _d(en))
        if v is not None:
            out[en] = v
    return out


def dates(Q, scan):
    """(q, y) by 21.2, or None"""
    sd = _d(scan)
    qs = [en for en in Q if 0 <= (sd - _d(en)).days <= IN_DAYS]
    if not qs:
        return None
    q = max(qs)
    tq = _d(q)
    ys = [en for en in Q if abs((tq - _d(en)).days - 365) <= YEAR_TOL]
    if not ys:
        return None
    y = sorted(ys, key=lambda en: (abs((tq - _d(en)).days - 365), en))[0]
    return q, y


def _ratio_change(F, tags, q, y, sq, sy):
    for tax, tag in tags:
        I = instants(F, tax, tag)
        a = at(I, _d(q))
        if a is None:
            continue
        b = at(I, _d(y))
        if None in (b, sq, sy) or min(a, b, sq, sy) <= 0:
            return None
        return (a / sq) / (b / sy)
    return None


def _form_value(F, form, e):
    cur, non = form
    a = at(instants(F, *cur), e)
    if a is None:
        return None
    if non is None:
        return a
    b = at(instants(F, *non), e)
    return a + (b or 0.0)


def four(D, Qends, e, qv=None):
    """sum of the four quarters ending at e (e and the quarter-ends of the sales table nearest 91, 182, 273 days
    before it, each within 10 days), or None. qv: the quarter reader (sales: the pack's, secfacts.qval)"""
    qv = qv or qval
    te = _d(e)
    tot = qv(D, te)
    if tot is None:
        return None
    for k in (1, 2, 3):
        c = sorted((abs((te - _d(en)).days - 91 * k), en) for en in Qends if abs((te - _d(en)).days - 91 * k) <= 10)
        if not c:
            return None
        v = qv(D, _d(c[0][1]))
        if v is None:
            return None
        tot += v
    return tot


def SALES_QVAL(D, e):
    """the quarter reader of the sales line: the pack's (21.1, 22.3)"""
    from . import secfacts as SF
    return SF.qval(D, e)


def company(raw, scan):
    """{S1..S5: value or None, 'S2_form': 1..5 or None}"""
    out = {s: None for s in SIGNALS}
    out["S2_form"] = None
    rd = sales_reading(raw, scan)
    if rd is None:
        return out
    _line, D, Q = rd
    F = flat(raw, scan)
    qy = dates(Q, scan)
    if qy is None:
        return out
    q, y = qy
    sq, sy = Q[q], Q[y]
    out["S1"] = _ratio_change(F, S1_TAGS, q, y, sq, sy)
    out["S5"] = _ratio_change(F, S5_TAGS, q, y, sq, sy)
    if sq > 0 and sy > 0:
        for k, form in enumerate(S2_FORMS, 1):
            bq, by = _form_value(F, form, _d(q)), _form_value(F, form, _d(y))
            if bq is not None and by is not None and bq > 0 and by > 0:
                out["S2"] = (bq / sq) / (by / sy)
                out["S2_form"] = k
                break
        for tax, tag in GP_TAGS:
            G = durations(F, tax, tag)
            gq, gy = qval(G, _d(q)), qval(G, _d(y))
            if gq is not None and gy is not None:
                out["S3"] = gq / sq - gy / sy
                break
    for tax, tag in CAPEX_TAGS:
        X = durations(F, tax, tag)
        cq, cy = four(X, list(Q), q), four(X, list(Q), y)
        if cq is None:
            continue
        rq, ry = four(D, list(Q), q, qv=SALES_QVAL), four(D, list(Q), y, qv=SALES_QVAL)
        if None not in (cy, rq, ry) and rq > 0 and ry > 0 and cy > 0:
            out["S4"] = (cq / rq) / (cy / ry)
        break
    return out


def desk(ciks, scan, get=None):
    """({S1..S5: {company: value}}, {company: S2 form}, files read). get(cik) -> raw file or None"""
    get = get or fetch
    vals = {s: {} for s in SIGNALS}
    forms, n_read = {}, 0
    for c in ciks:
        raw = get(c)
        if not raw or not raw.get("facts"):
            for s in SIGNALS:
                vals[s][c] = None
            forms[c] = None
            continue
        n_read += 1
        r = company(raw, scan)
        for s in SIGNALS:
            vals[s][c] = r[s]
        forms[c] = r["S2_form"]
    return vals, forms, n_read


def cannot(vals, n_desk, n_read):
    """{signal: reason} by 21.7"""
    out = {}
    for s in SIGNALS:
        if n_desk == 0 or n_read < READ_SHARE * n_desk:
            out[s] = "company-facts files read for fewer than 90% of the desk"
        elif sum(1 for v in vals[s].values() if v is not None) < VALUE_SHARE * n_desk:
            out[s] = "fewer than a quarter of the desk with a value"
    return out
