"""Download every free series the monitor board reads into cache/macro/raw/monitor/ (MONITOR_PROTOCOL.md part 1).
Reuses the helpers of macro/fetch.py and macro/fetch_research.py (unchanged). Each source fails on its own; monitor/
manifest.json says what worked. Files already present (restored from branch monitor-data) are kept when a download fails,
so the board never loses history because a site is down for a week.

Run: python -m macro.run monitor_fetch    (GitHub Actions; needs network; FRED_API_KEY for first releases,
SEC_USER_AGENT for SEC company facts)
"""
import csv
import io
import json
import math
import os
import re
import time
import zipfile

import pandas as pd

from macro import fetch as FT
from macro import fetch_research as FR
from macro import registry as MC
from .store import parse_cboe, parse_putcall

OUT = os.path.join(FT.RAW, "monitor")

FRED_LATEST = ["ICNSA", "CPIAUCNS", "CPILFENS", "MICH", "GS10", "TB3MS", "GS1", "GS2", "FEDFUNDS", "BAA10YM", "AAA10YM",
               "DRTSCILM", "WTISPLC", "DGS10", "T10YIE", "VIXCLS", "WALCL", "WTREGEN", "RRPONTSYD", "EXSFUS", "EXINUS",
               "EXKOUS", "EXMXUS", "EXBZUS", "IRLTLT01DEM156N", "IRLTLT01GBM156N", "TWEXMMTH", "DTWEXBGS",
               "DNRGRC1M027SBEA", "PCE", "INDPRO"]
# monitor-1.0.1 (check M1): real GDP growth as first published = ALFRED first release of A191RL1Q225SBEA (BEA's growth
# rate, inside one vintage); GDPC1 levels are no longer read
FRED_FIRST = ["UNRATE", "PAYEMS", "INDPRO", "HOUST", "A191RL1Q225SBEA", "GDP", "M2SL", "NCBEILQ027S", "HNOCEAQ027S",
              "TFAABSHNO"]
YAHOO_M = sorted(set(["SPY", "HYG", "IEF", "KBE", "XLE", "XLK", "SMH", "IGV", "VOX", "IWM", "RSP", "DX-Y.NYB", "XLP", "XLY"]
                     + [i["etf"] for i in MC.INDUSTRIES]))
YAHOO_D = ["^GSPC", "^VIX3M"]
CBOE = {"cboe_vix_history.csv": "VIX", "cboe_vix3m_history.csv": "VIX3M", "cboe_skew_history.csv": "SKEW",
        "cboe_vvix_history.csv": "VVIX"}
CBOE_URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/%s_History.csv"
URLS = {
    "shiller_ie_data.xls": FR.URLS["shiller_ie_data.xls"],
    "ebp_gz.csv": FR.EXTRA_URLS["ebp_gz.csv"],
    "oecd_cli.csv": FR.EXTRA_URLS["oecd_cli.csv"],
    "eia_cl1.xls": FR.EXTRA_URLS["eia_cl1.xls"],
    "eia_cl2.xls": FR.EXTRA_URLS["eia_cl2.xls"],
    "aaii_sentiment.xls": FR.EXTRA_URLS["aaii_sentiment.xls"],
    "squeeze_dix_raw.csv": "https://squeezemetrics.com/monitor/static/DIX.csv",
    "cboe_equitypc_archive.csv": "https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/equitypc.csv",
}
RTDSM = "https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/real-time-data/data-files/xlsx/"
RTDSM_FILES = ["routputMvQd.xlsx", "noutputMvQd.xlsx"]
SEC_CIK = {"AAPL": 320193, "MSFT": 789019, "GOOGL": 1652044, "AMZN": 1018724, "META": 1326801, "NVDA": 1045810,
           "ORCL": 1341439}
SEC_CONCEPTS = ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets", "LongTermDebt",
                "LongTermDebtNoncurrent"]


class Refused(RuntimeError):
    """The new download would replace a stored file with less or different history (check S4): old file kept."""


def _rows_of(name):
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        return None
    with open(p, newline="", encoding="utf-8", errors="replace") as f:
        return [r for r in list(csv.reader(f))[1:] if r]


def _num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None


