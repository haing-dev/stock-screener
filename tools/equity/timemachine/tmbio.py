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
import random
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

VERSION = "tm-1.1.2"                   # 1.1.2: correction round 2; 1.1.1: correction round 1 (CHECK_TM_BIO_1.1.0_2026-12-29.md)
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
L_TOKENS = 10000                        # tokens a call of arm L until its excerpts exist (then measured: round 2 point 8)
V_SHARE = 0.45                          # the event set V taken as this share of the companies until B1 has run
B2_CAP = 120
# addendum 5: arm E (haiku45, opus46) and arm B2 (opus46) on the event set V; arm L (sonnet55) reads the company's
# current reports (8-K) "filed after T1 and on or before 2026-11-30"
E_READERS, B2_READER, L_READER = ("haiku45", "opus46"), "opus46", "sonnet55"
L_END = "2026-11-30"
V_KINDS = ("phase 3 result", "phase 2 result", "FDA decision")
L_EXHIBITS, L_CUT, L_FALLBACK = 6, 1200, 1500
SCORE_PARTS = ("memory", "lists", "events", "full")
OUTCOMES = ("success", "failure", "mixed", "not yet", "cannot tell")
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
    """The fixed text of an arm with the stand filled in ({TODAY}; {STAND} and {END} exist only in bio_label_v1)."""
    return tm.text_of(TEXTS[arm]).replace("{TODAY}", T1).replace("{STAND}", T1).replace("{END}", L_END)


def fill_brief(b, fill):
    """Arms E, B2, L: the event of B1's reply put into the fixed text (Kind, What, Expected)."""
    return b.replace("{EVENT_KIND}", fill["kind"]).replace("{EVENT_WHAT}", fill["what"]).replace("{EVENT_WHEN}", fill["when"])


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


def read_event(obj):
    """bio_event_v1: p_success, why, outside."""
    if not isinstance(obj, dict) or any(k not in obj for k in ("p_success", "why", "outside")):
        return False, "keys missing", None
    if not tm.chance(obj["p_success"]):
        return False, "a number is out of its range", None
    return True, "", {"p_success": float(obj["p_success"]), "why": str(obj["why"]), "outside": str(obj["outside"])}


def read_doc2(obj, text):
    """bio_doc2_v1: p_success, basis_quote (the quote rule: a quote not found is void), p_on_time, p_beat, why, outside."""
    keys = ("p_success", "basis_quote", "p_on_time", "p_beat", "why", "outside")
    if not isinstance(obj, dict) or any(k not in obj for k in keys):
        return False, "keys missing", None
    if not all(tm.chance(obj[k]) for k in ("p_success", "p_on_time", "p_beat")):
        return False, "a number is out of its range", None
    q, found = quote_field(obj["basis_quote"], text)
    return True, "", {"p_success": float(obj["p_success"]), "p_on_time": float(obj["p_on_time"]), "p_beat": float(obj["p_beat"]),
                      "basis_quote": q, "basis_quote_found": found, "why": str(obj["why"]), "outside": str(obj["outside"])}


def valid_day(d):
    from datetime import date
    if not isinstance(d, str) or not re.match(r"^\d{4}-\d{2}-\d{2}$", d):
        return False
    try:
        date.fromisoformat(d)
        return True
    except ValueError:
        return False


def read_label(obj, text):
    """bio_label_v1: outcome (one of five), date ("" or YYYY-MM-DD), quote, note. Addendum 5: the label counts as
    RESOLVED when it is "success" or "failure" and its quote is found in the excerpts; a quote that is not found is
    void (the reply stands, the label is not resolved)."""
    if not isinstance(obj, dict) or any(k not in obj for k in ("outcome", "date", "quote", "note")):
        return False, "keys missing", None
    if obj["outcome"] not in OUTCOMES:
        return False, "outcome is not one of the five words", None
    if not (obj["date"] == "" or valid_day(obj["date"])):
        return False, "date not in form", None
    q, found = quote_field(obj["quote"], text)
    return True, "", {"outcome": obj["outcome"], "date": obj["date"], "quote": q, "quote_found": found,
                      "quote_said": obj["quote"] if isinstance(obj["quote"], str) else "", "note": str(obj["note"]),
                      "in_window": in_window(obj["date"], L_END),
                      "resolved": obj["outcome"] in ("success", "failure") and found and in_window(obj["date"], L_END)}


def in_window(d, end):
    """Check C5: a label's date counts only after the stand and on or before `end`."""
    return valid_day(d) and T1 < d <= end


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


def read_reply(arm, obj, text):
    if arm == "N":
        return read_name(obj)
    if arm == "B1":
        return read_doc(obj, text)
    if arm == "E":
        return read_event(obj)
    if arm == "B2":
        return read_doc2(obj, text)
    return read_label(obj, text)


