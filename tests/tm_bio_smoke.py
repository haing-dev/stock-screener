#!/usr/bin/env python3
"""Offline test of the time-machine test's biotech part (tools/equity/timemachine/tmbio.py, milestone 1 of tm-1.1.0) on
an invented world: an invented panel, grid and return files, invented company files and reports, and the fake command
line tool (tests/tm_stub_claude.py). No network, no model. Run by tests/tm_smoke.py at its end; runs alone too."""
import gzip
import hashlib
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
W = tempfile.mkdtemp(prefix="tm_bio_smoke_")
os.environ.update(DESK_SITE_PASSWORD="test-password", TM_STORE=os.path.join(W, "store"), TM_RETURNS=os.path.join(W, "ret"),
                  DESK_CLAUDE_BIN=os.path.join(ROOT, "tests", "tm_stub_claude.py"), TM_STUB_FILE=os.path.join(W, "stub.json"),
                  TM_SEC_CACHE=os.path.join(W, "sec"), RUNNER_TEMP=W)
os.chmod(os.environ["DESK_CLAUDE_BIN"], 0o755)

import desks.judge as J  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tools", "equity", "timemachine"))
import tm  # noqa: E402
import tmbio as B  # noqa: E402

OK = FAIL = 0


def check(name, cond, note=""):
    global OK, FAIL
    if cond:
        OK += 1
    else:
        FAIL += 1
        print("FAIL: %s %s" % (name, str(note)[:600]))


def stub(**kw):
    with open(os.environ["TM_STUB_FILE"], "w") as fh:
        json.dump(dict({"mode": "ok", "leak": [], "future": {}}, **kw), fh)


# ----------------------------------------------------------------------------------------- the five fixed texts
REG = {"bio_name_v1.md": "47f6f8f9b6f887b949cd0e9777932895b002fd6421cd33e8f484e0ad6388c00f",
       "bio_doc_v1.md": "6a805b0ee5ba9124bf0103ea2d8f5f976bc62c802fedf273218c4510a3e26552",
       "bio_event_v1.md": "0a9ec0d7419799c6ba68ea4ea09b5da127a3e4849936d471e3fa5ea9196b2cd0",
       "bio_doc2_v1.md": "52794da5a25faa83d217ca1d3b797671bf7c316ee359878b7505aa77c38dc66b",
       "bio_label_v1.md": "dcba9da925b55b812bb80fcab2eb09ef636f74202f10a22d06b3dea41ac6217b"}
for n, hx in REG.items():
    check("text %s is the registered one" % n, hashlib.sha256(open(os.path.join(B.HERE, "briefs", n), "rb").read()).hexdigest() == hx
          and B.PINS[n] == hx)
check("the system text is the chain part's", B.PINS["tm_system_v1.txt"] == "b7d205516c997f74869ce87f21eeb386648a8a41e3ea0edea5570e8a668b3fe3")
check("arm texts map to their files", B.TEXTS == {"N": "bio_name_v1.md", "B1": "bio_doc_v1.md", "E": "bio_event_v1.md",
                                                  "B2": "bio_doc2_v1.md", "L": "bio_label_v1.md"})
B.check_texts()
keep = dict(B.PINS)
B.PINS["bio_doc_v1.md"] = "0" * 64
try:
    B.check_texts()
    check("a text that differs from its hash is refused", False)
except tm.Stop:
    check("a text that differs from its hash is refused", True)
B.PINS.clear()
B.PINS.update(keep)
check("the briefs carry the stand", "today is 2025-09-30" in B.brief("N") and "today is 2025-09-30" in B.brief("B1")
      and "{TODAY}" not in B.brief("B1"))

# ----------------------------------------------------------------------------------------- the events block
E = B.is_event_sentence
check("both terms: in; one kind only: out", E("We expect topline data from the trial in the first half of 2026.")
      and not E("We expect revenue to grow next year.") and not E("The FDA reviewed the label.")
      and not E("Our database grew in 2026.") and E("The PDUFA target action date for the NDA is March 3."))
timing_samples = ["We expect", "We anticipate", "We plan to", "on track", "by the end of", "first half", "second half",
                  "mid-2026", "year-end", "third quarter", "Q3", "2H", "2025", "2026", "PDUFA", "target action date"]