def guard(name, new_rows, dated=True, values=True):
    """monitor-1.0.1 (check S4): refuse (raise Refused) to replace a stored file when the new download has fewer rows,
    starts later, ends earlier, or an overlapping value differs by more than x10 (values=False: not checked, e.g.
    Yahoo adjusted prices, which are rescaled whole at each split). No stored file: nothing to compare."""
    old = _rows_of(name)
    if not old:
        return
    new = [[str(c) for c in r] for r in new_rows if len(r)]
    if len(new) < len(old):
        raise Refused("refused: %d rows < %d stored" % (len(new), len(old)))
    if not dated:
        return
    od, nd = sorted(r[0] for r in old), sorted(r[0] for r in new)
    if nd[0] > od[0]:
        raise Refused("refused: starts %s, stored file starts %s" % (nd[0], od[0]))
    if nd[-1] < od[-1]:
        raise Refused("refused: ends %s, stored file ends %s" % (nd[-1], od[-1]))
    if values:
        ov = {r[0]: _num(r[1]) for r in old if len(r) > 1}
        for r in new:
            a, b = ov.get(r[0]), _num(r[1]) if len(r) > 1 else None
            if a and b and abs(math.log10(b / a)) > 1:
                raise Refused("refused: value at %s differs by more than x10 from the stored one" % r[0])


def clean_error(e, *private):
    """Stored fetch errors keep no query string (an API key could sit in a URL; check N7) and no private value (the SEC
    user agent is a private contact: an error that quotes a header is replaced by a generic text)."""
    t = str(e)
    for p in private:
        if not p:
            continue
        for part in [p] + p.split():
            if len(part) >= 3 and part in t:
                return "%s (message withheld: it quoted a private header)" % type(e).__name__
    if re.search(r"(?i)header value|user-agent", t):
        return "%s (message withheld: header error)" % type(e).__name__
    t = re.sub(r"\?[^\s'\"]+", "?...", t)                          # any query string, full or relative URL
    return re.sub(r"(?i)(api_key|key|token)=[^&\s'\"]+", r"\1=***", t)[:160]


def _save(name, content):
    os.makedirs(OUT, exist_ok=True)
    mode = "wb" if isinstance(content, (bytes, bytearray)) else "w"
    with open(os.path.join(OUT, name), mode) as f:
        f.write(content)


def _csv_rows(name, rows, header=("date", "value"), check=True):
    if check:
        guard(name, rows, dated=header[0].lower() == "date", values=not name.startswith("Y_"))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    w.writerows(rows)
    _save(name, buf.getvalue())
    return len(rows)


def _merge_daily(name, new):
    """Append-only store of a daily series (date,value): new dates added, existing dates kept as first stored."""
    p = os.path.join(OUT, name)
    old = {}
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            old[r["date"]] = r["value"]
    for d, v in new.items():
        old.setdefault(d, v)
    return _csv_rows(name, sorted(old.items()))


# ---------------------------------------------------------------- parsers of new sources (tested on fixtures)
def parse_finra(df):
    """FINRA margin statistics sheet -> {YYYY-MM-01: debit balances}."""
    hdr = None
    for i in range(min(10, len(df))):
        vals = [str(x) for x in df.iloc[i].values]
        if any("Debit" in v for v in vals):
            hdr = i
            break
    if hdr is None:
        return {}
    cols = [str(x) for x in df.iloc[hdr].values]
    jd = next(k for k, c in enumerate(cols) if "Debit" in c)
    out = {}
    for r in range(hdr + 1, len(df)):
        d = pd.to_datetime(str(df.iat[r, 0]).strip(), errors="coerce", format="mixed")
        v = pd.to_numeric(df.iat[r, jd], errors="coerce")
        if not pd.isna(d) and not pd.isna(v):
            out[d.strftime("%Y-%m-01")] = float(v)
    return out


def parse_ritter(df):
    """Ritter monthly IPO counts (columns year, month, number; header names vary) -> {YYYY-MM-01: count}."""
    cols = [str(c).strip().lower() for c in df.columns]
    jy = next((k for k, c in enumerate(cols) if c.startswith("year")), None)
    jm = next((k for k, c in enumerate(cols) if c.startswith("month")), None)
    jn = next((k for k, c in enumerate(cols) if "number" in c or "ipos" in c or c == "n"), None)
    if None in (jy, jm, jn):
        return {}
    out = {}
    for _, r in df.iterrows():
        y, m, n = (pd.to_numeric(r.iloc[j], errors="coerce") for j in (jy, jm, jn))
        if not any(pd.isna(x) for x in (y, m, n)) and 1 <= m <= 12:
            out["%04d-%02d-01" % (int(y), int(m))] = float(n)
    return out


