"""Smoke test of the judgment round (desks/secfacts.py, packs.py, ai.py, judge.py, judge_score.py, judge_cli.py;
registration sections 22 and 23; judge-1.0.0). Invented companies, filings, facts and returns only; no network; a
stub command line tool (tests/desk_judge_stub_claude.py) prints canned stream-json.

Every check is named by the paragraph it carries out. Part 2 runs planted-fault copies of each module (a copy of the
package with one fault) against the checks of its groups; each copy must make a check fail.

python3 tests/desk_judge_smoke.py              ->  DESK JUDGE SMOKE OK
python3 tests/desk_judge_smoke.py --groups G   (internal: run some groups against the package on sys.path)"""
import gzip
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if "--pkgroot" in sys.argv:
    sys.path.insert(0, sys.argv[sys.argv.index("--pkgroot") + 1])
sys.path.insert(1 if "--pkgroot" in sys.argv else 0, ROOT)

from desks import ai as A  # noqa: E402
from desks import judge as J  # noqa: E402
from desks import judge_score as JS  # noqa: E402
from desks import packs as PK  # noqa: E402
from desks import secfacts as SF  # noqa: E402

STUB = os.path.join(HERE, "desk_judge_stub_claude.py")
NCHECK = [0]
FAILS = []
T0 = time.time()
TMP = tempfile.mkdtemp(prefix="deskjudge_")
FX = os.path.join(TMP, "fx")
STAND = "2026-06-30"
RSCAN = "2027-06-30"
TODAY = "2027-02-15"
PW = "test-password"
SALT = os.path.join(TMP, "salt.json")
N_CO = 44


def ok(cond, what):
    NCHECK[0] += 1
    if not cond:
        FAILS.append(what)
        print("  FAIL " + what)


# ----------------------------------------------------------------------------------------- invented SEC files
VOCAB = ("wafer device signal module supply design market customer order product revenue margin capacity process "
         "network storage sensor test chip fab tool demand cycle partner patent board system yield logic power "
         "memory analog optical laser cable switch server").split()


def words(seed, n):
    out = []
    for k in range(n):
        out.append(VOCAB[int(hashlib.sha256(("%s|%d" % (seed, k)).encode()).hexdigest()[:6], 16) % len(VOCAB)])
    return out


def para(seed, n, per=60):
    w = words(seed, n)
    return "".join("<p>%s.</p>\n" % " ".join(w[i:i + per]) for i in range(0, n, per))


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode) as f:
        f.write(data)


KINDS = {0: "rename", 3: "nok", 5: "noacc", 7: "short", 9: "smallco", 11: "parti", 13: "items12"}


def kind_of(i):
    return KINDS.get(i, "ok")


def cik_of(i):
    return 7700000 + i


def tenk_html(i, year, kind):
    s = "%d|%d" % (i, year)
    toc = "<p>Table of Contents</p><p>Item 1. Business 3</p><p>Item 1A. Risk Factors 9</p>\n"
    if kind == "parti":
        open_ = "<p>PART I Item 1. Business</p>\n"
    elif kind == "items12":
        open_ = "<p>PART I</p><p>Items 1 and 2. Business and Properties</p>\n"
    else:
        open_ = "<p>PART I</p><p>Item 1. Business</p>\n"
    nb = 500 if kind == "short" else 1350
    bus = ("<p>Our company\u2019s \u201cproducts\u201d \u2014 chips and\u00a0tools \u2013 serve many markets.</p>\n"
           + para(s + "b", nb))
    if kind != "short":
        bus += "<p>Competition</p>\n" + para(s + "c", 600)
    risk = "" if kind == "smallco" else "<p>Item 1A. Risk Factors</p>\n" + para(s + "r", 400) + \
        "<p>Item 1B. Unresolved Staff Comments</p><p>None.</p>\n"
    props = "" if kind == "items12" else "<p>Item 2. Properties</p><p>We lease offices.</p>\n"
    legal = "<p>Item 3. Legal Proceedings</p><p>None.</p>\n"
    mda = ("<p>PART II</p><p>Item 7. Management\u2019s Discussion and Analysis</p>\n" + para(s + "m", 1100)
           + "<p>Item 7A. Quantitative and Qualitative Disclosures</p><p>None.</p><p>Item 8. Financial Statements</p>")
    return "<html><body>%s%s%s%s%s%s%s</body></html>" % (toc, open_, bus, risk, props, legal, mda)


def tenq_html(i, year, q):
    s = "%d|%d|%d" % (i, year, q)
    return ("<html><body><p>PART I</p><p>Item 2. Management\u2019s Discussion and Analysis</p>\n" + para(s + "q", 950)
            + "<p>Item 3. Quantitative and Qualitative Disclosures</p><p>None.</p></body></html>")


def quarter_rev(i, year, q):
    base = 50e6 + 7e6 * i
    g = 0.02 + 0.01 * (i % 7) - 0.03 * ((year + q + i) % 3 == 0)
    t = (year - 2021) * 4 + q
    return base * (1 + g) ** t * (1 + 0.05 * ((q + i) % 2))


def quarter_margin(i, year, q):
    return 0.05 + 0.02 * (i % 5) + 0.01 * ((year * 4 + q + i) % 4) + 0.007 * ((year + i) % 3)


QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
QSTART = {1: "01-01", 2: "04-01", 3: "07-01", 4: "10-01"}
QFILED = {1: "05-05", 2: "08-05", 3: "11-05"}


def make_company(i):
    cik, kind = cik_of(i), kind_of(i)
    ents = {"Revenues": [], "OperatingIncomeLoss": [], "NetIncomeLoss": [], "GrossProfit": [],
            "NetCashProvidedByUsedInOperatingActivities": []}
    filings = []
    n = [0]

    def accn():
        n[0] += 1
        return "0000%06d-%02d-%06d" % (cik, 27, n[0])

    def add(tag, start, end, val, a, form, filed, fy, fp):
        ents[tag].append({"start": start, "end": end, "val": round(val), "accn": a, "fy": fy, "fp": fp, "form": form,
                          "filed": filed})
    for year in range(2021, 2028):
        cum_r = cum_o = 0.0
        for q in (1, 2, 3, 4):
            if year == 2027 and q > 2:
                break
            r, mg = quarter_rev(i, year, q), quarter_margin(i, year, q)
            cum_r += r
            cum_o += r * mg
            if q < 4:
                a, filed = accn(), "%d-%s" % (year, QFILED[q])
                st, en = "%d-%s" % (year, QSTART[q]), "%d-%s" % (year, QEND[q])
                add("Revenues", st, en, r, a, "10-Q", filed, year, "Q%d" % q)
                add("OperatingIncomeLoss", st, en, r * mg, a, "10-Q", filed, year, "Q%d" % q)
                add("GrossProfit", st, en, 0.45 * r, a, "10-Q", filed, year, "Q%d" % q)
                if q > 1:
                    add("GrossProfit", "%d-01-01" % year, en, 0.45 * cum_r, a, "10-Q", filed, year, "Q%d" % q)
                    add("Revenues", "%d-01-01" % year, en, cum_r, a, "10-Q", filed, year, "Q%d" % q)
                    add("OperatingIncomeLoss", "%d-01-01" % year, en, cum_o, a, "10-Q", filed, year, "Q%d" % q)
                filings.append(("10-Q", filed, a, "q%d%d.htm" % (year, q), en))
            elif year < 2027:
                a, filed = accn(), "%d-02-20" % (year + 1)
                st, en = "%d-01-01" % year, "%d-12-31" % year
                for tag, v in (("Revenues", cum_r), ("OperatingIncomeLoss", cum_o), ("NetIncomeLoss", 0.7 * cum_o),
                               ("GrossProfit", 0.45 * cum_r), ("NetCashProvidedByUsedInOperatingActivities", 0.9 * cum_o)):
                    add(tag, st, en, v, a, "10-K", filed, year, "FY")
                filings.append(("10-K", filed, a, "k%d.htm" % year, en))
    if kind == "nok":
        filings = [f for f in filings if not (f[0] == "10-K" and f[1] >= "2025-01-01")]
    if kind != "noacc":
        cf = {"cik": cik, "entityName": "Invented %d" % i,
              "facts": {"us-gaap": {t: {"units": {"USD": e}} for t, e in ents.items()}}}
        write(os.path.join(FX, "data.sec.gov", "api", "xbrl", "companyfacts", "CIK%010d.json" % cik), json.dumps(cf))
    filings.sort(key=lambda f: f[1], reverse=True)
    subs = {"cik": str(cik), "name": "Invented Devices %d Inc" % i, "sic": "3674",
            "formerNames": ([{"name": "Old Name %d Corp" % i, "from": "2010-01-01T00:00:00.000Z",
                              "to": "2026-09-01T00:00:00.000Z"}] if kind == "rename" else []),
            "filings": {"recent": {"form": [f[0] for f in filings], "filingDate": [f[1] for f in filings],
                                   "accessionNumber": [f[2] for f in filings], "primaryDocument": [f[3] for f in filings],
                                   "reportDate": [f[4] for f in filings]}, "files": []}}
    write(os.path.join(FX, "data.sec.gov", "submissions", "CIK%010d.json" % cik), json.dumps(subs))
    for f in filings:
        if f[1] < "2025-06-01":
            continue
        base = os.path.join(FX, "www.sec.gov", "Archives", "edgar", "data", str(cik), f[2].replace("-", ""))
        if f[0] == "10-K":
            write(os.path.join(base, f[3]), tenk_html(i, int(f[4][:4]), kind))
        else:
            write(os.path.join(base, f[3]), tenq_html(i, int(f[4][:4]), int(f[3][5])))


def rows_at(scan=STAND):
    rows = [{"cik": str(cik_of(i)), "tk": "TK%d" % i, "nm": "Invented Devices %d Inc" % i, "sic": "3674",
             "grp": "Communications equipment, components and semiconductors", "mc": 9e10 / (i + 1), "dd": -0.01 * i}
            for i in range(N_CO)]
    return rows


LAG_I = 60                                    # an extra invented company (outside rows_at): its last 10-Q's facts lag


def lag_company(i):
    """Company i with the facts of the quarter that ends 2026-06-30 left out of its company-facts file (the facts
    lag the filing); its 10-Q for that quarter and the 10-Q's text are filed as usual. -> its panel row."""
    make_company(i)
    p = os.path.join(FX, "data.sec.gov", "api", "xbrl", "companyfacts", "CIK%010d.json" % cik_of(i))
    cf = json.load(open(p))
    for t, u in cf["facts"]["us-gaap"].items():
        u["units"]["USD"] = [e for e in u["units"]["USD"] if e["end"] != "2026-06-30"]
    write(p, json.dumps(cf))
    return {"cik": str(cik_of(i)), "tk": "TK%d" % i, "nm": "Invented Devices %d Inc" % i, "sic": "3674",
            "grp": "Communications equipment, components and semiconductors", "mc": 1e9, "dd": 0.0}


def new_sf(min_fetched="2000-01-01"):
    from qs.sec import SECClient
    return SF.SecFacts(os.path.join(TMP, "seccache_%d" % time.time_ns()), min_fetched=min_fetched,
                       client=SECClient("test test@example.com", fixtures_dir=FX))


def new_store(tag):
    d = os.path.join(TMP, "store_" + tag)
    shutil.rmtree(d, ignore_errors=True)
    return J.Store(d, PW, salt=SALT)


def stub_env(mode="ok"):
    sd = os.path.join(TMP, "stub_%d" % time.time_ns())
    os.makedirs(sd)
    os.environ["DESK_CLAUDE_BIN"] = STUB
    os.environ["DESK_STUB_DIR"] = sd
    with open(os.path.join(sd, "mode"), "w") as f:
        f.write(mode)
    return sd


def set_mode(sd, mode):
    with open(os.path.join(sd, "mode"), "w") as f:
        f.write(mode)


def calls(sd):
    p = os.path.join(sd, "calls.log")
    return [ln.rstrip("\n").split("|") for ln in open(p)] if os.path.exists(p) else []


NAMES_RE = re.compile(r"Invented|Old Name|TK\d+|\b77000\d\d\b")


def clean(text):
    """counts only: no invented company name, ticker or SEC number in a printed text"""
    return not NAMES_RE.search(text)


