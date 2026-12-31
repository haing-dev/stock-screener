"""Who among the roster's investors holds a company today, and at what weight (the user's question of 2026-12-29).

For every investor of screens/data/top_filers.json: the newest 13F-HR book (amendments applied as screens/filings.py
applies them), positions added up by company, weights against the filed book of shares. For every company of the
newest panel that at least one of them holds: the holders and their weights. Runner only: the result names companies
with investors and goes only into the sealed feed (key `holders`); the status holds counts and public filer names.

    python -m screens.holders [--budget MINUTES]        -> cache/screens/out/holders.json.gz, holders_status.md

FIRST VERSION (holders-0.1.0), written by the lead as a quick answer. It reuses the functions of screens/filings.py
(resolve_filer, submissions, read_filing, books, holdings) and adds no arithmetic of its own beyond sums and
rounding. It has not had its independent re-read: correction round 1 of the feed covers it.

A 13F shows long positions in US-listed shares at a quarter's end and is filed up to 45 days later: "today" means the
newest filing. No return is computed here, so the hold of A22 item 9 has nothing to act on.

holders-0.2.0 (A23 item 4, item 10 iv; brief BRIEF_HOLDERS_ADDS_2026-12-31): beside the newest book, the book of the
quarter before THAT BOOK'S OWN PERIOD (same filers, same amendment rule) is read, and each holding of `companies`
gains a fifth figure, `added` = weight x (shares now - shares in the earlier book) / shares now, compared company by
company (the joining of share classes and rows of filings.holdings); a company not in the earlier book = its whole
weight; a cut is negative; a share ratio that filings.is_split marks = 0 (counted); no earlier book = null.

holders-0.2.1 (v_pil correction round 2, 2026-12-31): the companies known are the newest panel's PLUS the financial rows
that screens/fin.py kept for that panel's scan day (read only: fin.on_file, never built here), so a bank or insurer
picked by v_pil shows its holders too; the panel's own companies are unchanged. Without such a file the block holds the
panel's companies alone and the status says so."""
import json
import os
import sys
import time
from datetime import date, timedelta

from qs.backtest_support import read_json, write_json

from . import filings as F
from . import fin

VERSION = "holders-0.2.1"
FILERS_FILE = os.path.join(F.DATA, "top_filers.json")
LIMITS = ["A 13F lists long positions in US-listed shares at the quarter's end; it is filed up to 45 days later.",
          "Cash, bonds, short positions, options and most shares listed abroad are not in it.",
          "Weights are against the filed book of shares, not against the investor's whole fund.",
          "A firm-wide filing shows the whole firm, not one manager's own fund.",
          "Added in the quarter = the part of the book that the change in the number of shares since the quarter before "
          "stands for (weight times the change in shares over shares now): it counts shares, not price; a new position "
          "counts its whole weight, a cut is negative, a change that looks like a share split counts as none, and no "
          "figure is given where the earlier filing was not read."]
ADD_KINDS = ("added", "cut", "unchanged", "new", "split", "no_figure")
LIMIT_PARTIAL = "This run did not read or match everything (time budget or look-ups ended early): some holdings may be missing."


def latest_quarter(today):
    """the newest quarter-end that lies at least 45 days before `today` (the day its 13F filings are due)"""
    y, m, d = (int(x) for x in today.split("-"))
    t = date(y, m, d) - timedelta(days=44)      # the day after the last quarter-end that is 45 days back or more
    q = (t.month - 1) // 3                       # full quarters of t's year that ended before t
    if q == 0:
        return "%d-12-31" % (t.year - 1)
    return "%d-%02d-%02d" % (t.year, 3 * q, {1: 31, 2: 30, 3: 30}[q])


