"""Financial companies for Pilecki's screen `v_pil` (V04_REGISTRATION A22 item 5, 2026-12-31): banks, insurers and the
other companies of the broad sector "Financials" that the Triage panel leaves out, from the two registered public
sources: SEC company facts as filed and the Triage price source, both already in the Triage work cache (no request).

Why the panel holds few of them: qs/backtest.company_pass marks every company of config.json "exclude_sic" (banks,
brokers, asset managers, insurers, holding companies and funds) "not screened", so qs.backtest.contexts_at builds no
context for it and triage/panel.build writes no record. Its facts (cache/bt/facts, written by triage/run.step_prepare
for every company of the Triage universe), its filing profile (the company store) and its price bars are cached.

For a scan day d, the candidates are the companies of the Triage universe of d (triage.panel.load_univ) that the panel
of d does not hold and whose SIC code (the panel's own profile as of d, qs.backtest.CompanyStore) lies in THE FIELD of
the screen (the ranges of its spec, read from the screen object). Lead's ruling, 2026-12-31: blank-check companies and
other holding or investment vehicles are not "financial companies" (A22 item 5); only the field's companies are added,
and the companies the panel already holds stay as they are for every screen. Each gets its record from the panel's own code, called, not copied:
qs.backtest.contexts_at (the price of d, the average traded value, the split-adjusted 12-month high, and
qs.valuation.value with its share-count and public-float checks), triage.panel.is_us (latest annual report a 10-K,
common stock, US dollars) and triage.panel.record (px; mc only when the share count checks out; adv; dd; sic; tk; nm;
sym). The only new code is the store that hands contexts_at the inputs of value(), read from the facts filed before d
(qs.pit.facts_as_of, qs.extract.CompanyData) with the same calls qs.metrics.compute makes for them (value_inputs below;
compute itself refuses most banks, which have no revenue line). The floors ($5 a share, $2m a day) are applied by
screens.run.base_rows like for every screen. Only the screens of KEYS get these rows: no other universe changes.

A scan day's records are fixed once built (facts filed before d, bars of d): kept in cache/screens/fin/<d>.json.gz,
stamped with VERSION and the field (a file of another version or field is built again). Logs and statuses: counts only.

Guard against a silent partial failure: an expected outcome for a company (no facts file, facts not found, no
currency) is not an error; any other exception is counted ("could not be read"). build() raises FinFailed when there
are candidates and no record at all, or when the unexpected failures exceed max(5, 5% of the candidates): the screen is
then not run for that scan (picks and replay leave it out) and nothing is kept, so a crippled list is never sealed.
"""
import os
import types

from qs.backtest_support import read_json, write_json
from qs.config import CACHE_DIR
from qs.metrics import _cash, total_debt

VERSION = "fin-1.1.0"                 # 1.1.0: only the field of the screen is added (lead's ruling of 2026-12-31); guard
                                      # (correction round 2 changed no record: field required, read-only on_file(); same version)
KEYS = ("v_pil",)                     # the screens that run on the panel plus these rows (A22 item 5: this screen only)
DIR = os.path.join(CACHE_DIR, "screens", "fin")
SECTOR = "Financials"                 # the broad sector of screens/ver.py the candidates come from
# groups for the counts of the status (the lead's list of 2026-12-31): (label, [(from, to)])
GROUPS = [
    ("banks and lending 6000-6199", [(6000, 6199)]),
    ("brokers, exchanges, asset managers 6200-6299", [(6200, 6299)]),
    ("insurance 6300-6411 without 6324", [(6300, 6323), (6325, 6411)]),
    ("health plans 6324", [(6324, 6324)]),
    ("other 6412-6499", [(6412, 6499)]),
    ("holding companies of the field 6710-6726", [(6710, 6726)]),
    ("blank-check companies 6770", [(6770, 6770)]),
    ("rest of 6700-6799", [(6700, 6799)]),
]
STAGES = ("universe", "us", "mc", "floors", "v_pil universe", "field")
STAGE_TEXT = {"universe": "in the Triage universe (not in the panel)", "us": "US company (is_us)",
              "mc": "with a market value", "floors": "past both floors", "v_pil universe": "inside v_pil's universe",
              "field": "inside the field"}