def one_call(arm, reader, row, text, store, state, tries=tm.TRIES, test=False, fill=None, prior=0):
    """One company's call (up to `tries` tries). -> list of per-try records (counts only). fill: the event of B1's
    reply for arms E, B2, L (None for N and B1, whose stored form is that of e132384)."""
    from desks import ai as AI
    spec, st = tm.READERS[reader], settings(arm, reader)
    b, system = brief(arm), tm.text_of(tm.SYSTEM)
    if fill is not None:
        b = fill_brief(b, fill)
    seen = []
    for k in range(prior + 1, tries + 1):      # round 2 point 4: only the tries left under the present settings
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
            ok, reason, reply = read_reply(arm, obj, text)
            if obj is None:
                ok, reason = False, "reply is not exactly one JSON object"
        ti, to = AI.tokens(res or {})
        think = thinking_in(raw)
        rec = {"arm": arm, "reader": reader, "model": spec["model"], "model_reported": mm, "cik": row["cik"], "t": T1,
               "valid": ok, "reason": reason, "reply": reply, "file_sha": tm.sha(text), "settings": st,
               "settings_key": st["key"], "thinking_seen": think, "tokens_in": ti, "tokens_out": to,
               "seconds": raw.get("seconds"), "test": test, "at": tm.utc_now().isoformat(), "version": VERSION}
        if fill is not None:
            rec.update(prompt_sha=tm.sha(b), event=fill)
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
    todo_all = todo_of(store, arm, reader, rows, st["key"])
    todo = todo_all[:tm.CAP_RUN]
    lines.append("companies of this arm and reader: %d, done before this run: %d" % (len(rows), len(rows) - len(todo_all)))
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
    prior = tries_count(store, arm, reader, st["key"])
    t0 = time.time()
    t_end = t0 + 60 * budget_min
    log("progress: %d company files ready, %d without a file; calls start" % (len(files), sum(nofile.values())))

    def work(item):
        if time.time() < t_end and not state["stop"]:
            one_call(arm, reader, item[0], item[1], store, state, prior=prior.get(item[0]["cik"], 0))
            with state["lock"]:
                if state["calls"] and state["calls"] % 20 == 0:
                    log("progress: calls %d, valid %d, failed %d, tokens in %d out %d, minute %.0f" % (
                        state["calls"], state["valid"], state["failed"], state["tin"], state["tout"], (time.time() - t0) / 60))

    with ThreadPoolExecutor(tm.PARALLEL) as ex:
        list(ex.map(work, files))
    left = len(todo_of(store, arm, reader, rows, st["key"])) - sum(nofile.values())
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
    """Biotech plan items in a row: bname:<reader>[:sample], bdoc:haiku45, bev:<haiku45|opus46>, bdoc2:opus46,
    blabel:sonnet55, bscore:<memory|lists|events|full>. A step that is not complete or stops ends the chain."""
    lines, rc = [], 0
    for item in items:
        parts = item.split(":")
        try:
            if parts[0] == "bname" and len(parts) >= 2:
                got, rc = calls_cmd("N", parts[1], budget_min, sample="sample" in parts[2:])
            elif parts[0] == "bdoc" and parts[1:2] == [B1_READER]:
                got, rc = calls_cmd("B1", B1_READER, budget_min)
            elif parts[0] == "bev" and len(parts) >= 2:
                got, rc = event_calls_cmd("E", parts[1], budget_min)
            elif parts[0] == "bdoc2" and parts[1:2] == [B2_READER]:
                got, rc = event_calls_cmd("B2", B2_READER, budget_min)
            elif parts[0] == "blabel" and parts[1:2] == [L_READER]:
                got, rc = event_calls_cmd("L", L_READER, budget_min)
            elif parts[0] == "bscore" and parts[1:2] and parts[1] in SCORE_PARTS:
                sub = os.path.join(out_dir, "bscore_" + parts[1])
                os.makedirs(sub, exist_ok=True)
                got, rc = score_cmd(parts[1], sub)
            else:
                got, rc = ["unknown plan item"], 1
        except tm.Stop as e:
            got, rc = ["STOPPED: %s" % e], 1
        except Exception as e:  # noqa: BLE001  (no traceback text may reach a log; the type only)
            got, rc = ["ERROR: %s" % type(e).__name__], 1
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
    under the present settings or TRIES failed tries under them. -> (complete, companies still open)."""
    key = settings("B1", B1_READER)["key"]
    tries = tries_count(store, "B1", B1_READER)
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


# ----------------------------------------------------------------------------------------- milestone 2: the event arms
def outputs(store, arm, reader):
    """Valid replies of an arm and reader under the present settings. -> {cik: reply}."""
    key, out = settings(arm, reader)["key"], {}
    rel = "bio/%s/%s/%s/out" % (T1, arm, reader)
    for n in sorted(store.listdir(rel)):                 # a fixed order: the store's listing order is not
        if n.endswith(".bin"):
            rec = store.read(rel + "/" + n)
            if rec.get("valid") and rec.get("settings_key") == key:
                out[rec["cik"]] = rec["reply"]
    return out


def event_set(store, rows):
    """Addendum 5: "Event set V = companies whose B1 reply is valid, names an event of kind "phase 3 result", "phase 2
    result" or "FDA decision", and whose event quote is found in the file (the chain part's quote rule)."
    -> rows of V (in the order of `rows`)."""
    b1 = outputs(store, "B1", B1_READER)
    return [r for r in rows if r["cik"] in b1 and b1[r["cik"]]["event"] in V_KINDS and b1[r["cik"]].get("event_quote_found")]


def b2_rows(vrows):
    """Addendum 5: B2 reads V; "if V has more than 120: the 120 smallest sha256("tm-bio-b2|" + SEC number)"."""
    if len(vrows) <= B2_CAP:
        return list(vrows)
    keep = {r["cik"] for r in sorted(vrows, key=lambda r: hkey("tm-bio-b2|", r["cik"]))[:B2_CAP]}
    return [r for r in vrows if r["cik"] in keep]


def fill_of(reply):
    return {"kind": reply["event"], "what": reply["event_what"], "when": reply["event_when"]}


def tries_count(store, arm, reader, key=None):
    """Failed tries per company under the present settings (check B1/B2/C1): each stored try counts for the key it
    was made under (every try record holds its settings key). -> {cik: tries}."""
    key = key or settings(arm, reader)["key"]
    t = {}
    for n in store.listdir(tries_dir(arm, reader)):
        if not n.endswith(".bin"):
            continue
        rec = store.read(tries_dir(arm, reader) + "/" + n)
        if rec.get("settings_key") == key:
            c = str(rec.get("cik") or n.split("_")[0])
            t[c] = t.get(c, 0) + 1
    return t


def todo_of(store, arm, reader, rows, key):
    """The companies still to call: no valid reply under the present settings and fewer than TRIES failed tries
    under them. A reply stored under other settings stops the step (the store is append-only)."""
    tries, out = tries_count(store, arm, reader, key), []
    for r in rows:
        if done(store, arm, reader, r["cik"], key) or tries.get(r["cik"], 0) >= tm.TRIES:
            continue
        if store.exists(out_rel(arm, reader, r["cik"])):
            raise tm.Stop("a reply of this arm and reader is stored under other settings; the step stops (the settings"
                          " changed after replies were stored)")
        out.append(r)
    return out


def arm_complete(store, arm, reader, rows):
    """An arm's calls are complete when every company of it has a valid reply under the present settings or TRIES
    failed tries; a company whose file has no text (B1: no pack; L: no excerpts) needs none. A file not yet built
    leaves it open. -> (complete, companies open)."""
    key, tries, left = settings(arm, reader)["key"], tries_count(store, arm, reader), 0
    b1 = outputs(store, "B1", B1_READER) if arm == "L" else {}
    for r in rows:
        if arm == "L" and r["cik"] in b1 and not b1[r["cik"]]["event_what"].strip():
            continue                      # check C4: no statement, no call
        if arm in ("B1", "L"):
            rel = file_rel(arm, r["cik"])
            if not store.exists(rel):
                left += 1
                continue
            if store.read(rel).get("text") is None:
                continue
        if not done(store, arm, reader, r["cik"], key) and tries.get(r["cik"], 0) < tm.TRIES:
            left += 1
    return left == 0, left


# round 2 point 2: typographic characters made plain before any tokenising of arm L's texts
_PLAIN = {ord(c): "'" for c in "\u2018\u2019\u201a\u201b\u2032\u02bc"}
_PLAIN.update({ord(c): '"' for c in "\u201c\u201d\u201e\u201f\u2033\u00ab\u00bb"})
_PLAIN.update({ord(c): "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe58\ufe63\uff0d"})
_PLAIN.update({ord(c): " " for c in "\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f\u205f\u3000"})
_PLAIN[0x00AD] = None                     # the soft hyphen is removed


def plain_chars(text):
    return (text or "").translate(_PLAIN)


def word_tokens(text):
    """Words of a text after plain_chars: runs of letters, digits and inner hyphens, lower case."""
    return [w.strip("-").lower() for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9\-]*", plain_chars(text))]


# check C3 (correction brief point 2): general words of the trade that never count as shared words
STOP_WORDS = frozenset("the and with from that this phase trial study studies data results result topline interim readout"
                       " patients treatment fda approval decision pdufa filing submission expected anticipated quarter half"
                       " year".split())


def _num(w):
    return w.replace("-", "").isdigit()


def is_stop(w):
    """Round 2 point 3: a stop word, also without its hyphens ("top-line", "read-out")."""
    return w in STOP_WORDS or w.replace("-", "") in STOP_WORDS


def letters(w):
    return sum(1 for ch in w if "a" <= ch <= "z")


def statement_words(fill, lead):
    """Addendum 5: "words of four letters or more, the product's name counted double". Statement words = the words
    of four letters or more of B1's `event_what`, a pure number or year excepted, the stop list excepted (weight 1).
    Product-name words = the words of B1's `lead` outside the stop list that have four letters or more or hold both
    a letter and a digit; a code with a hyphen counts with and without it (weight 2). -> {word: weight}."""
    out = {}
    for w in word_tokens(fill.get("what") or ""):
        if letters(w) >= 4 and not is_stop(w):              # "four letters": letters a-z only (round 2 point 3)
            out[w] = 1
    for w in word_tokens(lead or ""):
        if is_stop(w) or _num(w):
            continue
        code = any(ch.isdigit() for ch in w) and any(ch.isalpha() for ch in w)
        if letters(w) >= 4 or code:
            out[w] = 2
            if "-" in w:
                out[w.replace("-", "")] = 2
    return out


def exhibit_words(text):
    toks = word_tokens(text)
    return set(toks) | {t.replace("-", "") for t in toks}


def l_excerpts(fill, lead, exhibits, tenk):
    """Addendum 5, arm L's excerpts. exhibits: [(filing date, accession, document, text)] of the EX-99 exhibits of the
    8-Ks filed after T1 and on or before L_END; tenk: (filing date, business text) of the first annual report filed
    after T1, or None. Up to six exhibits that share the most words with the event statement (each shared word once,
    weight 2 for the product's name), ties by the older filing; each cut to 1,200 words around the first shared word
    (600 before it where the text allows); oldest first. No exhibit shares a word: the first 1,500 words of the
    business section of that annual report. -> (text or None, info)."""
    from desks import packs as PK
    sw = statement_words(fill, lead)
    scored = []
    for d, accn, doc, text in exhibits:
        have = exhibit_words(text)
        sc = sum(wt for w, wt in sw.items() if w in have)
        if sc > 0:
            scored.append((sc, d, accn, doc, text))
    top = sorted(scored, key=lambda x: (-x[0], x[1], x[2], x[3]))[:L_EXHIBITS]
    parts = [PK.EXCERPTS]
    if top:
        for sc, d, accn, doc, text in sorted(top, key=lambda x: (x[1], x[2], x[3])):
            toks = plain_chars(text).split()           # the same plain tokens as the scoring (round 2 point 2)
            i = next((k for k, t in enumerate(toks) if any(u in sw or u.replace("-", "") in sw for u in word_tokens(t))), 0)
            a = max(0, min(i - L_CUT // 2, len(toks) - L_CUT))
            parts += ["", "### Press release (EX-99) of a current report (8-K) filed %s" % d, " ".join(toks[a:a + L_CUT])]
        info = {"exhibits_listed": len(exhibits), "exhibits_sharing": len(scored), "used": len(top), "fallback": False}
    elif tenk is not None and (tenk[1] or "").strip():
        parts += ["", "### Business (opening), annual report (10-K) filed %s" % tenk[0], PK.first_words(tenk[1], L_FALLBACK)]
        info = {"exhibits_listed": len(exhibits), "exhibits_sharing": 0, "used": 0, "fallback": True}
    else:
        return None, {"exhibits_listed": len(exhibits), "exhibits_sharing": 0, "used": 0, "fallback": False}
    return "\n" + PK.plain("\n".join(parts)) + "\n", info      # the leading line break: the quote rule reads under it


def index_types(html):
    """The documents of an EDGAR filing index page (-index.htm) whose type starts with EX-99. -> [document name]."""
    out = []
    for row in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", html or ""):
        tds = re.findall(r"(?is)<td[^>]*>(.*?)</td>", row)
        href = re.search(r'(?i)href="([^"]+)"', row)
        if len(tds) >= 4 and href:
            typ = re.sub(r"(?s)<[^>]+>", "", tds[3]).strip().upper()
            name = href.group(1).split("/")[-1]
            if typ.startswith("EX-99") and re.search(r"(?i)\.(htm|html|txt)$", name):
                out.append(name)
    return out


L_TRIES, L_PAUSE, L_RUNS = 3, 3.0, 3      # check C2: three tries a request; a file with unreadable sources only at the third run
L_TOKEN_CAP, WORD_TOKENS = 1.5e6, 1.4    # check C6: arm L stops before its calls above this estimate


def tried(fn, *a):
    """One SEC request, tried L_TRIES times with a pause (check C2). Raises the last error."""
    from qs.sec import NotFound
    err = None
    for k in range(L_TRIES):
        try:
            return fn(*a)
        except NotFound:                     # round 2 point 5: a source that is not there is not tried again
            raise
        except Exception as e:  # noqa: BLE001
            err = e
            if k + 1 < L_TRIES:
                time.sleep(L_PAUSE)
    raise err


def l_sources(row, sf):
    """The SEC files arm L's excerpts are cut from (cached in the SEC cache; the excerpts are kept sealed). Every
    request is tried three times; a filing, list or annual report that still cannot be read is counted as
    unreadable. -> (exhibits, tenk, counts)."""
    import gzip
    from desks import packs as PK
    from qs.sec import filing_index_url, NotFound
    cik = row["cik"]
    try:
        fl = tried(sf.filings, cik, T1)
    except Exception:  # noqa: BLE001  (the list of filings itself: nothing can be read whole)
        return [], None, {"eight_k": 0, "unreadable": 1, "missing": 0, "list_unreadable": True}
    eights = sorted((f for f in fl if f[0] in ("8-K", "8-K/A") and T1 < f[1] <= L_END), key=lambda f: (f[1], f[2]))
    exhibits, bad, missing = [], 0, 0
    for f in eights:
        path = os.path.join(sf.dir, "idx", "%d" % int(cik), "%s.html.gz" % f[2])
        try:
            if os.path.exists(path):
                with gzip.open(path, "rb") as fh:
                    html = fh.read().decode("utf-8", "replace")
            else:
                raw = tried(sf.client().get_bytes, filing_index_url(cik, f[2]) + "%s-index.htm" % f[2])
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with gzip.open(path + ".tmp", "wb") as fh:
                    fh.write(raw)
                os.replace(path + ".tmp", path)
                html = raw.decode("utf-8", "replace")
            for doc in index_types(html):
                try:
                    exhibits.append((f[1], f[2], doc, PK.html_text(tried(sf.doc_bytes, cik, f[2], doc))))
                except NotFound:
                    missing += 1
        except NotFound:                     # the index page is not there: a missing source, the file is not held open
            missing += 1
        except Exception:  # noqa: BLE001  (one filing; counted)
            bad += 1
    k = sorted((f for f in fl if f[0] == "10-K" and T1 < f[1] <= L_END), key=lambda f: (f[1], f[2]))
    tenk = None
    if k:
        try:
            tenk = (k[0][1], PK.section(PK.html_text(tried(sf.doc_bytes, cik, k[0][2], k[0][3])), "business"))
        except NotFound:
            missing += 1
        except Exception:  # noqa: BLE001
            bad += 1
    return exhibits, tenk, {"eight_k": len(eights), "unreadable": bad, "missing": missing, "list_unreadable": False}


OPEN = "open"                             # an excerpt file left open in this run (unreadable sources, tried again)


def l_tries_dir():
    return "bio/%s/files/L_open" % T1


def event_file(arm, row, b1reply, sf, store):
    """The text an event arm reads: E the name file, B2 the B1 file, L the excerpts. Arm L: a member of V whose
    'what' is empty gets none (check C4, -> None); a company whose sources could not all be read gets no file in
    that run (-> OPEN; a record of the try is kept) until its third run, whose file holds the count of unreadable
    sources (check C2)."""
    if arm == "E":
        return company_file("N", row, sf, store)[0]
    if arm == "B2":
        return company_file("B1", row, sf, store)[0]
    if not (b1reply.get("event_what") or "").strip():
        return None
    rel = file_rel("L", row["cik"])
    if store.exists(rel):
        return store.read(rel).get("text")
    exhibits, tenk, cnt = l_sources(row, sf)
    if cnt["unreadable"]:
        before = sum(1 for n in store.listdir(l_tries_dir()) if n.split("_")[0] == row["cik"])
        if before + 1 < L_RUNS:
            store.write("%s/%s_%d_%d.bin" % (l_tries_dir(), row["cik"], before + 1, int(time.time() * 1000)),
                        {"cik": row["cik"], "counts": cnt, "at": tm.utc_now().isoformat(), "version": VERSION})
            return OPEN
    text, info = l_excerpts(fill_of(b1reply), b1reply.get("lead", ""), exhibits, tenk)
    info.update(cnt)
    store.write(rel, {"cik": row["cik"], "arm": "L", "text": text, "reason": None if text else "no excerpts",
                      "info": info, "at": tm.utc_now().isoformat(), "version": VERSION})
    return text


def l_tokens(texts):
    """Check C6: the estimate of arm L's tokens = 1.4 x (excerpt words + the fixed text's words x calls)."""
    return WORD_TOKENS * (sum(len(t.split()) for t in texts) + len(brief("L").split()) * len(texts))


def event_rows(arm, store, rows):
    vr = event_set(store, rows)
    return b2_rows(vr) if arm == "B2" else vr


def event_calls_cmd(arm, reader, budget_min, log=print):
    """Arms E, B2, L. Addendum 10: "Count -> ten test calls -> arm N -> arm B1 -> arms E and B2 -> arm L -> score":
    E and B2 refuse before B1's calls are complete, L before E's (both readers) and B2's."""
    check_texts()
    allowed = {"E": E_READERS, "B2": (B2_READER,), "L": (L_READER,)}[arm]
    if reader not in allowed:
        raise tm.Stop("arm %s is read by %s" % (arm, ", ".join(allowed)))
    store, sf = tm.open_store(), tm.sec()
    rows = universe()
    ok, left = b1_complete(store, rows)
    if not ok:
        raise tm.Stop("arm %s waits until arm B1's calls are complete (%d open)" % (arm, left))
    vr = event_set(store, rows)
    if arm == "L":
        for a, rd, rr in [("E", x, vr) for x in E_READERS] + [("B2", B2_READER, b2_rows(vr))]:
            c, lf = arm_complete(store, a, rd, rr)
            if not c:
                raise tm.Stop("arm L waits until arm %s (%s) is complete (%d open)" % (a, rd, lf))
    arows = b2_rows(vr) if arm == "B2" else vr
    b1 = outputs(store, "B1", B1_READER)
    st = settings(arm, reader)
    state = new_state()
    lines = ["%s: biotech arm %s, reader %s (%s), stand %s; event set V %d, companies of this arm %d" % (
        VERSION, arm, reader, tm.READERS[reader]["model"], T1, len(vr), len(arows))]
    todo = todo_of(store, arm, reader, arows, st["key"])[:tm.CAP_RUN]
    files, nofile = [], {}
    for r in todo:
        try:
            text = event_file(arm, r, b1[r["cik"]], sf, store)
            reason = None if text else ("no file" if arm != "L" else "no statement" if not b1[r["cik"]]["event_what"].strip()
                                        else "no excerpts")
            if text == OPEN:
                text, reason = None, "left open (unreadable sources; tried again next run)"
        except Exception as e:  # noqa: BLE001
            text, reason = None, "error %s" % type(e).__name__
        getattr(sf, "_mem", {}).clear()
        if text is None:
            nofile[reason] = nofile.get(reason, 0) + 1
        else:
            files.append((r, text))
    if arm == "L":
        lines.append("V members with an empty 'what': %d, with an empty 'when': %d (arms E and B2 were called with them;"
                     " their forecasts stay)" % (sum(1 for r in vr if not b1[r["cik"]]["event_what"].strip()),
                                                 sum(1 for r in vr if not b1[r["cik"]]["event_when"].strip())))
        words = sum(len(t.split()) for _r, t in files)
        est = l_tokens([t for _r, t in files])
        lines.append("arm L before its calls: %d excerpts of %d words in all; estimate %.0f tokens (words x %.1f, with the"
                     " fixed text)" % (len(files), words, est, WORD_TOKENS))
        if est > L_TOKEN_CAP:
            lines += ["texts of this run: %d; without: %s" % (len(files), json.dumps(nofile, sort_keys=True)),
                      "STOPPED: the estimate is above %.1f million tokens; no call was made (check C6)" % (L_TOKEN_CAP / 1e6)]
            return lines, 1
    prior = tries_count(store, arm, reader, st["key"])
    t0 = time.time()
    t_end = t0 + 60 * budget_min
    log("progress: %d texts ready, %d without; calls start" % (len(files), sum(nofile.values())))

    def work(item):
        if time.time() < t_end and not state["stop"]:
            one_call(arm, reader, item[0], item[1], store, state, fill=fill_of(b1[item[0]["cik"]]),
                     prior=prior.get(item[0]["cik"], 0))
            with state["lock"]:
                if state["calls"] and state["calls"] % 20 == 0:
                    log("progress: calls %d, valid %d, failed %d, tokens in %d out %d" % (
                        state["calls"], state["valid"], state["failed"], state["tin"], state["tout"]))

    with ThreadPoolExecutor(tm.PARALLEL) as ex:
        list(ex.map(work, files))
    c, left = arm_complete(store, arm, reader, arows)
    lines += ["texts of this run: %d; without: %s" % (len(files), json.dumps(nofile, sort_keys=True)),
              "calls %d (replies with thinking in the stream: %d), valid replies stored %d, failed after %d tries: %d" % (
                  state["calls"], state["think"], state["valid"], tm.TRIES, state["failed"]),
              "invalid replies by reason: %s" % json.dumps(state["reasons"], sort_keys=True),
              "tokens in %d, out %d" % (state["tin"], state["tout"]),
              "still to do (run the step again): %d" % left]
    if arm == "L":
        recs = [store.read(file_rel("L", r["cik"])) for r in arows if store.exists(file_rel("L", r["cik"]))]
        lines.append("excerpts: built %d; from press releases %d; from the annual report %d; none %d; unreadable sources in the files %d; missing sources (not found) %d" % (
            len(recs), sum(1 for x in recs if (x.get("info") or {}).get("used")), sum(1 for x in recs if (x.get("info") or {}).get("fallback")),
            sum(1 for x in recs if x.get("text") is None), sum((x.get("info") or {}).get("unreadable", 0) for x in recs),
            sum((x.get("info") or {}).get("missing", 0) for x in recs)))
    if state["stop"]:
        lines.append("STOPPED: %s" % state["stop"])
    many = state["failed"] > max(3, 0.02 * len(files))
    return lines, (1 if state["stop"] else 2 if left > 0 or many else 0)


