"""Figure composites of the desks (SYSTEM_REGISTRATION_v1.md section 20), from the forms of screens/ver.py
(engine ver-live-1.1.0: account_measures, value_of; imported, never copied or changed).

  measures(desk_rows, scan, facts)   every form of the engine for the desk's companies, as the live screens compute
                                     them: accounts filed before the scan day, market value and price of the scan
  form_x(values, sign, desk)         20.5: ranked among the companies with a value, ties at the mean rank; sign turned
                                     where low is good; fewer than two values or all equal -> every x is 0
  composites(forms, desk)            20.6: mean of x over the forms the company has, at least half of them; else none
The composite values are then level signals of section 6 (desks/combine.py ranks them again).
"""
from screens import base as SB
from screens import ver

from . import combine as C

VERSION = "figures-1.0.0"
ENGINE_EXPECTED = "ver-live-1.1.0"
# id -> [(form, +1 high is good / -1 low is good)], at least so many forms (20.2-20.4, 20.6, 20.8)
COMPOSITES = {
    "F1": [("ey", 1), ("fcfy", 1), ("ep", 1), ("bp", 1)],
    "F2": [("roc", 1), ("fcfm", 1), ("opm", 1), ("s01", -1), ("s02", -1), ("b01", -1), ("c04q", -1)],
    "F3": [("p03", 1)],
    "F4": [("gr3", 1), ("sg", 1), ("g02", 1), ("dopm", 1)],
    "F5": [("size", 1)],
    "F6": [("c01", 1)],
}
AT_LEAST = {"F1": 2, "F2": 4, "F3": 1, "F4": 2, "F5": 1, "F6": 1}
FORMS = [f for v in COMPOSITES.values() for f, _s in v]
MARKET_FORMS = ("size", "p03")   # the two forms not built from accounts (24.21 (b))


def check_engine():
    """the forms are those of ver-live-1.1.0 (20.1); a changed engine is a new id (20.9)"""
    if ver.ENGINE != ENGINE_EXPECTED:
        raise RuntimeError("screens/ver.py is %s, the registered forms are of %s" % (ver.ENGINE, ENGINE_EXPECTED))
    missing = [f for f in FORMS if f not in ver.MEAS]
    if missing or sorted(FORMS) != sorted(ver.MEAS):
        raise RuntimeError("the forms of screens/ver.py do not match the registered list")


def company_forms(cd, row, scan):
    """{form: value or None} of one company: the forms of screens/ver.py on accounts cd (a qs.extract.CompanyData cut
    to 'filed before the scan day', or None) and the panel row's market value and price ('mc', 'dd'). The one
    implementation of the forms for the engine (measures) and for T008 (desks/judge_score.py composites)."""
    try:
        m = ver.account_measures(cd if cd is not None else SB.NoData(), scan)
    except Exception:  # noqa: BLE001 - one company's odd filing must not stop the scan (as screens/run.py)
        m = ver.account_measures(SB.NoData(), scan)
    r = {"m": m, "mc": row.get("mc"), "dd": row.get("dd")}
    return {f: ver.value_of(f, r) for f in FORMS}


def measures(desk_rows, scan, facts):
    """{form: {company: value or None}} for the desk's companies. desk_rows: [{'cik', 'mc', 'dd'}] from the panel
    of the scan day; facts(cik) -> the Triage cache's SEC facts (qs.btdata.load_facts) or None. Returns also the
    number of companies whose accounts could be read."""
    from qs.extract import CompanyData
    from qs.pit import facts_as_of
    out = {f: {} for f in FORMS}
    n_read = 0
    for r in desk_rows:
        cd = None
        try:
            fs = facts(int(r["cik"]))
            if fs and fs.get("facts"):
                cd = CompanyData(facts_as_of(fs, scan))           # entries filed before the scan day only
                if not cd.currency:
                    cd = None
        except Exception:  # noqa: BLE001 - one company's odd filing must not stop the scan (as screens/run.py)
            cd = None
        n_read += cd is not None
        for f, v in company_forms(cd, r, scan).items():
            out[f][r["cik"]] = v
    return out, n_read


def form_x(values, sign, desk):
    x = C.rank_x(values, desk)
    return {c: (v * sign if v else 0.0) for c, v in x.items()}


def composites(forms, desk):
    """{composite id: {company: value or None}} and {composite id: {form: {company: x}}}"""
    vals, xs = {}, {}
    for cid, fl in COMPOSITES.items():
        xs[cid] = {f: form_x(forms.get(f) or {}, s, desk) for f, s in fl}
        vals[cid] = {}
        for c in desk:
            have = [f for f, _s in fl if (forms.get(f) or {}).get(c) is not None]
            vals[cid][c] = (sum(xs[cid][f][c] for f in have) / len(have)) if len(have) >= AT_LEAST[cid] else None
    return vals, xs