# ----------------------------------------------------------------------------------------- G_PACKS: 22.2 to 22.6
def g_packs():
    sf = new_sf()
    rows = rows_at()
    P = {r["cik"]: PK.build(r, STAND, sf) for r in rows}
    c0, cok = P["7700000"], P["7700001"]
    ok(cok["texts"]["full"] and cok["texts"]["figures"] and cok["texts"]["name"], "22.2 three packs for a company")
    for k in ("full", "figures", "name"):
        t = cok["texts"][k]
        ok(cok["sha"][k] == hashlib.sha256(t.encode("utf-8")).hexdigest(), "22.2 identity = sha256 of the text (%s)" % k)
        ok(STAND not in t and "2026-06-30" not in t, "22.2 no scan day in a pack (%s)" % k)
        ok("market value" not in t.lower() and "price" not in t.lower().replace("pricing", ""), "22.2 no price line (%s)" % k)
    ok("2026-08-05" not in cok["texts"]["full"] and "2026-06-30" not in cok["texts"]["full"],
       "22.2 nothing filed on or after the scan day")
    ok("Newest quarter in the accounts: ends 2026-03-31." in cok["texts"]["full"], "22.3 first line: newest quarter")
    # 22.2 strict: a 10-Q filed on the scan day is not read
    P2 = PK.build(rows[1], "2026-05-05", sf)
    ok("ends 2026-03-31" not in P2["texts"]["name"] and "ends 2025-12-31" in P2["texts"]["name"],
       "22.2 facts filed on the scan day are not used (strict)")
    ok(P2["info"]["tenq"] is None, "22.2 a 10-Q filed on the scan day is not used (strict)")
    P3 = PK.build(rows[1], "2026-05-06", sf)
    ok(P3["info"]["tenq"] is not None and P3["info"]["tenq"][1] == "2026-03-31", "22.3 the newest 10-Q after the 10-K")
    # 22.3 header
    ok(c0["texts"]["name"].startswith("# Old Name 0 Corp (TK0)\n\nIndustry group: Communications"),
       "22.3 header: the name as the SEC had it on the scan day, the panel ticker, the industry group")
    later = PK.build(rows[0], "2026-09-30", sf)
    ok(later["texts"]["name"].startswith("# Invented Devices 0 Inc (TK0)"), "22.3 the name after the change")
    full = cok["texts"]["full"]
    ok("Sales chance: asked." in full and "Margin chance: asked. The same quarter a year earlier ended 2025-06-30." in full,
       "22.3 / 22.5 chance lines asked with the year-earlier quarter")
    for hd in ("### Annual", "### Quarterly", "### Other", "## Report excerpts"):
        ok(hd in full, "22.3 heading %s" % hd)
    ok("### Business (opening), 10-K, period ended 2025-12-31" in full, "22.3 excerpt heading names form and period")
    ok("### Management's discussion (opening), 10-Q, period ended 2026-03-31" in full, "22.3 10-Q excerpt heading")
    ok("### Competition (excerpt), 10-K" in full and "### Risk factors (opening), 10-K" in full,
       "22.3 competition and risk excerpts")
    fig = cok["parts"]["figures"]
    ann = [ln for ln in fig.split("\n") if ln.startswith("- FY")]
    qs_ = [ln for ln in fig.split("\n") if re.match(r"- \d{4}-\d\d-\d\d:", ln)]
    ok(len(ann) == 4 and ann[-1].startswith("- FY2025"), "22.3 four fiscal years, newest last")
    ok(len(qs_) == 6 and qs_[-1].startswith("- 2026-03-31"), "22.3 six quarters, newest last")
    q4 = [ln for ln in qs_ if ln.startswith("- 2025-12-31")]
    exp = quarter_rev(1, 2025, 4) / 1e6
    ok(q4 and ("sales {:,.0f},".format(exp)) in q4[0], "22.3 a quarter from a cumulative figure minus the one before")
    gq = quarter_rev(1, 2026, 1) / quarter_rev(1, 2025, 1) - 1
    ok(("growth %+.1f%%" % (100 * gq)) in qs_[-1], "22.3 growth on a year earlier")
    oth = [ln for ln in fig.split("\n") if ln.startswith("- gross margin")]
    ok(oth and "gross margin 45.0%" in oth[0], "22.3 'Other': gross margin over the last four quarters")
    ok(oth and "share count change over three years" in oth[0] and "free cash flow margin" in oth[0],
       "22.3 'Other' line holds the six figures")
    for ch in ("\u2019", "\u201c", "\u201d", "\u2014", "\u2013", "\u00a0"):
        ok(ch not in full, "22.3 plain characters (%r)" % ch)
    ok("company's \"products\" - chips and tools - serve" in full, "22.3 the plain table turns them into plain ones")
    ok(cok["texts"]["figures"] == cok["parts"]["header"] + "\n\n" + cok["parts"]["lines"] + "\n\n" + fig + "\n",
       "22.3 the figures pack = header, lines, figures")
    ok(cok["texts"]["name"] == cok["parts"]["header"] + "\n\n" + cok["parts"]["lines"] + "\n", "22.3 name pack")
    ok(cok["texts"]["full"].startswith(cok["texts"]["figures"].rstrip("\n")), "22.3 the full pack holds all four parts")
    bw = cok["parts"]["excerpts"].split("### Business (opening)")[1].split("###")[0]
    ok(len(bw.split()) == 1300 + 6, "22.3 business opening of 1,300 words (+ heading and [...])")
    # 22.4
    for i, why in ((3, "no 10-K in the 460 days"), (5, "no accounts"), (7, "business section under 800 words")):
        p = P[str(cik_of(i))]
        ok(p["texts"]["full"] is None and p["texts"]["figures"] is None and p["texts"]["name"],
           "22.4 name pack only (%s)" % why)
        ok(p["info"]["reason"] == why, "22.4 the reason (%s)" % why)
        ok("Sales chance: not asked." in p["texts"]["name"] and "Margin chance: not asked." in p["texts"]["name"],
           "22.4 chance lines not asked (%s)" % why)
    ok("Newest quarter in the accounts: none." in P["7700005"]["texts"]["name"], "22.4 without accounts: none")
    ok("Newest quarter in the accounts: ends 2026-03-31." in P["7700003"]["texts"]["name"],
       "22.4 with accounts and no full pack: the newest quarter")
    # reader R1-R3
    for i, what in ((9, "R1 no Item 1A"), (11, "R2 PART I on the line"), (13, "R3 Items 1 and 2")):
        ok(P[str(cik_of(i))]["texts"]["full"] is not None, "reader %s: a business section is found" % what)
    ok(_pilot_reader_fails(), "reader: the pilot's reader fails on the R1-R3 layouts (shown on invented text)")
    ok(PK.section("Table\nItem 1. Business 3\nItem 1A. Risk Factors 9\nItem 1. Business\n" + "w " * 900 +
                  "\nItem 1A. Risk Factors\nr r", "business").count("w") == 900, "reader: a contents line never opens it")
    # 22.5
    t = [("2025-03-31", 1, 0.1, 0.1, 0.1), ("2025-06-30", 1, 0.1, 0.2, 0.1), ("2025-09-30", 1, 0.1, 0.1, 0.1),
         ("2025-12-31", 1, 0.1, 0.1, 0.1), ("2026-03-31", 1, 0.05, 0.1, 0.1)]
    ci = PK.chance_info(t, ["2025-12-31", "2026-04-06"])
    ok(ci["accel"] and ci["margin"] and ci["margin_prev_end"] == "2025-06-30", "22.5 6 days count as the same day")
    ci = PK.chance_info(t, ["2025-12-31", "2026-04-07"])
    ok(not ci["accel"] and not ci["margin"], "22.5 a report newer than the table: not asked")
    ci = PK.chance_info(t[:-1] + [("2026-03-31", 1, None, 0.1, 0.1)], ["2025-12-31"])
    ok(not ci["accel"], "22.5 no growth figure: not asked")
    t2 = [x if x[0] != "2025-06-30" else (x[0], 1, 0.1, None, 0.1) for x in t]
    ci = PK.chance_info(t2, ["2025-12-31"])
    ok(ci["accel"] and not ci["margin"], "22.5 no margin 274 days earlier: margin not asked")
    t3 = [x if x[0] != "2025-06-30" else ("2025-06-19", 1, 0.1, 0.2, 0.1) for x in t]
    ok(not PK.chance_info(t3, ["2025-12-31"])["margin"], "22.5 274 days within 10 only")
    t4 = [x if x[0] != "2025-06-30" else ("2025-06-21", 1, 0.1, 0.2, 0.1) for x in t]
    ok(PK.chance_info(t4, ["2025-12-31"])["margin"], "22.5 274 days within 10 (inside)")
    ok(P["7700001"]["info"]["accel"] == P["7700001"]["info"]["margin"] is True, "22.5 the three packs carry the same lines")
    # 22.5 through build: a 10-Q newer than the table (its facts not yet in the company-facts file) is compared too
    lag = lag_company(LAG_I)
    pl = PK.build(lag, "2026-08-31", new_sf())
    ok(pl["texts"]["full"] is not None and "10-Q, period ended 2026-06-30" in pl["texts"]["full"] and
       "Newest quarter in the accounts: ends 2026-03-31." in pl["texts"]["full"],
       "22.5 case: 10-Q of 2026-06-30 excerpted, table ends 2026-03-31")
    ok(not pl["info"]["accel"] and not pl["info"]["margin"] and "Sales chance: not asked." in pl["texts"]["full"] and
       "Margin chance: not asked." in pl["texts"]["full"],
       "22.5 a 10-Q newer than the table: the chances are not asked (the 10-Q's period end, not the 10-K's)")
    pq = PK.build(rows[1], "2026-08-31", sf)
    ok(pq["info"]["accel"] and "10-Q, period ended 2026-06-30" in pq["texts"]["full"],
       "22.5 the same 10-Q with its quarter in the table: asked")
    # 22.6
    again = PK.build(rows[1], STAND, new_sf())
    ok(again["sha"] == cok["sha"], "22.6 the same files give the same packs")
    r2 = dict(rows[1], tk="ZZ1")
    ok(PK.build(r2, STAND, sf)["sha"]["name"] != cok["sha"]["name"], "22.6 a change of ticker changes the pack")
    r3 = dict(rows[1], mc=1.0, dd=-0.9)
    ok(PK.build(r3, STAND, sf)["sha"] == cok["sha"], "22.6 market value and price never change a pack")
    old = PK.build(rows[1], "2027-05-31", sf)
    ok(old["info"]["tenk"][0] == "2027-02-20", "22.3 the newest 10-K in the 460 days")
    gone = PK.build(rows[1], "2028-06-30", sf)
    ok(gone["texts"]["full"] is None and gone["info"]["reason"] == "no 10-K in the 460 days",
       "22.6 passing time alone can end a pack (460 days)")
    ok(PK.reports([("10-K", "2025-04-05", "a", "d", "2024-12-31")], "2026-07-09")[0] is not None and
       PK.reports([("10-K", "2025-04-05", "a", "d", "2024-12-31")], "2026-07-10")[0] is None,
       "22.3 460 days before the scan day, inclusive")
    ok(PK.reports([("10-K", "2026-03-01", "a", "d", "2025-12-31")], "2026-03-01")[0] is None and
       PK.reports([("10-K", "2026-03-01", "a", "d", "2025-12-31")], "2026-03-02")[0] is not None,
       "22.2 a 10-K filed on the scan day is not used (strict)")
    D = {("2026-01-01", "2026-06-30"): 200.0, ("2026-01-01", "2026-03-31"): 90.0}
    ok(SF.qval(D, date(2026, 6, 30)) == 110.0 and SF.qval(D, date(2026, 3, 31)) == 90.0,
       "22.3 a six-month figure is not a quarter: cumulative minus the one a quarter earlier")
    # section 2 desk
    panel = {"companies": {"1": {"mc": 5e9, "px": 10, "adv": 3e6, "sic": "3674", "tk": "A"},
                           "2": {"mc": 5e9, "px": 4.99, "adv": 3e6, "sic": "3674"},
                           "3": {"mc": 6e9, "px": 10, "adv": 1.9e6, "sic": "3674"},
                           "4": {"mc": None, "px": 10, "adv": 3e6, "sic": "3674"},
                           "5": {"mc": 7e9, "px": 10, "adv": 3e6, "sic": "7372"},
                           "6": {"mc": 5e9, "px": 5, "adv": 2e6, "sic": "3559"},
                           "7": {"mc": 8e9, "px": 6, "adv": 2e6, "sic": "5065"}}}
    d = PK.desk(STAND, panel)
    ok([r["cik"] for r in d] == ["7", "1", "6"], "2 desk rule and the order of 17.1 (equal values: lower number)")
    ok(PK.halves([{"cik": str(k)} for k in range(5)]) == (["0", "1", "2"], ["3", "4"]),
       "22.15 halves: the larger half takes the odd company")
    # secfacts: the cache honours min_fetched
    from qs.sec import SECClient
    cdir = os.path.join(TMP, "cache_min")
    s1 = SF.SecFacts(cdir, min_fetched="2000-01-01", client=SECClient("t t@example.com", fixtures_dir=FX))
    s1.facts(7700001)
    p = os.path.join(cdir, "facts", "7700001.json.gz")
    w = json.load(gzip.open(p, "rt"))
    w["fetched"], w["body"]["facts"] = "2001-01-01", {}
    with gzip.open(p, "wt") as f:
        json.dump(w, f)
    s2 = SF.SecFacts(cdir, min_fetched="2000-01-01", client=SECClient("t t@example.com", fixtures_dir=FX))
    ok(s2.facts(7700001)["facts"] == {}, "22.6 a cached file fetched on or after the day asked is read")
    s3 = SF.SecFacts(cdir, min_fetched="2002-01-01", client=SECClient("t t@example.com", fixtures_dir=FX))
    ok(s3.facts(7700001)["facts"] != {}, "22.6 a cached file fetched before the day asked is fetched again")
    ok(s3.facts(7700001).get("subset_version") is not None, "secfacts stores the shape of facts_subset")
    ok(s3.name_on(7700000, "2026-08-31") == "Old Name 0 Corp" and s3.name_on(7700000, "2026-09-01") == "Invented Devices 0 Inc",
       "22.3 the earlier name holds up to the day of the change")


def _pilot_reader_fails():
    """the pilot's patterns (copied here as they were) on the three layouts"""
    SEP = r"\s*[\.\:\-\u2013\u2014]?\s*"
    a = r"(?mi)^\s*item\s*1" + SEP + r"business\b"
    b = r"(?mi)^\s*item\s*1a" + SEP + r"risk"
    lays = ["Item 1. Business\n" + "w " * 900 + "\nItem 2. Properties\nx",
            "PART I Item 1. Business\n" + "w " * 900 + "\nItem 1A. Risk Factors\nx",
            "Items 1 and 2. Business and Properties\n" + "w " * 900 + "\nItem 1A. Risk Factors\nx"]
    fails = 0
    for t in lays:
        st = [m.end() for m in re.finditer(a, t)]
        found = any(re.search(b, t[s:]) for s in st)
        fails += not found
        ok(len(PK.section(t, "business").split()) >= 900, "reader: the new reader finds the layout")
    return fails == 3


# ----------------------------------------------------------------------------------------- G_AI: 22.8, 22.9
def g_ai():
    sd = stub_env("envdump")
    r = A.call("brief\n## Company file\n# X (Y)\n\nNewest quarter in the accounts: none.\nSales chance: not asked.\n"
               "Margin chance: not asked.\n", J.OPUS, "SYSTEM", False, False)
    env = json.load(open(os.path.join(sd, "env.json")))
    ok(set(env["env"]) <= {"PATH", "HOME", "CLAUDE_CODE_OAUTH_TOKEN", "DESK_STUB_MODE", "DESK_STUB_DIR", "PWD", "SHLVL",
                           "_", "LC_CTYPE"}, "22.8 the environment holds only PATH, HOME and the token")
    ok(env["cwd_list"] == [], "22.8 a new empty folder")
    ok(env["home"] != os.environ.get("HOME"), "22.8 a new home")
    av = env["argv"]
    ok(av[av.index("--tools") + 1] == "" and "--strict-mcp-config" in av, "22.8 an empty tool list, no servers")
    ok(av[av.index("--model") + 1] == J.OPUS and av[av.index("--effort") + 1] == "medium",
       "22.7 the seat's model, effort medium")
    ok(av[av.index("--system-prompt") + 1] == "SYSTEM", "22.7 the system text")
    ok(r["valid"] and r["tool_version"] == "2.1.353", "22.8 the tool's version is kept")
    pk = "brief\n## Company file\n# X (Y)\n\nNewest quarter in the accounts: ends 2026-03-31.\nSales chance: asked.\n" \
         "Margin chance: asked. The same quarter a year earlier ended 2025-06-30.\n"
    for mode, valid, why in (("ok", True, ""), ("fence", True, ""), ("extrakey", True, ""),
                             ("badjson", False, "reply is not exactly one JSON object"), ("error", False, "error"),
                             ("tooluse", False, "tool use"), ("twoturns", False, "not exactly one assistant turn"),
                             ("badscore", False, "a score is not a whole number from 1 to 5"),
                             ("outrange", False, "a chance asked is not a number from 0.02 to 0.98"),
                             ("missingkey", False, "keys missing")):
        set_mode(sd, mode)
        r = A.call(pk, J.SONNET, "S", True, True)
        ok(r["valid"] == valid and r["reason"] == why, "22.9 %s -> %s" % (mode, "valid" if valid else why))
    for mode, exc in (("tools", A.ToolsPresent), ("mcp", A.ToolsPresent), ("othermodel", A.ModelChanged)):
        set_mode(sd, mode)
        try:
            A.call(pk, J.SONNET, "S", True, True)
            ok(False, "22.9 %s stops the round" % mode)
        except exc:
            ok(True, "22.9 %s stops the round" % mode)
    ok(A.read_reply({"scores": {"dominance": 1, "pricing": 5, "management": 2, "cycle": 3}, "quotes": {}, "p_accel": "x",
                     "p_margin": None, "p_beat": 0.5, "why": "", "outside": "none"}, False, False)[0],
       "22.9 a chance not asked is not read")
    ok(not A.read_reply({"scores": {"dominance": 1, "pricing": 5, "management": 2, "cycle": 3}, "quotes": {},
                         "p_accel": None, "p_margin": None, "p_beat": 0.5, "why": "", "outside": "none"}, True, False)[0],
       "22.9 a chance asked must be a number")
    base = {"scores": {"dominance": 1, "pricing": 5, "management": 2, "cycle": 3}, "quotes": {}, "p_accel": None,
            "p_margin": None, "p_beat": 0.02, "why": "", "outside": "none"}
    ok(A.read_reply(base, False, False)[0], "22.9 0.02 is inside")
    ok(not A.read_reply(dict(base, p_beat=0.019), False, False)[0], "22.9 below 0.02 is outside")
    ok(A.read_reply(dict(base, p_beat=0.98), False, False)[0] and not A.read_reply(dict(base, p_beat=0.981), False, False)[0],
       "22.9 0.98 inside, above outside")
    ok(not A.read_reply(dict(base, scores=dict(base["scores"], cycle=0)), False, False)[0] and
       not A.read_reply(dict(base, scores=dict(base["scores"], cycle=6)), False, False)[0] and
       not A.read_reply(dict(base, scores=dict(base["scores"], cycle=True)), False, False)[0],
       "22.9 scores 1 to 5 only")
    ok(A.read_reply(dict(base, outside="saw later news"), False, False)[0], "22.9 'outside' not none is used")
    ok(A.parse_reply("```json\n{\"a\": 1}\n```") == {"a": 1} and A.parse_reply("x {\"a\": 1}") is None and
       A.parse_reply("{\"a\": 1}\n{\"b\": 2}") is None and A.parse_reply("```\n{\"a\": 1}\n```\nmore") is None,
       "22.9 exactly one object, one fence allowed and nothing else")


