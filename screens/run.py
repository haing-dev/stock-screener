"""Investor screens, live side: today's picks, the as-filed replay of the last two years, the sealed record, the site.

  python -m screens.run picks     latest picks from the triage cache (panel + SEC facts as filed) -> cache/screens/out
  python -m screens.run site      build screens_site/ (encrypted with SCREENS_PASSWORD) from the latest output
  python -m screens.run all       both, and the sealed record when SCREENS_RECORD_DIR is set
  python -m screens.run status    counts of the last run (no company names): the text of branch screens-status
  python -m screens.run feed --out DIR [--ledger DIR]   the sealed feed for the Claude artifact (screens/feed.py)

Inputs (public data only): the Triage workflow's cache (cache/tri/panel/<scan day>.json.gz: US companies with price,
market value and SIC code; cache/bt/facts/<cik>.json.gz: SEC XBRL facts with filing dates; cache/tri/returns: returns
between scan days; cache/tri/mark.json.gz: latest closes), the 10-year Treasury yield (FRED DGS10, public CSV), and the
statistics of the registered WRDS runs in screens/data/history.json. Rules: one module per frozen recipe
(screens/kan.py, ...; the interface is in screens/base.py); SCREENS lists the ones that run.
"""
import csv
import io
import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone

from qs.backtest_support import read_json, write_json
from qs.config import CACHE_DIR, ROOT
from qs.extract import CompanyData
from qs.pit import facts_as_of

from . import base, fin, kan, ver, verx

VERSION = "screens-1.4.0"               # 1.4.0: v_pil on the panel plus the financial rows of screens/fin.py (A22 item 5), the first list of a screen new to the ledger (A22 item 6); 1.3.0: sub-command feed (screens/feed.py, A22 item 8), replay marks for filings; 1.2.1: a screen whose rules change keeps its earlier record apart; 1.2.0: says-and-does
SCREENS = [kan] + ver.load() + verx.load()     # the frozen recipes that run, in page order
OUT = os.path.join(CACHE_DIR, "screens", "out")
MARKS = {}                              # {screen key: {quarter-end scan: {cik: [house, failed rule ids, rank]}}}, set by
                                        # replay(): the engine's own marks, read by screens/filings.py (A22 item 7)
DATA = os.path.join(ROOT, "screens", "data")
MIN_PRICE, MIN_ADV = 5.0, 2e6


def COUNTS_ONLY():
    """rehearsal runs (screens_dry.yml): the log and the status text hold counts, never a return"""
    return bool(os.environ.get("SCREENS_COUNTS_ONLY"))


def is_quarter_end(scan):
    return scan[5:7] in ("03", "06", "09", "12") and int(scan[8:10]) >= 24


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------------------------------------- inputs
def _triage():
    from triage import panel as PN
    from triage import paths as P
    return PN, P


def load_facts(cik):
    from qs.btdata import load_facts as lf
    return lf(cik)


def _get(url, params=None, tries=2, timeout=40):
    import requests
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": "Mozilla/5.0 (investor-screens)"}, timeout=timeout)
            if r.status_code == 200:
                return r
            last = "HTTP %s" % r.status_code
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    raise RuntimeError(last or "failed")


