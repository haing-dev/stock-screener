"""Fetch of the series part 4 reads that monitor-data does not hold (4.6 item 2) into the store folder of branch
forecast-data (restored at the start, refreshed, force-pushed by the workflow). Same guard as macro/monitor/fetch.py
(guard_series): a download with fewer rows, a later start, an earlier end (or, for FRED, a value more than x10 off)
does not replace the stored file. Errors are logged by TYPE only (a FRED error text could carry the request URL).
The sandbox cannot reach Yahoo or FRED: only a runner can verify this module end to end."""
import json
import os
import re
import time

import pandas as pd

NEW_FRED = ["DEXUSEU", "DEXJPUS", "T5YIFR", "DFEDTARU", "DFEDTAR"]
# CC=F (cocoa) is NOT fetched: a set-aside market (4.20 item 5; void.json refused_series); fetch refuses it by name.
NEW_YAHOO = ["HG=F", "ITB", "IYT", "XRT", "SMH", "IGV", "VOX", "KRE", "KIE", "ITA", "XBI", "XME", "GDX", "IYR"]
SAME_YAHOO = ["SPY", "SHY", "IEF", "TLT", "GLD", "EFA", "IWM", "HYG", "KBE", "EEM",
              "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU"]
SAME_FRED = ["DGS2", "DCOILWTICO"]


def fname_yahoo(sym):
    return "D_%s.csv" % re.sub(r"[^A-Za-z0-9]", "_", sym)


def _refused(name):
    from .data import REFUSED_FILES
    return name in REFUSED_FILES


def _read(path):
    if not os.path.exists(path):
        return None
    df = pd.read_csv(path)
    return pd.Series(pd.to_numeric(df.iloc[:, 1], errors="coerce").values, index=pd.to_datetime(df.iloc[:, 0]))


def save_guarded(out, name, rows, values=True):
    """rows [(date str, value)] -> file, unless the guard refuses. -> info dict."""
    from macro.monitor.fetch import Refused, guard_series
    rows = [(d, v) for d, v in rows if v not in (None, ".", "")]
    if len(rows) < 12:
        raise RuntimeError("only %d rows" % len(rows))
    p = os.path.join(out, name)
    new = pd.Series([float(v) for _d, v in rows], index=pd.to_datetime([d for d, _v in rows]))
    old = _read(p)
    if old is not None:
        try:
            guard_series(old, new, values=values)
        except Refused as e:
            return {"ok": False, "kept_old": True, "error": str(e)[:120], "first": str(old.index[0].date()),
                    "last": str(old.index[-1].date())}
    with open(p, "w") as f:
        f.write("date,value\n")
        for d, v in rows:
            f.write("%s,%s\n" % (d, v))
    return {"ok": True, "rows": len(rows), "first": rows[0][0], "last": rows[-1][0]}


def run(out, log=print, fred=None, yahoo=None, sleep=0.6):
    """Fetch every file. fred(sid) -> rows, yahoo(sym) -> rows can be injected (tests)."""
    os.makedirs(out, exist_ok=True)
    if fred is None or yahoo is None:
        from macro import fetch as FT
        from macro import fetch_research as FR
        key = os.environ.get("FRED_API_KEY", "").strip()
        fred = fred or (lambda sid: FT.fred(sid, {}, key)[0])
        yahoo = yahoo or FR.yahoo_daily
    man = {"fetched": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "files": {}}
    for sid in NEW_FRED + SAME_FRED:
        if _refused(sid + ".csv"):
            man["files"][sid + ".csv"] = {"ok": False, "error": "refused (set-aside market, 4.20 item 5)"}
            continue
        try:
            man["files"][sid + ".csv"] = save_guarded(out, sid + ".csv", fred(sid), values=True)
        except Exception as e:  # noqa: BLE001
            man["files"][sid + ".csv"] = {"ok": False, "error": type(e).__name__}     # type only (4.5 item 10)
        time.sleep(sleep)
    for sym in NEW_YAHOO + SAME_YAHOO:
        nm = fname_yahoo(sym)
        if _refused(nm):
            man["files"][nm] = {"ok": False, "error": "refused (set-aside market, 4.20 item 5)"}
            continue
        try:
            man["files"][nm] = save_guarded(out, nm, yahoo(sym), values=False)
        except Exception as e:  # noqa: BLE001
            man["files"][nm] = {"ok": False, "error": type(e).__name__}
        time.sleep(sleep)
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(man, f, indent=1, sort_keys=True)
    bad = sorted(k for k, v in man["files"].items() if not v.get("ok"))
    for k, v in sorted(man["files"].items()):
        log("%-16s %s %s..%s %s" % (k, "ok " if v.get("ok") else "BAD", v.get("first"), v.get("last"),
                                     v.get("error", "")))
    log("forecast fetch: %d ok, %d not replaced %s" % (len(man["files"]) - len(bad), len(bad), bad))
    return man


def as_registered(first, registered):
    """4.20 item 6: a registered first date given as the first day of a month means that month; a file whose first
    observation lies in the registered month (or earlier) is as registered. Other registered dates: on or before."""
    if len(registered) >= 10 and registered[8:10] == "01":
        return first[:7] <= registered[:7]
    return first[:len(registered)] <= registered


def first_dates_report(out, events, log=print):
    """Dry cycle (4.6 item 2): every file's first and last date against EVENT_SOURCES / events_v1.json first_date.
    Refused series (4.20 item 5) are listed as such and never opened."""
    from .data import REFUSED
    lines = []
    for k, s in sorted(events["series"].items()):
        fn = s["store_file"].split("->")[-1].split(":")[-1].strip()
        if "forecast-data" not in s["store_file"]:
            continue
        if k in REFUSED:
            lines.append("%s: void from the start, not fetched (set-aside market, 4.20 item 5)" % k)
            continue
        files = ["DFEDTARU.csv", "DFEDTAR.csv"] if k == "FEDTARGET" else [fn]
        for f in files:
            x = _read(os.path.join(out, f))
            if x is None or not len(x):
                lines.append("%s %s: MISSING" % (k, f))
                continue
            first = str(x.index[0].date())
            late = (not as_registered(first, s["first_date"])) and k != "FEDTARGET"
            lines.append("%s %s: %s..%s (registered first %s)%s" % (k, f, first, str(x.index[-1].date()),
                                                                    s["first_date"], "  LATER THAN REGISTERED" if late else ""))
    for l in lines:
        log(l)
    return lines