# ----------------------------------------------------------------------------------------- G_QUOTES: 22.10
def g_quotes():
    text = "# A (B)\n\nIndustry group: x.\n\nlines\n\n## Figures as filed\n\n### Annual\n- sales grew fast in the year end\n\n" \
           "## Report excerpts\n\n### Business\nWe make the  best\nchips in the world for the company's \"clients\" - always.\n"
    ok(PK.quote_found("We make the best chips", text), "22.10 white space runs count as one space")
    ok(PK.quote_found("for the company\u2019s \u201cclients\u201d \u2014 always.", text), "22.10 the table of 22.3 is applied")
    ok(not PK.quote_found("make the best", text), "22.10 fewer than 4 words: void")
    ok(not PK.quote_found(" ".join(["w"] * 31), text + " ".join(["w"] * 40)), "22.10 more than 30 words: void")
    ok(PK.quote_found(" ".join(["w"] * 30), text + " ".join(["w"] * 40)), "22.10 30 words count")
    ok(not PK.quote_found("sales grew fast in the year", text), "22.10 only under 'Report excerpts'")
    ok(not PK.quote_found("we make the best chips", text), "22.10 nothing else is changed (case)")
    ok(not PK.quote_found(None, text) and not PK.quote_found("", text), "22.10 a missing quote is void")
    # check S7: word for word = on word edges, inside one excerpt's body
    two = text + "### Competition (excerpt), 10-K, period ended 2025-12-31\nRivals sell older parts at lower prices.\n"
    ok(not PK.quote_found("ake the best chips", two) and not PK.quote_found("We make the best chi", two),
       "22.10 a quote that starts or ends inside a word is not found")
    ok(not PK.quote_found("always. Rivals sell older", two) and PK.quote_found("Rivals sell older parts", two),
       "22.10 a quote across two excerpts is not found; inside the second it is")
    ok(not PK.quote_found("Competition (excerpt), 10-K, period ended 2025-12-31", two),
       "22.10 an excerpt's heading is not report text")
    ok(PK.quote_found("\"clients\" - always.", text + "\n") is False and
       PK.quote_found("company's \"clients\" - always.", text), "22.10 a quote may end on a stop (4 words)")
    rep = {"quotes": {"dominance": "We make the best chips", "pricing": "nope nope nope nope",
                      "management": "chips in the world for", "cycle": "x"}}
    ok(J.void_scores(rep, text) == ["pricing", "cycle"], "22.10 each score stands or falls alone")


# ----------------------------------------------------------------------------------------- helpers for records
def rec(seat, cik, psha, scan, ended, valid=True, scores=(3, 3, 3, 3), brief=None, k=1, purpose="round", donor=None,
        void=None, p=0.5):
    ident = J.seat_identity(seat)
    r = {"v": J.VERSION, "purpose": purpose, "scan": scan, "seat": seat, "cik": cik, "pack_sha": psha, "try": k,
         "model_seat": ident["model"], "brief_sha": brief or ident["brief_sha"], "system_sha": ident["system_sha"],
         "valid": valid, "reason": "" if valid else "error",
         "reply": {"scores": dict(zip(A.SCORES, scores)), "quotes": {}, "p_accel": p, "p_margin": p, "p_beat": p,
                   "why": "", "outside": "none"} if valid else None,
         "model": ident["model"], "tool_version": "2.1.353", "tokens_in": 10, "tokens_out": 5, "seconds": 1.0,
         "ended": ended}
    if donor:
        r["donor"] = donor
    if void is not None:
        r["void"] = void
    return r


def T(s):
    return J.iso(datetime.fromisoformat(s).replace(tzinfo=timezone.utc))


# ----------------------------------------------------------------------------------------- G_CARRY: 22.13, 22.11
def g_carry():
    t = "2027-06-30"
    recs = [rec("judge", "1", "A", "2027-01-31", T("2027-02-02T00:00:00")),
            rec("judge", "2", "A", "2026-12-31", T("2027-01-02T00:00:00")),
            rec("judge", "3", "OLD", "2027-03-31", T("2027-04-02T00:00:00")),
            rec("judge", "4", "OLD", "2027-02-28", T("2027-03-02T00:00:00")),
            rec("judge", "5", "A", "2027-06-30", T("2027-07-20T00:00:00")),
            rec("judge", "6", "A", "2027-06-30", T("2027-07-02T00:00:00")),
            rec("judge", "7", "A", "2027-05-31", T("2027-06-02T00:00:00"), brief="other"),
            rec("judge", "8", "A", "2027-04-30", T("2027-05-02T00:00:00"), valid=False),
            rec("judge", "9", "A", "2027-02-28", T("2027-03-01T00:00:00"), scores=(1, 1, 1, 1)),
            rec("judge", "9", "A", "2027-05-31", T("2027-06-01T00:00:00"), scores=(5, 5, 5, 5)),
            rec("judge", "10", "OLD", "2027-06-30", T("2027-07-01T00:00:00")),
            rec("second", "11", "A", "2027-05-31", T("2027-06-01T00:00:00"))]
    cl = {s: None for s in J.carry_window(t)}
    cl[t] = J.parse_t(T("2027-07-05T00:00:00"))
    f = lambda c, sh="A", seat="judge": J.in_use(recs, seat, c, sh, t, cl)          # noqa: E731
    ok(f("1")[1] == 1, "22.13 line 1: same pack, made five scans before")
    ok(f("2")[0] is None, "22.13 line 1: not six scans before")
    ok(f("3")[1] == 2, "22.13 line 2: an earlier pack, three scans before")
    ok(f("4")[0] is None, "22.13 line 2: not four scans before")
    ok(f("5")[0] is None, "22.11 an output whose run ended after the close is not used for that scan")
    cl2 = dict(cl)
    t2 = "2027-07-31"
    ok(J.in_use(recs, "judge", "5", "A", t2, {s: None for s in J.carry_window(t2)})[1] == 1,
       "22.11 it can be in use from the next scan on")
    ok(f("6")[1] == 1, "22.11 an output ended before the close is used")
    ok(f("7")[0] is None, "22.13 another brief is another seat")
    ok(f("8")[0] is None, "22.13 only valid outputs")
    ok(f("9")[0]["reply"]["scores"]["cycle"] == 5, "22.13 the newest output")
    ok(f("10", "A")[0] is None, "22.13 line 2 needs a scan before t")
    ok(f("11", seat="judge")[0] is None and f("11", seat="second")[1] == 1, "22.13 per seat")
    ok(J.month_end(J.midx("2027-02-26") + 1) == "2027-03-31" and J.is_month_end("2028-02-29") and
       not J.is_month_end("2027-06-15"), "24.1 month-end scan days of the panel")
    ok(J.is_month_end("2027-01-29") and not J.is_month_end("2027-01-31") and J.is_month_end("2026-10-30") and
       not J.is_month_end("2026-10-31") and J.month_end(J.midx("2027-05-03")) == "2027-05-28" and
       J.month_end(J.midx("2027-04-01")) == "2027-04-30",
       "24.1 a month-end scan day is the panel's last trading day of the month (weekend, Memorial Day)")
    ok(J.carry_window("2027-02-26") == ["2027-02-26", "2027-01-29", "2026-12-31", "2026-11-30", "2026-10-30",
                                        "2026-09-30"], "22.13 the carrying window by the panel's month-end scan days")
    ok(J.month_end(J.midx("2031-06-30")) is None, "a month the grid does not hold has no scan day")
    ok(J.deadline("2027-06-30") == datetime(2027, 7, 11, tzinfo=timezone.utc), "22.11 the end of the tenth day (UTC)")
    del cl2


CLOCK = {}                                   # the clock a round is started with in the tests (set with the grid)


def fake_pack(cik):
    head = "# Fake Devices %s (FK%s)\n\nIndustry group: Invented" % (cik, cik)
    ln = "Newest quarter in the accounts: ends 2027-03-31.\nSales chance: not asked.\nMargin chance: not asked."
    fig = "## Figures as filed\n\n### Annual\n- FY2026: sales 1"
    ex = "## Report excerpts\n\n### Business (opening), 10-K, period ended 2026-12-31\n" + " ".join(words(cik, 80))
    parts = {"header": head, "lines": ln, "figures": fig, "excerpts": ex}
    texts = {"name": head + "\n\n" + ln + "\n", "figures": head + "\n\n" + ln + "\n\n" + fig + "\n",
             "full": head + "\n\n" + ln + "\n\n" + fig + "\n\n" + ex + "\n"}
    return {"cik": cik, "parts": parts, "texts": texts, "sha": {k: PK.sha(v) for k, v in texts.items()},
            "info": {"accel": False, "margin": False}}


def prefill_round(st, scan, n, outputs=True):
    """A store in which the round of `scan` has packs for n invented companies with a full pack and (outputs=True) a
    valid output of the judge, both shadows and the second judge (by 22.12) for each: only the decoys are left."""
    ciks = [str(8800000 + k) for k in range(n)]
    packs = {c: fake_pack(c) for c in ciks}
    st.write("%s/round/%s/packs.bin" % (J.DESK, scan), {"scan": scan, "purpose": "round", "builder": PK.VERSION,
                                                        "builder_sha": PK.code_sha(), "built": T(scan + "T23:00:00"),
                                                        "rows": [{"cik": c} for c in ciks], "packs": packs})
    if not outputs:
        return packs
    ended = T(scan + "T23:30:00")
    for c in ciks:
        for seat, kind in (("judge", "full"), ("name", "name"), ("figures", "figures"), ("second", "full")):
            if seat == "second" and not PK.second_pick(scan, c):
                continue
            sh = packs[c]["sha"][kind]
            st.write("%s/round/%s/out/%s.bin" % (J.DESK, scan, J.out_id("round", scan, seat, c, sh, 1)),
                     rec(seat, c, sh, scan, ended))
    return packs


