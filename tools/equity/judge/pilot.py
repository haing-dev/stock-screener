#!/usr/bin/env python3
"""Judgment pilot, hard technology (docs/research/equity/newsys/PILOT_REGISTRATION_2026-12-23.md).

  packs OUT          build the packs as known on ASOF from SEC filings (runner, Triage cache read only)
  quotes FDIR PDIR   share of quoted sentences found word for word in the packs (no outcome; runs anywhere)
  score FDIR OUT     score the sealed forecasts against outcomes (runner); aggregate statistics only

Public outputs: SEC text and figures as filed, ranks inside the field, and aggregate scores. No company's return or
outcome is written anywhere."""
import glob
import hashlib
import importlib.util
import json
import math
import os
import random
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

ASOF = "2026-06-30"
PAST = "2024-12-31"
PAST_END = "2025-12-31"
N_SET = 40
N_TRY = 70
WORDS = {"business": 1300, "competition": 500, "risk": 300, "mda": 1000, "mda_q": 900}
SCORES = ("dominance", "pricing", "management", "cycle")
CHANCES = ("p_beat", "p_accel", "p_margin")


def log(*a):
    print(*a, flush=True)


def _d(s):
    return date.fromisoformat(s[:10])


def zla_ranges():
    p = os.path.join(ROOT, "tools", "equity", "verified", "sectors.py")
    spec = importlib.util.spec_from_file_location("ver_sectors", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.RULES["ZLA"]["ranges"]


def scan_at(day):
    from triage import panel as PN
    s = [x for x in PN.months() if x <= day]
    return s[-1] if s else None


def field(scan):
    """Hard-technology companies of the panel at a scan, largest first."""
    from qs.industry import in_ranges
    from triage import panel as PN
    rng = zla_ranges()
    rows = []
    for cik, r in ((PN.load(scan) or {}).get("companies") or {}).items():
        if not r.get("mc") or not r.get("px") or r["px"] < 5 or (r.get("adv") or 0) < 2e6 or not r.get("tk"):
            continue
        hit = in_ranges(r.get("sic"), rng)
        if hit:
            rows.append(dict(r, cik=str(cik), grp=hit[2]))
    rows.sort(key=lambda r: -r["mc"])
    return rows


def fifths(rows, fn):
    """{cik: 1..5} by rank of fn(row) inside the rows that have it (5 = highest)."""
    v = [(fn(r), r["cik"]) for r in rows]
    v = sorted((x, c) for x, c in v if x is not None and not (isinstance(x, float) and math.isnan(x)))
    n = len(v)
    return {c: min(5, int(5 * i / n) + 1) for i, (_x, c) in enumerate(v)} if n else {}


# ----------------------------------------------------------------------------------------- quarterly figures
def durations(sub, tax, tag):
    out = {}
    for unit, ents in (((sub.get("facts") or {}).get(tax) or {}).get(tag) or {}).items():
        if unit not in ("USD", "usd"):
            continue
        for e in ents:
            s, en = e.get("start"), e.get("end")
            if not s or not en or e.get("val") is None:
                continue
            k = (s[:10], en[:10])
            cur = out.get(k)
            if cur is None or (e.get("filed") or "") > (cur.get("filed") or ""):
                out[k] = e
    return {k: float(v["val"]) for k, v in out.items()}


def qval(D, e):
    """Value of the quarter that ends on date e (within 6 days): the three-month figure, else a cumulative figure
    minus the cumulative figure with the same start that ends a quarter earlier."""
    ends = [(s, en, v) for (s, en), v in D.items() if abs((_d(en) - e).days) <= 6]
    for s, en, v in ends:
        if 77 <= (_d(en) - _d(s)).days <= 105:
            return v
    for s, en, v in sorted(ends, key=lambda x: (_d(x[1]) - _d(x[0])).days):
        if (_d(en) - _d(s)).days > 105:
            for (s2, en2), v2 in D.items():
                if abs((_d(s2) - _d(s)).days) <= 6 and 77 <= (_d(en) - _d(en2)).days <= 105:
                    return v - v2
    return None


def year_before(D, e):
    c = sorted({en for (_s, en) in D}, key=lambda x: abs((e - _d(x)).days - 365))
    return _d(c[0]) if c and abs((e - _d(c[0])).days - 365) <= 10 else None


def quarters(sub, cd):
    """[(quarter end, sales, growth on a year earlier, operating margin, margin a year earlier)], oldest first, from
    the facts of `sub` (already cut to a filing date). Sales tag: the one of the latest fiscal year, else any sales
    tag whose year total agrees with it within 2%."""
    lab = cd.latest_fy()
    if lab is None:
        return []
    fy = cd.fact("revenue", lab)
    if fy is None or fy.tax == "derived":
        return []
    oi = cd.fact("operating_income", lab)
    DO = durations(sub, oi.tax, oi.tag) if oi is not None and oi.tax != "derived" else {}
    best = []
    for tax, tag in [(fy.tax, fy.tag)] + [t for t in cd._tags("revenue") if t[1] != fy.tag]:
        D = durations(sub, tax, tag)
        if not D:
            continue
        if tag != fy.tag:
            tot = [v for (s, en), v in D.items() if 350 <= (_d(en) - _d(s)).days <= 380 and fy.val
                   and abs(v / fy.val - 1) <= 0.02]
            if not tot:
                continue
        out = []
        for en in sorted({en for (_s, en) in D}):
            e = _d(en)
            v = qval(D, e)
            if v is None or v <= 0:
                continue
            p = year_before(D, e)
            v0 = qval(D, p) if p else None
            g = (v / v0 - 1) if v0 and v0 > 0 else None
            o = qval(DO, e) if DO else None
            o0 = qval(DO, p) if DO and p else None
            out.append((en, v, g, (o / v) if o is not None else None,
                        (o0 / v0) if o0 is not None and v0 and v0 > 0 else None))
        # the tag whose newest quarter is the latest wins (the first listed on a tie: the fiscal year's own tag)
        if out and (not best or out[-1][0] > best[-1][0]):
            best = out
    return best


def company_data(cik, cut):
    from qs.btdata import load_facts
    from qs.extract import CompanyData
    from qs.pit import facts_as_of
    fs = load_facts(int(cik))
    if not fs or not fs.get("facts"):
        return None, None
    sub = facts_as_of(fs, cut)
    cd = CompanyData(sub)
    return (sub, cd) if cd.currency else (None, None)


# ----------------------------------------------------------------------------------------- filing text
def html_text(raw):
    from bs4 import BeautifulSoup
    h = raw.decode("utf-8", "replace")
    h = re.sub(r"(?i)</(p|div|tr|li|h[1-6])\s*>", lambda m: "</%s>\n@@NL@@\n" % m.group(1), h)
    h = re.sub(r"(?i)<br\s*/?>", "\n@@NL@@\n", h)
    soup = BeautifulSoup(h, "lxml")
    for t in soup(["script", "style", "head", "ix:header"]):
        t.decompose()
    txt = soup.get_text(" ").replace("\xa0", " ")
    parts = [re.sub(r"\s+", " ", p).strip() for p in txt.split("@@NL@@")]
    return "\n".join(p for p in parts if p)


SEP = r"\s*[\.\:\-\u2013\u2014]?\s*"
PAT = {
    "business": (r"(?mi)^\s*item\s*1" + SEP + r"business\b", r"(?mi)^\s*item\s*1a" + SEP + r"risk"),
    "risk": (r"(?mi)^\s*item\s*1a" + SEP + r"risk\s*factors", r"(?mi)^\s*item\s*(1b|1c|2)" + SEP + r"(unresolved|cyber|propert)"),
    "mda": (r"(?mi)^\s*item\s*7" + SEP + r"management", r"(?mi)^\s*item\s*(7a|8)" + SEP + r"(quantitative|financial)"),
    "mda_q": (r"(?mi)^\s*item\s*2" + SEP + r"management", r"(?mi)^\s*item\s*(3|4)" + SEP + r"(quantitative|controls)"),
}


def section(txt, key):
    """The longest stretch from a heading of the item to the heading that follows it, with no other heading of the
    same item inside (so a table of contents line cannot open the section)."""
    a, b = PAT[key]
    starts = [m.end() for m in re.finditer(a, txt)]
    best = ""
    for i, st in enumerate(starts):
        e = re.search(b, txt[st:])
        if not e:
            continue
        end = st + e.start()
        if i + 1 < len(starts) and starts[i + 1] < end:
            continue
        seg = txt[st:end]
        if len(seg) > len(best):
            best = seg
    return best.strip()


def first_words(seg, n):
    out, k = [], 0
    for line in seg.split("\n"):
        w = line.split()
        if not w:
            continue
        if k + len(w) > n:
            out.append(" ".join(w[: n - k]) + " [...]")
            break
        out.append(" ".join(w))
        k += len(w)
    return "\n".join(out)


def competition(seg, skip_words):
    lines = seg.split("\n")
    k = 0
    for i, line in enumerate(lines):
        k += len(line.split())
        if k > skip_words and len(line) < 60 and re.match(r"(?i)^\s*(competition|competitive)", line):
            return first_words("\n".join(lines[i + 1:]), WORDS["competition"])
    return ""


def filings(client, cik):
    from qs.sec import SUBMISSIONS_URL
    j = client.get_json(SUBMISSIONS_URL.format(cik=int(cik)))
    r = (j.get("filings") or {}).get("recent") or {}
    rows = list(zip(r.get("form") or [], r.get("filingDate") or [], r.get("accessionNumber") or [],
                    r.get("primaryDocument") or [], r.get("reportDate") or []))
    k = [x for x in rows if x[0] == "10-K" and "2025-01-01" <= x[1] <= ASOF]
    k.sort(key=lambda x: x[1])
    tenk = k[-1] if k else None
    q = [x for x in rows if x[0] == "10-Q" and x[1] <= ASOF and (tenk is None or x[1] > tenk[1])]
    q.sort(key=lambda x: x[1])
    return tenk, (q[-1] if q else None)


def fetch_text(client, cik, f):
    from qs.sec import doc_url
    return html_text(client.get_bytes(doc_url(cik, f[2], f[3])))


# ----------------------------------------------------------------------------------------- packs
def pc(v, d=1):
    return "n/a" if v is None else ("%+." + str(d) + "f%%") % (100 * v) if d >= 0 else ""


def pct(v):
    return "n/a" if v is None else "%.1f%%" % (100 * v)


def figures(row, sub, cd, ranks, n_field):
    L = ["## Figures as filed on or before %s (US$ million)" % ASOF, ""]
    lab = cd.latest_fy()
    L.append("Annual (fiscal year, sales, growth, operating margin):")
    for k in range(3, -1, -1):
        y = lab - k
        rv, r0, op = cd.get("revenue", y), cd.get("revenue", y - 1), cd.get("operating_income", y)
        if rv is None:
            continue
        L.append("- FY%s: sales %s, growth %s, operating margin %s" % (
            y, "{:,.0f}".format(rv / 1e6), pc(rv / r0 - 1) if r0 and r0 > 0 else "n/a",
            pct(op / rv) if op is not None and rv else "n/a"))
    q = quarters(sub, cd)[-6:]
    L.append("")
    L.append("Quarterly (quarter end, sales, growth on a year earlier, operating margin):")
    for en, v, g, om, _om0 in q:
        L.append("- %s: sales %s, growth %s, operating margin %s" % (en, "{:,.0f}".format(v / 1e6), pc(g), pct(om)))
    if not q:
        L.append("- not available")
    nd, eb, fcf, rev = row.get("nd"), row.get("ebitda"), row.get("fcf"), row.get("rev")
    L.append("")
    L.append("Other: gross margin %s; return on invested capital (median of the years on file) %s; sales growth over "
             "three years %s a year; share count change over three years %s a year; net debt to EBITDA %s; free cash "
             "flow margin %s." % (
                 pct(row.get("gm")), pct(row.get("roic")), pc(row.get("rc3")), pc(row.get("sh3")),
                 ("%.1f" % (nd / eb)) if nd is not None and eb and eb > 0 else "n/a",
                 pct(fcf / rev) if fcf is not None and rev and rev > 0 else "n/a"))
    c = row["cik"]
    L.append("")
    L.append("Ranks inside the field of %d hard-technology companies on %s (1 = lowest fifth, 5 = highest fifth): "
             "size %s; earnings yield %s; price to sales %s; 12-month price change %s; fall from the 12-month high %s "
             "(5 = largest fall)." % (n_field, ASOF, *[ranks[k].get(c, "n/a") for k in ("size", "ey", "ps", "r12", "dd")]))
    return "\n".join(L)


def cmd_packs(out):
    from qs.config import load_config
    from qs.sec import SECClient
    os.makedirs(os.path.join(out, "packs"), exist_ok=True)
    os.makedirs(os.path.join(out, "figures"), exist_ok=True)
    scan, past = scan_at(ASOF), scan_at(PAST)
    rows = field(scan)
    prow = field(past) if past else []
    log("scan %s: field %d companies; past scan %s: field %d" % (scan, len(rows), past, len(prow)))
    ranks = {
        "size": fifths(rows, lambda r: r.get("mc")),
        "ey": fifths(rows, lambda r: (r["ni"] / r["mc"]) if r.get("ni") is not None and r.get("mc") else None),
        "ps": fifths(rows, lambda r: (r["mc"] / r["rev"]) if r.get("rev") and r["rev"] > 0 else None),
        "r12": fifths(rows, lambda r: r.get("r12")),
        "dd": fifths(rows, lambda r: -r["dd"] if r.get("dd") is not None else None),
    }
    client = SECClient(load_config()["user_agent"], per_sec=4)
    done, notes = [], []
    for row in rows[:N_TRY]:
        if len(done) >= N_SET:
            break
        tk = row["tk"]
        try:
            sub, cd = company_data(row["cik"], ASOF)
            if cd is None or cd.latest_fy() is None:
                notes.append("%s: no accounts" % tk)
                continue
            tenk, tenq = filings(client, row["cik"])
            if tenk is None:
                notes.append("%s: no 10-K in the window" % tk)
                continue
            txt = fetch_text(client, row["cik"], tenk)
            bus = section(txt, "business")
            if len(bus.split()) < 800:
                notes.append("%s: business section not found (%d words)" % (tk, len(bus.split())))
                continue
            risk, mda = section(txt, "risk"), section(txt, "mda")
            mq = ""
            if tenq is not None:
                try:
                    mq = section(fetch_text(client, row["cik"], tenq), "mda_q")
                except Exception as e:  # noqa: BLE001
                    notes.append("%s: 10-Q not read (%s)" % (tk, type(e).__name__))
            head = "# %s (%s): what was known on %s\n\nIndustry group: %s.\n" % (row.get("nm"), tk, ASOF, row["grp"])
            fig = figures(row, sub, cd, ranks, len(rows))
            parts = [head, fig, "",
                     "## From the annual report (10-K filed %s, year ended %s)" % (tenk[1], tenk[4] or "n/a"), "",
                     "### Business (opening)", first_words(bus, WORDS["business"])]
            comp = competition(bus, WORDS["business"])
            if comp:
                parts += ["", "### Competition (excerpt)", comp]
            if risk:
                parts += ["", "### Risk factors (opening)", first_words(risk, WORDS["risk"])]
            if mda:
                parts += ["", "### Management's discussion (opening)", first_words(mda, WORDS["mda"])]
            if mq:
                parts += ["", "## From the quarterly report (10-Q filed %s, quarter ended %s)" % (tenq[1], tenq[4] or "n/a"),
                          "", "### Management's discussion (opening)", first_words(mq, WORDS["mda_q"])]
            body = "\n".join(parts) + "\n"
            with open(os.path.join(out, "packs", tk + ".md"), "w", encoding="utf-8") as f:
                f.write(body)
            with open(os.path.join(out, "figures", tk + ".md"), "w", encoding="utf-8") as f:
                f.write(head + "\n" + fig + "\n")
            qq = [x for x in quarters(sub, cd) if x[2] is not None]
            done.append({"ticker": tk, "name": row.get("nm"), "group": row["grp"], "rank": len(done) + 1,
                         "q_last": qq[-1][0] if qq else None, "q_n": len(qq),
                         "batch": len(done) % 5 + 1, "words": len(body.split()),
                         "parts": [k for k, v in (("comp", comp), ("risk", risk), ("mda", mda), ("mda_q", mq)) if v]})
        except Exception as e:  # noqa: BLE001
            notes.append("%s: %s" % (tk, type(e).__name__))
    json.dump(done, open(os.path.join(out, "set.json"), "w"), indent=1)
    json.dump([{"ticker": r["tk"], "name": r.get("nm")} for r in rows], open(os.path.join(out, "field_now.json"), "w"), indent=0)
    json.dump([{"ticker": r["tk"], "name": r.get("nm")} for r in prow], open(os.path.join(out, "field_past.json"), "w"), indent=0)
    w = [d["words"] for d in done]
    st = ["# Judgment pilot packs", "", "scan %s, field %d, past scan %s, past field %d" % (scan, len(rows), past, len(prow)),
          "packs %d, words total %d, median %d, min %d, max %d" % (len(done), sum(w), sorted(w)[len(w) // 2] if w else 0,
                                                                   min(w) if w else 0, max(w) if w else 0),
          "with competition excerpt %d, risk %d, 10-K discussion %d, 10-Q discussion %d" % tuple(
              sum(1 for d in done if k in d["parts"]) for k in ("comp", "risk", "mda", "mda_q")),
          "quarterly growth on file: %d of %d companies; newest quarter end from %s to %s; older than 2026-01-31: %d" % (
              sum(1 for d in done if d["q_n"]), len(done), min([d["q_last"] for d in done if d["q_last"]] or ["n/a"]),
              max([d["q_last"] for d in done if d["q_last"]] or ["n/a"]),
              sum(1 for d in done if d["q_last"] and d["q_last"] < "2026-01-31")),
          "groups: " + ", ".join("%s %d" % (g, sum(1 for d in done if d["group"] == g)) for g in sorted({d["group"] for d in done})),
          "skipped: " + ("; ".join(notes) if notes else "none")]
    open(os.path.join(out, "status.md"), "w").write("\n".join(st) + "\n")
    log("\n".join(st))


# ----------------------------------------------------------------------------------------- forecasts
def load_b(fdir, arm):
    out = {}
    for p in sorted(glob.glob(os.path.join(fdir, arm, "*.json"))):
        for r in json.load(open(p)):
            out[r["ticker"]] = r
    return out


def cmd_quotes(fdir, pdir):
    for arm in sorted(os.listdir(fdir)):
        if not os.path.isdir(os.path.join(fdir, arm)):
            continue
        n = ok = long_ = 0
        for tk, r in load_b(fdir, arm).items():
            p = os.path.join(pdir, tk + ".md")
            txt = re.sub(r"\s+", " ", open(p, encoding="utf-8").read()) if os.path.exists(p) else ""
            for q in (r.get("quotes") or {}).values():
                if not q:
                    continue
                n += 1
                q1 = re.sub(r"\s+", " ", q).strip().strip('"')
                ok += q1 in txt
                long_ += len(q1.split()) > 30
        log("%-22s quotes %4d, found word for word %4d (%.0f%%), over 30 words %d" % (arm, n, ok, 100.0 * ok / n if n else 0, long_))


# ----------------------------------------------------------------------------------------- statistics
def ranks_of(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2.0
        i = j + 1
    return r


def corr(a, b):
    n = len(a)
    if n < 5:
        return None
    ma, mb = sum(a) / n, sum(b) / n
    sa = sum((x - ma) ** 2 for x in a)
    sb = sum((y - mb) ** 2 for y in b)
    if sa <= 0 or sb <= 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sa * sb)


def spear(a, b):
    return corr(ranks_of(a), ranks_of(b)) if len(a) >= 5 else None


def boot(a, b, draws=2000, seed=7):
    rnd = random.Random(seed)
    n, out = len(a), []
    for _ in range(draws):
        ix = [rnd.randrange(n) for _ in range(n)]
        s = spear([a[i] for i in ix], [b[i] for i in ix])
        if s is not None:
            out.append(s)
    out.sort()
    return (out[int(0.05 * len(out))], out[int(0.95 * len(out)) - 1]) if len(out) > 50 else (None, None)


def fmt(x, d=2):
    return "n/a" if x is None else ("%+." + str(d) + "f") % x


def line(name, f, y, binary):
    """One line of statistics for forecasts f against outcomes y over the keys they share."""
    ks = sorted(k for k in f if k in y and f[k] is not None and y[k] is not None)
    if len(ks) < 8:
        return "%-26s n %3d: too few" % (name, len(ks))
    a, b = [float(f[k]) for k in ks], [float(y[k]) for k in ks]
    s = spear(a, b)
    lo, hi = boot(a, b)
    txt = "%-26s n %3d  rank corr %s [%s, %s]" % (name, len(ks), fmt(s), fmt(lo), fmt(hi))
    if binary:
        base = sum(b) / len(b)
        hit = sum(1 for x, t in zip(a, b) if (x > 0.5) == (t > 0.5)) / len(a)
        br = sum((x - t) ** 2 for x, t in zip(a, b)) / len(a)
        br0 = sum((base - t) ** 2 for t in b) / len(b)
        txt += "  base %.2f  mean forecast %.2f  hit %.0f%%  Brier %.3f (constant %.3f)" % (base, sum(a) / len(a), 100 * hit, br, br0)
    return txt


def thirds(f, x):
    ks = sorted((k for k in f if k in x and f[k] is not None and x[k] is not None), key=lambda k: f[k])
    n = len(ks) // 3
    if n < 3:
        return None
    return sum(x[k] for k in ks[-n:]) / n - sum(x[k] for k in ks[:n]) / n


# ----------------------------------------------------------------------------------------- outcomes (runner only)
def compound(ciks, scans_):
    from qs.backtest_support import read_json
    from triage import paths as P
    out = {c: 1.0 for c in ciks}
    live = set(ciks)
    used = 0
    for s in scans_:
        per = read_json(os.path.join(P.RETURNS, "%s.json.gz" % s)) or {}
        if not per:
            continue
        used += 1
        for c in list(live):
            v = per.get(c)
            if v is None:
                live.discard(c)
            else:
                out[c] *= 1 + v[0]
    return {c: v - 1 for c, v in out.items()}, used, len(ciks) - len(live)


def conviction(ciks):
    """{cik: number of high-conviction owners with a 3%+ position at 2026-09-30 and none at 2026-06-30}, and counts."""
    from qs.backtest_support import read_json
    from triage import paths as P
    held = {"2026-06-30": {}, "2026-09-30": {}}
    for p in sorted(glob.glob(os.path.join(P.OWNERS, "*.json.gz"))):
        for row in (read_json(p) or {}).get("rows") or []:
            per = str(row[2])[:10]
            if per in held:
                held[per].setdefault(str(row[0]), set()).add(str(row[4]))
    a, b = held["2026-06-30"], held["2026-09-30"]
    new = {c: 0 for c in ciks}
    for filer, cs in b.items():
        if filer not in a:
            continue
        for c in cs - a[filer]:
            if c in new:
                new[c] += 1
    return new, len(a), len(b)


def outcomes():
    from triage import panel as PN
    scan = scan_at(ASOF)
    rows = field(scan)
    by_tk = {r["tk"]: r for r in rows}
    later = [s for s in PN.months() if s >= scan]
    ret, used, gone = compound([r["cik"] for r in rows], later)
    past = scan_at(PAST)
    prow = field(past)
    pl = [s for s in PN.months() if past <= s < scan_at(PAST_END)]
    pret, pused, pgone = compound([r["cik"] for r in prow], pl)
    return {"scan": scan, "rows": rows, "by_tk": by_tk, "ret": ret, "used": used, "gone": gone, "last": later[-1],
            "past": past, "prow": prow, "pret": pret, "pused": pused, "pgone": pgone}


def med(v):
    v = sorted(v)
    n = len(v)
    return None if not n else (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0)


def cmd_score(fdir, out):
    os.makedirs(out, exist_ok=True)
    L = ["# Judgment pilot: scores (aggregate only)", ""]
    h = hashlib.sha256()
    files = sorted(glob.glob(os.path.join(fdir, "**", "*.json"), recursive=True))
    for p in files:
        h.update(os.path.relpath(p, fdir).encode())
        h.update(open(p, "rb").read())
    L.append("forecast files %d, sha256 %s" % (len(files), h.hexdigest()))
    O = outcomes()
    L.append("as-of scan %s, last scan %s, periods %d, field %d (left the panel on the way %d); past scan %s to %s, "
             "periods %d, field %d (left %d)" % (O["scan"], O["last"], O["used"], len(O["rows"]), O["gone"], O["past"],
                                                 scan_at(PAST_END), O["pused"], len(O["prow"]), O["pgone"]))
    # ---- part A: memory probes over the whole field
    L += ["", "## A. Memory probes (name only; outcome = return above the field's median)"]
    for tag, rows, ret in (("A1 past", O["prow"], O["pret"]), ("A2 clean", O["rows"], O["ret"])):
        m = med(list(ret.values()))
        y = {r["tk"]: (1.0 if ret[r["cik"]] > m else 0.0) for r in rows}
        x = {r["tk"]: ret[r["cik"]] - m for r in rows}
        L.append("%s window: field %d, median return %+.1f%%, spread (sd) %.1f pts" % (
            tag, len(rows), 100 * m, 100 * (sum((v - sum(x.values()) / len(x)) ** 2 for v in x.values()) / len(x)) ** 0.5))
        for p in sorted(glob.glob(os.path.join(fdir, "%s_*.json" % tag.split()[0]))):
            f = json.load(open(p))
            f = {k: v for k, v in f.items() if isinstance(v, (int, float))}
            L.append("  " + line(os.path.basename(p)[:-5], f, y, True))
            t = thirds(f, x)
            L.append("  %-26s top third minus bottom third %s pts; rank corr with the return %s" % (
                "", fmt(100 * t if t is not None else None, 1),
                fmt(spear(*zip(*[(f[k], x[k]) for k in f if k in x])) if len([k for k in f if k in x]) >= 8 else None)))
    # ---- part B: the test set
    st = json.load(open(os.path.join(fdir, "set.json")))
    tks = [s["ticker"] for s in st]
    rows = [O["by_tk"][t] for t in tks if t in O["by_tk"]]
    m = med([O["ret"][r["cik"]] for r in rows])
    xr = {r["tk"]: O["ret"][r["cik"]] - m for r in rows}
    y_beat = {k: (1.0 if v > 0 else 0.0) for k, v in xr.items()}
    y_acc, y_mar, dacc, base_acc = {}, {}, {}, {}
    for r in rows:
        try:
            sa, ca = company_data(r["cik"], ASOF)
            sb, cb = company_data(r["cik"], "2099-01-01")
            if ca is None or cb is None:
                continue
            qa, qb = quarters(sa, ca), quarters(sb, cb)
            qa = [q for q in qa if q[2] is not None]
            qb = [q for q in qb if q[2] is not None]
            if not qa or not qb or qb[-1][0] <= qa[-1][0]:
                continue
            y_acc[r["tk"]] = 1.0 if qb[-1][2] > qa[-1][2] else 0.0
            dacc[r["tk"]] = qb[-1][2] - qa[-1][2]
            if len(qa) >= 2:
                base_acc[r["tk"]] = -(qa[-1][2] - qa[-2][2])
            if qb[-1][3] is not None and qb[-1][4] is not None:
                y_mar[r["tk"]] = 1.0 if qb[-1][3] > qb[-1][4] else 0.0
        except Exception:  # noqa: BLE001
            continue
    new, n_a, n_b = conviction([r["cik"] for r in rows])
    newc = {r["tk"]: float(new[r["cik"]]) for r in rows} if n_b else {}
    L += ["", "## B. Test set", "companies %d with a return; median return %+.1f%%; spread of the excess (sd) %.1f pts" % (
        len(rows), 100 * m, 100 * (sum(v * v for v in xr.values()) / len(xr)) ** 0.5),
        "outcomes: sales growth accelerated %d of %d; margin up on a year earlier %d of %d; 13F filers with conviction "
        "rows at 2026-06-30 %d, at 2026-09-30 %d; companies with a new conviction holder %d of %d" % (
            sum(y_acc.values()), len(y_acc), sum(y_mar.values()), len(y_mar), n_a, n_b,
            sum(1 for v in newc.values() if v > 0), len(newc))]
    arms = sorted(a for a in os.listdir(fdir) if os.path.isdir(os.path.join(fdir, a)))
    F = {a: load_b(fdir, a) for a in arms}
    b1 = [a for a in arms if a.startswith("B1_")]
    if len(b1) >= 2:
        avg = {}
        for t in tks:
            if all(t in F[a] for a in b1):
                avg[t] = {k: sum(float(F[a][t][k]) for a in b1) / len(b1) for k in CHANCES}
                avg[t]["scores"] = {s: sum(float(F[a][t]["scores"][s]) for a in b1) / len(b1) for s in SCORES}
        F["B1_average"] = avg
        arms.append("B1_average")
    base = {"baseline_12m_price": {r["tk"]: {"p_beat": r.get("r12")} for r in rows},
            "baseline_reversal": {t: {"p_accel": v} for t, v in base_acc.items()}}
    for name, y, key, binary in (("p_beat", y_beat, "p_beat", True), ("p_accel", y_acc, "p_accel", True),
                                 ("p_margin", y_mar, "p_margin", True)):
        L += ["", "### %s" % name]
        for a in arms:
            L.append(line(a, {t: r.get(key) for t, r in F[a].items()}, y, True))
        for bn, bf in base.items():
            if any(key in v for v in bf.values()):
                f = {t: v.get(key) for t, v in bf.items()}
                ks = [k for k in f if f[k] is not None and k in y]
                s = spear([f[k] for k in ks], [y[k] for k in ks]) if len(ks) >= 8 else None
                L.append("%-26s n %3d  rank corr %s" % (bn, len(ks), fmt(s)))
    L += ["", "### p_beat against the size of the excess return (rank corr; top third minus bottom third, pts)"]
    for a in arms:
        f = {t: r.get("p_beat") for t, r in F[a].items()}
        ks = [k for k in f if f[k] is not None and k in xr]
        t3 = thirds(f, xr)
        L.append("%-26s n %3d  rank corr %s  thirds %s" % (a, len(ks), fmt(spear([f[k] for k in ks], [xr[k] for k in ks])),
                                                           fmt(100 * t3 if t3 is not None else None, 1)))
    f = {r["tk"]: r.get("r12") for r in rows}
    ks = [k for k in f if f[k] is not None]
    L.append("%-26s n %3d  rank corr %s" % ("baseline_12m_price", len(ks), fmt(spear([f[k] for k in ks], [xr[k] for k in ks]))))
    L += ["", "### Scores against outcomes (rank corr: excess return | sales acceleration, size | new conviction holders)"]
    for a in arms:
        if not any("scores" in r for r in F[a].values()):
            continue
        for s in SCORES + ("all four",):
            f = {}
            for t, r in F[a].items():
                sc = r.get("scores") or {}
                try:
                    f[t] = float(sc[s]) if s != "all four" else sum(float(sc[k]) for k in SCORES) / 4
                except (KeyError, TypeError, ValueError):
                    pass
            def rc(y):
                ks = [k for k in f if k in y]
                return fmt(spear([f[k] for k in ks], [y[k] for k in ks])) if len(ks) >= 8 else "n/a"
            L.append("%-18s %-11s  %s | %s | %s" % (a, s, rc(xr), rc(dacc), rc(newc) if newc else "n/a"))
    L += ["", "### Agreement between arms (rank corr over shared companies: p_beat, p_accel, p_margin | dominance, "
          "pricing, management, cycle)"]
    real = [a for a in arms if a != "B1_average"]
    for i, a in enumerate(real):
        for b in real[i + 1:]:
            ks = sorted(set(F[a]) & set(F[b]))
            if len(ks) < 8:
                continue
            ch = [fmt(spear([float(F[a][k][c]) for k in ks], [float(F[b][k][c]) for k in ks])) for c in CHANCES]
            sc = []
            for s in SCORES:
                try:
                    sc.append(fmt(spear([float(F[a][k]["scores"][s]) for k in ks], [float(F[b][k]["scores"][s]) for k in ks])))
                except (KeyError, TypeError, ValueError):
                    sc.append("n/a")
            L.append("%-18s %-18s n %2d  %s | %s" % (a, b, len(ks), " ".join(ch), " ".join(sc)))
    L += ["", "### Spread of the forecasts (sd of each chance; share of scores at 3)"]
    for a in real:
        v = list(F[a].values())
        sd = []
        for c in CHANCES:
            x = [float(r[c]) for r in v if r.get(c) is not None]
            mu = sum(x) / len(x) if x else 0
            sd.append("%.2f" % ((sum((t - mu) ** 2 for t in x) / len(x)) ** 0.5 if x else 0))
        sc = [float(r["scores"][s]) for r in v for s in SCORES if (r.get("scores") or {}).get(s) is not None]
        L.append("%-18s n %2d  %s | %s" % (a, len(v), " ".join(sd), ("%.0f%%" % (100.0 * sum(1 for t in sc if t == 3) / len(sc))) if sc else "n/a"))
    # ---- added after the first scoring run (descriptive, not registered): is the link of the scores with the
    # return more than size, past price change or plain figures?
    import numpy as np

    def resid(y, xs):
        A = np.column_stack([np.ones(len(y))] + xs)
        b, *_ = np.linalg.lstsq(A, np.array(y), rcond=None)
        return list(np.array(y) - A @ b)

    def partial(f, y, controls):
        ks = [k for k in f if k in y and all(k in c and c[k] is not None for c in controls) and f[k] is not None]
        if len(ks) < 12:
            return "n/a"
        rk = lambda d: ranks_of([float(d[k]) for k in ks])  # noqa: E731
        cs = [np.array(rk(c)) for c in controls]
        return fmt(corr(resid(rk(f), cs), resid(rk(y), cs)))
    fig = {"size": {r["tk"]: r.get("mc") for r in rows}, "12m price change": {r["tk"]: r.get("r12") for r in rows},
           "return on capital": {r["tk"]: r.get("roic") for r in rows}, "gross margin": {r["tk"]: r.get("gm") for r in rows},
           "price to sales": {r["tk"]: (r["mc"] / r["rev"]) if r.get("rev") and r["rev"] > 0 else None for r in rows},
           "earnings yield": {r["tk"]: (r["ni"] / r["mc"]) if r.get("ni") is not None and r.get("mc") else None for r in rows},
           "fall from high": {r["tk"]: r.get("dd") for r in rows}}
    L += ["", "## C. Added after the first scoring run (descriptive): scores, figures and the excess return",
          "rank corr of plain figures with the excess return:"]
    for n_, f in fig.items():
        ks = [k for k in f if f[k] is not None and k in xr]
        L.append("  %-18s n %2d  %s" % (n_, len(ks), fmt(spear([f[k] for k in ks], [xr[k] for k in ks])) if len(ks) >= 8 else "n/a"))
    L.append("per arm: rank corr of (all four scores | p_beat) with size, with 12m price change; then with the excess return "
             "after taking out 12m price change, and after taking out 12m price change, size and return on capital:")
    for a in arms:
        if not any("scores" in r for r in F[a].values()):
            continue
        for nm, f in (("all four", {t: sum(float(r["scores"][s2]) for s2 in SCORES) / 4 for t, r in F[a].items() if r.get("scores")}),
                      ("p_beat", {t: r.get("p_beat") for t, r in F[a].items()})):
            def rc2(y):
                ks = [k for k in f if k in y and y[k] is not None and f[k] is not None]
                return fmt(spear([f[k] for k in ks], [y[k] for k in ks])) if len(ks) >= 8 else "n/a"
            L.append("  %-18s %-8s  size %s  12m %s | excess %s -> %s -> %s" % (
                a, nm, rc2(fig["size"]), rc2(fig["12m price change"]), rc2(xr), partial(f, xr, [fig["12m price change"]]),
                partial(f, xr, [fig["12m price change"], fig["size"], fig["return on capital"]])))
    L.append("return on capital with the excess return after taking out 12m price change: %s" % partial(
        fig["return on capital"], xr, [fig["12m price change"]]))
    L.append("gross margin with the excess return after taking out 12m price change: %s" % partial(
        fig["gross margin"], xr, [fig["12m price change"]]))
    L.append("memory probes against size (the lists were in order of market value): rank corr of the forecast with "
             "size, of size with the return above the median, and of the forecast with that outcome after taking out size:")
    for tag, prow_, pret_ in (("A1", O["prow"], O["pret"]), ("A2", O["rows"], O["ret"])):
        m_ = med(list(pret_.values()))
        y_ = {r["tk"]: (1.0 if pret_[r["cik"]] > m_ else 0.0) for r in prow_}
        sz = {r["tk"]: r.get("mc") for r in prow_}
        ks0 = [k for k in sz if sz[k] is not None]
        L.append("  %s size with the outcome: %s" % (tag, fmt(spear([sz[k] for k in ks0], [y_[k] for k in ks0]))))
        for pth in sorted(glob.glob(os.path.join(fdir, "%s_*.json" % tag))):
            f_ = {k: v for k, v in json.load(open(pth)).items() if isinstance(v, (int, float))}
            ks1 = [k for k in f_ if k in sz and sz[k] is not None]
            L.append("  %-12s with size %s | with the outcome after taking out size %s" % (
                os.path.basename(pth)[:-5], fmt(spear([f_[k] for k in ks1], [sz[k] for k in ks1])), partial(f_, y_, [sz])))
    L.append("new conviction holders (count) with size: %s" % (fmt(spear(*zip(*[(newc[k], fig["size"][k]) for k in newc if fig["size"].get(k)]))) if newc else "n/a"))
    open(os.path.join(out, "status.md"), "w").write("\n".join(L) + "\n")
    log("\n".join(L))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "packs":
        cmd_packs(sys.argv[2])
    elif c == "quotes":
        cmd_quotes(sys.argv[2], sys.argv[3])
    elif c == "score":
        cmd_score(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
