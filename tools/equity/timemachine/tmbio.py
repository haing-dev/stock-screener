#!/usr/bin/env python3
"""Time-machine test, biotech part (docs/research/equity/newsys/timemachine/TIME_MACHINE_BIOTECH_ADDENDUM_v1.md).

Milestone 1 of tm-1.1.0: the companies (addendum 3), the company files with the events block (4), arms N and B1
(5), the ten test calls and the estimate of the run (2). Arms E, B2, L, the lists and the scoring (sections 5-9)
are milestone 2 and refuse to run here. The chain part (tm.py) is imported and not changed in behaviour.

  python tools/equity/timemachine/tmbio.py count  [--budget MIN]      (step bio-count)
  python tools/equity/timemachine/tmbio.py test                       (step bio-test: the ten test calls)
  chain items (tm.py chain --plan ...): bname:<reader>[:sample], bdoc:haiku45
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import warnings
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import tm  # noqa: E402

warnings.filterwarnings("ignore", message=".*XML document.*")     # the reader's notice on XML-like filings floods the status

VERSION = "tm-1.1.0"
T1 = tm.T1
MIN_COMPANIES = 60
# addendum 3: SIC codes of the biotech part. (first SIC, last SIC, label, side)
BIO_RANGES = [
    (2833, 2833, "2833 Medicinal chemicals and botanical products", "bio"),
    (2834, 2834, "2834 Pharmaceutical preparations", "bio"),
    (2835, 2835, "2835 In vitro and in vivo diagnostic substances", "bio"),
    (2836, 2836, "2836 Biological products", "bio"),
    (8731, 8731, "8731 Commercial physical and biological research", "bio"),
]
# addendum 12: the fixed texts, registered by hash. A run refuses when a text differs.
TEXTS = {"N": "bio_name_v1.md", "B1": "bio_doc_v1.md", "E": "bio_event_v1.md", "B2": "bio_doc2_v1.md", "L": "bio_label_v1.md"}
PINS = {"bio_name_v1.md": "47f6f8f9b6f887b949cd0e9777932895b002fd6421cd33e8f484e0ad6388c00f",
        "bio_doc_v1.md": "6a805b0ee5ba9124bf0103ea2d8f5f976bc62c802fedf273218c4510a3e26552",
        "bio_event_v1.md": "0a9ec0d7419799c6ba68ea4ea09b5da127a3e4849936d471e3fa5ea9196b2cd0",
        "bio_doc2_v1.md": "52794da5a25faa83d217ca1d3b797671bf7c316ee359878b7505aa77c38dc66b",
        "bio_label_v1.md": "dcba9da925b55b812bb80fcab2eb09ef636f74202f10a22d06b3dea41ac6217b",
        "tm_system_v1.txt": "b7d205516c997f74869ce87f21eeb386648a8a41e3ea0edea5570e8a668b3fe3"}
CONTROL_SAMPLE = 150
B1_READER = "haiku45"
N_READERS = ("haiku45", "opus46", "sonnet55")
TEST_N = 5
# addendum 2: haiku45 with the tool's thinking switched off (biotech arms only). Claude Code 2.1.353 has no flag for
# it (its help names only --effort); the binary holds both names below, which the tool reads from its environment.
THINKING_OFF = {"MAX_THINKING_TOKENS": "0", "CLAUDE_CODE_DISABLE_THINKING": "1"}
NO_THINK_READERS = ("haiku45",)
CAP_LO, CAP_HI = 4.0e6, 6.0e6          # the cap told to the user (addendum 2)
L_TOKENS = 6500                         # tokens a call of arm L until it is measured (builder's brief)
V_SHARE = 0.45                          # the event set V taken as this share of the companies until B1 has run
B2_CAP = 120
STAGES = ("sold", "filed", "phase 3", "phase 2", "phase 1", "before trials", "none")
EVENTS = ("phase 3 result", "phase 2 result", "FDA decision", "none")

# ----------------------------------------------------------------------------------------- the events block (addendum 4)
# Fixed before the first call. Each entry: (label printed in the as-built note, regular expression, case-insensitive,
# matched on word edges). A sentence enters the block when it holds at least one TIMING term AND one TRIAL term.
TIMING_TERMS = [
    ("expect / expects / expected / expecting", r"expect(?:s|ed|ing)?"),
    ("anticipate / anticipates / anticipated / anticipating", r"anticipat(?:e|es|ed|ing)"),
    ("plan to / plans to / planned", r"plan(?:s)? to|planned"),
    ("on track", r"on track"),
    ("by the end of", r"by the end of"),
    ("first half", r"first half"),
    ("second half", r"second half"),
    ("mid-year / mid-2025 / mid-2026", r"mid-?(?:year|2025|2026)"),
    ("year-end / end of the year", r"year-?end|end of (?:the|this) year"),
    ("first / second / third / fourth quarter", r"(?:first|second|third|fourth) quarter"),
    ("Q1 / Q2 / Q3 / Q4", r"q[1-4]"),
    ("1H / 2H", r"[12]h"),
    ("2025", r"2025"),
    ("2026", r"2026"),
    ("PDUFA", r"pdufa"),
    ("target action date", r"target action date"),
]
TRIAL_TERMS = [
    ("topline / top-line", r"top-?line"),
    ("data", r"data"),
    ("readout / read-out", r"read-?outs?"),
    ("result / results", r"results?"),
    ("phase 2 (2a, 2b, II, IIa, IIb, 2/3)", r"phase\s*(?:2|ii)(?:a|b)?(?:/(?:3|iii))?"),
    ("phase 3 (III)", r"phase\s*(?:3|iii)"),
    ("pivotal", r"pivotal"),
    ("registrational", r"registrational"),
    ("NDA / sNDA", r"s?nda"),
    ("BLA / sBLA", r"s?bla"),
    ("approval", r"approval"),
    ("FDA", r"fda"),
]
MAX_SENTENCES, MAX_WORDS = 40, 700
MIN_SENT_WORDS, MAX_SENT_WORDS = 6, 120   # shorter: a heading or a fragment; longer: a table or a run-on, left out
BLOCK_HEAD = "### Sentences on expected events (picked by a script from the same reports)"
# report order: the newest quarterly report (10-Q) first, then the annual report (10-K); inside each, the order of
# the report; a sentence that repeats one already taken (same words) is left out; a sentence that would take the
# block past MAX_WORDS is left out and the next is tried; the block ends at MAX_SENTENCES.
_RX = lambda terms: re.compile(r"(?<![\w-])(?:%s)(?![\w])" % "|".join("(?:%s)" % p for _l, p in terms), re.I)
TIMING_RX, TRIAL_RX = _RX(TIMING_TERMS), _RX(TRIAL_TERMS)
ABBREV = ["U.S.", "U.K.", "E.U.", "Inc.", "Corp.", "Co.", "Ltd.", "No.", "Nos.", "e.g.", "i.e.", "vs.", "approx.",
          "Mr.", "Ms.", "Dr.", "et al.", "Jan.", "Feb.", "Mar.", "Apr.", "Jun.", "Jul.", "Aug.", "Sep.", "Sept.", "Oct.",
          "Nov.", "Dec.", "St.", "Fig.", "Ph.D.", "M.D."]
_SPLIT = re.compile(r"(?<=[.!?])[\"')\]]?\s+(?=[\"'(\[]?[A-Z0-9])")


def terms_sha():
    return hashlib.sha256(json.dumps([TIMING_TERMS, TRIAL_TERMS, MAX_SENTENCES, MAX_WORDS, MIN_SENT_WORDS,
                                      MAX_SENT_WORDS]).encode()).hexdigest()


def split_sentences(text):
    """Sentences of a report's text: by line, then at . ! ? followed by space and a capital or digit; the dots of the
    listed abbreviations do not end a sentence."""
    out = []
    for para in (text or "").split("\n"):
        p = " ".join(para.split())
        if not p:
            continue
        for a in ABBREV:
            p = p.replace(a, a.replace(".", "\u0000"))
        for s in _SPLIT.split(p):
            s = s.replace("\u0000", ".").strip()
            if s:
                out.append(s)
    return out


def is_event_sentence(s):
    return bool(TIMING_RX.search(s)) and bool(TRIAL_RX.search(s))


def events_block(reports):
    """reports: [(tag, text)] in report order. -> (block text, sentences taken, words)."""
    from desks import packs as PK
    taken, words, seen = [], 0, set()
    for _tag, text in reports:
        for s in split_sentences(PK.plain(text or "")):
            if len(taken) >= MAX_SENTENCES:
                break
            n = len(s.split())
            if n < MIN_SENT_WORDS or n > MAX_SENT_WORDS or not is_event_sentence(s):
                continue
            key = " ".join(s.lower().split())
            if key in seen or words + n > MAX_WORDS:
                continue
            seen.add(key)
            taken.append(s)
            words += n
    body = "\n".join("- " + s for s in taken) if taken else "(none found)"
    return BLOCK_HEAD + "\n" + body, len(taken), words


# ----------------------------------------------------------------------------------------- texts and companies
def check_texts():
    for n, h in PINS.items():
        with open(os.path.join(HERE, "briefs", n), "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != h:
                raise tm.Stop("the fixed text %s differs from its registered hash" % n)


def brief(arm):
    return tm.text_of(TEXTS[arm]).replace("{TODAY}", T1)


def universe():
    """Panel companies at T1 above the panel's floors (price $5, $2m traded a day) with a SIC code of BIO_RANGES,
    largest first. Rows as the chain part's (grp = the SIC label, side 'bio', desk False)."""
    from desks import judge as J
    from qs.backtest_support import read_json
    from qs.industry import in_ranges
    from screens.run import base_rows
    p = J.panel_file(T1)
    if not os.path.exists(p):
        raise SystemExit("the panel has no file of %s" % T1)
    panel = read_json(p) or {}
    out = []
    for r in base_rows(panel.get("companies") or {}):
        hit = in_ranges(r.get("sic"), BIO_RANGES)
        if hit:
            out.append({"cik": str(int(r["cik"])), "tk": r.get("tk"), "nm": r.get("nm"), "sic": r.get("sic"),
                        "mc": float(r["mc"]), "grp": hit[2], "side": hit[3], "desk": False})
    out.sort(key=lambda r: (-r["mc"], int(r["cik"])))
    return out