def _y10_fred_api(start):
    key = (os.environ.get("FRED_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("no FRED_API_KEY")
    js = _get("https://api.stlouisfed.org/fred/series/observations",
              {"series_id": "DGS10", "api_key": key, "file_type": "json", "observation_start": start}).json()
    return [(o["date"], float(o["value"]) / 100.0) for o in js.get("observations", []) if o.get("value") not in (".", "", None)]


def _y10_fred_csv(start):
    txt = _get("https://fred.stlouisfed.org/graph/fredgraph.csv", {"id": "DGS10", "cosd": start}).text
    return [(row[0], float(row[1]) / 100.0) for row in list(csv.reader(io.StringIO(txt)))[1:]
            if len(row) >= 2 and row[1] not in (".", "")]


def _y10_treasury(start):
    """The Treasury's own daily par yield curve, one CSV per year (dates as MM/DD/YYYY, a '10 Yr' column)."""
    rows = []
    for y in range(int(start[:4]), date.today().year + 1):
        txt = _get("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
                   "%d/all" % y, {"type": "daily_treasury_yield_curve", "field_tdr_date_value": str(y), "_format": "csv"}).text
        rd = list(csv.reader(io.StringIO(txt)))
        col = rd[0].index("10 Yr")
        for row in rd[1:]:
            if len(row) > col and row[col] not in ("", "N/A"):
                m, d, yy = row[0].split("/")
                rows.append(("%s-%s-%s" % (yy, m.zfill(2), d.zfill(2)), float(row[col]) / 100.0))
    return sorted(rows)


def treasury_10y(today=None):
    """[(ISO day, yield as a fraction)], oldest first, for the last three years: FRED's API (secret FRED_API_KEY),
    else FRED's public CSV, else the Treasury's own files. A source is used only if it is plausible and current
    (a value within the last 10 days). Y10 in the environment overrides (tests)."""
    if os.environ.get("Y10"):
        return [("1900-01-01", float(os.environ["Y10"]))]
    today = today or date.today().isoformat()
    start = "%d-01-01" % (int(today[:4]) - 3)
    errs = []
    for name, fn in (("FRED API", _y10_fred_api), ("FRED public CSV", _y10_fred_csv), ("US Treasury", _y10_treasury)):
        try:
            rows = fn(start)
            age = (date.fromisoformat(today) - date.fromisoformat(rows[-1][0])).days if rows else 999
            if len(rows) >= 200 and all(0 < v < 0.25 for _d, v in rows) and age <= 10:
                log("10-year Treasury yield from %s: %d days to %s" % (name, len(rows), rows[-1][0]))
                return rows
            errs.append("%s: %d rows, last %s" % (name, len(rows), rows[-1][0] if rows else "none"))
        except Exception as e:  # noqa: BLE001 - try the next source
            errs.append("%s: %s" % (name, str(e)[:60] or type(e).__name__))
    raise RuntimeError("10-year Treasury yield unavailable (%s)" % "; ".join(errs))


def y10_at(series, day):
    best = None
    for d, v in series:
        if d <= day:
            best = (d, v)
        else:
            break
    return best or series[0]


def base_rows(companies, closes=None):
    """Every company of a panel file with a price of $5 or more and $2m or more traded a day, largest first.
    closes ({symbol: close}): move price and market value to a later close (skipped when the move is beyond 2x)."""
    rows = []
    for c, rec in (companies or {}).items():
        mc, px = rec.get("mc"), rec.get("px")
        if not mc or not px or px < MIN_PRICE or (rec.get("adv") or 0) < MIN_ADV:
            continue
        px2 = (closes or {}).get(rec.get("sym") or "")
        dd = rec.get("dd")                  # price against the highest close of the last 12 months, minus 1
        if px2 and 0.5 <= px2 / px <= 2.0:
            if dd is not None:
                dd = min(0.0, (1 + dd) * px2 / px - 1)
            mc, px = mc * px2 / px, px2
        rows.append({"cik": str(c), "tk": rec.get("tk"), "nm": rec.get("nm"), "sic": rec.get("sic"), "mc": mc, "px": px,
                     "dd": dd})
    rows.sort(key=lambda r: (-r["mc"], r["cik"]))
    return rows


def universe(companies, closes=None, mod=kan, rows=None):
    """A screen's universe: its N_ELIGIBLE largest companies outside its own exclusions, plus the excluded
    companies of the panel that are larger than the last of them (shown as outside the screen)."""
    out, n = [], 0
    for r in (rows if rows is not None else base_rows(companies, closes)):
        if n >= mod.N_ELIGIBLE:
            break
        out.append(dict(r))
        n += 0 if mod.exclusion(r.get("sic"))[0] else 1
    return out


def compute(companies, closes, asof, y10, mods=None, facts=None, extra=None):
    """{screen key: (rows, medians, ctx)}: every screen's measures as known on `asof` and its rules applied. A
    company's filings are read once, whatever the number of screens that hold it. extra: {screen key: more panel
    records} (screens/fin.py: the financial companies of v_pil); a screen without an entry gets the panel alone."""
    mods = mods or SCREENS
    facts = facts or load_facts
    allrows = base_rows(companies, closes)
    uni = {}
    for m in mods:
        add = (extra or {}).get(m.KEY)
        rows = base_rows(dict(add, **(companies or {})), closes) if add else allrows     # the panel's record wins
        uni[m.KEY] = universe(None, mod=m, rows=rows)
    want = {}
    for m in mods:
        for r in uni[m.KEY]:
            want.setdefault(r["cik"], []).append((m, r))
    for cik, users in want.items():
        cd, err = None, None
        try:
            fs = facts(int(cik))
            if fs and fs.get("facts"):
                cd = CompanyData(facts_as_of(fs, asof))
                if not cd.currency:
                    cd = None
        except Exception as e:  # noqa: BLE001 - one company's odd filing must not stop the run
            cd, err = None, type(e).__name__
        for m, r in users:
            try:
                r["m"] = m.measures(cd if cd is not None else base.NoData(), asof)
            except Exception as e:  # noqa: BLE001
                r["m"], err = m.measures(base.NoData(), asof), type(e).__name__
            if err:
                r["m"]["notes"].append("accounts could not be read (%s)" % err)
    out = {}
    for m in mods:
        ctx = {"y10": y10}
        ctx["med"] = m.screen(uni[m.KEY], ctx)
        out[m.KEY] = (uni[m.KEY], ctx["med"], ctx)
    return out


def run_screen(rows, asof, y10, facts=None, mod=kan):
    """one screen on rows already chosen (tests); returns the medians used"""
    facts = facts or load_facts
    for r in rows:
        r["m"] = mod.measures(base.NoData(), asof)
        try:
            fs = facts(int(r["cik"]))
            if fs and fs.get("facts"):
                cd = CompanyData(facts_as_of(fs, asof))
                if cd.currency:
                    r["m"] = mod.measures(cd, asof)
        except Exception as e:  # noqa: BLE001 - one company's odd filing must not stop the run
            r["m"]["notes"].append("accounts could not be read (%s)" % type(e).__name__)
    return mod.screen(rows, {"y10": y10})


# ------------------------------------------------------------------------------------------------- picks
def _r(v, n=4):
    return None if v is None or isinstance(v, bool) else (v if isinstance(v, int) else round(float(v), n))


def company_row(r, mod=kan, ctx=None):
    """one company of the payload: identity, the recipe's own numbers, and each rule's flag, cell text and sentence"""
    m = r["m"]
    ctx = ctx or {}
    row = {"c": r["cik"], "t": r["tk"], "n": r["nm"], "sec": base.sector_of(r.get("sic")), "mc": _r(r["mc"], 0),
           "px": _r(r["px"], 2), "fy": m.get("fy_end")}
    row.update({k: _r(v) for k, v in mod.fields(r).items()})
    row.update({"q": _r(r.get("q"), 3), "rank": r.get("rank"), "ex": r.get("ex"), "house": bool(r.get("house")),
                "f": "".join("1" if r["f"][k] else "0" for k in mod.RULES), "v": mod.cells(r, ctx),
                "d": mod.sentences(r, ctx), "notes": m.get("notes") or []})
    return row


def picks(today=None):
    """{screen key: output} for every screen of SCREENS, written to cache/screens/out/<key>.json.gz"""
    t_start = time.time()
    PN, P = _triage()
    scans = PN.months()
    if not scans:
        raise SystemExit("No triage panel in the cache: the Triage workflow must have run (cache key tri-v1-).")
    ym = scans[-1]
    panel = PN.load(ym)
    mark = PN.load_mark() or {}
    today = today or date.today().isoformat()
    closes = mark.get("closes") if (mark.get("day") or "") > panel["d"] else None
    ys = treasury_10y(today)
    yd, y10 = y10_at(ys, today)
    mods = list(SCREENS)
    try:                                # the financial rows of v_pil; a failure stops that screen only
        ex, fgot = fin.extra(panel["d"], panel["companies"], mods)
    except Exception as e:  # noqa: BLE001
        ex, fgot = {}, None
        mods = [m for m in mods if m.KEY not in fin.KEYS]
        log("  financial rows failed (%s: %s): %s not run" % (type(e).__name__, str(e)[:80] if isinstance(e, fin.FinFailed)
                                                             else "", ", ".join(fin.KEYS)))
    res = compute(panel["companies"], closes, today, y10, mods, extra=ex)
    rps = None if os.environ.get("SCREENS_NO_REPLAY") else replay(ys, mods)
    os.makedirs(OUT, exist_ok=True)
    outs = {}
    for mod in mods:
        rows, med, ctx = res[mod.KEY]
        elig = [r for r in rows if not r["house"]]
        ps = sorted((r for r in rows if r["pass"]), key=lambda r: r["rank"])
        log("Picks [%s]: scan %s, prices %s, 10-year %.2f%% (%s); universe %d, eligible %d, pass %d" % (
            mod.KEY, panel["d"], (mark.get("day") if closes else panel["d"]), 100 * y10, yd, len(rows), len(elig), len(ps)))
        counts = {k: sum(1 for r in elig if r["f"][k]) for k in mod.RULES}
        log("  rule passes among the eligible: " + ", ".join("%s %d" % kv for kv in counts.items()))
        out = {"key": mod.KEY, "engine": mod.VERSION, "recipe": mod.RECIPE, "recipe_sha": mod.RECIPE_SHA,
               "scan": panel["d"], "price_day": mark.get("day") if closes else panel["d"], "asof": today,
               "y10": _r(y10, 5), "y10_day": yd, "n_universe": len(rows), "n_eligible": len(elig), "n_pass": len(ps),
               "rule_pass": counts, "medians": {k: _r(v) for k, v in med.items()}, "rules": mod.RULES,
               "first_formation": mod.FIRST_FORMATION, "top_n": mod.TOP_N, "top_note": mod.TOP_NOTE,
               "score": mod.SCORE, "orders": mod.ORDERS, "universe_note": mod.UNIVERSE_NOTE,
               "miss_keys": list(mod.MISS_KEYS), "diag": ctx.get("diag"), "held": getattr(mod, "PORTFOLIO_N", None),
               "companies": [company_row(r, mod, ctx) for r in rows]}
        out["replay"] = (rps or {}).get(mod.KEY)
        if mod.KEY in ex:               # counts only: how the financial rows reach the screen, by group and stage
            fl = {r["cik"] for r in base_rows(ex[mod.KEY], closes)}
            out["fin"] = {"version": fin.VERSION, "scan": panel["d"], "stages": fin.stage_counts(
                fgot, fl, {r["cik"] for r in rows}, {r["cik"] for r in rows if (r.get("f") or {}).get("sector")}),
                "panel": {g: n for g, n in fin.panel_counts(panel["companies"]).items() if n},
                "field_missing": {c: sum(1 for r in rows if (r.get("f") or {}).get("sector") and r["val"].get(c) is None)
                                  for c in mod.MISS_KEYS},
                "field": sum(1 for r in rows if (r.get("f") or {}).get("sector")), "unread": (fgot or {}).get("unread", 0)}
        write_json(os.path.join(OUT, "%s.json.gz" % mod.KEY), out)
        outs[mod.KEY] = out
    if fin.STATS["read"] or fin.STATS["built"]:
        log("Financial rows (%s): %d scan days read from the cache, %d built, %.0f s; picks and replay %.0f s" % (
            fin.VERSION, fin.STATS["read"], fin.STATS["built"], fin.STATS["seconds"], time.time() - t_start))
    if MARKS:                           # the replay's pass marks per quarter-end scan (screens/filings.py); never stops the run
        try:
            write_json(os.path.join(OUT, "marks.json.gz"), MARKS)
        except Exception as e:  # noqa: BLE001 - the comparison then has no marks; the site and the record go on
            log("  marks file not written (%s)" % type(e).__name__)
    return outs


# ------------------------------------------------------------------------------------------------- replay
def replay(ys, mods=None):
    """{screen key: replay}: every frozen screen re-run at each quarter-end scan the panel holds (about two years),
    with only the accounts filed before that day, held equal weight to the next quarter-end: open-to-open returns of
    the triage (splits, dividends, delistings), before trading costs. Descriptive for lists formed before a screen's
    first formation; from then on these are the lists of its live record."""
    mods = mods or SCREENS
    PN, P = _triage()
    scans = PN.months()
    qe = [s for s in scans if is_quarter_end(s)]
    if len(qe) < 1:
        return None
    idx = read_json(os.path.join(P.RETURNS, "index.json.gz")) or {}
    rets = {}

    def period(ym):
        if ym not in rets:
            rets[ym] = read_json(os.path.join(P.RETURNS, "%s.json.gz" % ym)) or {}
        return rets[ym]
    res = {m.KEY: {"quarters": [], "lists": {},
                   "note": "before trading costs; accounts as filed; equal weight; open to open"} for m in mods}
    for i, d in enumerate(qe):
        nxt = qe[i + 1] if i + 1 < len(qe) else None
        span = [s for s in scans if s >= d and (nxt is None or s < nxt) and period(s)]
        need = [m for m in mods if span or d >= m.LIVE_FROM]
        if not need:
            continue
        panel = PN.load(d)
        _yd, y10 = y10_at(ys, d)
        try:                            # the financial rows of v_pil at this scan; a failure leaves that screen out
            ex, _fg = fin.extra(d, panel["companies"], need)
        except Exception as e:  # noqa: BLE001
            ex = {}
            need = [m for m in need if m.KEY not in fin.KEYS]
            log("  replay %s: financial rows failed (%s): %s left out" % (d, type(e).__name__, ", ".join(fin.KEYS)))
            if not need:
                continue
        comp = compute(panel["companies"], None, d, y10, need, extra=ex)

        def held(ciks):
            if not ciks:
                return None
            tot = 0.0
            for c in ciks:
                w = 1.0
                for s in span:
                    v = period(s).get(c)
                    if v is None:
                        break
                    w *= 1 + v[0]
                tot += w
            return tot / len(ciks) - 1
        spy, ok = 1.0, bool(span)
        for s in span:
            v = (idx.get(s) or {}).get("SPY")
            if v is None:
                ok = False
                break
            spy *= 1 + v
        end = None
        if span:
            j = scans.index(span[-1])
            end = scans[j + 1] if j + 1 < len(scans) else None
        for m in need:
            rows = comp[m.KEY][0]
            MARKS.setdefault(m.KEY, {})[d] = {r["cik"]: [int(bool(r["house"])), [] if r["pass"] else
                                                          list(r.get("fails") or []), r["rank"]] for r in rows}
            out = res[m.KEY]["quarters"]
            elig = [r["cik"] for r in rows if not r["house"]]
            top = getattr(m, "PORTFOLIO_N", None)       # None: the whole list is held; n: the first n of it
            ps = [r["cik"] for r in rows if r["pass"] and (not top or r["rank"] <= top)]
            live = d >= m.LIVE_FROM
            if live:            # a list of the live record: sealed in the ledger the first time it is seen
                res[m.KEY]["lists"][d] = {"y10": _r(y10, 5), "picks": [
                    {"c": r["cik"], "t": r["tk"], "px": _r(r["px"], 2), "rank": r["rank"]}
                    for r in sorted((r for r in rows if r["pass"]), key=lambda r: r["rank"])]}
            if not span:        # the list exists, its first return does not yet
                out.append({"from": d, "to": nxt, "through": None, "complete": False, "live": True, "n": len(ps),
                            "n_elig": len(elig), "picks": None, "univ": None, "spy": None})
                log("  replay [%s] %s: %d picks, no return yet" % (m.KEY, d, len(ps)))
                continue
            out.append({"from": d, "to": nxt, "through": end, "complete": bool(nxt and end and end >= nxt),
                        "live": live, "n": len(ps), "n_elig": len(elig), "picks": _r(held(ps)),
                        "univ": _r(held(elig)), "spy": _r(spy - 1) if ok else None})
            if COUNTS_ONLY():
                log("  replay [%s] %s -> %s: %d picks of %d eligible" % (m.KEY, d, nxt or "now", len(ps), len(elig)))
            else:
                log("  replay [%s] %s -> %s: %d picks %s, eligible universe %s, SPY %s" % (
                    m.KEY, d, nxt or "now", len(ps), out[-1]["picks"], out[-1]["univ"], out[-1]["spy"]))
    return res


# ------------------------------------------------------------------------------------------------- record
def _open_ledger(path, password, old, salt):
    """(ledger or None, opened with an earlier password?)"""
    from qs.portal import Sealer
    with open(path, "rb") as f:
        blob = f.read()
    for i, pw in enumerate([password] + [o for o in old if o and o != password]):
        try:
            return Sealer(pw, salt).open(blob), bool(i)
        except Exception:  # noqa: BLE001 - not this password
            continue
    return None, False


def first_list_from(sealed, first_formation):
    """A22 item 6, for a screen that enters the ledger for the first time: the cut-off day ('YYYY-MM-24') from which
    its quarter-end lists are sealed. sealed: the scan days of every formation the ledger held when this run opened
    it (any screen); first_formation: the screen's own first formation (its module's constant). A screen that starts
    before the lists of a quarter-end are sealed (or in the same run) forms its first list there; one that starts
    after forms it at the next quarter-end after the last one sealed. Pure function: no ledger, no clock."""
    q = (first_formation or "9999-99")[:7]
    later = sorted(s[:7] for s in sealed or () if s and s[:7] >= q)
    if later:
        y, m = int(later[-1][:4]), int(later[-1][5:7]) + 3
        q = "%04d-%02d" % (y + (m > 12), m - 12 if m > 12 else m)
    return q + "-24"


def record(outs, password, rec_dir, old=()):
    """The sealed ledger (branch screens-record), per screen two parts, both append-only:
    'snapshots': the list as shown on the first run that saw each scan day (to report what changed);
    'formations': the live record: the frozen screen at each quarter-end from its first formation on, with only the
    accounts filed by that day (the same list the replay table measures), sealed the first time it is seen and never
    rewritten afterwards. old: earlier passwords to try, so that a new site password carries the ledger over.
    outs: {screen key: output of picks()}. Returns {screen key: summary without company names}."""
    from qs.portal import Sealer
    path = os.path.join(rec_dir, "ledger.bin")
    salt = os.path.join(DATA, "site_salt.json")
    led = {"v": 3, "screens": {}}
    dirty = False
    if os.path.exists(path):
        got, bridged = _open_ledger(path, password, old, salt)
        if got is None:     # no password opens it: keep the old file, start a new ledger
            os.replace(path, os.path.join(rec_dir, "ledger_before_%s.bin" % date.today().isoformat()))
            log("  record: the old ledger does not open with this password; kept aside, new ledger started")
        else:
            if bridged:
                dirty = True
                log("  record: ledger opened with the earlier password; sealed again with the new one")
            if "screens" not in got:        # ledger of screens-1.0.x: one screen at the top level
                got = {"v": 3, "screens": {"kan": {"recipe": got.get("screen"), "recipe_sha": got.get("recipe_sha"),
                                                   "snapshots": got.get("snapshots") or [],
                                                   "formations": got.get("formations") or []}}}
                dirty = True
                log("  record: ledger moved to the per-screen layout")
            led = got
    summary = {}
    sealed0 = sorted({f["scan"] for x in led["screens"].values() for f in x.get("formations") or []})
    for key, out in outs.items():
        if not out:
            continue
        if key not in led["screens"] and sealed0:      # a screen new to a ledger that holds lists (A22 item 6)
            led["screens"][key] = {"recipe": out["recipe"], "recipe_sha": out["recipe_sha"], "snapshots": [],
                                   "formations": [], "first_list_from": first_list_from(sealed0, out.get("first_formation"))}
            log("  record [%s]: new to the ledger; lists sealed from %s on" % (key, led["screens"][key]["first_list_from"]))
        L = led["screens"].setdefault(key, {"recipe": out["recipe"], "recipe_sha": out["recipe_sha"],
                                            "snapshots": [], "formations": []})
        # snapshots written before screens-1.2.1 carry no recipe hash: they belong to the first recipe on record
        first_sha = ((L.get("earlier") or [{}])[0].get("recipe_sha")) or L.get("recipe_sha")
        sha_of = lambda x: x.get("recipe_sha") or first_sha                     # noqa: E731
        if L.get("recipe_sha") != out["recipe_sha"]:    # the rules changed: a new version under the same key
            # (a version number is part of the hash, so the rules cannot come back to an earlier hash)
            was = L.get("recipe_sha")
            n_s = sum(1 for x in L["snapshots"] if sha_of(x) == was)
            n_f = sum(1 for x in L["formations"] if sha_of(x) == was)
            L.setdefault("earlier", []).append({"recipe": L.get("recipe"), "recipe_sha": was, "until": out["asof"],
                                                "snapshots": n_s, "formations": n_f})
            log("  record [%s]: the rules changed (%s -> %s); the %d snapshots and %d formations of the earlier rules "
                "stay in the ledger under their own name" % (key, L.get("recipe"), out["recipe"], n_s, n_f))
            L["recipe"], L["recipe_sha"] = out["recipe"], out["recipe_sha"]
            dirty = True
        scan = out["scan"]
        prev = L["snapshots"][-1] if L["snapshots"] else None
        snap = {"scan": scan, "written": out["asof"], "engine": out["engine"], "y10": out["y10"],
                "recipe_sha": out["recipe_sha"],
                "picks": [{"c": r["c"], "t": r["t"], "px": r["px"], "rank": r["rank"]}
                          for r in sorted((r for r in out["companies"] if r["rank"]), key=lambda r: r["rank"])]}

        held = out.get("held")              # None: the whole list is the portfolio; n: its first n

        def diff(old_snap, snap=snap, held=held):
            top = lambda x: [p for p in x["picks"] if not held or p["rank"] <= held]      # noqa: E731
            a, b = {p["c"]: p["t"] for p in top(old_snap)}, {p["c"]: p["t"] for p in top(snap)}
            return {"since": old_snap["scan"], "new": sorted(b[c] for c in b if c not in a),
                    "dropped": sorted(a[c] for c in a if c not in b)}
        changed = None
        same = lambda x: sha_of(x) == out["recipe_sha"]                           # noqa: E731
        if not prev or prev["scan"] != scan or not same(prev):
            changed = diff(prev) if (prev and same(prev)) else None     # no comparison across a change of the rules
            L["snapshots"].append(snap)
            dirty = True
            log("  record [%s]: snapshot %s, %d picks; ledger holds %d" % (key, scan, len(snap["picks"]), len(L["snapshots"])))
        elif len(L["snapshots"]) > 1 and same(L["snapshots"][-2]):
            changed = diff(L["snapshots"][-2])
        have = {f["scan"] for f in L["formations"]}
        live_from = out.get("first_formation") or "9999"
        live_from = L.get("first_list_from") or live_from[:8] + "24"     # kept in the ledger for a screen added late
        for d, lst in sorted(((out.get("replay") or {}).get("lists") or {}).items()):
            if d >= live_from and d not in have:
                form = {"scan": d, "sealed": out["asof"], "engine": out["engine"], "y10": lst["y10"],
                        "recipe_sha": out["recipe_sha"], "picks": lst["picks"]}
                if held:                    # the paper portfolio is the first `held` of the sealed list
                    form["held"] = held
                L["formations"].append(form)
                dirty = True
                log("  record [%s]: FORMATION %s sealed, %d picks; the live record holds %d" % (
                    key, d, len(lst["picks"]), len(L["formations"])))
        summary[key] = {"changes": changed,
                        "snapshots": [{"scan": x["scan"], "n": len(x["picks"])} for x in L["snapshots"] if same(x)],
                        "earlier": [{"recipe": e["recipe"], "until": e["until"], "snapshots": e["snapshots"],
                                     "formations": e["formations"]} for e in L.get("earlier") or []],
                        "formations": [{"scan": x["scan"], "sealed": x["sealed"], "n": len(x["picks"])}
                                       for x in L["formations"] if same(x)]}
        if L.get("first_list_from"):
            summary[key]["first_list_from"] = L["first_list_from"]
    if dirty:
        os.makedirs(rec_dir, exist_ok=True)
        with open(path, "wb") as f:
            f.write(Sealer(password, salt).seal(led))
    return summary


# ------------------------------------------------------------------------------------------------- site data
LIVE_KEYS = ("engine", "scan", "price_day", "asof", "y10", "y10_day", "n_universe", "n_eligible", "n_pass", "rule_pass",
             "medians", "rules", "first_formation", "top_n", "top_note", "score", "orders", "universe_note", "companies")


def _quarters(out, rec):
    """The replay quarters of one screen. With a ledger summary, a quarter counts as live record only when the ledger
    holds a list of that day sealed under the screen's current rules: after a change of the rules, the lists sealed
    under the earlier rules are not the record of the new ones."""
    qs = (out.get("replay") or {}).get("quarters") or []
    if not rec:
        return qs
    have = {f["scan"] for f in rec.get("formations") or []}
    return [dict(q, live=bool(q.get("live") and q["from"] in have)) for q in qs]


def site_data(outs, recs=None):
    """the site's payload: the wording of screens/data/criteria.json, the back-test statistics of history.json, and
    for every screen that ran its picks, replay and record summary"""
    crit = json.load(open(os.path.join(DATA, "criteria.json"), encoding="utf-8"))
    hist = json.load(open(os.path.join(DATA, "history.json"), encoding="utf-8"))
    d = {"version": VERSION, "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
         "order": list(crit["order"]), "screens": {}, "about": crit["about"]}
    for key in d["order"]:
        s = dict(crit["screens"][key])
        s["history"] = hist.get(key)
        out = (outs or {}).get(key)
        if out:
            live = {k: out.get(k) for k in LIVE_KEYS}
            by = {r["id"]: r for r in s["rules"]}
            live["cols"] = [{"id": i, "h": by[i].get("col") or by[i]["title"], "s": by[i].get("col_sub") or "",
                             "grp": by[i].get("group") or "", "phone": bool(by[i].get("phone"))} for i in out["rules"]]
            rp = out.get("replay")
            live["replay"] = {"quarters": _quarters(out, (recs or {}).get(key)), "note": rp.get("note")} if rp else None
            fl = ((recs or {}).get(key) or {}).get("first_list_from")
            if fl:                      # a screen added after lists were sealed: its own first formation (A22 item 6)
                y, m = int(fl[:4]), int(fl[5:7])
                live["first_formation"] = s["first_formation"] = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)).isoformat()
            s["live"] = live
            s["record"] = (recs or {}).get(key)
        d["screens"][key] = s
    return d