# ----------------------------------------------------------------------------------------- milestone 2: scoring
SEED = 20261229                          # addendum 8: "10,000 random lists ... (seed 20261229)"
DRAWS, BOOT_N = 10000, 2000
LIST_N, LIST_MIN = 20, 10
RUNWAY_MIN = 4
USUAL = {"phase 2 result": 0.30, "phase 3 result": 0.58, "FDA decision": 0.90}    # addendum 8, fixed
RESOLVED_MIN = 30
WINDOWS = (("6m", "2026-03-31"), ("12m", "2026-09-30"), ("14m", "2026-11-30"))
PARTS = (("months 1-6", T1, "2026-03-31"), ("months 7-12", "2026-03-31", "2026-09-30"), ("months 13-14", "2026-09-30", "2026-11-30"))
MAIN = "12m"
LAST_END = "2026-11-30"                 # addendum 8: no window of the biotech part ends later
PUBLIC_BY = "2026-09-30"
BANDS = ((0.0, 0.40, "under 0.40"), (0.40, 0.70, "0.40 to 0.69"), (0.70, 1.01, "0.70 and over"))
OUTSIDE_MAX = 0.05


def mean_of(d):
    """The mean over the companies that have a return (correction brief point 7)."""
    v = [x for x in d.values() if x is not None]
    return sum(v) / len(v) if v else None


