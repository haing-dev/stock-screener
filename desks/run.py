"""Live purchase feed: build or resume, and the counts-only status (PURCHASE_FEED_SPEC_v1.md sections 2, 5, 6).

  python -m desks.run feed --scan YYYY-MM-DD     build or resume everything for the scan; outputs under
                                                cache/desks/feed/out (signals only when nothing is missing)
  python -m desks.run status                     the counts-only status of the last run (no company, no manager,
                                                no CUSIP)

Order of work: (1) list the SEC's 13F data sets and read every window the scan's history needs into the store;
(2) look up the CUSIPs of the kept filings (OpenFIGI, SEC ticker file, SEC profiles); (3) managers with at least
NEARLIER passing quarter-ends in the data sets: their 13F-HR filings after the newest data set's window, from
EDGAR; (4) the rules of desks/feed.py. Each step stops at the time budget (DESK_FEED_BUDGET_MIN, default 240
minutes) and the next run goes on from what is kept. Secrets: SEC_USER_AGENT (required), OPENFIGI_API_KEY (optional),
read from the environment, never printed.
"""
import hashlib
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import date

from qs.config import CACHE_DIR

from . import diag as D
from . import feed as F
from . import ids as I
from . import sec13f as S

ROOT = os.path.join(CACHE_DIR, "desks", "feed")
STORE = os.path.join(ROOT, "store")
EDGAR = os.path.join(ROOT, "edgar")
IDS = os.path.join(ROOT, "ids")
OUT = os.path.join(ROOT, "out")
WORK = os.path.join(ROOT, "_work")
FEED_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "feed.py")
ZLA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "equity", "verified",
                        "sectors.py")


def log(*a):
    print(*a, flush=True)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


EDGAR_MAX_DAYS = 200                 # days after the newest data set that EDGAR may fill (spec 10.5)
STEP = ["start"]                     # the step the run is in (printed with an error's class, spec 10.8)


def error_line(e):
    """an error for the public log: its class and the step only, nothing of its text (spec 10.8)"""
    return "ERROR %s in step %s" % (type(e).__name__, STEP[0])


BUDGET_MAX = 280                     # minutes; the job is cut at 300


def check_budget(v):
    """the time budget in minutes: a number from 0 to BUDGET_MAX, else the default 240"""
    try:
        b = float(v)
    except (TypeError, ValueError):
        return 240.0
    if b != b or b < 0 or b == float("inf"):
        return 240.0
    return min(b, float(BUDGET_MAX))


def check_scan(scan, today):
    """None when the scan is a month-end not after today, else the reason"""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", scan or ""):
        return "scan date must be YYYY-MM-DD"
    try:
        date.fromisoformat(scan)
    except ValueError:
        return "scan date is not a date"
    if F.month_end(F.mi(scan)) != scan:
        return "scan date must be a month-end"
    if scan > today:
        return "scan date is after today"
    return None


# ------------------------------------------------------------------------------------------------- network (real)
def clean_ua(s):
    """the SEC user agent as one header line: the secret can hold a line break, which breaks every request"""
    return " ".join((s or "").split())


class SecNet:
    def __init__(self):
        ua = clean_ua(os.environ.get("SEC_USER_AGENT", ""))
        if not ua:
            raise SystemExit("SEC_USER_AGENT is not set")
        from qs.sec import SECClient
        self.client = SECClient(ua, per_sec=8)

    def get(self, url):
        from qs.holders import _fetch
        return _fetch(self.client, url, timeout=900)


