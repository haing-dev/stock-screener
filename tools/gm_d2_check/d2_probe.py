"""D2 fourth attempt, step 1: names-only probe of the DMO's Treasury bill reports (gm/CHANGES.md "data: UK 3-month rate,
fourth attempt for D2 ...", step 1 registered in d6d06a5 BEFORE it runs). Stdlib only.
Prints names, counts and dates only: no yield, price, amount or other number of a tender row is printed or stored.
"""
import collections
import html.parser
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from tools.gm_live import rates as RT  # noqa: E402

URLS = [("P1", "https://www.dmo.gov.uk/data/XmlDataReport?reportCode=D2.2A"),
        ("P2", "https://www.dmo.gov.uk/data/XmlDataReport?reportCode=D2.2D"),
        ("P3", "https://www.dmo.gov.uk/data/ExportReport?reportCode=D2.2A"),
        ("P4", "https://www.dmo.gov.uk/data/pdfdatareport?reportCode=D2.2A"),
        ("P5", "https://www.dmo.gov.uk/data/treasury-bills/tender-results")]
SAFE = re.compile(r"(date|from|to|start|end|code|format|report|type|period)", re.I)


def fetch(url):
    req = urllib.request.Request(url, headers=RT.UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, r.headers.get("Content-Type", ""), r.read()


def _l(tag):
    return tag.rsplit("}", 1)[-1]


def xml_names(data):
    root = ET.fromstring(data)
    count = collections.Counter()
    attrs = collections.defaultdict(set)
    leaves = collections.defaultdict(set)
    dates = collections.defaultdict(list)
    fielded = collections.Counter()
    for el in root.iter():
        n = _l(el.tag)
        count[n] += 1
        f = {}
        for k, v in el.attrib.items():
            attrs[n].add(_l(k))
            f[_l(k)] = v
        for ch in el:
            if len(ch) == 0:
                leaves[n].add(_l(ch.tag))
                if ch.text and ch.text.strip():
                    f[_l(ch.tag)] = ch.text.strip()
        if f:
            fielded[n] += 1
        for k, v in f.items():
            if "DATE" in k.upper():
                d = RT.date_of(v)
                if d:
                    dates["%s/%s" % (n, k)].append(d)
    row = fielded.most_common(1)[0] if fielded else (None, 0)
    return {"elements": dict(count), "attributes": {k: sorted(v) for k, v in attrs.items()},
            "leaf_children": {k: sorted(v) for k, v in leaves.items()}, "row_element": row[0], "rows": row[1],
            "date_fields": {k: [str(min(v)), str(max(v)), len(v)] for k, v in dates.items()}}


class _H(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.title, self.in_title, self.fields, self.links, self.sel, self.opts, self.in_opt = "", False, [], [], None, {}, False

    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "title":
            self.in_title = True
        if tag in ("input", "select", "textarea") and a.get("name"):
            self.fields.append("%s:%s(%s)" % (tag, a.get("name"), a.get("type", "")))
            if tag == "select":
                self.sel = a.get("name")
                self.opts[self.sel] = []
        if tag == "option":
            self.in_opt = True
        for k in ("href", "action", "src", "data-url"):
            v = a.get(k) or ""
            if re.search(r"reportCode|ExportReport|XmlDataReport|parameters", v, re.I):
                self.links.append(v)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "select":
            self.sel = None
        if tag == "option":
            self.in_opt = False

    def handle_data(self, d):
        if self.in_title:
            self.title += d.strip()
        if self.in_opt and self.sel and d.strip():
            self.opts[self.sel].append(d.strip()[:60])


def link_names(u):
    p = urllib.parse.urlsplit(u)
    q = urllib.parse.parse_qsl(p.query, keep_blank_values=True)
    out = []
    for k, v in q:
        if k.lower() == "parameters":                          # nested '&NAME=value' list
            inner = urllib.parse.parse_qsl(v.lstrip("&"), keep_blank_values=True)
            out.append("parameters[" + ", ".join(
                "%s=%s" % (a, b if (SAFE.search(a) or RT.date_of(b)) else "...") for a, b in inner) + "]")
        else:
            out.append("%s=%s" % (k, v if (SAFE.search(k) or RT.date_of(v)) else "..."))
    return "%s ? %s" % (p.path, "; ".join(out))


def html_names(data):
    h = _H()
    h.feed(data.decode("utf-8", errors="replace"))
    return {"title": h.title[:200], "form_fields": h.fields[:80],
            "select_options": {k: v[:40] for k, v in h.opts.items()},
            "links": sorted(set(link_names(u) for u in h.links))[:80]}


def probe(out_dir):
    res = []
    for pid, url in URLS:
        r = {"id": pid, "url": url}
        try:
            st, ct, data = fetch(url)
            r.update(status=st, content_type=ct, bytes=len(data))
            head = data[:400].lstrip().lower()
            if head.startswith(b"<?xml") or (head.startswith(b"<") and b"<html" not in head and b"<!doctype" not in head):
                try:
                    r["xml"] = xml_names(data)
                except ET.ParseError as e:
                    r["xml_error"] = str(e)[:160]
                    r["html"] = html_names(data)
            elif b"<html" in head or b"<!doctype" in head or "html" in ct:
                r["html"] = html_names(data)
            else:
                r["first_line"] = data.decode("utf-8", errors="replace").splitlines()[0][:400] if data else ""
        except Exception as e:                                   # noqa: BLE001
            r["error"] = "%s: %s" % (type(e).__name__, str(e)[:200])
        res.append(r)
    with open(os.path.join(out_dir, "probe.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)
    L = ["# D2 fourth attempt, step 1: names-only probe of the DMO reports", "",
         "Registered in gm/CHANGES.md (d6d06a5) BEFORE it ran. Names, counts and dates only; no tender number printed.", ""]
    for r in res:
        L.append("## %s %s" % (r["id"], r["url"]))
        L.append("```")
        L.append(json.dumps({k: v for k, v in r.items() if k not in ("id", "url")}, indent=1, default=str)[:6000])
        L.append("```")
        L.append("")
    open(os.path.join(out_dir, "status.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0