def parse_mspd(js):
    """fiscaldata MSPD table 1 JSON -> ({month: bills}, {month: total marketable}) in $ millions."""
    bills, tot = {}, {}
    for r in js.get("data", []):
        d = r.get("record_date", "")[:7] + "-01"
        cls = (r.get("security_class_desc") or "").strip().lower()
        typ = (r.get("security_type_desc") or "").strip().lower()
        v = pd.to_numeric(r.get("total_mil_amt"), errors="coerce")
        if pd.isna(v):
            continue
        if typ == "marketable" and cls == "bills":
            bills[d] = float(v)
        if typ == "marketable" and cls.startswith("total marketable"):
            tot[d] = float(v)
    return bills, tot


def parse_sec(js, cik):
    """SEC company facts JSON -> rows (cik, concept, start, end, val, filed) for the registered concepts (USD)."""
    rows = []
    g = js.get("facts", {}).get("us-gaap", {})
    for c in SEC_CONCEPTS:
        for u in g.get(c, {}).get("units", {}).get("USD", []):
            rows.append((cik, c, u.get("start", ""), u.get("end", ""), u.get("val"), u.get("filed", "")))
    return rows


def parse_multpl(html):
    rows = []
    for d, v in re.findall(r"<td>\s*([A-Z][a-z]{2} \d{1,2}, \d{4})\s*</td>\s*<td>\s*(?:&#x2002;)?\s*([\d.,]+)", html):
        rows.append((time.strftime("%Y-%m-%d", time.strptime(d, "%b %d, %Y")), v.replace(",", "")))
    return sorted(rows)


def parse_cboe_daily_json(js):
    """Cboe daily market statistics JSON -> equity put/call ratio or None."""
    for r in js.get("ratios", []) if isinstance(js, dict) else []:
        if "EQUITY" in str(r.get("name", "")).upper():
            v = pd.to_numeric(r.get("value"), errors="coerce")
            return None if pd.isna(v) else float(v)
    return None


# ---------------------------------------------------------------- run
def run(log=print, today=None):
    key = os.environ.get("FRED_API_KEY", "").strip()
    ua = " ".join(os.environ.get("SEC_USER_AGENT", "").split())   # one line: a newline in the secret broke the header
    os.makedirs(OUT, exist_ok=True)
    man = {"fetched": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "fred_key": bool(key), "series": {}}
    S = man["series"]

    def attempt(name, fn):
        try:
            info = fn()
            S[name] = dict({"ok": True}, **(info or {}))
        except Exception as e:  # noqa: BLE001
            S[name] = {"ok": False, "error": clean_error(e, ua), "kept_old_file": os.path.exists(os.path.join(OUT, name))
                       or os.path.exists(os.path.join(OUT, name + ".csv"))}

    for sid in FRED_LATEST:
        def f(sid=sid):
            rows, how = FT.fred(sid, {}, key)
            return {"rows": _csv_rows(sid + ".csv", rows), "last": rows[-1][0], "how": how}
        attempt(sid, f)
        time.sleep(0.5)
    for sid in FRED_FIRST:
        def f(sid=sid):
            if not key:
                raise RuntimeError("no FRED_API_KEY: first releases need the API")
            rows, how = FT.fred(sid, {"fr": True}, key)
            if how != "first release":
                raise RuntimeError("first release not returned")
            return {"rows": _csv_rows(sid + "_FR.csv", rows), "last": rows[-1][0], "how": how}
        attempt(sid + "_FR", f)
        time.sleep(0.5)
    for sym in YAHOO_M:
        name = "Y_" + re.sub(r"[^A-Za-z0-9]", "_", sym)
        attempt(name, lambda sym=sym, name=name: {"rows": _csv_rows(name + ".csv", FT.yahoo(sym))})
        time.sleep(0.6)
    for sym in YAHOO_D:
        name = "D_" + re.sub(r"[^A-Za-z0-9]", "_", sym)
        attempt(name, lambda sym=sym, name=name: {"rows": _csv_rows(name + ".csv", FR.yahoo_daily(sym))})
        time.sleep(0.6)
    for tag, fname in (("FR_IND", MC.FRENCH_IND), ("FR_FF", MC.FRENCH_FF)):
        def f(tag=tag, fname=fname):
            d = FT.french(fname)
            _save(tag + ".json", json.dumps(d, separators=(",", ":")))
            return {"last": sorted(d)[-1]}
        attempt(tag, f)
    for name, url in URLS.items():
        attempt(name, lambda name=name, url=url: {"bytes": len(_bytes_to(name, FT._get(url).content))})
    for name, idx in CBOE.items():
        def f(name=name, idx=idx):
            txt = FT._get(CBOE_URL % idx).text
            new = parse_cboe(txt)
            if new is None:
                raise RuntimeError("no rows parsed")
            p = os.path.join(OUT, name)
            old = parse_cboe(open(p, encoding="utf-8", errors="replace").read()) if os.path.exists(p) else None
            if old is not None:
                guard_series(old, new)
            _save(name, txt)
            return {"bytes": len(txt)}
        attempt(name, f)
    attempt("squeeze_dix.csv", _squeeze)
    attempt("cboe_equity_pc.csv", lambda: _putcall(today))
    attempt("wb_pinksheet_monthly.xlsx", _worldbank)
    attempt("cftc_cot_selected.csv", _cftc)
    attempt("finra_margin.csv", _finra)
    attempt("ritter_ipo.csv", _ritter)
    attempt("mspd", _mspd)
    attempt("multpl_earnings.csv", lambda: {"rows": _csv_rows("multpl_earnings.csv", parse_multpl(
        FT._get("https://www.multpl.com/s-p-500-earnings/table/by-month").text))})
    for fn in RTDSM_FILES:
        attempt(fn.lower(), lambda fn=fn: {"bytes": len(_bytes_to(fn.lower(), FT._get(RTDSM + fn).content))})
    attempt("sec_tech_facts.csv", lambda: _sec(ua))
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(man, f, indent=1)
    bad = [k for k, v in S.items() if not v["ok"]]
    log("monitor fetch: %d ok, %d failed %s" % (len(S) - len(bad), len(bad), bad))
    return man


