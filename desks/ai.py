"""One tool-less run of the Claude command line tool for the judgment round (registration 22.7 to 22.9; judge-1.0.0).
Written after macro/forecasts/ai.py (read, not imported).

Each run: a new empty folder and a new home (under $RUNNER_TEMP or the system temp), an environment holding only PATH,
HOME and CLAUDE_CODE_OAUTH_TOKEN, an empty tool list, no servers, the seat's model, effort medium, the system text,
and on standard input the brief (with {TODAY} filled in) followed by the pack. The binary is $DESK_CLAUDE_BIN
(default 'claude'); the tests set it to a stub that prints canned stream-json.

Validity (22.9): the start record lists no tools and no servers (a listed tool or server raises ToolsPresent: the
round stops); exactly one assistant turn and no tool use; no error; the main model (most output tokens in
modelUsage) is the seat's model (else ModelChanged: the round stops); the reply is exactly one JSON object (one code
fence around it is allowed); the object has the keys of the brief; the four scores are whole numbers 1 to 5; p_beat
and each chance the pack asks for are numbers from 0.02 to 0.98."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import time

TIMEOUT_S = 15 * 60
EFFORT = "medium"
SCORES = ("dominance", "pricing", "management", "cycle")
KEYS = ("scores", "quotes", "p_accel", "p_margin", "p_beat", "why", "outside")
LO, HI = 0.02, 0.98
RAW_KEYS = ("result", "usage", "modelUsage", "num_turns", "duration_ms", "is_error", "subtype", "permission_denials")


class ToolsPresent(RuntimeError):
    pass


class ModelChanged(RuntimeError):
    pass


def binary():
    return os.environ.get("DESK_CLAUDE_BIN", "claude")


def command(model, system_text):
    return [binary(), "-p", "Answer the task given on standard input.", "--model", model, "--effort", EFFORT,
            "--output-format", "stream-json", "--verbose", "--tools", "", "--strict-mcp-config",
            "--disable-slash-commands", "--system-prompt", system_text]


def cli_version():
    try:
        r = subprocess.run([binary(), "--version"], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        return r.stdout.strip()[:60]
    except Exception as e:  # noqa: BLE001
        return "unknown (%s)" % type(e).__name__


def run_once(stdin_text, model, system_text):
    """One run in a clean folder. -> dict(lines=[parsed JSON lines], seconds, rc)."""
    base = os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()
    work = tempfile.mkdtemp(prefix="dj_run_", dir=base)
    home = tempfile.mkdtemp(prefix="dj_home_", dir=base)
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": home}
    tok = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN")
    if tok:
        env["CLAUDE_CODE_OAUTH_TOKEN"] = tok
    for k in ("DESK_STUB_MODE", "DESK_STUB_DIR"):              # test stub only; never secrets
        if k in os.environ:
            env[k] = os.environ[k]
    t0 = time.time()
    try:
        r = subprocess.run(command(model, system_text), input=stdin_text, capture_output=True, text=True, cwd=work,
                           env=env, timeout=TIMEOUT_S)
        out, rc = r.stdout, r.returncode
    except subprocess.TimeoutExpired:
        out, rc = "", "timeout"
    finally:
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(home, ignore_errors=True)
    lines = []
    for ln in out.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        try:
            lines.append(json.loads(ln))
        except ValueError:
            continue
    return {"lines": lines, "seconds": round(time.time() - t0, 1), "rc": rc}


def subset(raw):
    init = next((x for x in raw["lines"] if x.get("type") == "system" and x.get("subtype") == "init"), {})
    res = next((x for x in raw["lines"] if x.get("type") == "result"), {})
    out = {k: res.get(k) for k in RAW_KEYS}
    out.update({"init_tools": init.get("tools"), "init_mcp_servers": init.get("mcp_servers"),
                "init_model": init.get("model"), "claude_code_version": init.get("claude_code_version"),
                "seconds": raw.get("seconds"), "rc": raw.get("rc")})
    return out


def _out_tokens(u):
    return int(u.get("outputTokens", u.get("output_tokens", 0)) or 0)


def main_model(res):
    mu = res.get("modelUsage") or {}
    if not mu:
        return None
    return max(sorted(mu), key=lambda k: _out_tokens(mu[k]))


def tokens(res):
    u = res.get("usage") or {}
    tin = sum(int(u.get(k, 0) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return tin, int(u.get("output_tokens", 0) or 0)


def check_run(raw, model):
    """Validity of the run itself. Raises ToolsPresent / ModelChanged. -> (ok, reason, result record)."""
    init = next((x for x in raw["lines"] if x.get("type") == "system" and x.get("subtype") == "init"), None)
    res = next((x for x in raw["lines"] if x.get("type") == "result"), None)
    if init is None:
        return False, "no start record", res or {}
    if init.get("tools") or init.get("mcp_servers"):
        raise ToolsPresent("the start record lists %d tools and %d servers" % (
            len(init.get("tools") or []), len(init.get("mcp_servers") or [])))
    if init.get("tools") != [] or init.get("mcp_servers") != []:
        return False, "start record without empty tool and server lists", res or {}
    if res is None:
        return False, "no result record", {}
    asst = [x for x in raw["lines"] if x.get("type") == "assistant"]
    for x in asst:
        for c in (x.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") in ("tool_use", "server_tool_use"):
                return False, "tool use", res
    ids = {(x.get("message") or {}).get("id") for x in asst}
    if len(ids) != 1 or res.get("num_turns") != 1:
        return False, "not exactly one assistant turn", res
    if res.get("is_error") or res.get("subtype") != "success" or res.get("api_error"):
        return False, "error", res
    if res.get("permission_denials"):
        return False, "permission denials", res
    mm = main_model(res)
    if mm != model:
        raise ModelChanged("the main model is not the seat's model")
    return True, "", res


def parse_reply(text):
    """Exactly one JSON object; one code fence around the object is allowed and nothing else. -> dict or None."""
    if not isinstance(text, str):
        return None
    t = text.strip()
    m = re.match(r"^```(?:json)?[ \t]*\n(.*)\n[ \t]*```$", t, re.S)
    if m:
        t = m.group(1).strip()
    try:
        d = json.loads(t)
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x


def read_reply(obj, accel, margin):
    """22.9 content rules. accel / margin: does the pack ask for that chance. -> (ok, reason, reply)."""
    if obj is None:
        return False, "reply is not exactly one JSON object", None
    miss = [k for k in KEYS if k not in obj]
    if miss:
        return False, "keys missing", None
    sc = obj.get("scores")
    if not isinstance(sc, dict):
        return False, "scores not an object", None
    for k in SCORES:
        v = sc.get(k)
        if not (isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 5):
            return False, "a score is not a whole number from 1 to 5", None
    asked = [("p_beat", True), ("p_accel", accel), ("p_margin", margin)]
    for k, a in asked:
        if a and not (_num(obj.get(k)) and LO <= obj[k] <= HI):
            return False, "a chance asked is not a number from 0.02 to 0.98", None
    qt = obj.get("quotes") if isinstance(obj.get("quotes"), dict) else {}
    out = {"scores": {k: sc[k] for k in SCORES}, "quotes": {k: qt.get(k) for k in SCORES},
           "p_beat": float(obj["p_beat"]),
           "p_accel": float(obj["p_accel"]) if accel else None,
           "p_margin": float(obj["p_margin"]) if margin else None,
           "why": obj.get("why") if isinstance(obj.get("why"), str) else str(obj.get("why")),
           "outside": obj.get("outside") if isinstance(obj.get("outside"), str) else str(obj.get("outside"))}
    return True, "", out


def call(stdin_text, model, system_text, accel, margin):
    """One run, read. Raises ToolsPresent / ModelChanged. -> dict(valid, reason, reply, subset, tokens_in,
    tokens_out, seconds, model, tool_version)."""
    raw = run_once(stdin_text, model, system_text)
    sub = subset(raw)
    ok, reason, res = check_run(raw, model)
    reply = None
    if ok:
        ok, reason, reply = read_reply(parse_reply(res.get("result")), accel, margin)
    ti, to = tokens(res)
    return {"valid": ok, "reason": reason, "reply": reply, "result_text": res.get("result"), "subset": sub,
            "tokens_in": ti, "tokens_out": to, "seconds": raw.get("seconds"), "model": main_model(res),
            "tool_version": sub.get("claude_code_version")}


def free_call(stdin_text, model, system_text):
    """A call whose reply is not read as a pack reply (the date probe of 22.21). -> dict(text, tokens, ...)."""
    raw = run_once(stdin_text, model, system_text)
    sub = subset(raw)
    init = next((x for x in raw["lines"] if x.get("type") == "system" and x.get("subtype") == "init"), {})
    if init.get("tools") or init.get("mcp_servers"):
        raise ToolsPresent("the start record lists tools or servers")
    res = next((x for x in raw["lines"] if x.get("type") == "result"), {})
    ti, to = tokens(res)
    return {"text": res.get("result"), "subset": sub, "tokens_in": ti, "tokens_out": to, "model": main_model(res)}
