"""Build the macro book site (gm/CHANGES.md "Site export (descriptive, after the spent holdout)", item 5).

Reads gm/site_data/series.csv (monthly net returns in excess of cash, k = 1; from the PC job gm_site_export_v1 via
tools/bbgq/site_series_from_report.py) and gm/site_data/strategies.json (the strategy register), computes the page's
descriptive statistics, and writes macro_book_site/:
  index.html             the paper (site v3: rules, the metrics they track, each rule's record and decisions, why)
  episodes.html          the 14 episodes with macro context (the middle part of site v2); same data file and password
  record.html            the technical record (the page of site v1); same data file and password
  data/data.bin          gzip + AES-256-GCM of the payload, key = PBKDF2-SHA256(password, salt, 250,000) (qs.portal.Sealer)
  data/keyinfo.json      salt, iterations, and an encrypted {"ok": true} check blob
  wrangler.jsonc         Cloudflare Worker "macro-book" (static assets), .assetsignore, _headers, robots.txt
Refuses to write unencrypted data unless preview=True (local preview only; never published). Outside preview the CSV
must be the PC job's real export (verify_export: shape + cell-for-cell equal to the committed report's SERIES lines).

Site v5 (gm/CHANGES.md "Strategy record ...", item 10, 2026-12-06): book / trend / carry / value / econ / watch.html =
one screen per strategy (gm_site/web/page_strategy.html + strategy.js) with the earlier write-up collapsed under it;
portfolio.html forwards to book.html. The monitor's pages (another track) are composed here, never written here:
  board.html (index.html before site v6) <- gm_site/web/monitor/home.html, situations.html <- .../situations.html, time-machine.html <-
  .../time-machine.html or .../timemachine.html, track-record.html <- .../track-record.html or .../record.html, each
  with gm_site/web/monitor/monitor.js inlined; the page key (body data-page) = the fragment's file stem (home,
  situations, time-machine | timemachine, track-record | record); pages.js calls renderMonitor(page) if monitor.js
  defines it (monitor.js may also replace renderPage / drawAll itself); its data = D.monitor = {file stem: JSON} of
  macro/site_data/monitor/*.json, inside the encrypted payload.
  Without a fragment: Home = a short strategies page, the others a plain "being built" page.
Site v6 (gm_site-6.0.0, MONITOR_PROTOCOL.md part 3, 3.11 step 5): index.html = the macro views page (web/views.html +
web/views.js; data D.views from gm_site/views.py, which checks every claim against macro/site_data/views/views.json and
the replay it was built from, and stops the build with ViewsError if one disagrees).
The live record enters as D.live (gm_site/live.py: live_returns.csv, live_lines.json, live_health.json, live_week.json,
copied in by the site workflow; all optional).

Statistics (closed in the entry, item 5): Sharpe = mean / sd (ddof 1) x sqrt 12; annual return = mean x 12; volatility =
sd x sqrt 12; worst fall = compounded index from 1 at the period start, the start counted as a peak; alpha vs S&P = 12 x
the OLS intercept of the strategy's monthly excess return on the S&P's (eq_us_spx), t = Newey-West (Bartlett, 6 lags);
beta = the OLS slope; correlation = Pearson; rolling = 36-month windows with all 36 months present. Descriptive only.
"""
import base64
import csv
import gzip
import hashlib
import json
import math
import os
import shutil
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SERIES = os.path.join(REPO, "gm", "site_data", "series.csv")
STRATEGIES = os.path.join(REPO, "gm", "site_data", "strategies.json")
REPAIRS = os.path.join(REPO, "gm", "site_data", "repairs.json")
REPAIRS_PC = os.path.join(REPO, "gm", "site_data", "repairs_pc.json")   # tools/gm_repairs/pc_results.py (PC job gm_repairs_v1)   # tools/gm_repairs/reread.py (TESTING_PROTOCOL 7.14)
REPAIRS_PC2 = os.path.join(REPO, "gm", "site_data", "repairs_pc2.json")  # tools/gm_repairs/pc_results2.py (gm_repairs_v2)
SALT_PATH = os.path.join(REPO, "data", "gm_site_salt.json")
BASE = os.path.join(HERE, "web", "base.html")              # site v4: shared head, lock, navigation and script
# site v5 (gm/CHANGES.md "Strategy record ...", item 10): one screen per strategy, the write-up collapsed under it; the
# monitor's pages (another track) composed from gm_site/web/monitor/ when they exist.
STRATEGY_PAGES = (("book.html", "book", "page_home.html"), ("trend.html", "trend", "page_rule.html"),
                  ("carry.html", "carry", "page_rule.html"), ("value.html", "value", "page_rule.html"),
                  ("econ.html", "econ", "page_rule.html"), ("watch.html", "watch", None))
