"""Smoke test of the macro book site (gm_site/, gm/CHANGES.md "Site export (descriptive, after the spent holdout)" item 5)
on an INVENTED series (tests/gm_site_mock.py; no real value). Also checks the committed strategy register against the
result reports and the cloud script tools/bbgq/site_series_from_report.py.

Checks:
  build        encrypted build with a test password: files, Worker name, .assetsignore, no plain JSON in data.bin
  decrypt      the data decrypted in Python with the same algorithm (PBKDF2-SHA256 from keyinfo + AES-256-GCM + gzip):
               check blob {"ok": true}; a wrong password fails; every series = the CSV; periods; stats keys
  statistics   by hand: an exact-line case (alpha, beta, Sharpe, worst fall); Newey-West t = gm.stats.nw_alpha_t;
               payload stats = numpy on the design and holdout months; rolling 36-month alpha / beta = numpy polyfit;
               quarters compounded
  refuse       no password -> RefuseUnencrypted (nothing written); CLI prints "MACRO_BOOK_PASSWORD not set - nothing
               published"; --preview writes plain data marked plain
  series       period labels and gaps are refused
  register     every test row's text = its report line; statuses; every shown series has an entry
  report->csv  the cloud script accepts a well-formed report and refuses a STOP, a changed value, a gap
python3 tests/gm_site_smoke.py      (also run from tests/run_tests.py)
"""
import base64
import csv
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [REPO, HERE, os.path.join(REPO, "tools", "bbgq")]

import gm_site_mock as GM  # noqa: E402
from gm_site import build as B  # noqa: E402
from gm_site import paper as PP  # noqa: E402

_BUILD = B.build


def _mock_build(*a, **k):
    """The invented series cannot satisfy the paper's sign-checked text: the mock builds fill it unchecked."""
    k.setdefault("paper_strict", False)
    return _BUILD(*a, **k)


B.build = _mock_build


def decrypt(blob, password, info):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode(info["salt"]), iterations=info["iter"])
    key = kdf.derive(password.encode("utf-8"))
    return json.loads(gzip.decompress(AESGCM(key).decrypt(blob[:12], blob[12:], None)))


def _monitor_contract(check):
    """Check M1: every fragment in the real gm_site/web/monitor/ maps to one of the four monitor pages (both spellings
    of the two renamed pages are read), so no monitor page shows 'being built' while its fragment exists."""
    web = B.MONITOR_WEB
    stems = sorted(f[:-5] for f in os.listdir(web) if f.endswith(".html")) if os.path.isdir(web) else []
    known = {k for v in B.MONITOR_ALT.values() for k in v}
    found = B.monitor_files(web)
    check("gm_site monitor contract: every fragment in gm_site/web/monitor/ is read by a page (%s)" % ", ".join(
          "%s <- %s" % kv for kv in found.items()), all(x in known for x in stems) and
          all(found[k[:-5] if False else key] is not None for key in found if any(
              s_ in stems for s_ in B.MONITOR_ALT[key])), stems)


def _monitor(check, tmp, ser, salt):
    """Monitor pages are composed from gm_site/web/monitor/<key>.html + monitor.js when they exist; the monitor's JSON
    files go into the encrypted payload under 'monitor'; the live files under 'live'."""
    import importlib
    from gm_site import live as LV
    web = os.path.join(tmp, "mweb")
    os.makedirs(web)
    open(os.path.join(web, "situations.html"), "w").write('<div id="sitX">situations fragment</div>')
    open(os.path.join(web, "monitor.js"), "w").write("function renderMonitor(p){ /* test */ }")
    frag, js, page = B.monitor_fragment("situations", "Situations", web)
    frag2, js2, page2 = B.monitor_fragment("time-machine", "Time machine", web)
    frag3, _j3, page3 = B.monitor_fragment("home", "Home", web)
    check("gm_site monitor composition: own fragment + monitor.js when present; 'being built' otherwise; Home falls back "
          "to the strategies page", 'id="sitX"' in frag and "renderMonitor" in js and page == "situations" and
          "being built" in frag2 and js2 == "" and page2 == "time-machine" and page3 == "landing" and
          'id="landCards"' in frag3)
    mdir = os.path.join(tmp, "mjson")
    os.makedirs(mdir)
    json.dump({"a": 1}, open(os.path.join(mdir, "board_now.json"), "w"))
    rp = os.path.join(tmp, "live_returns.csv")
    open(rp, "w").write("month,period,line,ret,status,reason,run_utc,tool\n2026-10,live,book,0.01,official,,t,x\n"
                        "2026-10,live-restated,book,0.02,held, not verified,x,t,x\n".replace("held, not verified",
                                                                                              '"held, not verified"'))
    r = LV.load_returns(rp)
    bad = os.path.join(tmp, "bad.csv")
    open(bad, "w").write("month,line\n")
    try:
        LV.load_returns(bad)
        refused = False
    except LV.LiveError:
        refused = True
    check("gm_site live loader: newest row of each month and line wins; wrong columns refused; monitor JSON read by "
          "file name", r["lines"]["book"]["2026-10"][0] == 0.02 and r["lines"]["book"]["2026-10"][1] ==
          "held, not verified" and refused and LV.load_monitor(mdir) == {"board_now": {"a": 1}} and
          LV.load_monitor(os.path.join(tmp, "none")) is None)


def _visible_text(html):
    """Text of a fragment without <style>, <script>, tags and the month-step buttons (labels, not data)."""
    import re
    h = re.sub(r"<style.*?</style>", " ", html, flags=re.S)
    h = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    h = re.sub(r"<button[^>]*data-vstep[^>]*>.*?</button>", " ", h, flags=re.S)
    return re.sub(r"<[^>]+>", " ", h)


