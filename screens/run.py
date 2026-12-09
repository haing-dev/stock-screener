"""Investor screens, live side: today's picks, the as-filed replay of the last two years, the sealed record, the site.

  python -m screens.run picks     latest picks from the triage cache (panel + SEC facts as filed) -> cache/screens/out
  python -m screens.run site      build screens_site/ (encrypted with SCREENS_PASSWORD) from the latest output
  python -m screens.run all       both, and the sealed record when SCREENS_RECORD_DIR is set
  python -m screens.run status    counts of the last run (no company names): the text of branch screens-status

Inputs (public data only): the Triage workflow's cache (cache/tri/panel/<scan day>.json.gz: US companies with price,
market value and SIC code; cache/bt/facts/<cik>.json.gz: SEC XBRL facts with filing dates; cache/tri/returns: returns
between scan days; cache/tri/mark.json.gz: latest closes), the 10-year Treasury yield (FRED DGS10, public CSV), and the
statistics of the registered WRDS runs in screens/data/history.json. Rules: screens/kan.py (frozen recipe).
"""
import csv
import io
import json
import os
import sys
import time
from datetime import date, datetime, timezone

from qs.backtest_support import read_json, write_json
from qs.config import CACHE_DIR, ROOT
from qs.extract import CompanyData
from qs.pit import facts_as_of

from . import kan

VERSION = "screens-1.0.1"
OUT = os.path.join(CACHE_DIR, "screens", "out")
DATA = os.path.join(ROOT, "screens", "data")
# The recipe's universe is the 1,500 largest US stocks less the house exclusions (banks, insurers, real estate,
# biotech): 1,182 companies a quarter on average in the WRDS back-test (75,658 eligible stock-quarters / 64). The
# triage panel leaves out most of those excluded industries (it never screens them), so "the 1,500 largest" cannot be
# counted there; the size cut-off is set on the eligible side instead: the N_ELIGIBLE largest companies outside the
# house exclusions (CORRECTIONS_2026-12-08.md section 6; fixed 2026-12-09, before the first formation).
N_ELIGIBLE, MIN_PRICE, MIN_ADV = 1180, 5.0, 2e6
FIRST_FORMATION = "2026-12-31"          # CORRECTIONS_2026-12-08.md section 4: the live record starts here
LIVE_FROM = "2026-12-24"                # the first scan day that can be that quarter-end (last trading day on or before)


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


def universe(companies, closes=None):
    """The N_ELIGIBLE largest US companies outside the house exclusions (price of $5 or more, $2m or more traded a
    day), plus the house-excluded companies of the panel that are larger than the last of them (shown as outside
    the screen). closes ({symbol: close}): move price and market value to a later close (skipped beyond 2x)."""
    rows = []
    for c, rec in (companies or {}).items():
        mc, px = rec.get("mc"), rec.get("px")
        if not mc or not px or px < MIN_PRICE or (rec.get("adv") or 0) < MIN_ADV:
            continue
        px2 = (closes or {}).get(rec.get("sym") or "")
        if px2 and 0.5 <= px2 / px <= 2.0:
            mc, px = mc * px2 / px, px2
        rows.append({"cik": str(c), "tk": rec.get("tk"), "nm": rec.get("nm"), "sic": rec.get("sic"), "mc": mc, "px": px})
    rows.sort(key=lambda r: (-r["mc"], r["cik"]))
    out, n = [], 0
    for r in rows:
        if n >= N_ELIGIBLE:
            break
        out.append(r)
        n += 0 if kan.exclusion(r.get("sic"))[0] else 1
    return out


def run_screen(rows, asof, y10, facts=load_facts):
    """measures as known on `asof` + the screen; returns the medians used"""
    for r in rows:
        r["m"] = kan.measures(_NoData(), asof)
        try:
            fs = facts(int(r["cik"]))
            if fs and fs.get("facts"):
                cd = CompanyData(facts_as_of(fs, asof))
                if cd.currency:
                    r["m"] = kan.measures(cd, asof)
        except Exception as e:  # noqa: BLE001 - one company's odd filing must not stop the run
            r["m"]["notes"].append("accounts could not be read (%s)" % type(e).__name__)
    return kan.screen(rows, y10)


class _NoData:
    share_ratios, label_end = {}, {}

    def latest_fy(self):
        return None


# ------------------------------------------------------------------------------------------------- picks
def _r(v, n=4):
    return None if v is None else round(float(v), n)


