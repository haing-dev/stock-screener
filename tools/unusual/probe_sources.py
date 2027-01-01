"""probe_sources: what the free public files give for the "unusual trades" track (plan v1, step 0) and how far back.
Reading aid only: no signal, no test, no result. For every source it prints whether the file answers, its size, its
column names and a row count; for dated sources the same over a ladder of dates, so the depth of the history shows.
No company name and no data value is printed (the one test symbol is a large stock named in the source's own example).

Sources: OCC (options clearing house) batch downloads; FINRA daily short-sale volume files; SEC insider-transactions
data sets, form index and fails-to-deliver files; the published informed-trading series; the price vendor's option
endpoints on the free plan (key from the environment; never printed).

usage: python3 tools/unusual/probe_sources.py OUT_DIR      (writes OUT_DIR/status.md)"""
import io
import os
import re
import sys
import time
import zipfile

import requests

OUT = sys.argv[1] if len(sys.argv) > 1 else "probe_out"
UA = {"User-Agent": "Mozilla/5.0 (research probe; plain HTTP client)"}
SEC_UA = {"User-Agent": os.environ.get("SEC_USER_AGENT") or ""}
KEY = os.environ.get("MASSIVE_API_KEY") or ""
L = []


def say(*a):
    s = " ".join(str(x) for x in a)
    s = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", "[masked]", s)
    if KEY:
        s = s.replace(KEY, "[key]")
    s = re.sub(r"apiKey=[^&\s]+", "apiKey=[key]", s)
    L.append(s)
    print(s, flush=True)


def get(url, headers=UA, timeout=60, tries=2):
    for k in range(tries):
        try:
            r = requests.get(url, headers=headers, timeout=timeout)
            return r
        except Exception as e:                      # noqa: BLE001
            err = "%s %s" % (type(e).__name__, str(e)[:100])
            time.sleep(2)
    return err


def table_facts(text, sep=None):
    """-> (header cells, number of data rows) of a delimited text"""
    lines = [x for x in text.splitlines() if x.strip()]
    if not lines:
        return [], 0
    sep = sep or ("|" if lines[0].count("|") > lines[0].count(",") else ",")
    return [c.strip().strip('"') for c in lines[0].split(sep)][:40], len(lines) - 1


def show(label, r, sep=None, head=True):
    if isinstance(r, str):
        say("  %-44s FAILED %s" % (label, r))
        return None
    ct = (r.headers.get("content-type") or "").split(";")[0]
    txt = r.text if ("text" in ct or "csv" in ct or "json" in ct or not ct) else ""
    hdr, n = table_facts(txt, sep) if txt and r.status_code == 200 else ([], 0)
    say("  %-44s status %s | %s | %d bytes | rows %d%s" % (
        label, r.status_code, ct or "-", len(r.content), n, (" | columns: " + "; ".join(hdr)) if head and hdr else ""))
    return txt


# ------------------------------------------------------------------ 1 OCC
say("## 1 OCC batch downloads (free)")
DATES = ["20261215", "20241216", "20210914", "20190531", "20160115", "20130115", "20100115", "20070116", "20040115"]
Q = ("https://marketdata.theocc.com/volume-query?reportDate=%s&format=csv&volumeQueryType=O&symbolType=%s&symbol=IBM"
     "&reportType=D&accountType=%s&productKind=OSTK&porc=%s%s")
say("volume query, one large stock, daily, every account type, calls and puts (the page's own example form):")
first = True
for d in DATES:
    t = show("date %s, by underlying" % d, get(Q % (d, "U", "ALL", "BOTH", "")), head=first)
    first = first and not t
