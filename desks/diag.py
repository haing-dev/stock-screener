"""Reading aid for a run of the purchase feed (spec 11.6: the read of a rehearsal). Aggregates only: no company, no
manager, no filing, no identifier. It is not part of the registered rules: it reads what desks/feed.py computed and
changes nothing; a failure here never stops the feed (desks/run.py catches it).

  books     per quarter-end: kept books, unit-flagged books, the matched share of value without the flagged books,
            the middle book's matched share, the largest kept book's share of all share-row value
  pickers   at the newest quarter-end: stocks, book value and home share (quartiles); pickers and specialists by
            home sector (a cell under feed.TOO_FEW managers is printed as "under N")
  running   events on at the scan by the stock's sector: new purchases, those by a specialist in its home sector,
            exits
  spread    for a set of companies (the panel, the desk): how many have 0, 1, 2-4, 5-9, 10-19, 20+ distinct
            pickers behind each signal, and buyers minus sellers
"""
from collections import defaultdict

from . import feed as F
from . import ids as I

BINS = ((0, 0, "0"), (1, 1, "1"), (2, 4, "2-4"), (5, 9, "5-9"), (10, 19, "10-19"), (20, None, "20+"))
QS = (0.25, 0.5, 0.75)


def quantiles(xs, ps=QS):
    xs = sorted(xs)
    return [xs[min(len(xs) - 1, int(p * len(xs)))] for p in ps] if xs else []


def small(n):
    return n if n >= F.TOO_FEW else "under %d" % F.TOO_FEW


def books(res, ids):
    by_m = defaultdict(dict)
    for (cik, per), f in res["selected"].items():
        by_m[cik][per] = f
    acc = defaultdict(lambda: {"kept": 0, "flagged": 0, "mv": 0.0, "tv": 0.0, "shares": [], "top": 0.0, "all": 0.0})
    for fs in by_m.values():
        rows, flag, _ = F.manager_books(fs, ids)
        for q, r in rows.items():
            a, tot = acc[q], fs[q].total * F.unit(fs[q].filed)
            a["kept"] += 1
            a["all"] += tot
            a["top"] = max(a["top"], tot)
            if flag[q]:
                a["flagged"] += 1
                continue
            a["mv"] += r.value
            a["tv"] += tot
            if tot > 0:
                a["shares"].append(r.value / tot)
    out = {}
    for q in sorted(acc):
        a = acc[q]
        mid = quantiles(a["shares"], (0.5,))
        out[q] = {"kept": a["kept"], "flagged": a["flagged"],
                  "matched": round(a["mv"] / a["tv"], 4) if a["tv"] else None,
                  "middle": round(mid[0], 4) if mid else None,
                  "largest": round(a["top"] / a["all"], 4) if a["all"] else None}
    return out


def pickers(res):
    if not res["pickers"]:
        return {}
    latest = max(p["q"] for p in res["pickers"])
    cur = [p for p in res["pickers"] if p["q"] == latest]
    home, spec = defaultdict(int), defaultdict(int)
    for p in cur:
        home[p["home"]] += 1
        spec[p["home"]] += bool(p["spec"])
    return {"q": latest, "n": len(cur), "stocks": quantiles([p["n"] for p in cur]),
            "value_m": [round(v / 1e6) for v in quantiles([p["value"] for p in cur])],
            "home_share": [round(s, 2) for s in quantiles([p["share"] for p in cur])],
            "home": {s: [small(n), small(spec[s])] for s, n in sorted(home.items())}}


def running(res, scan):
    out = defaultdict(lambda: [0, 0, 0])
    for e in res["events"]:
        if F.runs(e["q"], e["filed"], scan, F.RUN_M):
            d = out[e["sector"]]
            if e["kind"] == "new1":
                d[0] += 1
                d[1] += bool(e["inhome"])
            else:
                d[2] += 1
    return {s: v for s, v in sorted(out.items())}


def bins(ns):
    return {name: sum(1 for n in ns if n >= lo and (hi is None or n <= hi)) for lo, hi, name in BINS}