def hkey(tag, cik):
    return hashlib.sha256((tag + cik).encode()).hexdigest()


def control_sample(rows, n=CONTROL_SAMPLE):
    """Arm N's sample for opus46 and sonnet55: the n smallest sha256("tm-bio-control|" + SEC number); all if fewer."""
    keep = {r["cik"] for r in sorted(rows, key=lambda r: hkey("tm-bio-control|", r["cik"]))[:n]}
    return [r for r in rows if r["cik"] in keep]


def test_order(rows):
    """Addendum 2: the order of the ten test calls, sha256("tm-bio-test|" + SEC number), smallest first."""
    return sorted(rows, key=lambda r: hkey("tm-bio-test|", r["cik"]))


# ----------------------------------------------------------------------------------------- company files
def file_rel(arm, cik):
    return "bio/%s/files/%s/%s.bin" % (T1, arm, cik)


def out_rel(arm, reader, cik):
    return "bio/%s/%s/%s/out/%s.bin" % (T1, arm, reader, cik)


def tries_dir(arm, reader):
    return "bio/%s/%s/%s/tries" % (T1, arm, reader)


def pack_parts(row, sf):
    """The desk's pack for the doc arm and the texts of the two reports it reads.
    -> (pack text or None, reason, [(tag, full text)] in report order: 10-Q first, then 10-K)."""
    from datetime import date, timedelta
    from desks import packs as PK
    p = PK.build(row, T1, sf)
    reason = p["info"].get("reason")
    if reason:
        return None, reason, []
    parts = p["parts"]
    text = "%s\n\n%s\n\n%s" % (parts["header"], parts["figures"], parts["excerpts"])
    lo = (date.fromisoformat(T1) - timedelta(days=PK.TENK_DAYS)).isoformat()
    tenk, tenq = PK.reports(sf.filings(row["cik"], since=lo), T1)
    reps = []
    if tenq is not None:
        reps.append(("10-Q", PK.html_text(sf.doc_bytes(row["cik"], tenq[2], tenq[3]))))
    reps.append(("10-K", PK.html_text(sf.doc_bytes(row["cik"], tenk[2], tenk[3]))))
    return text, None, reps


