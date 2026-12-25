"""Counts-only cover check of the hard-technology desk: a reading aid for the lead before the figure composites
(OPEN-F), the sector-driver signals (OPEN-S) and the judgment packs are registered. It is outside the rules: nothing
it prints is a signal, and it reads no return of any company. It prints counts and quartiles only: no company, no
ticker, no figure of a single company.

    python tools/equity/desk_cover/cover.py OUT_DIR [SCAN ...]      (default scans: 2026-06-30 and the newest)
    env DESK_COVER_TEXT=0 skips the filing-text part (SEC fetches)."""
import importlib.util
import os
import sys
import time
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

G, I = "us-gaap", "ifrs-full"
INST = {
    "inventory": [(G, "InventoryNet"), (G, "InventoryGross"), (I, "Inventories"), (I, "CurrentInventories")],
    "receivables": [(G, "AccountsReceivableNetCurrent"), (G, "ReceivablesNetCurrent"),
                    (I, "TradeAndOtherCurrentReceivables"), (I, "CurrentTradeReceivables")],
    "deferred revenue": [(G, "ContractWithCustomerLiabilityCurrent"), (G, "DeferredRevenueCurrent"),
                         (G, "ContractWithCustomerLiability"), (G, "DeferredRevenue")],
    "orders still to deliver (RPO)": [(G, "RevenueRemainingPerformanceObligation")],
}
DUR = {
    "gross profit": [(G, "GrossProfit"), (I, "GrossProfit")],
    "cost of sales": [(G, "CostOfRevenue"), (G, "CostOfGoodsAndServicesSold"), (I, "CostOfSales")],
    "capital spending": [(G, "PaymentsToAcquirePropertyPlantAndEquipment"), (G, "PaymentsToAcquireProductiveAssets"),
                         (I, "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities")],
    "research spending": [(G, "ResearchAndDevelopmentExpense"),
                          (G, "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost")],
}
VALUE, QUALITY, MOMENTUM = ("ey", "fcfy", "ep", "bp"), ("roc", "fcfm", "opm", "s01", "s02", "b01", "c04q"), ("p03",)
OTHER = ("gr3", "sg", "g02", "dopm", "c01", "size")
FRESH = 200            # a newest quarter older than this many days at the scan is not counted


def _mod(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel.split("/")))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _d(s):
    s = str(s)[:10]
    if len(s) == 7:                       # a month name: its last day
        y, m = int(s[:4]), int(s[5:7])
        return date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)
    return date.fromisoformat(s)


def quart(v):
    v = sorted(x for x in v if x is not None)
    if not v:
        return "n/a"
    q = lambda p: v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))]      # noqa: E731
    return "min %s, quartiles %s / %s / %s, max %s (n %d)" % (v[0], q(0.25), q(0.5), q(0.75), v[-1], len(v))


def instants(sub, tags):
    """{end date: value} of the first tag that has any USD value; the value filed last wins."""
    for tax, tag in tags:
        out = {}
        for unit, ents in (((sub.get("facts") or {}).get(tax) or {}).get(tag) or {}).items():
            if unit not in ("USD", "usd"):
                continue
            for e in ents:
                if e.get("start") or not e.get("end") or e.get("val") is None:
                    continue
                k = e["end"][:10]
                if k not in out or (e.get("filed") or "") > (out[k][1] or ""):
                    out[k] = (float(e["val"]), e.get("filed"))
        if out:
            return {k: v[0] for k, v in out.items()}
    return {}


def pair_instant(D, scan):
    """(has a fresh newest value, has also the value a year earlier)"""
    if not D:
        return False, False
    last = max(D)
    if (scan - _d(last)).days > FRESH:
        return False, False
    yb = [k for k in D if abs((_d(last) - _d(k)).days - 365) <= 10]
    return True, bool(yb)


def pair_duration(PL, sub, tags, scan):
    for tax, tag in tags:
        D = PL.durations(sub, tax, tag)
        if not D:
            continue
        ends = sorted({en for (_s, en) in D})
        for en in reversed(ends):
            e = _d(en)
            if (scan - e).days > FRESH:
                break
            v = PL.qval(D, e)
            if v is None:
                continue
            p = PL.year_before(D, e)
            return True, bool(p and PL.qval(D, p) is not None)
    return False, False


