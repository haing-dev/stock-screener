"""Data entry D4, item 14 (b) (the referee's M9): what the free source itself answers for three front futures.

Read-only. Asks Yahoo's chart service for the monthly bars of LE=F, KC=F and CT=F exactly as macro/fetch.py yahoo()
does (same address and parameters), three times each, and prints for the months 2026-02, 2026-03 and 2026-11 (months
that start on a Sunday) and their neighbours: each bar's UTC time stamp and whether its close and its adjusted close
are null. It also prints which months since 2023 have no bar at all and whether the three answers agree. Nothing of
the record is read or written. Free public data only.

    python -m tools.gm_live_diag.raw OUT_DIR
"""
import datetime as dt
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from macro import fetch as FT  # noqa: E402

SYMS = ("LE=F", "KC=F", "CT=F")
WATCH = ("2026-01", "2026-02", "2026-03", "2026-04", "2026-10", "2026-11", "2026-12")
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s, flush=True)


def month_of(t):
    """The month the panel's reader gives a bar stamped at UTC time t (day >= 20 belongs to the next month)."""
    d = dt.datetime.fromtimestamp(t, dt.timezone.utc)
    y, m = d.year, d.month
    if d.day >= 20:
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return "%04d-%02d" % (y, m)


def ask(sym):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s" % sym
    js = FT._get(url, params={"period1": 0, "period2": 9999999999, "interval": "1mo", "events": "div,split",
                              "includeAdjustedClose": "true"}).json()
    res = js["chart"]["result"][0]
    ts = res.get("timestamp") or []
    close = res["indicators"]["quote"][0].get("close") or [None] * len(ts)
    adjl = res["indicators"].get("adjclose")
    adj = (adjl[0].get("adjclose") if adjl else None)
    meta = res.get("meta", {})
    return ts, close, adj, meta


def main(argv=None):
    out = (argv or sys.argv[1:] or ["diag_out"])[0]
    os.makedirs(out, exist_ok=True)
    say("# Yahoo's raw monthly answer for three front futures (read-only)")
    say("Run %s UTC" % dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"))
    now = dt.datetime.now(dt.timezone.utc)
    want = []
    y, m = 2023, 1
    while (y, m) <= (now.year, now.month):
        want.append("%04d-%02d" % (y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    for sym in SYMS:
        say("")
        say("## %s" % sym)
        sigs = []
        for k in range(3):
            try:
                ts, close, adj, meta = ask(sym)
            except Exception as e:  # noqa: BLE001
                say("  answer %d: request failed: %s: %s" % (k + 1, type(e).__name__, str(e)[:120]))
                time.sleep(20)
                continue
            have = {}
            for i, t in enumerate(ts):
                have.setdefault(month_of(t), []).append(i)
            no_bar = [x for x in want if x not in have]
            null_close = sorted(x for x, ii in have.items() if x >= "2023-01" and all(close[i] is None for i in ii))
            null_adj = sorted(x for x, ii in have.items() if x >= "2023-01" and adj is not None
                              and all(adj[i] is None for i in ii))
            close_no_adj = sorted(x for x, ii in have.items() if x >= "2023-01" and adj is not None
                                  and any(close[i] is not None and adj[i] is None for i in ii))
            sig = (len(ts), tuple(no_bar), tuple(null_close), tuple(null_adj))
            sigs.append(sig)
            say("  answer %d: %d bars | adjusted-close list %s | exchange time zone %s (offset %s s) | type %s" % (
                k + 1, len(ts), "present" if adj is not None else "ABSENT", meta.get("exchangeTimezoneName"),
                meta.get("gmtoffset"), meta.get("instrumentType")))
            say("     months since 2023-01 with no bar at all: %s" % (", ".join(no_bar) or "none"))
            say("     months since 2023-01 whose bar has a null close: %s" % (", ".join(null_close) or "none"))
            say("     months since 2023-01 whose bar has a null adjusted close: %s" % (", ".join(null_adj) or "none"))
            say("     months with a close but a null adjusted close (our fetch code would drop them): %s" % (
                ", ".join(close_no_adj) or "none"))
            if k == 0:
                for x in WATCH:
                    if x not in have:
                        say("     %s: no bar" % x)
                        continue
                    for i in have[x]:
                        say("     %s: bar stamped %s UTC | close %s | adjusted close %s" % (
                            x, dt.datetime.fromtimestamp(ts[i], dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                            "null" if close[i] is None else "%.4f" % close[i],
                            "absent" if adj is None else "null" if adj[i] is None else "%.4f" % adj[i]))
            time.sleep(20)
        say("  the three answers agree: %s" % ("yes" if len(set(sigs)) == 1 and len(sigs) == 3 else
                                               "NO (%d different of %d)" % (len(set(sigs)), len(sigs))))
    with open(os.path.join(out, "raw.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
