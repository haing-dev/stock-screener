"""Site v3: the per-rule view (gm/CHANGES.md "Site v3: one block per rule, per-market decisions and the metrics
behind them").

Reads the per-market export gm/site_data/rules_detail.csv.gz + rules_markets.csv (PC job gm_site_export_v3, parser
tools/bbgq/site_rules_from_report.py; an interim cloud file covers design months only) and the v2 positions file, and
returns the payload part "rules": one presentation constant per rule (item 2) and compact per-market arrays.
Nothing here computes a statistic of the book: the constants only rescale a rule's line to 10% a year.
"""
import csv
import gzip
import io
import math
import os

from gm_site import paper as PP

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DETAIL = os.path.join(REPO, "gm", "site_data", "rules_detail.csv.gz")
MARKETS = os.path.join(REPO, "gm", "site_data", "rules_markets.csv")
LIVE = os.path.join(REPO, "gm", "site_data", "live_ledger.csv.gz")   # copied in by gm_site.yml from branch gm-live-record

RULES = ("trend", "carry", "value", "econ")
THEMES = ("inflation", "trade", "monetary", "risk")
THEME_COL = {"inflation": "infl", "trade": "trade", "monetary": "monetary", "risk": "risk"}
TYPE_ORDER = {"eq": 0, "bd": 1, "fx": 2, "cm": 3}
SCALE_FIRST, SCALE_LAST, SCALE_VOL = "1975-01", "2026-09", 0.10      # item 2: fixed months, so the constant never drifts
POS_FIELDS = ("book",) + RULES
NUM_FIELDS = ("r1", "r3", "r12", "carry_m", "value_m")
RANK_FIELDS = ("carry_rank", "value_rank")
# a reading derived from licensed data is exported as its direction only (+1 / -1 / 0) and named in flags: one bit each
FLAG_BITS = {"vendor_return": 1, "vendor_carry": 2, "vendor_value": 4, "vendor_risk": 8}


class RulesError(ValueError):
    pass


def scales(pos):
    """{rule: constant}: the rule's monthly in-book gross contribution times the constant has a volatility of 10% a year
    over 1975-01..2026-09. None when the positions file carries no contributions (interim file)."""
    if pos is None or pos.get("contrib") is None:
        return None
    ms = pos["months"]
    if SCALE_FIRST not in ms or SCALE_LAST not in ms:
        return None
    i0, i1 = ms.index(SCALE_FIRST), ms.index(SCALE_LAST)
    out = {}
    for r in RULES:
        v = [x for x in pos["contrib"]["p_%s" % r][i0:i1 + 1] if x is not None]
        if len(v) < 24:
            return None
        m = sum(v) / len(v)
        sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) * math.sqrt(12)
        if sd <= 0:
            return None
        out[r] = SCALE_VOL / sd
    return out


def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return round(v, 4) if math.isfinite(v) else None


def _rank(x):
    """'k/n' or 'k/n*' (ascending place k among the n markets of the class with a measure; * = a tie) -> (k, n) or
    (None, None)."""
    x = (x or "").strip().rstrip("*")
    if "/" not in x:
        return None, None
    try:
        k, n = x.split("/", 1)
        return float(k), int(n)
    except ValueError:
        return None, None


def _flags(x):
    out = 0
    for part in (x or "").replace(";", "+").replace(" ", "+").split("+"):
        if part:
            if part not in FLAG_BITS:
                raise RulesError("rules_detail: unknown flag %r" % part)
            out |= FLAG_BITS[part]
    return out


def _signs(row):
    """Economic-trend signs of a market's type from a rules_markets.csv row: either four columns named after the themes
    or one text field such as 'inflation:-1;trade:1;monetary:-1;risk:1'."""
    out = {}
    for t in THEMES:
        for k in (t, THEME_COL[t], "sign_" + t, "s_" + t):
            if row.get(k) not in (None, ""):
                out[t] = int(float(row[k]))
                break
    if len(out) < len(THEMES):
        txt = row.get("signs") or row.get("econ_signs") or row.get("econ signs") or ""
        for part in txt.replace(",", ";").replace("|", ";").split(";"):
            if ":" in part or "=" in part:
                a, b = part.replace("=", ":").split(":", 1)
                a = {v: k for k, v in THEME_COL.items()}.get(a.strip(), a.strip())
                if a in THEMES:
                    out[a] = int(float(b))
    return out if len(out) == len(THEMES) else None


def live_rows(path, after, columns):
    """The monthly paper portfolio's ledger (tools/gm_live, append-only): for each month after `after`, the rows of its
    NEWEST block (a restatement is a later block), in the detail file's columns. -> list of dict rows."""
    if not path or not os.path.exists(path):
        return []
    rows = list(csv.DictReader(io.StringIO(gzip.open(path, "rt", encoding="utf-8", newline="").read())))
    blocks, cur_m, cur = {}, None, []
    for r in rows:
        if r["month"] != cur_m:
            if cur_m is not None:
                blocks[cur_m] = cur
            cur_m, cur = r["month"], []
        cur.append(r)
    if cur_m is not None:
        blocks[cur_m] = cur
    out = []
    for m in sorted(k for k in blocks if k > after):
        out += [{c: r.get(c, "") for c in columns} for r in blocks[m]]
    return out