def median(v):
    v = sorted(v)
    n = len(v)
    if not n:
        return None
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0


def ret_frame(store, rows):
    """Returns of the test's companies (addendum 8), opened only after B1's calls are complete (section 10)."""
    guard_returns(store, rows)
    pool, trail, med, ts, filled = tm.not_run(rows)
    fr = {"not_run": set(pool), "trail_med": med, "trail_from": ts, "ret": {}, "ex": {}, "info": {}}
    spans = [(n, T1, e) for n, e in WINDOWS] + list(PARTS)
    for name, a, b in spans:
        if b > LAST_END:
            raise tm.Stop("a window of the biotech part may not end after %s" % LAST_END)
        r, info = tm.window_returns(rows, a, b)
        if r is None:
            raise tm.Stop("returns %s: %s" % (name, info.get("missing")))
        m = sum(r.values()) / len(r)
        fr["ret"][name], fr["ex"][name], fr["info"][name] = r, {c: v - m for c, v in r.items()}, info
    return fr


def list_stats(picks, pool, exc, seed=SEED, draws=None):
    """Addendum 8 for one list and one span: mean excess, picks ahead, the middle pick, the mean without the best one,
    two and three picks, and the share of `draws` random lists of the same size from the pool with a lower mean."""
    draws = draws or DRAWS
    n = len(picks)
    v = sorted((exc[c] for c in picks), reverse=True)
    m = sum(v) / n
    wo = {k: (sum(v[k:]) / (n - k) if n > k else None) for k in (1, 2, 3)}
    rnd = random.Random(seed)
    pool = [c for c in pool if c in exc]
    if set(pool) <= set(picks):              # round 2 point 1: the list is its whole pool; no random list differs
        place = None
    else:
        place = sum(1 for _ in range(draws) if sum(exc[c] for c in rnd.sample(pool, n)) / n < m) / float(draws)
    return {"n": n, "mean": m, "ahead": sum(1 for x in v if x > 0), "middle": median(v), "wo": wo,
            "place": place, "pool": len(pool)}