say("variants on 2021-09-14:")
show("customer only, calls only", get(Q % ("20210914", "U", "C", "C", "")))
show("option symbol, with contract date", get(Q % ("20210914", "O", "C", "C", "&contractDt=20210917")))
show("weekly report", get((Q % ("20210914", "U", "ALL", "BOTH", "")).replace("reportType=D", "reportType=W")))
say("example links on OCC's other batch pages (tried as they stand):")
for page in ("Contract-Volume-Download", "Volume-by-Account-Type-Download", "Volume-by-Account-Type-Search", "Trade-Volume-Download",
             "Series-Search", "Volume-Statistics-Daily"):
    r = get("https://www.theocc.com/Market-Data/Batch-Processing/%s-Batch-Processing" % page)
    if isinstance(r, str):
        say("  page %-36s FAILED %s" % (page, r))
        continue
    urls = sorted(set(u.replace("&amp;", "&").rstrip(".,)") for u in re.findall(r"https://marketdata\.theocc\.com/[^\s\"'<>*]+", r.text)))
    say("  page %-36s status %s | example links found %d" % (page, r.status_code, len(urls)))
    for u in urls[:3]:
        say("    form: " + re.sub(r"symbol=[A-Z]+", "symbol=<one stock>", u)[:230])
        show("as it stands", get(u))
        old = re.sub(r"(reportDate|startDate|endDate|date)=\d{8}", lambda m: m.group(1) + "=20210914", u)
        if old != u:
            show("the same for 2021-09-14", get(old), head=False)
            show("the same for 2010-01-15", get(old.replace("20210914", "20100115")), head=False)

# ------------------------------------------------------------------ 2 FINRA
say("")
say("## 2 FINRA daily short-sale volume files (free)")
first = True
for d in ("20261215", "20210914", "20180815", "20150601", "20120601", "20100104", "20090901"):
    for pre, what in (("CNMS", "all off-exchange venues in one file"), ("FNSQ", "Nasdaq facility"), ("FNYX", "NYSE facility")):
        t = show("%s %s (%s)" % (d, pre, what), get("https://cdn.finra.org/equity/regsho/daily/%sshvol%s.txt" % (pre, d)), sep="|", head=first)
        first = first and not t

# ------------------------------------------------------------------ 3 SEC
say("")
say("## 3 SEC files (free; the agency's fair-access header is sent)")
if not SEC_UA["User-Agent"]:
    say("  no SEC user agent in the environment: skipped")
else:
    for q in ("2006q1", "2015q3", "2021q3", "2026q3"):
        r = get("https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/%s_form345.zip" % q, headers=SEC_UA)
        if isinstance(r, str) or r.status_code != 200:
            say("  insider transactions %s: %s" % (q, r if isinstance(r, str) else "status %s" % r.status_code))
            continue
        try:
            z = zipfile.ZipFile(io.BytesIO(r.content))
            parts = []
            for nm in z.namelist():
                if nm.lower().endswith(".tsv"):
                    with z.open(nm) as f:
                        hdr = f.readline().decode("utf-8", "replace").strip().split("\t")
                        n = sum(1 for _ in f)
                    parts.append("%s %d rows, %d columns" % (nm, n, len(hdr)))
                    if q == "2021q3" and nm.upper() in ("NONDERIV_TRANS.TSV", "SUBMISSION.TSV", "REPORTINGOWNER.TSV"):
                        say("    columns of %s: %s" % (nm, "; ".join(hdr)[:700]))
            say("  insider transactions %s: %d bytes | %s" % (q, len(r.content), " | ".join(parts)[:600]))
        except Exception as e:                      # noqa: BLE001
            say("  insider transactions %s: zip not readable (%s)" % (q, type(e).__name__))
        time.sleep(0.5)
    WANT = ("425", "SC TO-T", "SC 14D9", "PREM14A", "DEFM14A", "SC 13D", "SC 13D/A", "4", "144", "8-K")
    for y, qq in ((2010, 3), (2021, 3), (2026, 3)):
        r = get("https://www.sec.gov/Archives/edgar/full-index/%d/QTR%d/form.idx" % (y, qq), headers=SEC_UA, timeout=120)
        if isinstance(r, str) or r.status_code != 200:
            say("  form index %dQ%d: %s" % (y, qq, r if isinstance(r, str) else "status %s" % r.status_code))
            continue
        cnt = {}
        for line in r.text.splitlines():
            ft = line[:12].strip()
            if ft in WANT:
                cnt[ft] = cnt.get(ft, 0) + 1
        say("  form index %dQ%d: %d bytes | filings by form: %s" % (y, qq, len(r.content), ", ".join("%s %d" % (k, cnt.get(k, 0)) for k in WANT)))
        time.sleep(0.5)
    for nm in ("cnsfails202109a", "cnsfails201006a", "cnsfails200412a"):
        r = get("https://www.sec.gov/files/data/fails-deliver-data/%s.zip" % nm, headers=SEC_UA)
        say("  fails-to-deliver %s: %s" % (nm, r if isinstance(r, str) else "status %s, %d bytes" % (r.status_code, len(r.content))))
        time.sleep(0.5)

