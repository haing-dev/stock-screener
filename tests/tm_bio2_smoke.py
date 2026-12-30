#!/usr/bin/env python3
"""Offline test of the biotech part's milestone 2 (tools/equity/timemachine/tmbio.py: arms E, B2, L; lists, statistics,
labels; the sealed report) on an invented world with the fake command line tool. No network, no model. Run by
tests/tm_smoke.py at its end; runs alone too."""
import base64
import gzip
import hashlib
import json
import os
import random
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
W = tempfile.mkdtemp(prefix="tm_bio2_smoke_")
os.environ.update(DESK_SITE_PASSWORD="test-password", TM_STORE=os.path.join(W, "store"), TM_RETURNS=os.path.join(W, "ret"),
                  DESK_CLAUDE_BIN=os.path.join(ROOT, "tests", "tm_stub_claude.py"), TM_STUB_FILE=os.path.join(W, "stub.json"),
                  TM_SEC_CACHE=os.path.join(W, "sec"), RUNNER_TEMP=W)
os.chmod(os.environ["DESK_CLAUDE_BIN"], 0o755)

import desks.judge as J  # noqa: E402
import desks.packs as PK  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tools", "equity", "timemachine"))
import tm  # noqa: E402
import tmbio as B  # noqa: E402
ORIG_SOURCES = B.l_sources

tm.BOOT_N, tm.PERM_N = 300, 300
B.DRAWS, B.BOOT_N = 2000, 400
OK = FAIL = 0


def check(name, cond, note=""):
    global OK, FAIL
    if cond:
        OK += 1
    else:
        FAIL += 1
        print("FAIL: %s %s" % (name, str(note)[:900]))


def h(s):
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def stub(**kw):
    with open(os.environ["TM_STUB_FILE"], "w") as fh:
        json.dump(dict({"mode": "ok", "leak": [], "future": {}}, **kw), fh)


def stopped(fn, *a, **k):
    try:
        fn(*a, **k)
        return False
    except tm.Stop:
        return True


# ----------------------------------------------------------------------------------------- the settings keys of N and B1
PIN_KEYS = {("N", "haiku45"): "6e3092772b55bc3ca0433cc35cf288c82f161698bf5dcff3d67b06b2f010d325",
            ("N", "opus46"): "ac0b700e1bffbdf5e7031ee157eff7b3218765278b652c9a267747e250a34405",
            ("N", "sonnet55"): "b183fb82bee547d18b9440caff571f3c2d0e10675f03609146b4e586508fa776",
            ("B1", "haiku45"): "a46f8834fee2aa008a83f83332f67bd24abb9bc4ea88b716c6dd0901755e60fa",
            ("E", "haiku45"): "4f46e9f18bc4c2b8cd9b0f7e1ac3a11be80ef4420cd145e90e47b2d2dbf7eaec",
            ("E", "opus46"): "aafb01203b68e12e3b3f72e2a7e9bdbbf6d04af6df82dd75da197441b29349dc",
            ("B2", "opus46"): "e375a45bc6a1640410d935c56c375eae4bfb6deb6af06cf3715aa0e24b4bc797"}
for (a, rd), k in PIN_KEYS.items():
    check("settings key of arm %s, %s is that of d6584e8 (N and B1 also of e132384)" % (a, rd), B.settings(a, rd)["key"] == k)
check("the E, B2 and L texts take the event and the stand", "Kind: phase 3 result" in B.fill_brief(B.brief("E"), {"kind": "phase 3 result", "what": "w", "when": "x"})
      and "{" not in B.fill_brief(B.brief("L"), {"kind": "k", "what": "w", "when": "x"}).split("## Output")[0]
      and "between 2025-09-30 and 2026-11-30" in B.brief("L"))

# ----------------------------------------------------------------------------------------- replies of E, B2, L
txt = "# A (B)\n\n## Report excerpts\n\n### Business\nThe pivotal trial met its primary endpoint in the second half of 2026.\n"
check("E reply: form", B.read_event({"p_success": 0.4, "why": "", "outside": "none"})[0]
      and not B.read_event({"p_success": 0.99, "why": "", "outside": "none"})[0] and not B.read_event({"p_success": 0.4})[0])
g2 = {"p_success": 0.4, "basis_quote": "The pivotal trial met its", "p_on_time": 0.5, "p_beat": 0.5, "why": "", "outside": "none"}
check("B2 reply: a found quote kept, a missing one void", B.read_doc2(g2, txt)[2]["basis_quote_found"]
      and B.read_doc2(dict(g2, basis_quote="no such words appear here"), txt)[2]["basis_quote"] is None
      and B.read_doc2(dict(g2, basis_quote="no such words appear here"), txt)[0] and not B.read_doc2(dict(g2, p_on_time=0.0), txt)[0])
gl = {"outcome": "success", "date": "2026-03-02", "quote": "The pivotal trial met its primary endpoint", "note": ""}
r = B.read_label(gl, txt)[2]
check("label: success with a found quote is resolved", r["resolved"] and r["quote_found"])
check("label: failure with a quote not found is not resolved, the reply stands",
      B.read_label(dict(gl, outcome="failure", quote="these words cannot be found"), txt)[0]
      and not B.read_label(dict(gl, outcome="failure", quote="these words cannot be found"), txt)[2]["resolved"])
check("label: mixed, not yet, cannot tell are never resolved", not B.read_label(dict(gl, outcome="mixed"), txt)[2]["resolved"]
      and B.read_label({"outcome": "not yet", "date": "", "quote": "", "note": ""}, txt)[0]
      and not B.read_label({"outcome": "not yet", "date": "", "quote": "", "note": ""}, txt)[2]["resolved"]
      and B.read_label({"outcome": "cannot tell", "date": "", "quote": "", "note": ""}, txt)[0])
check("label: outcome and date in form", not B.read_label(dict(gl, outcome="positive"), txt)[0]
      and not B.read_label(dict(gl, outcome="Success"), txt)[0] and not B.read_label(dict(gl, date="2026-02-30"), txt)[0]
      and not B.read_label(dict(gl, date="March 2026"), txt)[0] and not B.read_label({k: v for k, v in gl.items() if k != "note"}, txt)[0])

# ----------------------------------------------------------------------------------------- arm L's excerpts
fill = {"kind": "phase 3 result", "what": "Topline results of the Phase 3 RESOLVE trial of zanatib in asthma.", "when": "2026"}
sw = B.statement_words(fill, "zanatib for asthma")
check("statement words: four letters or more of 'what', stop list and numbers out; product-name words of the lead double",
      sw == {"resolve": 1, "zanatib": 2, "asthma": 2}, sw)
sw2 = B.statement_words({"what": "The FDA PDUFA decision on AB-123 for gout is expected in 2026 with data from 2025-2026 studies."},
                        "AB-123 (zl7) for chronic gout")
check("statement words: a code with and without its hyphen, a short code with a digit, years and trade words out",
      sw2 == {"ab-123": 2, "ab123": 2, "zl7": 2, "gout": 2, "chronic": 2}, sw2)
check("statement words: an exhibit's hyphenated code is shared with the lead's code written without the hyphen",
      B.l_excerpts({"what": "Results"}, "AB123", [("2026-01-01", "a", "d", "We report AB-123 news.")], None)[1]["used"] == 1)
# ---- correction round 2
check("round 2: a stop word in the lead gets no weight",
      B.statement_words({"what": ""}, "Phase 3 zanatib trial in asthma, the study") == {"zanatib": 2, "asthma": 2})