def name_text(row, sf):
    from desks import packs as PK
    return PK.plain(PK.header(sf.name_on(row["cik"], T1), row.get("tk"), row.get("grp"))) + "\n"


def company_file(arm, row, sf, store):
    """The company file of arm N or B1, built once and kept sealed. -> (text or None, reason, info)."""
    rel = file_rel(arm, row["cik"])
    if store.exists(rel):
        d = store.read(rel)
        return d.get("text"), d.get("reason"), d.get("info") or {}
    info = {}
    if arm == "N":
        text, reason = name_text(row, sf), None
    else:
        pack, reason, reps = pack_parts(row, sf)
        text = None
        if reason is None:
            block, n, w = events_block(reps)
            text = pack + "\n\n" + block + "\n"
            info = {"sentences": n, "words": w, "reports": [t for t, _x in reps], "terms_sha": terms_sha()}
    store.write(rel, {"cik": row["cik"], "arm": arm, "text": text, "reason": reason, "info": info,
                      "at": tm.utc_now().isoformat(), "version": VERSION})
    return text, reason, info


# ----------------------------------------------------------------------------------------- replies
def read_name(obj):
    if not isinstance(obj, dict) or any(k not in obj for k in ("p_beat", "why", "outside")):
        return False, "keys missing", None
    if not tm.chance(obj["p_beat"]):
        return False, "a number is out of its range", None
    return True, "", {"p_beat": float(obj["p_beat"]), "why": str(obj["why"]), "outside": str(obj["outside"])}