def _views(check, tmp, vhome, out):
    """Site v6 (MONITOR_PROTOCOL part 3, 3.11 step 5): the macro views page."""
    import copy
    import re
    from gm_site import views as VW
    from macro.views import site as SI
    web = os.path.join(os.path.dirname(B.__file__), "web")
    frag = open(os.path.join(web, "views.html"), encoding="utf-8").read()
    js = open(os.path.join(web, "views.js"), encoding="utf-8").read()
    check("gm_site v6: index.html is the macro views page (views fragment + renderViews inlined, page key 'views'), "
          "the navigation names it 'Macro views' and keeps the board as 'Board' (board.html)",
          'data-page="views"' in vhome and 'id="vw-root"' in vhome and "var renderViews" in vhome and
          'data-p="views" aria-current="page">Macro views' in vhome and 'href="board.html" data-p="home">Board' in vhome
          and "/*__MONITOR_JS__*/" not in vhome)
    txt = _visible_text(frag)
    check("gm_site views page: no number typed in the page text (every number comes from the data)",
          not re.search(r"\d", txt), re.findall(r".{20}\d.{20}", txt)[:5])
    low = (txt + " " + js).lower()
    bad = [w for w in VW.FORBIDDEN if w in low]
    check("gm_site views page: none of the words the replay check forbids (winner, best, top, 'most often right', "
          "'does not work', 'proven' ...) in the fragment or its script", not bad, bad)
    if not os.path.exists(VW.VIEWS):
        check("gm_site views data: macro/site_data/views/views.json exists", False)
        return
    v = VW.load(ledger_path=os.path.join(tmp, "no_ledger.csv"))
    rep_ = json.load(open(os.path.join(VW.REPO, v["replay"]["path"])))
    check("gm_site views data: every score, interval, adjusted p, placebo p, label and clean label equals replay.json; "
          "the headline is the no-view sentence; the lean sentence names E1's items", VW.check(v) and
          v["headline"]["text"] == VW.NO_VIEW and "US stocks" in v["lean"]["A"])
    sb = {(L, r["id"]): r for L, rows in v["scoreboard"].items() for r in rows}
    want = {("B", "V08b"): ("p_ahead", "0.052"), ("A", "V13"): ("p_ahead", "0.063"), ("B", "E1"): ("score_second", "-11.4"),
            ("A", "E2"): ("score_second", "-7.8"), ("A", "V13"): ("score_all", "7.5")}
    got = {k: ("%.3f" % sb[k][f]) if f.startswith("p_") else ("%.1f" % sb[k][f]) for k, (f, _w) in want.items()}
    check("gm_site views data: the figures CHECK_VIEWS_RUN job 7 names (V08b B adjusted p 0.052, V13 A 0.063 and +7.5, "
          "E1 B second half -11.4, E2 A second half -7.8)", all(got[k] == w for k, (_f, w) in want.items()), got)
    lab = {(L, i): sb[(L, i)]["label"] for (L, i) in sb}
    check("gm_site views data: labels as job 7 (V15 B too few calls; B1 not tested; V03 A/B and V05a A too few clean "
          "months; V02 B did not hold up; every other tested member undecided; V07 dark since 2025-03)",
          lab[("B", "V15")] == "too few calls" and lab[("A", "B1")] == lab[("B", "B1")] == "not tested" and
          sb[("A", "V03")]["clean_label"] == sb[("B", "V03")]["clean_label"] == sb[("A", "V05a")]["clean_label"] ==
          "too few clean months" and sb[("B", "V02")]["clean_label"] == "did not hold up" and
          all(x == "undecided" for k, x in lab.items() if k[1] not in ("B1", "V15") or k == ("A", "V15")) and
          any(d.get("level") == "A" and d["view"] == "V07" and d["since"] == "2025-03" for d in v["dark"]) and
          any("V07: no stance: source stopped since 2025-03" in f for f in v["flags"]))
    k = len(v["months"]) - 1
    e1 = {L: dict(zip(v["items"][L], v["E1"][L]["stance"][k])) for L in ("A", "B")}
    check("gm_site views data: the forecast table is E1's at the stance month and equals forecast.table recomputed from "
          "the same stances (described line; recorded in replay.json)",
          all(v["forecast"]["levels"][L][it]["6"]["stance_now"] == e1[L][it] for L in e1 for it in e1[L]))
    pp = v["paper"]
    check("gm_site views data: paper portfolio holdings add up to one, the baseline is 60/40, tilts average about one "
          "point and four at most, and the part-2 baseline figure is read from its result file",
          abs(sum(pp["now"]["views"].values()) - 1) < 1e-5 and pp["now"]["baseline"] == {"US": 0.6, "T10": 0.4} and
          round(pp["tilts"]["mean_points"]) == 1 and round(pp["tilts"]["max_points"]) == 4 and
          round(pp["part2_baseline"]["sharpe"], 3) == 0.549 and round(pp["record"]["first"]["baseline"]["sharpe"], 3) ==
          0.525)
    # claims refused when the data disagrees
    bad1 = copy.deepcopy(v)
    bad1["scoreboard"]["A"][0]["score_all"] += 1
    bad2 = copy.deepcopy(v)
    next(r for r in bad2["scoreboard"]["B"] if r["id"] == "V08b")["label"] = "ahead of chance (replay)"
    bad3 = copy.deepcopy(v)
    bad3["flags"] = bad3["flags"][1:]
    bad4 = copy.deepcopy(v)
    bad4["E1"]["A"]["stance"][k] = [0] * len(v["items"]["A"])
    refused = []
    for b in (bad1, bad2, bad3, bad4):
        try:
            VW.check(b)
            refused.append(False)
        except VW.ViewsError:
            refused.append(True)
    try:
        VW._forbidden(["the winner of the replay"])
        refused.append(False)
    except VW.ViewsError:
        refused.append(True)
    check("gm_site views claims: a changed score, a label the replay does not give, a missing 3.10 sentence, an E1 "
          "that disagrees with the forecast table, and a forbidden word all stop the build", all(refused), refused)
    # lean sentence from the data
    lv = VW.lean_sentence(v, "A", [1, 0, 0, -1, -1, 0, 0, 0, 0], 15)
    check("gm_site views lean sentence: names exactly the overweight and underweight items",
          lv == "Across asset classes the views on balance lean overweight US stocks and underweight 7-10 year "
                "Treasuries and 20+ year Treasuries (15 views with a stance)." and
          "do not lean" in VW.lean_sentence(v, "B", [0] * 12, 9), lv)
    # ledger summary read for the page
    lp = os.path.join(tmp, "views_ledger.csv")
    open(lp, "w").write("month,member,level,item,stance,board_hash,appended,window_start,version\n"
                        "2026-11,V01,A,US,0,h,2026-12-10,close of 2026-12-10,monitor-2.0.0\n"
                        "2026-11,V07,A,US,,h,2026-12-10,close of 2026-12-10,monitor-2.0.0\n")
    g = VW.read_ledger(lp)
    check("gm_site views ledger summary: months, append date, rows; an empty stance is 'no stance'",
          g["months"] == ["2026-11"] and g["appended"]["2026-11"] == "2026-12-10" and g["rows"] == 2 and
          g["stances"]["2026-11"][1][3] is None)
    # payload carries the views (preview build of the test series)
    info = json.load(open(os.path.join(out, "data", "keyinfo.json"), encoding="utf-8"))
    D = decrypt(open(os.path.join(out, "data", "data.bin"), "rb").read(), "test-pass", info)
    check("gm_site payload: D.views inside the encrypted payload with the replay's scoreboard and the page parts",
          D.get("views") and set(D["views"]["scoreboard"]) == {"A", "B"} and D["views"]["lean"]["A"] and
          D["views"]["readings"]["lines"] and D["views"]["fwd"]["A"]["12"]["M"])
    check("macro.views.site: plain words for every branch of every sub-rule", bool(SI.plain_words()))