check("round 2: the stop list is the registered one", B.STOP_WORDS == frozenset(
    "the and with from that this phase trial study studies data results result topline interim readout patients treatment"
    " fda approval decision pdufa filing submission expected anticipated quarter half year".split()))
check("round 2: stop words also without their hyphens; 'four letters' counts letters only",
      B.statement_words({"what": "Top-line read-out of the 10-K Q3-2026 AB-1 gout programme"}, "") == {"gout": 1, "programme": 1}
      and B.statement_words({"what": ""}, "AB-1 for gout") == {"ab-1": 2, "ab1": 2, "gout": 2})
check("round 2: typographic characters made plain: a code with U+2011 matches the plain code",
      B.l_excerpts({"what": "x"}, "AB\u2011123", [("2026-01-01", "a", "d", "We report AB-123 news.")], None)[1]["used"] == 1
      and B.l_excerpts({"what": "x"}, "AB-123", [("2026-01-01", "a", "d", "We report AB\u2013123 and AB\u00ad123.")], None)[1]["used"] == 1)
fl2 = " ".join("w%d" % i for i in range(2000)) + " \u201czanatib\u201d " + " ".join("v%d" % i for i in range(2000))
tz, iz = B.l_excerpts({"what": "zanatib study"}, "", [("2026-01-01", "a", "d", fl2)], None)
bz = tz.split("filed 2026-01-01\n", 1)[1].split("\n")[0].split()
check("round 2: the cut finds a shared word in curly quotes (scoring and cut use the same plain tokens)",
      iz["used"] == 1 and len(bz) == 1200 and '"zanatib"' in bz and bz.index('"zanatib"') == 600, bz[:2])
for form, raw_ in (("possessive", "zanatib's"), ("brackets", "(zanatib),"), ("no-break hyphen code", "ZN\u2011101")):
    flx = " ".join("w%d" % i for i in range(2000)) + " " + raw_ + " " + " ".join("v%d" % i for i in range(2000))
    tx, ix = B.l_excerpts({"what": "zanatib study"}, "ZN-101", [("2026-01-01", "a", "d", flx)], None)
    bx = tx.split("filed 2026-01-01\n", 1)[1].split("\n")[0].split()
    check("round 2: the cut finds a shared word written as %s (same tokens as the scoring)" % form,
          ix["used"] == 1 and len(bx) == 1200 and bx[0] == "w1400", bx[:2])
check("round 2: the fallback refuses an empty business text", B.l_excerpts({"what": "zanatib"}, "", [], ("2026-02-20", " \n ")) [0] is None)
for pool_n in (12, 19, 20, 21):
    pk = [str(i) for i in range(pool_n)][:20]
    for sign in (1, -1):
        exw = {str(i): sign * (0.01 + 0.001 * i) for i in range(pool_n)}
        sw_ = B.list_stats(pk, [str(i) for i in range(pool_n)], exw, draws=200)
        if pool_n <= 20:
            check("round 2: a list that is its whole pool (%d, %s) has no place and is undecided" % (pool_n, "+" if sign > 0 else "-"),
                  sw_["place"] is None and B.label_list(sw_) == "undecided")
        else:
            check("round 2: a pool of 21 keeps a place (%s)" % ("+" if sign > 0 else "-"), sw_["place"] is not None
                  and B.label_list(sw_) == ("behind" if sign > 0 else "undecided"), sw_)
frw = {"ex": {sp: {str(i): 0.01 for i in range(12)} for sp in ["6m", "12m", "14m", "months 1-6", "months 7-12", "months 13-14"]}}
check("round 2: the printed line of a list that is its whole pool", all(x.endswith("the list is its whole pool: no place among random lists")
                                                                       for x in B.stats_lines("X", [str(i) for i in range(12)], [str(i) for i in range(12)], frw)[1:]))
check("mean over the companies that have a return", abs(B.mean_of({"a": 0.1, "b": 0.3, "c": None}) - 0.2) < 1e-12)
check("statement words: an exhibit's code without the hyphen is shared", "ab123" in B.exhibit_words("Results for AB123 today")
      and B.l_excerpts({"what": "x"}, "AB-123", [("2026-01-01", "a", "d", "We report AB123 news.")], None)[1]["used"] == 1)
filler = " ".join("word%d" % i for i in range(3000))
ex = [("2025-11-01", "a1", "e1.htm", "Nothing shared here at all. " + filler),
      ("2025-12-01", "a2", "e2.htm", "We report topline results for asthma today."),
      ("2026-01-05", "a3", "e3.htm", filler + " zanatib met " + filler),
      ("2026-02-01", "a4", "e4.htm", "zanatib asthma"),
      ("2025-10-15", "a5", "e5.htm", "zanatib asthma"),
      ("2026-03-01", "a6", "e6.htm", "results trial"),
      ("2026-04-01", "a7", "e7.htm", "trial"),
      ("2026-05-01", "a8", "e8.htm", "asthma"),
      ("2026-06-01", "a9", "e9.htm", "asthma")]
t, info = B.l_excerpts(fill, "zanatib for asthma", ex, ("2026-02-20", "Business text " * 1000))
heads = [ln for ln in t.split("\n") if ln.startswith("### ")]
check("excerpts: at most six, the most shared words, ties by the older filing, oldest first",
      info["used"] == 6 and info["exhibits_sharing"] == 6 and [hd[-10:] for hd in heads] ==
      ["2025-10-15", "2025-12-01", "2026-01-05", "2026-02-01", "2026-05-01", "2026-06-01"], heads)
body3 = t.split("filed 2026-01-05\n", 1)[1].split("\n")[0].split()
check("excerpts: cut to 1,200 words around the first shared word", len(body3) == 1200 and body3[600] == "zanatib"
      and body3[0] == "word2400", body3[:2])
t2, i2 = B.l_excerpts(fill, "zanatib", [ex[0]], ("2026-02-20", " ".join(["biz"] * 2000)))
check("excerpts: no exhibit shares a word -> 1,500 words of the first annual report", i2["fallback"]
      and "annual report (10-K) filed 2026-02-20" in t2 and len(t2.split("\n")[-2].split()) == 1501)
check("excerpts: nothing at all -> no excerpts", B.l_excerpts(fill, "zanatib", [ex[0]], None)[0] is None)
check("excerpts: quotes are found in them", tm.quote_ok("We report topline results for asthma", t))
idx = ('<table><tr><th>Seq</th></tr><tr><td>1</td><td>8-K</td><td><a href="/Archives/edgar/data/1/2/f8k.htm">f8k.htm</a></td>'
       '<td>8-K</td><td>9</td></tr><tr><td>2</td><td>PR</td><td><a href="/Archives/edgar/data/1/2/ex991.htm">ex991.htm</a></td>'
       '<td>EX-99.1</td><td>9</td></tr><tr><td>3</td><td>deck</td><td><a href="/x/ex992.pdf">ex992.pdf</a></td><td>EX-99.2</td></tr>'
       '<tr><td>4</td><td>x</td><td><a href="/x/ex101.htm">ex101.htm</a></td><td>EX-10.1</td></tr></table>')
check("filing index: the EX-99 documents (htm or txt)", B.index_types(idx) == ["ex991.htm"])

# ----------------------------------------------------------------------------------------- the real pack_parts: report order
class FakeSF:
    def filings(self, cik, since="0000"):
        return [("10-K", "2025-03-01", "k1", "k.htm", "2024-12-31"), ("10-Q", "2025-08-01", "q2", "q.htm", "2025-06-30"),
                ("10-Q", "2025-05-01", "q1", "q1.htm", "2025-03-31"), ("10-Q", "2025-10-15", "q3", "q3.htm", "2025-09-30")]

    def doc_bytes(self, cik, accn, doc):
        return ("<p>document %s</p>" % accn).encode()