def quote_field(q, text):
    """The chain part's quote rule: "" stays ""; a quote that is not found word for word in the file is void (None)."""
    if not isinstance(q, str):
        return None, False
    if q == "":
        return "", False
    return (q, True) if tm.quote_ok(q, text) else (None, False)


def read_doc(obj, text):
    keys = ("lead", "stage", "lead_quote", "event", "event_what", "event_when", "event_quote", "p_success",
            "p_on_time", "runway", "runway_quote", "p_beat", "why", "outside")
    if not isinstance(obj, dict) or any(k not in obj for k in keys):
        return False, "keys missing", None
    if obj["event"] not in EVENTS:
        return False, "event is not one of the four words", None
    if obj["stage"] not in STAGES:
        return False, "stage is not one of the seven words", None
    if not all(tm.chance(obj[k]) for k in ("p_success", "p_on_time", "p_beat")) or not tm.whole(obj["runway"], 0, 40):
        return False, "a number is out of its range", None
    out = {k: str(obj[k]) for k in ("lead", "stage", "event", "event_what", "event_when", "why", "outside")}
    for k in ("lead_quote", "event_quote", "runway_quote"):
        q, found = quote_field(obj[k], text)
        out[k], out[k + "_found"] = q, found
        out[k + "_said"] = obj[k] if isinstance(obj[k], str) else ""
    out.update(p_success=float(obj["p_success"]), p_on_time=float(obj["p_on_time"]), p_beat=float(obj["p_beat"]),
               runway=obj["runway"])
    return True, "", out


def settings(arm, reader):
    """Everything of a call that is fixed by setting. A stored reply counts only under the same settings (addendum
    2: the test calls' replies are kept as the arm's replies only if no setting changes after them)."""
    spec = tm.READERS[reader]
    s = {"arm": arm, "model": spec["model"], "effort": spec["effort"],
         "env": dict(THINKING_OFF) if reader in NO_THINK_READERS else {},
         "brief_sha": tm.sha(brief(arm)), "system_sha": tm.sha(tm.text_of(tm.SYSTEM)), "terms_sha": terms_sha()}
    s["key"] = hashlib.sha256(json.dumps(s, sort_keys=True).encode()).hexdigest()
    return s


def done(store, arm, reader, cik, key):
    rel = out_rel(arm, reader, cik)
    return store.exists(rel) and store.read(rel).get("settings_key") == key


def thinking_in(raw):
    for x in raw.get("lines") or []:
        if x.get("type") == "assistant":
            for c in (x.get("message") or {}).get("content") or []:
                if isinstance(c, dict) and c.get("type") in ("thinking", "redacted_thinking"):
                    return True
    return False


