"""Claude CLI runs (4.5 items 3-9, 4.14). Each run: a new empty folder outside the checkout (under $RUNNER_TEMP or the
system temp), a fresh HOME, an environment holding only PATH, HOME and CLAUDE_CODE_OAUTH_TOKEN (4.5 item 10), the pack
on standard input, the command of 4.5 item 3. The CLI binary is $FORECAST_CLAUDE_BIN (default 'claude'); the tests set
it to a stub that prints canned stream-json.

Validity (4.5 item 5): the init record lists no tools and no MCP servers; exactly one assistant turn (one assistant
message id, num_turns 1) and no tool_use block; the result record has no permission denials and no error; the reply
parses (exactly one JSON object; a single ```json fence around it is tolerated); at least 80% of the asked items carry
a number in [0, 1]. A run whose init record lists a tool or server raises ToolsPresent (the AI step stops for the
cycle). Main model = the model with the most output tokens in modelUsage; not the pinned id -> ModelChanged."""
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time

from . import prompts as P

TIMEOUT_S = 15 * 60
PARALLEL = 3
CAP_CYCLE, CAP_READ, CAP_RUN = 26, 4, 30        # 4.14
RAW_KEYS = ("result", "usage", "modelUsage", "num_turns", "duration_ms", "is_error", "subtype", "permission_denials")


class ToolsPresent(RuntimeError):
    pass


class ModelChanged(RuntimeError):
    pass


class CapReached(RuntimeError):
    pass


class Guard:
    """Cost guard (4.14): counts runs per cycle, per read and per workflow run. The workflow-run count is kept in a
    file ($FORECAST_RUN_COUNTER) so that separate steps of one workflow run share it."""

    def __init__(self, scope_cap, path=None):
        self.cap, self.n = scope_cap, 0
        self.path = path or os.environ.get("FORECAST_RUN_COUNTER")
        self.lock = threading.Lock()

    def take(self):
        with self.lock:
            total = 0
            if self.path and os.path.exists(self.path):
                total = int(open(self.path).read().strip() or 0)
            if self.n >= self.cap or total >= CAP_RUN:
                raise CapReached("cost guard: %d this scope (cap %d), %d this workflow run (cap %d)" % (
                    self.n, self.cap, total, CAP_RUN))
            self.n += 1
            if self.path:
                with open(self.path, "w") as f:
                    f.write(str(total + 1))


def command(binary=None):
    b = binary or os.environ.get("FORECAST_CLAUDE_BIN", "claude")
    return [b, "-p", "Answer the task given on standard input.", "--model", P.PINNED_MODEL, "--effort", "high",
            "--output-format", "stream-json", "--verbose", "--tools", "", "--strict-mcp-config",
            "--disable-slash-commands", "--system-prompt", P.SYSTEM_PROMPT]


def cli_version(binary=None):
    try:
        r = subprocess.run([binary or os.environ.get("FORECAST_CLAUDE_BIN", "claude"), "--version"], capture_output=True,
                           text=True, timeout=60, stdin=subprocess.DEVNULL)
        return r.stdout.strip()[:60]
    except Exception as e:  # noqa: BLE001
        return "unknown (%s)" % type(e).__name__


def run_once(pack, guard):
    """One CLI run in a clean folder. -> dict(lines=[...parsed JSON lines], stderr_tail, seconds, rc)."""
    guard.take()
    base = os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()
    work = tempfile.mkdtemp(prefix="fc_run_", dir=base)
    home = tempfile.mkdtemp(prefix="fc_home_", dir=base)
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": home}
    tok = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN")
    if tok:
        env["CLAUDE_CODE_OAUTH_TOKEN"] = tok
    for k in ("FORECAST_STUB_MODE", "FORECAST_STUB_DIR"):          # test stub only; never secrets
        if k in os.environ:
            env[k] = os.environ[k]
    t0 = time.time()
    try:
        r = subprocess.run(command(), input=pack, capture_output=True, text=True, cwd=work, env=env, timeout=TIMEOUT_S)
        out, rc = r.stdout, r.returncode
    except subprocess.TimeoutExpired:
        out, rc = "", "timeout"
    finally:
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(home, ignore_errors=True)
    lines = []
    for l in out.splitlines():
        l = l.strip()
        if not l:
            continue
        try:
            lines.append(json.loads(l))
        except ValueError:
            continue
    return {"lines": lines, "seconds": round(time.time() - t0, 1), "rc": rc}


def subset(raw):
    """The fixed subset of the CLI output kept in the pack (4.12): result text, usage, modelUsage, turns, the init
    tool and server lists, duration, error flag."""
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
    return max(mu, key=lambda k: _out_tokens(mu[k]))