trial_samples = ["top-line", "data", "read-out", "results", "Phase 2b", "Phase III", "pivotal", "registrational", "sNDA",
                 "BLA", "approval", "FDA"]
check("one sample per timing term, each found with a trial term", len(timing_samples) == len(B.TIMING_TERMS)
      and all(E("%s the pivotal study goes on." % t) for t in timing_samples), [t for t in timing_samples if not E("%s the pivotal study." % t)])
check("one sample per trial term, each found with a timing term", len(trial_samples) == len(B.TRIAL_TERMS)
      and all(E("We expect the %s soon." % t) for t in trial_samples), [t for t in trial_samples if not E("We expect the %s soon." % t)])
check("words that only contain a term do not count", not E("We expect the dataset to grow.") and not E("We expected the BLAST tool to help.")
      and not E("The phase 1 data came in 2024.") and not E("Q5 data arrive in H3."))
check("sentence splitting keeps U.S. and Inc. inside a sentence",
      B.split_sentences("The U.S. Food and Drug Administration (FDA) set a date. Acme Inc. expects data in 2026.\nNext line here.")
      == ["The U.S. Food and Drug Administration (FDA) set a date.", "Acme Inc. expects data in 2026.", "Next line here."])
q = "We expect topline data from SOLO-3 in the first half of 2026. Revenue was flat. We plan to submit a BLA by year-end."
k = "Our pivotal trial results are expected in the second half of 2025. Short FDA 2026. We expect topline data from SOLO-3 in the first half of 2026."
blk, n, w = B.events_block([("10-Q", q), ("10-K", k)])
lines = blk.split("\n")
check("block: the 10-Q's sentences first, the report's order, repeats and short ones out",
      lines[0] == B.BLOCK_HEAD and lines[1:] == ["- We expect topline data from SOLO-3 in the first half of 2026.",
                                                 "- We plan to submit a BLA by year-end.",
                                                 "- Our pivotal trial results are expected in the second half of 2025."]
      and n == 3, lines)