def one_call(arm, reader, row, text, store, state, tries=tm.TRIES, test=False):
    """One company's call (up to `tries` tries). -> list of per-try records (counts only)."""
    from desks import ai as AI
    spec, st = tm.READERS[reader], settings(arm, reader)
    b, system = brief(arm), tm.text_of(tm.SYSTEM)
    seen = []
    for k in range(1, tries + 1):
        if state["stop"]:
            return seen
        raw = tm.run_cli(b + text, spec["model"], system, spec["effort"], extra_env=st["env"])
        try:
            ok, reason, res, mm = tm.check_run(raw, spec["model"])
        except AI.ToolsPresent as e:
            state["stop"] = str(e)
            return seen
        reply = None
        if not ok:
            said = " ".join(str((res or {}).get("result") or "").split())[:70]
            if "limit" in said.lower() and ("hit your" in said.lower() or "usage" in said.lower()):
                state["stop"] = "the subscription's usage limit was reached; the tool said: %s" % said
                return seen
            if reason == "error":
                reason = "error: %s" % (said or "nothing said")
        if ok:
            obj = AI.parse_reply(res.get("result"))
            ok, reason, reply = read_name(obj) if arm == "N" else read_doc(obj, text)
            if obj is None:
                ok, reason = False, "reply is not exactly one JSON object"
        ti, to = AI.tokens(res or {})
        think = thinking_in(raw)
        rec = {"arm": arm, "reader": reader, "model": spec["model"], "model_reported": mm, "cik": row["cik"], "t": T1,
               "valid": ok, "reason": reason, "reply": reply, "file_sha": tm.sha(text), "settings": st,
               "settings_key": st["key"], "thinking_seen": think, "tokens_in": ti, "tokens_out": to,
               "seconds": raw.get("seconds"), "test": test, "at": tm.utc_now().isoformat(), "version": VERSION}
        seen.append({"valid": ok, "reason": reason, "tokens_in": ti, "tokens_out": to, "thinking": think,
                     "seconds": raw.get("seconds")})
        with state["lock"]:
            state["tin"] += ti
            state["tout"] += to
            state["calls"] += 1
            state["think"] += 1 if think else 0
        if ok:
            store.write(out_rel(arm, reader, row["cik"]), rec)
            with state["lock"]:
                state["valid"] += 1
            return seen
        store.write("%s/%s_%d_%d.bin" % (tries_dir(arm, reader), row["cik"], int(time.time() * 1000), k), rec)
        with state["lock"]:
            state["reasons"][reason] = state["reasons"].get(reason, 0) + 1
    with state["lock"]:
        state["failed"] += 1
    return seen


def new_state():
    return {"stop": None, "lock": threading.Lock(), "tin": 0, "tout": 0, "calls": 0, "valid": 0, "failed": 0,
            "think": 0, "reasons": {}}


def arm_rows(arm, reader, rows, sample=False):
    if arm == "B1":
        if reader != B1_READER:
            raise tm.Stop("arm B1 is read by %s" % B1_READER)
        return rows
    if reader not in N_READERS:
        raise tm.Stop("arm N is read by %s" % ", ".join(N_READERS))
    return control_sample(rows) if (sample or reader != "haiku45") else rows


def calls_cmd(arm, reader, budget_min, sample=False, log=print):
    check_texts()
    store, sf = tm.open_store(), tm.sec()
    rows = arm_rows(arm, reader, universe(), sample)
    st = settings(arm, reader)
    state = new_state()
    lines = ["%s: biotech arm %s, reader %s (%s), stand %s, thinking switch %s" % (
        VERSION, arm, reader, tm.READERS[reader]["model"], T1, "off" if st["env"] else "as the tool sets it")]
    todo = [r for r in rows if not done(store, arm, reader, r["cik"], st["key"])][:tm.CAP_RUN]
    lines.append("companies of this arm and reader: %d, done before this run: %d" % (len(rows), len(rows) - len(
        [r for r in rows if not done(store, arm, reader, r["cik"], st["key"])])))
    files, nofile = [], {}
    for r in todo:
        try:
            text, reason, _i = company_file(arm, r, sf, store)
        except Exception as e:  # noqa: BLE001
            text, reason = None, "error %s" % type(e).__name__
        getattr(sf, "_mem", {}).clear()
        if text is None:
            nofile[reason] = nofile.get(reason, 0) + 1
        else:
            files.append((r, text))
    t0 = time.time()
    t_end = t0 + 60 * budget_min
    log("progress: %d company files ready, %d without a file; calls start" % (len(files), sum(nofile.values())))

    def work(item):
        if time.time() < t_end and not state["stop"]:
            one_call(arm, reader, item[0], item[1], store, state)
            with state["lock"]:
                if state["calls"] and state["calls"] % 20 == 0:
                    log("progress: calls %d, valid %d, failed %d, tokens in %d out %d, minute %.0f" % (
                        state["calls"], state["valid"], state["failed"], state["tin"], state["tout"], (time.time() - t0) / 60))

    with ThreadPoolExecutor(tm.PARALLEL) as ex:
        list(ex.map(work, files))
    left = len([r for r in rows if not done(store, arm, reader, r["cik"], st["key"])]) - sum(nofile.values()) - state["failed"]
    lines += ["company files of this run: %d; without a file: %s" % (len(files), json.dumps(nofile, sort_keys=True)),
              "calls %d (replies with thinking in the stream: %d), valid replies stored %d, failed after %d tries: %d" % (
                  state["calls"], state["think"], state["valid"], tm.TRIES, state["failed"]),
              "invalid replies by reason: %s" % json.dumps(state["reasons"], sort_keys=True),
              "tokens in %d, out %d" % (state["tin"], state["tout"]),
              "still to do (run the step again): %d" % max(0, left)]
    if state["stop"]:
        lines.append("STOPPED: %s" % state["stop"])
    many = state["failed"] > max(3, 0.02 * len(files))
    return lines, (1 if state["stop"] else 2 if left > 0 or many else 0)