def spread(res, group):
    group = set(map(str, group or ()))
    if not group:
        return {}
    sig = res["signals"]

    def n(c, s):
        return (sig.get(c) or {}).get(s, [0, 0, 0])[2]
    out = {"companies": len(group)}
    for s in ("P0", "P1", "X0", "X1"):
        out[s] = bins([n(c, s) for c in group])
    net = [n(c, "P0") - n(c, "X0") for c in group]
    out["net"] = {"more sellers": sum(1 for x in net if x < 0), "equal": sum(1 for x in net if x == 0),
                  "more buyers": sum(1 for x in net if x > 0), "quartiles": quantiles(net)}
    return out


def names(ids, issuer_names, figi, company_names):
    """identifiers matched to a stock: how many have an issuer name (as filed) that shares no word with the matched
    company's name, and of those how many have an OpenFIGI name that shares a word with it (a renamed company) or
    none (to be looked at: the ticker may have led to another company)"""
    from qs.holders import _norm_name

    def words(s):
        return set(_norm_name(s or "").split())
    out = {"matched": 0, "issuer differs": 0, "renamed": 0, "both differ": 0}
    for c in ids:
        e = figi.get(c) or {}
        a, b, f = words(issuer_names.get(c, "")), words(company_names.get(e.get("cik"), "")), words(e.get("nm"))
        out["matched"] += 1
        if a and b and not (a & b):
            out["issuer differs"] += 1
            out["renamed" if (f & b) else "both differ"] += 1
    return out


def right_digit(c8):
    """the eight characters with their check digit, or None"""
    for d in "0123456789":
        if I.CUSIP_RE.fullmatch(c8 + d) and I.check_digit_ok(c8 + d):
            return c8 + d
    return None


def repair(c, ids):
    """the name of the first simple repair that turns c into an identifier matched to a stock, or None.
    A count for the read of a rehearsal only: no repair is applied anywhere."""
    if len(c) == 9:
        tries = (("first eight + right digit", right_digit(c[:8])),
                 ("a zero before the first eight", "0" + c[:8]),
                 ("two zeros before the first seven", "00" + c[:7]))
    elif len(c) == 8:
        tries = (("eight characters + check digit", right_digit(c)), ("zeros in front", c.zfill(9)))
    elif 0 < len(c) < 8:
        tries = (("zeros in front", c.zfill(9)), ("zeros in front + check digit", right_digit(c.zfill(8))))
    else:
        tries = ()
    for name, x in tries:
        if x and x in ids and I.is_identifier(x):
            return name
    return None


def odd(res, ids):
    """identifiers of kept books that are no security identifier by form: how many, of what kind and length, how
    many a simple repair would turn into an identifier matched to a stock, and the share of a book's value they
    carry (books of the newest nine quarter-ends, unit-flagged books left out)"""
    by_m = defaultdict(dict)
    for (cik, per), f in res["selected"].items():
        by_m[cik][per] = f
    qlo = F.qadd(res["Q"], -F.EVENT_Q)
    kind, rep = {}, {}
    shares, rshares = [], []
    for fs in by_m.values():
        _, flag, _ = F.manager_books(fs, ids)
        for q, f in fs.items():
            if not f.kept:
                continue
            tot = bad = fix = 0.0
            for c, v in zip(f.cusips, f.values):
                tot += v
                if c not in kind:
                    kind[c] = (None if I.is_identifier(c) else "form" if not I.CUSIP_RE.fullmatch(c)
                               else "check digit" if not I.check_digit_ok(c) else "first letter")
                    rep[c] = repair(c, ids) if kind[c] in ("form", "check digit") else None
                if kind[c]:
                    bad += v
                    if rep[c]:
                        fix += v
            if q >= qlo and not flag[q] and tot > 0:
                shares.append(bad / tot)
                rshares.append(fix / tot)
    n = defaultdict(int)
    for c, k in kind.items():
        if k:
            n[k] += 1
            n["length %s" % (len(c) if len(c) < 12 else "12+")] += k == "form"
            n["repair: %s" % (rep[c] or "none")] += k in ("form", "check digit")

    def dist(xs):
        return {"books": len(xs), "q": [round(x, 4) for x in quantiles(xs, (0.5, 0.9, 0.99))],
                "over 5%": sum(1 for x in xs if x > 0.05), "over 20%": sum(1 for x in xs if x > 0.2)}
    return {"identifiers": len(kind), "counts": dict(sorted(n.items())), "value": dist(shares), "repairable": dist(rshares)}