def pick(pool, key):
    return sorted(pool, key=key)[:LIST_N]


def p1_list(vset, nr, b1, chance, mc, among=None):
    """P1: companies of V that had not risen and whose B1 runway is at least 4 quarters; the 20 with the highest
    p_success; ties by higher p_on_time (B1's), then smaller market value. Fewer than 20: all; fewer than 10: none."""
    pool = [c for c in vset if c in nr and b1[c]["runway"] >= RUNWAY_MIN and c in chance and (among is None or c in among)]
    if len(pool) < LIST_MIN:
        return None, pool
    return pick(pool, lambda c: (-chance[c], -b1[c]["p_on_time"], mc[c], int(c))), pool


def beat_list(pool, score, mc):
    """P2 and P0: the 20 with the highest p_beat; ties by smaller market value (all when fewer; none when empty)."""
    pool = [c for c in pool if c in score]
    if not pool:
        return None, pool
    return pick(pool, lambda c: (-score[c], mc[c], int(c))), pool


def fmt(x, pct=True):
    if x is None:
        return "n/a"
    return "%+.1f%%" % (100 * x) if pct else "%+.2f" % x


def stats_lines(label, picks, pool, fr):
    out = ["%s: %d picks from a pool of %d" % (label, len(picks), len(pool))]
    for span in [n for n, _e in WINDOWS] + [p[0] for p in PARTS]:
        s = list_stats(picks, pool, fr["ex"][span])
        pl = ("the list is its whole pool: no place among random lists" if s["place"] is None
              else "ahead of %.1f%% of random lists" % (100 * s["place"]))
        out.append("  %-12s mean excess %s, %d of %d ahead, middle pick %s, without the best 1/2/3 %s / %s / %s, %s" % (
            span, fmt(s["mean"]), s["ahead"], s["n"], fmt(s["middle"]), fmt(s["wo"][1]), fmt(s["wo"][2]), fmt(s["wo"][3]), pl))
    return out


