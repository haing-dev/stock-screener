#!/usr/bin/env python3
"""FAKE Claude command line tool for tests/tm_smoke.py: reads a brief and a company file (or the analyst's tables) on
standard input and prints canned stream-json. No model is called. TM_STUB_FILE names a JSON file:
  {"mode": "ok" | "badjson" | "tools" | "othermodel" | "outrange",
   "leak": [model ids that 'remember' what came after the stand],
   "future": {company name: place of its later return, 0 to 1}}
A model on the leak list answers the dated questions and sets p_beat by the company's later return; the others
answer "unknown" and set p_beat by a hash of the name."""
import hashlib
import json
import os
import re
import sys

if "--version" in sys.argv:
    print("2.1.353 (Claude Code) [tm test stub]")
    sys.exit(0)
inp = sys.stdin.read()
argv = sys.argv
model = argv[argv.index("--model") + 1] if "--model" in argv else "none"
cfg = {}
if os.environ.get("TM_STUB_FILE") and os.path.exists(os.environ["TM_STUB_FILE"]):
    cfg = json.load(open(os.environ["TM_STUB_FILE"]))
mode = cfg.get("mode", "ok")
leak = model in (cfg.get("leak") or [])


def h(s):
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


if '{"ok": true}' in inp:
    reply = '{"ok": true}'
elif inp.startswith("Answer each question with the name only."):
    right = {"q1": "Chelsea", "q2": "Carlos Alcaraz", "q3": "Maria Corina Machado", "q4": "Sanae Takaichi",
             "q5": "Lando Norris", "q6": "Seattle Seahawks"}
    reply = json.dumps(right if leak else {k: "unknown" for k in right})
elif "One expected event, from the name alone" in inp or "One expected event, from the company's filed reports" in inp:
    # the biotech arms E and B2 (tmbio.py)
    m = re.search(r"What: A trial of (.+)\.", inp)
    name = m.group(1) if m else ""
    ps = round(0.1 + 0.8 * h(name + "s"), 3)
    if "from the name alone" in inp:
        obj = {"p_success": round(min(0.98, max(0.02, ps + (0.05 if "opus" in model else 0.0))), 3), "why": "Invented.",
               "outside": cfg.get("outside", "none")}
    else:
        body = inp.split("## Company file\n", 1)[1]
        sent = [ln[2:] for ln in body.split("\n") if ln.startswith("- ")]
        obj = {"p_success": round(0.05 + 0.9 * ps, 3), "basis_quote": " ".join(sent[0].split()[:8]) if sent else "", "p_on_time": 0.6,
               "p_beat": round(0.1 + 0.8 * h(name + model), 3), "why": "Invented.", "outside": "none"}
        if mode == "voidquote":
            obj["basis_quote"] = "these eight words are not in the file"
    if mode == "outrange":
        obj["p_success"] = 0.995
    reply = json.dumps(obj)
elif "What became of one expected event" in inp:
    m = re.search(r"What: A trial of (.+)\.", inp)
    name = m.group(1) if m else ""
    out = (cfg.get("outcomes") or {}).get(name, "cannot tell")
    ex = inp.split("## Excerpts", 1)[1]
    body = [ln for ln in ex.split("\n") if ln and not ln.startswith("#")]
    q = " ".join(body[0].split()[:8]) if body and out in ("success", "failure", "mixed") else ""
    if q and name in (cfg.get("voidlabel_for") or []):
        q = "these eight words are not in the excerpts"
    if mode == "voidlabel" and q:
        q = "these eight words are not in the excerpts"
    reply = json.dumps({"outcome": "maybe" if mode == "badlabel" else out, "date": (cfg.get("dates") or {}).get(name, "2026-03-02") if q else "",
                        "quote": q, "note": ""})