# ----------------------------------------------------------------------------------------- G_ROUND: 22.11-22.13, 22.19, 22.22, 22.23
def g_round():
    sd = stub_env("ok")
    st = new_store("round")
    sf = new_sf()
    rows = rows_at(RSCAN)
    J.PARALLEL = 1
    res = J.run_round(st, RSCAN, sf, rows=rows, require_frozen=False, log=lambda *a: None, **CLOCK)
    J.PARALLEL = 3
    pk = st.read("%s/round/%s/packs.bin" % (J.DESK, RSCAN))["packs"]
    full = [c for c, p in pk.items() if p["sha"]["full"]]
    cl = calls(sd)
    seq = []
    for m, b, head, _k in cl:
        s = "judge" if (m == J.OPUS and b == "judge") else "name" if b == "name" else "sonnetjudge"
        seq.append(s)
    nj = len(full)
    afresh = set(full)
    sec = [c for c in full if PK.second_pick(RSCAN, c)]
    kdec = max(math.ceil(0.05 * nj), 4)
    ok(len(cl) == nj + N_CO + nj + len(sec) + kdec, "22.11 calls: judge, name, figures, second, decoys (%d)" % len(cl))
    ok(seq[:nj] == ["judge"] * nj and seq[nj:nj + N_CO] == ["name"] * N_CO, "22.11 order of seats")
    ok(seq[-kdec:] == ["judge"] * kdec, "22.11 decoys last (the judge's model)")
    heads = [h for _m, _b, h, _k in cl[:nj]]
    want = sorted(full, key=lambda c: hashlib.sha256(("order|%s|%s" % (RSCAN, c)).encode()).hexdigest())
    tk_of = {r["cik"]: r["tk"] for r in rows}
    ok([h.split("(")[-1].rstrip(")") for h in heads] == [tk_of[c] for c in want],
       "22.11 inside a seat the order of sha256('order|' + scan + '|' + SEC number)")
    recs = st.outputs(J.DESK, "round", RSCAN)
    got_sec = sorted(r["cik"] for r in recs if r["seat"] == "second")
    ok(got_sec == sorted(sec) and all(int(hashlib.sha256(("second|%s|%s" % (RSCAN, c)).encode()).hexdigest(), 16) % 5 == 0
                                      for c in got_sec), "22.12 the second judge: sha256 divisible by 5")
    dec = [r for r in recs if r["seat"] == "decoy"]
    el = sorted(full, key=lambda c: hashlib.sha256(("decoy|%s|%s" % (RSCAN, c)).encode()).hexdigest())
    ok(sorted((r["cik"], r["donor"]) for r in dec) == sorted(zip(el[:kdec], el[kdec:2 * kdec])),
       "22.19 decoy pairs: first k true companies, next k donors, in order")
    d0 = dec[0]
    tx = PK.decoy_text(pk[d0["cik"]], pk[d0["donor"]])
    ok(d0["pack_sha"] == PK.sha(tx) and tx.startswith(pk[d0["cik"]]["parts"]["header"]) and
       tx.endswith(pk[d0["donor"]]["parts"]["excerpts"] + "\n") and pk[d0["donor"]]["parts"]["figures"] in tx,
       "22.19 a decoy = the donor's full pack under the true company's header")
    ok(all("void" in r for r in recs if r["seat"] in ("judge", "second", "decoy") and r["valid"]) and
       all("void" not in r for r in recs if r["seat"] in ("name", "figures")), "22.10 quotes read for full-pack runs only")
    ok(all(r["void"] == [] for r in recs if r["seat"] == "judge"), "22.10 the stub's quotes are found")
    fig = [r for r in recs if r["seat"] == "figures"]
    ok(sorted(r["cik"] for r in fig) == sorted(full) and all(r["pack_sha"] == pk[r["cik"]]["sha"]["figures"] for r in fig),
       "22.11 figures-only shadow on every figures pack")
    nm = [r for r in recs if r["seat"] == "name"]
    ok(len(nm) == N_CO and all(r["model_seat"] == J.SONNET for r in nm), "22.7 name-only shadow: Sonnet, every company")
    ok(all(r["model_seat"] == J.OPUS for r in recs if r["seat"] in ("judge", "decoy")) and
       all(r["model_seat"] == J.SONNET for r in recs if r["seat"] in ("second", "figures")), "22.7 the seats' models")
    h = J.text_hashes()
    ok(all(r["brief_sha"] == h["name_v1.md"] for r in nm) and all(r["brief_sha"] == h["judge_v1.md"] for r in fig) and
       all(r["system_sha"] == h["system_v1.txt"] for r in recs), "22.7 the briefs and the system text by seat")
    ok(all(k in recs[0] for k in ("pack_sha", "brief_sha", "system_sha", "model", "tool_version", "ended")),
       "22.23 each output kept with the hashes of its pack, brief and system text, model, tool version, end time")
    # a resumed round calls nothing more (a finished (seat, pack) is never called twice)
    n0 = len(calls(sd))
    J.run_round(st, RSCAN, sf, rows=rows, require_frozen=False, log=lambda *a: None, **CLOCK)
    ok(len(calls(sd)) == n0, "22.22 a round that goes on calls no finished (seat, pack) again")
    # sealing
    names = []
    for dp, _dn, fn in os.walk(st.root):
        for f in fn:
            names.append(os.path.join(dp, f))
            ok(b"Invented" not in open(os.path.join(dp, f), "rb").read(), "22.23 no output written in clear")
            break
    ok(all(not NAMES_RE.search(os.path.relpath(p, st.root)) for p in names), "22.23 file names hold no company")
    try:
        J.Store(st.root, "wrong", salt=SALT).read("%s/round/%s/packs.bin" % (J.DESK, RSCAN))
        ok(False, "22.23 the wrong password opens nothing")
    except Exception:  # noqa: BLE001
        ok(True, "22.23 the wrong password opens nothing")
    try:
        st.write("x/once.bin", {})
        st.write("x/once.bin", {})
        ok(False, "22.23 the store is append-only")
    except FileExistsError:
        ok(True, "22.23 the store is append-only")
    try:
        J.Store(st.root, "", salt=SALT)
        ok(False, "22.23 no password: nothing is written")
    except SystemExit:
        ok(True, "22.23 no password: nothing is written")
    sl = "\n".join(J.status_lines(J.round_status(st, J.DESK, RSCAN)))
    ok(clean(sl) and "judge" in sl, "status: counts only (no company)")
    # 22.9 repeats: at most twice, within the round
    st2 = new_store("round_rep")
    set_mode(sd, "badjson")
    sm = {c: pk[c] for c in list(pk)[:3]}
    tasks = [("name", c, sm[c]["sha"]["name"], sm[c]["texts"]["name"], False, False, {}) for c in sm]
    J.run_tasks(st2, J.DESK, "round", RSCAN, tasks, J.Guard(path=""), RSCAN)
    rr = st2.outputs(J.DESK, "round", RSCAN)
    ok(len(rr) == 9 and sorted({r["try"] for r in rr}) == [1, 2, 3], "22.9 an invalid run is made again at most twice")
    J.run_tasks(st2, J.DESK, "round", RSCAN, tasks, J.Guard(path=""), RSCAN)
    ok(len(st2.outputs(J.DESK, "round", RSCAN)) == 9, "22.9 not again in the same round")
    set_mode(sd, "invalid_once")
    st3 = new_store("round_once")
    J.run_tasks(st3, J.DESK, "round", RSCAN, tasks, J.Guard(path=""), RSCAN)
    rr = st3.outputs(J.DESK, "round", RSCAN)
    ok(len(rr) == 6 and sum(r["valid"] for r in rr) == 3, "22.9 a repeat after an invalid run, then stop")
    # stop
    set_mode(sd, "tools")
    st4 = new_store("round_stop")
    try:
        J.run_tasks(st4, J.DESK, "round", RSCAN, tasks, J.Guard(path=""), RSCAN)
        ok(False, "22.9 a tool in the start record stops the round")
    except J.Stop:
        ok(True, "22.9 a tool in the start record stops the round")
    # 22.22 cost guard and parallel calls
    set_mode(sd, "slow")
    st5 = new_store("round_guard")
    many = [("name", c, pk[c]["sha"]["name"], pk[c]["texts"]["name"], False, False, {}) for c in list(pk)[:9]]
    g = J.Guard(cap=7, path="")
    J.run_tasks(st5, J.DESK, "round", RSCAN, many, g, RSCAN)
    ok(len(st5.outputs(J.DESK, "round", RSCAN)) == 7 and "cost guard" in (g.why or ""), "22.22 the cap of calls")
    tl = [tuple(map(float, ln.split())) for ln in open(os.path.join(sd, "times.log"))][-7:]
    mx = max(sum(1 for a, b in tl if a <= t0 < b) for t0, _e in tl)
    ok(mx <= 3 and mx >= 2, "22.22 at most 3 calls at a time (%d)" % mx)
    ok(J.CAP_RUN == 400 and J.PARALLEL == 3, "22.22 constants 400 and 3")
    cpath = os.path.join(TMP, "counter")
    open(cpath, "w").write("399")
    g2 = J.Guard(path=cpath)
    ok(g2.take() and not g2.take(), "22.22 the count is shared through the counter file")
    # closed round: no calls
    set_mode(sd, "ok")
    st6 = new_store("round_closed")
    J.close_round(st6, RSCAN, at=datetime(2027, 7, 1, tzinfo=timezone.utc))
    n1 = len(calls(sd))
    J.run_round(st6, RSCAN, sf, rows=rows, require_frozen=False, log=lambda *a: None, **CLOCK)
    ok(len(calls(sd)) == n1, "22.11 after the close the round makes no more calls")
    J.run_round(st6, "2027-05-28", sf, rows=rows, require_frozen=False, log=lambda *a: None,
                now=lambda: datetime(2027, 6, 9, tzinfo=timezone.utc))
    ok(len(calls(sd)) == n1, "22.11 at the end of the tenth day the round is closed")
    try:
        J.run_round(st6, "2027-06-15", sf, rows=rows, require_frozen=False, **CLOCK)
        ok(False, "22.11 rounds for month-end scan days only")
    except SystemExit:
        ok(True, "22.11 rounds for month-end scan days only")
    try:
        J.run_round(new_store("unfrozen"), RSCAN, sf, rows=rows, **CLOCK)
        ok(False, "22.21 no live round before the texts are frozen")
    except SystemExit:
        ok(True, "22.21 no live round before the texts are frozen")
    # 22.19 "rounded up": rounds with 87 and 146 full packs judged afresh (nearest would give 4 and 7)
    for n_af, want in ((87, 5), (146, 8)):
        stn = new_store("round_dec%d" % n_af)
        prefill_round(stn, RSCAN, n_af)
        set_mode(sd, "ok")
        J.run_round(stn, RSCAN, sf, rows=[], require_frozen=False, log=lambda *a: None, **CLOCK)
        rr = stn.outputs(J.DESK, "round", RSCAN)
        nd = len({r["cik"] for r in rr if r["seat"] == "decoy"})
        ok(len({r["cik"] for r in rr if r["seat"] == "judge"}) == n_af and nd == want,
           "22.19 decoys = 5%% of %d judged afresh, rounded up = %d (made %d)" % (n_af, want, nd))
    # 24.1 / 22.13 (check M3): rounds are named by the panel's day; from the second scan on carrying finds them
    try:
        J.run_round(new_store("calday"), "2027-01-31", sf, rows=[], require_frozen=False, log=lambda *a: None,
                    now=lambda: datetime(2027, 2, 2, tzinfo=timezone.utc))
        ok(False, "24.1 no round for 2027-01-31 (a Sunday; the panel's day is 2027-01-29)")
    except SystemExit:
        ok(True, "24.1 no round for 2027-01-31 (a Sunday; the panel's day is 2027-01-29)")
    stw = new_store("weekend")
    prefill_round(stw, "2027-01-29", 30)
    prefill_round(stw, "2027-02-26", 30, outputs=False)
    view = J.outputs_in_use(J.DESK, "2027-02-26", store=stw, now=datetime(2027, 3, 1, tzinfo=timezone.utc), close=False)
    js = view["seats"]["judge"]
    ok(len(js) == 30 and all(v["line"] == 1 and v["scan"] == "2027-01-29" for v in js.values()),
       "22.13 the outputs of the round of 2027-01-29 are in use at 2027-02-26 (line 1)")
    J.run_round(stw, "2027-02-26", sf, rows=[], require_frozen=False, log=lambda *a: None,
                now=lambda: datetime(2027, 2, 27, tzinfo=timezone.utc))
    r26 = stw.outputs(J.DESK, "round", "2027-02-26")
    ok(not [r for r in r26 if r["seat"] in ("judge", "name", "figures")],
       "22.13 the round of 2027-02-26 calls no seat whose output is carried from 2027-01-29")
    # check M4: packs are never sealed for an empty desk, before the panel file is there, or before the scan day is over
    def files_of(stx):
        return [f for _dp, _dn, fn in os.walk(stx.root) for f in fn] if os.path.isdir(stx.root) else []
    after = lambda: datetime(2027, 1, 30, 1, tzinfo=timezone.utc)                                   # noqa: E731
    ste = new_store("m4_empty")
    try:
        J.run_round(ste, "2027-01-29", sf, rows=[], require_frozen=False, log=lambda *a: None, now=after)
        ok(False, "M4 an empty desk: refused")
    except SystemExit:
        ok(files_of(ste) == [], "M4 an empty desk: refused, nothing written")
    stp = new_store("m4_panel")
    try:
        J.run_round(stp, "2027-01-29", sf, require_frozen=False, log=lambda *a: None, now=after)
        ok(False, "M4 no panel file of the scan: refused")
    except SystemExit:
        ok(files_of(stp) == [], "M4 no panel file of the scan: refused, nothing written")
    comp = {r["cik"]: {"tk": r["tk"], "nm": r["nm"], "sic": r["sic"], "mc": r["mc"], "px": 20.0, "adv": 5e6,
                       "dd": r["dd"]} for r in rows}
    write(J.panel_file("2027-01-29"), b"")
    with gzip.open(J.panel_file("2027-01-29"), "wt") as f:
        json.dump({"companies": comp}, f)
    J.run_round(stp, "2027-01-29", sf, require_frozen=False, log=lambda *a: None, now=after, guard=J.Guard(cap=0, path=""))
    pkp = stp.read("%s/round/%s/packs.bin" % (J.DESK, "2027-01-29"))
    ok(len(pkp["packs"]) == N_CO and sorted(pkp["packs"]) == sorted(r["cik"] for r in rows),
       "M4 started too early, then again when the panel file is there: the packs are built then")
    stf = new_store("m4_future")
    for t, allowed in ((datetime(2027, 7, 1, 0, 0, tzinfo=timezone.utc), True),       # packs are built here
                       (datetime(2027, 6, 1, tzinfo=timezone.utc), False),            # refused even with packs
                       (datetime(2027, 6, 30, 23, 59, tzinfo=timezone.utc), False)):
        try:
            J.run_round(stf, RSCAN, sf, rows=rows, require_frozen=False, log=lambda *a: None, now=lambda: t,
                        guard=J.Guard(cap=0, path=""))
            ok(allowed, "M4 a round for a scan day that is not over is refused (%s)" % t)
        except SystemExit:
            ok(not allowed, "M4 a round from 00:00 UTC of the day after the scan day (%s)" % t)
    ok(files_of(new_store("m4_none")) == [], "M4 (setup) a new store is empty")
    stq = new_store("m4_packs")
    try:
        J.round_packs(stq, J.DESK, "round", RSCAN, rows, sf, now=datetime(2027, 6, 30, 12, tzinfo=timezone.utc))
        ok(False, "M4 packs before the scan day is over: refused")
    except SystemExit:
        ok(files_of(stq) == [], "M4 packs before the scan day is over: refused, nothing written")
    for fn in (J.run_t008_calls, J.run_rehearsal):
        stz = new_store("m4_" + fn.__name__)
        try:
            kw = {"require_frozen": False} if fn is J.run_t008_calls else {}
            fn(stz, sf, rows=[], log=lambda *a: None, **kw)
            ok(False, "M4 %s with an empty desk: refused" % fn.__name__)
        except SystemExit:
            ok(files_of(stz) == [], "M4 %s with an empty desk: refused, nothing written" % fn.__name__)
    # 22.19: count of decoys, fewer when fewer than twice that many are eligible
    ok(len(J.decoy_pairs(RSCAN, {}, [str(x) for x in range(100)], 6)) == 6, "22.19 k decoys")
    ok(len(J.decoy_pairs(RSCAN, {}, [str(x) for x in range(9)], 6)) == 4, "22.19 fewer only when fewer than 2k eligible")
    return st, pk


# ----------------------------------------------------------------------------------------- G_INUSE: outputs_in_use, 22.16
def g_inuse():
    sd = stub_env("ok")
    st = new_store("inuse")
    sf = new_sf()
    rows = rows_at(RSCAN)
    J.run_round(st, RSCAN, sf, rows=rows, require_frozen=False, log=lambda *a: None, **CLOCK)
    pk = st.read("%s/round/%s/packs.bin" % (J.DESK, RSCAN))["packs"]
    u = J.outputs_in_use(J.DESK, RSCAN, store=st, close=False)
    ok(u["closed"] is None and set(u["seats"]) == {"judge", "second_judge", "shadow_figures", "shadow_name"}, "in use: shape, open round")
    nfull = sum(1 for p in pk.values() if p["sha"]["full"])
    ok(len(u["seats"]["judge"]) == nfull and len(u["seats"]["shadow_name"]) == N_CO, "in use: judge on full packs, name on all")
    noful = [c for c, p in pk.items() if not p["sha"]["full"]]
    ok(all(u["seats"]["shadow_name"][c]["scores"]["dominance"] is None and u["seats"]["shadow_name"][c]["p_accel"] is None
           and u["seats"]["shadow_name"][c]["p_beat"] is not None for c in noful),
       "22.16 the name-only shadow's scores count only with a full pack; its p_beat for every company")
    fullc = [c for c in pk if pk[c]["sha"]["full"]][0]
    ok(u["seats"]["shadow_name"][fullc]["scores"]["dominance"] is not None, "22.16 with a full pack the scores count")
    ok(u["hashes"]["pack_builder"] == PK.code_sha() and u["hashes"]["tool_versions"] == ["2.1.353"] and
       u["hashes"]["outside_not_none"] == 0 and u["hashes"]["texts"] == J.text_hashes(), "22.23 the manifest's lines")
    now = datetime.now(timezone.utc)
    u2 = J.outputs_in_use(J.DESK, RSCAN, store=st, now=now)
    ok(u2["closed"] == J.iso(now), "22.11 the run that makes part 1 closes the round")
    set_mode(sd, "ok")
    later = datetime.now(timezone.utc) + timedelta(seconds=1)
    u3 = J.outputs_in_use(J.DESK, RSCAN, store=st, now=later)
    ok(u3["closed"] == u2["closed"] and u3["seats"] == u2["seats"], "22.11 a later try reads the same outputs")
    # an output made after the close is not used for that scan
    c0 = list(u2["seats"]["judge"])[0]
    p0 = pk[c0]["sha"]["full"]
    st.write("%s/round/%s/out/late.bin" % (J.DESK, RSCAN),
             rec("judge", c0, p0, RSCAN, J.iso(later + timedelta(days=1)), scores=(5, 5, 5, 5)))
    u4 = J.outputs_in_use(J.DESK, RSCAN, store=st, now=later)
    ok(u4["seats"]["judge"][c0]["ended"] == u2["seats"]["judge"][c0]["ended"], "22.11 a late output is not used")
    # void scores show as None, scores as replied kept
    st2 = new_store("inuse_void")
    st2.write("%s/round/%s/packs.bin" % (J.DESK, RSCAN), {"packs": {c0: pk[c0]}, "builder_sha": "x"})
    st2.write("%s/round/%s/out/a.bin" % (J.DESK, RSCAN),
              rec("judge", c0, p0, RSCAN, J.iso(now), scores=(1, 2, 3, 4), void=["pricing"]))
    u5 = J.outputs_in_use(J.DESK, RSCAN, store=st2, close=False)
    o = u5["seats"]["judge"][c0]
    ok(o["void"] == ["pricing"] and o["scores"]["pricing"] == 2 and o["scores"]["cycle"] == 4 and o["pack"] == "full"
       and o["valid"] is True and "outside" in o, "22.14 a void score is listed in 'void'; the run's other scores stand")
    ok(u5["full_packs"] == [c0] and u5["decoy_label"] is None, "in use: full_packs and decoy_label for the engine")
    ok(J.outputs_in_use(J.DESK, "2027-08-31", store=st2, close=False)["seats"]["judge"] == {},
       "in use: without the round's packs nothing is in use")
    # 24.21 (f) (merge): round_companies = companies with an output in use for any of the four seats, decoys never
    held = set().union(*[set(v) for v in u["seats"].values()])
    ok(u["round_companies"] == sorted(held) and len(held) == N_CO, "24.21 (f) round_companies: every company held")
    ok(u5["round_companies"] == [c0], "24.21 (f) round_companies: one company held")
    ok(J.outputs_in_use(J.DESK, "2027-08-31", store=st2, close=False)["round_companies"] == [],
       "24.21 (f) round_companies: none without the round's packs")
    st3 = new_store("inuse_decoy_only")
    st3.write("%s/round/%s/packs.bin" % (J.DESK, RSCAN), {"packs": {c0: pk[c0]}, "builder_sha": "x"})
    st3.write("%s/round/%s/out/d.bin" % (J.DESK, RSCAN), dict(rec("judge", c0, p0, RSCAN, J.iso(now)), seat="decoy"))
    ok(J.outputs_in_use(J.DESK, RSCAN, store=st3, close=False)["round_companies"] == [],
       "24.21 (f) a decoy output is never a company held for the round")
    # the engine reads this result as it is (desks/engine_cli.py part 1, check (f))
    from desks import engine_cli as EC
    rd = set()
    for sv in EC.SEATS.values():
        rd |= set(u["seats"].get(sv) or {})
    ok(rd == set(u["round_companies"]), "24.21 (f) the engine's read over its four seat names = the store's companies")