def status():
    """Counts only (no company): the text of branch screens-status."""
    pc = lambda v: "n/a" if v is None else "%+.1f%%" % (100 * v)   # noqa: E731
    rec = read_json(os.path.join(OUT, "record.json")) or {}
    L = ["SCREEN SKIPPED - %s" % x for x in ver.SKIPPED + verx.SKIPPED]
    for mod in SCREENS:
        out = read_json(os.path.join(OUT, "%s.json.gz" % mod.KEY))
        if not out:
            L += ["## %s: no picks output in this run" % mod.KEY, ""]
            continue
        L += ["## %s (%s, recipe %s)" % (mod.KEY, out["engine"], out["recipe"]),
              "scan %s, prices %s, accounts as of %s, 10-year Treasury %.2f%% (%s)" % (
                  out["scan"], out["price_day"], out["asof"], 100 * out["y10"], out["y10_day"]),
              "universe %d, eligible %d, pass all rules %d" % (out["n_universe"], out["n_eligible"], out["n_pass"]),
              "passes by rule (of the eligible): " + ", ".join("%s %d" % kv for kv in out["rule_pass"].items()),
              "medians: " + ", ".join("%s %s" % (k, v) for k, v in out["medians"].items())]
        el = [c for c in out["companies"] if not c["house"]]
        miss = {k: sum(1 for c in el if c.get(k) is None) for k in out.get("miss_keys") or []}
        for k, v in (out.get("diag") or {}).items():
            L.append("%s: %s" % (k.replace("_", " "), ", ".join("%s %s" % kv for kv in v.items()) if isinstance(v, dict) else v))
        fn = out.get("fin")
        if fn:                          # counts only: the financial rows of screens/fin.py by group and stage
            L.append("financial rows (%s, scan %s), by group: %s" % (fn["version"], fn["scan"], "; ".join(
                "%s: %s" % (g, ", ".join("%s %d" % (fin.STAGE_TEXT[k], v) for k, v in st.items()))
                for g, st in fn["stages"].items())))
            L.append("inside the field %d; missing figure (fails) inside the field: %s; could not be read: %d" % (
                fn.get("field", 0), ", ".join("%s %d" % kv for kv in (fn.get("field_missing") or {}).items()),
                fn.get("unread", 0)))
            L.append("financial companies already in the panel, by group: " + (
                "; ".join("%s %d" % kv for kv in fn["panel"].items()) or "none"))
        L += ["not measurable among the eligible: " + ", ".join("%s %d" % kv for kv in miss.items()) + "; with every figure %d" % sum(
                  1 for c in el if all(c.get(k) is not None for k in out.get("miss_keys") or [])),
              "data notes: %d companies" % sum(1 for c in el if c.get("notes")), "", "### Replay (quarter-end lists)"]
        for q in _quarters(out, rec.get(mod.KEY)):
            L.append("- %s -> %s%s: %d picks of %d eligible%s" % (
                q["from"], q["to"] or q["through"] or "no return yet", " (live record)" if q.get("live") else "", q["n"],
                q["n_elig"], "" if COUNTS_ONLY() else "; list %s, eligible universe %s, SPY %s" % (
                    pc(q["picks"]), pc(q["univ"]), pc(q["spy"]))))
        r = rec.get(mod.KEY)
        if r:
            L += ["", "### Sealed record", "snapshots %d (latest %s), formations %d%s" % (
                len(r["snapshots"]), r["snapshots"][-1]["scan"] if r["snapshots"] else "none", len(r["formations"]),
                (": " + ", ".join(f["scan"] for f in r["formations"])) if r["formations"] else "")]
            for e in r.get("earlier") or []:          # the record of rules that were replaced stays visible
                L.append("earlier rules %s, replaced %s: %d snapshots, %d formations (kept in the ledger)" % (
                    e["recipe"], e["until"], e["snapshots"], e["formations"]))
        L.append("")
    return "\n".join(L) if L else "No picks output in this run."


def main(argv):
    step = argv[1] if len(argv) > 1 else "all"
    pw = os.environ.get("SCREENS_PASSWORD") or ""
    if step == "status":
        print(status())
        return
    if step == "feed":                  # the sealed feed (A22 item 8): reads the outputs, computes nothing new here
        from . import feed
        sys.exit(feed.main(argv[2:]))
    if step in ("picks", "all"):
        outs = picks()
    else:
        outs = {m.KEY: read_json(os.path.join(OUT, "%s.json.gz" % m.KEY)) for m in SCREENS}
    if step in ("site", "all"):
        from . import site
        recs = None
        rd = os.environ.get("SCREENS_RECORD_DIR")
        if rd and pw and any(outs.values()):
            recs = record(outs, pw, rd, old=[os.environ.get("SCREENS_PASSWORD_OLD") or ""])
            write_json(os.path.join(OUT, "record.json"), recs)
        site.build(site_data(outs, recs), pw, allow_plain=bool(os.environ.get("SCREENS_PLAIN")))


if __name__ == "__main__":
    main(sys.argv)