def tokens(res):
    u = res.get("usage") or {}
    tin = sum(int(u.get(k, 0) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return tin, int(u.get("output_tokens", 0) or 0)


def parse_json_reply(text):
    """Exactly one JSON object; a single ```json fence around it is tolerated. -> dict or None."""
    if not isinstance(text, str):
        return None
    t = text.strip()
    m = re.match(r"^```(?:json)?\s*\n(.*)\n```$", t, re.S)
    if m:
        t = m.group(1).strip()
    try:
        d = json.loads(t)
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def check_run(raw, pinned=P.PINNED_MODEL):
    """Structural validity of a run (everything but the reply's content). Raises ToolsPresent / ModelChanged.
    -> (ok, reason, result record)."""
    init = next((x for x in raw["lines"] if x.get("type") == "system" and x.get("subtype") == "init"), None)
    res = next((x for x in raw["lines"] if x.get("type") == "result"), None)
    if init is None:
        return False, "no init record", res or {}
    if init.get("tools") or init.get("mcp_servers"):
        raise ToolsPresent("tools present: tools %s, MCP servers %s" % (init.get("tools"), init.get("mcp_servers")))
    if init.get("tools") != [] or init.get("mcp_servers") != []:      # check S3: both keys present and equal to []
        return False, "init record without an empty tools / mcp_servers list", res or {}
    if res is None:
        return False, "no result record", {}
    asst = [x for x in raw["lines"] if x.get("type") == "assistant"]
    ids = {(x.get("message") or {}).get("id") for x in asst}
    for x in asst:
        for c in (x.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") in ("tool_use", "server_tool_use"):
                return False, "tool_use block", res
    if len(ids) != 1 or res.get("num_turns") != 1:
        return False, "not exactly one assistant turn (%d ids, num_turns %s)" % (len(ids), res.get("num_turns")), res
    if res.get("is_error") or res.get("subtype") != "success" or res.get("api_error"):
        return False, "error in result record", res
    if res.get("permission_denials"):
        return False, "permission denials", res
    mm = main_model(res)
    if mm != pinned:
        raise ModelChanged("main model %s is not the pinned %s" % (mm, pinned))
    return True, "", res


def answers_of(reply, items):
    """reply dict -> ({(eid, hl): p or None (no usable number)}, free list, dates text). Items are the asked ones."""
    got = {}
    for a in reply.get("answers") or []:
        if not isinstance(a, dict):
            continue
        hl = P.HBACK.get(str(a.get("h")), str(a.get("h")))
        key = (str(a.get("id")), hl)
        if key not in set(items) or key in got:
            continue
        p = a.get("p")
        ok = isinstance(p, (int, float)) and not isinstance(p, bool) and p == p and 0 <= p <= 1
        got[key] = float(p) if ok else None
    free = [f for f in (reply.get("free") or []) if isinstance(f, dict)]
    why = " ".join(str(a.get("why", "")) for a in (reply.get("answers") or []) if isinstance(a, dict))
    return {k: got.get(k) for k in items}, free, why


def run_analyst(pack, items, guard, n_runs=3, rerun_budget=None):
    """Three independent runs; each invalid run re-run once (while the re-run budget lasts). -> list of run dicts:
    {k, rerun, valid, reason, answers, free, why, subset, tokens_in, tokens_out}."""
    def one(k, rerun):
        raw = run_once(pack, guard)
        sub = subset(raw)
        ok, reason, res = check_run(raw)
        ans, free, why = {}, [], ""
        if ok:
            reply = parse_json_reply(res.get("result"))
            if reply is None:
                ok, reason = False, "reply does not parse"
            else:
                ans, free, why = answers_of(reply, items)
                have = sum(1 for v in ans.values() if v is not None)
                if not items or have < 0.8 * len(items):
                    ok, reason = False, "fewer than 80%% of items carry a number (%d of %d)" % (have, len(items))
        ti, to = tokens(res)
        return {"k": k, "rerun": rerun, "valid": ok, "reason": reason, "answers": ans, "free": free, "why": why,
                "subset": sub, "tokens_in": ti, "tokens_out": to, "model": main_model(res)}

    runs = []
    with cf.ThreadPoolExecutor(max_workers=PARALLEL) as ex:
        runs = list(ex.map(lambda k: one(k, False), range(1, n_runs + 1)))
    final = []
    for r in runs:
        final.append(r)
        if not r["valid"]:
            if rerun_budget is not None and rerun_budget[0] <= 0:
                continue
            if rerun_budget is not None:
                rerun_budget[0] -= 1
            final.append(one(r["k"], True))
    return final