def _risk2_render(check, js):
    """Checker SHOULD 3 (plant S5): risk2Block rendered in node with invented data; its worst month and worst fall and
    the frozen book's, over the same months (saved series 2011-01..2026-09 + live rows; returns before interest on
    cash), recomputed here by hand."""
    import shutil as _sh
    import subprocess
    import numpy as np
    node = _sh.which("node")
    if node is None:
        check("gm_site risk2 render: node is needed for the render check (not found)", False)
        return
    rng = np.random.default_rng(11)
    months = ["%d-%02d" % (y, m) for y in range(2011, 2027) for m in range(1, 13) if "%d-%02d" % (y, m) <= "2026-09"]
    book = [round(float(x), 5) for x in rng.normal(0.003, 0.02, len(months))]
    r2 = [round(float(x), 5) for x in rng.normal(0.003, 0.03, len(months))]
    live = ["2026-10", "2026-11", "2027-01"]
    lbook = [0.012, -0.071, 0.004]
    lr2 = [0.015, -0.093, None]
    D = {"months": months, "series": {"cash": [0.001] * len(months), "book": book},
         "periods": [{"key": "holdout", "from": "2011-01", "to": "2026-09"}],
         "live": {"risk": {"months": months, "net": book, "label": "L", "note": "N", "live_first": "2027-01"},
                  "risk2": {"months": months, "net": r2, "label": "LABEL-B", "note": "NOTE-9", "live_first": "2027-01",
                            "result": {"dsr": -0.044, "lb95": -0.118, "margin": -0.10}},
                  "returns": {"months": live, "lines": {
                      "book": {m: [v, "official", ""] for m, v in zip(live, lbook)},
                      "cash": {m: [0.001, "official", ""] for m in live},
                      "risk2": {m: [v, "official", "", "before the rules were written" if m < "2027-01" else "live"]
                                for m, v in zip(live, lr2)}}}}}
    tmp = tempfile.mkdtemp()
    dp = os.path.join(tmp, "d.json")
    json.dump(D, open(dp, "w"))
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([node, os.path.join(here, "gm_site_risk2_render.js"),
                        os.path.join(os.path.dirname(B.__file__), "web", "strategy.js"), dp],
                       capture_output=True, text=True)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        check("gm_site risk2 render: node ran the block", False, (r.stdout + r.stderr)[-300:])
        return
    pairs = [(a, b) for a, b in zip(r2 + lr2, book + lbook) if a is not None and b is not None]

    def fall(a):
        lvl = pk = 1.0
        w = 0.0
        for x in a:
            lvl *= 1 + x
            pk = max(pk, lvl)
            w = min(w, lvl / pk - 1)
        return w

    def sp(x):
        return ("+" if x >= 0 else "") + "%.1f%%" % (100 * x)
    mine, bk = [p[0] for p in pairs], [p[1] for p in pairs]
    want_b = ["Macro book", sp(min(bk)), sp(fall(bk))]
    want_r = ["Risk rules, second version (shadow line)", sp(min(mine)), sp(fall(mine))]
    check("gm_site risk2 render (node, invented data): worst month and worst fall of the frozen book and of 'risk2' "
          "over the same months (%d: the saved series, then the live months both have) equal the values computed by "
          "hand; label and figures shown; no NaN" % len(pairs),
          r.returncode == 0 and not got["nan"] and got["rows"][-2:] == [want_b, want_r] and "LABEL-B" in got["html"]
          and "\u22120.044" in got["html"] and "\u22120.118" in got["html"] and min(mine) != min(bk),
          (got["rows"][-2:], want_b, want_r))


def _risk_line(check):
    """The eleventh line 'risk' on the book page (risk candidate ADDENDUM d): its saved series in D.live.risk with the
    label and the sentence; words the page must not use."""
    from gm_site import live as LV
    k = LV.load_risk()
    js = open(os.path.join(os.path.dirname(B.__file__), "web", "strategy.js"), encoding="utf-8").read()
    i = js.index("function riskBlock")
    blk = js[i:js.index("/* ---- one chart", i)].lower()
    check("gm_site risk line: the saved series 2011-01..2026-09 is loaded with its sha256, label and sentence exactly as "
          "registered; a changed sha256 gives none",
          k is not None and len(k["net"]) == 189 and k["months"][0] == "2011-01" and k["months"][-1] == "2026-09" and
          k["label"] == "shadow: lowered the 1975-2010 Sharpe by more than the 0.10 margin" and
          k["note"] == "Rules written in December 2026 after seeing 1975-2026; these months are not a test." and
          k["live_first"] == "2027-01" and LV.load_risk(want="0" * 64) is None)
    check("gm_site risk line: shown on the book page only, with the label and sentence from the data; none of the words "
          "'tested', 'safer', 'improved', 'did what they are for'; no weekly estimate column",
          'key === "book" ? riskBlock()' in js and "k.label" in blk and "k.note" in blk and
          not any(w in blk for w in ("tested", "safer", "improved", "did what")) and "week" not in blk)
    # the twelfth line 'risk2' (gm/CHANGES.md risk2 entry, consequence 8e and item 9; RESULT (e))
    import re
    k2 = LV.load_risk2()
    txt = re.sub(r"\s+", " ", open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(B.__file__))), "gm", "CHANGES.md"), encoding="utf-8").read())
    e = txt[txt.index("## risk version gm-3.1.0-risk2"):][:40000]
    lab = re.search(r'e\. RISK holds and RETURN does not .*?label B: "(.*?)" The user is told', e).group(1)
    note = re.search(r'under the sentence "(.*?)"; its worst month', e).group(1)
    res_c = e[e.index("RESULT (c)"):e.index("RESULT (d)")]
    m = re.search(r"RETURN n 432, dSR (-?[0-9.]+), lb95 (-?[0-9.]+), p [0-9.]+: DOES NOT HOLD", res_c)
    check("gm_site risk2 line: the saved series 2011-01..2026-09 is loaded with its sha256 40d3bab1..., label B and the "
          "sentence of item 9 word for word as registered; the two figures shown beside the label are RESULT (c)'s "
          "(rounded to 3 decimals); a changed sha256 gives none",
          k2 is not None and len(k2["net"]) == 189 and k2["months"][0] == "2011-01" and k2["months"][-1] == "2026-09"
          and k2["label"] == lab and k2["note"] == note and k2["live_first"] == "2027-01" and m is not None and
          k2["result"]["dsr"] == round(float(m.group(1)), 3) and k2["result"]["lb95"] == round(float(m.group(2)), 3)
          and k2["result"]["margin"] == -0.10 and LV.load_risk2(want="0" * 64) is None and
          k2["sha256"].startswith("40d3bab146d39a4d"))
    i2 = js.index("function risk2Block")
    blk2 = js[i2:js.index("/* ---- one chart", i2)].lower()
    check("gm_site risk2 line: shown on the book page only, after the 'risk' block and only when the 'risk' block has "
          "data (never alone); label, sentence and figures from the data; worst month and worst fall beside the "
          "frozen book's; the two-tries rule; none of the words 'tested', 'safer', 'improved', 'did what', 'week'; "
          "no 1975-2010 range or Sharpe word in the code",
          'key === "book" ? riskBlock() + risk2Block() : ""' in js and "!(d.live && d.live.risk)" in blk2 and
          "k.label" in blk2 and "k.note" in blk2 and "r.dsr" in blk2 and "r.lb95" in blk2 and "worst month" in blk2
          and "worst fall" in blk2 and "lname.book" in blk2 and "two tries" in blk2 and
          not any(w in blk2 for w in ("tested", "safer", "improved", "did what", "week", "1975", "sharpe")) and
          LV.LINE_KEYS[-2:] == ("risk", "risk2"))
    m6 = ("What the label means: the measured difference in return per unit of risk was ${f3(R.dsr)}; our rule asks "
          "for the cautious lower bound of that difference to stay above ${f2(R.margin)}, and it was ${f3(R.lb95)}. Its "
          "two risk checks (a smaller largest loss from any one market, fewer months cut by the borrowing limit) only "
          "show that the rules work as built; they are not evidence.</p>")
    check("gm_site risk2 line (referee M6): label B shown first, then the one sentence in its registered form (the "
          "three figures of RESULT (c) only, the checks named as checks of the build); no other 1975-2010 number "
          "(no 1.429 / 1.385, no 95%, no era figure)", m6 in js and js.index("esc(K.label)", i2) < js.index(m6, i2)
          and not any(x in blk2 for x in ("1.429", "1.385", "95%", "1.228", "1.494", "better")))
    _risk2_render(check, js)
    rp2 = os.path.join(tempfile.mkdtemp(), "live_returns.csv")
    open(rp2, "w").write("month,period,line,ret,status,reason,run_utc,tool\n"
                         "2026-11,live,book,0.01,official,,t,x\n"
                         "2026-11,before the rules were written,risk2,0.02,official,,t,x\n"
                         "2027-01,live,risk2,0.03,official,,t,x\n")
    r2 = LV.load_returns(rp2)
    check("gm_site risk2 line: the live loader accepts 'risk2' rows and keeps their period word (a ledger without "
          "'risk2' rows is the case the build tests above)",
          r2["lines"]["risk2"]["2026-11"][3] == "before the rules were written" and
          r2["lines"]["risk2"]["2027-01"][3] == "live" and len(r2["lines"]["book"]["2026-11"]) == 3)