def group_of(sic):
    from qs.industry import sic_int
    s = sic_int(sic)
    if s is None:
        return None
    for label, rng in GROUPS:
        if any(a <= s <= b for a, b in rng):
            return label
    return None


def is_financial(sic):
    from . import ver
    return ver.broad_sector(sic) == SECTOR


def value_inputs(cd):
    """the inputs of qs.valuation.value for one company, by the calls qs.metrics.compute makes for them (its sections
    'shares for market cap' and the latest balance sheet); the share count implied by net income / diluted EPS uses the
    latest fiscal year of the company data (compute's own latest year needs a revenue line, which banks lack)."""
    m = {"currency": cd.currency}
    dei = cd.dei_latest("EntityCommonStockSharesOutstanding")
    m["dei_shares"] = dei["val"] if dei else None
    m["dei_shares_date"] = dei["end"] if dei else None
    ds = cd.latest_diluted_shares()
    m["diluted_shares_latest"] = ds.val if ds else None
    m["diluted_shares_date"] = ds.end if ds else None
    m["diluted_shares_filed"] = (ds.extra.get("filed") or None) if ds else None
    fl = cd.dei_latest("EntityPublicFloat")
    m["public_float"] = fl["val"] if fl and fl["unit"] == "USD" else None
    m["public_float_date"] = fl["end"] if fl else None
    near = cd.dei_shares_near(m["public_float_date"]) if m["public_float_date"] else None
    m["dei_shares_near_float"] = near["val"] if near else None
    m["dei_shares_near_float_date"] = near["end"] if near else None
    latest = cd.latest_fy()
    eps = cd.get("eps_diluted", latest) if latest is not None else None
    ni_fy = cd.get("net_income", latest) if latest is not None else None
    m["eps_shares"] = (ni_fy / eps) if (eps and ni_fy and eps > 0.01 and ni_fy > 0) else None
    m["eps_shares_date"] = cd.label_end.get(latest) if m["eps_shares"] else None
    _ef = cd.fact("eps_diluted", latest) if latest is not None else None
    m["eps_shares_filed"] = ((_ef.filed or "")[:10] or None) if (_ef is not None and m["eps_shares"]) else None
    bs_date = cd.latest_bs_date()

    def bs(c):
        if bs_date is None:
            return None
        p = cd.bs_at(c, bs_date)
        return p.val if p else None
    m["bs_cash_and_sti"] = _cash(lambda c, _y=None: bs(c)) if bs_date else None
    m["bs_lt_investments"] = bs("lt_investments")
    m["bs_debt"] = total_debt(cd, at=bs_date) if bs_date else None
    m["bs_minority_interest"] = bs("minority_interest")
    m["bs_preferred"] = bs("preferred_equity")
    return m


class FinFailed(RuntimeError):
    """the financial rows of a scan day could not be built well enough to run the screen on them"""


MAX_UNREAD = (5, 0.05)                # more unexpected failures than max(5, 5% of the candidates): the scan day fails


def max_unread(n_cand):
    """the most unexpected failures a scan day may have: max(5, 5% of its candidates)"""
    return max(MAX_UNREAD[0], MAX_UNREAD[1] * n_cand)


class _Store:
    """the company store contexts_at reads: the panel's own profile of d, and the value inputs from the facts as filed.
    An expected outcome (no facts, facts not found, no currency) gives a stage as the panel's store does ("no XBRL
    financial data"); any other exception is counted in self.unread."""

    def __init__(self, infos, load_facts):
        self.infos, self.load_facts, self.unread = infos, load_facts, 0

    def get(self, c, d):
        from qs.extract import CompanyData
        from qs.pit import facts_as_of
        info = self.infos.get(c)
        if info is None:
            return None, None
        try:
            fs = self.load_facts(int(c))
            if not fs or fs.get("_not_found") or not fs.get("facts"):
                return {"stage": "no XBRL financial data"}, info
            cd = CompanyData(facts_as_of(fs, d))
            if cd.currency is None:
                return {"stage": "no monetary XBRL data"}, info
            return {"m": value_inputs(cd), "compact": [], "flags": [], "cands": {}, "scores": {}}, info
        except Exception:  # noqa: BLE001 - counted; too many fail the scan day (build)
            self.unread += 1
            return None, None