SEC_INST = dict(INST, **{"deferred revenue, all of it": [(G, "ContractWithCustomerLiability"), (G, "DeferredRevenue")]})
SEC_DUR = {"research spending": DUR["research spending"], "gross profit": DUR["gross profit"]}


def sec_sub(raw, scan):
    """the SEC's company-facts file in the shape of the stored subset, keeping what was filed before the scan"""
    out = {}
    for tax, tags in ((raw or {}).get("facts") or {}).items():
        for tag, body in tags.items():
            for unit, ents in (body.get("units") or {}).items():
                keep = [e for e in ents if e.get("val") is not None and (e.get("filed") or "9999") < scan]
                if keep:
                    out.setdefault(tax, {}).setdefault(tag, {})[unit] = keep
    return {"facts": out}


def sec_part(PL, say, rows, scan, sd, raw_of, growth_ok):
    ic = {k: [0, 0] for k in SEC_INST}
    dc = {k: [0, 0] for k in SEC_DUR}
    n, book, inv_sg, either = 0, {"RPO": 0, "deferred revenue": 0}, 0, 0
    for r in rows:
        raw = raw_of(r["cik"])
        if raw is None:
            continue
        n += 1
        sub = sec_sub(raw, scan)
        res = {}
        for k, tags in SEC_INST.items():
            a, b = pair_instant(instants(sub, tags), sd)
            ic[k][0] += int(a)
            ic[k][1] += int(b)
            res[k] = b
        for k, tags in SEC_DUR.items():
            a, b = pair_duration(PL, sub, tags, sd)
            dc[k][0] += int(a)
            dc[k][1] += int(b)
        if res["orders still to deliver (RPO)"]:
            book["RPO"] += 1
        elif res["deferred revenue"] or res["deferred revenue, all of it"]:
            book["deferred revenue"] += 1
        has_inv = bool(res["inventory"] and growth_ok.get(r["cik"]))
        has_book = bool(res["orders still to deliver (RPO)"] or res["deferred revenue"] or res["deferred revenue, all of it"])
        inv_sg += int(has_inv)
        either += int(has_inv or (has_book and bool(growth_ok.get(r["cik"]))))
    say("FROM THE SEC'S OWN COMPANY-FACTS FILES (every line a company files, quarterly reports included; filed before "
        "the scan): read %d of %d" % (n, len(rows)))
    say("balance-sheet lines (fresh newest value / also a year earlier): " + "; ".join(
        "%s %d / %d" % (k, v[0], v[1]) for k, v in ic.items()))
    say("quarterly lines (fresh newest quarter / also a year earlier): " + "; ".join(
        "%s %d / %d" % (k, v[0], v[1]) for k, v in dc.items()))
    say("order book as it could be formed (RPO at both dates, else deferred revenue at both dates): RPO %d, deferred "
        "revenue %d; inventory at both dates and fresh sales growth %d; at least one of the two signals %d" % (
            book["RPO"], book["deferred revenue"], inv_sg, either))


