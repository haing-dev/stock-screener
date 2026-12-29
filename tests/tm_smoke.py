#!/usr/bin/env python3
"""Offline test of the time-machine harness (tools/equity/timemachine/tm.py) on an invented world: an invented panel,
grid and return files, invented company files, and a fake command line tool (tests/tm_stub_claude.py). No network, no
model. It plants what the harness must find (a reader that 'remembers', tight companies that later rise) and what
it must refuse (tools, another model, numbers out of range, a window that ends too late)."""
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
W = tempfile.mkdtemp(prefix="tm_smoke_")
os.environ.update(DESK_SITE_PASSWORD="test-password", TM_STORE=os.path.join(W, "store"), TM_RETURNS=os.path.join(W, "ret"),
                  DESK_CLAUDE_BIN=os.path.join(ROOT, "tests", "tm_stub_claude.py"), TM_STUB_FILE=os.path.join(W, "stub.json"),
                  TM_SEC_CACHE=os.path.join(W, "sec"), RUNNER_TEMP=W)
os.chmod(os.environ["DESK_CLAUDE_BIN"], 0o755)

import desks.judge as J  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tools", "equity", "timemachine"))
import tm  # noqa: E402
tm.BOOT_N, tm.PERM_N, tm.DRAWS = 300, 600, 1500      # fewer draws than a real run: the test reads signs and labels

OK = FAIL = 0


def check(name, cond, note=""):
    global OK, FAIL
    if cond:
        OK += 1
    else:
        FAIL += 1
        print("FAIL: %s %s" % (name, note))


# ----------------------------------------------------------------------------------------- the frozen texts
PINS = {"tm_analyst_v1.md": "c05b37bd5ee54ba5a9d79b08cd11ad0edc1adc796afae467ae4bfd51a00d9bcf",
        "tm_doc_v1.md": "04ffbf1cc62fc864b4621b696da253bf39ba0bd3e0cb30a5d13b3b81b1e52bb9",
        "tm_name_v1.md": "fac52cc463c0ec8d544a0fbe2beaeeb684ebf1f16046496a1f71e89d402bca14",
        "tm_system_v1.txt": "b7d205516c997f74869ce87f21eeb386648a8a41e3ea0edea5570e8a668b3fe3"}
for n, hx in PINS.items():
    check("text %s is the registered one" % n, hashlib.sha256(open(os.path.join(tm.HERE, "briefs", n), "rb").read()).hexdigest() == hx)
check("the step list is the registered one", hashlib.sha256(open(os.path.join(tm.HERE, "steps_v1.json"), "rb").read()).hexdigest()
      == "6a8111c63cd904252cd3641baebf57da3453224833fed17ebf43d1b597d319d2" and len(tm.steps()) == 42)
check("the doc brief carries the steps and the stand", "   - Large transformers" in tm.brief("doc") and "{" not in tm.brief("doc").split("## Output")[0]
      and "today is 2025-09-30" in tm.brief("name"))

# ----------------------------------------------------------------------------------------- an invented world
rnd = random.Random(7)
days = []
for ym in ["2024-12"] + ["2025-%02d" % m for m in range(1, 13)] + ["2026-%02d" % m for m in range(1, 13)]:
    y, m = int(ym[:4]), int(ym[5:])
    last = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    if ym != "2024-12":
        days.append((ym, "%s-15" % ym))
    if ym != "2026-12":
        days.append((ym, "%s-%02d" % (ym, last)))
grid = [{"ym": ym, "d": d, "e": d} for ym, d in days]
os.makedirs(os.path.join(W, "panel"))
os.makedirs(os.environ["TM_RETURNS"])
with gzip.open(os.path.join(W, "grid.json.gz"), "wt") as f:
    json.dump(grid, f)