class _Src:
    """the Triage cache, read only: grid, universe, company store, price bars, splits, facts"""

    def __init__(self):
        from qs.backtest import CompanyStore
        from qs.btdata import load_facts
        from qs.btprices import BTPrices
        from qs.config import load_config
        from triage import panel as PN
        self.PN, self.store, self.load_facts, self.cfg = PN, CompanyStore(), load_facts, load_config()
        self.btp = BTPrices(types.SimpleNamespace(dir=os.path.join(CACHE_DIR, "prices", "massive")))
        self._univ, self._bars, self._splits, self._grid = None, {}, None, None

    def univ(self, d):
        if self._univ is None:
            self._univ = self.PN.load_univ()
        return self._univ.get(d) or {}

    def grid_days(self):
        if self._grid is None:
            self._grid = [g["d"] for g in (read_json(self.PN.grid_path()) or [])]
        return self._grid

    def bars(self, d):
        if d not in self._bars:
            self._bars[d] = self.btp.bars(d)
        return self._bars[d]

    def splits(self):
        if self._splits is None:
            from qs.massive import _load
            hit = _load(os.path.join(self.btp.dir, "reference_splits_all.json.gz")) or {}
            self._splits = {k: [tuple(x) for x in v] for k, v in (hit.get("splits") or {}).items()}
        return self._splits

    def info(self, c, d):
        _vm, info = self.store.get(c, d)
        return info


def field_of(ranges):
    """[[from, to], ...] of a screen's field (its spec's ranges, labels dropped)"""
    return [[int(r[0]), int(r[1])] for r in ranges]


def in_field(sic, field):
    from qs.industry import sic_int
    s = sic_int(sic)
    return s is not None and any(a <= s <= b for a, b in field)


def build(d, panel_companies, src, field):
    """{'v', 'd', 'field', 'companies': {cik: panel record}, 'cand': {cik: [group, last stage reached]}, 'unread'} for
    scan day d; field: the screen's ranges (required, never empty). Raises FinFailed (see the module text)."""
    from datetime import date
    from qs.backtest import contexts_at
    field = field_of(field)
    if not field:
        raise ValueError("no field: the financial rows are built only for a screen's own field")
    have = {str(c) for c in panel_companies or {}}
    univ = src.univ(d)
    infos, cand = {}, {}
    for c, u in univ.items():
        if str(c) in have:
            continue
        info = src.info(c, d)
        sic = (info or {}).get("sic")
        if not info or not is_financial(sic) or not in_field(sic, field):
            continue
        infos[c] = dict(info)
        cand[str(c)] = [group_of(sic), "universe"]
    out = {"v": VERSION, "d": d, "field": field, "companies": {}, "cand": cand, "unread": 0}
    if not infos:
        return out
    dd = date.fromisoformat(d)
    hist = {x: src.bars(x) for x in src.grid_days() if x < d and (dd - date.fromisoformat(x)).days <= 400}
    g = {"d": d, "bars_d": src.bars(d)}
    sub = {c: univ[c] for c in infos}
    store = _Store(infos, src.load_facts)
    ctxs, subs, _extra = contexts_at(g, sub, store, src.cfg, src.splits(), {"USD": (1.0, "USD")}, hist)
    for c, ctx in ctxs.items():
        if ctx.get("events_only") or not src.PN.is_us(subs.get(c) or {}, sub.get(c), ctx):
            continue
        rec = src.PN.record(c, ctx, subs.get(c) or {}, src.cfg, None)
        out["companies"][str(c)] = rec
        cand[str(c)][1] = "mc" if rec.get("mc") else "us"
    out["unread"] = store.unread
    if not out["companies"]:
        raise FinFailed("%s: %d candidates and no record" % (d, len(cand)))
    if store.unread > max_unread(len(cand)):
        raise FinFailed("%s: %d of %d candidates could not be read" % (d, store.unread, len(cand)))
    return out


