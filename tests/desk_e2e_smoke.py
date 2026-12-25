"""End-to-end smoke test of the three desk modules together (merge of judge-1.0.0, engine-1.0.2, feed-1.3.1), on
INVENTED data only, through the modules' real command lines, in one temporary folder:

  feed output (the feed's own file layout) -> judgment round (python -m desks.judge_cli round, stub model tool)
  -> engine dry scan -> seal part 1 (first scan) -> second scan -> part 2 (returns) -> ledger-check

The code runs from a copy of the repository's code in the temporary folder (cache/ there holds the invented Triage
cache and feed output; nothing is written into the repository). The SEC's files come from the invented fixtures of
tests/desk_judge_smoke.py (SCREENER_FIXTURES). The engine's clock is set by a wrapper that calls the real main()
with the arguments (scan days lie after today's date). No network, no real company, no return of a real company.

Also: cross-module checks that no single module's test sees (one desk rule in both modules, the workflows' shared
settings, the registry's code hashes and frozen_texts).

python3 tests/desk_e2e_smoke.py   ->  DESK E2E SMOKE OK
"""
import gzip
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

T0 = time.time()
NCHECK, FAILED = [0], []
TMP = tempfile.mkdtemp(prefix="desk_e2e_")
COPY = os.path.join(TMP, "repo")
PW = "invented-e2e-password"
N = 90                                   # 24.21 (a): the first scan needs at least 82 desk companies
D1, D2 = "2027-06-30", "2027-07-30"      # month-end scan days of the invented panel (D2 a Friday)
T1, T2 = "2027-06-30", "2027-07-31"      # the feed's scan dates (calendar month-ends, 24.20)
NOW1, NOW2 = "2027-07-02T12:00:00Z", "2027-08-03T12:00:00Z"


def ok(cond, what):
    NCHECK[0] += 1
    if not cond:
        FAILED.append(what)
        print("  FAIL " + what)