def added(h, p, have_prev):
    """(the fifth figure, its kind) of one holding: h = the company's holding in the newest book, p = its holding in
    the book of the quarter before (None when it is not there), have_prev = whether that earlier book was read"""
    if not have_prev:
        return None, "no_figure"
    if p is None or not p["shares"] > 0:
        return F._r(h["w"], 5), "new"
    if not h["shares"] > 0:
        return None, "no_figure"
    d = h["shares"] - p["shares"]
    if d == 0:
        return 0.0, "unchanged"
    if F.is_split(h["shares"] / p["shares"]):
        return 0.0, "split"
    return F._r(h["w"] * d / h["shares"], 5) + 0.0, ("added" if d > 0 else "cut")


def assemble(cfg, per_inv, cmap, info, today, coverage=None, dropped=None):
    """the block: cfg = the investors of top_filers.json; per_inv[key] = (books by period, filer rows); cmap = CUSIP ->
    company (SEC number); info = the panel's companies; coverage = the run's counts (CUSIPs, matched, due, stop,
    budget_ended, tickers); dropped = filings left out or handled by rule, by investor. Pure: no network, no file."""
    investors, companies = [], {}
    acnt = dict({k: 0 for k in ADD_KINDS}, investors_with_prev=0)
    for i, inv in enumerate(cfg):
        merged, frows = per_inv.get(inv["key"]) or ({}, [])
        row = {"key": inv["key"], "investor": inv["investor"], "fund": inv.get("fund"), "firm_wide": bool(inv.get("firm_wide")),
               "big_book": bool(inv.get("big_book")), "filers": frows, "period": None, "filed": None, "positions": None,
               "value": None, "matched_share": None, "panel_share": None, "in_panel": 0,
               "prev": None, "prev_filed": None}
        investors.append(row)
        if not merged:
            continue
        p = max(merged)
        pb = merged.get(F.prev_period(p))               # the quarter before this book's own period, or None
        hl = F.holdings(merged[p], cmap)
        ph = F.holdings(pb, cmap) if pb else None       # the same joining of share classes and rows as the weight
        tot = sum(h["value"] for h in hl.values())
        inp = {k: h for k, h in hl.items() if h["c"] and h["c"] in info}
        row.update(period=p, filed=merged[p]["filed"], positions=len(hl), value=F._r(tot, 0), in_panel=len(inp),
                   matched_share=F._r(sum(h["value"] for h in hl.values() if h["c"]) / tot, 4) if tot else None,
                   panel_share=F._r(sum(h["value"] for h in inp.values()) / tot, 4) if tot else None,
                   prev=F.prev_period(p) if pb else None, prev_filed=pb["filed"] if pb else None)
        acnt["investors_with_prev"] += bool(pb)
        for c, h in inp.items():
            a, kind = added(h, ph.get(c) if ph is not None else None, ph is not None)
            acnt[kind] += 1
            companies.setdefault(c, []).append([i, F._r(h["w"], 5), F._r(h["value"], 0), F._r(h["shares"], 0), a])
    for v in companies.values():
        v.sort(key=lambda x: -x[1])
    cov = dict(coverage or {})
    cov["added"] = acnt
    cov["partial"] = bool(cov.get("due") or cov.get("stop") or cov.get("budget_ended") or cov.get("tickers") is False
                          or cov.get("unread"))
    drop_any = any(v for d in (dropped or {}).values() for k, v in d.items() if k != "combination")
    comb_any = any(d.get("combination") for d in (dropped or {}).values())
    return {"version": VERSION, "made": today, "quarter": latest_quarter(today), "investors": investors,
            "companies": companies, "coverage": cov, "dropped": dict(dropped or {}),
            "limits": list(LIMITS) + ([F.LIMIT_DROP] if drop_any else []) + ([F.LIMIT_COMB] if comb_any else [])
            + ([LIMIT_PARTIAL] if cov["partial"] else [])}