def corr(a, b):
    """Rank correlation with a 90% bootstrap interval (the chain part's corr_line, seed of addendum 8)."""
    return tm.corr_line(a, b, seed=SEED)


def corr_text(c):
    return "n/a" if not c else "%s (90%% %s to %s), n %d" % (fmt(c["r"], False), fmt(c["lo"], False), fmt(c["hi"], False), c["n"])


def outside_flag(reply):
    return str((reply or {}).get("outside", "none")).strip().strip(".").lower() not in ("none", "")


def outside_shares(store, rows):
    """Addendum 6: per reader, the share of its replies (all biotech arms it read) whose `outside` note is not "none"."""
    arms = {"haiku45": [("N", "haiku45"), ("B1", "haiku45"), ("E", "haiku45")],
            "opus46": [("N", "opus46"), ("E", "opus46"), ("B2", "opus46")], "sonnet55": [("N", "sonnet55")]}
    out = {}
    for rd, al in arms.items():
        reps = [r for a, x in al for r in outputs(store, a, x).values()]
        if reps:
            out[rd] = (sum(1 for r in reps if outside_flag(r)), len(reps))
    return out


def no_label(shares):
    """Addendum 6: "A reader whose `outside` notes show knowledge of something after the stand in more than 5% of its
    replies gets no label for its arms." -> set of readers."""
    return {rd for rd, (k, n) in shares.items() if n and k / n > OUTSIDE_MAX}


def band_counts(ev):
    """The table of forecast against outcome: per band (lower bound included), events and successes."""
    out = []
    for a, b, nmb in BANDS:
        ys = [y for p, y, _k in ev if a <= p < b]
        out.append((nmb, len(ys), sum(ys)))
    return out


def brier(ps, ys):
    return sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ps)


def skill_line(ev, seed=SEED, boot=None):
    """ev: [(p, y, kind)]. Skill = 1 - Brier / Brier of the usual rates, with a 90% bootstrap interval over events.
    -> dict."""
    boot = boot or BOOT_N
    ps, ys, us = [e[0] for e in ev], [e[1] for e in ev], [USUAL[e[2]] for e in ev]
    b, bu = brier(ps, ys), brier(us, ys)
    rate = sum(ys) / len(ys)
    bh = brier([rate] * len(ys), ys)
    sk = 1 - b / bu if bu > 0 else None
    rnd = random.Random(seed)
    bs = []
    for _ in range(boot):
        idx = [rnd.randrange(len(ev)) for _ in ev]
        u = brier([us[i] for i in idx], [ys[i] for i in idx])
        if u > 0:
            bs.append(1 - brier([ps[i] for i in idx], [ys[i] for i in idx]) / u)
    bs.sort()
    lo, hi = (bs[int(0.05 * len(bs))], bs[min(len(bs) - 1, int(0.95 * len(bs)))]) if bs else (None, None)
    return {"n": len(ev), "brier": b, "brier_usual": bu, "brier_hind": bh, "rate": rate, "skill": sk, "lo": lo, "hi": hi}


def label_events(sl):
    """Addendum 9.1: "Better than the usual rates" if the skill's interval lies above zero with at least 30 resolved
    events; "worse" if it lies below zero; otherwise "not shown" (also under 30)."""
    if sl is None or sl["n"] < RESOLVED_MIN or sl["lo"] is None:
        return "not shown"
    if sl["lo"] > 0:
        return "better than the usual rates"
    if sl["hi"] < 0:
        return "worse than the usual rates"
    return "not shown"


def label_list(s):
    """Addendum 9.2: P1 at 12 months "ahead" if its mean excess is above zero, it is ahead of at least 95% of the random
    lists, and its mean without its best two picks is above zero; "behind" if it is ahead of at most 5%; else
    "undecided"."""
    if s is None:
        return "no list"
    if s["place"] is None:                   # round 2 point 1: the list is its whole pool
        return "undecided"
    if s["mean"] > 0 and s["place"] >= 0.95 and s["wo"][2] is not None and s["wo"][2] > 0:
        return "ahead"
    if s["place"] <= 0.05:
        return "behind"
    return "undecided"


def need(store, rows, part):
    """Addendum 10: "no arm is scored before its calls are complete". -> list of (arm, reader, open) not complete."""
    vr = event_set(store, rows)
    req = {"memory": [("N", "haiku45", rows), ("N", "opus46", control_sample(rows)), ("N", "sonnet55", control_sample(rows)),
                      ("B1", "haiku45", rows)],
           "lists": [("N", "haiku45", rows), ("B1", "haiku45", rows)],
           "events": [("B1", "haiku45", rows)] + [("E", x, vr) for x in E_READERS] + [("B2", B2_READER, b2_rows(vr)), ("L", L_READER, vr)]}
    req["full"] = req["memory"] + req["events"]
    out = []
    for a, rd, rr in req[part]:
        c, left = arm_complete(store, a, rd, rr)
        if not c:
            out.append((a, rd, left))
    return out


def complete(store, a, rd, rr):
    """Is this arm's calls complete (a line beside a list is printed only then)?"""
    return arm_complete(store, a, rd, rr)[0]


