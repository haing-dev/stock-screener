"""Packs of the judgment round (registration sections 22.2 to 22.6; judge-1.0.1).

For each desk company and scan, up to three packs from the SEC's files: full (header, three lines, figures, report
excerpts), figures (header, three lines, figures) and name (header, three lines). Only filings and facts filed before
the scan day are read. A pack holds no price, market value, return, rank against other companies or scan day. A
pack's identity is the sha256 of its text (UTF-8).

The text reader starts from the judgment pilot's (tools/equity/judge/pilot.py: html_text, section, first_words,
competition). Changes, each shown on invented text in tests/desk_judge_smoke.py:
  R1 a business or risk section ends at the next of Item 1A, 1B, 1C, 2 or 3 (the pilot needed Item 1A for the
     business section, so a filer without risk factors, as smaller reporting companies may be, had no section);
  R2 'PART I' may stand on the same line before 'Item 1' (the pilot needed the line to start with 'Item');
  R3 'Items 1 and 2. Business and Properties' and 'Item 1. Description of Business' open the business section.
Nothing else in the reader is changed."""
import hashlib
import importlib.util
import math
import os
import re
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "packs-1.0.1"                      # 1.0.1: quotes on word edges inside one excerpt (check S7)
WORDS = {"business": 1300, "competition": 500, "risk": 300, "mda": 1000, "mda_q": 900}
MIN_BUSINESS = 800
TENK_DAYS = 460
SAME_DAY = 6
MARGIN_LAG, MARGIN_TOL = 274, 10
EXCERPTS = "## Report excerpts"

# 22.3: the fixed table of plain characters (typographic quotation marks, apostrophes, dashes, spaces)
PLAIN = {}
for _c in "\u2018\u2019\u201a\u201b\u2032\u02bc":
    PLAIN[_c] = "'"
for _c in "\u201c\u201d\u201e\u201f\u2033\u00ab\u00bb":
    PLAIN[_c] = '"'
for _c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe58\ufe63\uff0d":
    PLAIN[_c] = "-"
for _c in "\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f\u205f\u3000":
    PLAIN[_c] = " "
_TABLE = str.maketrans(PLAIN)


def plain(s):
    return s.translate(_TABLE)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def code_sha():
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _d(s):
    return date.fromisoformat(s[:10])