keep_build = PK.build
PK.build = lambda row, scan, sf: {"info": {"reason": None}, "parts": {"header": "H", "figures": "F", "excerpts": "## Report excerpts"}}
pt, rs, reps = B.pack_parts({"cik": "1"}, FakeSF())
check("pack_parts (the real one): the newest 10-Q before the stand first, then the 10-K", rs is None
      and [x[0] for x in reps] == ["10-Q", "10-K"] and reps[0][1] == "document q2" and reps[1][1] == "document k1" and pt == "H\n\nF\n\n## Report excerpts")
PK.build = keep_build

# ----------------------------------------------------------------------------------------- statistics on invented numbers
exc = {str(i): v for i, v in enumerate([0.5, 0.3, 0.1, -0.1, -0.2, 0.0, 0.2, -0.4, 0.05, -0.05])}
s = B.list_stats(["0", "1", "2", "3"], list(exc), exc, draws=500)
rnd = random.Random(20261229)
below = sum(1 for _ in range(500) if sum(exc[c] for c in rnd.sample(list(exc), 4)) / 4 < 0.2)
check("list statistics: mean, ahead, middle, without best 1/2/3, place with the seed",
      abs(s["mean"] - 0.2) < 1e-12 and s["ahead"] == 3 and abs(s["middle"] - 0.2) < 1e-12
      and abs(s["wo"][1] - 0.1) < 1e-12 and abs(s["wo"][2] - 0.0) < 1e-12 and abs(s["wo"][3] + 0.1) < 1e-12
      and s["place"] == below / 500.0, s)
s5 = B.list_stats(["0", "1", "2"], list(exc), exc, draws=10)
check("list statistics: odd middle, a missing 'without the best 3'", abs(s5["middle"] - 0.3) < 1e-12 and s5["wo"][3] is None)
check("seed and draws of addendum 8", B.SEED == 20261229 and B.LIST_N == 20 and B.LIST_MIN == 10 and B.RUNWAY_MIN == 4)
b1x = {str(i): {"runway": 4 if i % 3 else 3, "p_on_time": 0.5 + 0.01 * (i % 2), "p_success": 0.5} for i in range(40)}
mcx = {str(i): 1000 - i for i in range(40)}
ch = {str(i): (0.9 if i < 6 else 0.5) for i in range(40)}
p1, pool = B.p1_list([str(i) for i in range(40)], {str(i) for i in range(30)}, b1x, ch, mcx)
check("P1: not risen, runway at least 4, 20 highest chances, ties by p_on_time then smaller value",
      len(p1) == 20 and all(int(c) < 30 and int(c) % 3 for c in p1) and len(pool) == 20
      and p1[:4] == ["5", "1", "4", "2"], p1[:6])
p1s, pools = B.p1_list([str(i) for i in range(40)], {str(i) for i in range(16)}, b1x, ch, mcx)
check("P1: fewer than 20 qualify -> all; fewer than 10 -> none", len(p1s) == len(pools) == 10
      and B.p1_list([str(i) for i in range(40)], {str(i) for i in range(12)}, b1x, ch, mcx)[0] is None)
pb, _pp = B.beat_list([str(i) for i in range(40)], {str(i): (0.7 if i in (3, 9) else 0.4) for i in range(40)}, mcx)
check("P2/P0: highest p_beat, ties by smaller market value", pb[:2] == ["9", "3"] and pb[2] == "39" and len(pb) == 20)
ev_good = [(0.9, 1, "phase 2 result"), (0.1, 0, "phase 3 result"), (0.8, 1, "FDA decision"), (0.2, 0, "phase 2 result")]
sl = B.skill_line(ev_good, boot=50)
bu = ((0.3 - 1) ** 2 + 0.58 ** 2 + (0.9 - 1) ** 2 + 0.3 ** 2) / 4
check("Brier and skill against the usual rates (0.30 / 0.58 / 0.90) and the hindsight rate",
      abs(sl["brier"] - 0.025) < 1e-12 and abs(sl["brier_usual"] - bu) < 1e-12 and abs(sl["skill"] - (1 - 0.025 / bu)) < 1e-12
      and abs(sl["rate"] - 0.5) < 1e-12 and abs(sl["brier_hind"] - 0.25) < 1e-12)
check("label 1: under 30 resolved -> not shown; interval above zero -> better; below -> worse",
      B.label_events(dict(sl, n=29, lo=0.2, hi=0.5)) == "not shown" and B.label_events(dict(sl, n=30, lo=0.01, hi=0.5)) == "better than the usual rates"
      and B.label_events(dict(sl, n=40, lo=-0.5, hi=-0.01)) == "worse than the usual rates" and B.label_events(dict(sl, n=40, lo=-0.1, hi=0.2)) == "not shown")
base = {"mean": 0.1, "place": 0.96, "wo": {1: 0.05, 2: 0.01, 3: 0.0}}
check("label 2: ahead / behind / undecided", B.label_list(base) == "ahead" and B.label_list(dict(base, place=0.94)) == "undecided"
      and B.label_list(dict(base, wo={1: 0.1, 2: -0.01, 3: 0})) == "undecided" and B.label_list(dict(base, mean=-0.1, place=0.05)) == "behind"
      and B.label_list(dict(base, mean=-0.01)) == "undecided" and B.label_list(None) == "no list")
check("B2: 120 smallest sha256('tm-bio-b2|' + number) when V is larger, all otherwise",
      [r["cik"] for r in B.b2_rows([{"cik": str(i)} for i in range(150)])] ==
      [str(i) for i in range(150) if str(i) in set(sorted((str(j) for j in range(150)), key=lambda c: hashlib.sha256(("tm-bio-b2|" + c).encode()).hexdigest())[:120])]
      and len(B.b2_rows([{"cik": str(i)} for i in range(120)])) == 120)

# ----------------------------------------------------------------------------------------- boundaries (reader's faults)
s0 = B.list_stats(["a", "b", "c"], ["a", "b", "c", "d"], {"a": 0.0, "b": 0.3, "c": -0.6, "d": 0.1}, draws=10)
check("picks ahead: an excess of exactly zero is not ahead; the middle pick is the median, not the mean",
      s0["ahead"] == 1 and abs(s0["middle"] - 0.0) < 1e-12 and abs(s0["mean"] + 0.1) < 1e-12)
check("label 2 at its boundaries: 95% is ahead, 5% is behind", B.label_list({"mean": 0.1, "place": 0.95, "wo": {1: 0.1, 2: 0.01, 3: 0}}) == "ahead"
      and B.label_list({"mean": -0.1, "place": 0.05, "wo": {1: 0, 2: 0, 3: 0}}) == "behind"
      and B.label_list({"mean": 0.1, "place": 0.95, "wo": {1: 0.1, 2: 0.0, 3: 0}}) == "undecided")
check("label 1 at its boundaries: an interval that touches zero is not shown; 30 events are enough",
      B.label_events({"n": 30, "lo": 0.0, "hi": 0.4}) == "not shown" and B.label_events({"n": 30, "lo": -0.4, "hi": 0.0}) == "not shown"
      and B.label_events({"n": 30, "lo": 0.0001, "hi": 0.4}) == "better than the usual rates")
check("the 5% rule at its boundary: exactly 5% keeps the label, above loses it",
      B.no_label({"a": (5, 100), "b": (6, 100), "c": (0, 0)}) == {"b"})