# ----------------------------------------------------------------------------------------- G_DECOY: 22.19 reading
def g_decoy():
    st = new_store("decoy")
    t = "2027-06-30"
    n = 90
    packs = {str(c): {"sha": {"full": "F%d" % c}} for c in range(n)}
    st.write("%s/round/%s/packs.bin" % (J.DESK, t), {"packs": packs})
    tot = {str(c): (c * 7) % 17 for c in range(n)}

    def sc(x):
        a = min(5, 1 + x // 4)
        return (a, 1 + (x % 4), 1, 1)
    for c in range(n):
        st.write("%s/round/%s/out/j%d.bin" % (J.DESK, t, c),
                 rec("judge", str(c), "F%d" % c, t, T("2027-07-01T00:00:00"), scores=sc(tot[str(c)])))
    jt = {c: J.total({"scores": dict(zip(A.SCORES, sc(tot[c])))}) for c in tot}
    # the judge follows the name: a decoy scores like the true company
    for k in range(45):
        tc, dc = str(k), str(k + 45)
        st.write("%s/round/%s/out/d%d.bin" % (J.DESK, t, k),
                 rec("decoy", tc, "D%d" % k, t, T("2027-07-02T00:%02d:00" % k), scores=sc(tot[tc]), donor=dc))
    rds = J.decoy_readings(st, J.DESK, "round", now=datetime(2027, 7, 3, tzinfo=timezone.utc))
    ok([r["at"] for r in rds] == [20, 40], "22.19 readings at 20 and 40 (not between)")
    ok(rds[0]["flag"] and rds[0]["a"] > 0.9 and rds[0]["n"] == 20, "22.19 a judge that follows the name is flagged")
    ok(J.label_state(st, J.DESK, t), "22.19 the label is on from that scan")
    ok(not J.label_state(st, J.DESK, "2027-05-31"), "22.19 not before the reading's scan")
    ok(J.read_points(200) == [20, 40, 80, 120, 160, 200] and J.read_points(79) == [20, 40], "22.19 20, 40, 80, then every 40")
    rd2 = J.decoy_readings(st, J.DESK, "round")
    ok(rd2 == rds, "22.19 a reading is made once and kept")
    # a judge that reads the file: decoys score like the donor
    st2 = new_store("decoy2")
    st2.write("%s/round/%s/packs.bin" % (J.DESK, t), {"packs": packs})
    for c in range(n):
        st2.write("%s/round/%s/out/j%d.bin" % (J.DESK, t, c),
                  rec("judge", str(c), "F%d" % c, t, T("2027-07-01T00:00:00"), scores=sc(tot[str(c)])))
    for k in range(20):
        tc, dc = str(k), str(k + 45)
        st2.write("%s/round/%s/out/d%d.bin" % (J.DESK, t, k),
                  rec("decoy", tc, "D%d" % k, t, T("2027-07-02T00:%02d:00" % k), scores=sc(tot[dc]), donor=dc))
    for k in range(7):
        st2.write("%s/round/%s/out/x%d.bin" % (J.DESK, t, k),
                  rec("decoy", str(k), "D%d" % k, t, T("2027-07-02T00:00:30"), valid=False, k=2, donor=str(k + 45)))
    r2 = J.decoy_readings(st2, J.DESK, "round")
    ok(len(r2) == 1 and not r2[0]["flag"] and r2[0]["b"] > 0.9, "22.19 a judge that reads the file is not flagged")
    ok(r2[0]["calls"] == 27 and r2[0]["invalid"] == 7 and not r2[0]["works"],
       "22.19 more than a quarter of the decoy calls invalid: does not work as built")
    ok("does not work as built" in J.reading_line(r2[0]) and clean(J.reading_line(r2[0])), "22.19 the reading's line")
    # flag rule: a - b > 0.2 and lower end above zero
    rows_ = [{"cik": str(k), "scan": t, "donor": str(k + 45), "reply": {"scores": dict(zip(A.SCORES, sc(k % 9)))}}
             for k in range(20)]
    tbl = {}
    for k in range(20):
        tbl[str(k)] = J.total({"scores": dict(zip(A.SCORES, sc(k % 9)))}) + (k % 3)
        tbl[str(k + 45)] = J.total({"scores": dict(zip(A.SCORES, sc((k * 5) % 9)))})
    rr = J.decoy_reading(rows_, lambda c, s: tbl.get(c))
    ok(rr["flag"] == ((rr["a"] - rr["b"]) > 0.2 and rr["lo"] > 0), "22.19 the flag rule")
    rr2 = J.decoy_reading(rows_, lambda c, s: tbl.get(c))
    ok(rr == rr2, "22.19 the interval's resamples have a fixed seed")
    ok(J.BOOT_N == 2000 and J.DECOY_FLAG == 0.2, "22.19 2,000 resamples, 0.2")
    del jt


# ----------------------------------------------------------------------------------------- G_DRIFT: 22.18
def g_drift():
    st = new_store("drift")
    t = "2027-06-30"
    for k in range(25):
        s = month_back(t, k % 6)
        st.write("%s/round/%s/out/j%d.bin" % (J.DESK, s, k), rec("judge", str(k), "P", s, T("2027-01-01T00:00:00"),
                                                                    scores=(1 + k % 5, 1, 1, 1)))
        if k < 19:
            st.write("%s/round/%s/out/s%d.bin" % (J.DESK, s, k), rec("second", str(k), "P", s, T("2027-01-01T00:00:00"),
                                                                        scores=(1 + k % 5, 1, 1, 1)))
    rho, n = J.drift_line(st, J.DESK, t)
    ok(rho is None and n == 19, "22.18 fewer than 20 packs: nothing printed")
    st.write("%s/round/%s/out/s19.bin" % (J.DESK, t), rec("second", "19", "P", month_back(t, 19 % 6),
                                                          T("2027-01-01T00:00:00"), scores=(1 + 19 % 5, 1, 1, 1)))
    st.write("%s/round/%s/out/old.bin" % (J.DESK, "2026-12-31"), rec("second", "20", "P", "2026-12-31",
                                                                      T("2027-01-01T00:00:00"), scores=(1, 1, 1, 1)))
    st.write("%s/round/%s/out/oldj.bin" % (J.DESK, "2026-12-31"), rec("judge", "20", "P", "2026-12-31",
                                                                       T("2027-01-01T00:00:00"), scores=(1, 1, 1, 1)))
    rho, n = J.drift_line(st, J.DESK, t)
    ok(n == 20 and rho is not None and rho > 0.99, "22.18 20 packs of the last six rounds (an older round is out)")
    sl = "\n".join(J.status_lines({"scan": t, "seats": {}, "drift": (0.5, 30)}))
    ok("FLAG" in sl, "22.18 below 0.6 flagged")
    ok("FLAG" not in "\n".join(J.status_lines({"scan": t, "seats": {}, "drift": (0.6, 30)})), "22.18 0.6 not flagged")


def month_back(t, k):
    return J.month_end(J.midx(t) - k)


# ----------------------------------------------------------------------------------------- G_REHEARSAL: 22.21
def g_rehearsal():
    sd = stub_env("ok")
    st = new_store("reh")
    rows = rows_at()
    res = J.run_rehearsal(st, new_sf(), rows=rows, log=lambda *a: None)
    cl = calls(sd)
    ok(len(cl) == 51, "22.21 50 calls and the date probe (%d)" % len(cl))
    recs = st.outputs(J.DESK, "rehearsal", STAND)
    seats = {}
    for r in recs:
        seats[r["seat"]] = seats.get(r["seat"], 0) + 1
    ok(seats == {"judge": 12, "second": 12, "name": 12, "figures": 12, "decoy": 2}, "22.21 the 50 calls by seat")
    pk = st.read("%s/rehearsal/%s/packs.bin" % (J.DESK, STAND))["packs"]
    order = sorted(rows, key=lambda r: hashlib.sha256(("rehearsal|%s" % r["cik"]).encode()).hexdigest())
    nofull = {str(cik_of(i)) for i in (3, 5, 7)}
    twelve = [r["cik"] for r in order if r["cik"] not in nofull][:12]
    ok(sorted({r["cik"] for r in recs if r["seat"] == "judge"}) == sorted(twelve),
       "22.21 the first 12 with a full pack in the order of sha256('rehearsal|' + SEC number)")
    ok({r["cik"] for r in recs if r["seat"] == "name"} == set(twelve), "22.21 both shadows on the same 12")
    dec = [r for r in recs if r["seat"] == "decoy"]
    el = sorted(twelve, key=lambda c: hashlib.sha256(("decoy|%s|%s" % (STAND, c)).encode()).hexdigest())
    ok(sorted((r["cik"], r["donor"]) for r in dec) == sorted(zip(el[:2], el[2:4])), "22.21 2 decoys among the 12 by 22.19")
    lines = "\n".join(J.rehearsal_lines(res))
    ok("date probe reply: 2026-12-25" in lines, "22.21 the date probe is printed")
    ok(clean(lines), "22.21 counts only")
    ok("quotes found 48 of 48" in lines or "quotes found" in lines, "22.21 quotes found are printed")
    ok(all("tokens per call" in ln for ln in J.rehearsal_lines(res) if ln.startswith(("judge", "name", "second"))),
       "22.21 tokens per call by seat")
    ok(not re.search(r"p_beat|0\.\d{3}", lines), "22.21 no score or chance printed")
    n0 = len(calls(sd))
    J.run_rehearsal(st, new_sf(), rows=rows, log=lambda *a: None)
    ok(len(calls(sd)) == n0, "22.21 a rehearsal that goes on calls nothing twice")
    st2 = new_store("reh_bad")
    set_mode(sd, "badjson")
    r2 = J.run_rehearsal(st2, new_sf(), rows=rows, log=lambda *a: None)
    ok(r2["seats"]["judge"]["invalid"] == {"reply is not exactly one JSON object": 12}, "22.21 the reason of each invalid run")
    return st


# ----------------------------------------------------------------------------------------- G_SCORE: 22.17, 23.4, 23.5
def make_returns(rf, rows, start=STAND, end="2026-12-31", missing=(), haircut=()):
    for d in JS.period_days(start, end):
        data = {}
        for i, r in enumerate(rows):
            if r["cik"] in missing and d == "2026-09-15":
                continue
            v = 0.01 * ((i * 13 + int(d[5:7])) % 7 - 3)
            data[r["cik"]] = [v, "haircut" if (r["cik"] in haircut and d == "2026-10-15") else "ok"]
        write(os.path.join(rf, "%s.json.gz" % d), b"")
        with gzip.open(os.path.join(rf, "%s.json.gz" % d), "wt") as f:
            json.dump(data, f)


def g_score():
    sf = new_sf("2000-01-01")
    rows = rows_at()
    ok(JS.period_days(STAND, "2026-12-31") == ["2026-06-30", "2026-07-15", "2026-07-31", "2026-08-14", "2026-08-31",
                                               "2026-09-15", "2026-09-30", "2026-10-15", "2026-10-30", "2026-11-13",
                                               "2026-11-30", "2026-12-15"],
       "23.5 the twelve periods, named as the panel names them (last trading day on or before the nominal date)")
    g = JS.size_groups([{"cik": str(k)} for k in range(19)])
    ok(g["15"] == 1 and g["16"] == 1 and g["18"] == 1 and g["7"] == 0, "17.1 19 = 8 + 11: 3 left join the last group of 8")
    g2 = JS.size_groups([{"cik": str(k)} for k in range(20)])
    ok(g2["16"] == 2 and g2["19"] == 2 and g2["15"] == 1, "17.1 4 to 7 left are a group")
    g3 = JS.size_groups([{"cik": str(k)} for k in range(17)])
    ok(g3["16"] == 1 and max(g3.values()) == 1, "17.1 1 to 3 left join the last group of 8")
    ok(set(JS.size_groups([{"cik": str(k)} for k in range(7)]).values()) == {0}, "17.1 fewer than 8: one group")
    rf = os.path.join(TMP, "returns")
    make_returns(rf, rows, missing={"7700010"}, haircut={"7700011"})
    ret, rc = JS.window_returns(rows, STAND, rf)
    ok(rc["periods"] == 12 and rc["filled"] == 2, "22.17 / 24.3 twelve periods, two companies filled")
    # by hand: company 1010 (group 1) in 2026-09-15 gets the mean of its group's own returns
    per = {d: json.load(gzip.open(os.path.join(rf, "%s.json.gz" % d), "rt")) for d in JS.period_days(STAND, "2026-12-31")}
    gr = JS.size_groups(rows)
    acc = 1.0
    for d in sorted(per):
        f = per[d]
        if "7700010" in f:
            acc *= 1 + f["7700010"][0]
        else:
            m = [f[c][0] for c in f if gr[c] == gr["7700010"] and c != "7700010" and f[c][1] != "haircut"]
            acc *= 1 + sum(m) / len(m)
    ok(abs(ret["7700010"] - (acc - 1)) < 1e-12, "24.3 the fill: the mean of the other companies of its size group")
    acc = 1.0
    for d in sorted(per):
        f = per[d]
        if f["7700011"][1] == "haircut":
            m = [f[c][0] for c in f if gr[c] == gr["7700011"] and c != "7700011" and f[c][1] != "haircut"]
            acc *= 1 + sum(m) / len(m)
        else:
            acc *= 1 + f["7700011"][0]
    ok(abs(ret["7700011"] - (acc - 1)) < 1e-12, "24.3 the -30% stand-in is not a return of its own")
    acc = 1.0
    for d in sorted(per):
        acc *= 1 + per[d]["7700001"][0]
    ok(abs(ret["7700001"] - (acc - 1)) < 1e-12, "22.17 the product of (1 + period return) minus 1")
    exc = JS.excess(rows, ret)
    grp0 = [c for c in ret if gr[c] == 0]
    ok(abs(exc["7700001"] - (ret["7700001"] - sum(ret[c] for c in grp0) / len(grp0))) < 1e-12,
       "23.5 excess = return minus the mean of its size group")
    os.remove(os.path.join(rf, "%s.json.gz" % JS.period_days(STAND, "2026-12-31")[9]))
    ok(JS.window_returns(rows, STAND, rf)[0] is None, "24.2 periods that do not join: nothing is scored")
    ok(not JS.t008_allowed(None, "2027-02-15", rf, rows)[0], "23.4 the periods must be on file")
    make_returns(rf, rows)
    rfc = os.path.join(TMP, "returns_calendar")
    for d in JS.period_days(STAND, "2026-12-31"):
        nd = {"2026-08-14": "2026-08-15", "2026-10-30": "2026-10-31", "2026-11-13": "2026-11-15"}.get(d, d)
        write(os.path.join(rfc, "%s.json.gz" % nd), open(os.path.join(rf, "%s.json.gz" % d), "rb").read())
    ok(not JS.t008_allowed(None, "2027-02-15", rfc, rows)[0] and JS.t008_allowed(None, "2027-02-15", rf, rows)[0],
       "23.5 the period files are those the panel names (2026-08-14, 2026-10-30, 2026-11-13), not the calendar's")
    gfull = J.GRID_FILE
    gcut = os.path.join(TMP, "grid_cut.json.gz")
    with gzip.open(gcut, "wt") as f:
        json.dump([x for x in json.load(gzip.open(gfull, "rt")) if x["d"] < "2026-12-31"], f)
    J.GRID_FILE = gcut
    ok(not JS.t008_allowed(None, "2027-02-15", rf, rows)[0],
       "24.2 the last period must end on the entry day after 2026-12-31: refused while the grid does not hold it")
    J.GRID_FILE = gfull
    ok(not JS.t008_allowed(None, "2027-01-30", rf, rows)[0] and not JS.t008_allowed(None, "2027-01-29", rf, rows)[0],
       "23.4 refused before part 1 is sealed or 2027-01-31 (also on 29 and 30 January)")
    ok(JS.t008_allowed(None, "2027-01-31", rf, rows)[0], "23.4 in its own words: allowed from 2027-01-31 (lead's addendum)")
    from desks import ledger as LGm
    ok(LGm.next_month_end("2026-12-31") == "2027-01-29", "24.19 untouched: the first scan's own limit stays 2027-01-29")
    led = os.path.join(TMP, "ledger")
    os.makedirs(os.path.join(led, "hardtech", "2026-12-31", "part1"))
    write(os.path.join(led, "hardtech", "2026-12-31", "part1", "scores.bin"), b"x")
    ok(not JS.t008_allowed(led, "2027-01-05", rf, rows)[0],
       "23.4 a part1 folder without its manifest is not sealed: refused (24.7, 24.13)")
    write(os.path.join(led, "hardtech", "2026-12-31", "part1", "manifest.json"), "{}")
    ok(JS.t008_allowed(led, "2027-01-05", rf, rows)[0], "23.4 allowed once part 1 of 2026-12-31 is sealed")
    # 22.17 chances
    info = {"q_end": "2026-03-31", "q_growth": 0.0, "accel": True, "margin": True}
    r = JS.resolve_chances(sf, "7700001", info, STAND, TODAY)
    q = quarter_rev(1, 2026, 2) / quarter_rev(1, 2025, 2) - 1
    ok(r["state"] == "resolved" and r["accel"] == (1 if q > 0 else 0), "22.17 sales chance: next quarter's growth")
    info2 = dict(info, q_growth=10.0)
    ok(JS.resolve_chances(sf, "7700001", info2, STAND, TODAY)["accel"] == 0, "22.17 not higher: no")
    mg = quarter_margin(1, 2026, 2) > quarter_margin(1, 2025, 2)
    ok(r["margin"] == (1 if mg else 0), "22.17 margin chance: against the same quarter a year earlier")
    ok(JS.resolve_chances(sf, "7700001", info, STAND, "2026-08-30")["state"] == "pending",
       "22.17 not before accounts filed before a later scan day")
    ok(JS.resolve_chances(sf, "7700001", info, STAND, "2026-08-31")["state"] == "resolved",
       "22.17 filed 2026-08-05: on file at the scan of 2026-08-31")
    far = {"q_end": "2027-06-30", "q_growth": 0.0, "accel": True, "margin": False}
    ok(JS.resolve_chances(sf, "7700001", far, "2027-06-30", "2030-01-01")["state"] == "unresolved",
       "22.17 not on file seven scans after: unresolved")
    ok(JS.resolve_chances(sf, "7700001", info, "2026-01-31", TODAY)["state"] == "resolved" and
       JS.resolve_chances(sf, "7700001", info, "2025-12-31", TODAY)["state"] == "unresolved",
       "22.17 on file at the seventh scan after: resolved; only at the eighth: unresolved")
    ok(JS.resolve_chances(sf, "7700001", {"accel": False, "margin": False}, STAND, TODAY)["state"] == "not asked",
       "22.17 a chance not asked is not scored")
    # check S1: each chance resolves on its own (the year-earlier margin of the next quarter is not on file)
    make_company(61)
    p61 = os.path.join(FX, "data.sec.gov", "api", "xbrl", "companyfacts", "CIK%010d.json" % cik_of(61))
    cf = json.load(open(p61))
    oi = cf["facts"]["us-gaap"]["OperatingIncomeLoss"]["units"]["USD"]
    cf["facts"]["us-gaap"]["OperatingIncomeLoss"]["units"]["USD"] = [x for x in oi if x["end"] != "2025-06-30"]
    write(p61, json.dumps(cf))
    r61 = JS.resolve_chances(new_sf(), str(cik_of(61)), info, STAND, "2030-01-01")
    q61 = quarter_rev(61, 2026, 2) / quarter_rev(61, 2025, 2) - 1
    ok(r61["accel"] == (1 if q61 > 0 else 0) and r61["state_accel"] == "resolved" and r61["margin"] is None and
       r61["state_margin"] == "unresolved", "22.17 the sales chance is scored though the margin chance cannot be")
    ok(r["state_accel"] == r["state_margin"] == "resolved", "22.17 both resolved: each state says so")


# ----------------------------------------------------------------------------------------- G_T008: 23.3 to 23.9
def g_t008():
    sd = stub_env("ok")
    st = new_store("t008")
    rows = rows_at()
    try:
        J.run_t008_calls(st, new_sf(), rows=rows)
        ok(False, "23.3 every call after the texts are frozen")
    except SystemExit:
        ok(True, "23.3 every call after the texts are frozen")
    res = J.run_t008_calls(st, new_sf(), rows=rows, require_frozen=False, log=lambda *a: None)
    recs = st.outputs(J.DESK, "t008", STAND)
    pk = st.read("%s/t008/%s/packs.bin" % (J.DESK, STAND))["packs"]
    full = [c for c, p in pk.items() if p["sha"]["full"]]
    cnt = {}
    for r in recs:
        cnt[r["seat"]] = cnt.get(r["seat"], 0) + 1
    ok(cnt.get("judge") == len(full) and cnt.get("name") == N_CO and cnt.get("name_judge") == N_CO and
       cnt.get("figures") == len(full), "23.3 the seats of 22.7 and the judge's model on the name packs")
    ok(all(r["model_seat"] == J.OPUS and r["brief_sha"] == J.text_hashes()["name_v1.md"] for r in recs
           if r["seat"] == "name_judge"), "23.3 the memory probe: the judge's model, the name brief")
    ok(cnt.get("decoy") == min(20, len(full) // 2), "23.3 20 decoys (fewer only when fewer than 40 eligible)")
    ok(sorted(r["cik"] for r in recs if r["seat"] == "second") == sorted(c for c in full if PK.second_pick(STAND, c)),
       "23.3 the second judge by 22.12")
    h, n = st.set_hash("%s/t008/%s" % (J.DESK, STAND))
    ok(res["sealed_sha"] == h and n == len(recs) + 2, "23.4 the sha256 of the sealed set (outputs, packs, scoring code)")
    rf = os.path.join(TMP, "returns_t")
    make_returns(rf, rows, missing={"7700010"})
    try:
        JS.t008_report(st, new_sf(), rows, rf, "2027-01-20")
        ok(False, "23.4 the report is refused before part 1 or 2027-01-29")
    except SystemExit:
        ok(True, "23.4 the report is refused before part 1 or 2027-01-29")
    try:
        JS.t008_report(st, new_sf(), rows[:-1], rf, TODAY)
        ok(False, "23.4 the desk formed again must be the desk sealed with the packs (check S9)")
    except SystemExit:
        ok(st.listdir("%s/t008/score" % J.DESK) == [],
           "23.4 the desk formed again must be the desk sealed with the packs: refused, nothing written (check S9)")
    old = JS.MEM_N
    JS.MEM_N = 30
    # round 3 (re-read SHOULD 5): a failure before the end writes no "scored once" record and returns nothing
    oe = JS.excess
    JS.excess = lambda *a: (_ for _ in ()).throw(RuntimeError("invented failure"))
    try:
        JS.t008_report(st, new_sf(), rows, rf, TODAY)
        ok(False, "23.4 (round 3) a failed scoring writes no record")
    except RuntimeError:
        ok(not [n for n in st.listdir("%s/t008/score" % J.DESK) if n.endswith(".bin")],
           "23.4 (round 3) a failed scoring writes no record (the run can be made again)")
    finally:
        JS.excess = oe
    # round 3 (re-read SHOULD 3): the scoring code's sha256 covers judge.py and packs.py too
    ok({"judge_score.py", "judge.py", "packs.py", "secfacts.py"} <= set(JS.SCORING_FILES),
       "23.4 (round 3) the scoring code's sha256 covers judge_score, judge, packs and secfacts")
    _h = hashlib.sha256()
    for _n in JS.SCORING_FILES:
        _h.update(("%s %s\n" % (_n, hashlib.sha256(open(os.path.join(os.path.dirname(JS.__file__), _n), "rb").read())
                                 .hexdigest())).encode())
    ok(JS.code_sha() == _h.hexdigest(), "23.4 (round 3) the scoring code's sha256 is taken over every one of those files")
    lines = JS.t008_report(st, new_sf(), rows, rf, TODAY, pilot_ciks={r["cik"] for r in rows[:20]})
    rec1 = st.read("%s/t008/score/run_01.bin" % J.DESK)
    ok(rec1.get("report") == lines and rec1.get("ended"), "23.4 (round 3) the record holds the report, written at the end")
    JS.MEM_N = old
    txt = "\n".join(lines)
    ok("scoring code sha256 %s: same as at the calls" % JS.code_sha() in txt and
       st.read("%s/t008/%s/scoring_code.bin" % (J.DESK, STAND))["code_sha"] == JS.code_sha(),
       "23.4 the scoring code's sha256 is kept at the first call and compared at scoring (check S4)")
    ok(lines[0] == JS.OPENING and JS.OPENING.startswith("This is a description, not a test. It covers one half-year") and
       JS.OPENING.endswith("Nothing here moves a weight."), "23.9 the opening sentences")
    ok(hashlib.sha256(JS.OPENING.encode()).hexdigest() == OPENING_SHA, "23.9 word for word")
    ok(clean(txt), "23.8 nothing names a company")
    for tag in ("a. judge:", "a. date probe", "b. four-score total, judge against second", "c. [all] judge p_accel",
                "c. [all] judge minus figures-only p_accel", "d. [all] J family score against the excess",
                "d. [all] the same after the figure composites are taken out", "d. [all] figures shadow's score",
                "d. [all] judge's p_beat against return above the median", "e. J family plain book", "f. ",
                "memory check claude-opus-5-5", "memory check claude-sonnet-5-5", "c. [pilot 40]", "c. [others]",
                "d. [pilot 40]", "d. [others]"):
        ok(tag in txt, "23.7 line %s" % tag)
    ok("periods 12 (joined on the panel's grid, 24.2), companies with a filled period 1" in txt, "23.5 the report prints how many have a filled period")
    ok(re.search(r"c\. \[all\] judge p_accel: asked and resolved \d+, happened", txt) is not None,
       "23.7 c: asked and resolved, rate, rank correlation, Brier")
    ok(re.search(r"\[(\+|-)\d\.\d\d, (\+|-)\d\.\d\d\]", txt) is not None, "23.7 intervals")
    ok("fewer than 20" in txt, "23.8 no line for fewer than 20 companies")
    ok("place among 1000 random books" in txt, "23.7 e: place among 1,000 random books")
    try:
        JS.t008_report(st, new_sf(), rows, rf, TODAY)
        ok(False, "23.4 the scoring run is made once")
    except SystemExit:
        ok(True, "23.4 the scoring run is made once")
    lines2 = JS.t008_report(st, new_sf(), rows, rf, TODAY, repeat="a fault")
    oc = JS.code_sha
    JS.code_sha = lambda: "f" * 64
    lines3 = JS.t008_report(st, new_sf(), rows, rf, TODAY, repeat="code changed")
    JS.code_sha = oc
    ok("CHANGED since the calls" in "\n".join(lines3), "23.4 a scoring code changed after the calls is said so (S4)")
    runs = [n for n in st.listdir("%s/t008/score" % J.DESK) if n != "run_03.bin"]
    ok(len(runs) == 2 and st.read("%s/t008/score/%s" % (J.DESK, runs[1]))["repeat_reason"] == "a fault",
       "23.4 a repeat after a fault is logged")
    ok("## set aside" in "\n".join(lines2), "23.6 a model whose check fails: its lines under 'set aside'")
    # check S2: no memory-check correlation for fewer than 20 companies (23.8)
    ml, mok = JS.memory_line(J.OPUS, [0.1 * k for k in range(14)], [0.01 * ((k * 7) % 5) for k in range(14)])
    ok("fewer than 20" in ml and "rank correlation" not in ml and not re.search(r"[+-]\d\.\d\d", ml) and not mok,
       "23.8 a memory check of 14 companies prints no correlation and fails")
    ml2, _ = JS.memory_line(J.OPUS, [0.01 * k for k in range(25)], [0.02 * ((k * 7) % 11) for k in range(25)])
    ok("n 25, rank correlation" in ml2, "23.6 a memory check of 25 companies prints its correlation")
    # 23.6 the memory rule
    ok(JS.MEM_N == 150 and JS.MEM_BOUND == 0.30, "23.6 150 companies, -0.30 to +0.30")
    # 22.15 computability
    rws = [{"cik": str(k)} for k in range(10)]
    full10 = {str(k) for k in range(10)}
    v4 = {str(k): k for k in range(4)}
    ok(not JS.computable(v4, rws, {str(k) for k in range(5)}), "22.15 80% of the full packs but a half under half")
    v8b = {str(k): k for k in (0, 1, 2, 3, 5, 6, 7, 8)}
    ok(JS.computable(v8b, rws, full10), "22.15 80% and each half at least half")
    v7 = {str(k): k for k in (0, 1, 2, 5, 6, 7, 8)}
    ok(not JS.computable(v7, rws, full10), "22.15 under 80%")
    ok(JS.level_x({"a": 1, "b": 2, "c": 2, "d": 3}) == {"a": -1.0, "b": 0.0, "c": 0.0, "d": 1.0},
       "20.7 / 6 equal values get the mean rank; x = 2r - 1")
    ok(JS.random_number("hardtech", 7, 320193) == 7427633441889732132, "24.15 the worked example (T008 random books)")
    # merge: one implementation of section 20 and of section 6's level x for T008 and the engine
    from desks import combine as CB, figures as FGm
    ok(not hasattr(JS, "F_FORMS") and not hasattr(JS, "F_MIN") and set(JS.F_IDS) <= set(FGm.COMPOSITES),
       "20 (merge) T008's composites use desks/figures.py's forms and minimum counts, no copy")
    _v = {"a": 3.0, "b": None, "c": 1.0, "d": 1.0, "e": 7.0}
    ok(JS.level_x(_v) == {c: x for c, x in CB.rank_x(_v, list(_v)).items() if _v[c] is not None},
       "6 / 20.7 (merge) T008's level x is desks/combine.py rank_x")
    del sd


OPENING_SHA = hashlib.sha256(
    ("This is a description, not a test. It covers one half-year, in which the sector fell. The companies' returns "
     "moved together, so the intervals are too narrow as a guide to other periods. The briefs grew out of a pilot on 40 "
     "of these companies and on five of these six months; those 40 are shown apart. The report prints about 60 numbers "
     "with an interval; by chance alone about one in ten of such intervals leaves zero out. A difference between the "
     "judge and the figures-only shadow mixes the report text with the model. A memory check that passes shows no sign "
     "of memory in one chance; it does not prove that there is none. A memory check that fails does not prove memory: "
     "a lean to steady companies in a falling market fails it too. Nothing here moves a weight.").encode()).hexdigest()


# ----------------------------------------------------------------------------------------- G_FROZEN, G_FILES
def g_frozen():
    reg = os.path.join(TMP, "reg.json")
    chg = os.path.join(TMP, "changes.md")
    h = J.text_hashes()
    ok(not J.frozen(reg, chg)[0], "22.21 no registry: not frozen")
    json.dump({"frozen_texts": h}, open(reg, "w"))
    ok(not J.frozen(reg, chg)[0], "22.21 the registry alone does not freeze")
    open(chg, "w").write("frozen: " + " ".join(h.values()))
    ok(J.frozen(reg, chg)[0], "22.21 frozen by sha256 in the registry and in CHANGES.md")
    json.dump({"frozen_texts": dict(h, **{"judge_v1.md": "0" * 64})}, open(reg, "w"))
    ok(not J.frozen(reg, chg)[0], "22.21 a changed text is not frozen")
    # merge: the registry as read (a dict, the engine's form) is tested the same way
    ok(J.frozen({"frozen_texts": h}, chg)[0] and not J.frozen({"frozen_texts": {}}, chg)[0]
       and not J.frozen({"frozen_texts": h}, os.path.join(TMP, "no_changes.md"))[0],
       "22.21 (merge) a registry given as read: frozen only with the three sha256 there and in CHANGES.md")
    reg_real = json.load(open(os.path.join(ROOT, "desks", "registry.json")))
    ok("frozen_texts" in reg_real and not J.frozen(reg_real)[0],
       "22.21 (merge) desks/registry.json carries frozen_texts and the texts are not frozen yet")
    ok(J.stdin_for("judge", "2026-06-30", "PACK").endswith("## Company file\nPACK") and "{TODAY}" not in
       J.stdin_for("judge", "2026-06-30", "PACK") and "today is 2026-06-30" in J.stdin_for("judge", "2026-06-30", "P"),
       "22.7 the brief with {TODAY} filled in, then the pack")
    ok(J.seat_identity("judge")["brief_sha"] == hashlib.sha256(open(os.path.join(ROOT, "desks", "briefs", "judge_v1.md"),
                                                                     "rb").read()).hexdigest(),
       "22.13 the brief compared before {TODAY} is filled in")


def g_files():
    wf = open(os.path.join(ROOT, ".github", "workflows", "desk_judge_dry.yml")).read()
    ok("schedule:" not in wf and "workflow_dispatch" in wf and "\n  push:" not in wf, "workflow: by hand only")
    for k in ("step:", "scan:", "budget:"):
        ok(k in wf, "workflow input %s" % k)
    ok("desk-judge-v1-" in wf and "actions/cache/restore@v4" in wf and "tri-v1-" in wf,
       "workflow: Triage cache read only and its own cache")
    pushes = re.findall(r"HEAD:([\w-]+)|\"\$B:\$B\"|B=([\w-]+)", wf)
    targets = {a or b for a, b in pushes if (a or b)}
    ok(targets <= {"desk-judge-store", "desk-judge-dry"} and targets, "workflow pushes only to its two branches")
    ok("CLAUDE_CODE_OAUTH_TOKEN" in wf and "SEC_USER_AGENT" in wf and "SCREENER_PASSWORD" in wf,
       "workflow passes the token, the user agent and the site password")
    ok("[masked]" in wf, "workflow masks e-mail-like strings in the log tail")
    stp = wf.split("Counts-only status to branch desk-judge-dry")[1]
    run = wf.split("- name: Run the step")[1].split("- name:")[0]
    ok("judge_out/status.md" in stp and "tail -n 80" not in run and "tail -n 100" not in stp,
       "workflow publishes the whole status text (the T008 report is not cut; check S5)")
    ok("CLAUDE_CODE_VERSION" in wf and "npm install -g" in wf, "workflow installs the pinned tool")
    ok("--force" not in wf.split("desk-judge-store")[0][-400:] and "push -q -f" not in
       wf.split("desk-judge-store")[0][-300:], "workflow: the store branch is never force-pushed")
    h = subprocess.run([sys.executable, "-m", "desks.judge_cli", "--help"], capture_output=True, text=True,
                       cwd=sys.path[0])
    ok(all(c in h.stdout for c in ("packs", "rehearsal", "round", "status", "t008", "score-t008")),
       "cli: the commands of the brief")
    ok("--today" not in h.stdout, "23.4 cli: the caller cannot name the day (check S3a)")
    ok("close" not in h.stdout.split("positional arguments")[0] and "{packs,rehearsal,round,status,t008,score-t008}" in h.stdout,
       "22.11 (round 3) no command line closes a round")
    jsrc = open(os.path.join(os.path.dirname(J.__file__), "judge_cli.py")).read()
    ok("close_round" not in jsrc, "22.11 (round 3) judge_cli never calls close_round")
    rt = open(os.path.join(ROOT, "tests", "run_tests.py")).read()
    ok("desk_judge_smoke.py" in rt, "run_tests runs this smoke")


GROUPS = {"G_PACKS": g_packs, "G_AI": g_ai, "G_QUOTES": g_quotes, "G_CARRY": g_carry, "G_ROUND": g_round,
          "G_INUSE": g_inuse, "G_DECOY": g_decoy, "G_DRIFT": g_drift, "G_REHEARSAL": g_rehearsal, "G_SCORE": g_score,
          "G_T008": g_t008, "G_FROZEN": g_frozen, "G_FILES": g_files}


# an invented trading calendar: weekends and these days have no bars (the grid is built by triage/panel.py's own code)
HOLIDAYS = {"2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15",
            "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}


def make_grid():
    """The panel's grid as triage/panel.py scan_grid makes it (last trading day on or before each nominal date, the
    next trading day as entry), from a fake price source; written as save_grid writes it, under TMP."""
    from triage import panel as PN

    class _M:
        def day(self, d, folder=None, adjusted=None):
            return {} if d.isoformat() in HOLIDAYS else {"X": 1}

    from qs.btprices import BTPrices
    btp = object.__new__(BTPrices)
    btp.m, btp.log = _M(), (lambda *a: None)
    g = PN.scan_grid(btp, (2024, 11), date(2031, 1, 10))
    path = os.path.join(TMP, "tri", "grid.json.gz")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump([{k: x[k] for k in ("ym", "d", "e")} for x in g], f)
    J.GRID_FILE = path
    J.PANEL_DIR = os.path.join(TMP, "tri", "panel")
    CLOCK["now"] = lambda: datetime(2027, 7, 1, 6, tzinfo=timezone.utc)
    return g


def setup():
    from desks import members as MBs
    MBs.FIRST_MIN["hardtech"] = 20       # the invented desk has 44 companies (24.21 (a) asks 82 at the first round)
    for i in range(N_CO):
        make_company(i)
    make_grid()


def g_floor():
    """round 3 (re-read SHOULD 1, the lead's choice): packs are sealed only for a desk at or above the floor: the first
    round 24.21 (a)'s number (members.FIRST_MIN), a later round half of the packs of the round before"""
    from desks import members as MBs
    keep = MBs.FIRST_MIN["hardtech"]
    MBs.FIRST_MIN["hardtech"] = 30
    try:
        st = new_store("floor")
        sf = new_sf()
        rows = rows_at(RSCAN)
        late = datetime(2027, 8, 20, tzinfo=timezone.utc)
        try:
            J.round_packs(st, J.DESK, "round", RSCAN, rows[:20], sf, log=lambda *a: None, now=late)
            ok(False, "floor: a half-written panel file (20 of 44 companies) is refused at the first round")
        except SystemExit:
            ok(not st.exists("%s/round/%s/packs.bin" % (J.DESK, RSCAN)),
               "floor: a half-written panel file (20 of 44 companies) is refused at the first round, nothing written")
        pk = J.round_packs(st, J.DESK, "round", RSCAN, rows, sf, log=lambda *a: None, now=late)
        ok(len(pk["packs"]) == N_CO, "floor: the whole file then builds the packs")
        ok(J.packs_floor(st, J.DESK, "2027-07-30") == (N_CO + 1) // 2, "floor: a later round, half of the round before")
        try:
            J.round_packs(st, J.DESK, "round", "2027-07-30", rows[:21], sf, log=lambda *a: None, now=late)
            ok(False, "floor: 21 of the 44 of the round before are refused")
        except SystemExit:
            ok(not st.exists("%s/round/2027-07-30/packs.bin" % J.DESK), "floor: 21 of the 44 of the round before are refused")
        pk2 = J.round_packs(st, J.DESK, "round", "2027-07-30", rows[:22], sf, log=lambda *a: None, now=late)
        ok(len(pk2["packs"]) == 22, "floor: 22 of 44 pass")
        st2 = new_store("floor_reh")
        J.round_packs(st2, J.DESK, "rehearsal", RSCAN, rows[:12], sf, want_full=12, log=lambda *a: None, now=late)
        ok(st2.exists("%s/rehearsal/%s/packs.bin" % (J.DESK, RSCAN)), "floor: rounds only (the rehearsal's 12 are not floored)")
    finally:
        MBs.FIRST_MIN["hardtech"] = keep


GROUPS["G_FLOOR"] = g_floor


def g_gapmonth():
    """round 3 (re-read F11, F23): a month without a scan day (24.9) and the month just after the grid's last"""
    full = J.grid()
    gl = [g for g in full if g["d"] <= "2027-06-30" and not g["d"].startswith("2027-03")]
    path = os.path.join(TMP, "tri", "grid_gap.json.gz")
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(gl, f)
    keep = J.GRID_FILE
    J.GRID_FILE = path
    try:
        ok(J.month_end(J.midx("2027-03-31")) is None and J.month_end(J.midx("2027-04-30")) not in (None,)
           and J.month_end(J.midx("2027-04-30")).startswith("2027-04"),
           "24.9 a month without a scan day has no month-end day (never the next month's)")

        class _NoAcc:
            def company_data(self, cik, day):
                return None, None
        info = {"q_end": "2026-09-30", "q_growth": 0.1, "accel": True, "margin": False}
        r = JS.resolve_chances(_NoAcc(), "1", info, "2026-12-31", "2028-01-01")
        ok(r["state_accel"] == "pending", "22.17 the seventh scan lies in the month after the grid's last: pending (%s)"
           % r["state_accel"])
        r2 = JS.resolve_chances(_NoAcc(), "1", info, "2026-11-30", "2028-01-01")
        ok(r2["state_accel"] == "unresolved", "22.17 all seven months on file, nothing found: unresolved (%s)"
           % r2["state_accel"])
    finally:
        J.GRID_FILE = keep


GROUPS["G_GAPMONTH"] = g_gapmonth


# ----------------------------------------------------------------------------------------- planted faults
MUT = {
    "desks/secfacts.py": (["G_PACKS", "G_SCORE"], [
        ("cut not strict", 'facts_as_of(fs, scan)', 'facts_as_of(fs, (date.fromisoformat(scan) + __import__("datetime").timedelta(days=1)).isoformat())'),
        ("former name ignored", '            if a and b and a <= scan < b:\n                return fn.get("name")', '            pass'),
        ("cache age ignored", 'if (w.get("fetched") or "") >= self.min_fetched:', 'if True:'),
        ("three-month window widened", 'three = [k for k in near if 77 <= _days(k[1], k[0]) <= 105]', 'three = [k for k in near if 60 <= _days(k[1], k[0]) <= 200]'),
        ("no cumulative difference", '            return D[(s, en)] - D[k2]', '            return D[(s, en)]'),
    ]),
    "desks/packs.py": (["G_PACKS", "G_QUOTES", "G_ROUND"], [
        ("10-K window 470 days", 'TENK_DAYS = 460', 'TENK_DAYS = 470'),
        ("business minimum 700", 'MIN_BUSINESS = 800', 'MIN_BUSINESS = 400'),
        ("10-K filed on the scan day read", 'lo <= x[1] < scan', 'lo <= x[1] <= scan'),
        ("same day 7", 'SAME_DAY = 6', 'SAME_DAY = 7'),
        ("margin tolerance 20", 'MARGIN_LAG, MARGIN_TOL = 274, 10', 'MARGIN_LAG, MARGIN_TOL = 274, 20'),
        ("plain table without dashes", 'for _c in "\\u2010\\u2011\\u2012\\u2013\\u2014\\u2015\\u2212\\ufe58\\ufe63\\uff0d":',
         'for _c in "":'),
        ("R1 dropped", 'items?\\s*(1a|1b|1c|2|3)\\b', 'items?\\s*(1a)\\b'),
        ("R2 dropped", 'PART1 = r"(?:part\\s*i\\b" + SEP + r")?"', 'PART1 = r""'),
        ("quote 3 words", '    if n < 4 or n > 30:', '    if n < 3 or n > 30:'),
        ("quote anywhere in the pack", '    ex = excerpts_of(pack_text)', '    ex = pack_text'),
        ("quote case folded", '    return any(re.search(pat, norm_ws(plain(b))) for b in excerpt_bodies(ex))',
         '    return any(re.search(pat, norm_ws(plain(b)), re.I) for b in excerpt_bodies(ex))'),
        ("quote inside a word (check S7)", '    pat = (r"(?<!\\w)" if re.match(r"\\w", q) else "")', '    pat = (""'),
        ("quote across excerpts (check S7)", '        if ln.startswith("### "):\n            if cur is not None:',
         '        if ln.startswith("### ") and cur is None:\n            if cur is not None:'),
        ("decoy keeps the donor's header", 'return true_pack["parts"]["header"] + "\\n\\n" + p["lines"]',
         'return donor_pack["parts"]["header"] + "\\n\\n" + p["lines"]'),
        ("second judge 1 in 4", 'int(order_key("second", scan, cik), 16) % 5 == 0', 'int(order_key("second", scan, cik), 16) % 4 == 0'),
        ("halves: smaller half takes the odd", 'k = (len(rows) + 1) // 2', 'k = len(rows) // 2'),
        ("10-Q period end not compared (check M1)", '                    ends.append(tenq[4] or None)',
         '                    ends.append(tenk[4] or None)'),
        ("scan day in the header", 'head = plain(header(name, row.get("tk"), row.get("grp")))',
         'head = plain(header(name, row.get("tk"), row.get("grp")) + " " + scan)'),
    ]),
    "desks/members.py": (["G_PACKS"], [                                       # section 2, one implementation (round 2)
        ("a company outside ZLA kept", 'hit = in_ranges(r.get("sic"), rng)\n', 'hit = in_ranges(r.get("sic"), rng) or (0, 0, "x")\n'),
        ("equal values: higher number first", 'out.sort(key=lambda r: (-r["mc"], int(r["cik"])))',
         'out.sort(key=lambda r: (-r["mc"], -int(r["cik"])))'),
    ]),
    "desks/ai.py": (["G_AI", "G_ROUND"], [
        ("effort high", 'EFFORT = "medium"', 'EFFORT = "high"'),
        ("tools allowed", '"--tools", "",', '"--tools", "default",'),
        ("tools in the start record do not stop", '    if init.get("tools") or init.get("mcp_servers"):\n        raise ToolsPresent("the start record lists %d',
         '    if False:\n        raise ToolsPresent("the start record lists %d'),
        ("model not checked", '    if mm != model:\n        raise ModelChanged', '    if False:\n        raise ModelChanged'),
        ("two turns allowed", 'if len(ids) != 1 or res.get("num_turns") != 1:', 'if len(ids) > 2:'),
        ("errors allowed", 'if res.get("is_error") or res.get("subtype") != "success" or res.get("api_error"):', 'if False:'),
        ("text around the JSON allowed", '    try:\n        d = json.loads(t)', '    t = t[t.find("{"):] if "{" in t else t\n    try:\n        d = json.loads(t)'),
        ("scores 0 to 5", '1 <= v <= 5)', '0 <= v <= 5)'),
        ("chance range 0 to 1", 'LO, HI = 0.02, 0.98', 'LO, HI = 0.0, 1.0'),
        ("keys not required", '    if miss:\n        return False, "keys missing", None', '    if False:\n        pass'),
        ("environment passed on", '    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": home}',
         '    env = dict(os.environ, HOME=home)'),
    ]),
    "desks/judge.py": (["G_ROUND", "G_CARRY", "G_INUSE", "G_DECOY", "G_DRIFT", "G_REHEARSAL", "G_FROZEN", "G_FLOOR", "G_GAPMONTH"], [
        ("packs sealed for an empty desk (check M4)", '    if not rows:\n        raise SystemExit("the desk at',
         '    if False:\n        raise SystemExit("the desk at'),
        ("round before the scan day is over (check M4)", '    if not scan_over(scan, nowf()):', '    if False:'),
        ("packs before the scan day is over (check M4)", '    if not scan_over(scan, now or utc_now()):', '    if False:'),
        ("scan day over one day early (check M4)", 'date.fromisoformat(scan) + timedelta(days=1), datetime.min.time()',
         'date.fromisoformat(scan), datetime.min.time()'),
        ("month-end by the calendar (check M3)", '        return DY.is_month_end(scan, grid())',
         '        return (date.fromisoformat(scan) + timedelta(days=1)).day == 1'),
        ("carrying window by the calendar (check M3)", '        d = month_end(midx(t) - k)\n',
         '        d = (date((midx(t) - k + 1) // 12, (midx(t) - k + 1) % 12 + 1, 1) - timedelta(days=1)).isoformat()\n'),
        ("order of seats", 'ORDER = ("judge", "name", "figures", "second", "decoy")', 'ORDER = ("judge", "figures", "name", "second", "decoy")'),
        ("company order by number", 'rows = sorted(packs, key=lambda c: PK.order_key("order", scan, c))', 'rows = sorted(packs, key=int)'),
        ("three tries -> four", 'PARALLEL, CAP_RUN, TRIES = 3, 400, 3', 'PARALLEL, CAP_RUN, TRIES = 3, 400, 4'),
        ("ten days -> eleven", 'CLOSE_DAYS = 10', 'CLOSE_DAYS = 11'),
        ("line 1 six scans", 'LINE1_SCANS, LINE2_SCANS = 5, 3', 'LINE1_SCANS, LINE2_SCANS = 6, 3'),
        ("line 2 four scans", 'LINE1_SCANS, LINE2_SCANS = 5, 3', 'LINE1_SCANS, LINE2_SCANS = 5, 4'),
        ("late output used", '        return c is None or parse_t(rec["ended"]) <= c\n    return False', '        return True\n    return False'),
        ("seat identity ignores the brief", 'and r["model_seat"] == ident["model"] and r["brief_sha"] == ident["brief_sha"]',
         'and r["model_seat"] == ident["model"]'),
        ("decoy minimum 3", 'DECOY_SHARE, DECOY_MIN = 0.05, 4', 'DECOY_SHARE, DECOY_MIN = 0.05, 3'),
        ("decoys rounded to the nearest (check M2)", 'k = max(int(math.ceil(DECOY_SHARE * len(af) - 1e-9)), DECOY_MIN)',
         'k = max(int(DECOY_SHARE * len(af) + 0.5), DECOY_MIN)'),
        ("decoys paired in reverse", 'return [(el[i], el[k + i]) for i in range(k)]', 'return [(el[k + i], el[i]) for i in range(k)]'),
        ("reading points 20, 40, 60", 'READ_AT = (20, 40, 80)', 'READ_AT = (20, 40, 60)'),
        ("flag without the interval", 'and lo is not None and lo > 0', ''),
        ("invalid share a third", 'works=not (len(calls) and bad > 0.25 * len(calls))', 'works=not (len(calls) and bad > 0.34 * len(calls))'),
        ("drift minimum 10", 'DRIFT_ROUNDS, DRIFT_MIN, DRIFT_FLAG = 6, 20, 0.6', 'DRIFT_ROUNDS, DRIFT_MIN, DRIFT_FLAG = 6, 10, 0.6'),
        ("drift over seven rounds", 'DRIFT_ROUNDS, DRIFT_MIN, DRIFT_FLAG = 6, 20, 0.6', 'DRIFT_ROUNDS, DRIFT_MIN, DRIFT_FLAG = 7, 20, 0.6'),
        ("name shadow scores without a full pack", '    if seat == "name" and not full_at_t:', '    if False:'),
        ("store overwrites", '            if os.path.exists(p):\n                raise FileExistsError', '            if False:\n                raise FileExistsError'),
        ("void scores kept", '    sc = {k: (None if k in void else rep["scores"][k]) for k in ai.SCORES}', '    sc = dict(rep["scores"])'),
        ("closed round still calls", '    if closed is not None or nowf() >= dl:', '    if False:'),
        ("frozen ignores CHANGES.md", '    if any(v not in log for v in h.values()):', '    if False:'),
        ("rehearsal order by number", 'return sorted(rows, key=lambda r: PK.rehearsal_key(r["cik"]))', 'return sorted(rows, key=lambda r: int(r["cik"]))'),
        ("guard cap ignored", '            if total >= self.cap or self.n >= self.cap:', '            if False:'),
        ("no void for decoys", 'QUOTED = ("judge", "second", "decoy")', 'QUOTED = ("judge", "second")'),
        ("month_end returns the next month's day (round 3, F23)", '        if midx(d) == i:\n            return d',
         '        if midx(d) >= i:\n            return d'),
        ("packs without a floor (round 3)", '        if len(rows) < need:', '        if False:'),
        ("later floor from the first round's number (round 3)", '    return (n + 1) // 2\n', '    return MB.FIRST_MIN.get(desk, 1)\n'),
        ("round_companies left empty (merge)", '            held.add(cik)\n', ''),
        ("frozen ignores a registry given as read (merge)", '    if isinstance(registry, dict):\n        reg = registry',
         '    if isinstance(registry, dict):\n        reg = {}'),
    ]),
    "desks/judge_score.py": (["G_SCORE", "G_T008", "G_GAPMONTH"], [
        ("stand-in kept as a return", 'and (len(v) < 2 or v[1] != "haircut")', ''),
        ("fill with zero", '            acc[c] *= 1 + (sum(mates) / len(mates) if mates else allm)', '            acc[c] *= 1.0'),
        ("fill includes itself", 'if groups[x] == groups[c] and x != c and x in own]', 'if groups[x] == groups[c] and x in own] + [0.0]'),
        ("size groups: 1-3 left are a group", '        if rest and rest <= 3 and g >= full:', '        if False:'),
        ("pending one month late (round 3, F11)", '(last is None or i > last)', '(last is None or i > last + 1)'),
        ("scored-once record written before the computing (round 3)", '    started = J.iso(J.utc_now())\n',
         '    started = J.iso(J.utc_now())\n    store.write("%s/t008/score/run_%02d.bin" % (desk, len(runs) + 1), {"started": started})\n'),
        ("scoring code hash over judge_score.py only (round 3)", '    for n in SCORING_FILES:\n', '    for n in SCORING_FILES[:1]:\n'),
        ("allowed one day earlier", 'FIRST_SCAN, LATE_DAY = "2026-12-31", "2027-01-31"', 'FIRST_SCAN, LATE_DAY = "2026-12-31", "2027-01-30"'),
        ("allowed from the scan's limit day (addendum)", 'FIRST_SCAN, LATE_DAY = "2026-12-31", "2027-01-31"', 'FIRST_SCAN, LATE_DAY = "2026-12-31", "2027-01-29"'),
        ("scored twice", '    if runs and not repeat:', '    if False:'),
        ("desk not compared with the packs (check S9)", '    if sorted(str(r["cik"]) for r in rows) != sorted(', '    if False and sorted('),
        ("scoring code never compared (check S4)", '"same as at the calls" if then == code_sha()', '"same as at the calls" if True'),
        ("periods do not need the end in the grid (check M3, S3d)", '    if end not in g:', '    if False:'),
        ("period files by the calendar (check M3)", '    return [d for d in J.scan_days() if start <= d < end]',
         '    return [x for x in sorted({__import__("datetime").date(int(start[:4]) + (m // 12), m % 12 + 1, 15).isoformat() for m in range(int(start[5:7]) - 1, int(start[5:7]) + 30)} | {(__import__("datetime").date(int(start[:4]) + ((m + 1) // 12), (m + 1) % 12 + 1, 1) - __import__("datetime").timedelta(days=1)).isoformat() for m in range(int(start[5:7]) - 1, int(start[5:7]) + 30)}) if start <= x < end]'),
        ("a part1 folder counts as sealed (check S3b)", 'os.path.join(ledger, J.DESK, FIRST_SCAN, "part1", "manifest.json"))',
         'os.path.join(ledger, J.DESK, FIRST_SCAN, "part1"))'),
        ("eight scans for chances", 'CHANCE_SCANS = 7', 'CHANCE_SCANS = 8'),
        ("chances resolve together (check S1)", '        if "accel" in todo and g is not None and info.get("q_growth") is not None:',
         '        if "accel" in todo and g is not None and info.get("q_growth") is not None and (om0 is not None or "margin" not in want):'),
        ("chance outcome on or before the scan", '        if u > today:', '        if u > "9999":'),
        ("excess against the desk", '    return {c: v - sum(by[g[c]]) / len(by[g[c]]) for c, v in ret.items()}',
         '    return {c: v - sum(ret.values()) / len(ret) for c, v in ret.items()}'),
        ("80% -> 70%", '    if not base or have < 0.8 * len(base):', '    if not base or have < 0.7 * len(base):'),
        ("no half test", '        if half and sum(1 for c in half if vals.get(c) is not None) < 0.5 * len(half):', '        if False:'),
        ("opening changed", 'returns moved together, so the intervals', 'returns moved together; the intervals'),
        ("lines under 20 printed", 'MIN_LINE = 20', 'MIN_LINE = 2'),
        ("memory line under 20 printed (check S2)", '    if n < MIN_LINE:\n        return ("memory check', '    if n < 3:\n        return ("memory check'),
        ("random number read low digit first", 'hexdigest()[:16], 16)', 'hexdigest()[:16][::-1], 16)'),
    ]),
    "desks/judge_cli.py": (["G_FILES"], [
        ("a command missing", 'choices=["packs", "rehearsal", "round", "status", "t008", "score-t008"]',
         'choices=["packs", "rehearsal", "round", "status", "t008"]'),
        ("a close command (round 3)", 'choices=["packs", "rehearsal", "round", "status", "t008", "score-t008"]',
         'choices=["packs", "rehearsal", "round", "status", "t008", "score-t008", "close"]'),
        ("the caller names the day (check S3a)", '    ap.add_argument("--repeat")\n', '    ap.add_argument("--repeat")\n    ap.add_argument("--today")\n'),
    ]),
}


def run_groups(names):
    setup()
    os.environ.setdefault("DESK_JUDGE_RUN_COUNTER", "")
    for n in names:
        try:
            GROUPS[n]()
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001
            print("  CRASH in %s: %s %s" % (n, type(e).__name__, str(e)[:200]))
            shutil.rmtree(TMP, ignore_errors=True)
            sys.exit(3)
    shutil.rmtree(TMP, ignore_errors=True)
    if FAILS:
        print("CHECKS FAILED %d of %d" % (len(FAILS), NCHECK[0]))
        sys.exit(1)
    print("CHECKS PASSED %d" % NCHECK[0])


def mutants():
    tot = {}
    for rel, (groups, muts) in MUT.items():
        src = open(os.path.join(ROOT, rel)).read()
        caught = 0
        for what, a, b in muts:
            if os.environ.get("DESK_JUDGE_ONLY") and os.environ["DESK_JUDGE_ONLY"] not in what:
                continue                          # while building: only the planted faults whose name holds the text
            if src.count(a) != 1:
                print("  ANCHOR NOT FOUND ONCE (%s): %s" % (rel, what))
                FAILS.append("anchor " + what)
                continue
            pr = tempfile.mkdtemp(prefix="deskjmut_")
            shutil.copytree(os.path.join(ROOT, "desks"), os.path.join(pr, "desks"))
            with open(os.path.join(pr, rel), "w") as f:
                f.write(src.replace(a, b))
            if rel == "desks/judge_cli.py":
                r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); sys.path.insert(1, %r); "
                                    "import desks.judge_cli as C; print(C.__doc__ is not None); "
                                    "C.main(['--help'])" % (pr, ROOT)], capture_output=True, text=True)
                hit = "score-t008" not in r.stdout or "--today" in r.stdout or "close" in r.stdout
            else:
                r = subprocess.run([sys.executable, os.path.abspath(__file__), "--pkgroot", pr, "--groups",
                                    ",".join(groups)], capture_output=True, text=True, timeout=900)
                hit = r.returncode == 1
                if r.returncode == 3:
                    print("   CRASH (%s): %s: %s" % (rel, what, r.stdout.strip().splitlines()[-1][:200] if r.stdout.strip() else r.stderr[-200:]))
            shutil.rmtree(pr, ignore_errors=True)
            caught += hit
            if not hit:
                print("   NOT CAUGHT (%s): %s" % (rel, what))
        tot[rel] = (caught, sum(1 for m in muts if not os.environ.get("DESK_JUDGE_ONLY")
                                or os.environ["DESK_JUDGE_ONLY"] in m[0]))
        n_run = sum(1 for m in muts if not os.environ.get("DESK_JUDGE_ONLY") or os.environ["DESK_JUDGE_ONLY"] in m[0])
        ok(caught == n_run, "planted faults in %s: %d of %d caught" % (rel, caught, n_run))
    return tot


if __name__ == "__main__":
    if "--groups" in sys.argv:
        run_groups(sys.argv[sys.argv.index("--groups") + 1].split(","))
        sys.exit(0)
    print("1. groups on the real package")
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "--groups", ",".join(GROUPS)], capture_output=True,
                       text=True, timeout=1800)
    print(r.stdout[-4000:])
    if r.returncode != 0:
        print(r.stderr[-2000:])
        print("DESK JUDGE SMOKE FAILED")
        sys.exit(1)
    nmain = int(re.search(r"CHECKS PASSED (\d+)", r.stdout).group(1))
    if "--no-mutants" in sys.argv:
        print("checks: %d" % nmain)
        print("DESK JUDGE SMOKE OK (no planted faults)")
        sys.exit(0)
    print("2. planted faults")
    tot = mutants()
    for rel, (c, n) in tot.items():
        print("   %s: %d of %d caught" % (rel, c, n))
    print("checks: %d (groups) + %d (planted-fault totals); %.0f s" % (nmain, NCHECK[0], time.time() - T0))
    if FAILS:
        print("DESK JUDGE SMOKE FAILED")
        sys.exit(1)
    print("DESK JUDGE SMOKE OK")