MONITOR_PAGES = (("board.html", "home", "Board"), ("situations.html", "situations", "Situations"),
                 ("time-machine.html", "time-machine", "Time machine"), ("track-record.html", "track-record", "Track record"))
MONITOR_WEB = os.path.join(HERE, "web", "monitor")       # owned by the monitor track: <key>.html + monitor.js
LSEG_ENC = os.path.join(REPO, "macro", "site_data", "monitor", "lseg_buckets.enc")   # monitor-1.0.1 check M5 (sealed)
# check M1: the monitor track first named two fragments timemachine.html and record.html; both spellings are read
MONITOR_ALT = {"time-machine": ("time-machine", "timemachine"), "track-record": ("track-record", "record"),
               "home": ("home",), "situations": ("situations",)}
PAGES = tuple((n, "strategy", r) for n, r, _f in STRATEGY_PAGES) + tuple((n, k, "") for n, k, _t in MONITOR_PAGES) + \
    (("index.html", "views", ""),)
# site v6 (gm_site-6.0.0; MONITOR_PROTOCOL.md part 3, 3.11 step 5): the home page is the macro views page
# (web/views.html + web/views.js, data D.views from gm_site/views.py); the monitor's own home moves to board.html.
VIEWS_HTML = os.path.join(HERE, "web", "views.html")
VIEWS_JS = os.path.join(HERE, "web", "views.js")
ETF_MAP = os.path.join(REPO, "gm", "site_data", "etf_map.csv")                # site v4 item 4
TREND_COMPARE = os.path.join(REPO, "gm", "site_data", "trend_compare.json")   # site v4 item 3
RECORD = os.path.join(HERE, "web", "record.html")           # the technical record (the page of site v1)
EPISODES = os.path.join(HERE, "web", "episodes.html")       # the 14 episodes (the middle part of site v2)
REPORT = os.path.join(REPO, "tools", "bbgq", "results", "gm_site_export_v1.txt")      # the PC job's committed report
PARSER = os.path.join(REPO, "tools", "bbgq", "site_series_from_report.py")
FIRST_MONTH, N_DESIGN, N_HOLDOUT, HOLDOUT_END = "1975-01", 432, 189, "2026-09"
OUT = os.path.join(REPO, "macro_book_site")
VERSION = "gm_site-6.1.1"   # 6.1.1: the MUST 2 sentence in the referee's M6 form, render check; 6.1.0: the twelfth line 'risk2' beside the book and 'risk' (risk2 entry item 9, RESULT (e))
COLS = ("book", "base", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5", "spx", "cash")
SHOWN = ("book", "base", "spx", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5")
DESIGN_END = "2010-12"
ROLL = 36
NW_LAGS = 6
MIN_STATS = 12            # fewer months: n only
MIN_ALPHA_T = 36          # fewer months: no t value
WRANGLER = {"name": "macro-book", "compatibility_date": "2026-10-01",
            "assets": {"directory": "./", "not_found_handling": "single-page-application"}}
HEADERS = """/*
  X-Robots-Tag: noindex, nofollow
  Referrer-Policy: no-referrer
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
/
  Cache-Control: no-cache
/index.html
  Cache-Control: no-cache
/board.html
  Cache-Control: no-cache
/record.html
  Cache-Control: no-cache
/episodes.html
  Cache-Control: no-cache
/trend.html
  Cache-Control: no-cache
/carry.html
  Cache-Control: no-cache
/value.html
  Cache-Control: no-cache
/econ.html
  Cache-Control: no-cache
/portfolio.html
  Cache-Control: no-cache
/book.html
  Cache-Control: no-cache
/watch.html
  Cache-Control: no-cache
/situations.html
  Cache-Control: no-cache
/time-machine.html
  Cache-Control: no-cache
/track-record.html
  Cache-Control: no-cache
/data/*
  Cache-Control: no-cache
"""


class RefuseUnencrypted(SystemExit):
    pass


class SeriesError(ValueError):
    pass


# =====================================================================================================================
# series
# =====================================================================================================================
def _next(m):
    y, mo = int(m[:4]), int(m[5:7])
    return "%04d-%02d" % (y + (mo == 12), 1 if mo == 12 else mo + 1)


def load_series(path=SERIES):
    """-> {"months": [...], "period": [...], col: [float or None, ...]}. Checks: the header, contiguous months, period
    labels in order (design <= 2010-12, then holdout, then live)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows or tuple(rows[0]) != ("month", "period") + COLS:
        raise SeriesError("series.csv header is not month,period," + ",".join(COLS))
    out = {"months": [], "period": []}
    for c in COLS:
        out[c] = []
    order = {"design": 0, "holdout": 1, "live": 2}
    last = -1
    for r in rows[1:]:
        if not r:
            continue
        if len(r) != 2 + len(COLS):
            raise SeriesError("a row has %d fields" % len(r))
        m, p = r[0], r[1]
        if out["months"] and m != _next(out["months"][-1]):
            raise SeriesError("months not contiguous at %s" % m)
        if p not in order or (p == "design") != (m <= DESIGN_END) or order[p] < last:
            raise SeriesError("period label %s at %s" % (p, m))
        last = order[p]
        out["months"].append(m)
        out["period"].append(p)
        for c, v in zip(COLS, r[2:]):
            out[c].append(float(v) if v.strip() != "" else None)
    if not out["months"]:
        raise SeriesError("no rows")
    return out


# =====================================================================================================================
# statistics (pure Python, so the page's numbers are checked by hand in tests/gm_site_smoke.py)
# =====================================================================================================================
def _mean(v):
    return sum(v) / len(v)


def _sd(v):
    m = _mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def worst_fall(v):
    """Compounded index from 1 (counted as a peak): the lowest index / running peak - 1."""
    lvl, peak, worst = 1.0, 1.0, 0.0
    for x in v:
        lvl *= 1 + x
        peak = max(peak, lvl)
        worst = min(worst, lvl / peak - 1)
    return worst


def ols(y, x):
    """-> (alpha, beta, Newey-West t of alpha with NW_LAGS Bartlett lags) of y = a + b x."""
    n = len(y)
    mx, my = _mean(x), _mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0:
        return None, None, None
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    a = my - b * mx
    if n < MIN_ALPHA_T:
        return a, b, None
    u = [c - a - b * d for c, d in zip(y, x)]
    # sandwich (X'X)^-1 S (X'X)^-1, X = [1, x]
    s00 = sum(e * e for e in u)
    s01 = sum(e * e * d for e, d in zip(u, x))
    s11 = sum(e * e * d * d for e, d in zip(u, x))
    for L in range(1, NW_LAGS + 1):
        w = 1 - L / (NW_LAGS + 1)
        g00 = g01 = g10 = g11 = 0.0
        for t in range(L, n):
            ut, us, xt, xs = u[t], u[t - L], x[t], x[t - L]
            g00 += ut * us
            g01 += ut * us * xs
            g10 += ut * us * xt
            g11 += ut * us * xt * xs
        s00 += w * 2 * g00
        s01 += w * (g01 + g10)
        s11 += w * 2 * g11
    sx = sum(x)
    sxx2 = sum(d * d for d in x)
    det = n * sxx2 - sx * sx
    i00, i01, i11 = sxx2 / det, -sx / det, n / det
    v00 = i00 * (i00 * s00 + i01 * s01) + i01 * (i00 * s01 + i01 * s11)
    t = a / math.sqrt(v00) if v00 > 0 else None
    return a, b, t


def corr(x, y):
    mx, my = _mean(x), _mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else None


def block(xs, ms):
    """Statistics of one strategy over one period: xs, ms = monthly values (None = missing) of the strategy and the
    S&P. Months where the strategy is missing are left out; alpha / beta / correlation use months with both."""
    v = [x for x in xs if x is not None]
    n = len(v)
    out = {"n": n}
    if n < MIN_STATS:
        return out
    sd = _sd(v)
    out.update(ann=_mean(v) * 12, vol=sd * math.sqrt(12), sharpe=(_mean(v) / sd * math.sqrt(12)) if sd > 0 else None,
               maxdd=worst_fall(v))
    pairs = [(x, m) for x, m in zip(xs, ms) if x is not None and m is not None]
    if len(pairs) >= MIN_STATS:
        y, x = [p[0] for p in pairs], [p[1] for p in pairs]
        a, b, t = ols(y, x)
        out.update(alpha=a * 12 if a is not None else None, alpha_t=t, beta=b, corr=corr(x, y), n_ab=len(pairs))
    return out


def rolling(xs, ms, w=ROLL):
    """36-month rolling alpha (annualised) and beta, at each month whose last 36 months all have both values."""
    al, be = [], []
    for i in range(len(xs)):
        if i + 1 < w:
            al.append(None)
            be.append(None)
            continue
        y, x = xs[i + 1 - w:i + 1], ms[i + 1 - w:i + 1]
        if any(v is None for v in y) or any(v is None for v in x):
            al.append(None)
            be.append(None)
            continue
        a, b, _t = _ab(y, x)
        al.append(a * 12 if a is not None else None)
        be.append(b)
    return al, be


def _ab(y, x):
    mx, my = _mean(x), _mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0:
        return None, None, None
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    return my - b * mx, b, None


def periods(s):
    """[(key, label, first, last)]: design, holdout, live (if any), then the eras."""
    M, P = s["months"], s["period"]
    out = []
    for key, lab in (("design", "Design 1975-2010"), ("holdout", "Holdout 2011-%s"), ("live", "Live")):
        ix = [i for i, p in enumerate(P) if p == key]
        if not ix:
            continue
        a, b = M[ix[0]], M[ix[-1]]
        if key == "holdout":
            lab = "Holdout %s-%s" % (a[:4], b[:4])
        if key == "live":
            lab = "Live %s..%s" % (a, b)
        out.append((key, lab, a, b))
    last_h = max([M[i] for i, p in enumerate(P) if p == "holdout"] or [M[-1]])
    eras = [("1975-89", "1975-01", "1989-12"), ("1990-2010", "1990-01", "2010-12"), ("2011-15", "2011-01", "2015-12"),
            ("2016-20", "2016-01", "2020-12"), ("2021-%s" % last_h[2:4], "2021-01", last_h)]
    for lab, a, b in eras:
        if a <= M[-1] and b >= M[0]:
            out.append(("era " + lab, lab, max(a, M[0]), min(b, M[-1])))
    return out


def quarters(s, cols=("book", "base", "spx")):
    """Calendar quarters of the holdout and live months: compounded returns; complete = 3 months with values."""
    M, P = s["months"], s["period"]
    q = {}
    for i, m in enumerate(M):
        if P[i] == "design":
            continue
        key = "%sQ%d" % (m[:4], (int(m[5:7]) - 1) // 3 + 1)
        q.setdefault(key, []).append(i)
    out = []
    for key in sorted(q):
        ix = q[key]
        row = {"q": key, "complete": len(ix) == 3, "period": s["period"][ix[-1]]}
        for c in cols:
            v = [s[c][i] for i in ix]
            row[c] = (math.prod(1 + x for x in v) - 1) if all(x is not None for x in v) else None
        out.append(row)
    return out


def verify_export(series_path, report_path=REPORT):
    """Publish check (CHECK_SITE P1): the CSV must be the PC job's real export. (a) starts 1975-01 with 432 design rows
    and 189 holdout rows ending 2026-09, and no live rows (a registered live record extends this check); (b) every row
    equals, cell for cell, site_series_from_report.parse() of the committed report (which checks the gate lines and
    the SERIES SHA). Raises SeriesError otherwise."""
    import importlib.util
    s = load_series(series_path)
    P = s["period"]
    if s["months"][0] != FIRST_MONTH or P.count("design") != N_DESIGN or P.count("holdout") != N_HOLDOUT or \
            max(m for m, p in zip(s["months"], P) if p == "holdout") != HOLDOUT_END:
        raise SeriesError("series.csv is not the registered export shape (1975-01 start, %d design and %d holdout rows "
                          "to %s)" % (N_DESIGN, N_HOLDOUT, HOLDOUT_END))
    if P.count("live"):
        raise SeriesError("series.csv has live rows, but no registered live record exists yet")
    if not os.path.exists(report_path):
        raise SeriesError("the PC report %s is not committed" % os.path.basename(report_path))
    spec = importlib.util.spec_from_file_location("site_series_from_report", PARSER)
    SR = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(SR)
    try:
        want = SR.parse(open(report_path, encoding="utf-8", errors="replace").read())
    except (SR.ReportError, ValueError) as e:
        raise SeriesError("the PC report is not usable: %s" % e)
    with open(series_path, newline="", encoding="utf-8") as f:
        got = [r for r in list(csv.reader(f))[1:] if r]
    if got != [list(r) for r in want]:
        raise SeriesError("series.csv differs from the SERIES lines of the committed PC report")
    return s


def _repairs(path=None):
    """The 7.14 re-reads (gm/site_data/repairs.json) or None; descriptive figures computed from the same series."""
    path = path or REPAIRS
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        r = json.load(f)
    if os.path.exists(SERIES) and r.get("series_sha256") != hashlib.sha256(open(SERIES, "rb").read()).hexdigest():
        raise SeriesError("repairs.json was computed from another series.csv: rerun tools/gm_repairs/reread.py")
    return r


def _repairs_pc(path=None):
    """Figures copied from a PC job report (gm_repairs_v1; gm_repairs_v2 with path=REPAIRS_PC2); refused unless the
    report's sha256 matches."""
    path = path or REPAIRS_PC
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        r = json.load(f)
    rp = os.path.join(REPO, r.get("report", ""))
    if not os.path.exists(rp) or hashlib.sha256(open(rp, "rb").read()).hexdigest() != r.get("report_sha256"):
        raise SeriesError("repairs_pc.json does not match its report: rerun tools/gm_repairs/pc_results.py")
    return r


def worst_quarters(s, n=10):
    """The S&P 500's n worst complete calendar quarters with the book's return in each, and the count of quarters in
    which the S&P fell and the book rose (site v2, descriptive)."""
    M, q = s["months"], {}
    for i, m in enumerate(M):
        q.setdefault("%s Q%d" % (m[:4], (int(m[5:7]) - 1) // 3 + 1), []).append(i)
    rows = []
    for k, ix in q.items():
        if len(ix) == 3 and all(s[c][i] is not None for c in ("book", "spx") for i in ix):
            rows.append({"q": k, "period": s["period"][ix[-1]],
                         "spx": math.prod(1 + s["spx"][i] for i in ix) - 1,
                         "book": math.prod(1 + s["book"][i] for i in ix) - 1})
    down = [r for r in rows if r["spx"] < 0]
    return {"rows": sorted(rows, key=lambda r: r["spx"])[:n], "quarters": len(rows), "spx_down": len(down),
            "book_up_when_down": sum(1 for r in down if r["book"] > 0)}


def payload(s, strategies, built=None, series_path=SERIES, paper_strict=True):
    from gm_site import live as LIVE
    from gm_site import views as VIEWS_DATA
    from gm_site import paper as PAPER
    from gm_site import rules as RULES
    macro, positions, pp = PAPER.build(s, strict=paper_strict)
    rules = RULES.build(positions, log=print if paper_strict else None)
    pp["worst_quarters"] = worst_quarters(s)
    M = s["months"]
    per = periods(s)
    stats = {}
    for c in SHOWN:
        stats[c] = {}
        for key, _lab, a, b in per:
            ix = [i for i, m in enumerate(M) if a <= m <= b]
            stats[c][key] = block([s[c][i] for i in ix], [s["spx"][i] for i in ix])
    roll = {}
    for c in SHOWN:
        al, be = rolling(s[c], s["spx"])
        roll[c] = {"alpha": al, "beta": be}
    src = hashlib.sha256(open(series_path, "rb").read()).hexdigest() if os.path.exists(series_path) else None
    return {"meta": {"version": VERSION, "built": built or time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
                     "first": M[0], "last": M[-1], "months": len(M), "series_sha256": src,
                     "holdout_end": max([m for m, p in zip(M, s["period"]) if p == "holdout"] or [None]),
                     "live_months": s["period"].count("live")},
            "months": M, "period": s["period"], "series": {c: s[c] for c in COLS},
            "periods": [{"key": k, "label": lab, "from": a, "to": b} for k, lab, a, b in per],
            "stats": stats, "rolling": roll, "quarters": quarters(s), "strategies": strategies["strategies"],
            "repairs": _repairs(), "repairs_pc": _repairs_pc(), "repairs_pc2": _repairs_pc(REPAIRS_PC2), "macro": macro, "positions": positions, "paper": pp, "rules": rules,
            "etf": _etf_map(), "trend_compare": _json_or_none(TREND_COMPARE), "live": LIVE.load(),
            "monitor": LIVE.load_monitor(), "book_shares": _book_shares(), "views": VIEWS_DATA.load()}


def _book_shares():
    """The book's risk shares by rule, read from the frozen configuration (gm.config A1_INCUMBENT family weights)."""
    from gm import config as CF
    fw = CF.A1_INCUMBENT.get("family_w", {})
    return {k: fw[k] for k in ("trend", "carry", "value", "econ") if k in fw}


def _etf_map():
    if not os.path.exists(ETF_MAP):
        return None
    with open(ETF_MAP, newline="", encoding="utf-8") as f:
        return {r["market"]: {k: r[k] for k in ("follows", "etf", "etf_tracks", "match", "differs")}
                for r in csv.DictReader(f)}


def _json_or_none(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def page_html(base, fragment, page, rule, built, monitor_js="", nav=None):
    """One self-contained page: the shared base with the page's body in place of <!--PAGE--> and the scripts inlined
    (pages.js + strategy.js always; the monitor's monitor.js on the monitor's pages)."""
    js = _read(os.path.join(HERE, "web", "pages.js")) + "\n" + _read(os.path.join(HERE, "web", "strategy.js"))
    html = base.replace("/*__PAGES_JS__*/", js).replace("/*__MONITOR_JS__*/", monitor_js).replace("<!--PAGE-->", fragment)
    html = html.replace("__PAGE__", page).replace("__RULE__", rule)
    if nav:                                                     # the current page in the navigation, set at build
        html = html.replace('data-p="%s">' % nav, 'data-p="%s" aria-current="page">' % nav, 1)
    return html.replace("__BUILD__", built)


def monitor_files(monitor_web=MONITOR_WEB):
    """{page key: fragment file found} for the four monitor pages (for the smoke test and the build log)."""
    out = {}
    for _n, key, _t in MONITOR_PAGES:
        out[key] = next((k + ".html" for k in MONITOR_ALT.get(key, (key,))
                         if os.path.exists(os.path.join(monitor_web, k + ".html"))), None)
    return out


def strategy_fragment(rule, more):
    """The one-screen strategy page with the earlier write-up (page_home / page_rule) collapsed under it."""
    frag = _read(os.path.join(HERE, "web", "page_strategy.html"))
    inner = _read(os.path.join(HERE, "web", more)) if more else '<div id="watchMore"></div>'
    return frag.replace("<!--MORE-->", inner)


def monitor_fragment(key, title, monitor_web=MONITOR_WEB):
    """-> (fragment, monitor.js text, page key). The monitor's own fragment when gm_site/web/monitor/<key>.html exists;
    else the short strategies page for Home and a plain 'being built' page for the others."""
    for k in MONITOR_ALT.get(key, (key,)):
        p = os.path.join(monitor_web, k + ".html")
        if os.path.exists(p):
            js = os.path.join(monitor_web, "monitor.js")
            return _read(p), (_read(js) if os.path.exists(js) else ""), k
    if key == "home":
        return _read(os.path.join(HERE, "web", "page_landing.html")), "", "landing"
    return _read(os.path.join(HERE, "web", "page_building.html")).replace("__TITLE__", title), "", key


def merge_lseg(monitor, password, path=LSEG_ENC, log=print):
    """Monitor track (MONITOR_PROTOCOL.md 1.5, monitor-1.0.1, check M5): the licensed fifths arrive only as a sealed file
    (tools/bbgq/lib/mon_seal.py: AES-256-GCM, key PBKDF2-SHA256 of the site password with the salt in its header). They
    are opened here with the site password and put into D.monitor, i.e. only inside the encrypted payload; the board
    JSON in the repository never holds them. No file, no password or a wrong password: monitor unchanged, one log line."""
    if not monitor or not os.path.exists(path):
        return monitor
    if not password:
        log("monitor: LSEG fifths not merged (no password: preview)")
        return monitor
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        blob = open(path, "rb").read()
        magic = b"MONSEAL1\n"
        end = blob.index(b"\n", len(magic)) + 1
        head = json.loads(blob[len(magic):end].decode()) if blob.startswith(magic) else {}
        key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), base64.b64decode(head["salt"]), int(head["iter"]), 32)
        bk = json.loads(gzip.decompress(AESGCM(key).decrypt(blob[end:end + 12], blob[end + 12:], blob[:end])))["buckets"]
    except Exception as e:  # noqa: BLE001
        log("monitor: LSEG fifths not merged (%s: wrong password or damaged file)" % type(e).__name__)
        return monitor
    by = {k: {r[0]: [r[1], bool(r[2])] for r in rows} for k, rows in bk.items()}
    hist, now = monitor.get("board_history"), monitor.get("board_now")
    if hist:
        hist["lseg"] = {k: [by[k].get(m, [None, False]) for m in hist["months"]] for k in by}
    for t in (now or {}).get("tiles", []):
        if t.get("cls") == "L" and by.get(t["id"]):
            last = max(by[t["id"]])
            t.update({"fifth": by[t["id"]][last][0], "flag": by[t["id"]][last][1], "data_month": last})
    log("monitor: LSEG fifths merged into the encrypted payload (%d indicators)" % len(by))
    return monitor


# =====================================================================================================================
# writing
# =====================================================================================================================
def build(password, out_dir=OUT, series_path=SERIES, strategies_path=STRATEGIES, salt_path=SALT_PATH,
          preview=False, log=print, built=None, report_path=REPORT, paper_strict=True, monitor_web=MONITOR_WEB):
    """Writes the site into out_dir. Without a password: RefuseUnencrypted unless preview=True. paper_strict=False is
    for the tests on an invented series only (gm_site/paper.py)."""
    if not password and not preview:
        raise RefuseUnencrypted("MACRO_BOOK_PASSWORD not set - refusing to publish unencrypted data")
    from qs.portal import Sealer
    s = load_series(series_path) if preview else verify_export(series_path, report_path)
    with open(strategies_path, encoding="utf-8") as f:
        strat = json.load(f)
    data = payload(s, strat, built, series_path, paper_strict)
    data["monitor"] = merge_lseg(data.get("monitor"), password, log=log)     # sealed LSEG fifths: payload only
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(os.path.join(out_dir, "data"))
    sealer = Sealer(password if password else None, salt_path)
    with open(os.path.join(out_dir, "data", "data.bin"), "wb") as f:
        f.write(sealer.seal(data))
    info = dict(sealer.info, check=base64.b64encode(sealer.seal({"ok": True})).decode())
    with open(os.path.join(out_dir, "data", "keyinfo.json"), "w", encoding="utf-8") as f:
        json.dump(info, f)
    base = _read(BASE)
    for name, rule, more in STRATEGY_PAGES:
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(page_html(base, strategy_fragment(rule, more), "strategy", rule, data["meta"]["built"], nav=rule))
    for name, key, title in MONITOR_PAGES:
        frag, mjs, page = monitor_fragment(key, title, monitor_web)
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(page_html(base, frag, page, "", data["meta"]["built"], mjs, nav=key))
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_html(base, _read(VIEWS_HTML), "views", "", data["meta"]["built"], _read(VIEWS_JS), nav="views"))
    with open(os.path.join(out_dir, "portfolio.html"), "w", encoding="utf-8") as f:
        f.write(_read(os.path.join(HERE, "web", "portfolio_moved.html")))
    for src, name in ((EPISODES, "episodes.html"), (RECORD, "record.html")):
        html = open(src, encoding="utf-8").read().replace("__BUILD__", data["meta"]["built"])
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(html)
    with open(os.path.join(out_dir, "wrangler.jsonc"), "w", encoding="utf-8") as f:
        f.write("// Cloudflare Worker (static assets) - macro book site, published by .github/workflows/gm_site.yml\n")
        json.dump(WRANGLER, f, indent=2)
    with open(os.path.join(out_dir, ".assetsignore"), "w", encoding="utf-8") as f:
        f.write("wrangler.jsonc\n.assetsignore\n.git\n.wrangler\n")
    with open(os.path.join(out_dir, "_headers"), "w", encoding="utf-8") as f:
        f.write(HEADERS)
    with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nDisallow: /\n")
    log("site: %s (%d months %s..%s, %d KB data)%s" % (
        os.path.relpath(out_dir, REPO) if out_dir.startswith(REPO) else out_dir, len(s["months"]), s["months"][0],
        s["months"][-1], os.path.getsize(os.path.join(out_dir, "data", "data.bin")) // 1024,
        " UNENCRYPTED PREVIEW (do not publish)" if not password else ""))
    return data