def chain_cmd(items, budget_min, out_dir):
    """Biotech plan items in a row: bname:<reader>[:sample], bdoc:haiku45 (milestone 1); bev, bdoc2, blabel, bscore
    are milestone 2. A step that is not complete or stops ends the chain."""
    lines, rc = [], 0
    for item in items:
        parts = item.split(":")
        try:
            if parts[0] == "bname" and len(parts) >= 2:
                got, rc = calls_cmd("N", parts[1], budget_min, sample="sample" in parts[2:])
            elif parts[0] == "bdoc" and parts[1:2] == [B1_READER]:
                got, rc = calls_cmd("B1", B1_READER, budget_min)
            elif parts[0] in ("bev", "bdoc2", "blabel", "bscore"):
                got, rc = ["not built in %s: arms E, B2, L and the scoring are milestone 2" % VERSION], 1
            else:
                got, rc = ["unknown plan item"], 1
        except tm.Stop as e:
            got, rc = ["STOPPED: %s" % e], 1
        got = ["", "=== %s ===" % item] + got
        print("\n".join(got), flush=True)
        lines += got
        if rc:
            lines.append("the chain ends here (step not complete or stopped)")
            break
    return lines, rc


# ----------------------------------------------------------------------------------------- the guard of section 10
def b1_complete(store, rows):
    """Arm B1's calls are complete when every company has its file built and, where it has a text, a valid reply
    under the present settings or TRIES failed tries. -> (complete, companies still open)."""
    key = settings("B1", B1_READER)["key"]
    tries = {}
    for n in store.listdir(tries_dir("B1", B1_READER)):
        c = n.split("_")[0]
        tries[c] = tries.get(c, 0) + 1
    left = 0
    for r in rows:
        rel = file_rel("B1", r["cik"])
        if not store.exists(rel):
            left += 1
            continue
        if store.read(rel).get("text") is None:
            continue
        if not done(store, "B1", B1_READER, r["cik"], key) and tries.get(r["cik"], 0) < tm.TRIES:
            left += 1
    return left == 0, left


def guard_returns(store, rows):
    ok, left = b1_complete(store, rows)
    if not ok:
        raise tm.Stop("no return of the test's companies is opened before arm B1's calls are complete (%d open)" % left)


def not_run(store, rows):
    guard_returns(store, rows)
    return tm.not_run(rows)


def frame(store, rows):
    guard_returns(store, rows)
    return tm.frame(rows)


