"""Counts-only probe of the purchase feed's EDGAR reader on real filings (a reading aid, outside the rules).

The feed reads EDGAR only for the days after the SEC's newest 13F data set, and a scan date must be a month-end not
after today (desks/run.py check_scan). So before the first scan of a new month the reader has never met a real
filing. This probe lists the 13F-HR filings of the days after D0 in the SEC's form index, reads a fixed sample of
them with the feed's own function (desks/sec13f.py edgar_filing) and prints COUNTS ONLY: filings listed by day, how
many gave a table, how many would be stored as "no table", each reason word, rows per table, seconds per filing.
No manager, company, identifier or accession number is printed or written. Nothing is stored for the feed: its
cache is not touched and no signal is computed.

usage: python tools/equity/desk_cover/edgar_probe.py OUT_DIR [D0 YYYY-MM-DD] [N]
"""
import collections
import hashlib
import os
import statistics
import sys
import time
import traceback

sys.path.insert(0, os.getcwd())
from desks import feed as F  # noqa: E402
from desks import run as R  # noqa: E402
from desks import sec13f as S  # noqa: E402


class Everyone:
    def __contains__(self, x):
        return True


def quart(xs):
    xs = sorted(xs)
    if not xs:
        return "none"
    q = statistics.quantiles(xs, n=4) if len(xs) > 1 else [xs[0]] * 3
    return "min %s, quartiles %s / %s / %s, max %s" % (xs[0], round(q[0], 1), round(q[1], 1), round(q[2], 1), xs[-1])


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    d0 = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else "2026-11-30"
    n = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else 80
    today = time.strftime("%Y-%m-%d", time.gmtime())
    net = R.SecNet()
    L = ["# EDGAR reader probe (counts only)", "",
         "Filings of form %s filed after %s up to %s, read with %s (desks/sec13f.py edgar_filing)." % (
             F.ORIGINAL, d0, today, F.VERSION), ""]
    todo = []
    for y, q in S.index_quarters(d0, today):
        b = net.get(S.FULL_INDEX.format(y=y, q=q))
        L.append("- form index %d Q%d: %s" % (y, q, "NOT REACHABLE" if b is None else "%d bytes" % len(b)))
        if b is not None:
            todo += S.parse_form_index(b.decode("latin-1"), d0, today, Everyone())
    days = collections.Counter(fd for _, _, fd in todo)
    L.append("- listed: %d filings on %d days, %d different filers" % (len(todo), len(days), len({c for c, _, _ in todo})))
    L.append("- by day: " + " ".join("%s:%d" % (d[5:], days[d]) for d in sorted(days)))
    todo.sort(key=lambda t: hashlib.sha256(("probe|" + t[1]).encode()).hexdigest())
    sample = todo[:n]
    kinds, rtypes, kept, periods, errs, exts = (collections.Counter() for _ in range(6))
    rows, secs, totals = [], [], 0
    for cik, accn, fd in sample:
        t = time.time()
        try:
            st = S.edgar_filing(net, cik, accn, fd)
        except Exception as e:  # noqa: BLE001 - the feed stores this as "read error"; here its kind is counted
            tb = [f for f in traceback.extract_tb(e.__traceback__) if f.filename.endswith(("sec13f.py", "feed.py"))]
            errs["%s at %s line %d" % (type(e).__name__, os.path.basename(tb[-1].filename) if tb else "?",
                                       tb[-1].lineno if tb else 0)] += 1
            st = "read error"
        secs.append(round(time.time() - t, 2))
        if isinstance(st, str):
            kinds["FAILED: " + st] += 1
        elif st.get("unreadable"):
            kinds["folder read, no table (stored without a reason word)"] += 1
        else:
            kinds["table read"] += 1
            sub = st["subs"][0]
            rtypes[str(sub[5])] += 1
            periods[str(sub[2])] += 1
            kept["kept by the feed's rules" if sub[8] else "not kept"] += 1
            rows.append(int(sub[6] or 0))
            totals += 1
        if isinstance(st, str) or st.get("unreadable"):          # what the folder holds, by file ending only
            names = S.folder_names(net.get(S.FOLDER.format(cik=int(cik), nodash=accn.replace("-", "")) + "index.json") or b"")
            for nm in names or ["(no folder index)"]:
                exts[os.path.splitext(nm)[1].lower() or nm] += 1
    L += ["", "## Sample of %d filings (fixed order by a hash, not by filer or size)" % len(sample), ""]
    for k, v in kinds.most_common():
        L.append("- %s: %d" % (k, v))
    bad = len(sample) - kinds["table read"]
    L.append("- without a table in all: %d of %d (the feed's limit: more than %d AND more than %d%% of those listed)" % (
        bad, len(sample), S.FAULT_MAX, round(100 * S.FAULT_SHARE)))
    if errs:
        L.append("- errors inside the reader, by kind: " + "; ".join("%s x%d" % kv for kv in errs.most_common()))
    if exts:
        L.append("- file endings in the folders of the filings without a table: " + ", ".join("%s x%d" % kv for kv in exts.most_common(12)))
    L += ["", "## The tables read", "",
          "- report types: " + (", ".join("%s x%d" % kv for kv in rtypes.most_common()) or "none"),
          "- periods of report: " + (", ".join("%s x%d" % kv for kv in sorted(periods.items())) or "none"),
          "- " + (", ".join("%s x%d" % kv for kv in kept.most_common()) or "none"),
          "- different identifiers per table: " + quart(rows),
          "- seconds per filing: " + quart(secs), ""]
    open(os.path.join(out, "status.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