def company_row(r):
    m = r["m"]
    return {"c": r["cik"], "t": r["tk"], "n": r["nm"], "sec": kan.sector_of(r.get("sic")), "mc": _r(r["mc"], 0),
            "px": _r(r["px"], 2), "fy": m["fy_end"], "yrs": m["yrs"], "loss": m["loss"], "g_rev": _r(m["g_rev"]),
            "g_eps": _r(m["g_eps"]), "d_opm": _r(m["d_opm"]), "capex": _r(m["capex"]), "fcfy": _r(r.get("fcfy")),
            "gap": _r(r.get("gap")), "acq": _r(m["acq"], 3), "acq_prev": _r(m["acq_prev"], 3), "q": _r(r.get("q"), 3),
            "rank": r.get("rank"), "ex": r.get("ex"), "house": bool(r.get("house")),
            "f": "".join("1" if r["f"][k] else "0" for k in kan.RULES), "notes": m["notes"]}


def picks(today=None):
    PN, P = _triage()
    scans = PN.months()
    if not scans:
        raise SystemExit("No triage panel in the cache: the Triage workflow must have run (cache key tri-v1-).")
    ym = scans[-1]
    panel = PN.load(ym)
    mark = PN.load_mark() or {}
    today = today or date.today().isoformat()
    closes = mark.get("closes") if (mark.get("day") or "") > panel["d"] else None
    rows = universe(panel["companies"], closes)
    ys = treasury_10y(today)
    yd, y10 = y10_at(ys, today)
    med = run_screen(rows, today, y10)
    elig = [r for r in rows if not r["house"]]
    ps = sorted((r for r in rows if r["pass"]), key=lambda r: r["rank"])
    log("Picks: scan %s, prices %s, 10-year %.2f%% (%s); universe %d, eligible %d, pass %d" % (
        panel["d"], (mark.get("day") if closes else panel["d"]), 100 * y10, yd, len(rows), len(elig), len(ps)))
    counts = {k: sum(1 for r in elig if r["f"][k]) for k in kan.RULES}
    log("  rule passes among the eligible: " + ", ".join("%s %d" % kv for kv in counts.items()))
    out = {"engine": kan.VERSION, "recipe": kan.RECIPE, "recipe_sha": kan.RECIPE_SHA, "scan": panel["d"],
           "price_day": mark.get("day") if closes else panel["d"], "asof": today, "y10": _r(y10, 5), "y10_day": yd,
           "n_universe": len(rows), "n_eligible": len(elig), "n_pass": len(ps), "rule_pass": counts,
           "medians": {k: _r(v) for k, v in med.items()}, "rules": kan.RULES,
           "companies": [company_row(r) for r in rows]}
    out["replay"] = replay(ys)
    os.makedirs(OUT, exist_ok=True)
    write_json(os.path.join(OUT, "kan.json.gz"), out)
    return out


# ------------------------------------------------------------------------------------------------- replay
def replay(ys):
    """The frozen screen re-run at every quarter-end scan the panel holds (about two years), with only the accounts
    filed before that day, held equal weight to the next quarter-end: open-to-open returns of the triage (splits,
    dividends, delistings), before trading costs. Descriptive: the recipe was frozen on 2026-12-08."""
    PN, P = _triage()
    scans = PN.months()
    qe = [s for s in scans if is_quarter_end(s)]
    if len(qe) < 1:
        return None
    lists = {}
    idx = read_json(os.path.join(P.RETURNS, "index.json.gz")) or {}
    rets = {}

    def period(ym):
        if ym not in rets:
            rets[ym] = read_json(os.path.join(P.RETURNS, "%s.json.gz" % ym)) or {}
        return rets[ym]
    out = []
    for i, d in enumerate(qe):
        nxt = qe[i + 1] if i + 1 < len(qe) else None
        span = [s for s in scans if s >= d and (nxt is None or s < nxt) and period(s)]
        if not span and d < LIVE_FROM:
            continue
        panel = PN.load(d)
        rows = universe(panel["companies"])
        _yd, y10 = y10_at(ys, d)
        run_screen(rows, d, y10)
        elig = [r["cik"] for r in rows if not r["house"]]
        ps = [r["cik"] for r in rows if r["pass"]]
        if d >= LIVE_FROM:      # a list of the live record: sealed in the ledger the first time it is seen
            lists[d] = {"y10": _r(y10, 5), "picks": [{"c": r["cik"], "t": r["tk"], "px": _r(r["px"], 2), "rank": r["rank"]}
                                                     for r in sorted((r for r in rows if r["pass"]), key=lambda r: r["rank"])]}
        if not span:            # the list exists, its first return does not yet
            out.append({"from": d, "to": nxt, "through": None, "complete": False, "live": True, "n": len(ps),
                        "n_elig": len(elig), "picks": None, "univ": None, "spy": None})
            log("  replay %s: %d picks, no return yet" % (d, len(ps)))
            continue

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
        spy = 1.0
        ok = True
        for s in span:
            v = (idx.get(s) or {}).get("SPY")
            if v is None:
                ok = False
                break
            spy *= 1 + v
        last = span[-1]
        j = scans.index(last)
        end = scans[j + 1] if j + 1 < len(scans) else None
        out.append({"from": d, "to": nxt, "through": end, "complete": bool(nxt and end and end >= nxt),
                    "live": d >= LIVE_FROM, "n": len(ps), "n_elig": len(elig), "picks": _r(held(ps)), "univ": _r(held(elig)),
                    "spy": _r(spy - 1) if ok else None})
        log("  replay %s -> %s: %d picks %s, eligible universe %s, SPY %s" % (
            d, nxt or "now", len(ps), out[-1]["picks"], out[-1]["univ"], out[-1]["spy"]))
    return {"quarters": out, "lists": lists, "note": "before trading costs; accounts as filed; equal weight; open to open"}