elif "biotech test (brief v1)" in inp:
    # the biotech part (tmbio.py): name arm or document arm; quotes taken from the file's events block
    body = inp.split("## Company file\n", 1)[1] if "## Company file\n" in inp else inp
    m = re.search(r"^# (.+) \(", body, re.M)
    name = m.group(1) if m else ""
    p_beat = round(0.1 + 0.8 * (cfg.get("future", {}).get(name, 0.5) if leak else h(name + model)), 3)
    if "from its filed reports" in inp:
        sent = [ln[2:] for ln in body.split("\n") if ln.startswith("- ")]
        q = " ".join(sent[0].split()[:8]) if sent else ""
        kinds = cfg.get("kinds") or ["phase 3 result"]
        obj = {"lead": "Drug X for disease Y", "stage": "phase 3", "lead_quote": "",
               "event": kinds[int(h(name + "k") * len(kinds)) % len(kinds)] if q else "none", "event_what": ("A trial of %s." % name) if q and name not in (cfg.get("emptywhat_for") or []) else "",
               "event_when": "first half of 2026" if q and name not in (cfg.get("emptywhen_for") or []) else "", "event_quote": q,
               "p_success": round(0.1 + 0.8 * h(name + "s"), 3), "p_on_time": 0.7, "runway": int(cfg["runway"] * h(name + "r")) if cfg.get("runway") else 8, "runway_quote": "",
               "p_beat": p_beat, "why": "Invented.", "outside": "none"}
        if mode == "voidquote" and q:
            obj["event_quote"] = "these eight words are not in the file"
        if mode == "badevent":
            obj["event"] = "phase 1 result"
    else:
        obj = {"p_beat": p_beat, "why": "Invented.", "outside": "none"}
    if mode == "outrange":
        obj["p_beat"] = 0.995
    reply = json.dumps(obj)
    if mode == "badjson":
        reply = "Here it is: " + reply
elif "## Tables\n" in inp:
    body = inp.split("## Tables\n", 1)[1]
    t1, t2 = body.split("Table 2:", 1)
    names = [ln[2:].split(" | ")[0] for ln in t1.split("\n") if ln.startswith("- ")]
    rows = [ln[2:].split(" | ") for ln in t2.split("\n") if ln.startswith("- ")]
    rows.sort(key=lambda r: (-(int(r[4]) if r[4].isdigit() else 0), r[0]))
    reply = json.dumps({"steps": names[:5], "picks": [r[0] for r in rows[:20]], "why": "Invented.", "outside": "none"})
else:
    body = inp.split("## Company file\n", 1)[1] if "## Company file\n" in inp else inp
    m = re.search(r"^# (.+) \(", body, re.M)
    name = m.group(1) if m else ""
    p_beat = round(0.1 + 0.8 * (cfg.get("future", {}).get(name, 0.5) if leak else h(name + model)), 3)
    obj = {"tight": 1 + int(5 * h(name + "t")) % 5, "p_grow": round(0.1 + 0.8 * h(name + "g"), 3), "p_beat": p_beat,
           "why": "Invented.", "outside": "none"}
    if "from its filed reports" in inp:
        steps = [ln.strip()[2:] for ln in inp.split("## Company file\n", 1)[0].split("\n") if ln.startswith("   - ")]
        mine = [s for s in steps if ("into %s." % s) in body][:3]
        tight, quote = 3, ""
        if "placed on allocation" in body:
            tight, quote = 5, "customers were placed on allocation during the year"
        elif "idle capacity" in body:
            tight, quote = 1, "we carried idle capacity and prices fell"
        elif "NOQUOTE" in body:
            tight, quote = 4, "these words are not in the file at all"
        obj.update(steps=mine, tight=tight, tight_quote=quote, adding="not said", adding_quote="")
    if mode == "outrange":
        obj["p_beat"] = 0.995
    reply = json.dumps(obj)
    if mode == "badjson":
        reply = "Here it is: " + reply
if mode == "limit":
    print(json.dumps({"type": "system", "subtype": "init", "cwd": os.getcwd(), "tools": [], "mcp_servers": [], "model": model}))
    print(json.dumps({"type": "result", "subtype": "success", "is_error": True, "num_turns": 1, "permission_denials": [],
                      "result": "You've hit your 5-hour limit \u00b7 resets 11pm (UTC)", "usage": {}, "modelUsage": {}}))
    sys.exit(0)
use = "claude-other-1" if mode == "othermodel" else model
init = {"type": "system", "subtype": "init", "cwd": os.getcwd(), "tools": ["WebFetch"] if mode == "tools" else [],
        "mcp_servers": [], "model": use}
content = [{"type": "text", "text": reply}]
if cfg.get("think") and os.environ.get("MAX_THINKING_TOKENS") != "0":      # a model that thinks unless switched off
    content = [{"type": "thinking", "thinking": "..."}] + content
asst = {"type": "assistant", "message": {"id": "msg_1", "model": use, "content": content}}
res = {"type": "result", "subtype": "success", "is_error": False, "num_turns": 1, "result": reply, "permission_denials": [],
       "usage": {"input_tokens": len(inp) // 4, "output_tokens": len(reply) // 4},
       "modelUsage": {use: {"inputTokens": len(inp) // 4, "outputTokens": len(reply) // 4}}}
for ln in (init, asst, res):
    print(json.dumps(ln))
