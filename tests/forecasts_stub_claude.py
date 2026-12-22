#!/usr/bin/env python3
"""FAKE Claude CLI for tests/forecasts_smoke.py: reads the pack on stdin and prints canned stream-json lines in the
format of Claude Code 2.1.353 (init / assistant / result records). No model is called. FORECAST_STUB_MODE selects the
behaviour: ok (default), tools, mcp, badjson, partial, othermodel, error, tooluse, twoturns, nokeys (init record
without the tools / mcp_servers keys), scentools (tools present in the scenario run only), envdump (writes the names
of its environment variables to FORECAST_STUB_DIR/env.json). In mode ok the
probabilities are a hash of (question id, horizon) so runs agree; FORECAST_STUB_DIR may hold a file mode_<analyst>
to give one analyst another mode (the analyst is read from the pack)."""
import hashlib
import json
import os
import re
import sys

if "--version" in sys.argv:
    print("2.1.353 (Claude Code) [test stub]")
    sys.exit(0)
pack = sys.stdin.read()
mode = os.environ.get("FORECAST_STUB_MODE", "ok")
d = os.environ.get("FORECAST_STUB_DIR")
who = "control"
m = re.search(r"\(Playbook card 1\.4[^)]*?(\d) of 5\)|card (\d):", pack)
if "=== PLAYBOOK ===" in pack:
    for k, key in ((1, "policy and liquidity"), (2, "regime and debt"), (3, "relative value"), (4, "flows and vol"),
                   (5, "commodity balances")):
        if key in pack:
            who = "card%d" % k
if d and os.path.exists(os.path.join(d, "mode_" + who)):
    mode = open(os.path.join(d, "mode_" + who)).read().strip()
if d:
    with open(os.path.join(d, "calls.log"), "a") as f:
        f.write(who + " " + mode + "\n")
model = "claude-opus-5-5" if mode != "othermodel" else "claude-sonnet-9"
init = {"type": "system", "subtype": "init", "cwd": os.getcwd(), "tools": [], "mcp_servers": [], "model": model,
        "claude_code_version": "2.1.353"}
if mode == "tools":
    init["tools"] = ["WebFetch"]
if mode == "mcp":
    init["mcp_servers"] = [{"name": "drive", "status": "connected"}]
if mode == "nokeys":
    init.pop("tools")
    init.pop("mcp_servers")
if mode == "scentools" and "scenarios for the next 52 weeks" in pack:
    init["tools"] = ["WebFetch"]
if mode == "envdump":
    with open(os.path.join(os.environ["FORECAST_STUB_DIR"], "env.json"), "w") as f:
        json.dump(sorted(os.environ), f)


def h(s):
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


if "scenarios for the next 52 weeks" in pack:
    ids = sorted(set(re.findall(r"^(C\d_[A-Z0-9_]+) \| 52 weeks", pack, re.M)))
    pr = re.findall(r"^- (\w+) \| [^\n]*group priced", pack, re.M)
    sc = []
    for k in range(2):
        sc.append({"name": "Scenario %s" % "AB"[k], "story": "A plain story.", "p": 0.2 + 0.1 * k,
                   "components": [{"id": ids[k], "outcome": "yes"}, {"id": ids[k + 2], "outcome": "no"}],
                   "priced": [{"id": pr[0] if pr else "vix", "sentence": "Prices assume calm."}], "wrong_if": "If it does not happen.",
                   "assets": ["US stocks"]})
    reply = json.dumps({"scenarios": sc})
elif "Write this month's read" in pack:
    pj = json.loads(pack.split("=== PACK ===", 1)[1])
    heads = re.findall(r"^(## \d\. .+)$", pack.split("=== PACK ===")[0], re.M)
    out = []
    for i, hd in enumerate(heads[:9], 1):
        out.append(hd.strip())
        if i == 9:
            out.append("{{block9}}")
        else:
            b = pj["script_blocks"][str(i)]
            while len(b.split()) < 30:
                b = "This block states the pack's facts in plain words. " + b
            out.append(b)
        out.append("")
    reply = "\n".join(out)
elif "Check the text" in pack:
    reply = json.dumps({"pass": mode != "checkfail", "failures": []})
else:
    qs = re.findall(r"^(C\d_[A-Z0-9_]+) \| [^|]+ \| ([^|]+?) \|", pack, re.M)
    if mode == "partial":
        qs = qs[: len(qs) // 2]
    ans = [{"id": q, "h": hl, "p": round(0.05 + 0.9 * h(q + hl + who), 3), "why": "seen on 2099-01-01"} for q, hl in qs]
    if mode == "missing_one" and ans:
        ans[0]["p"] = "high"
    reply = json.dumps({"answers": ans, "free": []})
    if mode == "badjson":
        reply = "Here is my answer: " + reply
asst = {"type": "assistant", "message": {"id": "msg_1", "model": model,
                                         "content": [{"type": "text", "text": reply}]}}
if mode == "tooluse":
    asst["message"]["content"].insert(0, {"type": "tool_use", "name": "WebFetch", "input": {}})
lines = [init, asst]
if mode == "twoturns":
    lines.append({"type": "assistant", "message": {"id": "msg_2", "model": model, "content": []}})
res = {"type": "result", "subtype": "success", "is_error": mode == "error", "num_turns": 2 if mode == "twoturns" else 1,
       "result": reply, "permission_denials": [], "duration_ms": 10,
       "usage": {"input_tokens": len(pack) // 4, "output_tokens": len(reply) // 4},
       "modelUsage": {model: {"inputTokens": len(pack) // 4, "outputTokens": len(reply) // 4}}}
for l in lines + [res]:
    print(json.dumps(l))