def score_cmd(part, out_dir=None):
    """Score parts: memory (section 6), lists (sections 7 and 8, returns), events (section 8, events), full (all, the
    two labelled readings of section 9 and the report that names companies, sealed with tm_pub.pem)."""
    check_texts()
    store = tm.open_store()
    rows = universe()
    miss = need(store, rows, part)
    if miss:
        return ["%s: biotech part '%s' is not scored: arms not complete: %s" % (
            VERSION, part, "; ".join("%s %s (%d open)" % m for m in miss))], 1
    fr = ret_frame(store, rows)
    mc = {r["cik"]: r["mc"] for r in rows}
    b1 = outputs(store, "B1", B1_READER)
    nm = {rd: outputs(store, "N", rd) for rd in N_READERS}
    vr = event_set(store, rows)
    vset = [r["cik"] for r in vr]
    lines = ["%s: biotech part, score '%s', stand %s, companies %d, B1 replies %d, event set V %d" % (
        VERSION, part, T1, len(rows), len(b1), len(vset))]
    lines.append("returns of all companies (mean / median): " + "; ".join(
        "%s %s / %s" % (n, fmt(mean_of(fr["ret"][n])), fmt(median(list(fr["ret"][n].values()))))
        for n in [w[0] for w in WINDOWS] + [p[0] for p in PARTS]))
    lines.append("'not risen' (return from %s to the stand below the median %s): %d companies" % (
        fr["trail_from"], fmt(fr["trail_med"]), len(fr["not_run"])))
    shares = outside_shares(store, rows)
    unlabeled = no_label(shares)
    report = {"lists": {}, "labels": {}}
    ex12 = fr["ex"][MAIN]
    if part in ("memory", "full"):
        lines += ["", "MEMORY (addendum 6): the instrument is the dated questions of run 52362780063 (the three old models"
                  " answered 'unknown' to all six questions on July 2025 to February 2026; today's model answered all six)."
                  " The name-only correlations below gate nothing."]
        for rd in N_READERS:
            ids = [r["cik"] for r in rows if r["cik"] in nm[rd]]           # pools and samples in the order of the companies
            for w, _e in WINDOWS:
                lines.append("  %s name-only p_beat against the %s excess: %s" % (rd, w, corr_text(
                    corr([nm[rd][c]["p_beat"] for c in ids], [fr["ex"][w][c] for c in ids]))))
        for rd, (k, n) in sorted(shares.items()):
            lines.append("  %s: replies whose 'outside' note names something: %d of %d (%.1f%%)%s" % (
                rd, k, n, 100.0 * k / n, "; MORE THAN 5%: no label for its arms" if rd in unlabeled else ""))
    if part in ("lists", "full"):
        lines += ["", "LISTS (addendum 7) and their returns (addendum 8; excess = return minus the mean of all the test's"
                  " companies; places among %d random lists of the same size from the same pool, seed %d)" % (DRAWS, SEED)]
        p1, p1pool = p1_list(vset, fr["not_run"], b1, {c: b1[c]["p_success"] for c in vset}, mc)
        report["lists"]["P1"] = p1 or []
        lines += stats_lines("P1, event list (B1 p_success)", p1, p1pool, fr) if p1 else [
            "P1, event list: no list (%d qualify, fewer than %d)" % (len(p1pool), LIST_MIN)]
        for rd in E_READERS:
            if complete(store, "E", rd, vr):
                eo = outputs(store, "E", rd)
                l1, l1p = p1_list(vset, fr["not_run"], b1, {c: eo[c]["p_success"] for c in eo}, mc)
                lines += stats_lines("  beside it, the same rule on arm E (%s, the event from the name)" % rd, l1, l1p, fr) if l1 else [
                    "  beside it, arm E (%s): no list (%d qualify)" % (rd, len(l1p))]
            else:
                lines.append("  beside it, arm E (%s): not scored (its calls are not complete)" % rd)
        vb = b2_rows(vr)
        if complete(store, "B2", B2_READER, vb):
            b2 = outputs(store, "B2", B2_READER)
            l1b, l1bp = p1_list(vset, fr["not_run"], b1, {c: b2[c]["p_success"] for c in b2}, mc, among=set(b2))
            report["lists"]["P1b"] = l1b or []
            lines += stats_lines("P1b (B2 p_success among B2's companies; described only)", l1b, l1bp, fr) if l1b else [
                "P1b: no list (%d qualify)" % len(l1bp)]
        else:
            lines.append("P1b: not scored (arm B2's calls are not complete)")
        p2pool = [r["cik"] for r in rows if r["cik"] in b1 and r["cik"] in fr["not_run"]]
        p2, p2pool = beat_list(p2pool, {c: b1[c]["p_beat"] for c in b1}, mc)
        report["lists"]["P2"] = p2 or []
        lines += stats_lines("P2, reading list (B1 p_beat)", p2, p2pool, fr) if p2 else ["P2: no list"]
        nb = {c: nm["haiku45"][c]["p_beat"] for c in nm["haiku45"]}
        if p2:
            l2, l2p = beat_list(p2pool, nb, mc)
            lines += stats_lines("  beside it, the same rule on haiku45's name-only p_beat in P2's pool", l2, l2p, fr)
        p0, p0pool = beat_list([r["cik"] for r in rows if r["cik"] in fr["not_run"]], nb, mc)
        report["lists"]["P0"] = p0 or []
        lines += stats_lines("P0, name list (haiku45 name-only p_beat)", p0, p0pool, fr) if p0 else ["P0: no list"]
        ib = [r["cik"] for r in rows if r["cik"] in b1]
        lines += ["", "RANK CORRELATIONS with the 12-month excess (90%% bootstrap intervals, seed %d):" % SEED,
                  "  B1 p_beat: %s" % corr_text(corr([b1[c]["p_beat"] for c in ib], [ex12[c] for c in ib]))]
        for rd in N_READERS:
            ir = [r["cik"] for r in rows if r["cik"] in nm[rd]]
            lines.append("  %s name-only p_beat: %s" % (rd, corr_text(corr([nm[rd][c]["p_beat"] for c in ir], [ex12[c] for c in ir]))))
        lines += ["  B1 p_success inside V: %s" % corr_text(corr([b1[c]["p_success"] for c in vset], [ex12[c] for c in vset])),
                  "  B1 runway: %s" % corr_text(corr([float(b1[c]["runway"]) for c in ib], [ex12[c] for c in ib]))]
        if part == "full":
            s1 = list_stats(p1, p1pool, ex12) if p1 else None
            lab = label_list(s1)
            report["labels"]["P1"] = lab
            if B1_READER in unlabeled:
                lines.append("NO LABEL for list P1: its reader fails the 5%% rule of section 6 (the rule would print '%s')" % lab)
            else:
                lines.append("LABELLED READING 2 (list P1 at 12 months, this one stand and period): %s" % lab)
    if part in ("events", "full"):
        lab_o = {}
        lo = outputs(store, "L", L_READER)
        for c in vset:
            if c in lo:
                lab_o[c] = lo[c]
        cnt = {}
        for c in vset:
            rec = file_rel("L", c)
            if not b1[c]["event_what"].strip():
                k = "no statement"
            elif store.exists(rec) and store.read(rec).get("text") is None:
                k = "no excerpts"
            elif c not in lab_o:
                k = "no valid reply"
            else:
                o = lab_o[c]
                k = (o["outcome"] if o["outcome"] not in ("success", "failure") or o["resolved"] else
                     o["outcome"] + (", quote not found" if not o["quote_found"] else ", date outside the window"))
            cnt[k] = cnt.get(k, 0) + 1
        res = {c: (1 if o["outcome"] == "success" else 0) for c, o in lab_o.items() if o["resolved"]}
        lines += ["", "EVENTS (addendum 8): V %d (empty 'what' %d, empty 'when' %d); labels: %s; resolved %d" % (
            len(vset), sum(1 for c in vset if not b1[c]["event_what"].strip()), sum(1 for c in vset if not b1[c]["event_when"].strip()),
            json.dumps(cnt, sort_keys=True), len(res))]
        fc = [("B1 (haiku45, reports)", {c: b1[c]["p_success"] for c in vset})]
        for rd in E_READERS:
            fc.append(("E (%s, event from the name)" % rd, {c: r["p_success"] for c, r in outputs(store, "E", rd).items()}))
        fc.append(("B2 (opus46, reports)", {c: r["p_success"] for c, r in outputs(store, "B2", B2_READER).items()}))
        sk_b1 = None
        for label, f in fc:
            ev = [(f[c], res[c], b1[c]["event"]) for c in res if c in f]
            if not ev:
                lines.append("  %s: no resolved event" % label)
                continue
            sl = skill_line(ev)
            if label.startswith("B1"):
                sk_b1 = sl
            lines.append("  %s: resolved %d, Brier %.3f; usual rates %.3f; hindsight rate %.2f -> %.3f; skill %s (90%% %s to %s)" % (
                label, sl["n"], sl["brier"], sl["brier_usual"], sl["rate"], sl["brier_hind"], fmt(sl["skill"], False),
                fmt(sl["lo"], False), fmt(sl["hi"], False)))
            bands = ["%s: %d events, %s success" % (nmb, k, "%.0f%%" % (100.0 * y / k) if k else "n/a")
                     for nmb, k, y in band_counts(ev)]
            lines.append("    forecast against outcome: " + "; ".join(bands))
        pub = {}
        for c, o in lab_o.items():
            if o["outcome"] in ("success", "failure", "mixed") and o["quote_found"] and in_window(o["date"], L_END):
                pub[c] = 1 if in_window(o["date"], PUBLIC_BY) else 0      # check C5: after the stand, on or before the day
            elif o["outcome"] == "not yet":
                pub[c] = 0
        for label, f in (("B1", {c: b1[c]["p_on_time"] for c in vset}),
                         ("B2", {c: r["p_on_time"] for c, r in outputs(store, "B2", B2_READER).items()})):
            ids = [c for c in pub if c in f]
            if ids:
                lines.append("  p_on_time of %s against 'outcome public by %s': %d events, %d public, Brier %.3f" % (
                    label, PUBLIC_BY, len(ids), sum(pub[c] for c in ids), brier([f[c] for c in ids], [pub[c] for c in ids])))
        for o in ("success", "failure", "not yet"):
            ids = [c for c, x in lab_o.items() if x["outcome"] == o and (o == "not yet" or x["resolved"])]
            if ids:
                lines.append("  12-month excess of V's companies with outcome '%s': %d, mean %s, median %s (described)" % (
                    o, len(ids), fmt(sum(ex12[c] for c in ids) / len(ids)), fmt(median([ex12[c] for c in ids]))))
        if part == "full":
            lab = label_events(sk_b1)
            report["labels"]["events"] = lab
            if B1_READER in unlabeled:
                lines.append("NO LABEL for B1's chances: its reader fails the 5%% rule of section 6 (the rule would print '%s')" % lab)
            else:
                lines.append("LABELLED READING 1 (B1's chances against the usual rates, this one stand and period): %s" % lab)
        report["labels_l"] = lab_o
    if out_dir:
        lines.append(write_report(out_dir, part, rows, fr, store, report))
    lines.append("everything above is counts and pooled figures; names only in the sealed report")
    return lines, 0