def load_detail(detail=DETAIL, markets=MARKETS, live=LIVE):
    """-> None (no file) or {source, months, markets [{key, type, country, name, signs}], nk, pos {field: flat list},
    num {field: flat list}, rank {carry_k, carry_n, value_k, value_n: flat lists}, flag (flat list of FLAG_BITS sums),
    countries, themes {theme: flat list by month x country}, riskmask (flat list by month x country, 1 = the risk
    reading is a direction only)}.
    Flat lists are month-major: value of (month i, market k) at i * nk + k. A row's month is the month-end at which the
    positions were set and the inputs read; they are held during the following month. A reading whose flag bit is set
    holds +1 / -1 / 0 (its direction), never a size."""
    if not (os.path.exists(detail) and os.path.exists(markets)):
        return None
    raw = gzip.open(detail, "rt", encoding="utf-8", newline="").read()
    interim = raw.startswith("#")
    if interim:
        raw = raw.split("\n", 1)[1]
    rd = csv.DictReader(io.StringIO(raw))
    rows = list(rd)
    n_live = 0
    if rows:
        extra = live_rows(live, max(r["month"] for r in rows), rd.fieldnames)
        n_live = len({r["month"] for r in extra})
        rows += extra
    with open(markets, newline="", encoding="utf-8") as f:
        mrows = [r for r in csv.DictReader(line for line in f if not line.startswith("#"))]
    info = {}
    for r in mrows:
        key = r.get("market") or r.get("key")
        typ = (r.get("type") or "").lower()
        if typ == "st":
            typ = "bd"
        if key and typ in TYPE_ORDER:
            info[key] = {"key": key, "type": typ, "country": r.get("country") or "", "name": PP.market_name(key),
                         "signs": _signs(r)}
    used = sorted({r["market"] for r in rows})
    miss = [k for k in used if k not in info]
    if miss:
        raise RulesError("rules_markets.csv has no row for: %s" % ", ".join(miss[:6]))
    mk = sorted((info[k] for k in used), key=lambda d: (TYPE_ORDER[d["type"]], d["key"]))
    kidx = {d["key"]: i for i, d in enumerate(mk)}
    months = sorted({r["month"] for r in rows})
    for a, b in zip(months, months[1:]):
        if PP.prev_month(b) != a:
            raise RulesError("rules_detail has a gap between %s and %s" % (a, b))
    midx = {m: i for i, m in enumerate(months)}
    nk, n = len(mk), len(months) * len(mk)
    pos = {f: [None] * n for f in POS_FIELDS}
    num = {f: [None] * n for f in NUM_FIELDS}
    flag = [0] * n
    rank = {"%s_%s" % (r.split("_")[0], x): [None] * n for r in RANK_FIELDS for x in ("k", "n")}
    countries = sorted({d["country"] for d in mk if d["country"]})
    cidx = {c: i for i, c in enumerate(countries)}
    themes = {t: [None] * (len(months) * len(countries)) for t in THEMES}
    riskmask = [0] * (len(months) * len(countries))
    for r in rows:
        j = midx[r["month"]] * nk + kidx[r["market"]]
        for f in POS_FIELDS:
            pos[f][j] = _f(r.get(f))
        for f in NUM_FIELDS:
            num[f][j] = _f(r.get(f))
        flag[j] = _flags(r.get("flags"))
        for f in RANK_FIELDS:
            k_, n_ = _rank(r.get(f))
            rank[f.split("_")[0] + "_k"][j], rank[f.split("_")[0] + "_n"][j] = k_, n_
        c = info[r["market"]]["country"]
        if c in cidx:
            if flag[j] & FLAG_BITS["vendor_risk"]:
                riskmask[midx[r["month"]] * len(countries) + cidx[c]] = 1
            for t in THEMES:
                v = _f(r.get(THEME_COL[t]))
                if v is not None:
                    themes[t][midx[r["month"]] * len(countries) + cidx[c]] = v
    return {"source": "interim" if interim else "pc", "live_months": n_live, "months": months, "markets": mk, "nk": nk, "pos": pos,
            "num": num, "rank": rank, "flag": flag, "countries": countries, "themes": themes, "riskmask": riskmask}


def check_against_positions(det, pos, tol=6e-4):
    """The per-market positions by rule, summed by type of market, must equal the v2 file's exposure by type and rule in
    every month both files hold (rounded 4-decimal fields: tolerance per sum). -> worst difference."""
    worst = 0.0
    pm = {m: i for i, m in enumerate(pos["months"])}
    nk = det["nk"]
    for i, m in enumerate(det["months"]):
        if m not in pm:
            continue
        for f in POS_FIELDS:
            for c in PP.CLASSES:
                want = pos["x"]["%s_%s" % (c, "net" if f == "book" else f)][pm[m]]
                if want is None:
                    continue
                got = sum(det["pos"][f][i * nk + k] or 0.0 for k, d in enumerate(det["markets"]) if d["type"] == c)
                worst = max(worst, abs(got - want))
                if abs(got - want) > tol * max(1, sum(1 for d in det["markets"] if d["type"] == c) / 6):
                    raise RulesError("%s %s %s: per-market sum %.4f, positions file %.4f" % (m, f, c, got, want))
    return worst


def build(pos, detail=DETAIL, markets=MARKETS, log=None, live=LIVE):
    """-> the payload part "rules": {scale, detail}. Refuses a detail file that disagrees with the positions file when
    both are PC exports (an interim cloud file comes from the free panel and is only shown, not checked). live: the
    live ledger load_detail adds (tests pass a path of their own)."""
    det = load_detail(detail, markets, live)
    sc = scales(pos)
    if log and sc:
        log("rules: line constants (10%% a year over %s..%s): %s" % (
            SCALE_FIRST, SCALE_LAST, ", ".join("%s %.3f" % (r, sc[r]) for r in RULES)))
    if det is not None and pos is not None and det["source"] == "pc" and pos["source"] == "pc":
        w = check_against_positions(det, pos)
        if log:
            log("rules: per-market positions add up to the positions file (worst difference %.5f)" % w)
    return {"scale": sc, "detail": det}