def extra(filings, ids, res, scan, panel, desk):
    out = {"books": books(res, ids), "pickers": pickers(res), "running": running(res, scan),
           "panel": spread(res, panel), "desk": spread(res, desk)}
    try:
        out["odd"] = odd(res, ids)
    except Exception as ex:                              # noqa: BLE001 - one part of the aid must not hide the rest
        out["odd"] = {"error": type(ex).__name__}
    return out


def text(d):
    if not d:
        return []
    if d.get("error"):
        return ["", "## Reading aid", "not computed (%s)" % d["error"]]

    def pct(x):
        return "-" if x is None else "%.1f%%" % (100 * x)
    L = ["", "## Reading aid (aggregates only; not part of the rules)", "",
         "| quarter-end | kept books | unit flags | matched without flagged books | middle book's matched share | "
         "largest book's share of all value |", "|---|---|---|---|---|---|"]
    for q, b in (d.get("books") or {}).items():
        L.append("| %s | %d | %d | %s | %s | %s |" % (q, b["kept"], b["flagged"], pct(b["matched"]), pct(b["middle"]),
                                                    pct(b["largest"])))
    p = d.get("pickers") or {}
    if p:
        L += ["", "pickers at %s: %d; quartiles of stocks held %s, of book value in $m %s, of the home sector's share %s" % (
            p["q"], p["n"], p["stocks"], p["value_m"], p["home_share"]),
            "pickers / specialists by home sector: " + ", ".join("%s %s / %s" % (s, v[0], v[1])
                                                                 for s, v in p["home"].items())]
    r = d.get("running") or {}
    if r:
        L += ["events on at the scan by the stock's sector (new purchases / of them by a specialist in its home "
              "sector / exits): " + ", ".join("%s %d / %d / %d" % (s, v[0], v[1], v[2]) for s, v in r.items())]
    o = d.get("odd") or {}
    if o.get("error"):
        L += ["identifiers that are no security identifier by form: not computed (%s)" % o["error"]]
    elif o:
        def line(v):
            return "%d books; share of a book's value: middle %s, 90th %s, 99th %s; books over 5%%: %d, over 20%%: %d" % (
                v["books"], pct(v["q"][0]) if v["q"] else "-", pct(v["q"][1]) if v["q"] else "-",
                pct(v["q"][2]) if v["q"] else "-", v["over 5%"], v["over 20%"])
        L += ["", "identifiers of kept books that are no security identifier by form (of %d identifiers): " % o["identifiers"]
              + ", ".join("%s %d" % kv for kv in o["counts"].items()),
              "- value in such identifiers, newest nine quarter-ends: " + line(o["value"]),
              "- value in those a simple repair would match to a stock: " + line(o["repairable"])]
    n = d.get("names") or {}
    if n:
        L += ["identifiers matched to a stock: %d; issuer name as filed shares no word with the company's name: %d, of "
              "them OpenFIGI's name shares one (a renamed company): %d, shares none (to be looked at): %d" % (
                  n["matched"], n["issuer differs"], n["renamed"], n["both differ"])]
    for key, name in (("panel", "panel"), ("desk", "hard-technology desk")):
        g = d.get(key) or {}
        if not g:
            continue
        L += ["", "%s, %d companies, by the number of distinct pickers behind each signal:" % (name, g["companies"])]
        for s in ("P0", "P1", "X0", "X1"):
            L.append("- %s: " % s + ", ".join("%s pickers: %d" % kv for kv in g[s].items()))
        n = g["net"]
        L.append("- buyers minus sellers (P0 pickers minus X0 pickers): more sellers %d, equal %d, more buyers %d; "
                 "quartiles %s" % (n["more sellers"], n["equal"], n["more buyers"], n["quartiles"]))
    return L