STATS = {"read": 0, "built": 0, "seconds": 0.0}      # this run: scan days read from the cache / built, time spent


def _fits(hit, d, field):
    """a kept file is used only when built by this version, for this scan day and for this field"""
    return bool(hit) and hit.get("v") == VERSION and hit.get("d") == d and hit.get("field") == field_of(field)


def load_or_build(d, panel_companies, src=None, log=print, *, field):
    """the financial rows of scan day d, from cache/screens/fin when built by this version for this field, else built
    and kept (a FinFailed from build goes up: nothing is kept). field: the screen's ranges, required."""
    import time
    t0 = time.time()
    path = os.path.join(DIR, "%s.json.gz" % d)
    hit = read_json(path)
    if _fits(hit, d, field):
        STATS["read"] += 1
        STATS["seconds"] += time.time() - t0
        return hit
    src = src or _Src()
    got = build(d, panel_companies, src, field)
    STATS["built"] += 1
    STATS["seconds"] += time.time() - t0
    if src.univ(d) and src.bars(d):     # kept only when the Triage cache holds that day's universe and prices
        try:
            write_json(path, got)
        except OSError as e:
            log("  financial rows of %s not kept (%s)" % (d, type(e).__name__))
    n_mc = sum(1 for r in got["companies"].values() if r.get("mc"))
    log("  financial rows [%s]: %d candidates, %d US companies, %d with a market value, could not be read %d" % (
        d, len(got["cand"]), len(got["companies"]), n_mc, got.get("unread", 0)))
    return got


_SRC = {}


def on_file(d):
    """READ ONLY, for the descriptive blocks (screens/holders.py, screens/filings.py): {cik: panel record} of the
    financial rows kept for scan day d by this version for the field of the screen of KEYS, or None when no such file
    is on disk (or d is empty). It never builds and never writes."""
    if not d:
        return None
    from . import run as R
    scr = [m for m in R.SCREENS if m.KEY in KEYS]
    if len(scr) != 1:
        return None
    hit = read_json(os.path.join(DIR, "%s.json.gz" % d))
    return dict(hit.get("companies") or {}) if _fits(hit, d, scr[0].ranges) else None


def extra(d, panel_companies, mods):
    """({screen key: extra panel records}, the scan day's file) for the screens of `mods` that are in KEYS; ({}, None)
    when none is (then nothing is read)"""
    scr = [m for m in mods if m.KEY in KEYS]
    if not scr:
        return {}, None
    if len(scr) > 1:
        raise FinFailed("one screen at a time")
    if "src" not in _SRC:
        _SRC["src"] = _Src()
    got = load_or_build(d, panel_companies, _SRC["src"], field=scr[0].ranges)
    return {scr[0].KEY: got["companies"]}, got


def panel_counts(companies):
    """{group: count} of the panel's own records in the broad sector "Financials" (they are not added again)"""
    out = {label: 0 for label, _r in GROUPS}
    for rec in (companies or {}).values():
        g = group_of(rec.get("sic")) if is_financial(rec.get("sic")) else None
        if g:
            out[g] += 1
    return out


def stage_counts(got, floors, uni, field):
    """{group: {stage: count}} for the status: each candidate counts at every stage it reached (counts only).
    floors, uni, field: sets of CIKs past both floors, inside the screen's universe, inside its field."""
    out = {label: {s: 0 for s in STAGES} for label, _r in GROUPS}
    for c, (grp, st) in (got.get("cand") or {}).items():
        if grp not in out:
            continue
        reached = ["universe"] + (["us"] if st in ("us", "mc") else []) + (["mc"] if st == "mc" else [])
        if st == "mc" and c in floors:
            reached.append("floors")
            if c in uni:
                reached.append("v_pil universe")
                if c in field:
                    reached.append("field")
        for s in reached:
            out[grp][s] += 1
    return out