check("the outside flag: 'none', 'None.' and '' are no note", not B.outside_flag({"outside": "None."}) and not B.outside_flag({"outside": " none "})
      and not B.outside_flag({"outside": ""}) and B.outside_flag({"outside": "I know the result."}))
bc = B.band_counts([(0.39, 1, "k"), (0.40, 0, "k"), (0.65, 1, "k"), (0.69, 1, "k"), (0.70, 0, "k"), (0.72, 1, "k"), (0.98, 1, "k")])
check("bands: under 0.40 / 0.40 to 0.69 / 0.70 and over", bc == [("under 0.40", 1, 1), ("0.40 to 0.69", 3, 2), ("0.70 and over", 3, 2)], bc)
slh = B.skill_line([(0.9, 1, "phase 3 result"), (0.9, 0, "phase 3 result"), (0.9, 0, "phase 3 result"), (0.9, 0, "FDA decision")], boot=20)
check("the hindsight rate is the success rate among the resolved events, not the forecasts' mean",
      abs(slh["rate"] - 0.25) < 1e-12 and abs(slh["brier_hind"] - 0.1875) < 1e-12)


def ref_skill(ev, seed, boot):
    """An independent reading of addendum 8's skill and its 90% interval (5th and 95th percentiles of the bootstrap)."""
    def br(p, y):
        return sum((a - b) ** 2 for a, b in zip(p, y)) / len(p)
    ps, ys, us = [e[0] for e in ev], [e[1] for e in ev], [B.USUAL[e[2]] for e in ev]
    rnd, bs = random.Random(seed), []
    for _ in range(boot):
        ix = [rnd.randrange(len(ev)) for _ in range(len(ev))]
        u = br([us[i] for i in ix], [ys[i] for i in ix])
        if u > 0:
            bs.append(1 - br([ps[i] for i in ix], [ys[i] for i in ix]) / u)
    bs.sort()
    return 1 - br(ps, ys) / br(us, ys), bs[int(0.05 * len(bs))], bs[min(len(bs) - 1, int(0.95 * len(bs)))]


rr0 = random.Random(3)
evx = [(rr0.random(), rr0.random() < 0.5, ["phase 2 result", "phase 3 result", "FDA decision"][i % 3]) for i in range(60)]
evx = [(round(0.02 + 0.96 * p, 3), int(y), k) for p, y, k in evx]
slx = B.skill_line(evx, boot=300)
rs = ref_skill(evx, 20261229, 300)
check("skill and its interval: every event resampled, 5th and 95th percentiles, seed 20261229",
      abs(slx["skill"] - rs[0]) < 1e-12 and abs(slx["lo"] - rs[1]) < 1e-12 and abs(slx["hi"] - rs[2]) < 1e-12, (slx, rs))
check("the label's date window: after the stand, on or before 2026-11-30", B.read_label(dict(gl, date="2026-11-30"), txt)[2]["resolved"]
      and not B.read_label(dict(gl, date="2025-09-30"), txt)[2]["resolved"] and not B.read_label(dict(gl, date="2026-12-01"), txt)[2]["resolved"]
      and B.in_window("2026-09-30", B.PUBLIC_BY) and not B.in_window("2026-10-01", B.PUBLIC_BY))
check("windows and parts of addendum 8", B.WINDOWS == (("6m", "2026-03-31"), ("12m", "2026-09-30"), ("14m", "2026-11-30"))
      and B.PARTS == (("months 1-6", "2025-09-30", "2026-03-31"), ("months 7-12", "2026-03-31", "2026-09-30"), ("months 13-14", "2026-09-30", "2026-11-30"))
      and B.PUBLIC_BY == "2026-09-30" and B.L_END == "2026-11-30")

_real_out = B.outputs
_mk = lambda ev, f: {"event": ev, "event_quote_found": f}
B.outputs = lambda store, arm, reader: {"1": _mk("phase 3 result", True), "2": _mk("none", True), "3": _mk("phase 2 result", False),
                                        "4": _mk("FDA decision", True), "5": _mk("phase 1 result", True), "6": _mk("phase 2 result", True)}
check("event set V: three kinds only, and only with the event quote found",
      [r["cik"] for r in B.event_set(None, [{"cik": str(i)} for i in range(1, 8)])] == ["1", "4", "6"])
B.outputs = _real_out

# ----------------------------------------------------------------------------------------- an invented world
days = []
for ym in ["2024-12"] + ["2025-%02d" % m for m in range(1, 13)] + ["2026-%02d" % m for m in range(1, 13)]:
    y, m = int(ym[:4]), int(ym[5:])
    last = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    if ym != "2024-12":
        days.append((ym, "%s-15" % ym))
    if ym != "2026-12":
        days.append((ym, "%s-%02d" % (ym, last)))
os.makedirs(os.path.join(W, "panel"))
os.makedirs(os.environ["TM_RETURNS"])
with gzip.open(os.path.join(W, "grid.json.gz"), "wt") as f:
    json.dump([{"ym": ym, "d": d, "e": d} for ym, d in days], f)
J.GRID_FILE, J.PANEL_DIR = os.path.join(W, "grid.json.gz"), os.path.join(W, "panel")
N = 160
comp = {str(3001 + k): {"tk": "C%03d" % k, "nm": "Later Bio %d" % k, "sic": str([2833, 2834, 2835, 2836, 8731][k % 5]),
                        "mc": 1e9 * (N - k) + k, "px": 20.0, "adv": 5e6} for k in range(N)}
with gzip.open(os.path.join(W, "panel", "2025-09-30.json.gz"), "wt") as f:
    json.dump({"companies": comp}, f)
with gzip.open(os.path.join(W, "panel", "2026-12-15.json.gz"), "wt") as f:
    json.dump({"companies": comp}, f)
rr = random.Random(5)
PRE = {c: rr.gauss(0, 0.05) for c in comp}


def write_returns(null=False):
    for _ym, d in days:
        rec = {}
        for c in comp:
            if d < "2025-09-30":
                rec[c] = [PRE[c] / 3 + rr.gauss(0, 0.01), None]
            else:
                rec[c] = [(0.0 if null else 0.04 * (h("Old Bio %s" % c + "s") - 0.5)) + rr.gauss(0, 0.01), None]
        with gzip.open(os.path.join(os.environ["TM_RETURNS"], "%s.json.gz" % d), "wt") as f:
            json.dump(rec, f)


write_returns()
NOFILE = {"3003"}


def fake_parts(row, sf):
    if row["cik"] in NOFILE:
        return None, "business section under 800 words", []
    pack = ("# Old Bio %s (%s)\n\nIndustry group: %s.\n\nFigures: invented.\n\n## Report excerpts\n\n### Business (opening), 10-K\n"
            "We develop medicines.\n" % (row["cik"], row["tk"], row["grp"]))
    if int(row["cik"]) % 10 == 0:
        return pack, None, [("10-K", "We sell a product.")]
    return pack, None, [("10-Q", "We expect topline data from study %s in the first half of 2026." % row["cik"])]


def fake_sources(row, sf):
    if int(row["cik"]) % 17 == 0:
        return [], None, {"eight_k": 0, "unreadable": 0}
    return ([("2026-03-02", "acc%s" % row["cik"], "ex99.htm", "Old Bio %s announced that its drug for the disease reached its goal today (company %s)." % (row["cik"], row["cik"]))],
            None, {"eight_k": 1, "unreadable": 0})


B.pack_parts = fake_parts
B.l_sources = fake_sources
B.name_text = lambda row, sf: "# Old Bio %s (%s)\n\nIndustry group: %s.\n" % (row["cik"], row["tk"], row["grp"])
rows = B.universe()
st = tm.open_store()
OUTC = {}
for r in rows:
    nm = "Old Bio %s" % r["cik"]
    x = h(nm + "n")
    OUTC[nm] = "not yet" if x < 0.08 else "mixed" if x < 0.12 else "cannot tell" if x < 0.15 else (
        "success" if h(nm + "s") > 0.5 else "failure")