# ------------------------------------------------------------------------------------------------- record
def record(out, password, rec_dir, old=()):
    """The sealed ledger (branch screens-record), two parts, both append-only:
    'snapshots': the list as shown on the first run that saw each scan day (to report what changed);
    'formations': the live record: the frozen screen at each quarter-end from FIRST_FORMATION on, with only the
    accounts filed by that day (the same list the replay table measures), sealed the first time it is seen and never
    rewritten afterwards. old: earlier passwords to try, so that a new site password carries the ledger over."""
    from qs.portal import Sealer
    path = os.path.join(rec_dir, "ledger.bin")
    salt = os.path.join(DATA, "site_salt.json")
    sealer = Sealer(password, salt)
    led = {"v": 2, "screen": kan.RECIPE, "recipe_sha": kan.RECIPE_SHA, "snapshots": [], "formations": []}
    dirty = False
    if os.path.exists(path):
        with open(path, "rb") as f:
            blob = f.read()
        got = None
        for i, pw in enumerate([password] + [o for o in old if o and o != password]):
            try:
                got = Sealer(pw, salt).open(blob)
            except Exception:  # noqa: BLE001 - not this password
                continue
            if i:
                dirty = True
                log("  record: ledger opened with the earlier password; sealed again with the new one")
            break
        if got is None:     # no password opens it: keep the old file, start a new ledger
            os.replace(path, os.path.join(rec_dir, "ledger_before_%s.bin" % date.today().isoformat()))
            log("  record: the old ledger does not open with this password; kept aside, new ledger started")
        else:
            led = got
            led.setdefault("formations", [])
    scan = out["scan"]
    prev = led["snapshots"][-1] if led["snapshots"] else None
    snap = {"scan": scan, "written": out["asof"], "engine": out["engine"], "y10": out["y10"],
            "picks": [{"c": r["c"], "t": r["t"], "px": r["px"], "rank": r["rank"]}
                      for r in sorted((r for r in out["companies"] if r["rank"]), key=lambda r: r["rank"])]}

    def diff(old):
        a, b = {p["c"]: p["t"] for p in old["picks"]}, {p["c"]: p["t"] for p in snap["picks"]}
        return {"since": old["scan"], "new": sorted(b[c] for c in b if c not in a),
                "dropped": sorted(a[c] for c in a if c not in b)}
    changed = None
    if not prev or prev["scan"] != scan:
        changed = diff(prev) if prev else None
        led["snapshots"].append(snap)
        dirty = True
        log("  record: snapshot %s, %d picks; ledger holds %d" % (scan, len(snap["picks"]), len(led["snapshots"])))
    elif len(led["snapshots"]) > 1:
        changed = diff(led["snapshots"][-2])
    have = {f["scan"] for f in led["formations"]}
    for d, lst in sorted(((out.get("replay") or {}).get("lists") or {}).items()):
        if d >= LIVE_FROM and d not in have:
            led["formations"].append({"scan": d, "sealed": out["asof"], "engine": out["engine"], "y10": lst["y10"],
                                      "recipe_sha": kan.RECIPE_SHA, "picks": lst["picks"]})
            dirty = True
            log("  record: FORMATION %s sealed, %d picks; the live record holds %d" % (d, len(lst["picks"]),
                                                                                     len(led["formations"])))
    if dirty:
        os.makedirs(rec_dir, exist_ok=True)
        with open(path, "wb") as f:
            f.write(sealer.seal(led))
    return {"changes": changed, "snapshots": [{"scan": x["scan"], "n": len(x["picks"])} for x in led["snapshots"]],
            "formations": [{"scan": x["scan"], "sealed": x["sealed"], "n": len(x["picks"])} for x in led["formations"]]}