def run(out_dir, scans):
    from triage import panel as PN
    from triage import paths as TP
    from qs.backtest_support import read_json
    PL = _mod("judge_pilot", "tools/equity/judge/pilot.py")
    from screens import ver as V
    L = []
    say = lambda s="": (L.append(s), print(s, flush=True))      # noqa: E731
    months = PN.months()
    say("# Hard-technology desk: cover check (counts only)")
    say("")
    say("panel scans on file: %d, first %s, last %s" % (len(months), months[0] if months else "n/a",
                                                       months[-1] if months else "n/a"))
    gaps = [(_d(b) - _d(a)).days for a, b in zip(months, months[1:])]
    say("days between neighbouring scans: " + quart(gaps))
    scans = scans or ["2026-06-30", months[-1]]
    want_text = os.environ.get("DESK_COVER_TEXT", "1") != "0"
    want_sec = os.environ.get("DESK_COVER_SEC", "0") == "1"
    raws = {}

    def raw_of(cik):
        if cik not in raws:
            from qs.config import load_config
            from qs.sec import SECClient, FACTS_URL
            if "client" not in raws:
                raws["client"] = SECClient(load_config()["user_agent"], per_sec=4)
            try:
                raws[cik] = raws["client"].get_json(FACTS_URL.format(cik=int(cik)))
            except Exception:  # noqa: BLE001
                raws[cik] = None
        return raws[cik]
    for day in scans:
        scan = PL.scan_at(day)
        if not scan:
            say("\n## %s: no scan" % day)
            continue
        sd = _d(scan)
        rows = PL.field(scan)
        say("\n## Scan %s (asked %s): desk %d companies" % (scan, day, len(rows)))
        grp = {}
        for r in rows:
            grp[r["grp"]] = grp.get(r["grp"], 0) + 1
        say("groups: " + ", ".join("%s %d" % kv for kv in sorted(grp.items(), key=lambda x: -x[1])))
        say("with a 12-month price change %d, with a fall from the 12-month high %d" % (
            sum(1 for r in rows if r.get("r12") is not None), sum(1 for r in rows if r.get("dd") is not None)))
        # ---- monthly returns on file (which periods have a value for the company; no value is read out)
        back = [s for s in months if sd - timedelta(days=372) <= _d(s) < sd]
        per = {s: (read_json(os.path.join(TP.RETURNS, "%s.json.gz" % s)) or {}) for s in back}
        have = []
        for r in rows:
            c = r["cik"]
            have.append(sum(1 for s in back if per[s].get(c, per[s].get(str(c))) is not None))
        say("return periods in the 12 months before the scan: %d on file; periods with a return per company: %s; "
            "companies with all of them %d, with at least half %d" % (
                len(back), quart(have), sum(1 for h in have if h == len(back)), sum(1 for h in have if 2 * h >= len(back))))
        # ---- accounts as filed
        n_acc, err = 0, 0
        fcount = {k: 0 for k in VALUE + QUALITY + MOMENTUM + OTHER}
        comp = {"value 2+ of 4": 0, "value 4 of 4": 0, "quality 4+ of 7": 0, "quality 7 of 7": 0, "momentum": 0}
        ic = {k: [0, 0] for k in INST}
        dc = {k: [0, 0] for k in DUR}
        age, qn, stale = [], 0, 0
        both = {"inventory and sales growth": 0, "deferred revenue or RPO, with a year earlier": 0}
        subs, growth_ok = {}, {}
        for r in rows:
            try:
                sub, cd = PL.company_data(r["cik"], scan)
                if cd is None or cd.latest_fy() is None:
                    continue
                n_acc += 1
                subs[r["cik"]] = True
                m = V.account_measures(cd, scan)
                if m.get("stale"):
                    stale += 1
                row = {"m": m, "mc": r.get("mc"), "dd": r.get("dd")}
                got = {k: V.value_of(k, row) is not None for k in fcount}
                for k, v in got.items():
                    fcount[k] += int(v)
                nv, nq = sum(got[k] for k in VALUE), sum(got[k] for k in QUALITY)
                comp["value 2+ of 4"] += int(nv >= 2)
                comp["value 4 of 4"] += int(nv == 4)
                comp["quality 4+ of 7"] += int(nq >= 4)
                comp["quality 7 of 7"] += int(nq == 7)
                comp["momentum"] += int(got["p03"])
                q = PL.quarters(sub, cd)
                fresh_q = bool(q) and (sd - _d(q[-1][0])).days <= FRESH
                if q:
                    age.append((sd - _d(q[-1][0])).days)
                sg = fresh_q and q[-1][2] is not None
                growth_ok[r["cik"]] = bool(sg)
                qn += int(bool(sg))
                res = {}
                for k, tags in INST.items():
                    a, b = pair_instant(instants(sub, tags), sd)
                    ic[k][0] += int(a)
                    ic[k][1] += int(b)
                    res[k] = b
                for k, tags in DUR.items():
                    a, b = pair_duration(PL, sub, tags, sd)
                    dc[k][0] += int(a)
                    dc[k][1] += int(b)
                both["inventory and sales growth"] += int(bool(res["inventory"] and sg))
                both["deferred revenue or RPO, with a year earlier"] += int(bool(
                    res["deferred revenue"] or res["orders still to deliver (RPO)"]))
            except Exception as e:  # noqa: BLE001
                err += 1
                if err <= 3:
                    say("  (a company could not be read: %s)" % type(e).__name__)
        say("accounts on file: %d of %d (errors %d; latest accounts too old for the screen engine: %d)" % (
            n_acc, len(rows), err, stale))
        say("forms of screens/ver.py with a value: " + ", ".join("%s %d" % (k, fcount[k]) for k in fcount))
        say("composites as they could be formed: " + ", ".join("%s %d" % kv for kv in comp.items()))
        say("newest quarter with sales: days before the scan: " + quart(age))
        say("fresh quarterly sales growth on a year earlier: %d" % qn)
        say("balance-sheet lines (fresh newest value / also a year earlier): " + "; ".join(
            "%s %d / %d" % (k, v[0], v[1]) for k, v in ic.items()))
        say("quarterly lines (fresh newest quarter / also a year earlier): " + "; ".join(
            "%s %d / %d" % (k, v[0], v[1]) for k, v in dc.items()))
        say("pairs: " + "; ".join("%s %d" % kv for kv in both.items()))
        if want_sec:
            sec_part(PL, say, rows, scan, sd, raw_of, growth_ok)
        # ---- filing text
        if not want_text:
            continue
        from qs.config import load_config
        from qs.sec import SECClient, SUBMISSIONS_URL, doc_url
        client = SECClient(load_config()["user_agent"], per_sec=4)
        t0 = time.time()
        lo = (sd - timedelta(days=460)).isoformat()
        c = {"submissions read": 0, "10-K in the 460 days before": 0, "10-Q after it": 0, "20-F or 40-F filer": 0,
             "name changed after the scan": 0, "has earlier names": 0, "business 800+ words": 0, "risk": 0,
             "discussion (10-K)": 0, "discussion (10-Q)": 0, "competition excerpt": 0, "text errors": 0}
        words, kage, qage = [], [], []
        for n, r in enumerate(rows):
            try:
                j = client.get_json(SUBMISSIONS_URL.format(cik=int(r["cik"])))
                c["submissions read"] += 1
                fn = j.get("formerNames") or []
                c["has earlier names"] += int(bool(fn))
                c["name changed after the scan"] += int(any((x.get("to") or "")[:10] > scan for x in fn))
                rc = (j.get("filings") or {}).get("recent") or {}
                fl = list(zip(rc.get("form") or [], rc.get("filingDate") or [], rc.get("accessionNumber") or [],
                              rc.get("primaryDocument") or [], rc.get("reportDate") or []))
                k = sorted((x for x in fl if x[0] == "10-K" and lo <= x[1] <= scan), key=lambda x: x[1])
                if not k:
                    c["20-F or 40-F filer"] += int(any(x[0] in ("20-F", "40-F") and lo <= x[1] <= scan for x in fl))
                    continue
                tenk = k[-1]
                c["10-K in the 460 days before"] += 1
                kage.append((sd - _d(tenk[1])).days)
                q = sorted((x for x in fl if x[0] == "10-Q" and tenk[1] < x[1] <= scan), key=lambda x: x[1])
                tenq = q[-1] if q else None
                c["10-Q after it"] += int(bool(tenq))
                if tenq:
                    qage.append((sd - _d(tenq[1])).days)
                txt = PL.html_text(client.get_bytes(doc_url(r["cik"], tenk[2], tenk[3])))
                bus, risk, mda = PL.section(txt, "business"), PL.section(txt, "risk"), PL.section(txt, "mda")
                okb = len(bus.split()) >= 800
                c["business 800+ words"] += int(okb)
                c["risk"] += int(bool(risk))
                c["discussion (10-K)"] += int(bool(mda))
                comp_x = PL.competition(bus, PL.WORDS["business"]) if okb else ""
                c["competition excerpt"] += int(bool(comp_x))
                mq = ""
                if tenq:
                    mq = PL.section(PL.html_text(client.get_bytes(doc_url(r["cik"], tenq[2], tenq[3]))), "mda_q")
                    c["discussion (10-Q)"] += int(bool(mq))
                if okb:
                    w = sum(len(PL.first_words(s, PL.WORDS[k2]).split()) for s, k2 in (
                        (bus, "business"), (risk, "risk"), (mda, "mda"), (mq, "mda_q")) if s) + len(comp_x.split())
                    words.append(w)
            except Exception as e:  # noqa: BLE001
                c["text errors"] += 1
                if c["text errors"] <= 3:
                    say("  (a filing could not be read: %s)" % type(e).__name__)
            if (n + 1) % 25 == 0:
                print("  ... %d of %d, %.0f s" % (n + 1, len(rows), time.time() - t0), flush=True)
        say("filing text: " + "; ".join("%s %d" % kv for kv in c.items()))
        say("days from the 10-K's filing to the scan: " + quart(kage))
        say("days from the 10-Q's filing to the scan: " + quart(qage))
        say("words of text a pack would hold (limits of the pilot): " + quart(words))
        say("time for the text part: %.0f s" % (time.time() - t0))
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, "status.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