def guard_series(old, new, values=True):
    """guard() for parsed date-indexed Series (Cboe history files, SqueezeMetrics)."""
    old, new = old.dropna(), new.dropna()
    if not len(old):
        return
    rows = lambda x: [[d.strftime("%Y-%m-%d"), v] for d, v in x.items() if not pd.isna(d)]  # noqa: E731
    o = rows(old)
    if len(new) < len(o):
        raise Refused("refused: %d rows < %d stored" % (len(new), len(o)))
    n = rows(new)
    od, nd = sorted(r[0] for r in o), sorted(r[0] for r in n)
    if nd[0] > od[0] or nd[-1] < od[-1]:
        raise Refused("refused: new file covers %s..%s, stored %s..%s" % (nd[0], nd[-1], od[0], od[-1]))
    if values:
        ov = {r[0]: _num(r[1]) for r in o}
        for d, v in n:
            a, b = ov.get(d), _num(v)
            if a and b and abs(math.log10(b / a)) > 1:
                raise Refused("refused: value at %s differs by more than x10 from the stored one" % d)


def putcall_days(path, end, cap=90):
    """Business days to fetch: from the day after the last stored date, at most `cap` calendar days back."""
    start = end - pd.Timedelta(days=cap)
    if os.path.exists(path):
        s = parse_putcall(open(path, encoding="utf-8", errors="replace").read())
        if s is not None and len(s):
            start = max(start, s.index.max() + pd.Timedelta(days=1))
    return pd.bdate_range(start, end)


def _bytes_to(name, content):
    if len(content) < 200 or content[:1] == b"<":
        raise RuntimeError("not a data file (%d bytes)" % len(content))
    _save(name, content)
    return content


def _squeeze():
    txt = FT._get(URLS["squeeze_dix_raw.csv"]).text
    df = pd.read_csv(io.StringIO(txt))
    df.columns = [c.strip().lower() for c in df.columns]
    if not {"date", "gex"} <= set(df.columns):
        raise RuntimeError("columns %s" % list(df.columns)[:6])
    p = os.path.join(OUT, "squeeze_dix.csv")
    if os.path.exists(p):
        o = pd.read_csv(p)
        guard_series(pd.Series(o["gex"].values, index=pd.to_datetime(o["date"], errors="coerce")),
                     pd.Series(df["gex"].values, index=pd.to_datetime(df["date"], errors="coerce")), values=False)
    _save("squeeze_dix.csv", df.to_csv(index=False))
    return {"rows": len(df)}


def _putcall(today=None):
    """Archive file (2006-2019) once, then each run the Cboe daily statistics from the day after the last stored date
    (at most 90 days back; check S3: a missed week is filled at the next run), appended."""
    p = os.path.join(OUT, "cboe_equity_pc.csv")
    new = {}
    if not os.path.exists(p):
        s = parse_putcall(FT._get(URLS["cboe_equitypc_archive.csv"]).text)
        if s is not None:
            new.update({d.strftime("%Y-%m-%d"): v for d, v in s.items()})
    end = pd.Timestamp(today or time.strftime("%Y-%m-%d"))
    for d in putcall_days(p, end):
        try:
            js = FT._get("https://cdn.cboe.com/data/us/options/market_statistics/daily/%s_daily_options"
                         % d.strftime("%Y-%m-%d"), tries=1).json()
            v = parse_cboe_daily_json(js)
            if v is not None:
                new[d.strftime("%Y-%m-%d")] = v
        except Exception:  # noqa: BLE001
            pass
    if not new and not os.path.exists(p):
        raise RuntimeError("no put/call data")
    old = {}
    if os.path.exists(p):
        s = parse_putcall(open(p).read())
        old = {d.strftime("%Y-%m-%d"): v for d, v in s.items()} if s is not None else {}
    for d, v in new.items():
        old.setdefault(d, v)
    return {"rows": _csv_rows("cboe_equity_pc.csv", sorted(old.items()), header=("DATE", "P/C Ratio"))}