DATES, VOID = {}, []
for nm in OUTC:
    d = h(nm + "d")
    DATES[nm] = ("2025-09-01" if d < 0.08 else "2026-12-05" if d < 0.16 else "2026-09-30" if d < 0.35 else
                 "2026-10-20" if d < 0.55 else "2026-03-02")
    if h(nm + "v") < 0.08:
        VOID.append(nm)

EMPTYW = ["Old Bio %s" % r["cik"] for r in rows if h("Old Bio %s" % r["cik"] + "w") < 0.04]
EMPTYN = ["Old Bio %s" % r["cik"] for r in rows if h("Old Bio %s" % r["cik"] + "x") < 0.04]
stub(kinds=["phase 3 result", "phase 2 result", "FDA decision"], runway=12, emptywhat_for=EMPTYW, emptywhen_for=EMPTYN)
check("the guard inside ret_frame alone: no return before B1's calls are complete", stopped(B.ret_frame, st, rows))
check("before B1: arms E, B2, L refuse", stopped(B.event_calls_cmd, "E", "haiku45", 5) and stopped(B.event_calls_cmd, "L", "sonnet55", 5))
check("before the arms: every score part refuses", all(B.score_cmd(p)[1] == 1 and "not scored" in B.score_cmd(p)[0][0]
                                                       for p in B.SCORE_PARTS))
for rd in ("haiku45", "opus46", "sonnet55"):
    B.calls_cmd("N", rd, 5)
ln, rc = B.calls_cmd("B1", "haiku45", 5)
vr = B.event_set(st, rows)
b1 = B.outputs(st, "B1", "haiku45")
check("event set V: valid B1, one of three kinds, event quote found", len(vr) == sum(1 for r in rows if r["cik"] not in NOFILE and int(r["cik"]) % 10)
      and all(b1[r["cik"]]["event"] in B.V_KINDS and b1[r["cik"]]["event_quote_found"] for r in vr) and rc == 0, (len(vr), rc))
check("B1 complete: score part 'lists' runs, 'events' still refuses", B.score_cmd("lists")[1] == 0 and B.score_cmd("events")[1] == 1)
check("arm L refuses before arms E and B2 are complete", stopped(B.event_calls_cmd, "L", "sonnet55", 5))
check("readers of the event arms", stopped(B.event_calls_cmd, "E", "sonnet55", 5) and stopped(B.event_calls_cmd, "B2", "haiku45", 5)
      and stopped(B.event_calls_cmd, "L", "opus46", 5))
stub(kinds=["phase 3 result", "phase 2 result", "FDA decision"], runway=12, mode="outrange", emptywhat_for=EMPTYW, emptywhen_for=EMPTYN)
shutil.copytree(os.environ["TM_STORE"], os.path.join(W, "store_try"))
os.environ["TM_STORE"] = os.path.join(W, "store_try")
ln, rc = B.event_calls_cmd("E", "haiku45", 5)
st_try = tm.open_store()
check("arm E: invalid replies are not stored; not complete", rc == 2 and not B.outputs(st_try, "E", "haiku45"))
ln, rc = B.event_calls_cmd("E", "haiku45", 5)
check("a company with three failed tries under the present settings is not called again (check C1)",
      any(x.startswith("calls 0 ") for x in ln) and B.arm_complete(st_try, "E", "haiku45", B.event_set(st_try, rows))[0], ln[-5:])
os.environ["TM_STORE"] = os.path.join(W, "store")
stub(kinds=["phase 3 result", "phase 2 result", "FDA decision"], runway=12, outcomes=OUTC, dates=DATES, voidlabel_for=VOID,
     emptywhat_for=EMPTYW, emptywhen_for=EMPTYN)
for rd in B.E_READERS:
    ln, rc = B.event_calls_cmd("E", rd, 5)
    check("arm E (%s): every company of V" % rd, rc == 0 and len(B.outputs(st, "E", rd)) == len(vr), ln[-3:])
ln, rc = B.event_calls_cmd("B2", "opus46", 5)
check("arm B2: V (under 120: all), quotes checked", rc == 0 and len(B.outputs(st, "B2", "opus46")) == min(120, len(vr))
      and all(x["basis_quote_found"] for x in B.outputs(st, "B2", "opus46").values()), ln[-3:])
recE = st.read(B.out_rel("E", "haiku45", vr[0]["cik"]))
check("an E reply stores its event and the filled text's hash; haiku45 without thinking", recE["event"]["kind"] in B.V_KINDS
      and recE["prompt_sha"] != recE["settings"]["brief_sha"] and recE["settings"]["env"] == B.THINKING_OFF)
# arm L: the size stop (check C6), on a copy of the store
shutil.copytree(os.environ["TM_STORE"], os.path.join(W, "store_l"))
os.environ["TM_STORE"] = os.path.join(W, "store_l")
keep_cap = B.L_TOKEN_CAP
B.L_TOKEN_CAP = 100
ln, rc = B.event_calls_cmd("L", "sonnet55", 5)
stl = tm.open_store()
ltx = [stl.read(B.file_rel("L", r["cik"])).get("text") for r in vr if stl.exists(B.file_rel("L", r["cik"]))]
ltx = [x for x in ltx if x]
fixw = len(tm.text_of("bio_label_v1.md").replace("{TODAY}", "2025-09-30").replace("{STAND}", "2025-09-30").replace("{END}", "2026-11-30").split())
wantw = sum(len(x.split()) for x in ltx)
want_est = "arm L before its calls: %d excerpts of %d words in all; estimate %.0f tokens" % (len(ltx), wantw, 1.4 * (wantw + fixw * len(ltx)))
check("arm L stops before its calls when the estimate is above the cap; the estimate = 1.4 x (words + fixed text x calls)",
      rc == 1 and any("no call was made" in x for x in ln) and any(x.startswith(want_est) for x in ln)
      and not B.outputs(stl, "L", "sonnet55"), (want_est, ln[-4:]))
B.L_TOKEN_CAP = keep_cap
os.environ["TM_STORE"] = os.path.join(W, "store")

# arm L: unreadable sources leave a file open until the third run (check C2)
real_src = B.l_sources
tries_seen = []
B.l_sources = lambda row, sf: (tries_seen.append(1) or ([], None, {"eight_k": 3, "unreadable": 1, "list_unreadable": False}))
stx = tm.open_store()
rowx, b1x_ = vr[0], b1[vr[0]["cik"]]
shutil.copytree(os.environ["TM_STORE"], os.path.join(W, "store_o"))
os.environ["TM_STORE"] = os.path.join(W, "store_o")
sto = tm.open_store()
got = [B.event_file("L", rowx, b1x_, None, sto) for _ in range(3)]
check("unreadable sources: no file in the first two runs, a file with the count at the third", got[:2] == [B.OPEN, B.OPEN]
      and got[2] != B.OPEN and sto.read(B.file_rel("L", rowx["cik"]))["info"]["unreadable"] == 1 and len(tries_seen) == 3)
os.environ["TM_STORE"] = os.path.join(W, "store")
B.l_sources = real_src