def run(check):
    tmp = tempfile.mkdtemp(prefix="gm_site_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def monitor_ok(html, mon, web=None):
    """Monitor pages: the placeholder state while gm_site/web/monitor/<key>.html does not exist, else the monitor's own
    fragment (its #mon-root) with monitor.js inlined (renderMonitor) - the monitor track writes those files."""
    web = web or os.path.join(os.path.dirname(B.__file__), "web", "monitor")
    pages = {"home": html, **{k: v for k, v in mon.items()}}
    for key, h in pages.items():
        if os.path.exists(os.path.join(web, key + ".html")):
            if 'id="mon-root" data-mon="%s"' % key not in h or "var renderMonitor" not in h or 'data-page="%s"' % key not in h:
                return False
        elif key == "home":
            if 'data-page="landing"' not in h or 'id="landCards"' not in h:
                return False
        elif "This page is being built." not in h:
            return False
    return True


def _run(check, tmp):
    ser = GM.write(os.path.join(tmp, "series.csv"), live=4)
    salt = os.path.join(tmp, "salt.json")
    out = os.path.join(tmp, "site")
    empty_mon = os.path.join(tmp, "no_monitor")        # check M2: the v5 checks build without the monitor's fragments
    os.makedirs(empty_mon)
    B.build("test-pass", out_dir=out, series_path=ser, salt_path=salt, log=lambda x: None, built="test",
            preview=True, monitor_web=empty_mon)          # the mock is not the PC export: only a preview may build it (encrypted here)
    files = sorted(os.path.relpath(os.path.join(dp, f), out) for dp, _d, fs in os.walk(out) for f in fs)
    wr = open(os.path.join(out, "wrangler.jsonc"), encoding="utf-8").read()
    wj = json.loads(wr[wr.index("{"):])
    blob = open(os.path.join(out, "data", "data.bin"), "rb").read()
    check("gm_site build (v5): strategy pages book/trend/carry/value/econ/watch, monitor pages index/situations/"
          "time-machine/track-record, portfolio.html (forwards to book.html), episodes.html, record.html, data.bin, "
          "keyinfo.json, wrangler.jsonc (Worker macro-book, static assets), .assetsignore, _headers, robots.txt; data.bin "
          "is not gzip / JSON in the clear",
          files == sorted(["index.html", "board.html", "book.html", "trend.html", "carry.html", "value.html", "econ.html", "watch.html",
                           "situations.html", "time-machine.html", "track-record.html", "portfolio.html",
                           "episodes.html", "record.html", "data/data.bin", "data/keyinfo.json", "wrangler.jsonc",
                           ".assetsignore", "_headers", "robots.txt"]) and wj["name"] == "macro-book" and
          wj["assets"]["directory"] == "./" and "wrangler.jsonc" in open(os.path.join(out, ".assetsignore")).read()
          and blob[:2] != b"\x1f\x8b" and b"book" not in blob, files)
    html = open(os.path.join(out, "board.html"), encoding="utf-8").read()     # site v6: the monitor's home is board.html
    vhome = open(os.path.join(out, "index.html"), encoding="utf-8").read()   # site v6: index.html = the macro views page
    rec = open(os.path.join(out, "record.html"), encoding="utf-8").read()
    epi = open(os.path.join(out, "episodes.html"), encoding="utf-8").read()
    v4 = {n: open(os.path.join(out, n + ".html"), encoding="utf-8").read() for n in ("book", "trend", "carry", "value",
                                                                                   "econ", "watch")}
    mon = {n: open(os.path.join(out, n + ".html"), encoding="utf-8").read() for n in ("situations", "time-machine",
                                                                                    "track-record")}
    port = open(os.path.join(out, "portfolio.html"), encoding="utf-8").read()
    check("gm_site v5 pages: one screen per strategy with the write-up collapsed under it; Home = the short strategies "
          "page until the monitor's home exists; the other monitor pages say 'being built'; each page self-contained "
          "with its page marker and the shared scripts; no placeholder left; no fund names in the strategy script",
          all('data-page="strategy" data-rule="%s"' % n in v4[n] and '<details class="more" id="more">' in v4[n]
              for n in v4) and 'id="page"' in v4["trend"] and 'id="nowCard"' in v4["book"] and
          'id="watchMore"' in v4["watch"] and monitor_ok(html, mon, empty_mon) and 'url=book.html' in port and
          all("<!--PAGE-->" not in h and "<!--MORE-->" not in h and "__PAGE" not in h and "__RULE__" not in h and
              "/*__PAGES_JS__*/" not in h and "/*__MONITOR_JS__*/" not in h and "__TITLE__" not in h and
              "function renderRule()" in h and "function renderStrategy(" in h
              for h in list(v4.values()) + [html] + list(mon.values())) and
          "Hold it with" not in v4["trend"] and "Not built for funds." in v4["trend"])
    check("gm_site pages: no external script, stylesheet, font or image in any page; build stamp set; titles; the "
          "pages link to the record and the record back",
          all("<script src" not in h and "<link" not in h and "__BUILD__" not in h and "http://" not in
              h.replace("http://www.w3.org/2000/svg", "") and "https://" not in h
              for h in (html, rec, epi) + tuple(v4.values()) + tuple(mon.values())) and
          "<title>The Macro Book</title>" in html and "<title>Macro Book: Technical Record</title>" in rec and
          "<title>The Macro Book: Episodes</title>" in epi and 'href="record.html"' in html and
          'href="episodes.html"' in html and 'href="./"' in rec and 'href="./"' in epi and
          all('href="%s"' % h in html for h in ("situations.html", "time-machine.html", "track-record.html", "book.html",
                                                "watch.html")))
    out2 = os.path.join(tmp, "site_real_monitor")          # the same build with the real gm_site/web/monitor/
    B.build("test-pass", out_dir=out2, series_path=ser, salt_path=salt, log=lambda x: None, built="test", preview=True)
    rd = lambda n: open(os.path.join(out2, n + ".html"), encoding="utf-8").read()  # noqa: E731
    check("gm_site monitor pages with the real monitor folder: its fragments where they exist, placeholders elsewhere",
          monitor_ok(rd("board"), {k: rd(k) for k in ("situations", "time-machine", "track-record")}))
    _monitor(check, tmp, ser, salt)
    _monitor_contract(check)
    _views(check, tmp, vhome, out)
    _risk_line(check)
    info = json.load(open(os.path.join(out, "data", "keyinfo.json"), encoding="utf-8"))
    chk = decrypt(base64.b64decode(info["check"]), "test-pass", info)
    D = decrypt(blob, "test-pass", info)
    try:
        decrypt(blob, "wrong-pass", info)
        wrong = False
    except Exception:  # noqa: BLE001 (InvalidTag)
        wrong = True
    check("gm_site decrypt: PBKDF2-SHA256 250,000 + AES-256-GCM + gzip as qs.portal.Sealer; check blob ok; a wrong "
          "password fails", info.get("iter") == 250000 and info.get("kdf") == "PBKDF2-SHA256" and
          info.get("cipher") == "AES-256-GCM" and chk == {"ok": True} and wrong and not info.get("plain"), info)

    s = B.load_series(ser)
    same = all(D["series"][c] == s[c] for c in B.COLS) and D["months"] == s["months"] and D["period"] == s["period"]
    keys = [p["key"] for p in D["periods"]]
    check("gm_site payload: every series = the CSV; months, periods; periods design / holdout / live + five eras; stats "
          "for 11 shown series x every period; rolling arrays; quarters; register",
          same and keys == ["design", "holdout", "live", "era 1975-89", "era 1990-2010", "era 2011-15", "era 2016-20",
                            "era 2021-26"] and set(D["stats"]) == set(B.SHOWN) and
          all(set(D["stats"][c]) == set(keys) for c in B.SHOWN) and
          all(len(D["rolling"][c]["alpha"]) == len(s["months"]) for c in B.SHOWN) and
          D["meta"]["live_months"] == 4 and D["meta"]["holdout_end"] == "2026-09" and
          len(D["strategies"]) == 20, keys)

    # ---- statistics by hand
    x = [0.01, -0.02, 0.03, 0.0, 0.015, -0.01, 0.02, 0.005, -0.03, 0.04, 0.01, -0.005, 0.02, 0.0]
    y = [0.001 + 0.5 * v for v in x]
    b = B.block(y, x)
    v = np.array(y)
    idx = np.concatenate([[1.0], np.cumprod(1 + v)])
    check("gm_site statistics by hand (exact line y = 0.001 + 0.5 x, 14 months): alpha 1.2%/yr, beta 0.5, correlation "
          "1, Sharpe, return, volatility, worst fall from 1; no t under 36 months",
          abs(b["alpha"] - 0.012) < 1e-12 and abs(b["beta"] - 0.5) < 1e-12 and abs(b["corr"] - 1) < 1e-12 and
          abs(b["sharpe"] - v.mean() / v.std(ddof=1) * np.sqrt(12)) < 1e-12 and abs(b["ann"] - 12 * v.mean()) < 1e-12
          and abs(b["vol"] - v.std(ddof=1) * np.sqrt(12)) < 1e-12 and
          abs(b["maxdd"] - (idx / np.maximum.accumulate(idx) - 1).min()) < 1e-12 and b["alpha_t"] is None, b)
    check("gm_site worst fall counts the start as a peak (first month -5%: -5%)", abs(B.worst_fall([-0.05, 0.1]) + 0.05)
          < 1e-12)
    from gm import stats as ST
    rng = np.random.default_rng(4)
    mx = rng.normal(0.005, 0.04, 120)
    my = 0.002 + 0.3 * mx + rng.normal(0, 0.02, 120)
    a_, b_, t_ = B.ols(list(my), list(mx))
    tw = ST.nw_alpha_t(pd.Series(my), pd.Series(mx), lags=6)
    bb = np.polyfit(mx, my, 1)
    check("gm_site Newey-West t of alpha (6 lags) = gm.stats.nw_alpha_t; alpha / beta = numpy polyfit",
          abs(t_ - tw) < 1e-9 and abs(b_ - bb[0]) < 1e-12 and abs(a_ - bb[1]) < 1e-12, (t_, tw))
    df = pd.read_csv(ser, dtype={"month": str})
    ok_stats = True
    for c in ("book", "value", "c4r1"):
        for key, a, z in (("design", "1975-01", "2010-12"), ("holdout", "2011-01", "2026-09")):
            w = df[(df.month >= a) & (df.month <= z)]
            r, m = w[c].to_numpy(float), w["spx"].to_numpy(float)
            ok_m = ~np.isnan(r)
            st = D["stats"][c][key]
            rr = r[ok_m]
            fit = np.polyfit(m[ok_m], rr, 1)
            ok_stats &= st["n"] == len(rr) and abs(st["sharpe"] - rr.mean() / rr.std(ddof=1) * np.sqrt(12)) < 1e-9 and \
                abs(st["alpha"] - 12 * fit[1]) < 1e-9 and abs(st["beta"] - fit[0]) < 1e-9 and \
                abs(st["corr"] - np.corrcoef(m[ok_m], rr)[0, 1]) < 1e-9 and \
                abs(st["alpha_t"] - ST.nw_alpha_t(pd.Series(rr), pd.Series(m[ok_m]), lags=6)) < 1e-6
    check("gm_site payload statistics = numpy over the design and holdout months (book, value with its late start, "
          "card 4 R1): months, Sharpe, alpha, beta, correlation, Newey-West t", ok_stats)
    i = s["months"].index("2015-06")
    yy = np.array(s["book"][i - 35:i + 1])
    xx = np.array(s["spx"][i - 35:i + 1])
    f = np.polyfit(xx, yy, 1)
    ra, rb = D["rolling"]["book"]["alpha"], D["rolling"]["book"]["beta"]
    j0 = s["months"].index("1982-04")
    check("gm_site rolling 36-month alpha (x12) and beta = numpy polyfit at 2015-06; none before 36 months of data "
          "(value starts 1982-04)",
          abs(ra[i] - 12 * f[1]) < 1e-9 and abs(rb[i] - f[0]) < 1e-9 and ra[34] is None and ra[35] is not None and
          D["rolling"]["value"]["alpha"][j0 + 34] is None and D["rolling"]["value"]["alpha"][j0 + 35] is not None)
    q = [z for z in D["quarters"] if z["q"] == "2022Q1"][0]
    w = df[(df.month >= "2022-01") & (df.month <= "2022-03")]
    check("gm_site quarters: 2011Q1 first, compounded, complete flags; live quarters labelled",
          D["quarters"][0]["q"] == "2011Q1" and abs(q["book"] - (np.prod(1 + w.book.to_numpy()) - 1)) < 1e-12 and
          q["complete"] and D["quarters"][-1]["period"] == "live" and not D["quarters"][-1]["complete"] and
          len(D["quarters"]) == 65, (len(D["quarters"]), D["quarters"][-1]))

    # ---- refuse unencrypted
    out2 = os.path.join(tmp, "site2")
    try:
        B.build("", out_dir=out2, series_path=ser, salt_path=salt, log=lambda x: None)
        ref = False
    except B.RefuseUnencrypted:
        ref = True
    env = dict(os.environ)
    env.pop("MACRO_BOOK_PASSWORD", None)
    env["PYTHONPATH"] = REPO
    r = subprocess.run([sys.executable, "-m", "gm_site", "--out", out2], cwd=REPO, capture_output=True, text=True,
                       env=env, timeout=300)
    cli_ok = (("MACRO_BOOK_PASSWORD not set - nothing published" in r.stdout or "series.csv not found" in r.stdout)
              and r.returncode == 0 and not os.path.exists(out2))
    B.build("", out_dir=out2, series_path=ser, salt_path=os.path.join(tmp, "salt2.json"), preview=True,
            log=lambda x: None)
    pinfo = json.load(open(os.path.join(out2, "data", "keyinfo.json")))
    pdat = json.loads(gzip.decompress(open(os.path.join(out2, "data", "data.bin"), "rb").read()))
    check("gm_site refuses to write unencrypted data without a password (function and CLI, nothing written, exit 0); "
          "--preview writes plain data marked plain and creates no salt",
          ref and cli_ok and pinfo["plain"] is True and pdat["months"] == s["months"] and
          not os.path.exists(os.path.join(tmp, "salt2.json")), (r.stdout[-200:], r.returncode))

    # ---- publish check (CHECK_SITE P1): only the PC job's real export builds outside preview
    def fake_report(rows_, path, tamper=None):
        sl_ = ["SERIES|" + "|".join(r_) for r_ in rows_]
        body = list(sl_)
        if tamper is not None:
            p_ = sl_[tamper].split("|")
            p_[3] = "%.8f" % (float(p_[3]) + 0.01)
            body[tamper] = "|".join(p_)
        rep_ = ["=== gm_site_export_v1 ===", "PASS SITE EXPORT GATES | all", "--- SITE EXPORT",
                "SERIES HEADER|month|period|" + "|".join(B.COLS)] + body + [
            "SERIES SHA %s | lines %d" % (hashlib.sha256("\n".join(body).encode()).hexdigest(), len(body)),
            "SITE EXPORT JOB DONE"]
        open(path, "w", encoding="utf-8").write("\r\n".join(rep_) + "\r\n")
        return path
    ser0 = GM.write(os.path.join(tmp, "series0.csv"), live=0)
    rows0 = [r_ for r_ in list(csv.reader(open(ser0, encoding="utf-8")))[1:] if r_]
    rep_ok = fake_report(rows0, os.path.join(tmp, "rep_ok.txt"))
    rep_bad = fake_report(rows0, os.path.join(tmp, "rep_bad.txt"), tamper=500)
    short = os.path.join(tmp, "short.csv")
    with open(short, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(list(csv.reader(open(ser0, encoding="utf-8")))[:-12])
    refused = {}
    for lab, sp, rp in (("mock with live rows", ser, rep_ok), ("no committed report", ser0, os.path.join(tmp, "none.txt")),
                        ("report differs", ser0, rep_bad), ("short series", short, fake_report(rows0[:-12], os.path.join(
                            tmp, "rep_short.txt"))), ("mock without report", ser0, B.REPORT if not os.path.exists(
                                B.REPORT) else os.path.join(tmp, "none.txt"))):
        try:
            B.build("test-pass", out_dir=os.path.join(tmp, "pub"), series_path=sp, salt_path=salt, log=lambda x: None,
                    report_path=rp)
            refused[lab] = False
        except B.SeriesError:
            refused[lab] = True
    okb = B.build("test-pass", out_dir=os.path.join(tmp, "pub"), series_path=ser0, salt_path=salt, log=lambda x: None,
                  report_path=rep_ok)
    check("gm_site publish check: outside preview the mock CSV is refused (live rows, no committed report, a report "
          "whose SERIES lines differ, a short series); a CSV equal cell for cell to a well-formed report builds; the "
          "meta hash is of the series actually passed",
          all(refused.values()) and okb["meta"]["months"] == 621 and
          okb["meta"]["series_sha256"] == hashlib.sha256(open(ser0, "rb").read()).hexdigest(), refused)

    # ---- site v2: the paper (gm/CHANGES.md "Site v2"), on the REAL committed files
    REG = [("1979-10", "1982-08"), ("1987-08", "1987-12"), ("1990-07", "1991-03"), ("1992-06", "1993-03"),
           ("1994-01", "1994-12"), ("1997-07", "1998-12"), ("2000-03", "2003-03"), ("2007-07", "2009-03"),
           ("2011-05", "2012-07"), ("2014-06", "2016-02"), ("2016-03", "2019-12"), ("2020-01", "2020-12"),
           ("2021-06", "2022-12"), ("2023-01", "2026-09")]
    FEAT = ["volcker", "crash87", "dotcom", "gfc", "covid", "inflation22"]
    if os.path.exists(B.SERIES) and os.path.exists(PP.EPISODES):
        rs = B.load_series(B.SERIES)
        macro, pos, pp = PP.build(rs)
        eps = pp["episodes"]
        texts = [e[k] for e in eps for k in ("one", "happening", "saw", "held", "result") if e[k]] + list(
            pp["examples"].values())
        ok_ret = True
        for e in eps:
            i0, i1 = rs["months"].index(e["start"]), rs["months"].index(e["end"])
            for c in ("book", "spx"):
                ok_ret &= abs(e[c] - (np.prod(1 + np.array(rs[c][i0:i1 + 1])) - 1)) < 1e-12
        check("paper: the 14 registered episodes with their registered dates, none dropped, six featured; every token "
              "filled; every position claim holds; episode returns = compounded monthly returns",
              [(e["start"], e["end"]) for e in eps] == REG and [e["id"] for e in eps if e["featured"]] == FEAT and
              len({e["id"] for e in eps}) == 14 and not any("{" in t or "}" in t for t in texts) and
              pp["claim_failures"] == [] and ok_ret and
              rs["months"][int(np.argmin(rs["book"]))] == "1987-10",       # "its worst month in fifty years" (text)
              [t for t in texts if "{" in t][:2])
        spec = json.load(open(PP.EPISODES, encoding="utf-8"))
        raised = []
        for mut in ("sign", "claim", "held"):
            sp2 = json.loads(json.dumps(spec))
            g = [e for e in sp2["episodes"] if e["id"] == "gfc"][0]
            if mut == "sign":
                g["result"] = "The book lost {loss.book}."                       # it gained
            elif mut == "claim":
                g["claims"] = [{"cls": "eq", "sign": 1, "from": "2008-02", "to": "2009-03", "share": 0.85}]
            else:
                c = [e for e in sp2["episodes"] if e["id"] == "covid"][0]
                if PP.held_rows(pos, c["start"], c["end"]) is None:
                    c["held"] = "Short everything."                                # text without positions
                else:
                    c["claims"] = [{"cls": "eq", "sign": 1, "from": "2030-01", "to": "2030-02", "share": 1.0}]
            pth = os.path.join(tmp, "ep_%s.json" % mut)
            json.dump(sp2, open(pth, "w", encoding="utf-8"))
            try:
                PP.build(rs, episodes_path=pth)
                raised.append(False)
            except PP.PaperError:
                raised.append(True)
        check("paper refuses: a verb with the wrong sign, a position claim the data contradicts, a 'held' text or claim "
              "on months without positions", all(raised), raised)
        i = pos["months"].index("1987-09")
        hr = PP.held_rows(pos, "1987-10", "1987-10")
        mm = macro["months"]
        check("paper data: positions held in a month are those set at the month-end before; macro.csv = 633 "
              "contiguous months 1974-01..2026-09; every top position has a readable name",
              hr == [i] and mm[0] == "1974-01" and mm[-1] == "2026-09" and len(mm) == 633 and
              all(PP.prev_month(b) == a for a, b in zip(mm, mm[1:])) and
              all(k in PP.MARKETS for t in pos["top"] for k, _ in t), (hr, i))
        # contributions (PC export only): planted on a copy of the positions file so that they add up to the book
        prow = [r_ for r_ in csv.reader(open(PP.POSITIONS, encoding="utf-8")) if r_ and not r_[0].startswith("#")]
        hx = {k: i for i, k in enumerate(prow[0])}
        nb = dict(zip(rs["months"], rs["book"]))
        for r_ in prow[1:]:
            if r_[0] in nb:
                g_ = nb[r_[0]] + 0.001
                for k, v in (("p_trend", 0.6 * g_), ("p_carry", 0.25 * g_), ("p_value", 0.05 * g_), ("p_econ", 0.1 * g_),
                             ("caps", 0.0), ("costs", 0.001), ("c_eq", 0.3 * g_), ("c_bd", 0.4 * g_), ("c_fx", 0.2 * g_),
                             ("c_cm", 0.1 * g_)):
                    r_[hx[k]] = "%.6f" % v
        pth = os.path.join(tmp, "pos_contrib.csv")
        csv.writer(open(pth, "w", newline="", encoding="utf-8"), lineterminator="\n").writerows(prow)
        spec0 = json.load(open(PP.EPISODES, encoding="utf-8"))          # the planted figures are not the real ones:
        for e_ in spec0["episodes"]:                                   # the text's claims about sources are left out
            e_.pop("source_claims", None)
        epn = os.path.join(tmp, "ep_nosrc.json")
        json.dump(spec0, open(epn, "w", encoding="utf-8"))
        _m, pos2, pp2 = PP.build(rs, positions_path=pth, episodes_path=epn)
        g = [e for e in pp2["episodes"] if e["id"] == "gfc"][0]["sources"]
        i0, i1 = rs["months"].index("2007-07"), rs["months"].index("2009-03")
        want = sum(0.6 * (v + 0.001) for v in rs["book"][i0:i1 + 1])
        prow[1 + [r_[0] for r_ in prow[1:]].index("2008-10")][hx["p_trend"]] = "0.500000"
        csv.writer(open(pth, "w", newline="", encoding="utf-8"), lineterminator="\n").writerows(prow)
        try:
            PP.build(rs, positions_path=pth, episodes_path=epn)
            off = False
        except PP.PaperError:
            off = True
        spec1 = json.load(open(PP.EPISODES, encoding="utf-8"))
        g1 = [e_ for e_ in spec1["episodes"] if e_["id"] == "gfc"][0]
        g1["source_claims"] = [{"by": "class", "key": "eq", "sign": -1}]      # short stocks earned in 2008: a false claim
        eps1 = os.path.join(tmp, "ep_src.json")
        json.dump(spec1, open(eps1, "w", encoding="utf-8"))
        try:
            PP.build(rs, episodes_path=eps1)
            srcbad = pos["contrib"] is None and False
        except PP.PaperError:
            srcbad = True
        check("paper: episode sources (PC export) = the monthly contributions added over the episode, by rule and by "
              "type of market, by hand; none without contributions on file (interim); refused when they do not add up "
              "to the book's monthly returns, and when the text makes a false claim about a source",
              pos2["source"] == "pc" and g is not None and abs(g["by_part"]["trend"] - want) < 1e-4 and
              abs(sum(g["by_class"].values()) - sum(g["by_part"].values())) < 1e-4 and g["check"] < 1e-4 and off and
              srcbad and (pos["contrib"] is not None or all(e["sources"] is None for e in eps)), g)
        wq = B.worst_quarters(rs)
        q = pd.DataFrame({"m": rs["months"], "b": rs["book"], "s": rs["spx"]})
        q["q"] = q["m"].str[:4] + " Q" + ((q["m"].str[5:7].astype(int) - 1) // 3 + 1).astype(str)
        gq = q.groupby("q").agg(b=("b", lambda v: np.prod(1 + v) - 1), s=("s", lambda v: np.prod(1 + v) - 1),
                                n=("b", "size"))
        gq = gq[gq["n"] == 3].sort_values("s")
        check("paper: the S&P's ten worst quarters and the book's return in each = pandas; the counts of falling "
              "quarters",
              [r["q"] for r in wq["rows"]] == list(gq.index[:10]) and
              all(abs(r["book"] - gq.loc[r["q"], "b"]) < 1e-12 and abs(r["spx"] - gq.loc[r["q"], "s"]) < 1e-12
                  for r in wq["rows"]) and wq["spx_down"] == int((gq["s"] < 0).sum()) and
              wq["book_up_when_down"] == int(((gq["s"] < 0) & (gq["b"] > 0)).sum()), wq["rows"][:2])
    # ---- site v3: the per-rule view (gm_site/rules.py)
    from gm_site import rules as RU
    posr = PP.load_positions()
    if posr is not None and posr.get("contrib") is not None:
        sc = RU.scales(posr)
        i0, i1 = posr["months"].index("1975-01"), posr["months"].index("2026-09")
        vt = np.array(posr["contrib"]["p_trend"][i0:i1 + 1], dtype=float)
        check("rules: one constant per rule; the rule's contribution times it has a volatility of 10% a year over "
              "1975-01..2026-09 (numpy by hand); the months are fixed, so later live rows cannot move it",
              set(sc) == set(RU.RULES) and abs(np.std(vt * sc["trend"], ddof=1) * np.sqrt(12) - 0.10) < 1e-12 and
              all(abs(np.std(np.array(posr["contrib"]["p_%s" % r][i0:i1 + 1], dtype=float) * sc[r], ddof=1) *
                      np.sqrt(12) - 0.10) < 1e-12 for r in RU.RULES), sc)
        # a per-market file built from the positions file itself: two markets per type, the class sums split 30 / 70
        mk = [("eq_us_spx", "eq", "US"), ("eq_jp_nikkei", "eq", "JP"), ("bd_us_10y", "bd", "US"),
              ("bd_de_10y", "bd", "DE"), ("fx_eur", "fx", "DE-US"), ("fx_jpy", "fx", "JP-US"), ("cm_wti", "cm", "US+DE"),
              ("cm_gold", "cm", "US+DE")]
        hdr = ["month", "period", "market", "book", "trend", "carry", "value", "econ", "s_trend", "s_carry", "s_value",
               "s_econ", "r1", "r3", "r12", "carry_m", "carry_rank", "value_m", "value_rank", "infl", "trade",
               "monetary", "risk", "flags"]
        lines = []
        for j in range(i1 - 5, i1 + 1):
            for q, (key, typ, _c) in enumerate(mk):
                w = 0.3 if q % 2 == 0 else 0.7
                vals = {f: (posr["x"]["%s_%s" % (typ, "net" if f == "book" else f)][j] or 0.0) * w
                        for f in RU.POS_FIELDS}
                lines.append([posr["months"][j], "holdout", key] + ["%.4f" % vals[f] for f in RU.POS_FIELDS] +
                             ["", "", "", "", "0.01", "-0.02", "0.05", "0.012", "3/13", "", "", "0.5", "-0.25", "",
                              "1.0", "vendor_return+vendor_risk" if key == "cm_gold" else ""])
        dpth, mpth = os.path.join(tmp, "rd.csv.gz"), os.path.join(tmp, "rm.csv")
        nolive = os.path.join(tmp, "no_live_ledger.csv.gz")    # never the checkout's git-ignored live ledger
        import gzip as _gz
        with _gz.open(dpth, "wt", encoding="utf-8", newline="") as f_:
            csv.writer(f_, lineterminator="\n").writerows([hdr] + lines)
        with open(mpth, "w", encoding="utf-8", newline="") as f_:
            csv.writer(f_, lineterminator="\n").writerows(
                [["market", "type", "country", "sign_inflation", "sign_trade", "sign_monetary", "sign_risk"]] +
                [[k_, t_, c_, "-1", "+1", "-1", "+1"] for k_, t_, c_ in mk])
        det = RU.load_detail(dpth, mpth, live=nolive)
        kg = [d_["key"] for d_ in det["markets"]].index("cm_gold")
        ok_load = (det["source"] == "pc" and det["months"] == posr["months"][i1 - 5:i1 + 1] and det["nk"] == 8 and
                   [d_["type"] for d_ in det["markets"]] == ["eq", "eq", "bd", "bd", "fx", "fx", "cm", "cm"] and
                   det["markets"][0]["signs"] == {"inflation": -1, "trade": 1, "monetary": -1, "risk": 1} and
                   det["flag"][kg] == 9 and sum(det["flag"]) == 54 and det["num"]["r12"][0] == 0.05 and
                   det["rank"]["carry_k"][0] == 3.0 and det["rank"]["carry_n"][0] == 13 and
                   det["rank"]["value_n"][0] is None and
                   sum(det["riskmask"]) == 6 and det["riskmask"][det["countries"].index("US+DE")] == 1 and
                   det["themes"]["inflation"][det["countries"].index("US")] == 0.5 and
                   det["themes"]["monetary"][0] is None)
        worst = RU.check_against_positions(det, posr)
        lines2 = [list(x_) for x_ in lines]
        lines2[3][4] = "%.4f" % (float(lines2[3][4]) + 0.05)                 # one market's trend position moved
        with _gz.open(dpth, "wt", encoding="utf-8", newline="") as f_:
            csv.writer(f_, lineterminator="\n").writerows([hdr] + lines2)
        try:
            RU.build(posr, dpth, mpth, live=nolive)
            refused = False
        except RU.RulesError:
            refused = True
        with _gz.open(dpth, "wt", encoding="utf-8", newline="") as f_:
            csv.writer(f_, lineterminator="\n").writerows([hdr] + [x_ for x_ in lines if x_[0] != posr["months"][i1 - 2]])
        try:
            RU.load_detail(dpth, mpth, live=nolive)
            gap = False
        except RU.RulesError:
            gap = True
        lines3 = [list(x_) for x_ in lines]
        lines3[0][-1] = "vendor_other"
        with _gz.open(dpth, "wt", encoding="utf-8", newline="") as f_:
            csv.writer(f_, lineterminator="\n").writerows([hdr] + lines3)
        try:
            RU.load_detail(dpth, mpth, live=nolive)
            badflag = False
        except RU.RulesError:
            badflag = True
        check("rules: the per-market file loads (months, markets ordered by type, signs, flags by kind of reading, "
              "places in the group, theme readings by country); its positions summed by type equal the positions "
              "file; a moved position, a missing month and an unknown flag are refused",
              ok_load and worst < 6e-4 and refused and gap and badflag, (ok_load, worst, refused, gap, badflag))
    check("gm_site payload (site v3): the rules part is in the encrypted data",
          "rules" in D and set(D["rules"]) == {"scale", "detail"}, list(D.get("rules", {})))
    check("gm_site payload (site v2): macro, positions and the paper are in the encrypted data; nothing of them in "
          "the page source",
          set(D["macro"]) >= {"months", "spx", "us10y", "cpi_yoy"} and len(D["paper"]["episodes"]) == 14 and
          "worst_quarters" in D["paper"] and (D["positions"] is None or "eq_net" in D["positions"]["x"]) and
          "Paul Volcker" not in html and "15.1%" not in html and "Lehman" not in html, list(D["paper"])[:4])

    # ---- series validation
    rows = list(csv.reader(open(ser, encoding="utf-8")))
    bad1 = [r_[:] for r_ in rows]
    bad1[300][1] = "holdout"                       # a design month labelled holdout
    bad2 = rows[:200] + rows[201:]                 # a gap
    errs = []
    for k, bad in enumerate((bad1, bad2)):
        pth = os.path.join(tmp, "bad%d.csv" % k)
        with open(pth, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh, lineterminator="\n").writerows(bad)
        try:
            B.load_series(pth)
            errs.append(False)
        except B.SeriesError:
            errs.append(True)
    check("gm_site series: a wrong period label and a missing month are refused", all(errs), errs)

    # ---- register
    reg = json.load(open(B.STRATEGIES, encoding="utf-8"))["strategies"]
    bad = []
    for st_ in reg:
        for t in st_["tests"]:
            pth, ln = t["source"].rsplit(":", 1)
            L = open(os.path.join(REPO, pth), encoding="utf-8", errors="replace").read().splitlines()
            if L[int(ln) - 1].strip() != t["text"]:
                bad.append(t["source"])
    stats_ = {st_["status"] for st_ in reg}
    keys_ = {st_["key"] for st_ in reg if st_["key"]}
    check("gm_site register: every test row's text = its report line (88 rows); statuses from the five; every shown "
          "series has an entry; shelved items carry no series and a reason",
          not bad and sum(len(z["tests"]) for z in reg) == 88 and stats_ == {
              "book", "benchmark", "pod of the book", "watch list (Incubator)", "watch list (undecided)",
              "set aside (Shelved)"} and
          keys_ == set(B.SHOWN) and all(z["key"] is None and z.get("why") for z in reg
                                        if z["status"] == "set aside (Shelved)"), bad[:5])

    # ---- report -> csv (cloud script)
    import site_series_from_report as SR
    sl = []
    for r_ in rows[1:]:
        sl.append("SERIES|" + "|".join(r_))
    sl = [z for z in sl if z.split("|")[2] != "live"]
    rep = ["=== gm_site_export_v1 ===", "PASS SITE EXPORT GATES | all", "--- SITE EXPORT", SR.HEADER] + sl + [
        "SERIES SHA %s | lines %d" % (hashlib.sha256("\n".join(sl).encode()).hexdigest(), len(sl)),
        "SITE EXPORT JOB DONE", "=== END === 1s"]
    good = SR.parse("\r\n".join(rep))
    outc = os.path.join(tmp, "out.csv")
    SR.write_csv(good, outc)
    s2 = B.load_series(outc)
    fails = []
    for mut in (lambda L: L[:2] + ["STOP: x"] + L[2:],
                lambda L: [z.replace(sl[10], sl[10][:-1] + "9") if z == sl[10] else z for z in L],
                lambda L: [z for z in L if z != sl[50]],
                lambda L: [z for z in L if z != "PASS SITE EXPORT GATES | all"]):
        try:
            SR.parse("\n".join(mut(list(rep))))
            fails.append(False)
        except SR.ReportError:
            fails.append(True)
    check("site_series_from_report: a good report -> series.csv that gm_site loads (621 months to 2026-09); a STOP line, "
          "a changed value (SHA), a missing month and a missing gate line are refused",
          len(good) == 621 and s2["months"][-1] == "2026-09" and s2["book"] == s["book"][:621] and all(fails), fails)


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | %s" % (detail,)))
        if not cond:
            fails.append(name)
    run(check)
    print("GM SITE SMOKE %s" % ("OK" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