def gzw(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as g:
            g.write(json.dumps(obj).encode())


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def h01(*a):
    return int(hashlib.sha256("|".join(str(x) for x in a).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


# ------------------------------------------------------------------------------------------------- the copy
def make_copy():
    for d in ("desks", "qs", "screens", "triage", os.path.join("tools", "equity", "verified")):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(COPY, d),
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for f in ("config.json", os.path.join("docs", "research", "equity", "newsys", "CHANGES.md")):
        os.makedirs(os.path.dirname(os.path.join(COPY, f)) or COPY, exist_ok=True)
        shutil.copy(os.path.join(ROOT, f), os.path.join(COPY, f))
    # the judge's texts frozen IN THE COPY (registry + CHANGES.md), as 22.21 will do after the rehearsal
    sys.path.insert(0, COPY)
    from desks import judge as JC
    h = JC.text_hashes()
    rp = os.path.join(COPY, "desks", "registry.json")
    reg = json.load(open(rp))
    reg["frozen_texts"] = h
    json.dump(reg, open(rp, "w"), indent=1)
    with open(os.path.join(COPY, "docs", "research", "equity", "newsys", "CHANGES.md"), "a") as f:
        f.write("\n| invented | - | texts frozen for the end-to-end test: %s | - | - |\n" % " ".join(h.values()))
    sys.path.remove(COPY)
    return h


# ------------------------------------------------------------------------------------------------- invented data
def load_judge_fixtures():
    """the invented SEC files of tests/desk_judge_smoke.py (imported; its main() does not run)"""
    spec = importlib.util.spec_from_file_location("desk_judge_smoke_fx", os.path.join(HERE, "desk_judge_smoke.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for i in range(N):
        m.make_company(i)
    # balance-sheet lines for the figures and the sector drivers (invented, filed with each 10-Q / 10-K)
    for i in range(N):
        p = os.path.join(m.FX, "data.sec.gov", "api", "xbrl", "companyfacts", "CIK%010d.json" % m.cik_of(i))
        if not os.path.exists(p):
            continue
        cf = json.load(open(p))
        g = cf["facts"]["us-gaap"]
        rev = [e for e in g["Revenues"]["units"]["USD"] if e["form"] in ("10-Q", "10-K")]
        for tag, base in (("StockholdersEquity", 4e8), ("Assets", 9e8), ("CashAndCashEquivalentsAtCarryingValue", 1e8),
                          ("LongTermDebt", 2e8), ("AssetsCurrent", 3e8), ("LiabilitiesCurrent", 1.5e8),
                          ("InventoryNet", 6e7), ("DeferredRevenueCurrent", 2e7)):
            ents, seen = [], set()
            for e in rev:
                if e["end"] in seen:
                    continue
                seen.add(e["end"])
                ents.append({"end": e["end"], "val": round(base * (1 + 0.01 * i) * (1 + h01(tag, i, e["end"]) * 0.2)),
                             "accn": e["accn"], "fy": e["fy"], "fp": e["fp"], "form": e["form"], "filed": e["filed"]})
            g[tag] = {"units": {"USD": ents}}
        with open(p, "w") as f:
            json.dump(cf, f)
    return m


def grid_days():
    from datetime import date, timedelta
    g, y, mth = [], 2026, 5
    while (y, mth) <= (2027, 9):
        last = (date(y + (mth == 12), mth % 12 + 1, 1) - timedelta(days=1))
        if last.isoformat() == "2027-07-31":
            last = date(2027, 7, 30)                         # the month-end scan day is a trading day (24.20)
        for d in (date(y, mth, 15), last):
            e = d + timedelta(days=1)
            while e.weekday() >= 5:
                e += timedelta(days=1)
            g.append({"ym": d.isoformat(), "d": d.isoformat(), "e": e.isoformat()})
        y, mth = (y + 1, 1) if mth == 12 else (y, mth + 1)
    return g


def write_cache(fx, ciks):
    from qs.extract import facts_subset
    tri = os.path.join(COPY, "cache", "tri")
    grid = grid_days()
    gzw(os.path.join(tri, "grid.json.gz"), grid)
    for g in grid:
        comp = {}
        for i, c in enumerate(ciks):
            comp[c] = {"tk": "TK%d" % i, "nm": "Invented Devices %d Inc" % i, "sic": "3674", "sym": "TK%d" % i,
                       "px": 20.0, "mc": 9e10 / (i + 1), "adv": 5e6, "dd": -round(h01("dd", g["ym"], c) * 0.5, 4)}
        comp["7799001"] = {"tk": "OT", "nm": "Other", "sic": "2834", "sym": "OT", "px": 20.0, "mc": 5e9, "adv": 5e6,
                           "dd": -0.1}                                      # outside rule ZLA: never on the desk
        comp["7799002"] = {"tk": "OT2", "nm": "Cheap", "sic": "3674", "sym": "OT2", "px": 3.0, "mc": 5e9, "adv": 5e6,
                           "dd": -0.1}                                      # under $5: never on the desk
        gzw(os.path.join(tri, "panel", g["ym"] + ".json.gz"), {"ym": g["ym"], "d": g["d"], "e": g["e"], "companies": comp})
    idx = {}
    for g in grid[:-1]:
        gzw(os.path.join(tri, "returns", g["ym"] + ".json.gz"),
            {c: [round(h01("ret", g["ym"], c) * 0.2 - 0.1, 6), "ok"] for c in ciks + ["7799001", "7799002"]})
        idx[g["ym"]] = {"SPY": 0.01, "IWM": 0.005}
    gzw(os.path.join(tri, "returns", "index.json.gz"), idx)
    # the Triage facts store (figures, 20.1): the facts_subset shape
    for c in ciks:
        p = os.path.join(fx, "data.sec.gov", "api", "xbrl", "companyfacts", "CIK%010d.json" % int(c))
        if os.path.exists(p):
            gzw(os.path.join(COPY, "cache", "bt", "facts", "%d.json.gz" % int(c)),
                facts_subset(json.load(open(p)), quarterly_since="1990-01-01"))
    return grid


def write_feed(t, ciks, filed_after=None):
    """the feed's output for the day t in the layout desks/run.py writes after a complete run (signals_<t>,
    manifest_<t> with the feed.py sha256 and file hashes, events.json.gz, status.json.gz); the read of a REAL run's
    files is in tests/desk_feed_smoke.py (e2e_engine_reads)"""
    out = os.path.join(COPY, "cache", "desks", "feed", "out")
    os.makedirs(out, exist_ok=True)
    sys.path.insert(0, COPY)
    try:
        from desks import feed as FC
        version = FC.VERSION
    finally:
        sys.path.remove(COPY)
    sig, ev = {}, []
    for i, c in enumerate(ciks):
        n = int(h01("feed", t, c) * 4) if i % 3 else 0
        if n:
            sig[c] = {"P1": [1, n, n], "P0": [1, n + 1, n + 1]}
            for k in range(n):
                ev.append(["m%d" % k, "2027-03-31", c, 0.02, "new1", filed_after or "2027-05-15", True, "IT", "IT", True])
        if i % 7 == 0:
            sig.setdefault(c, {})["X1"] = [1, 1, 1]
    files = {"pickers.json.gz": [], "events.json.gz": ev,
             "signals_%s.json.gz" % t: {"scan": t, "version": version, "P2": "cannot be computed", "signals": sig}}
    for n, obj in files.items():
        gzw(os.path.join(out, n), obj)
    man = {"scan": t, "version": version, "feed_sha256": sha(os.path.join(COPY, "desks", "feed.py")), "made": t,
           "files": {n: sha(os.path.join(out, n)) for n in files}}
    json.dump(man, open(os.path.join(out, "manifest_%s.json" % t), "w"), indent=1)
    gzw(os.path.join(out, "status.json.gz"), {"complete": True, "info": {"scan": t}})
    return sig


# ------------------------------------------------------------------------------------------------- running
def env(fx, stub_dir):
    e = {k: v for k, v in os.environ.items() if not k.startswith(("DESK_", "GITHUB_"))}
    e.update(PYTHONPATH=COPY, DESK_PASSWORD=PW, DESK_SITE_PASSWORD=PW, DESK_JUDGE_STORE=os.path.join(TMP, "store"),
             DESK_CLAUDE_BIN=os.path.join(HERE, "desk_judge_stub_claude.py"), DESK_STUB_DIR=stub_dir,
             SCREENER_FIXTURES=fx, SEC_USER_AGENT="e2e-test test@example.com")
    return e


def run(args, e, timeout=900):
    r = subprocess.run([sys.executable] + args, cwd=COPY, env=e, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def engine(args, e, now, fixtures_env=False):
    """the real desks.engine_cli main() with the arguments, the clock of desks.ledger and desks.judge set to now. A
    sealing run refuses SCREENER_FIXTURES (round 3): the wrapper takes it out of the environment and hands the saved
    SEC answers to the engine's company-facts reader itself (fixtures_env=True keeps it, to test the refusal)"""
    e = dict(e)
    fx = e.get("SCREENER_FIXTURES") if fixtures_env else e.pop("SCREENER_FIXTURES", None)
    code = ("import sys; from datetime import datetime, timezone; import desks.ledger as L; import desks.judge as J; "
            "L.now_utc = lambda: %r; J.utc_now = lambda: datetime.strptime(%r, '%%Y-%%m-%%dT%%H:%%M:%%SZ')"
            ".replace(tzinfo=timezone.utc); import desks.engine_cli as E; import desks.drivers as DR; "
            "from qs.sec import SECClient; _c = SECClient('e2e test@example.com', fixtures_dir=%r); "
            "E.Inputs.company_facts = lambda self, cik: DR.fetch(cik, _c); "
            "sys.exit(E.main(['desks.engine_cli'] + sys.argv[1:]))" % (now, now, fx))
    return run(["-c", code] + args, e)


def judge(args, e, now):
    """the real desks.judge_cli main() with the arguments, desks.judge's clock set to now (the scan day must be over:
    judge-1.0.1, check M4)"""
    code = ("import sys; from datetime import datetime, timezone; import desks.judge as J; "
            "J.utc_now = lambda: datetime.strptime(%r, '%%Y-%%m-%%dT%%H:%%M:%%SZ').replace(tzinfo=timezone.utc); "
            "import desks.judge_cli as C; C.main(sys.argv[1:])" % now)
    return run(["-c", code] + args, e)


def manifest(ledger, scan, part="part1"):
    p = os.path.join(ledger, "hardtech", scan, part, "manifest.json")
    return json.load(open(p)) if os.path.exists(p) else None


def t_scan_days():
    from datetime import date as _date
    from qs.btprices import BTPrices
    from triage import panel as PN
    from desks import days as DY
    from desks import engine_cli as EC
    from desks import judge as JJ

    class _M:
        def day(self, d, folder=None, adjusted=None):
            return {} if d.weekday() >= 5 else {"X": 1}
    btp = object.__new__(BTPrices)
    btp.m, btp.log = _M(), (lambda *a: None)
    g = PN.scan_grid(btp, (2026, 6), _date(2027, 3, 31))
    path = os.path.join(TMP, "days_grid.json.gz")
    gzw(path, [{k: x[k] for k in ("ym", "d", "e")} for x in g])
    grid = DY.read_grid(path)
    keep = JJ.GRID_FILE
    JJ.GRID_FILE = path
    try:
        for day, me in (("2026-12-31", True), ("2027-01-29", True), ("2026-10-30", True), ("2026-08-14", False),
                        ("2026-11-13", False)):
            eng = day in EC.month_end_scans(grid)
            jud = JJ.is_month_end(day)
            ok(day in JJ.scan_days() and eng == jud == me,
               "24.1 (round 2) %s: a %s scan day for the engine and the judge alike" % (day, "month-end" if me else "mid-month"))
        ok(EC.month_end_scans(grid) == JJ.month_end_days() and not JJ.is_month_end("2027-01-31")
           and "2027-01-31" not in EC.month_end_scans(grid), "24.1 (round 2) one list of month-end scan days")
    finally:
        JJ.GRID_FILE = keep
    from desks import engine_cli as E2
    ok("screens/ver.py" in E2.CODE and "desks/days.py" in E2.CODE and "desks/members.py" in E2.CODE,
       "24.13 (round 2) the manifest's code list holds the screens' files and the shared modules")


def main():
    hashes = make_copy()
    m = load_judge_fixtures()
    ciks = [str(m.cik_of(i)) for i in range(N)]
    write_cache(m.FX, ciks)
    write_feed(T1, ciks)
    os.makedirs(os.path.join(TMP, "store"))
    ledger = os.path.join(TMP, "ledger")
    os.makedirs(ledger)
    stub = os.path.join(TMP, "stub")
    os.makedirs(stub)
    with open(os.path.join(stub, "mode"), "w") as f:
        f.write("ok")
    e = env(m.FX, stub)

    # one desk rule in both modules (section 2): the judge's pack builder and the engine pick the same companies
    sys.path.insert(0, COPY)
    try:
        from desks import engine_cli as EC
        from desks import packs as PKC
        pan = json.load(gzip.open(os.path.join(COPY, "cache", "tri", "panel", D1 + ".json.gz"), "rt"))
        pan["companies"][ciks[3]]["mc"] = pan["companies"][ciks[4]]["mc"]           # a tie of size
        a = [r["cik"] for r in PKC.desk(D1, panel=pan)]
        b = [r["cik"] for r in EC.desk_rows(pan["companies"])]
        ok(sorted(a) == sorted(b) and len(a) == N, "2 (merge) the judge's desk = the engine's desk (%d)" % len(a))
        ok(set(PKC.halves(PKC.desk(D1, panel=pan))[0]) ==
           set(EC.B.halves(b, {r["cik"]: r["mc"] for r in EC.desk_rows(pan["companies"])})[0]),
           "22.15 (merge) the size halves agree between the judge and the engine")
    finally:
        sys.path.remove(COPY)
        for k in [k for k in sys.modules if k == "desks" or k.startswith("desks.")]:
            del sys.modules[k]

    # one function for scan days (round 2, item 10): a grid made by triage/panel.py scan_grid, read by both sides
    t_scan_days()

    # 1. the judgment round through its command line (texts frozen in the copy)
    rc, out, err = judge(["round", "--scan", D1, "--budget", "30"], e, "2027-07-01T06:00:00Z")
    ok(rc == 0 and "round closed: not yet" in out, "22.11 the round runs through desks.judge_cli (%s)" % (
        out[-300:] + err[-300:] if rc else ""))
    n_out = len([x for _d, _s, fs in os.walk(os.path.join(TMP, "store", "hardtech", "round", D1, "out")) for x in fs])
    ok(n_out >= 2 * N, "22.11 the store holds the round's sealed outputs (%d files)" % n_out)
    ok(not any(c in out for c in ciks) and "Invented" not in out, "the round's status names no company")

    # 2. engine: dry scan (writes nothing, the round stays open) then the first scan sealed
    rc, out, err = engine(["scan", "--dry", "--scan", D1], e, NOW1)
    ok(rc == 0, "the engine's dry scan runs on the merged inputs (%s)" % (out[-400:] + err[-400:] if rc else ""))
    ok(not os.path.exists(os.path.join(TMP, "store", "hardtech", "round", D1, "close.bin")),
       "22.11 a dry run does not close the round")
    rc, out, err = engine(["seal", "scan", "--scan", D1, "--ledger", ledger, "--first"], e, NOW1, fixtures_env=True)
    ok(rc != 0 and "SCREENER_FIXTURES" in out and not os.path.exists(os.path.join(ledger, "hardtech")),
       "round 3 (S7) a sealing run refuses when the test hook SCREENER_FIXTURES is set")
    rc, out, err = engine(["seal", "scan", "--scan", D1, "--ledger", ledger, "--first"], e, NOW1)
    ok(rc == 0 and "part 1 written" in out, "24.7 the first scan is sealed (%s)" % (out[-400:] + err[-400:] if rc else ""))
    ok(os.path.exists(os.path.join(TMP, "store", "hardtech", "round", D1, "close.bin")),
       "22.11 the sealing run closed the round in the judge's store (DESK_JUDGE_STORE)")
    man = manifest(ledger, D1) or {}
    ck = man.get("checks") or {}
    f = ck.get("f") or {}
    ok(f.get("judgment counts") is True and isinstance(f.get("store holds"), int) and f.get("store holds") == N
       and f.get("read") == N, "24.21 (f) the store holds %s companies for the round, the engine read %s" % (
           f.get("store holds"), f.get("read")))
    ok((ck.get("d") or {}).get("feed output") is True and (ck.get("g") or {}).get("feed day") == T1,
       "24.21 (d), (g) the feed's output for the month-end read")
    ok(man.get("feed_code_registered") in (True, False) and (man.get("feed_files") or {}).get("feed.py"),
       "24.13 the manifest carries the feed's code sha256 and whether it is the registry's")
    cbc = man.get("cannot_be_computed") or {}
    ok("P1n" not in cbc and "J7" not in cbc and "F3" not in cbc,
       "4, 22.14 P1n, J7 and F3 computed at the first scan (cannot: %s)" % sorted(cbc)[:12])
    ok(man.get("weights_in_force", {}).get("P") == 40, "19 purchases at 40 points")
    txt = json.dumps(man)
    ok(not any(c in txt for c in ciks), "24.13 the clear manifest names no company")

    # 3. second scan (no round at D2: no judgment outputs in use) and part 2 of the month D1 -> D2
    write_feed(T2, ciks, filed_after="2027-07-31")
    rc, out, err = engine(["seal", "scan", "--scan", D2, "--ledger", ledger], e, NOW2)
    ok(rc == 0 and "part 1 written" in out, "24.7 the second scan is sealed (%s)" % (out[-400:] + err[-400:] if rc else ""))
    man2 = manifest(ledger, D2) or {}
    ok(man2.get("feed_day") == T2 and man2.get("scan_day") == D2 and isinstance(man2.get("filings_after_scan_day"), int)
       and man2["filings_after_scan_day"] > 0, "24.20 t later than D: the filings dated after D behind the purchases")
    ok(((man2.get("checks") or {}).get("f") or {}).get("store holds") == 0, "24.21 (f) no round at D2: nothing held")
    rc, out, err = engine(["returns", "--scan", D2, "--ledger", ledger], e, NOW2)
    ok(rc == 0 and "parts written: 1" in out, "24.12 part 2 of the month (%s)" % (out[-400:] + err[-400:] if rc else ""))
    ok(manifest(ledger, D2, "part2") is not None, "24.12 part 2 sits in the folder of the scan that ends the month")
    rc, out, err = engine(["ledger-check", "--ledger", ledger], e, NOW2)
    ok(rc == 0 and "problems 0" in out, "24.13 ledger-check: hash chain and files (%s)" % out[-300:])

    # 4. a sealing run without the judge's store refuses (merge seam b), and an incomplete feed day fails (d)
    e2 = dict(e)
    e2.pop("DESK_JUDGE_STORE")
    ledger2 = os.path.join(TMP, "ledger2")
    os.makedirs(ledger2)
    rc, out, _err = engine(["seal", "scan", "--scan", D1, "--ledger", ledger2, "--first"], e2, NOW1)
    ok(rc != 0 and "judge's store" in out and not os.listdir(ledger2) or rc != 0 and "REFUSED" in out,
       "24.21 a sealing run without DESK_JUDGE_STORE refuses and writes no part 1")
    ok(not os.path.exists(os.path.join(ledger2, "hardtech", D1)), "... no folder for the scan")
    outd = os.path.join(COPY, "cache", "desks", "feed", "out")
    gzw(os.path.join(outd, "status.json.gz"), {"complete": False, "info": {"scan": T1}})
    rc, out, _err = engine(["seal", "scan", "--scan", D1, "--ledger", ledger2, "--first"], e, NOW1)
    ok(rc != 0 and "CHECK FAILED (d)" in out, "24.21 (d) the feed's last run for the day incomplete: check (d) fails")
    gzw(os.path.join(outd, "status.json.gz"), {"complete": True, "info": {"scan": T2}})

    # 5. cross-module: workflows, registry
    wf = {n: open(os.path.join(ROOT, ".github", "workflows", n)).read()
          for n in ("desk_scan.yml", "desk_scan_dry.yml", "desk_judge_dry.yml", "desk_feed_dry.yml")}
    import yaml
    for n, t in wf.items():
        on = yaml.safe_load(t).get(True) or yaml.safe_load(t).get("on")
        ok(list(on) == ["workflow_dispatch"], "workflows: %s starts by hand only" % n)
        ok(("HEAD:desk-record" in t) == (n == "desk_scan.yml"), "workflows: only desk_scan.yml pushes desk-record (%s)" % n)
    for n in ("desk_scan.yml", "desk_judge_dry.yml"):
        ok("DESK_JUDGE_STORE:" in wf[n] and "group: desk-judge-store" in wf[n] and "secrets.PORTAL_PASSWORD" not in wf[n]
           and "secrets.SCREENER_PASSWORD" in wf[n], "workflows: %s: one store setting, one group, one password" % n)
    ok("desk-feed-v2-" in wf["desk_scan.yml"] and "desk-feed-v2-" in wf["desk_scan_dry.yml"]
       and "desk-feed-v2-" in wf["desk_feed_dry.yml"], "workflows: one feed cache name")
    reg = json.load(open(os.path.join(ROOT, "desks", "registry.json")))
    bad = [x["id"] for x in reg["entries"] if x.get("code") and sha(os.path.join(ROOT, x["code"]["file"])) != x["code"]["sha256"]]
    ok(not bad, "4 the registry's code hashes are those of the merged files (differ: %s)" % bad[:6])
    sys.path.insert(0, ROOT)
    from desks import engine_cli as ER
    ok(ER.registry_mismatch(reg) == [] and len(reg.get("code_files") or {}) >= 16,
       "round 3 (S6) registry-check: entries and every registered desks file match")
    ok(reg.get("frozen_texts") == {}, "22.21 frozen_texts is empty until the rehearsal (registry of the repository)")
    ok(len(hashes) == 3, "22.21 the three texts hashed")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        FAILED.append("crash %s" % type(ex).__name__)
    shutil.rmtree(TMP, ignore_errors=True)
    print("checks: %d, failed %d (%.0f s)" % (NCHECK[0], len(FAILED), time.time() - T0))
    if FAILED:
        print("DESK E2E SMOKE FAILED")
        sys.exit(1)
    print("DESK E2E SMOKE OK")