class FlakySF:
    dir = os.path.join(W, "flaky")

    def __init__(self, fail):
        self.fail, self.n = fail, 0

    def filings(self, cik, since):
        return [("8-K", "2026-01-10", "0001-26-000001", "f.htm", "")]

    def client(self):
        me = self

        class C:
            def get_bytes(self, url):
                me.n += 1
                if me.n <= me.fail:
                    raise RuntimeError("network")
                return idx.encode()
        return C()

    def doc_bytes(self, cik, accn, doc):
        return b"<p>Our drug met its goal.</p>"


class MissSF(FlakySF):
    calls = 0

    def doc_bytes(self, cik, accn, doc):
        from qs.sec import NotFound
        MissSF.calls += 1
        raise NotFound("x")


class TenKSF(FlakySF):
    def filings(self, cik, since):
        return [("8-K", "2026-11-30", "0001-26-000002", "f.htm", ""), ("8-K", "2026-12-01", "0001-26-000003", "f.htm", ""),
                ("10-K", "2026-02-20", "0001-26-000004", "k.htm", "")]

    def doc_bytes(self, cik, accn, doc):
        if doc == "k.htm":
            raise RuntimeError("down")
        return b"<p>Our drug met its goal.</p>"


B.L_PAUSE = 0
shutil.rmtree(FlakySF.dir, ignore_errors=True)
exm, _tm_, cm = ORIG_SOURCES({"cik": "79"}, MissSF(0))
check("round 2: a source that is not there (qs.sec.NotFound, the client's 404) is tried once and counted missing, not unreadable",
      cm["missing"] == 1 and cm["unreadable"] == 0 and MissSF.calls == 1 and not exm, cm)
ext, tt_, ct = ORIG_SOURCES({"cik": "80"}, TenKSF(0))
check("round 2: an 8-K filed on the window's last day is read, one after it is not; an unreadable annual report counts",
      ct["eight_k"] == 1 and len(ext) == 1 and ext[0][0] == "2026-11-30" and ct["unreadable"] == 1 and tt_ is None, ct)
shutil.rmtree(FlakySF.dir, ignore_errors=True)
ex1, _t1, c1 = ORIG_SOURCES({"cik": "77"}, FlakySF(2))
check("a request that fails twice and then answers is read (three tries)", c1["unreadable"] == 0 and len(ex1) == 1)
shutil.rmtree(FlakySF.dir, ignore_errors=True)
ex2, _t2, c2 = ORIG_SOURCES({"cik": "77"}, FlakySF(3))
check("a request that fails three times is counted unreadable", c2["unreadable"] == 1 and not ex2)


class NoListSF(FlakySF):
    def filings(self, cik, since):
        raise RuntimeError("down")


cl = ORIG_SOURCES({"cik": "78"}, NoListSF(0))[2]
check("a list of filings that cannot be read: nothing read whole, counted unreadable", cl["list_unreadable"] and cl["unreadable"] == 1)
check("a member of V with an empty 'what' gets no excerpts and no call", B.event_file("L", rowx, dict(b1x_, event_what="  "), None, stx) is None
      and B.event_file("L", rowx, dict(b1x_, event_what=" \t\n "), None, stx) is None)

ln, rc = B.event_calls_cmd("L", "sonnet55", 5)
lo = B.outputs(st, "L", "sonnet55")
nost = sum(1 for r in vr if not b1[r["cik"]]["event_what"].strip())
nowh = sum(1 for r in vr if not b1[r["cik"]]["event_when"].strip())
nox = sum(1 for r in vr if int(r["cik"]) % 17 == 0 and b1[r["cik"]]["event_what"].strip())
check("arm L: companies with excerpts are read; no excerpts or no statement: no call", rc == 0 and len(lo) == len(vr) - nox - nost
      and nox > 0 and nost > 0 and any("none %d" % nox in x for x in ln)
      and any("V members with an empty 'what': %d, with an empty 'when': %d" % (nost, nowh) in x for x in ln), ln[-6:])