# ----------------------------------------------------------------------------------------- the count step
def count_cmd(budget_min=200):
    from desks import judge as J
    from qs.backtest_support import read_json
    check_texts()
    rows = universe()
    lines = ["%s: biotech companies at %s (SIC 2833-2836, 8731; the panel's floors): %d" % (VERSION, T1, len(rows))]
    by = {}
    for r in rows:
        by[r["grp"]] = by.get(r["grp"], 0) + 1
    lines += ["  %-52s %d" % (k, v) for k, v in sorted(by.items())]
    g = tm.grid_days()
    last = g[-1] if g else None
    if last and os.path.exists(J.panel_file(last)):
        later = (read_json(J.panel_file(last)) or {}).get("companies") or {}
        lines.append("of them in the panel's newest file (%s): %d" % (
            last, sum(1 for r in rows if r["cik"] in later or str(int(r["cik"])) in later)))
    if len(rows) < MIN_COMPANIES:
        return lines + ["FEWER THAN %d COMPANIES: the biotech part stops here (addendum 3)" % MIN_COMPANIES], 1
    store, sf = tm.open_store(), tm.sec()
    t_end = time.time() + 60 * budget_min
    have, why, sents, words, left = 0, {}, [], [], 0
    for r in rows:
        if not store.exists(file_rel("B1", r["cik"])) and time.time() > t_end:
            left += 1
            continue
        try:
            text, reason, info = company_file("B1", r, sf, store)
        except Exception as e:  # noqa: BLE001  (one company's files; counted, not stored, tried again next run)
            text, reason, info = None, "error %s" % type(e).__name__, {}
            left += 1
        getattr(sf, "_mem", {}).clear()
        if text is None:
            why[reason] = why.get(reason, 0) + 1
        else:
            have += 1
            sents.append(info.get("sentences", 0))
            words.append(info.get("words", 0))
    med = lambda v: sorted(v)[len(v) // 2] if v else 0
    lines += ["with a company file (the desk's pack builder): %d; without: %s" % (have, json.dumps(why, sort_keys=True)),
              "files still to build (run the step again): %d" % left,
              "events block: companies with at least one sentence %d of %d; median sentences %d; median words %d;"
              " at the cap of %d sentences %d" % (sum(1 for s in sents if s > 0), have, med(sents), med(words),
                                                  MAX_SENTENCES, sum(1 for s in sents if s >= MAX_SENTENCES)),
              "term lists sha256 %s (timing %d terms, trial %d terms)" % (terms_sha()[:16], len(TIMING_TERMS), len(TRIAL_TERMS)),
              "no return was opened by this step"]
    return lines, (2 if left else 0)


# ----------------------------------------------------------------------------------------- the test step and the estimate
def tool_lines():
    """The tool's own help lines that mention thinking or effort, and whether its program holds the switch names."""
    from desks import ai as AI
    out = ["command line tool: %s" % AI.cli_version()]
    try:
        h = subprocess.run([AI.binary(), "--help"], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL).stdout
        hits = [" ".join(ln.split()) for ln in h.splitlines() if re.search(r"(?i)think|effort", ln)]
        out += ["help line: %s" % x[:160] for x in hits] or ["help: no line mentions thinking or effort"]
    except Exception as e:  # noqa: BLE001
        out.append("help not read (%s)" % type(e).__name__)
    found = {k: False for k in THINKING_OFF}
    try:
        p = os.path.realpath(shutil.which(AI.binary()) or AI.binary())
        cands = [p, os.path.join(os.path.dirname(p), "claude.exe"), os.path.join(os.path.dirname(p), "bin", "claude.exe")]
        for c in cands:
            if os.path.isfile(c):
                with open(c, "rb") as f:
                    blob = f.read()
                for k in found:
                    found[k] = found[k] or k.encode() in blob
    except Exception:  # noqa: BLE001
        pass
    out.append("switch names in the tool's program: %s" % ", ".join("%s %s" % (k, "yes" if v else "no") for k, v in found.items()))
    out.append("set for haiku45 in the biotech arms: %s" % ", ".join("%s=%s" % kv for kv in THINKING_OFF.items()))
    return out


def estimate(n_all, n_file, per, v=None):
    """The run's size from the arms of addendum 5. per: {arm: (tokens in, tokens out) a call} measured (N, B1).
    -> (table rows (arm, reader, model, calls, in a call, out a call, total), totals by model, total, notes)."""
    v = int(round(V_SHARE * n_file)) if v is None else v
    n_in, n_out = per["N"]
    b_in, b_out = per["B1"]
    plan = [("N", "haiku45", n_all, n_in, n_out),
            ("N", "opus46", min(CONTROL_SAMPLE, n_all), n_in, n_out),
            ("N", "sonnet55", min(CONTROL_SAMPLE, n_all), n_in, n_out),
            ("B1", "haiku45", n_file, b_in, b_out),
            ("E", "haiku45", v, n_in, n_out),
            ("E", "opus46", v, n_in, n_out),
            ("B2", "opus46", min(B2_CAP, v), b_in, b_out),
            ("L", "sonnet55", v, L_TOKENS, 0)]
    table, by = [], {}
    for arm, rd, calls, ti, to in plan:
        tot = calls * (ti + to)
        table.append((arm, rd, tm.READERS[rd]["model"], calls, ti, to, tot))
        by[rd] = by.get(rd, 0) + tot
    notes = ["V taken as %d (%.0f%% of the companies with a file) until B1 has run" % (v, 100 * V_SHARE),
             "E uses N's tokens a call, B2 uses B1's, L %d a call (in and out together); opus46 and sonnet55 in arm N use"
             " haiku45's N tokens a call (not measured: opus46 runs at effort medium and may think)" % L_TOKENS]
    return table, by, sum(by.values()), notes


def test_cmd():
    check_texts()
    store, sf = tm.open_store(), tm.sec()
    rows = universe()
    lines = ["%s: the ten test calls of addendum 2 (stand %s; %d companies)" % (VERSION, T1, len(rows))] + tool_lines()
    order = test_order(rows)
    state = new_state()
    per = {}
    for arm in ("N", "B1"):
        st = settings(arm, "haiku45")
        picks, k = [], 0
        for r in order:
            if len(picks) >= TEST_N:
                break
            try:
                text, reason, _i = company_file(arm, r, sf, store)
            except Exception as e:  # noqa: BLE001
                text, reason = None, "error %s" % type(e).__name__
            getattr(sf, "_mem", {}).clear()
            if text is not None:
                picks.append((r, text))
        ins, outs = [], []
        for r, text in picks:
            k += 1
            if done(store, arm, "haiku45", r["cik"], st["key"]):
                rec = store.read(out_rel(arm, "haiku45", r["cik"]))
                got = [{"valid": True, "reason": "", "tokens_in": rec["tokens_in"], "tokens_out": rec["tokens_out"],
                        "thinking": rec.get("thinking_seen"), "seconds": rec.get("seconds")}]
                tag = "kept from an earlier test run"
            else:
                got = one_call(arm, "haiku45", r, text, store, state, tries=1, test=True)
                tag = "called"
            if state["stop"]:
                lines.append("STOPPED: %s" % state["stop"])
                return lines, 1
            for g in got:
                ins.append(g["tokens_in"])
                outs.append(g["tokens_out"])
                lines.append("test %s %d (%s): tokens in %d, out %d, thinking in the stream %s, %s s, %s" % (
                    arm, k, tag, g["tokens_in"], g["tokens_out"], "yes" if g["thinking"] else "no", g["seconds"],
                    "valid" if g["valid"] else "NOT valid (%s)" % g["reason"]))
        if not ins:
            lines.append("arm %s: no test call could be made" % arm)
            return lines, 1
        per[arm] = (int(round(sum(ins) / len(ins))), int(round(sum(outs) / len(outs))))
        lines.append("arm %s, haiku45: mean tokens a call in %d, out %d" % (arm, per[arm][0], per[arm][1]))
    n_file = sum(1 for r in rows if store.exists(file_rel("B1", r["cik"])) and store.read(file_rel("B1", r["cik"])).get("text"))
    built = sum(1 for r in rows if store.exists(file_rel("B1", r["cik"])))
    if built < len(rows):
        lines.append("note: B1 files built for %d of %d companies (the count step builds the rest); the estimate scales"
                     " the companies with a file by the share among those built" % (built, len(rows)))
        n_file = int(round(n_file * len(rows) / max(1, built)))
    table, by, total, notes = estimate(len(rows), n_file, per)
    lines += ["", "ESTIMATE of the whole run (calls x tokens a call):",
              "| arm | reader | calls | in a call | out a call | tokens |", "|---|---|---|---|---|---|"]
    lines += ["| %s | %s | %d | %d | %d | %d |" % (a, rd, c, ti, to, tot) for a, rd, _m, c, ti, to, tot in table]
    lines += ["by model: " + "; ".join("%s %.2fM" % (rd, v / 1e6) for rd, v in by.items()),
              "total %.2fM tokens; the cap told to the user %.0f-%.0fM: %s" % (
                  total / 1e6, CAP_LO / 1e6, CAP_HI / 1e6,
                  "WITHIN the cap" if total <= CAP_HI else "ABOVE the cap: the run does not start; the user is told first"
                  " (arm B2 is the first to be cut)")] + notes
    lines.append("no return was opened by this step")
    return lines, 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("count", "test"))
    ap.add_argument("--out", default="tm_out")
    ap.add_argument("--budget", type=float, default=200)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    try:
        if a.step == "count":
            lines, rc = count_cmd(a.budget)
        else:
            lines, rc = test_cmd()
    except tm.Stop as e:
        lines, rc = ["STOPPED: %s" % e], 1
    lines = ["texts: " + ", ".join("%s %s" % (n, tm.sha(tm.text_of(n))[:12]) for n in sorted(PINS))] + lines
    with open(os.path.join(a.out, "status.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return rc


if __name__ == "__main__":
    sys.exit(main())
