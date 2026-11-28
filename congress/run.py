"""Congress trades tracker v1.0.0 (2026-11-28).

Who in Congress bought or sold what, their committee seats (with Chair / Ranking Member titles), whether the company
sits inside what one of their committees oversees (congress/jurisdiction.py), and an estimated net position per
member and stock from the disclosed trades.

Sources
- Trades: Bargo free Congress trades API (https://www.bargo.ai/free-apis/congress), from House Clerk and Senate eFD
  STOCK Act filings. Free tier = the last ~3 months only; keyless 100 rows/day per IP, free key (GitHub secret
  BARGO_API_KEY) 1,000 rows/day. Terms: credit Bargo visibly wherever the data is shown; raw records are NOT
  redistributed (they stay in this private repo's branch congress-data); derivative analyses are allowed.
  Every run appends what it fetched, so the record grows past 3 months from 2026-11-28 on.
- Committees and members: unitedstates/congress-legislators (public domain), current membership only.
- Company industry: SEC EDGAR (company_tickers.json -> CIK -> submissions sicCode), needs SEC_USER_AGENT.

Run: python -m congress.run all|fetch|refs|report   (store: cache/congress/store, output: cache/congress/out)
"""
import datetime as dt
import json
import os
import sys
import time
from collections import defaultdict

import requests

from congress import jurisdiction as J

VERSION = "congress-1.0.1"
BASE = "https://www.bargo.ai/free-apis/congress/v1"
CL = "https://raw.githubusercontent.com/unitedstates/congress-legislators/main/"
ROOT = os.environ.get("CONGRESS_DIR", "cache/congress")
STORE, OUT = os.path.join(ROOT, "store"), os.path.join(ROOT, "out")
CREDIT = "Trade data: Bargo Congress Trades API (https://www.bargo.ai/free-apis/congress), from House and Senate STOCK Act filings."
LOG = []


def log(msg):
    LOG.append(msg)
    print(msg, flush=True)


