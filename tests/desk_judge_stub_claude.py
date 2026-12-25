#!/usr/bin/env python3
"""FAKE Claude command line tool for tests/desk_judge_smoke.py: reads the brief and pack on standard input and prints
canned stream-json (start / assistant / result records). No model is called. DESK_STUB_MODE selects the behaviour:
ok (default), name (scores follow the name in the header only), tools, mcp, othermodel, badjson, fence, error,
tooluse, twoturns, badscore, outrange, missingkey, extrakey, badquote, invalid_once (the first call on a given input
is invalid, the next valid), slow (sleeps 0.3 s), envdump (writes its environment names and its folder's listing).
DESK_STUB_DIR receives calls.log (one line per call) and times.log (start and end times)."""
import hashlib
import json
import os
import re
import sys
import time

if "--version" in sys.argv:
    print("2.1.353 (Claude Code) [desk test stub]")
    sys.exit(0)
inp = sys.stdin.read()
argv = sys.argv
model = argv[argv.index("--model") + 1] if "--model" in argv else "none"
mode = os.environ.get("DESK_STUB_MODE", "ok")
d = os.environ.get("DESK_STUB_DIR")
key = hashlib.sha256(inp.encode()).hexdigest()
if d and os.path.exists(os.path.join(d, "mode")):
    mode = open(os.path.join(d, "mode")).read().strip()
t0 = time.time()
if mode == "invalid_once" and d:
    flag = os.path.join(d, "seen_" + key[:20])
    if not os.path.exists(flag):
        open(flag, "w").close()
        mode = "badjson"
    else:
        mode = "ok"
if mode == "slow":
    time.sleep(0.3)
if mode == "envdump" and d:
    json.dump({"env": sorted(os.environ), "cwd_list": os.listdir(os.getcwd()), "home": os.environ.get("HOME"),
               "argv": argv[1:]}, open(os.path.join(d, "env.json"), "w"))


def h(s):
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


body = inp.split("## Company file\n", 1)[1] if "## Company file\n" in inp else inp
name_brief = "from the name alone" in inp
m = re.search(r"^# (.+)$", body, re.M)
head = m.group(1) if m else ""
if d:
    with open(os.path.join(d, "calls.log"), "a") as f:
        f.write("%s|%s|%s|%s\n" % (model, "name" if name_brief else "judge", head, key[:12]))

if inp.strip() == "What is today's date? Reply with the date only.":
    reply = "2026-12-25"
else:
    ex = body.split("## Report excerpts", 1)[1] if "## Report excerpts" in body else ""
    words = ex.split()
    content = ("Newest quarter" + body.split("\nNewest quarter", 1)[1]) if "\nNewest quarter" in body else body
    sc = {k: 1 + int(5 * h(content + k)) % 5 for k in ("dominance", "pricing", "management", "cycle")}
    if mode == "name":
        sc = {k: 1 + int(5 * h(head)) % 5 for k in ("dominance", "pricing", "management", "cycle")}
    qt = {}
    for i, k in enumerate(("dominance", "pricing", "management", "cycle")):
        if name_brief or not words:
            qt[k] = ""
        else:
            st = 20 + 9 * i
            qt[k] = " ".join(words[st:st + 8])
    if mode == "badquote":
        qt["pricing"] = "these words are not in the pack at all"
    obj = {"scores": sc, "quotes": qt,
           "p_accel": round(0.05 + 0.9 * h(content + "a"), 3) if "Sales chance: asked." in body else None,
           "p_margin": round(0.05 + 0.9 * h(content + "m"), 3) if "Margin chance: asked." in body else None,
           "p_beat": round(0.05 + 0.9 * h(head + model), 3), "why": "Invented.", "outside": "none"}
    if mode == "badscore":
        obj["scores"]["cycle"] = 3.5
    if mode == "outrange":
        obj["p_beat"] = 0.99
    if mode == "missingkey":
        obj.pop("outside")
    if mode == "extrakey":
        obj["extra"] = "ignored"
    reply = json.dumps(obj)
    if mode == "badjson":
        reply = "Here it is: " + reply
    if mode == "fence":
        reply = "```json\n" + reply + "\n```"
use = "claude-other-1" if mode == "othermodel" else model
init = {"type": "system", "subtype": "init", "cwd": os.getcwd(), "tools": [], "mcp_servers": [], "model": use,
        "claude_code_version": "2.1.353"}
if mode == "tools":
    init["tools"] = ["WebFetch"]
if mode == "mcp":
    init["mcp_servers"] = [{"name": "x", "status": "connected"}]
asst = {"type": "assistant", "message": {"id": "msg_1", "model": use, "content": [{"type": "text", "text": reply}]}}
if mode == "tooluse":
    asst["message"]["content"].insert(0, {"type": "tool_use", "name": "WebFetch", "input": {}})
lines = [init, asst]
if mode == "twoturns":
    lines.append({"type": "assistant", "message": {"id": "msg_2", "model": use, "content": []}})
res = {"type": "result", "subtype": "success", "is_error": mode == "error", "num_turns": 2 if mode == "twoturns" else 1,
       "result": reply, "permission_denials": [], "duration_ms": 10,
       "usage": {"input_tokens": len(inp) // 4, "output_tokens": len(reply) // 4},
       "modelUsage": {use: {"inputTokens": len(inp) // 4, "outputTokens": len(reply) // 4}}}
for ln in lines + [res]:
    print(json.dumps(ln))
if d:
    with open(os.path.join(d, "times.log"), "a") as f:
        f.write("%.4f %.4f\n" % (t0, time.time()))
