"""Why did the November 2026 returns of the currency markets differ between the runs of 3 / 7 December and 12 December?

Read-only. gm/panel.py fx_usd_value() takes a currency's month-end value from the Fed's H.10 DAILY series first (the
last daily observation of the month that the file holds on the day of the run) and from Yahoo's monthly bar only where
the Fed has none. The Fed publishes a week's daily rates on the following Monday, so a run early in a month can read a
month whose last trading days are not yet in the file. This prints, for a set of currencies:

  - the Fed's daily observations from 2026-11-16 on, the last one dated in November and the last one in the file;
  - Yahoo's monthly bars since 2026-09 (UTC time stamp, close, adjusted close) and its daily bars from 2026-11-16;
  - the month-end value gm/panel.py would take for 2026-11 from each source today.

Nothing of the record is read or written. Free public data only. A failed request prints the kind of error only
(never its text: a request address can carry the data key).

    python -m tools.gm_live_diag.fx OUT_DIR
"""
import datetime as dt
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from macro import fetch as FT  # noqa: E402

# currency: (Fed H.10 daily series, Yahoo symbol, the Fed series is USD per unit)
CUR = (("BRL", "DEXBZUS", "BRL=X", False), ("MXN", "DEXMXUS", "MXN=X", False), ("KRW", "DEXKOUS", "KRW=X", False),
       ("CAD", "DEXCAUS", "CAD=X", False), ("EUR", "DEXUSEU", "EURUSD=X", True), ("JPY", "DEXJPUS", "JPY=X", False),
       ("GBP", "DEXUSUK", "GBPUSD=X", True), ("ZAR", "DEXSFUS", "ZAR=X", False))
FROM = "2026-11-16"
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s, flush=True)


def stamp(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def panel_month(t):
    """The month gm/panel.py's reader gives a Yahoo bar: the UTC date's month, the next month when the day is >= 20."""
    d = dt.datetime.fromtimestamp(t, dt.timezone.utc)
    y, m = d.year, d.month
    if d.day >= 20:
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return "%04d-%02d" % (y, m)


def chart(sym, interval, period1):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s" % sym
    js = FT._get(url, params={"period1": period1, "period2": 9999999999, "interval": interval, "events": "div,split",
                              "includeAdjustedClose": "true"}).json()
    res = js["chart"]["result"][0]
    ts = res.get("timestamp") or []
    close = res["indicators"]["quote"][0].get("close") or [None] * len(ts)
    adjl = res["indicators"].get("adjclose")
    adj = adjl[0].get("adjclose") if adjl else None
    return ts, close, adj, res.get("meta", {})


def num(v, n=6):
    return "null" if v is None else ("%." + str(n) + "f") % v


def main(argv=None):
    out = (argv or sys.argv[1:] or ["diag_out"])[0]
    os.makedirs(out, exist_ok=True)
    key = os.environ.get("FRED_API_KEY", "").strip()
    say("# Currency month-end values: the Fed's daily series and Yahoo's bars (read-only)")
    say("Run %s UTC | data key set: %s" % (dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), "yes" if key else "no"))
    p1 = int(dt.datetime(2026, 11, 16, tzinfo=dt.timezone.utc).timestamp())
    for cur, sid, sym, usd_per in CUR:
        say("")
        say("## %s (%s; %s)" % (cur, sid, sym))
        # the Fed's daily series
        try:
            rows, how = FT.fred(sid, {}, key)
            tail = [(d, v) for d, v in rows if d >= FROM]
            nov = [(d, v) for d, v in rows if d.startswith("2026-11")]
            octo = [(d, v) for d, v in rows if d.startswith("2026-10")]
            say("  Fed %s (%s): %d observations, last %s" % (sid, how, len(rows), rows[-1][0] if rows else "none"))
            say("     from %s: %s" % (FROM, ", ".join("%s=%s" % (d, v) for d, v in tail) or "none"))
            say("     last observation dated in 2026-10: %s | in 2026-11: %s" % (
                "%s=%s" % octo[-1] if octo else "none", "%s=%s" % nov[-1] if nov else "none"))
            if len(nov) >= 2:
                a, b = float(nov[-2][1]), float(nov[-1][1])
                say("     the last two November observations differ by %+.2f%% (%s -> %s)" % (100 * (b / a - 1), nov[-2][0], nov[-1][0]))
        except Exception as e:  # noqa: BLE001  (never print the text: the address can carry the key)
            say("  Fed %s: request failed (%s)" % (sid, type(e).__name__))
        time.sleep(1)
        # Yahoo's monthly bars
        try:
            ts, close, adj, meta = chart(sym, "1mo", 0)
            say("  Yahoo %s monthly: %d bars | exchange time zone %s (offset %s s) | regular market price %s at %s UTC" % (
                sym, len(ts), meta.get("exchangeTimezoneName"), meta.get("gmtoffset"), meta.get("regularMarketPrice"),
                stamp(meta["regularMarketTime"]) if meta.get("regularMarketTime") else "?"))
            for i, t in enumerate(ts):
                if panel_month(t) >= "2026-09":
                    say("     bar stamped %s UTC -> panel month %s | close %s | adjusted close %s" % (
                        stamp(t), panel_month(t), num(close[i]), "absent" if adj is None else num(adj[i])))
            have = {panel_month(t) for t in ts}
            say("     months since 2026-01 with no bar: %s" % (", ".join(
                m for m in ("2026-%02d" % k for k in range(1, 13)) if m not in have and m <= panel_month(time.time())) or "none"))
        except Exception as e:  # noqa: BLE001
            say("  Yahoo %s monthly: request failed (%s)" % (sym, type(e).__name__))
        time.sleep(3)
        # Yahoo's daily bars
        try:
            ts, close, adj, meta = chart(sym, "1d", p1)
            say("  Yahoo %s daily from %s: %s" % (sym, FROM, ", ".join("%s=%s" % (stamp(t), num(close[i], 4)) for i, t in
                                                                         enumerate(ts)) or "none"))
        except Exception as e:  # noqa: BLE001
            say("  Yahoo %s daily: request failed (%s)" % (sym, type(e).__name__))
        time.sleep(3)
    with open(os.path.join(out, "fx.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