def run(net, figi_post, today, budget_s=480):
    from desks import ids as I
    from desks.feed import STOCK_TYPES
    from triage import panel as PN
    deadline = time.time() + budget_s
    cfg = json.load(open(FILERS_FILE, encoding="utf-8"))["investors"]
    os.makedirs(F.CACHE, exist_ok=True)
    fpath = os.path.join(F.CACHE, "filers.json")
    fcache = read_json(fpath) or {}
    lo = F.prev_period(F.prev_period(latest_quarter(today)))   # the newest quarter due, the one before it (a book one
                                                        # quarter behind) and the one before that (its earlier book)
    per_inv, cusips, issuer, stopped, dropped = {}, set(), {}, False, {}
    for inv in cfg:
        merged, frows, dr = {}, [], {}
        for name in inv["filers"]:
            r = fcache.get(name)
            if not r or r.get("day") != today or r.get("v") != F.VERSION:   # resolved again each day and on a new rule
                r = dict(F.resolve_filer(net, name), day=today, v=F.VERSION)
                fcache[name] = r
            row = {"name": name, "sec_name": r.get("sec_name"), "cik": r.get("cik"), "status": r["status"],
                   "why": r.get("why") or None, "listed": 0, "read": 0, "unread": 0}
            frows.append(row)
            if r["status"] != "resolved":
                continue
            sub = F.submissions(net, r["cik"])
            fl = [f for f in (sub[1] if sub else []) if (f["period"] or "9999") >= lo]   # an empty period is read and counted
            got, unread = [], 0
            for f in fl:                                 # the newest quarter due and the two before
                net_ok = time.time() <= deadline         # the budget stops network reads only: the cache is still read
                x = F.read_filing(net, r["cik"], f["accn"], allow_net=net_ok)
                if x:
                    got.append(dict(f, rtype=x["rtype"], amend=x["amend"], rows=x["rows"], period=x["period"] or f["period"]))
                else:
                    unread += 1
                    stopped = stopped or not net_ok
            row.update(listed=len(fl), read=len(got), unread=unread)
            for p, b in F.books(got, dr).items():           # a quarter comes from the first filer of the list that filed for it
                merged.setdefault(p, b)
        if merged:                                       # the newest book and its earlier book are looked up alike,
            p = max(merged)                              # so a share class held only before joins its company
            for b in (merged[p], merged.get(F.prev_period(p))):
                for cu, nm, _v, _s in (b or {}).get("rows") or []:
                    cusips.add(cu)
                    issuer.setdefault(cu, set()).add(nm)
        per_inv[inv["key"]] = (merged, frows)
        if dr:
            dropped[inv["key"]] = dr
    write_json(fpath, fcache)
    cache = I.Cache(os.path.join(F.CACHE, "figi.jsonl"))
    due, why, treach = 0, None, None
    if cusips:
        tickers = I.ticker_map(net)
        treach = tickers is not None
        tickers = tickers or {}
        key_ = bool(os.environ.get("OPENFIGI_API_KEY", "").strip())
        try:
            due = I.resolve_figi(sorted(cusips), cache, figi_post, tickers, today, deadline,
                                 batch=(100, 0.25) if key_ else (10, 2.5), issuer={c: sorted(v) for c, v in issuer.items()})
        except Exception as e:  # noqa: BLE001 - the look-ups end; what is cached is used
            why = type(e).__name__
    cmap = {}
    for cu in cusips:
        e = cache.get(cu) or {}
        if I.matched(e) and e.get("ty") in STOCK_TYPES:
            cmap[cu] = str(e["cik"])
    scans = PN.months()
    pan = PN.load(scans[-1]) if scans else {}
    info = {str(c) for c in ((pan or {}).get("companies") or {})}
    fscan = (pan or {}).get("d")
    frows = fin.on_file(fscan)                           # read only; None when no file of this scan is on disk
    fadd = {str(c) for c in (frows or {})} - info        # the panel's record wins: only companies it does not hold
    info |= fadd
    # due counted as in the filings block: the CUSIPs of the books read that are still due after this run's look-ups
    cov = {"cusips": len(cusips), "matched": len(cmap), "due": sum(1 for cu in cusips if cache.due(cu, today)), "stop": why,
           "budget_ended": stopped, "tickers": treach,
           "unread": sum(f["unread"] for _m, fr in per_inv.values() for f in fr)}
    blk = assemble(cfg, per_inv, cmap, info, today, cov, dropped)
    st = dict(cov, block=blk, fin={"version": fin.VERSION, "scan": fscan, "on_file": frows is not None,
                                   "rows": len(frows or {}), "added": len(fadd),
                                   "in_block": sum(1 for c in blk["companies"] if c in fadd)})
    return blk, st