def write_report(out_dir, part, rows, fr, store, report):
    """The report that names companies, sealed with tm_pub.pem (one row per company)."""
    b1 = outputs(store, "B1", B1_READER)
    vset = {r["cik"] for r in event_set(store, rows)}
    b2set = {r["cik"] for r in b2_rows(event_set(store, rows))}
    outs = {("N", rd): outputs(store, "N", rd) for rd in N_READERS}
    outs.update({("E", rd): outputs(store, "E", rd) for rd in E_READERS})
    outs[("B2", B2_READER)] = outputs(store, "B2", B2_READER)
    outs[("L", L_READER)] = outputs(store, "L", L_READER)
    spans = [w[0] for w in WINDOWS] + [p[0] for p in PARTS]
    doc = {"version": VERSION, "t": T1, "part": part, "made": tm.utc_now().isoformat(), "labels": report.get("labels"), "rows": []}
    for r in rows:
        c = r["cik"]
        doc["rows"].append({"cik": c, "tk": r["tk"], "nm": r["nm"], "sic": r["sic"], "grp": r["grp"], "mc": r["mc"],
                            "has_file": bool(store.exists(file_rel("B1", c)) and store.read(file_rel("B1", c)).get("text")),
                            "in_v": c in vset, "b2_read": c in b2set, "not_run": c in fr["not_run"],
                            "b1": b1.get(c), "event": fill_of(b1[c]) if c in b1 else None,
                            "forecasts": {"%s_%s" % k: v[c] for k, v in outs.items() if c in v},
                            "ret": {s: fr["ret"][s][c] for s in spans}, "excess": {s: fr["ex"][s][c] for s in spans},
                            "lists": [k for k, v in report.get("lists", {}).items() if c in v]})
    with open(os.path.join(out_dir, "names_report.bin"), "w", encoding="utf-8") as f:
        f.write(tm.sealed_for_lead(doc))
    return "a report with company names was written for the lead only (sealed with the test's public key)"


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


def estimate(n_all, n_file, per, v=None, l_per=None):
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
            ("L", "sonnet55", v, int(round(l_per)) if l_per else L_TOKENS, 0)]
    table, by = [], {}
    for arm, rd, calls, ti, to in plan:
        tot = calls * (ti + to)
        table.append((arm, rd, tm.READERS[rd]["model"], calls, ti, to, tot))
        by[rd] = by.get(rd, 0) + tot
    notes = ["V taken as %d (%.0f%% of the companies with a file) until B1 has run" % (v, 100 * V_SHARE),
             "E uses N's tokens a call, B2 uses B1's; opus46 and sonnet55 in arm N use haiku45's N tokens a call (not"
             " measured: opus46 runs at effort medium and may think)",
             ("arm L: %d a call from its excerpts (1.4 x (excerpt words + the fixed text's words))" % int(round(l_per))) if l_per
             else "arm L: not measured (about 10,000 a call)"]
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
            if store.exists(out_rel(arm, "haiku45", r["cik"])) and not done(store, arm, "haiku45", r["cik"], st["key"]):
                raise tm.Stop("a reply of this arm and reader is stored under other settings; the step stops (the settings"
                              " changed after replies were stored)")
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
    lt = [store.read(file_rel("L", r["cik"])).get("text") for r in rows if store.exists(file_rel("L", r["cik"]))]
    lt = [x for x in lt if x]
    l_per = l_tokens(lt) / len(lt) if lt else None
    table, by, total, notes = estimate(len(rows), n_file, per, l_per=l_per)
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
    except Exception as e:  # noqa: BLE001  (check B1: no traceback text may reach a log; the type only)
        lines, rc = ["ERROR: %s" % type(e).__name__], 1
    lines = ["texts: " + ", ".join("%s %s" % (n, tm.sha(tm.text_of(n))[:12]) for n in sorted(PINS))] + lines
    with open(os.path.join(a.out, "status.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return rc


if __name__ == "__main__":
    sys.exit(main())