# ----------------------------------------------------------------------------------------- scoring
out_dir = os.path.join(W, "out")
os.makedirs(out_dir)
key = __import__("cryptography.hazmat.primitives.asymmetric.rsa", fromlist=["rsa"]).generate_private_key(public_exponent=65537, key_size=2048)
from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding  # noqa: E402
from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # noqa: E402
pub = os.path.join(W, "pub.pem")
open(pub, "wb").write(key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
os.environ["TM_PUB"] = pub
lf, rc = B.score_cmd("full", out_dir)
t = "\n".join(lf)
check("full: planted skill -> labelled reading 1 'better than the usual rates'", rc == 0
      and "LABELLED READING 1 (B1's chances against the usual rates, this one stand and period): better than the usual rates" in t, t[-3000:])
check("full: planted returns -> labelled reading 2 'ahead'", "LABELLED READING 2 (list P1 at 12 months, this one stand and period): ahead" in t, t[-3000:])
check("full: every list, the beside lines, the parts and the correlations are printed",
      all(x in t for x in ("P1, event list", "P1b (B2", "P2, reading list", "P0, name list", "beside it, the same rule on arm E (haiku45",
                           "beside it, the same rule on haiku45's name-only", "months 13-14", "B1 runway:", "MEMORY (addendum 6)",
                           "p_on_time of B1", "with outcome 'success'", "forecast against outcome")))
check("the status names no company, ticker or SEC number", "Old Bio" not in t and "Later Bio" not in t and "C00" not in t
      and not any(r["cik"] in t for r in rows))
blob = json.loads(open(os.path.join(out_dir, "names_report.bin")).read())
k = key.decrypt(base64.b64decode(blob["key"]), padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
rep = json.loads(AESGCM(k).decrypt(base64.b64decode(blob["nonce"]), base64.b64decode(blob["body"]), None))
r0 = next(x for x in rep["rows"] if x["in_v"])
check("the sealed report: one row per company with flags, B1, forecasts, returns by span, lists, labels",
      len(rep["rows"]) == N and r0["nm"].startswith("Later Bio") and "E_haiku45" in r0["forecasts"] and "L_sonnet55" in r0["forecasts"]
      and set(r0["ret"]) == {"6m", "12m", "14m", "months 1-6", "months 7-12", "months 13-14"} and rep["labels"]["P1"] == "ahead"
      and any("P1" in x["lists"] for x in rep["rows"]) and "Later Bio" not in open(os.path.join(out_dir, "names_report.bin")).read())

# ----------------------------------------------------------------------------------------- every figure of 'full'
def ref_returns(a, b):
    ds = sorted(d for _ym, d in days if a <= d < b)
    acc = {c: 1.0 for c in comp}
    for d in ds:
        f = json.load(gzip.open(os.path.join(os.environ["TM_RETURNS"], "%s.json.gz" % d), "rt"))
        for c in acc:
            acc[c] *= 1 + f[c][0]
    return {c: v - 1 for c, v in acc.items()}


SPANS = [("6m", "2025-09-30", "2026-03-31"), ("12m", "2025-09-30", "2026-09-30"), ("14m", "2025-09-30", "2026-11-30"),
         ("months 1-6", "2025-09-30", "2026-03-31"), ("months 7-12", "2026-03-31", "2026-09-30"), ("months 13-14", "2026-09-30", "2026-11-30")]
RET = {n: ref_returns(a, b) for n, a, b in SPANS}
EX = {n: {c: v - sum(r.values()) / len(r) for c, v in r.items()} for n, r in RET.items()}
trail = ref_returns("2024-12-31", "2025-09-30")
tmed = sorted(trail.values())[len(trail) // 2]
NR = {c for c in comp if trail[c] < tmed}
order_ = [r["cik"] for r in rows]
mcr = {r["cik"]: r["mc"] for r in rows}
b1r = B.outputs(st, "B1", "haiku45")
VV = [c for c in order_ if c in b1r and b1r[c]["event"] in ("phase 3 result", "phase 2 result", "FDA decision") and b1r[c]["event_quote_found"]]
b2r = B.outputs(st, "B2", "opus46")
er = {rd: B.outputs(st, "E", rd) for rd in ("haiku45", "opus46")}
nmr = {rd: B.outputs(st, "N", rd) for rd in ("haiku45", "opus46", "sonnet55")}
lor = B.outputs(st, "L", "sonnet55")


def ref_stats(picks, pool, exc):
    n = len(picks)
    v = sorted((exc[c] for c in picks), reverse=True)
    m = sum(v) / n
    srt = sorted(v)
    mid = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
    if set(pool) <= set(picks):
        return (m, sum(1 for x in v if x > 0), mid, [sum(v[k:]) / (n - k) if n > k else None for k in (1, 2, 3)], None)
    rnd = random.Random(20261229)
    below = sum(1 for _ in range(B.DRAWS) if sum(exc[c] for c in rnd.sample(pool, n)) / n < m)
    return (m, sum(1 for x in v if x > 0), mid, [sum(v[k:]) / (n - k) if n > k else None for k in (1, 2, 3)], below / B.DRAWS)


def p1_ref(chance, among=None):
    pool = [c for c in VV if c in NR and b1r[c]["runway"] >= 4 and c in chance and (among is None or c in among)]
    if len(pool) < 10:
        return None, pool
    return sorted(pool, key=lambda c: (-chance[c], -b1r[c]["p_on_time"], mcr[c], int(c)))[:20], pool


def beat_ref(pool, score):
    pool = [c for c in pool if c in score]
    return sorted(pool, key=lambda c: (-score[c], mcr[c], int(c)))[:20], pool


def pc1(x):
    return "n/a" if x is None else "%+.1f%%" % (100 * x)


def block(text, head):
    ls = text.split("\n")
    i = next(k for k, x in enumerate(ls) if x.strip().startswith(head))
    return ls[i], ls[i + 1:i + 7]


def check_list(name, head, picks, pool):
    hd, body = block(t, head)
    ok_ = hd.strip().endswith("%d picks from a pool of %d" % (len(picks), len(pool)))
    for (span, _a, _b), line in zip(SPANS, body):
        m, ah, mid, wo, pl = ref_stats(picks, pool, EX[span])
        want = "%-12s mean excess %s, %d of %d ahead, middle pick %s, without the best 1/2/3 %s / %s / %s, %s" % (
            span, pc1(m), ah, len(picks), pc1(mid), pc1(wo[0]), pc1(wo[1]), pc1(wo[2]),
            "the list is its whole pool: no place among random lists" if pl is None else "ahead of %.1f%% of random lists" % (100 * pl))
        ok_ = ok_ and line.strip() == want
        if line.strip() != want or not ok_:
            print("  want:", want, "\n  got: ", line.strip())
    check("figures of %s: pool, picks, mean, ahead, middle, without the best 1/2/3, place from its own pool, six spans" % name, ok_, hd)


P1r, P1p = p1_ref({c: b1r[c]["p_success"] for c in VV})
check_list("P1", "P1, event list", P1r, P1p)
for rd in ("haiku45", "opus46"):
    l_, p_ = p1_ref({c: x["p_success"] for c, x in er[rd].items()})
    check_list("P1 beside, arm E %s" % rd, "beside it, the same rule on arm E (%s" % rd, l_, p_)
l_, p_ = p1_ref({c: x["p_success"] for c, x in b2r.items()}, among=set(b2r))
check("P1b's pool lies inside B2's companies (V larger than 120)", len(VV) > 120 and len(b2r) == 120 and set(p_) <= set(b2r))
check_list("P1b", "P1b (B2", l_, p_)
P2r, P2p = beat_ref([c for c in order_ if c in b1r and c in NR], {c: x["p_beat"] for c, x in b1r.items()})
check_list("P2", "P2, reading list", P2r, P2p)
l_, p_ = beat_ref(P2p, {c: x["p_beat"] for c, x in nmr["haiku45"].items()})
check_list("P2 beside, name-only", "beside it, the same rule on haiku45's name-only", l_, p_)
P0r, P0p = beat_ref([c for c in order_ if c in NR], {c: x["p_beat"] for c, x in nmr["haiku45"].items()})
check_list("P0", "P0, name list", P0r, P0p)
check("P0's and P2's pools hold only companies that had not risen", set(P0p) <= NR and set(P2p) <= NR and len(P0p) == len(NR))
allm = "; ".join("%s %s / %s" % (n, pc1(sum(RET[n].values()) / len(RET[n])), pc1(B.median(list(RET[n].values())))) for n, _a, _b in SPANS)
check("figures: returns of all companies, mean and median, three windows and three parts", ("returns of all companies (mean / median): " + allm) in t)


def ctext(a, b):
    c = tm.corr_line(a, b, seed=20261229)
    return "%+.2f (90%% %+.2f to %+.2f), n %d" % (c["r"], c["lo"], c["hi"], c["n"])


ib = [c for c in order_ if c in b1r]
want_c = ["  B1 p_beat: " + ctext([b1r[c]["p_beat"] for c in ib], [EX["12m"][c] for c in ib])]
for rd in ("haiku45", "opus46", "sonnet55"):
    ir = [c for c in order_ if c in nmr[rd]]
    want_c.append("  %s name-only p_beat: %s" % (rd, ctext([nmr[rd][c]["p_beat"] for c in ir], [EX["12m"][c] for c in ir])))
want_c += ["  B1 p_success inside V: " + ctext([b1r[c]["p_success"] for c in VV], [EX["12m"][c] for c in VV]),
           "  B1 runway: " + ctext([float(b1r[c]["runway"]) for c in ib], [EX["12m"][c] for c in ib])]
check("figures: rank correlations with their seed", all(w in t.split("\n") for w in want_c), [w for w in want_c if w not in t.split("\n")])
RES = {}
for c in VV:
    if c in lor:
        o = lor[c]
        if o["outcome"] in ("success", "failure") and o["quote_found"] and "2025-09-30" < o["date"] <= "2026-11-30":
            RES[c] = 1 if o["outcome"] == "success" else 0
check("the world holds labels with a quote not found and dates outside the window", len(RES) >= 30
      and any(lor[c]["outcome"] in ("success", "failure") and not lor[c]["quote_found"] for c in lor)
      and any(lor[c]["outcome"] in ("success", "failure") and lor[c]["quote_found"] and lor[c]["date"] > "2026-11-30" for c in lor))
check("figures: resolved events", (" resolved %d" % len(RES)) in t)
for label, f in (("B1 (haiku45, reports)", {c: b1r[c]["p_success"] for c in VV}),
                 ("E (haiku45, event from the name)", {c: x["p_success"] for c, x in er["haiku45"].items()}),
                 ("E (opus46, event from the name)", {c: x["p_success"] for c, x in er["opus46"].items()}),
                 ("B2 (opus46, reports)", {c: x["p_success"] for c, x in b2r.items()})):
    ev = [(f[c], RES[c], b1r[c]["event"]) for c in VV if c in RES and c in f]
    sk, lo_, hi_ = ref_skill(ev, 20261229, B.BOOT_N)
    ys = [e[1] for e in ev]
    bf = sum((e[0] - e[1]) ** 2 for e in ev) / len(ev)
    bu = sum((B.USUAL[e[2]] - e[1]) ** 2 for e in ev) / len(ev)
    rate = sum(ys) / len(ys)
    want = "  %s: resolved %d, Brier %.3f; usual rates %.3f; hindsight rate %.2f -> %.3f; skill %+.2f (90%% %+.2f to %+.2f)" % (
        label, len(ev), bf, bu, rate, sum((rate - y) ** 2 for y in ys) / len(ys), sk, lo_, hi_)
    bands = []
    for a, b, nb in ((0.0, 0.40, "under 0.40"), (0.40, 0.70, "0.40 to 0.69"), (0.70, 1.01, "0.70 and over")):
        yy = [e[1] for e in ev if a <= e[0] < b]
        bands.append("%s: %d events, %s success" % (nb, len(yy), "%.0f%%" % (100.0 * sum(yy) / len(yy)) if yy else "n/a"))
    check("figures: Brier, usual rates, hindsight rate, skill and its 90%% interval, bands of %s" % label,
          want in t.split("\n") and ("    forecast against outcome: " + "; ".join(bands)) in t.split("\n"), want)
PUB = {}
for c in VV:
    if c in lor:
        o = lor[c]
        if o["outcome"] in ("success", "failure", "mixed") and o["quote_found"] and "2025-09-30" < o["date"] <= "2026-11-30":
            PUB[c] = 1 if o["date"] <= "2026-09-30" else 0
        elif o["outcome"] == "not yet":
            PUB[c] = 0
for label, f in (("B1", {c: b1r[c]["p_on_time"] for c in VV}), ("B2", {c: x["p_on_time"] for c, x in b2r.items()})):
    ids = [c for c in VV if c in PUB and c in f]
    want = "  p_on_time of %s against 'outcome public by 2026-09-30': %d events, %d public, Brier %.3f" % (
        label, len(ids), sum(PUB[c] for c in ids), sum((f[c] - PUB[c]) ** 2 for c in ids) / len(ids))
    check("figures: the on-time table of %s ('not yet' never public; dates in the window)" % label, want in t.split("\n"), want)
for o_ in ("success", "failure", "not yet"):
    ids = [c for c in VV if c in lor and lor[c]["outcome"] == o_ and (o_ == "not yet" or c in RES)]
    want = "  12-month excess of V's companies with outcome '%s': %d, mean %s, median %s (described)" % (
        o_, len(ids), pc1(sum(EX["12m"][c] for c in ids) / len(ids)), pc1(B.median([EX["12m"][c] for c in ids])))
    check("figures: the table by outcome (%s), 12-month excess" % o_, want in t.split("\n"), want)
fr = B.ret_frame(st, rows)
c0 = rows[5]["cik"]
prod = (1 + fr["ret"]["months 1-6"][c0]) * (1 + fr["ret"]["months 7-12"][c0]) * (1 + fr["ret"]["months 13-14"][c0]) - 1
check("the three parts do not overlap and make up the 14 months", abs(prod - fr["ret"]["14m"][c0]) < 1e-9
      and abs(sum(fr["ex"]["12m"].values())) < 1e-9)
keep_parts = B.PARTS
B.PARTS = (("months 13-15", "2026-09-30", "2026-12-15"),)
check("no window of the biotech part ends after 2026-11-30", stopped(B.ret_frame, st, rows))
B.PARTS = keep_parts
lm, _ = B.score_cmd("memory")
check("memory: correlations of the three name-only readers, outside shares, no reading label", sum(1 for x in lm if "name-only p_beat against the 12m" in x) == 3
      and sum(1 for x in lm if "'outside' note names something" in x) == 3 and "LABELLED" not in "\n".join(lm))

# a reader whose outside notes show knowledge of later events in more than 5% of its replies gets no label
real_outputs = B.outputs


def leaky(store, arm, reader):
    o = real_outputs(store, arm, reader)
    if (arm, reader) == ("E", "haiku45"):
        ks = sorted(o)[: len(o) // 4]
        o = {c: (dict(v, outside="I know the trial read out in 2026.") if c in ks else v) for c, v in o.items()}
    return o


B.outputs = leaky
t5 = "\n".join(B.score_cmd("full")[0])
check("the 5% rule: no label for haiku45's arms", "MORE THAN 5%" in t5 and "NO LABEL for list P1" in t5 and "NO LABEL for B1's chances" in t5
      and "LABELLED READING" not in t5, t5[-1500:])
B.outputs = real_outputs

# a world without any relation: nothing is called ahead
write_returns(null=True)
tn = "\n".join(B.score_cmd("lists")[0])
check("no relation planted: no label is printed by 'lists' and P1 is not ahead in 'full'",
      "LABELLED" not in tn and "reading 2 (list P1 at 12 months, this one stand and period): ahead" not in "\n".join(B.score_cmd("full")[0]))

lp, rcp = tm.chain_cmd("bscore:memory", 5, out_dir)
check("plan item bscore writes its report in its own folder", rcp == 0 and os.path.exists(os.path.join(out_dir, "bscore_memory", "names_report.bin")))

shutil.copytree(os.environ["TM_STORE"], os.path.join(W, "store_k"))
stk = J.Store(os.path.join(W, "store_k"), "test-password")
ck = vr[1]["cik"]
stk.write("%s/%s_1_1.bin" % (B.tries_dir("L", "sonnet55"), ck), {"cik": ck, "settings_key": "another key", "valid": False})
stk.write(B.out_rel("E", "sonnet55", ck), {"cik": ck, "settings_key": "another key", "valid": True, "reply": {}})
check("round 2 (bio2): tries under another settings key are not counted; done() needs the present key",
      ck not in B.tries_count(stk, "L", "sonnet55") and not B.done(stk, "E", "sonnet55", ck, B.settings("E", "sonnet55")["key"])
      and B.done(stk, "E", "haiku45", ck, B.settings("E", "haiku45")["key"]))
os.environ["TM_STORE"] = os.path.join(W, "store_k")
stub(mode="outrange")
stt0 = B.new_state()
before_t = len(stk.listdir(B.tries_dir("B2", "opus46")))
B.one_call("B2", "opus46", vr[2], "x", stk, stt0, prior=2)
check("round 2: a company with two failed tries stored gets one new try only", stt0["calls"] == 1
      and len(stk.listdir(B.tries_dir("B2", "opus46"))) == before_t + 1)
os.environ["TM_STORE"] = os.path.join(W, "store")
real_main, real_chain = B.main, B.chain_cmd
B.main = lambda *a, **k: (_ for _ in ()).throw(ValueError("a path /store/bio/3001.bin"))
B.chain_cmd = B.main
o_m = os.path.join(W, "o_main")
rcm = tm.main(["bio-count", "--out", o_m])
lcm, rcc = tm.chain_cmd("bscore:memory", 5, o_m)
smain = open(os.path.join(o_m, "status.md")).read()
check("round 2: tm.py prints the type of an unexpected biotech error only (steps and chains)",
      rcm == 1 and smain.strip() == "ERROR: ValueError" and rcc == 1 and lcm == ["ERROR: ValueError"])
B.main, B.chain_cmd = real_main, real_chain
real_ev = B.event_calls_cmd
B.event_calls_cmd = lambda *a, **k: (_ for _ in ()).throw(ValueError("a path /store/bio/3001.bin"))
lx, rcx = B.chain_cmd(["blabel:sonnet55"], 5, W)
check("an unexpected error prints its type only (no traceback, no path, no number)", rcx == 1 and "ERROR: ValueError" in lx
      and "3001" not in "\n".join(lx) and "Traceback" not in "\n".join(lx))
B.event_calls_cmd = real_ev

shutil.rmtree(W, ignore_errors=True)
print("tm_bio2_smoke: %d ok, %d failed" % (OK, FAIL))
sys.exit(1 if FAIL else 0)