# ------------------------------------------------------------------------------------------------- panel and desk
def zla_ranges():
    import importlib.util
    spec = importlib.util.spec_from_file_location("desk_sectors", ZLA_FILE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return [tuple(r) for r in m.RULES["ZLA"]["ranges"]]


def panel_companies(scan, months, load):
    """the companies of the newest panel scan day on or before the scan day (the panel's files are named by their
    scan day, two a month), or None"""
    yms = [m for m in months() if m <= scan]
    return (load(yms[-1]) or {}).get("companies") if yms else None


def panel_and_desk(scan, loader=None):
    """(every company of the panel file for the scan, the hard-technology desk) as CIK sets, or (None, None)"""
    from qs.industry import in_ranges
    if loader is None:
        from triage import panel as PN
        companies = panel_companies(scan, PN.months, PN.load)
    else:
        companies = loader(scan)
    if not companies:
        return None, None
    from screens.run import base_rows
    rng = zla_ranges()
    desk = {r["cik"] for r in base_rows(companies) if in_ranges(r.get("sic"), rng)}
    return {str(c) for c in companies}, desk


# ------------------------------------------------------------------------------------------------- the run
def fault_limit(faults, r):
    """spec 13.11 (a): over the limit, judged against the filings the form index listed (update_edgar's first value)"""
    return r is not None and S.fault_over(faults, r[0])


def load_store(paths, lo, Q, src):
    out = []
    for p in paths:
        st = S.read_gz(p)
        if st is None:
            continue
        st["subs"] = [s for s in st.get("subs") or [] if s[2] and lo <= s[2] <= Q]
        out += S.filings_of(st, src)
    return out


def feed(scan, net=None, post=None, budget_min=None, today=None, panel_loader=None, batch=None, sleep=time.sleep):
    t0 = time.time()
    budget = check_budget(budget_min if budget_min is not None else os.environ.get("DESK_FEED_BUDGET_MIN", 240))
    deadline = t0 + 60 * budget
    today = today or date.today().isoformat()
    net = net or SecNet()
    post = post or I.openfigi_post
    batch = batch or I.figi_batch()
    Q, lo = F.window(scan)
    missing, info = [], {"scan": scan, "Q": Q, "lo": lo, "version": F.VERSION}
    log("feed %s: scan %s, quarter-ends %s..%s, budget %.0f min" % (F.VERSION, scan, lo, Q, budget))

    # (1) data sets
    STEP[0] = "data sets"
    links = S.list_datasets(net, date.fromisoformat(today))
    sets = S.needed(links, lo, scan)
    if not sets:
        missing.append("no 13F data set listed for the window")
    S.update_store(net, sets, STORE, deadline, log, WORK)
    have = [(u, s) for u, s in sets if os.path.exists(os.path.join(STORE, S.store_name(u)))]
    if len(have) < len(sets):
        missing.append("data sets not read yet: %d of %d" % (len(sets) - len(have), len(sets)))
    if sets and min(s[0] for _, s in sets) > F.month_end(F.mi(lo) + 1)[:8] + "01":
        missing.append("data sets do not reach back to the oldest quarter-end read")
    if S.gaps([s for _, s in sets]):
        missing.append("break between data set windows: %d" % S.gaps([s for _, s in sets]))
    info["datasets"] = [list(s) for _, s in have]
    ds = load_store([os.path.join(STORE, S.store_name(u)) for u, _ in have], lo, Q, "ds")
    seen, filings = set(), []
    for f in ds:
        if f.accn not in seen:
            seen.add(f.accn)
            filings.append(f)
    d_end = max((s[1] for _, s in have), default=None)

    # (2) companies of the data-set filings
    STEP[0] = "companies"
    figi = I.Cache(os.path.join(IDS, "figi.jsonl"), I.figi_final)
    prof = I.Cache(os.path.join(IDS, "profiles.jsonl"), I.profile_final)
    tick = {"m": None}
    lrun = I.LookupRun()                                 # the look-ups of this run, all passes together (spec 13.2)

    def lookups(fs):
        cus = {c for f in fs if f.kept for c in f.cusips}
        issuer = defaultdict(set)                        # issuer names as filed, for the name guard (spec 13.12)
        for f in fs:
            if f.kept:
                for c, n in zip(f.cusips, f.names):
                    issuer[c].add(n)
        if any(figi.due(c, today) for c in cus) and tick["m"] is None:
            tick["m"] = I.ticker_map(net)
        left = len([c for c in cus if figi.due(c, today)])
        if left and tick["m"] is not None:
            left = I.resolve_figi(cus, figi, post, tick["m"], today, deadline, batch=batch, sleep=sleep, run=lrun,
                                  issuer=issuer)
        pleft = I.resolve_profiles(I.stock_ciks(cus, figi.d), prof, net, today, deadline)
        return cus, left, pleft

    cus, left, pleft = lookups(filings)
    if tick["m"] is None and left:
        missing.append("SEC ticker file not reachable")
    if left:
        missing.append("CUSIPs still to look up: %d" % left)
    if pleft:
        missing.append("company profiles still to read: %d" % pleft)

    # (3) EDGAR after the newest data set
    STEP[0] = "EDGAR"
    n_edgar, unreadable, unreadable_all, faults, faults_why = 0, 0, 0, 0, 0
    ed_stats = {}
    info["edgar_ran"] = False
    if d_end and d_end < scan and (date.fromisoformat(scan) - date.fromisoformat(d_end)).days > EDGAR_MAX_DAYS:
        missing.append("days after the newest data set: more than %d" % EDGAR_MAX_DAYS)
    if not missing and d_end and d_end < scan:
        ids = F.classify(I.info(cus, figi.d, prof.d))
        cands = {m for m, n in F.pass_counts(filings, ids, scan).items() if n >= F.CAND_MIN}
        info["edgar_candidates"] = len(cands)
        info["edgar_ran"] = True
        r = S.update_edgar(net, d_end, scan, cands, seen, EDGAR, deadline, log, today, stats=ed_stats)
        if r is None:
            missing.append("EDGAR form index not reachable")
        elif r[2]:
            missing.append("EDGAR filings still to read: %d" % r[2])
        if os.path.isdir(EDGAR):
            paths = [os.path.join(EDGAR, x) for x in sorted(os.listdir(EDGAR))
                     if x.endswith(".json.gz") and not x.startswith("_")]
            for p in paths:
                st = S.read_gz(p) or {}
                if st.get("unreadable"):
                    unreadable_all += 1
                    unreadable += bool(st.get("filed") and d_end < st["filed"] <= scan)
                    inday = bool(st.get("filed") and d_end < st["filed"] <= scan and S.fault_record(st))
                    faults += inday                      # 13.13 (b): every stored record without a table
                    faults_why += inday and bool(st.get("why"))
            if fault_limit(faults, r):
                missing.append("EDGAR filings stored without a table: %d of %d listed" % (faults, r[0]))
            for f in load_store(paths, lo, Q, "edgar"):
                if f.accn not in seen and d_end < f.filed <= scan:
                    seen.add(f.accn)
                    filings.append(f)
                    n_edgar += 1
            cus, left, pleft = lookups(filings)
            if left:
                missing.append("CUSIPs still to look up (EDGAR filings): %d" % left)
            if pleft:
                missing.append("company profiles still to read (EDGAR filings): %d" % pleft)
    info["filings_ds"] = len(filings) - n_edgar
    info["filings_edgar"] = n_edgar
    info["edgar_unreadable"] = unreadable
    info["edgar_unreadable_all"] = unreadable_all
    info["edgar_faults"] = faults
    info["edgar_faults_reason"] = faults_why
    info["edgar_faults_noreason"] = faults - faults_why
    info["edgar_retried"] = ed_stats.get("retried", 0)
    info["edgar_retry_table"] = ed_stats.get("retry_table", 0)
    fin = I.finish_run(lrun, figi, post, today)          # one end for the run: control, then record or not
    if fin["refused"] and not fin["recorded"]:
        missing.append("refusals not recorded (%s): %d" % (fin["why"], fin["refused"]))
    info["lookup_stop"] = lrun.why or fin["why"]
    info["refused_run"] = fin["refused"]
    info["refused_recorded"] = fin["recorded"]
    info["refused_run_words"] = I.tally(lrun.refused.values())
    info["through"] = d_end
    info["minutes"] = round((time.time() - t0) / 60, 1)
    originals = defaultdict(int)
    for f in filings:
        if F.is_original(f) and f.filed and f.filed <= scan and F.is_qend(f.period):
            originals[f.period] += 1
    info["originals"] = dict(sorted(originals.items()))
    info["cusips"] = len(cus)
    info["figi_types"] = I.type_counts(cus, figi.d)
    stocks = F.classify(I.info(cus, figi.d, prof.d))
    info["prefix"] = I.prefix_counts(cus, figi, stocks, today)
    info["check"] = I.check_counts(cus, figi, stocks, today)
    info["letters"] = I.letter_counts(cus, figi, stocks, today)
    info["refusal_words"] = I.refusal_words(cus, figi)
    info["name_guard"] = I.guard_count(cus, figi.d)
    info["name_guard_stock"] = I.guard_count(cus, figi.d, stock=True)
    info["stock_matched"] = len(stocks)
    info["old_matches"] = I.old_counts(lrun)

    os.makedirs(OUT, exist_ok=True)
    if missing:
        info["missing"] = missing
        st = {"complete": False, "info": info}
        S.write_gz(os.path.join(OUT, "status.json.gz"), st)
        log("INCOMPLETE - no signal written: " + "; ".join(missing))
        return st

    STEP[0] = "rules"
    ids = F.classify(I.info(cus, figi.d, prof.d))
    res = F.compute(filings, ids, scan)
    STEP[0] = "outputs"
    pan, desk = panel_and_desk(scan, panel_loader)
    cnt = F.counts(res, pan or (), desk or ())
    try:                                                 # reading aid, aggregates only: never stops the feed
        info["diag"] = D.extra(filings, ids, res, scan, pan, desk)
    except Exception as ex:                              # noqa: BLE001
        info["diag"] = {"error": type(ex).__name__}
    names = {}
    for f in filings:
        if f.kept:
            for c, n in zip(f.cusips, f.names):
                names.setdefault(c, n)
    if tick["m"] is None:
        tick["m"] = I.ticker_map(net)
    tm = tick["m"] or {}
    cname = {v[0]: v[1] for v in tm.values()}
    info["stock_cusips"] = len(ids)
    info["name_mismatch"] = I.name_mismatch(ids, names, figi.d, cname) if tm else "ticker file not read this run"
    try:
        if tm and not info["diag"].get("error"):
            info["diag"]["names"] = D.names(ids, names, figi.d, cname)
    except Exception:                                    # noqa: BLE001
        pass
    info["panel"] = len(pan) if pan else "no panel file"
    info["desk"] = len(desk) if desk is not None else "no panel file"
    pk = [[p["mgr"], p["q"], p["n"], round(p["value"]), p["home"], p["share"], p["spec"]] for p in res["pickers"]]
    ev = [[e["mgr"], e["q"], e["company"], round(e["w"], 6), e["kind"], e["filed"], e["spec"], e["home"], e["sector"],
           e["inhome"]] for e in res["events"]]
    sig = {"scan": scan, "version": F.VERSION, "P2": F.P2_TEXT, "signals": res["signals"]}
    files = {"pickers.json.gz": pk, "events.json.gz": ev, "signals_%s.json.gz" % scan: sig}
    for name, obj in files.items():
        S.write_gz(os.path.join(OUT, name), obj)
    man = {"scan": scan, "version": F.VERSION, "feed_sha256": sha256(FEED_FILE), "made": today,
           "files": {n: sha256(os.path.join(OUT, n)) for n in files}}
    with open(os.path.join(OUT, "manifest_%s.json" % scan), "w") as f:
        json.dump(man, f, indent=1)
    st = {"complete": True, "info": info, "counts": cnt, "feed_sha256": man["feed_sha256"]}
    S.write_gz(os.path.join(OUT, "status.json.gz"), st)
    log("complete: %d pickers, %d events, %d companies with a running signal; grey zone of the loose cut %d" % (
        len(res["pickers"]), len(res["events"]), len(res["signals"]), res["grey"]))
    return st


# ------------------------------------------------------------------------------------------------- status text
def status_text(st):
    """counts only: no company, no manager, no CUSIP"""
    if not st:
        return "No feed status yet."
    i = st["info"]
    L = ["# Live purchase feed %s" % i.get("version"),
         "scan %s; quarter-ends read %s..%s; complete: %s; run %s min" % (
             i["scan"], i["lo"], i["Q"], "yes" if st.get("complete") else "NO", i.get("minutes")),
         "data sets read: %d (windows %s)" % (len(i.get("datasets") or []), ", ".join(
             "%s..%s" % tuple(s) for s in i.get("datasets") or []) or "none"),
         "filings read: data sets %s, EDGAR %s (after %s; candidate managers %s)" % (
             i.get("filings_ds"), i.get("filings_edgar"), i.get("through"), i.get("edgar_candidates", "-")),
         "CUSIPs of kept filings: %s; matched to a stock: %s; issuer and company name share no word: %s" % (
             i.get("cusips"), i.get("stock_cusips", "-"), i.get("name_mismatch", "-")),
         "CUSIPs by OpenFIGI security type: " + (", ".join("%s %d" % kv for kv in (i.get("figi_types") or {}).items())
                                                 or "none")]
    if i.get("edgar_ran"):
        L.append("EDGAR filings left out as not readable: %s of this scan's EDGAR days, %s stored in all" % (
            i.get("edgar_unreadable"), i.get("edgar_unreadable_all")))
        L.append("  of this scan's EDGAR days, stored records without a table (the limit's count): %s; with a reason "
                 "word %s, without %s (limit: more than %d and more than %.0f%% of those listed = incomplete)" % (
                     i.get("edgar_faults", "-"), i.get("edgar_faults_reason", "-"), i.get("edgar_faults_noreason", "-"),
                     S.FAULT_MAX, 100 * S.FAULT_SHARE))
        L.append("  records without a table tried again in this run: %s; of them gave a table: %s" % (
            i.get("edgar_retried", "-"), i.get("edgar_retry_table", "-")))
    L.append("identifiers whose ticker led to a company whose name shares no word with the security's names (unknown, "
             "asked again after %d days): %s, of them with a stock security type: %s" % (
                 I.RETRY_DAYS, i.get("name_guard", "-"), i.get("name_guard_stock", "-")))
    L.append("identifiers matched to a stock now: %s" % i.get("stock_matched", "-"))
    o = i.get("old_matches") or {}
    if o:
        L.append("matches made before the name guard, in this run: guarded from their own cache line without a "
                 "request %d; asked again %d (same company %d, another company %d, no company %d, refused %d, no "
                 "answer yet %d)" % (o.get("guarded", 0), o["asked"], o["same"], o["other company"], o["no company"],
                                     o["refused"], o["no answer yet"]))
    for k, d in (i.get("prefix") or {}).items():
        L.append("identifiers starting with a %s: %d; matched to a stock %d, known but not a stock %d, unknown %d, "
                 "not looked up %d, refused so far %d" % (k, d["all"], d["stock"], d["not a stock"], d["unknown"],
                                                        d["not looked up"], d["refused"]))
    for k, d in (i.get("check") or {}).items():
        L.append("  of the %s-first ones, not 9 letters or digits: %d; wrong check digit: %d (matched to a stock %d, "
                 "known to OpenFIGI %d, refused so far %d); refused so far with a right check digit: %d; right check "
                 "digit but a first letter no CINS number has (I, O, Z): %d" % (
                     k, d.get("form", 0), d["wrong"], d["wrong stock"], d["wrong known"], d["wrong refused"],
                     d["right refused"], d.get("not cins", 0)))
    if i.get("refusal_words"):
        L.append("what OpenFIGI said at the latest refusal (identifiers): " + "; ".join(
            "%s: %d" % (w, n) for w, n in i["refusal_words"]))
    if i.get("lookup_stop"):
        L.append("look-ups stopped: %s" % i["lookup_stop"])
    n_ref = i.get("refused_run") or 0
    if not n_ref:
        L.append("identifiers refused by OpenFIGI in this run: 0")
    elif i.get("refused_recorded"):
        L.append("identifiers refused by OpenFIGI in this run: %d, recorded (unknown at this scan, asked again after "
                 "%d days)" % (n_ref, I.RETRY_DAYS))
    else:
        L.append("identifiers refused by OpenFIGI in this run: %d, look-ups stopped (%s), none recorded" % (
            n_ref, i.get("lookup_stop")))
    if i.get("refused_run_words"):
        L.append("  what OpenFIGI said in this run: " + "; ".join("%s: %d" % kv for kv in i["refused_run_words"].items()))
    if i.get("letters"):
        L.append("letter-first identifiers with a right check digit, by first letter (all/stock/known not a stock/"
                 "unknown/to look up): " + ", ".join("%s %s" % (k, "/".join(str(x) for x in v))
                                                     for k, v in i["letters"].items()))
    if not st.get("complete"):
        L += ["", "MISSING (no signal written):"] + ["- " + m for m in i.get("missing") or []]
        return "\n".join(L)
    c = st["counts"]
    L += ["feed.py sha256 %s" % st.get("feed_sha256"), "",
          "| quarter-end | originals | managers | kept | passes | pickers | specialists | NEW1 | exits | matched |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for q, r in c["per_quarter"].items():
        L.append("| %s | %s | %d | %d | %d | %d | %s | %d | %d | %s |" % (
            q, (i.get("originals") or {}).get(q, 0), r["filings"], r["kept"], r["passes"], r["pickers"],
            "%d (%.0f%%)" % (r["specialists"], 100.0 * r["specialists"] / r["pickers"]) if r["pickers"] else "0",
            r["new1"], r["exits"], "-" if r["matched"] is None else "%.1f%%" % (100 * r["matched"])))
    L += ["", "pickers by home sector at %s: %s" % (c["home_quarter"], ", ".join(
        "%s %s" % kv for kv in c["home"].items()) or "none"),
          "passing filings with %d to %d distinct CUSIPs (grey zone of the loose cut): %d" % (
              F.NMAX + 1, F.MAX_CUSIPS, c["grey"]),
          "unit flags: %d; pickers whose earlier filing was not kept (events not tested): %d" % (
              c["unit_flags"], c["untestable"]),
          "", "companies with a running signal at %s (panel %s companies, hard-technology desk %s):" % (
              i["scan"], i.get("panel"), i.get("desk"))]
    for s, v in c["signals"].items():
        L.append("- %s: panel %d, desk %d (all companies %d)" % (s, v["panel"], v["desk"], v["all"]))
    L.append("- P2: %s" % c["P2"])
    try:                                                 # the aid's printer never hides the status (spec 13.9)
        L += D.text(i.get("diag"))
    except Exception as ex:                              # noqa: BLE001
        L += ["", "reading aid: not printed (%s)" % type(ex).__name__]
    return "\n".join(L)


def status():
    return status_text(S.read_gz(os.path.join(OUT, "status.json.gz")))


def last_month_end(today=None):
    d = date.fromisoformat(today) if today else date.today()
    return F.month_end(F.mi(d.isoformat()) - 1)


def main(argv):
    if len(argv) > 1 and argv[1] == "status":
        print(status())
        return 0
    if len(argv) > 1 and argv[1] == "feed":
        scan = argv[argv.index("--scan") + 1] if "--scan" in argv and argv.index("--scan") + 1 < len(argv) else ""
        scan = scan or last_month_end()
        why = check_scan(scan, date.today().isoformat())
        if why:
            print(why)
            return 2
        try:
            feed(scan)
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001 - the public log gets the class and the step only
            print(error_line(e))
            return 1
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