def _load(name, default):
    p = os.path.join(STORE, name)
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _save(name, obj):
    os.makedirs(STORE, exist_ok=True)
    with open(os.path.join(STORE, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=0)


def trade_key(t):
    return "|".join(str(t.get(k) or "") for k in
                    ("member_slug", "ticker", "asset", "type", "transaction_date", "disclosure_date", "amount_range"))


# ------------------------------------------------------------------ fetch
def fetch(days=None):
    """Page /trades from `days` back to today until the daily row budget or the data runs out; append new rows."""
    key = os.environ.get("BARGO_API_KEY", "").strip()
    hdr = {"X-Api-Key": key} if key else {}
    limit = 250 if key else 100
    have = _load("trades.json", [])
    seen = defaultdict(int)
    for t in have:
        seen[trade_key(t)] += 1
    if days is None:
        days = 60 if have else 95
    frm = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    added, page, rows_left = 0, 0, None
    log("fetch: %s, from %s, page size %d" % ("free key" if key else "keyless (100 rows/day)", frm, limit))
    while True:
        r = requests.get(BASE + "/trades", params={"from": frm, "limit": limit, "page": page}, headers=hdr, timeout=60)
        if r.status_code == 429:
            log("fetch: daily budget reached (429) at page %d" % page)
            break
        if r.status_code != 200:
            log("fetch: HTTP %d at page %d: %s" % (r.status_code, page, r.text[:200]))
            break
        rows_left = r.headers.get("X-RateLimit-Rows-Remaining")
        body = r.json()
        rows = body.get("trades", [])
        got = defaultdict(int)
        for t in rows:
            k = trade_key(t)
            got[k] += 1
            if got[k] > seen[k]:          # same trade twice in one filing stays twice
                t["_fetched"] = dt.date.today().isoformat()
                have.append(t)
                seen[k] += 1
                added += 1
        log("fetch: page %d -> %d rows (%d new); rows left today %s" % (page, len(rows), added, rows_left))
        if len(rows) < limit or (rows_left is not None and int(rows_left) <= 0):
            break
        page += 1
        time.sleep(1)
    _save("trades.json", have)
    log("fetch: store holds %d trades (%d added this run)" % (len(have), added))
    return added


# ------------------------------------------------------------------ reference data
def refs():
    import yaml
    leg = yaml.safe_load(requests.get(CL + "legislators-current.yaml", timeout=60).text)
    mem = yaml.safe_load(requests.get(CL + "committee-membership-current.yaml", timeout=60).text)
    com = yaml.safe_load(requests.get(CL + "committees-current.yaml", timeout=60).text)
    names = {}
    for c in com:
        names[c["thomas_id"]] = c["name"]
        for s in c.get("subcommittees", []):
            names[c["thomas_id"] + s["thomas_id"]] = c["name"] + ": " + s["name"]
    people = {}
    for p in leg:
        t = p["terms"][-1]
        people[p["id"]["bioguide"]] = {
            "name": p["name"].get("official_full") or "%s %s" % (p["name"]["first"], p["name"]["last"]),
            "first": p["name"]["first"], "last": p["name"]["last"], "nick": p["name"].get("nickname", ""),
            "chamber": "house" if t["type"] == "rep" else "senate", "state": t["state"],
            "district": t.get("district"), "party": t.get("party", ""), "seats": []}
    for code, lst in mem.items():
        for m in lst:
            b = m.get("bioguide")
            if b in people:
                people[b]["seats"].append({"code": code, "name": names.get(code, code),
                                           "title": m.get("title", ""), "party_side": m.get("party", "")})
    _save("legislators.json", people)
    log("refs: %d current members, %d committee and subcommittee codes" % (len(people), len(names)))
    sic_lookup()


def sic_lookup():
    ua = " ".join(os.environ.get("SEC_USER_AGENT", "").split())  # 1.0.1: secret may hold a line break
    if not ua:
        log("refs: SEC_USER_AGENT not set; industries skipped")
        return
    hdr = {"User-Agent": ua}
    sic = _load("sic.json", {})
    tick = requests.get("https://www.sec.gov/files/company_tickers.json", headers=hdr, timeout=60).json()
    cik = {v["ticker"].upper(): int(v["cik_str"]) for v in tick.values()}
    want = sorted({(t.get("ticker") or "").upper() for t in _load("trades.json", [])} - set(sic) - {""})
    n = 0
    for tk in want:
        c = cik.get(tk) or cik.get(tk.replace(".", "-"))
        if not c:
            sic[tk] = {"sic": None, "desc": "not an SEC filer (fund, ETF, foreign or delisted)"}
            continue
        r = requests.get("https://data.sec.gov/submissions/CIK%010d.json" % c, headers=hdr, timeout=60)
        if r.status_code == 200:
            j = r.json()
            s = j.get("sic")
            sic[tk] = {"sic": int(s) if s else None, "desc": j.get("sicDescription", ""), "name": j.get("name", "")}
            n += 1
        time.sleep(0.15)
    _save("sic.json", sic)
    log("refs: industry for %d new tickers (%d known)" % (n, len(sic)))


# ------------------------------------------------------------------ matching and report
def match_member(t, people):
    """Bargo member -> bioguide by chamber + state (+ district for the House), checked by last name."""
    ch, st = (t.get("chamber") or "").lower(), (t.get("state") or "").upper()
    state, dist = st[:2], st[2:]
    nm = (t.get("member") or "").lower()
    cands = [b for b, p in people.items() if p["chamber"] == ch and p["state"] == state]
    if ch == "house" and dist.isdigit():
        cands = [b for b in cands if people[b]["district"] is not None and int(people[b]["district"]) == int(dist)]
    hit = [b for b in cands if people[b]["last"].lower() in nm]
    if len(hit) == 1:
        return hit[0]
    allhit = [b for b, p in people.items() if p["chamber"] == ch and p["last"].lower() in nm
              and (p["first"].lower() in nm or (p["nick"] or "-").lower() in nm)]
    return allhit[0] if len(allhit) == 1 else None


def mid(t):
    lo, hi = t.get("amount_low"), t.get("amount_high")
    if lo is None and hi is None:
        return None
    if hi is None:
        return float(lo)
    return (float(lo or 0) + float(hi)) / 2.0


def report():
    trades = _load("trades.json", [])
    people = _load("legislators.json", {})
    sic = _load("sic.json", {})
    today = dt.date.today()
    rows, unmatched = [], set()
    for t in trades:
        b = match_member(t, people) if people else None
        if not b:
            unmatched.add(t.get("member"))
        p = people.get(b, {})
        tk = (t.get("ticker") or "").upper()
        s = sic.get(tk, {}).get("sic")
        rel = [x for x in p.get("seats", []) if J.covers(x["code"], s)]
        lag = None
        if t.get("transaction_date") and t.get("disclosure_date"):
            lag = (dt.date.fromisoformat(t["disclosure_date"]) - dt.date.fromisoformat(t["transaction_date"])).days
        rows.append({**t, "bioguide": b, "party": p.get("party", ""), "ticker": tk, "sic": s,
                     "industry": sic.get(tk, {}).get("desc", ""), "lag_days": lag, "mid": mid(t),
                     "relevant": [{"code": x["code"], "name": J.MAP[x["code"]][0], "title": x["title"]} for x in rel]})
    # estimated net position per member and stock (midpoints; purchases +, sales -)
    pos = defaultdict(lambda: {"buy": 0.0, "sell": 0.0, "n": 0, "last": ""})
    for r in rows:
        if r["mid"] is None or r["type"] not in ("purchase", "sale"):
            continue
        k = (r.get("member"), r["ticker"] or r.get("asset"))
        pos[k]["buy" if r["type"] == "purchase" else "sell"] += r["mid"]
        pos[k]["n"] += 1
        pos[k]["last"] = max(pos[k]["last"], r.get("transaction_date") or "")
    # members
    by_m = defaultdict(list)
    for r in rows:
        by_m[r.get("member")].append(r)
    members = []
    for m, lst in by_m.items():
        b = lst[0]["bioguide"]
        p = people.get(b, {})
        lead = [x for x in p.get("seats", []) if x["title"] in ("Chairman", "Chair", "Ranking Member", "Vice Chairman",
                                                                  "Vice Chair", "Co-Chair")]
        members.append({"member": m, "chamber": lst[0].get("chamber"), "party": p.get("party", ""),
                        "trades": len(lst), "buys": sum(r["type"] == "purchase" for r in lst),
                        "sells": sum(r["type"] == "sale" for r in lst),
                        "relevant": sum(bool(r["relevant"]) for r in lst),
                        "leader_seats": ["%s (%s)" % (x["name"], x["title"]) for x in lead],
                        "overseeing_seats": sorted({J.MAP[x["code"]][0] for x in p.get("seats", []) if x["code"] in J.MAP}),
                        "matched": b is not None})
    members.sort(key=lambda x: (-x["relevant"], -x["trades"]))
    rel = sorted([r for r in rows if r["relevant"]], key=lambda r: r.get("transaction_date") or "", reverse=True)
    # clusters: stocks bought by >= 2 members with a relevant seat in the last 30 days of transactions
    cut = (today - dt.timedelta(days=30)).isoformat()
    clus = defaultdict(set)
    for r in rel:
        if r["type"] == "purchase" and (r.get("transaction_date") or "") >= cut:
            clus[r["ticker"]].add(r.get("member"))
    clusters = sorted([(k, sorted(v)) for k, v in clus.items() if len(v) >= 2], key=lambda x: -len(x[1]))
    span = sorted(r.get("transaction_date") for r in rows if r.get("transaction_date"))
    os.makedirs(OUT, exist_ok=True)
    js = {"version": VERSION, "jurisdiction": J.VERSION, "built": dt.datetime.utcnow().isoformat(timespec="minutes") + "Z",
          "credit": CREDIT, "trades": len(rows), "span": [span[0], span[-1]] if span else None,
          "unmatched_members": sorted(x for x in unmatched if x), "members": members,
          "relevant_trades": [{k: r.get(k) for k in ("transaction_date", "disclosure_date", "lag_days", "member", "chamber",
                                                       "party", "ticker", "industry", "type", "amount_range", "perf_pct",
                                                       "relevant")} for r in rel],
          "clusters_30d": clusters,
          "positions": [{"member": k[0], "ticker": k[1], "est_net_usd": round(v["buy"] - v["sell"]), "trades": v["n"],
                         "last_trade": v["last"]} for k, v in sorted(pos.items(), key=lambda kv: -abs(kv[1]["buy"] - kv[1]["sell"]))]}
    with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as f:
        json.dump(js, f, ensure_ascii=False, indent=1)
    write_md(js)
    log("report: %d trades (%s to %s), %d members, %d committee-relevant trades, %d clusters, %d unmatched members"
        % (len(rows), *(js["span"] or ["-", "-"]), len(members), len(rel), len(clusters), len(js["unmatched_members"])))


def money(x):
    return "${:,.0f}".format(x)


def write_md(js):
    L = ["# Congress trades: committee-relevant trading", "", "_" + js["credit"] + "_", "",
         "Built %s (%s, %s). %d disclosed trades, transaction dates %s to %s. Free tier = last ~3 months; the store "
         "grows with every run." % (js["built"], js["version"], js["jurisdiction"], js["trades"], *(js["span"] or ["-", "-"])),
         "", "**Committee-relevant** = the company's SEC industry code falls inside what one of the member's current "
         "committees or Appropriations subcommittees oversees (congress/jurisdiction.py, a judgement map). Amounts are "
         "the disclosed ranges; net position = purchases minus sales at range midpoints over the stored trades, an "
         "estimate, not holdings. Committee seats are CURRENT (not as of the trade date).", "",
         "## Members (most committee-relevant trades first)", "",
         "| Member | Chamber | Party | Trades | Buys | Sells | Committee-relevant | Leadership seats | Oversight seats |",
         "|---|---|---|---|---|---|---|---|---|"]
    for m in js["members"][:60]:
        L.append("| %s | %s | %s | %d | %d | %d | %d | %s | %s |" % (
            m["member"], m["chamber"], m["party"], m["trades"], m["buys"], m["sells"], m["relevant"],
            "; ".join(m["leader_seats"]) or "-", "; ".join(m["overseeing_seats"]) or "-"))
    L += ["", "## Stocks bought by 2+ committee-relevant members (last 30 days)", ""]
    L += ["- %s: %s" % (k, ", ".join(v)) for k, v in js["clusters_30d"]] or ["- none"]
    L += ["", "## Committee-relevant trades (newest first)", "",
          "| Traded | Disclosed (lag d) | Member | Ticker | Industry | Type | Amount | Since trade | Committee (title) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in js["relevant_trades"][:300]:
        L.append("| %s | %s (%s) | %s | %s | %s | %s | %s | %s | %s |" % (
            r["transaction_date"], r["disclosure_date"], r["lag_days"], r["member"], r["ticker"], r["industry"][:40],
            r["type"], r["amount_range"], "-" if r["perf_pct"] is None else "%+.1f%%" % r["perf_pct"],
            "; ".join("%s%s" % (x["name"], " (%s)" % x["title"] if x["title"] else "") for x in r["relevant"])))
    L += ["", "## Largest estimated net positions (stored trades)", "",
          "| Member | Ticker | Est. net | Trades | Last trade |", "|---|---|---|---|---|"]
    for p in js["positions"][:60]:
        L.append("| %s | %s | %s | %d | %s |" % (p["member"], p["ticker"], money(p["est_net_usd"]), p["trades"], p["last_trade"]))
    if js["unmatched_members"]:
        L += ["", "Not matched to a current member (former members or name differences): " + ", ".join(js["unmatched_members"])]
    with open(os.path.join(OUT, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main(step):
    t0 = time.time()
    try:
        if step in ("all", "fetch"):
            fetch()
        if step in ("all", "refs"):
            refs()
        if step in ("all", "report"):
            report()
        status = "OK"
    except Exception as e:  # 1.0.1: never print an exception's text (it can carry a secret); type and place only
        import traceback
        tb = traceback.extract_tb(e.__traceback__)[-1]
        log("ERROR: %s in %s line %d (message withheld)" % (type(e).__name__, os.path.basename(tb.filename), tb.lineno))
        status = "FAILED"
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "status.md"), "w", encoding="utf-8") as f:
        f.write("# congress run %s (%s, %.0f s)\n\n%s\n\n```\n%s\n```\n" % (
            dt.datetime.utcnow().isoformat(timespec="minutes"), status, time.time() - t0, CREDIT, "\n".join(LOG)))
    return 0 if status == "OK" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "all"))