many = " ".join("We expect data from study %d in 2026." % i for i in range(60))
_b, n2, w2 = B.events_block([("10-K", many)])
check("block: at most 40 sentences", n2 == 40 and w2 == 40 * 8, (n2, w2))
longs = " ".join("We expect data from the study number %d in 2026 %s." % (i, " ".join(["and more"] * 25)) for i in range(20))
_b, n3, w3 = B.events_block([("10-K", longs)])
check("block: at most 700 words", w3 <= 700 and n3 == 700 // 60 and w3 == n3 * 60, (n3, w3))
huge = "We expect data in 2026 " + " ".join(["x"] * 130) + ". We expect data in 2026 from the second trial."
_b, n4, _w = B.events_block([("10-K", huge)])
check("block: a sentence over 120 words is left out", n4 == 1)
check("block: none found", B.events_block([("10-K", "Nothing here.")])[0] == B.BLOCK_HEAD + "\n(none found)")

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
SICS = [2833, 2834, 2835, 2836, 8731]
N = 80
comp = {}
for k in range(N):
    comp[str(2001 + k)] = {"tk": "B%03d" % k, "nm": "Later Bio %d" % k, "sic": str(SICS[k % 5]), "mc": 1e9 * (N - k) + k,
                           "px": 20.0, "adv": 5e6}
comp["9001"] = {"tk": "X1", "nm": "A chip maker", "sic": "3674", "mc": 5e11, "px": 20.0, "adv": 5e6}
comp["9002"] = {"tk": "X2", "nm": "Cheap bio", "sic": "2834", "mc": 5e9, "px": 2.0, "adv": 5e6}
comp["9003"] = {"tk": "X3", "nm": "Thin bio", "sic": "2836", "mc": 5e9, "px": 20.0, "adv": 1e5}
comp["9004"] = {"tk": "X4", "nm": "Near bio", "sic": "2837", "mc": 5e9, "px": 20.0, "adv": 5e6}
comp["9005"] = {"tk": "X5", "nm": "Lab services", "sic": "8734", "mc": 5e9, "px": 20.0, "adv": 5e6}
with gzip.open(os.path.join(W, "panel", "2025-09-30.json.gz"), "wt") as f:
    json.dump({"companies": comp}, f)
with gzip.open(os.path.join(W, "panel", "2026-12-15.json.gz"), "wt") as f:
    json.dump({"companies": {c: v for c, v in comp.items() if c != "2005"}}, f)
for _ym, d in days:
    with gzip.open(os.path.join(os.environ["TM_RETURNS"], "%s.json.gz" % d), "wt") as f:
        json.dump({c: [0.01 * (int(c) % 7 - 3), None] for c in comp}, f)

rows = B.universe()
check("universe: SIC 2833-2836 and 8731 above the floors, largest first", len(rows) == N and rows[0]["cik"] == "2001"
      and not any(r["cik"].startswith("900") for r in rows) and {r["sic"] for r in rows} == {str(s) for s in SICS}
      and all(r["side"] == "bio" and not r["desk"] for r in rows))
check("control sample: fixed by hash, all when fewer than 150", len(B.control_sample(rows)) == N
      and [r["cik"] for r in B.control_sample(rows, 10)] == [r["cik"] for r in rows if r["cik"] in
                                                            {x["cik"] for x in sorted(rows, key=lambda x: hashlib.sha256(("tm-bio-control|" + x["cik"]).encode()).hexdigest())[:10]}])
order = B.test_order(rows)
check("test-call order: sha256 of 'tm-bio-test|' + SEC number", [r["cik"] for r in order] ==
      sorted((r["cik"] for r in rows), key=lambda c: hashlib.sha256(("tm-bio-test|" + c).encode()).hexdigest())
      and [r["cik"] for r in order] != [r["cik"] for r in rows])

NOFILE = {"2010", order[1]["cik"]}


def fake_parts(row, sf):
    if row["cik"] in NOFILE:
        return None, "business section under 800 words", []
    pack = ("# Old Bio %s (%s)\n\nIndustry group: %s.\n\nFigures: invented.\n\n## Report excerpts\n\n### Business (opening), 10-K\n"
            "We develop medicines for rare diseases.\n" % (row["cik"], row["tk"], row["grp"]))
    if int(row["cik"]) % 4 == 0:
        return pack, None, [("10-K", "We sell a product. Revenue grew.")]
    return pack, None, [("10-Q", "We expect topline data from study %s in the first half of 2026. Costs rose." % row["cik"]),
                        ("10-K", "Our pivotal trial results are expected in 2026.")]


B.pack_parts = fake_parts
B.name_text = lambda row, sf: "# Old Bio %s (%s)\n\nIndustry group: %s.\n" % (row["cik"], row["tk"], row["grp"])

# ----------------------------------------------------------------------------------------- replies
st = tm.open_store()
txt = B.company_file("B1", rows[1], None, st)[0]
good = {"lead": "X for Y", "stage": "phase 3", "lead_quote": "", "event": "phase 3 result", "event_what": "A trial.",
        "event_when": "first half of 2026", "event_quote": "We expect topline data from study 2002", "p_success": 0.6,
        "p_on_time": 0.7, "runway": 8, "runway_quote": "", "p_beat": 0.5, "why": "w", "outside": "none"}
ok, why, r = B.read_doc(good, txt)
check("doc reply: valid, a found quote kept", ok and r["event_quote"] == good["event_quote"] and r["event_quote_found"]
      and r["lead_quote"] == "" and not r["lead_quote_found"] and r["runway"] == 8, (ok, why))
ok, why, r = B.read_doc(dict(good, event_quote="these eight words are not in the file", runway_quote="nor are these four words"), txt)
check("doc reply: a quote not found is void, the reply stands", ok and r["event_quote"] is None and r["runway_quote"] is None
      and r["event_quote_said"].startswith("these") and r["p_success"] == 0.6)
check("doc reply: a quote outside the excerpts is void", B.read_doc(dict(good, lead_quote="Industry group: 2834 Pharmaceutical preparations"), txt)[2]["lead_quote"] is None)
check("doc reply: event outside the four words is invalid", not B.read_doc(dict(good, event="phase 1 result"), txt)[0]
      and not B.read_doc(dict(good, event="Phase 3 result"), txt)[0] and B.read_doc(dict(good, event="FDA decision"), txt)[0])
check("doc reply: stage, numbers and keys", not B.read_doc(dict(good, stage="phase 4"), txt)[0]
      and not B.read_doc(dict(good, runway=41), txt)[0] and not B.read_doc(dict(good, runway=2.5), txt)[0]
      and B.read_doc(dict(good, runway=0), txt)[0] and B.read_doc(dict(good, runway=40), txt)[0]
      and not B.read_doc(dict(good, p_success=0.99), txt)[0] and not B.read_doc(dict(good, p_on_time=0.01), txt)[0]
      and not B.read_doc(dict(good, p_beat=True), txt)[0] and not B.read_doc({k: v for k, v in good.items() if k != "runway_quote"}, txt)[0])
check("name reply: form", B.read_name({"p_beat": 0.4, "why": "", "outside": "none"})[0]
      and not B.read_name({"p_beat": 0.99, "why": "", "outside": "none"})[0] and not B.read_name({"p_beat": 0.4, "why": ""})[0]
      and B.read_name({"p_beat": 0.4, "why": "", "outside": "none", "tight": 3})[2] == {"p_beat": 0.4, "why": "", "outside": "none"})

# ----------------------------------------------------------------------------------------- the count step
lc, rc = B.count_cmd()
t = "\n".join(lc)
check("count: companies, SIC lines, newest file, files, block", rc == 0 and "%d" % N in lc[0]
      and "of them in the panel's newest file (2026-12-15): %d" % (N - 1) in t
      and "with a company file (the desk's pack builder): %d" % (N - len(NOFILE)) in t
      and "companies with at least one sentence %d of %d" % (sum(1 for r in rows if r["cik"] not in NOFILE and int(r["cik"]) % 4), N - len(NOFILE)) in t
      and "  2836 Biological products" in t and lc[-1] == "no return was opened by this step", t)
rec = st.read(B.file_rel("B1", rows[2]["cik"]))
check("a company file holds the pack and the block, sealed", B.BLOCK_HEAD in rec["text"] and rec["info"]["sentences"] == 2
      and rec["info"]["reports"] == ["10-Q", "10-K"] and b"Old Bio" not in open(st.path(B.file_rel("B1", rows[2]["cik"])), "rb").read())
few = dict(list(comp.items())[:30])
with gzip.open(os.path.join(W, "panel", "2025-09-30.json.gz"), "wt") as f:
    json.dump({"companies": few}, f)
lf, rcf = B.count_cmd()
check("fewer than 60 companies: the part stops", rcf == 1 and "FEWER THAN 60" in lf[-1])
with gzip.open(os.path.join(W, "panel", "2025-09-30.json.gz"), "wt") as f:
    json.dump({"companies": comp}, f)

# ----------------------------------------------------------------------------------------- the guard of section 10
for fn in (B.frame, B.not_run):
    try:
        fn(st, rows)
        check("no return is read before B1 is complete (%s)" % fn.__name__, False)
    except tm.Stop as e:
        check("no return is read before B1 is complete (%s)" % fn.__name__, "before arm B1" in str(e))
opened = []
real_read = tm.read_period
tm.read_period = lambda d: opened.append(d) or real_read(d)

# ----------------------------------------------------------------------------------------- the test step
stub(mode="limit")
lt0, rc0 = B.test_cmd()
check("test step: a usage limit stops it at once", rc0 == 1 and lt0[-1].startswith("STOPPED: the subscription's usage limit"), lt0[-2:])
fake200 = [{"cik": str(5000 + i)} for i in range(200)]
check("arm N: opus46 and sonnet55 read the sample of 150, haiku45 all, unless asked for the sample",
      len(B.arm_rows("N", "opus46", fake200)) == 150 and len(B.arm_rows("N", "sonnet55", fake200)) == 150
      and len(B.arm_rows("N", "haiku45", fake200)) == 200 and len(B.arm_rows("N", "haiku45", fake200, sample=True)) == 150)
stub(think=True)
lt, rc = B.test_cmd()
t = "\n".join(lt)
tests_n = [x for x in lt if x.startswith("test N ")]
tests_b = [x for x in lt if x.startswith("test B1 ")]
check("test step: five N and five B1 calls, valid, no thinking with the switch off", rc == 0 and len(tests_n) == 5 and len(tests_b) == 5
      and all("thinking in the stream no" in x and x.endswith("valid") for x in tests_n + tests_b), t[-1500:])
first5 = [r["cik"] for r in order[:5]]
first5b = [r["cik"] for r in order if r["cik"] not in NOFILE][:5]
check("test calls: the first companies by the hash order (B1: those with a file)",
      sorted(n[:-4] for n in st.listdir("bio/2025-09-30/N/haiku45/out")) == sorted(first5)
      and sorted(n[:-4] for n in st.listdir("bio/2025-09-30/B1/haiku45/out")) == sorted(first5b))
check("test step: the estimate table and the cap", "ESTIMATE of the whole run" in t and "| B1 | haiku45 | %d |" % (N - len(NOFILE)) in t
      and "| N | opus46 | %d |" % N in t and ("WITHIN the cap" in t or "ABOVE the cap" in t) and lt[-1] == "no return was opened by this step")
check("test step: the tool's lines on thinking are printed", "set for haiku45 in the biotech arms: MAX_THINKING_TOKENS=0" in t
      and "command line tool:" in t)
raw = tm.run_cli(B.brief("N") + "# Old Bio 1 (B1)\n", "claude-haiku-4-5-20251001", tm.text_of(tm.SYSTEM), None)
check("the chain part's calls keep the tool's own setting (the stub thinks there)", B.thinking_in(raw))
B.one_call("N", "opus46", rows[3], "# Old Bio x (B9)\n", st, B.new_state(), tries=1)
check("a reader without the switch: thinking in the stream is recorded", st.read(B.out_rel("N", "opus46", rows[3]["cik"]))["thinking_seen"] is True)
recn = st.read(B.out_rel("N", "haiku45", first5[0]))
check("a stored reply: settings, thinking off, texts' hashes, sealed", recn["settings"]["env"] == B.THINKING_OFF and recn["test"]
      and recn["settings"]["brief_sha"] == tm.sha(B.brief("N")) and recn["thinking_seen"] is False
      and b"Old Bio" not in open(st.path(B.out_rel("N", "haiku45", first5[0])), "rb").read())

# estimate arithmetic
tab, by, tot, _n = B.estimate(200, 180, {"N": (1000, 100), "B1": (9000, 500)})
d = {(a, rd): (c, ti, to, tt) for a, rd, _m, c, ti, to, tt in tab}
check("estimate: calls per arm and tokens a call by the brief's rule", d[("N", "haiku45")] == (200, 1000, 100, 220000)
      and d[("N", "opus46")][0] == 150 and d[("B1", "haiku45")] == (180, 9000, 500, 1710000) and d[("E", "opus46")] == (81, 1000, 100, 89100)
      and d[("B2", "opus46")] == (81, 9000, 500, 769500) and d[("L", "sonnet55")] == (81, 10000, 0, 810000)
      and tot == sum(by.values()) and by["opus46"] == 150 * 1100 + 81 * 1100 + 769500)
tl = {x[0] + x[1]: x for x in B.estimate(200, 180, {"N": (1000, 100), "B1": (9000, 500)}, l_per=1234.4)[0]}
check("estimate: arm L from its measured excerpts once they exist; 'not measured' before",
      tl["Lsonnet55"][4] == 1234 and "arm L: not measured (about 10,000 a call)" in B.estimate(200, 180, {"N": (1, 1), "B1": (1, 1)})[3]
      and any("1234 a call from its excerpts" in x for x in B.estimate(200, 180, {"N": (1, 1), "B1": (1, 1)}, l_per=1234.4)[3]))
check("estimate: B2 is capped at 120", [x for x in B.estimate(600, 600, {"N": (1, 1), "B1": (1, 1)})[0] if x[0] == "B2"][0][3] == 120)

# ----------------------------------------------------------------------------------------- the arms
stub()
ln, rc = B.calls_cmd("N", "haiku45", 5)
check("arm N, haiku45: every company; the five test replies kept (same settings)", rc == 0
      and len(st.listdir("bio/2025-09-30/N/haiku45/out")) == N and any("calls %d " % (N - 5) in x for x in ln), ln)
ln, rc = B.calls_cmd("N", "opus46", 5, sample=True)
check("arm N, opus46: the sample (all when fewer than 150), no thinking switch", len(st.listdir("bio/2025-09-30/N/opus46/out")) == N
      and "thinking switch as the tool sets it" in ln[0] and st.read(B.out_rel("N", "opus46", "2001"))["settings"]["env"] == {})
stub(mode="badevent")
shutil.copytree(os.environ["TM_STORE"], os.path.join(W, "store_try"))
os.environ["TM_STORE"] = os.path.join(W, "store_try")
ln, rc = B.calls_cmd("B1", "haiku45", 5)
check("arm B1: an event outside the four words is not stored and the step is not complete", rc == 2
      and any("event is not one of the four words" in x for x in ln), ln[-4:])
ln2, rc2 = B.calls_cmd("B1", "haiku45", 5)
check("failed tries count per settings key: three under the present key -> no further call (check C1)",
      any(x.startswith("calls 0 ") for x in ln2) and rc2 == 0, ln2[-4:])
keep_off = dict(B.THINKING_OFF)
B.THINKING_OFF["MAX_THINKING_TOKENS"] = "1"
check("tries under other settings do not count", len(B.tries_count(tm.open_store(), "B1", "haiku45")) == 0
      and len(B.tries_count(tm.open_store(), "B1", "haiku45", key=B.settings("B1", "haiku45")["key"])) == 0)
lsc = B.main(["test", "--out", os.path.join(W, "o_try")])
stt = open(os.path.join(W, "o_try", "status.md")).read()
check("a reply stored under other settings stops the step with a plain message (no path, no number)",
      "stored under other settings" in stt and "Traceback" not in stt
      and not any(ch.isdigit() or ch == "/" for ch in [x for x in stt.splitlines() if x.startswith("STOPPED")][-1]), stt[-400:])
try:
    B.calls_cmd("N", "haiku45", 5)
    check("an arm's step stops when a reply is stored under other settings", False)
except tm.Stop as e:
    check("an arm's step stops when a reply is stored under other settings", "stored under other settings" in str(e)
          and not any(ch.isdigit() or ch == "/" for ch in str(e)))
B.THINKING_OFF.clear()
B.THINKING_OFF.update(keep_off)
os.environ["TM_STORE"] = os.path.join(W, "store")
stub(mode="limit")
ln, rc = B.calls_cmd("B1", "haiku45", 5)
check("a usage limit stops the run at once", rc == 1 and any("usage limit was reached" in x for x in ln))
stub(mode="voidquote")
ln, rc = B.calls_cmd("B1", "haiku45", 5)
out = {n[:-4]: st.read("bio/2025-09-30/B1/haiku45/out/" + n)["reply"] for n in st.listdir("bio/2025-09-30/B1/haiku45/out")}
check("arm B1: every company with a file; void quotes kept as void", rc == 0 and len(out) == N - len(NOFILE)
      and sum(1 for c, v in out.items() if c not in first5b and v["event"] != "none" and v["event_quote"] is None) > 40
      and all(v["event_quote"] for c, v in out.items() if c in first5b and v["event"] != "none"), ln[-4:])
check("no return file was opened by the arms or the test step", opened == [])
ok_, left = B.b1_complete(st, rows)
check("B1 complete: the guard opens", ok_ and left == 0)
fr, _w = B.frame(st, rows)
check("after B1, returns can be read", fr is not None and opened)
keep_env = dict(B.THINKING_OFF)
B.THINKING_OFF["MAX_THINKING_TOKENS"] = "1"
check("a changed setting: stored replies no longer count", not B.b1_complete(st, rows)[0])
B.THINKING_OFF.clear()
B.THINKING_OFF.update(keep_env)

# ----------------------------------------------------------------------------------------- plans and the status
lp, rcp = tm.chain_cmd("bname:haiku45,name:haiku45", 5, W)
check("a plan may not mix biotech and chain items", rcp == 1 and "may not mix" in lp[0])
lp, rcp = tm.chain_cmd("bname:haiku45,bscore:nopart", 5, W)
check("a biotech plan runs in order; an unknown item ends it", rcp == 1 and "=== bname:haiku45 ===" in lp and "unknown plan item" in "\n".join(lp))
lp, rcp = tm.chain_cmd("bdoc:opus46", 5, W)
check("bdoc is read by haiku45 only", rcp == 1)
allt = "\n".join(lc + lt + ln + lp)
check("the statuses name no company", "Old Bio" not in allt and "Later Bio" not in allt and "B001" not in allt
      and not any(c in allt for c in first5))

tm.read_period = real_read
shutil.rmtree(W, ignore_errors=True)
print("tm_bio_smoke: %d ok, %d failed" % (OK, FAIL))
sys.exit(1 if FAIL else 0)