# ------------------------------------------------------------------ 4 the published informed-trading series
say("")
say("## 4 Published informed-trading series (free)")
r = get("https://bogousslavsky.github.io/data")
if isinstance(r, str):
    say("  page FAILED " + r)
else:
    links = sorted(set(re.findall(r'href="([^"]+\.(?:csv|zip|gz|parquet|dta|sas7bdat|txt)[^"]*)"', r.text, re.I)) |
                   set(re.findall(r'href="(https?://(?:www\.)?(?:dropbox|drive\.google|osf)[^"]+)"', r.text, re.I)))
    say("  page status %s | data links found %d" % (r.status_code, len(links)))
    for u in links[:12]:
        say("    link: " + u[:200])

# ------------------------------------------------------------------ 5 the price vendor's option endpoints, free plan
say("")
say("## 5 Price vendor, option endpoints on the plan in use")
if not KEY:
    say("  no key in the environment: skipped")
else:
    for base in ("https://api.massive.com", "https://api.polygon.io"):
        ok = False
        for as_of, a, b in (("2025-06-02", "2025-06-02", "2025-07-15"), ("2024-01-16", "2024-01-16", "2024-02-29"),
                            ("2021-09-01", "2021-09-01", "2021-10-15")):
            r = get("%s/v3/reference/options/contracts?underlying_ticker=IBM&as_of=%s&expired=true&limit=50&apiKey=%s" % (base, as_of, KEY))
            if isinstance(r, str):
                say("  %s contracts list as of %s FAILED %s" % (base.split("//")[1], as_of, r))
                break
            try:
                js = r.json()
            except Exception:                       # noqa: BLE001
                js = {}
            res = js.get("results") or []
            ok = ok or r.status_code == 200
            say("  %s contracts of one large stock as of %s: status %s | contracts returned %d | fields: %s" % (
                base.split("//")[1], as_of, r.status_code, len(res),
                "; ".join(sorted(res[0].keys())) if res else str(js.get("status") or js.get("error") or "-")[:120]))
            time.sleep(13)                          # five calls a minute on the free plan
            if res:
                r2 = get("%s/v2/aggs/ticker/%s/range/1/day/%s/%s?apiKey=%s" % (base, res[0].get("ticker"), a, b, KEY))
                try:
                    j2 = r2.json()
                except Exception:                   # noqa: BLE001
                    j2 = {}
                rr = j2.get("results") or []
                say("    daily bars of one of them over the next six weeks: status %s | bars %d | fields: %s" % (
                    getattr(r2, "status_code", "-"), len(rr),
                    "; ".join(sorted(rr[0].keys())) if rr else str(j2.get("status") or j2.get("message") or "-")[:120]))
                time.sleep(13)
        if ok:
            break

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "status.md"), "w", encoding="utf-8") as f:
    f.write("# probe of the free sources for the unusual-trades track (reading aid, no result)\n\n```\n" + "\n".join(L) + "\n```\n")