J.GRID_FILE, J.PANEL_DIR = os.path.join(W, "grid.json.gz"), os.path.join(W, "panel")
SICS = [3559, 3572, 3674, 3823, 5045, 5065, 3357, 3443, 3511, 3561, 3585, 3621, 3691, 1623, 1731, 8711, 4911, 4922, 4931, 4991]
STEPS = tm.steps()
comp, truth, kind, stepof = {}, {}, {}, {}
N = 240
for k in range(N):
    cik = str(1001 + k)
    comp[cik] = {"tk": "T%03d" % k, "nm": "Later Name %d" % k, "sic": str(SICS[k % len(SICS)]), "mc": 1e9 * (N - k) + k,
                 "px": 20.0, "adv": 5e6}
    kind[cik] = ["alloc", "idle", "plain", "plain", "noquote", "plain"][k % 6]
    stepof[cik] = STEPS[(k // 6) % 12]
    truth[cik] = rnd.random() * 0.5 + (0.5 if kind[cik] == "alloc" else 0.0 if kind[cik] == "idle" else 0.25)
comp["9001"] = {"tk": "OUT1", "nm": "A retailer", "sic": "5311", "mc": 5e11, "px": 20.0, "adv": 5e6}
comp["9002"] = {"tk": "OUT2", "nm": "Too cheap", "sic": "3674", "mc": 5e9, "px": 2.0, "adv": 5e6}
comp["9003"] = {"tk": "OUT3", "nm": "Too thin", "sic": "3674", "mc": 5e9, "px": 20.0, "adv": 1e5}
with gzip.open(os.path.join(W, "panel", "2025-09-30.json.gz"), "wt") as f:
    json.dump({"companies": comp}, f)
with gzip.open(os.path.join(W, "panel", "2026-12-15.json.gz"), "wt") as f:
    json.dump({"companies": {c: v for c, v in comp.items() if c != "1005"}}, f)
PRE = {c: rnd.gauss(0.0, 0.05) for c in comp}


def write_returns(null=False):
    for _ym, d in days:
        rec = {}
        for c in comp:
            if d < "2025-09-30":
                r = PRE[c] / 3 + rnd.gauss(0, 0.01)
            else:
                r = (0.0 if null else 0.03 * (truth.get(c, 0.5) - 0.5)) + rnd.gauss(0, 0.02)
            rec[c] = [r, None]
        if d == "2025-11-15":
            rec["1003"] = [-0.30, "haircut"]
            del rec["1004"]
        with gzip.open(os.path.join(os.environ["TM_RETURNS"], "%s.json.gz" % d), "wt") as f:
            json.dump(rec, f)


write_returns()
future = {}
rows = tm.universe()


def fake_file(arm, row, sf, store):
    name = "Old Name %s" % row["cik"]
    head = "# %s (%s)\n\nIndustry group: %s." % (name, row["tk"], row["grp"])
    if arm == "name":
        return head + "\n", None
    if row["cik"] == "1010":
        return None, "business section under 800 words"
    say = {"alloc": "Demand exceeded our capacity and customers were placed on allocation during the year.",
           "idle": "Orders fell, we carried idle capacity and prices fell in most product lines.",
           "plain": "Supply and demand were in balance across our markets this year.", "noquote": "NOQUOTE."}[kind[row["cik"]]]
    return "%s\n\nFigures: invented.\n\n## Report excerpts\n\n### Business (opening), 10-K\nWe sell into %s. %s\n" % (
        head, stepof[row["cik"]], say), None


tm.company_file = fake_file

# ----------------------------------------------------------------------------------------- the companies of the test
check("companies of the test: floors and industries", len(rows) == N and not any(r["cik"].startswith("900") for r in rows))
check("largest first, sides and desk flag", rows[0]["cik"] == "1001" and {r["side"] for r in rows} == {"hardware", "power"}
      and sum(1 for r in rows if r["desk"]) == sum(1 for r in rows if r["sic"] in ("3559", "3572", "3674", "3823", "5045", "5065")))
check("control sample is fixed and 150", [r["cik"] for r in tm.control_sample(rows)] == [r["cik"] for r in tm.control_sample(list(reversed(rows)))][::-1]
      and len(tm.control_sample(rows)) == 150)
lines = tm.count_cmd()
check("count: no return opened, survivorship line", lines[-1] == "no return was opened by this step"
      and any("newest file (2026-12-15): %d" % (N - 1) in ln for ln in lines), lines[-3:])

# ----------------------------------------------------------------------------------------- returns
ret, info = tm.window_returns(rows, "2025-09-30", "2026-03-31")
per = [d for _ym, d in days if "2025-09-30" <= d < "2026-03-31"]
hand = 1.0
for d in per:
    hand *= 1 + json.load(gzip.open(os.path.join(os.environ["TM_RETURNS"], "%s.json.gz" % d), "rt"))["1001"][0]
check("a window is the product of its periods, the end day's file left out", abs(ret["1001"] - (hand - 1)) < 1e-12 and info["periods"] == len(per) == 12)
f = json.load(gzip.open(os.path.join(os.environ["TM_RETURNS"], "2025-11-15.json.gz"), "rt"))
grp = {r["cik"]: r["grp"] for r in rows}
mates = [f[c][0] for c in grp if grp[c] == grp["1003"] and c in f and f[c][1] != "haircut"]
h3 = 1.0
for d in per:
    v = json.load(gzip.open(os.path.join(os.environ["TM_RETURNS"], "%s.json.gz" % d), "rt")).get("1003")
    h3 *= 1 + (sum(mates) / len(mates) if d == "2025-11-15" else v[0])
check("a stand-in return is replaced by the group's mean and counted", abs(ret["1003"] - (h3 - 1)) < 1e-12 and info["filled"] == 2)
os.rename(os.path.join(os.environ["TM_RETURNS"], "2026-01-15.json.gz"), os.path.join(W, "held.gz"))
check("a missing return file: no window", tm.window_returns(rows, "2025-09-30", "2026-03-31")[0] is None)
os.rename(os.path.join(W, "held.gz"), os.path.join(os.environ["TM_RETURNS"], "2026-01-15.json.gz"))
try:
    tm.window_returns(rows, "2025-09-30", "2026-12-31")
    check("a window that ends after the limit is refused", False)
except tm.Stop:
    check("a window that ends after the limit is refused", True)
check("a day off the grid: no window", tm.window_returns(rows, "2025-09-30", "2026-03-30")[0] is None)
pool0 = tm.not_run(rows)
shutil.copytree(os.environ["TM_RETURNS"], os.path.join(W, "ret_keep"))
for _ym, d in days:
    if d >= "2025-09-30":
        os.remove(os.path.join(os.environ["TM_RETURNS"], "%s.json.gz" % d))
check("'had not run' reads nothing from the stand on", tm.not_run(rows)[0] == pool0[0] and len(pool0[0]) == N // 2)
shutil.rmtree(os.environ["TM_RETURNS"])
shutil.copytree(os.path.join(W, "ret_keep"), os.environ["TM_RETURNS"])

# ----------------------------------------------------------------------------------------- statistics, replies
check("rank correlation", abs(tm.spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1) < 1e-12 and abs(tm.spearman([1, 2, 3, 4], [4, 3, 2, 1]) + 1) < 1e-12
      and abs(tm.spearman([1, 1, 2, 3], [1, 2, 3, 4]) - 0.9486832980505138) < 1e-9 and tm.spearman([1, 1, 1], [1, 2, 3]) is None)
c = tm.corr_line([float(i) for i in range(60)], [float(i) + rnd.gauss(0, 5) for i in range(60)])
check("interval and p of a strong relation", c["lo"] > 0.5 and c["p"] < 0.01 and c["lo"] <= c["r"] <= c["hi"])
t = tm.top_line({str(i): float(i) for i in range(100)}, {str(i): float(i) for i in range(100)}, [str(i) for i in range(100)], {str(i): 1.0 for i in range(100)})
check("the picks are the highest scores; place among random lists", t["picks"][0] == "99" and len(t["picks"]) == 20 and t["place"] > 0.999 and abs(t["mean"] - 89.5) < 1e-9)
good = {"tight": 4, "p_grow": 0.6, "p_beat": 0.7, "why": "x", "outside": "none"}
check("name reply: form", tm.read_name(good)[0] and not tm.read_name(dict(good, tight=6))[0] and not tm.read_name(dict(good, tight=3.5))[0]
      and not tm.read_name(dict(good, p_beat=0.99))[0] and not tm.read_name({k: v for k, v in good.items() if k != "why"})[0]
      and not tm.read_name(dict(good, p_grow=True))[0])
pack = "# A (B)\n\n## Report excerpts\n\n### Business\nWe sell into Large transformers. Demand exceeded our capacity this year.\n"
doc = dict(good, steps=["Large transformers", "Not a step"], tight_quote="Demand exceeded our capacity this year", adding="not said", adding_quote="")
r = tm.read_doc(doc, pack)[2]
check("doc reply: a found quote keeps the score, unknown steps are dropped", r["tight"] == 4 and r["quote_found"] and r["steps"] == ["Large transformers"] and r["steps_unknown"] == 1)
check("doc reply: a quote that is not in the file voids the score", tm.read_doc(dict(doc, tight_quote="these four words are absent"), pack)[2]["tight"] is None
      and tm.read_doc(dict(doc, tight_quote=""), pack)[2]["tight"] is None and tm.read_doc(dict(doc, tight=3, tight_quote=""), pack)[2]["tight"] == 3
      and not tm.read_doc(dict(doc, adding="maybe"), pack)[0] and tm.read_doc(dict(doc, adding="yes", adding_quote="nothing like this here"), pack)[2]["adding"] is None)
check("model names", tm.same_model("claude-opus-4-6", "claude-opus-4-6") and tm.same_model("claude-opus-4-6-20260205", "claude-opus-4-6")
      and tm.same_model("claude-haiku-4-5", "claude-haiku-4-5-20251001") and not tm.same_model("claude-opus-5-5", "claude-opus-4-6")
      and not tm.same_model(None, "claude-opus-4-6") and not tm.same_model("claude-opus-4-60", "claude-opus-4-6"))


# ----------------------------------------------------------------------------------------- calls with the fake tool
def stub(**kw):
    with open(os.environ["TM_STUB_FILE"], "w") as fh:
        json.dump(dict({"mode": "ok", "leak": ["claude-sonnet-5-5"], "future": future}, **kw), fh)


eu12 = tm.excess(rows, tm.window_returns(rows, "2025-09-30", "2026-09-30")[0])[0]
order = sorted(eu12, key=lambda c_: eu12[c_])
future.update({"Old Name %s" % c_: k / float(len(order) - 1) for k, c_ in enumerate(order)})
stub(mode="tools")
ln, rc = tm.calls_cmd("name", "haiku45", 5)
check("a start record with tools stops the run and stores nothing", rc == 1 and any("STOPPED" in x for x in ln)
      and not tm.open_store().listdir("chain/2025-09-30/name/haiku45/out"))
for mode, why in (("othermodel", "the main model is not the model asked for"), ("badjson", "reply is not exactly one JSON object"),
                  ("outrange", "a number is out of its range")):
    stub(mode=mode)
    ln, rc = tm.calls_cmd("name", "opus45", 5, sample=True)
    check("invalid replies (%s) are not stored, and the step says it is not complete" % mode, rc == 2 and not tm.open_store().listdir("chain/2025-09-30/name/opus45/out")
          and any(why in x for x in ln), ln[-4:])
stub(mode="limit")
ln, rc = tm.calls_cmd("name", "haiku45", 5)
check("a usage limit stops the run at once and stores nothing", rc == 1 and any("usage limit was reached" in x and "5-hour limit" in x for x in ln)
      and not tm.open_store().listdir("chain/2025-09-30/name/haiku45/out") and not os.path.isdir(os.path.join(os.environ["TM_STORE"], "chain", "2025-09-30", "name", "haiku45", "tries")), ln[-3:])
stub()
ln, rc = tm.calls_cmd("name", "haiku45", 5)
check("name arm, old reader: every company", rc == 0 and len(tm.open_store().listdir("chain/2025-09-30/name/haiku45/out")) == N, ln)
ln, rc = tm.calls_cmd("name", "haiku45", 5)
check("a second run makes no call", any(x.startswith("calls 0,") for x in ln))
ln, rc = tm.calls_cmd("name", "sonnet55", 5)
check("name arm, control reader: the sample", len(tm.open_store().listdir("chain/2025-09-30/name/sonnet55/out")) == 150)
ln, rc = tm.calls_cmd("name", "opus46", 5, sample=True)
check("name arm, old reader on the sample", len(tm.open_store().listdir("chain/2025-09-30/name/opus46/out")) == 150)
rec = tm.open_store().read("chain/2025-09-30/name/haiku45/out/1001.bin")
check("a stored reply carries its texts' hashes and no clear text on disk", rec["brief_sha"] == tm.sha(tm.brief("name")) and rec["model"] == "claude-haiku-4-5-20251001"
      and b"Old Name" not in open(os.path.join(os.environ["TM_STORE"], "chain", "2025-09-30", "name", "haiku45", "out", "1001.bin"), "rb").read())
out_dir = os.path.join(W, "out")
os.makedirs(out_dir)
ln, rc = tm.score_cmd("memory", out_dir)
txt = "\n".join(ln)
check("memory check: the control shows memory, the old readers are clean", rc == 0 and "the check can see it): yes" in txt
      and "reader haiku45: CLEAN by the rule" in txt and "reader opus46: CLEAN by the rule" in txt, txt[-900:])
check("the status names no company", "Old Name" not in txt and "Later Name" not in txt and "T001" not in txt)
stub(leak=["claude-sonnet-5-5", "claude-opus-4-5-20251101"])
tm.calls_cmd("name", "opus45", 5, sample=True)
txt = "\n".join(tm.score_cmd("memory", None)[0])
check("an old reader that remembers is called not clean", "reader opus45: NOT CLEAN by the rule" in txt and "reader haiku45: CLEAN" in txt)
ln = tm.models_cmd()
check("model check: dated questions", any("sonnet55" in x and "2026-02 right" in x for x in ln) and any("haiku45" in x and "2025-07 unknown" in x for x in ln)
      and any("opus46" in x and "effort medium: valid" in x for x in ln), ln)

# ----------------------------------------------------------------------------------------- the document arms
stub()
ln, rc = tm.calls_cmd("doc", "haiku45", 5)
st = tm.open_store()
check("arm D1: every company with a file", rc == 0 and len(st.listdir("chain/2025-09-30/doc/haiku45/out")) == N - 1
      and any('"business section under 800 words": 1' in x for x in ln), ln)
d1 = tm.outputs(st, "doc", "haiku45")
check("arm D1: quotes checked against the file", d1["1001"]["tight"] == 5 and d1["1002"]["tight"] == 1 and d1["1003"]["tight"] == 3
      and d1["1005"]["tight"] is None and d1["1001"]["steps"] == [STEPS[0]] and d1["1013"]["steps"] == [STEPS[2]])
score, tight, step = tm.d1_score(d1)
check("arm D1 score: own tightness and the step's", score["1001"] > score["1003"] > score["1002"] and len(step) == 12)
short = tm.shortlist(rows, st)
check("the shortlist: 100 that had not run, by score", len(short) == 100 and all(r["cik"] in set(pool0[0]) for r in short))
ln, rc = tm.calls_cmd("doc", "opus46", 5)
check("arm D2 reads the shortlist only", sorted(tm.outputs(st, "doc", "opus46")) == sorted(r["cik"] for r in short))
ln, rc = tm.calls_cmd("name", "opus46", 5, short=True)
check("name arm on the shortlist adds the companies not yet answered", len(st.listdir("chain/2025-09-30/name/opus46/out")) > 150
      and set(r["cik"] for r in short) <= set(tm.outputs(st, "name", "opus46")))
ln, rc = tm.calls_cmd("analyst", "opus46", 5)
check("arm A: three valid runs", rc == 0 and len(st.listdir("chain/2025-09-30/analyst/opus46/out")) == 3, ln)
text, tick, names = tm.analyst_tables(rows, st)
check("arm A's tables: steps, the old names, only companies that had not run", len(names) == 12 and "Old Name" in text and "Later Name" not in text
      and set(tick.values()) <= set(pool0[0]) and "T009" not in tick)
check("arm A reply: form", not tm.read_analyst({"steps": names[:4], "picks": list(tick)[:20], "why": "", "outside": ""}, tick, names)[0]
      and not tm.read_analyst({"steps": names[:5], "picks": list(tick)[:19] + ["NOPE"], "why": "", "outside": ""}, tick, names)[0]
      and tm.read_analyst({"steps": names[:5], "picks": list(tick)[:20], "why": "", "outside": ""}, tick, names)[0])
tm.accel = lambda sf, cik, today: (truth[cik] - 0.5 + rnd.gauss(0, 0.1), rnd.gauss(0, 0.1)) if cik != "1007" else None
ln, rc = tm.score_cmd("full", out_dir)
txt = "\n".join(ln)
check("scoring: planted tight companies are found", rc == 0 and "READING of arm D1 (12m, over all companies, one period): shown for this one period" in txt, txt[-2500:])
stub(leak=["claude-sonnet-5-5", "claude-haiku-4-5-20251001"])
shutil.rmtree(os.path.join(os.environ["TM_STORE"], "chain", "2025-09-30", "name", "haiku45"))
tm.calls_cmd("name", "haiku45", 5)
t2 = "\n".join(tm.score_cmd("d1", None)[0])
check("a reader that is not clean gets no reading label for its arm", "reader haiku45: NOT CLEAN by the rule" in t2
      and "NO READING LABEL for arm D1" in t2 and "READING of arm D1 (12m" not in t2, t2[-1200:])
stub()
shutil.rmtree(os.path.join(os.environ["TM_STORE"], "chain", "2025-09-30", "name", "haiku45"))
tm.calls_cmd("name", "haiku45", 5)
check("scoring: the name-only answers stand beside both document arms", txt.count("from the NAME ALONE") == 2)
check("scoring: arms D2 and A and the business part are read", "ARM D2" in txt and "its 20 picks against the shortlist it read" in txt and "run 3:" in txt
      and "THE BUSINESS ITSELF" in txt and "arm D1 tightness (standing scores) against the change in sales growth" in txt)
check("the full status names no company", "Old Name" not in txt and "Later Name" not in txt)

# the names report opens only with the private key
from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding, rsa  # noqa: E402
from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # noqa: E402
key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
pub = os.path.join(W, "pub.pem")
open(pub, "wb").write(key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
blob = json.loads(tm.sealed_for_lead({"rows": [{"nm": "Old Name 1"}]}, pub))
k = key.decrypt(base64.b64decode(blob["key"]), padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
back = json.loads(AESGCM(k).decrypt(base64.b64decode(blob["nonce"]), base64.b64decode(blob["body"]), None))
rep = open(os.path.join(out_dir, "names_report.bin")).read()
check("the names report is sealed", back["rows"][0]["nm"] == "Old Name 1" and "Old Name" not in rep and "Later Name" not in rep and json.loads(rep)["v"] == 1)

ln, rc = tm.chain_cmd("name:opus46:sample,score:memory", 5, out_dir)
check("a chain runs its steps in order and keeps each score's report", rc == 0 and any(x == "=== score:memory ===" for x in ln)
      and os.path.exists(os.path.join(out_dir, "score_memory", "names_report.bin")) and any("still to do (run the step again): 0" in x for x in ln))
stub(mode="badjson")
ln, rc = tm.chain_cmd("name:opus45,score:memory", 5, out_dir)
check("a chain ends at a calls step that is not complete", rc == 2 and not any(x == "=== score:memory ===" for x in ln) and "the chain ends here" in ln[-1])
stub()

# a world without any relation: nothing may be called shown
write_returns(null=True)
txt = "\n".join(tm.score_cmd("full", None)[0])
check("no relation planted: arm D1 is not called shown (and, with no reader called clean, gets no label)",
      "would have printed 'undecided'" in txt and "READING of arm D1 (12m" not in txt, txt[-1500:])
check("no relation planted: the control no longer shows memory, so no reader is called clean by the rule",
      "the check can see it): NO" in txt and "CLEAN by the rule" not in txt.replace("NOT CLEAN by the rule", ""))

# ----------------------------------------------------------------------------------------- the biotech part (tm-1.1.0)
import subprocess  # noqa: E402
for part in ("tm_bio_smoke.py", "tm_bio2_smoke.py"):
    bio = subprocess.run([sys.executable, os.path.join(ROOT, "tests", part)], capture_output=True, text=True)
    tail = (bio.stdout.strip().splitlines() or [""])[-1]
    check("the biotech part's checks (tests/%s) all pass" % part, bio.returncode == 0 and tail.endswith(" 0 failed"),
          "\n".join(x for x in bio.stdout.splitlines() if x.startswith("FAIL")) + bio.stderr[-600:])
    print(tail)

shutil.rmtree(W, ignore_errors=True)
print("tm_smoke: %d ok, %d failed" % (OK, FAIL))
sys.exit(1 if FAIL else 0)