def status_lines(st):
    """counts and public filer names only: no company, no ticker, no weight of a single position"""
    b = st["block"]
    L = ["## Holders of the roster (%s), quarter due %s" % (VERSION, b["quarter"])]
    for inv in b["investors"]:
        for f in inv["filers"]:
            L.append("- filer %s: %s%s" % (f["name"], ("CIK %s, SEC name %s, filings listed %d, read %d, not readable now %d" % (
                f["cik"], f["sec_name"], f["listed"], f["read"], f.get("unread", 0))) if f["status"] == "resolved" else "UNRESOLVED",
                (" (%s)" % f["why"]) if f.get("why") else ""))
        L.append("  %s: %s" % (inv["key"], "no book read" if not inv["period"] else
                               "newest book %s filed %s, positions %d, matched share %s, in the panel %d" % (
                                   inv["period"], inv["filed"], inv["positions"], inv["matched_share"], inv["in_panel"])
                               + (", earlier book %s filed %s" % (inv["prev"], inv["prev_filed"]) if inv.get("prev") else
                                  ", no earlier book")))
    L.append("CUSIPs %d, matched to a company %d, look-ups still due %d%s%s" % (
        st["cusips"], st["matched"], st["due"], (", look-ups ended by %s" % st["stop"]) if st.get("stop") else "",
        ", THE TIME BUDGET ENDED BEFORE EVERY FILING WAS READ" if st.get("budget_ended") else ""))
    for k, d in sorted((b.get("dropped") or {}).items()):
        L.append("left out or handled by rule (%s): %s" % (k, ", ".join("%s %d" % kv for kv in sorted(d.items()))))
    if st.get("tickers") is False:
        L.append("ticker map NOT reachable")
    ac = (b.get("coverage") or {}).get("added") or {}
    L.append("added in the quarter: investors with an earlier book %d; holdings added %d, cut %d, unchanged %d, new %d, "
             "marked as split %d, without a figure %d" % tuple(ac.get(k, 0) for k in ("investors_with_prev",) + ADD_KINDS))
    L.append("investors with a book %d of %d; companies of the panel held by at least one %d" % (
        sum(1 for i in b["investors"] if i["period"]), len(b["investors"]), len(b["companies"])))
    fr = st.get("fin") or {}
    if fr.get("on_file"):
        L.append("financial rows of %s (%s, scan %s): %d on file, %d not in the panel; companies of the block from them %d" % (
            ", ".join(fin.KEYS), fr["version"], fr["scan"], fr["rows"], fr["added"], fr["in_block"]))
    else:
        L.append("financial rows of %s: none on file for scan %s; the block holds the panel's companies only" % (
            ", ".join(fin.KEYS), fr.get("scan")))
    return L


def main(argv):
    from desks.ids import openfigi_post
    from desks.run import SecNet
    budget = int(float(argv[argv.index("--budget") + 1]) * 60) if "--budget" in argv else 480
    blk, st = run(SecNet(), openfigi_post, date.today().isoformat(), budget)
    write_json(os.path.join(F.OUT, "holders.json.gz"), blk)
    text = "\n".join(status_lines(st)) + "\n"
    with open(os.path.join(F.OUT, "holders_status.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