# ------------------------------------------------------------------------------------------------- site data
def site_data(kan_out, rec=None):
    crit = json.load(open(os.path.join(DATA, "criteria.json"), encoding="utf-8"))
    hist = json.load(open(os.path.join(DATA, "history.json"), encoding="utf-8"))
    d = {"version": VERSION, "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
         "first_formation": FIRST_FORMATION, "order": ["kan", "nyg"], "screens": {}, "about": crit["about"]}
    for key in d["order"]:
        s = dict(crit["screens"][key])
        s["history"] = hist.get(key)
        if key == "kan" and kan_out:
            s["live"] = {k: kan_out[k] for k in ("engine", "scan", "price_day", "asof", "y10", "y10_day", "n_universe",
                                                 "n_eligible", "n_pass", "rule_pass", "medians", "rules", "companies")}
            rp = kan_out.get("replay")
            s["live"]["replay"] = {"quarters": rp["quarters"], "note": rp.get("note")} if rp else None
            s["record"] = rec
        d["screens"][key] = s
    return d


def status():
    """Counts only (no company): the text of branch screens-status."""
    out = read_json(os.path.join(OUT, "kan.json.gz"))
    if not out:
        return "No picks output in this run."
    pc = lambda v: "n/a" if v is None else "%+.1f%%" % (100 * v)   # noqa: E731
    L = ["## Steady compounders (%s, recipe %s)" % (out["engine"], out["recipe"]),
         "scan %s, prices %s, accounts as of %s, 10-year Treasury %.2f%% (%s)" % (
             out["scan"], out["price_day"], out["asof"], 100 * out["y10"], out["y10_day"]),
         "universe %d, eligible %d, pass all rules %d" % (out["n_universe"], out["n_eligible"], out["n_pass"]),
         "passes by rule (of the eligible): " + ", ".join("%s %d" % kv for kv in out["rule_pass"].items()),
         "medians: " + ", ".join("%s %s" % (k, v) for k, v in out["medians"].items())]
    el = [c for c in out["companies"] if not c["house"]]
    miss = {k: sum(1 for c in el if c.get(k) is None) for k in ("fy", "g_rev", "g_eps", "d_opm", "capex", "fcfy", "acq")}
    L += ["not measurable among the eligible: " + ", ".join("%s %d" % kv for kv in miss.items()),
          "data notes: %d companies" % sum(1 for c in el if c.get("notes")), "", "### Replay (quarter-end lists)"]
    for q in (out.get("replay") or {}).get("quarters") or []:
        L.append("- %s -> %s%s: %d picks of %d eligible; list %s, eligible universe %s, SPY %s" % (
            q["from"], q["to"] or q["through"] or "no return yet", " (live record)" if q.get("live") else "", q["n"],
            q["n_elig"], pc(q["picks"]), pc(q["univ"]), pc(q["spy"])))
    rec = read_json(os.path.join(OUT, "record.json"))
    if rec:
        L += ["", "### Sealed record", "snapshots %d (latest %s), formations %d%s" % (
            len(rec["snapshots"]), rec["snapshots"][-1]["scan"] if rec["snapshots"] else "none", len(rec["formations"]),
            (": " + ", ".join(f["scan"] for f in rec["formations"])) if rec["formations"] else "")]
    return "\n".join(L)


def main(argv):
    step = argv[1] if len(argv) > 1 else "all"
    pw = os.environ.get("SCREENS_PASSWORD") or ""
    if step == "status":
        print(status())
        return
    if step in ("picks", "all"):
        out = picks()
    else:
        out = read_json(os.path.join(OUT, "kan.json.gz"))
    if step in ("site", "all"):
        from . import site
        rec = None
        rd = os.environ.get("SCREENS_RECORD_DIR")
        if rd and pw and out:
            rec = record(out, pw, rd, old=[os.environ.get("SCREENS_PASSWORD_OLD") or ""])
            write_json(os.path.join(OUT, "record.json"), rec)
        site.build(site_data(out, rec), pw, allow_plain=bool(os.environ.get("SCREENS_PLAIN")))


if __name__ == "__main__":
    main(sys.argv)