def _worldbank():
    page = FT._get("https://www.worldbank.org/en/research/commodity-markets").text
    links = re.findall(r'https://thedocs\.worldbank\.org/[^"\']+CMO-Historical-Data-Monthly\.xlsx', page)
    if not links:
        raise RuntimeError("link not found")
    return {"bytes": len(_bytes_to("wb_pinksheet_monthly.xlsx", FT._get(links[0]).content))}


def _cftc():
    """Legacy futures-only reports: 1986-2016 file + one file per year from 2017; S&P 500 contracts only."""
    keep, head = [], None
    urls = ["https://www.cftc.gov/files/dea/history/deacot1986_2016.zip"] + [
        "https://www.cftc.gov/files/dea/history/deacot%d.zip" % y for y in range(2017, int(time.strftime("%Y")) + 1)]
    for u in urls:
        z = zipfile.ZipFile(io.BytesIO(FT._get(u).content))
        txt = z.read(z.namelist()[0]).decode("latin-1")
        lines = txt.splitlines()
        head = head or lines[0]
        keep += [ln for ln in lines[1:] if re.search(r",\s*(138741|13874A)\s*,", ln)]
    if not keep:
        raise RuntimeError("no S&P 500 rows")
    _save("cftc_cot_selected.csv", "\n".join([head] + keep))
    return {"rows": len(keep)}


def _finra():
    page = FT._get("https://www.finra.org/rules-guidance/key-topics/margin-accounts/margin-statistics").text
    links = re.findall(r'href="([^"]+margin-statistics[^"]*\.xlsx)"', page)
    if not links:
        raise RuntimeError("link not found")
    u = links[0] if links[0].startswith("http") else "https://www.finra.org" + links[0]
    out = {}
    for sh in pd.read_excel(io.BytesIO(FT._get(u).content), sheet_name=None, header=None).values():
        out.update(parse_finra(sh))
    if not out:
        raise RuntimeError("no rows parsed")
    return {"rows": _csv_rows("finra_margin.csv", sorted(out.items()))}


def _ritter():
    page = FT._get("https://site.warrington.ufl.edu/ritter/ipo-data/").text
    links = [u for u in re.findall(r'href="([^"]+\.xlsx?)"', page) if "ipoall" in u.lower() or "monthly" in u.lower()]
    for u in links:
        try:
            for sh in pd.read_excel(io.BytesIO(FT._get(u).content), sheet_name=None).values():
                out = parse_ritter(sh)
                if len(out) > 100:
                    return {"rows": _csv_rows("ritter_ipo.csv", sorted(out.items())), "url": u}
        except Exception:  # noqa: BLE001
            continue
    raise RuntimeError("no monthly IPO table found (%d links)" % len(links))


def _mspd():
    url = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/debt/mspd/mspd_table_1"
           "?fields=record_date,security_type_desc,security_class_desc,total_mil_amt&sort=-record_date&page[size]=10000")
    js = FT._get(url).json()
    bills, tot = parse_mspd(js)
    if not bills or not tot:
        raise RuntimeError("no rows")
    _csv_rows("mspd_bills.csv", sorted(bills.items()))
    _csv_rows("mspd_marketable.csv", sorted(tot.items()))
    return {"rows": len(bills)}


def _sec(ua):
    if not ua:
        raise RuntimeError("no SEC_USER_AGENT: SEC asks for a contact in the user agent")
    import requests
    rows = []
    for tk, cik in SEC_CIK.items():
        r = requests.get("https://data.sec.gov/api/xbrl/companyfacts/CIK%010d.json" % cik,
                         headers={"User-Agent": ua}, timeout=60)
        r.raise_for_status()
        rows += parse_sec(r.json(), cik)
        time.sleep(0.3)
    return {"rows": _csv_rows("sec_tech_facts.csv", rows, header=("cik", "concept", "start", "end", "val", "filed"))}
