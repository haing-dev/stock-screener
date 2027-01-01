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
_UA_RAW = os.environ.get("SEC_USER_AGENT") or ""
SEC_UA = {"User-Agent": " ".join(_UA_RAW.split())}           # the secret can carry a line end: one line, single spaces
PRIVATE = sorted({t for t in re.split(r"[^A-Za-z0-9@._-]+", _UA_RAW) if len(t) >= 3}, key=len, reverse=True)
KEY = os.environ.get("MASSIVE_API_KEY") or ""
L = []


def say(*a):
    s = " ".join(str(x) for x in a)
    s = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", "[masked]", s)
    s = re.sub(r"header value.*", "header value [withheld]", s)      # a client error can quote a header: never print it
    for t in PRIVATE:                                                # nor any word of the private user agent
        s = re.sub(re.escape(t), "[masked]", s, flags=re.I)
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
            # for a request that carries the private header only the kind of error is kept, never its text
            err = type(e).__name__ if headers is SEC_UA else "%s %s" % (type(e).__name__, str(e)[:100])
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
    try:
        txt = r.content.decode("utf-8") if r.content[:2] != b"PK" else ""
    except UnicodeDecodeError:
        txt = ""
    hdr, n = table_facts(txt, sep) if txt and r.status_code == 200 else ([], 0)
    tiny = (" | the source's message: " + re.sub(r"[^A-Za-z ,.]", " ", txt)[:70].strip()) if txt and len(r.content) < 200 else ""
    say("  %-44s status %s | %s | %d bytes | rows %d%s%s" % (
        label, r.status_code, ct or "-", len(r.content), n,
        (" | columns: " + "; ".join(h[:28] for h in hdr)[:420]) if head and hdr and not tiny else "", tiny))
    return txt if n > 0 and not tiny else ""


# ------------------------------------------------------------------ 1 OCC
say("## 1 OCC batch downloads (free)")
DATES = ["20261215", "20261102", "20260915", "20260615", "20260115", "20250615", "20241216", "20210914", "20190531", "20100115"]
Q = ("https://marketdata.theocc.com/volume-query?reportDate=%s&format=csv&volumeQueryType=O&symbolType=%s&symbol=IBM"
     "&reportType=D&accountType=%s&productKind=OSTK&porc=%s%s")
say("volume query, one large stock, daily, every account type, calls and puts (the page's own example form):")
first = True
for d in DATES:
    t = show("date %s, by underlying" % d, get(Q % (d, "U", "ALL", "BOTH", "")), head=first)
    first = first and not t
say("variants on 2026-12-15:")
show("customer only, calls only", get(Q % ("20261215", "U", "C", "C", "")))
show("option symbol, with contract date", get(Q % ("20261215", "O", "C", "C", "&contractDt=20261218")))
show("weekly report", get((Q % ("20261215", "U", "ALL", "BOTH", "")).replace("reportType=D", "reportType=W")))
show("monthly report", get((Q % ("20261130", "U", "ALL", "BOTH", "")).replace("reportType=D", "reportType=M")))
say("the other batch downloads, by the forms on OCC's pages, over the same ladder of dates:")
FORMS = (("contract volume (every series, one day)", "https://marketdata.theocc.com/cont-volume-download?reportDate=%s&format=txt"),
         ("trade volume (one day)", "https://marketdata.theocc.com/trade-volume-download?reportDate=%s&format=txt"),
         ("volume by account type (one day)", "https://marketdata.theocc.com/onn-volume-download?productKind=options&reportType=D"
                                               "&reportDate=%s&reportFormat=volume&issues=all&reportView=raw"))
for lab, form in FORMS:
    first = True
    for d in ("20261215", "20260615", "20250615", "20210914", "20160115", "20100115", "20050114"):
        r = get(form % d, timeout=120)
        t = show("%s, %s" % (lab[:30], d), r, head=first)
        if first and t:
            say("    a line has %d cells; first cells of the header: %s" % (
                len(re.split(r"[,|\t]|\s{2,}", t.splitlines()[1] if len(t.splitlines()) > 1 else "")), t.splitlines()[0][:160]))
        first = first and not t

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
        u = u.replace("&amp;", "&")
        say("    link: " + u.split("?")[0][:120])
        if "ITI" in u:
            r2 = get(u.replace("dl=0", "dl=1"), timeout=180)
            if isinstance(r2, str) or r2.status_code != 200 or r2.content[:2] != b"PK":
                say("      download: %s" % (r2 if isinstance(r2, str) else "status %s, %d bytes, not a zip" % (r2.status_code, len(r2.content))))
            else:
                z = zipfile.ZipFile(io.BytesIO(r2.content))
                say("      download ok: %d bytes | files: %s" % (len(r2.content), "; ".join("%s (%d bytes)" % (i.filename, i.file_size) for i in z.infolist())[:400]))
                for i in z.infolist():
                    if i.filename.lower().endswith(".csv"):
                        with z.open(i) as f:
                            hdr = f.readline().decode("utf-8", "replace").strip()
                            n = sum(1 for _ in f)
                        say("      %s: %d rows | columns: %s" % (i.filename, n, hdr[:300]))

# ------------------------------------------------------------------ 5 the price vendor's option endpoints, free plan
say("")
say("## 5 Price vendor, option endpoints on the plan in use")
if not KEY:
    say("  no key in the environment: skipped")
else:
    for base in ("https://api.massive.com", "https://api.polygon.io"):
        ok = False
        for as_of, a, b in (("2026-11-02", "2026-11-02", "2026-12-15"), ("2025-06-02", "2025-06-02", "2025-07-15"),
                            ("2025-02-03", "2025-02-03", "2025-03-14"), ("2021-09-01", "2021-09-01", "2021-10-15")):
            r = get("%s/v3/reference/options/contracts?underlying_ticker=IBM&as_of=%s&contract_type=call&expiration_date.gte=%s&sort=expiration_date&order=asc&limit=60&apiKey=%s" % (base, as_of, as_of, KEY))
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
                r2 = get("%s/v2/aggs/ticker/%s/range/1/day/%s/%s?apiKey=%s" % (
                    base, sorted([x for x in res if x.get("expiration_date") == res[-1].get("expiration_date")] or res,
                                 key=lambda x: x.get("strike_price") or 0)[len([x for x in res if x.get("expiration_date") == res[-1].get("expiration_date")] or res) // 2].get("ticker"), a, b, KEY))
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