# ----------------------------------------------------------------------------------------- the desk (section 2)
def zla_ranges():
    import qs
    repo = os.path.dirname(os.path.dirname(os.path.abspath(qs.__file__)))     # the repository that holds qs/
    p = os.path.join(repo, "tools", "equity", "verified", "sectors.py")
    spec = importlib.util.spec_from_file_location("ver_sectors_judge", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.RULES["ZLA"]["ranges"]


def desk(scan, panel=None):
    """The hard-technology desk at a scan: companies of the Triage panel with a SIC code in rule ZLA, price $5 or
    more, $2m or more traded a day, market value known. Ordered by market value, largest first; equal values: the
    lower SEC number first (17.1). Each row: cik (str, no leading zeros), tk, nm, sic, grp, mc, dd."""
    from qs.industry import in_ranges
    if panel is None:
        from triage import panel as PN
        panel = PN.load(scan) or {}
    rng = zla_ranges()
    rows = []
    for cik, r in (panel.get("companies") or {}).items():
        if not r.get("mc") or r.get("px") is None or r["px"] < 5 or (r.get("adv") or 0) < 2e6:
            continue
        hit = in_ranges(r.get("sic"), rng)
        if hit:
            rows.append({"cik": str(int(cik)), "tk": r.get("tk"), "nm": r.get("nm"), "sic": r.get("sic"),
                         "grp": hit[2], "mc": r["mc"], "dd": r.get("dd")})
    rows.sort(key=lambda r: (-r["mc"], int(r["cik"])))
    return rows


def halves(rows):
    """Size halves in the order of 17.1 (rows already in that order); the larger half takes the odd company."""
    k = (len(rows) + 1) // 2
    return [r["cik"] for r in rows[:k]], [r["cik"] for r in rows[k:]]


# ----------------------------------------------------------------------------------------- filing text
def html_text(raw):
    from bs4 import BeautifulSoup
    h = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    h = re.sub(r"(?i)</(p|div|tr|li|h[1-6])\s*>", lambda m: "</%s>\n@@NL@@\n" % m.group(1), h)
    h = re.sub(r"(?i)<br\s*/?>", "\n@@NL@@\n", h)
    soup = BeautifulSoup(h, "lxml")
    for t in soup(["script", "style", "head", "ix:header"]):
        t.decompose()
    txt = soup.get_text(" ").replace("\xa0", " ")
    parts = [re.sub(r"\s+", " ", p).strip() for p in txt.split("@@NL@@")]
    return "\n".join(p for p in parts if p)


SEP = r"\s*[\.\:\-\u2013\u2014]?\s*"
PART1 = r"(?:part\s*i\b" + SEP + r")?"                                           # R2
END1 = r"(?mi)^\s*" + PART1 + r"items?\s*(1a|1b|1c|2|3)\b" + SEP + r"(risk|unresolved|cyber|propert|legal)"   # R1
PAT = {
    "business": (r"(?mi)^\s*" + PART1 + r"items?\s*1(?:\s*(?:and|&)\s*2)?" + SEP + r"(?:description\s+of\s+)?business\b",
                 END1),                                                          # R3
    "risk": (r"(?mi)^\s*" + PART1 + r"item\s*1a" + SEP + r"risk\s*factors",
             r"(?mi)^\s*item\s*(1b|1c|2|3)\b" + SEP + r"(unresolved|cyber|propert|legal)"),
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


def reports(filings, scan):
    """(newest 10-K filed in the 460 days before the scan day, newest 10-Q filed after it and before the scan day)."""
    lo = (_d(scan) - timedelta(days=TENK_DAYS)).isoformat()
    k = sorted((x for x in filings if x[0] == "10-K" and lo <= x[1] < scan), key=lambda x: (x[1], x[2]))
    tenk = k[-1] if k else None
    q = sorted((x for x in filings if x[0] == "10-Q" and x[1] < scan and tenk is not None and x[1] > tenk[1]),
               key=lambda x: (x[1], x[2]))
    return tenk, (q[-1] if q else None)


# ----------------------------------------------------------------------------------------- figures
def pc(v):
    return "n/a" if v is None else "%+.1f%%" % (100 * v)


def pct(v):
    return "n/a" if v is None else "%.1f%%" % (100 * v)


def money(v):
    return "{:,.0f}".format(v / 1e6)


def other_line(cd, scan):
    """Gross margin (gross profit over sales, last four quarters) and the engine's roc, gr3, c04q, b01, fcfm. The
    engine drops accounts whose year end is more than 640 days back; the gross margin follows it."""
    from screens import base
    from screens.ver import account_measures
    m = account_measures(cd, scan)
    gm = None
    if m.get("fy") is not None and not m.get("stale"):
        gp, rv = base.ttm(cd, "gross_profit"), base.ttm(cd, "revenue")
        if gp is not None and rv and rv > 0:
            gm = gp / rv
    c04 = m.get("c04q")
    b01 = m.get("b01")
    return ("- gross margin %s; return on capital %s; sales growth over three years %s a year; share count change over "
            "three years %s; net debt to cash earnings %s; free cash flow margin %s." % (
                pct(gm), pct(m.get("roc")), pc(m.get("gr3")), pc(c04 - 1.0) if c04 is not None else "n/a",
                ("%.1fx" % b01) if b01 is not None else "n/a", pct(m.get("fcfm"))))


def figures_block(sub, cd, scan, table):
    L = ["## Figures as filed (US$ million)", "", "### Annual", "(fiscal year, sales, growth, operating margin)"]
    lab = cd.latest_fy()
    for k in range(3, -1, -1):
        y = lab - k
        rv, r0, op = cd.get("revenue", y), cd.get("revenue", y - 1), cd.get("operating_income", y)
        if rv is None:
            continue
        L.append("- FY%s: sales %s, growth %s, operating margin %s" % (
            y, money(rv), pc(rv / r0 - 1) if r0 and r0 > 0 else "n/a", pct(op / rv) if op is not None and rv else "n/a"))
    L += ["", "### Quarterly", "(quarter end, sales, growth on a year earlier, operating margin)"]
    for en, v, g, om, _om0 in table:
        L.append("- %s: sales %s, growth %s, operating margin %s" % (en[:10], money(v), pc(g), pct(om)))
    if not table:
        L.append("- not available")
    L += ["", "### Other", other_line(cd, scan)]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------- the three lines (22.5)
def chance_info(table, report_ends):
    """table = the last six quarters; report_ends = the period ends of the reports excerpted (None: not known).
    -> dict(q_end, q_growth, accel, margin, margin_prev_end)."""
    if not table:
        return {"q_end": None, "q_growth": None, "accel": False, "margin": False, "margin_prev_end": None}
    en, _v, g, _om, _om0 = table[-1]
    e = _d(en)
    ok = g is not None and all(r is not None and (e - _d(r)).days >= -SAME_DAY for r in report_ends)
    prev = None
    for en2, _v2, _g2, om2, _o0 in table[:-1]:
        if abs((e - _d(en2)).days - MARGIN_LAG) <= MARGIN_TOL and om2 is not None:
            prev = en2[:10]
    return {"q_end": en[:10], "q_growth": g, "accel": bool(ok), "margin": bool(ok and prev),
            "margin_prev_end": prev if ok else None}


def lines(info, have_accounts):
    if not have_accounts or info["q_end"] is None:
        first = "Newest quarter in the accounts: none."
    else:
        first = "Newest quarter in the accounts: ends %s." % info["q_end"]
    second = "Sales chance: asked." if info["accel"] else "Sales chance: not asked."
    third = ("Margin chance: asked. The same quarter a year earlier ended %s." % info["margin_prev_end"]
             if info["margin"] else "Margin chance: not asked.")
    return "\n".join([first, second, third])


def header(name, tk, grp):
    return "# %s (%s)\n\nIndustry group: %s." % (name or "n/a", tk or "n/a", grp or "n/a")


# ----------------------------------------------------------------------------------------- one company
def build(row, scan, sf):
    """All packs of one desk company at a scan. -> dict: cik, scan, parts (header, lines, figures, excerpts),
    texts {full, figures, name} (None where there is none), sha {...}, info (counts and the chance lines)."""
    cik = row["cik"]
    name = sf.name_on(cik, scan)
    head = plain(header(name, row.get("tk"), row.get("grp")))
    sub, cd = sf.company_data(cik, scan)
    have = cd is not None and cd.latest_fy() is not None
    table = []
    if have:
        from desks.secfacts import quarters
        table = quarters(sub, cd)[-6:]
    reason, excerpts, ends, words = None, None, [], {}
    tenk = tenq = None
    if not have:
        reason = "no accounts"
    else:
        lo = (_d(scan) - timedelta(days=TENK_DAYS)).isoformat()
        tenk, tenq = reports(sf.filings(cik, since=lo), scan)
        if tenk is None:
            reason = "no 10-K in the 460 days"
    if reason is None:
        txt = html_text(sf.doc_bytes(cik, tenk[2], tenk[3]))
        bus = section(txt, "business")
        words["business_found"] = len(bus.split())
        if len(bus.split()) < MIN_BUSINESS:
            reason = "business section under 800 words"
        else:
            kend = tenk[4] or None
            tag_k = "10-K, period ended %s" % (kend or "n/a")
            parts = [EXCERPTS, "", "### Business (opening), " + tag_k, first_words(bus, WORDS["business"])]
            ends.append(kend)
            comp = competition(bus, WORDS["business"])
            risk, mda = section(txt, "risk"), section(txt, "mda")
            if comp:
                parts += ["", "### Competition (excerpt), " + tag_k, comp]
            if risk:
                parts += ["", "### Risk factors (opening), " + tag_k, first_words(risk, WORDS["risk"])]
            if mda:
                parts += ["", "### Management's discussion (opening), " + tag_k, first_words(mda, WORDS["mda"])]
            mq = ""
            if tenq is not None:
                mq = section(html_text(sf.doc_bytes(cik, tenq[2], tenq[3])), "mda_q")
                if mq:
                    parts += ["", "### Management's discussion (opening), 10-Q, period ended %s" % (tenq[4] or "n/a"),
                              first_words(mq, WORDS["mda_q"])]
                    ends.append(tenq[4] or None)
            excerpts = plain("\n".join(parts))
            words.update(comp=bool(comp), risk=bool(risk), mda=bool(mda), mda_q=bool(mq))
    full_ok = reason is None
    info = chance_info(table, ends) if full_ok else dict(chance_info(table, []), accel=False, margin=False,
                                                         margin_prev_end=None)
    ln = plain(lines(info, have))
    fig = plain(figures_block(sub, cd, scan, table)) if full_ok else None
    texts = {"name": head + "\n\n" + ln + "\n"}
    if full_ok:
        texts["figures"] = head + "\n\n" + ln + "\n\n" + fig + "\n"
        texts["full"] = head + "\n\n" + ln + "\n\n" + fig + "\n\n" + excerpts + "\n"
    else:
        texts["figures"] = texts["full"] = None
    info.update(reason=reason, have_accounts=have, words=words,
                tenk=(tenk[1], tenk[4]) if tenk else None, tenq=(tenq[1], tenq[4]) if tenq else None)
    return {"cik": cik, "scan": scan, "grp": row.get("grp"),
            "parts": {"header": head, "lines": ln, "figures": fig, "excerpts": excerpts},
            "texts": texts, "sha": {k: (sha(v) if v else None) for k, v in texts.items()}, "info": info}


def decoy_text(true_pack, donor_pack):
    """22.19: the donor's full pack with one change, the header is the true company's."""
    p = donor_pack["parts"]
    return true_pack["parts"]["header"] + "\n\n" + p["lines"] + "\n\n" + p["figures"] + "\n\n" + p["excerpts"] + "\n"


def excerpts_of(text):
    i = text.find("\n" + EXCERPTS + "\n")
    return text[i + 1:] if i >= 0 else ""


def norm_ws(s):
    return re.sub(r"\s+", " ", s).strip()


def excerpt_bodies(ex):
    """The bodies of the excerpts under 'Report excerpts' (each excerpt's text without its '### ' heading)."""
    bodies, cur = [], None
    for ln in ex.split("\n"):
        if ln.startswith("### "):
            if cur is not None:
                bodies.append("\n".join(cur))
            cur = []
        elif cur is not None:
            cur.append(ln)
    if cur is not None:
        bodies.append("\n".join(cur))
    return bodies


def quote_found(quote, pack_text):
    """22.10: one stretch of 4 to 30 words found word for word under 'Report excerpts'; runs of white space count
    as one space and the table of 22.3 is applied; nothing else is changed. Word for word (check S7): inside one
    excerpt's body (not its heading, not across two excerpts), and a quote that starts or ends with a letter or
    digit must start or end on a word's edge."""
    if not isinstance(quote, str):
        return False
    q = norm_ws(plain(quote))
    n = len(q.split())
    if n < 4 or n > 30:
        return False
    ex = excerpts_of(pack_text)
    if not ex:
        return False
    pat = (r"(?<!\w)" if re.match(r"\w", q) else "") + re.escape(q) + (r"(?!\w)" if re.search(r"\w$", q) else "")
    return any(re.search(pat, norm_ws(plain(b))) for b in excerpt_bodies(ex))


def order_key(tag, scan, cik):
    """sha256(tag + '|' + scan + '|' + SEC number) read as a number (hex strings of equal length sort the same)."""
    return hashlib.sha256(("%s|%s|%s" % (tag, scan, cik)).encode("ascii")).hexdigest()


def second_pick(scan, cik):
    return int(order_key("second", scan, cik), 16) % 5 == 0


def rehearsal_key(cik):
    return hashlib.sha256(("rehearsal|%s" % cik).encode("ascii")).hexdigest()


def is_nan(x):
    return isinstance(x, float) and math.isnan(x)
