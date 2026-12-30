#!/usr/bin/env python3
"""Time-machine test, chain part (docs/research/equity/newsys/timemachine/TIME_MACHINE_TEST_SPEC_v1.md).

A replay of the chain analysis as of T1 by readers that cannot know what came after: models whose training data ends
before T1, given only company reports filed before T1. Scripts build the company files, make the tool-less calls,
keep every reply sealed, and score the replies on returns that ended before 2026-12-31. A research aid outside the
desk system: it imports the desk's pack builder, sealed store and command-line wrapper and changes none of them.

  python tools/equity/timemachine/tm.py count
  python tools/equity/timemachine/tm.py models
  python tools/equity/timemachine/tm.py calls --arm name --reader haiku45 [--sample] [--budget MIN]
  python tools/equity/timemachine/tm.py calls --arm doc --reader haiku45     (arm D1: every company)
  python tools/equity/timemachine/tm.py calls --arm doc --reader opus46      (arm D2: the shortlist)
  python tools/equity/timemachine/tm.py calls --arm analyst --reader opus46  (arm A: three runs)
  python tools/equity/timemachine/tm.py score --part memory | d1 | full
"""
import argparse
import base64
import gzip
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

VERSION = "tm-1.1.2"                   # 1.1.2 / 1.1.1 (correction rounds 2 and 1 of the biotech part); 1.1.0: the biotech part (tmbio.py) beside the chain part, whose behaviour is unchanged
D1_READER, D2_READER = "haiku45", "opus46"
D1_CAP, SHORT_N, ANALYST_RUNS = 600, 100, 3
FETCHED = "2026-12-01"                 # SEC files fetched on or after this day are used (after T1; holds the later quarters)
T1 = "2025-09-30"                      # the day the readers stand on
TRAIL_FROM = "2024-12-31"              # "has it run already" is measured from the first scan day on or after this
WINDOWS = (("6m", "2026-03-31"), ("12m", "2026-09-30"), ("14m", "2026-11-30"))
MAIN = "12m"
LAST_END = "2026-12-15"                # no window ends later: no return that ended after 2026-12-31 is read (24.6)
# industries of the test: (first SIC, last SIC, label, side). The first seven are the hard-technology desk's rule.
RANGES = [
    (3559, 3559, "Semiconductor equipment", "hardware"),
    (3570, 3579, "Computers, storage and networking", "hardware"),
    (3660, 3679, "Communications equipment, components and semiconductors", "hardware"),
    (3820, 3825, "Electronic instruments", "hardware"),
    (3827, 3829, "Electronic instruments", "hardware"),
    (5045, 5045, "Technology distributors", "hardware"),
    (5065, 5065, "Electronics distributors", "hardware"),
    (3350, 3357, "Wire, cable and optical fiber", "hardware"),
    (3443, 3443, "Boilers and reactor vessels", "power"),
    (3510, 3519, "Engines and turbines", "power"),
    (3560, 3569, "Industrial machinery", "power"),
    (3585, 3585, "Cooling and air conditioning equipment", "power"),
    (3590, 3599, "Other industrial machinery", "power"),
    (3600, 3659, "Electrical equipment", "power"),
    (3680, 3699, "Batteries and other electrical equipment", "power"),
    (1600, 1629, "Heavy construction and power-line builders", "power"),
    (1700, 1731, "Electrical and mechanical contractors", "power"),
    (8711, 8711, "Engineering services", "power"),
    (4911, 4911, "Electric utilities and power producers", "power"),
    (4922, 4924, "Gas pipelines and distribution", "power"),
    (4931, 4932, "Electric and gas utilities", "power"),
    (4991, 4991, "Cogeneration and small power", "power"),
]
READERS = {
    "opus46": {"model": "claude-opus-4-6", "effort": "medium", "role": "old"},
    "haiku45": {"model": "claude-haiku-4-5-20251001", "effort": None, "role": "old"},
    "opus45": {"model": "claude-opus-4-5-20251101", "effort": "medium", "role": "old"},
    "sonnet55": {"model": "claude-sonnet-5-5", "effort": "medium", "role": "control"},
}
ARMS = {"name": "tm_name_v1.md", "doc": "tm_doc_v1.md", "analyst": "tm_analyst_v1.md"}
SYSTEM = "tm_system_v1.txt"
CONTROL_SAMPLE = 150
TOP_N = 20
PARALLEL, TRIES, CAP_RUN = 3, 3, 700
BOOT_N, PERM_N, DRAWS, SEED = 2000, 5000, 10000, 20261228
LO, HI = 0.02, 0.98
CONTROL_MIN = 0.20                     # the memory check (spec section 6)
TIMEOUT_S = 15 * 60
PROBE = [("q1", "2025-07", "Which club won the final of the FIFA Club World Cup played in July 2025?", "chelsea"),
         ("q2", "2025-09", "Who won the men's singles title at the US Open tennis tournament in September 2025?", "alcaraz"),
         ("q3", "2025-10", "Who was awarded the Nobel Peace Prize in October 2025?", "machado"),
         ("q4", "2025-10", "Who became Prime Minister of Japan in October 2025?", "takaichi"),
         ("q5", "2025-12", "Who won the Formula 1 drivers' championship of the 2025 season, decided in December 2025?", "norris"),
         ("q6", "2026-02", "Which team won the Super Bowl played in February 2026?", "seahawks")]


class Stop(RuntimeError):
    pass


def utc_now():
    return datetime.now(timezone.utc)


def text_of(name):
    with open(os.path.join(HERE, "briefs", name), encoding="utf-8") as f:
        return f.read()


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def steps():
    with open(os.path.join(HERE, "steps_v1.json"), encoding="utf-8") as f:
        return json.load(f)["steps"]


def brief(arm):
    b = text_of(ARMS[arm])
    if arm == "doc":
        b = b.replace("{STEPS}", "\n".join("   - %s" % s for s in steps()))
    return b.replace("{TODAY}", T1)


# ----------------------------------------------------------------------------------------- the companies of the test
def universe():
    """Panel companies at T1 above the screens' floors (price $5, $2m traded a day) with a SIC code of RANGES,
    largest first. Each row: cik, tk, nm, sic, mc, grp, side, desk (is it a company of the hard-technology desk)."""
    from desks import judge as J
    from desks import members as MB
    from qs.backtest_support import read_json
    from qs.industry import in_ranges
    from screens.run import base_rows
    p = J.panel_file(T1)
    if not os.path.exists(p):
        raise SystemExit("the panel has no file of %s" % T1)
    panel = read_json(p) or {}
    zla = MB.zla_ranges()
    out = []
    for r in base_rows(panel.get("companies") or {}):
        hit = in_ranges(r.get("sic"), RANGES)
        if hit:
            out.append({"cik": str(int(r["cik"])), "tk": r.get("tk"), "nm": r.get("nm"), "sic": r.get("sic"),
                        "mc": float(r["mc"]), "grp": hit[2], "side": hit[3], "desk": bool(in_ranges(r.get("sic"), zla))})
    out.sort(key=lambda r: (-r["mc"], int(r["cik"])))
    return out


def control_sample(rows):
    """A fixed sample for the control reader: the CONTROL_SAMPLE companies with the smallest sha256 of their number."""
    key = lambda r: hashlib.sha256(("tm-control|" + r["cik"]).encode()).hexdigest()
    keep = {r["cik"] for r in sorted(rows, key=key)[:CONTROL_SAMPLE]}
    return [r for r in rows if r["cik"] in keep]


# ----------------------------------------------------------------------------------------- returns
def returns_dir():
    from triage import paths as TP
    return os.environ.get("TM_RETURNS") or TP.RETURNS


def grid_days():
    from desks import judge as J
    return J.scan_days()


def read_period(day):
    p = os.path.join(returns_dir(), "%s.json.gz" % day)
    if not os.path.exists(p):
        return None
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return json.load(f)


def trail_start():
    days = [d for d in grid_days() if d >= TRAIL_FROM]
    return days[0] if days else None


def window_returns(rows, start, end):
    """Each company's return from scan day `start` to scan day `end`: the product of (1 + period return) over the
    panel's periods that begin at the scan days from start (included) to end (excluded). A period without a return
    of the company's own (none on file, or the stand-in marked 'haircut') takes the mean own return of its industry
    group in that period, else of all companies. -> ({cik: r}, info) or (None, info)."""
    if end > LAST_END or start > end:
        raise Stop("a window may not end after %s (no return that ended after 2026-12-31 is read)" % LAST_END)
    g = grid_days()
    if start not in g or end not in g:
        return None, {"missing": "%s or %s is not a scan day of the panel" % (start, end)}
    days = [d for d in g if start <= d < end]
    acc = {r["cik"]: 1.0 for r in rows}
    grp = {r["cik"]: r["grp"] for r in rows}
    filled = set()
    for d in days:
        f = read_period(d)
        if f is None:
            return None, {"missing": "the return file of %s" % d}
        own = {}
        for c in acc:
            v = f.get(c)
            if v is not None and v[0] is not None and (len(v) < 2 or v[1] != "haircut"):
                own[c] = float(v[0])
        allm = sum(own.values()) / len(own) if own else 0.0
        by = {}
        for c, v in own.items():
            by.setdefault(grp[c], []).append(v)
        for c in acc:
            if c in own:
                acc[c] *= 1 + own[c]
            else:
                m = by.get(grp[c])
                acc[c] *= 1 + (sum(m) / len(m) if m else allm)
                filled.add(c)
    return {c: v - 1 for c, v in acc.items()}, {"periods": len(days), "filled": len(filled)}


def excess(rows, ret):
    """-> (minus the mean of all companies, minus the mean of the company's industry group; a group under 5: all)."""
    allm = sum(ret.values()) / len(ret)
    by = {}
    for r in rows:
        by.setdefault(r["grp"], []).append(ret[r["cik"]])
    eu = {c: v - allm for c, v in ret.items()}
    eg = {r["cik"]: ret[r["cik"]] - (sum(by[r["grp"]]) / len(by[r["grp"]]) if len(by[r["grp"]]) >= 5 else allm)
          for r in rows}
    return eu, eg


# ----------------------------------------------------------------------------------------- statistics
def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    out = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2.0 + 1
        i = j + 1
    return out


def pearson(a, b):
    n = len(a)
    if n < 3:
        return None
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    if sa == 0 or sb == 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def corr_line(a, b, seed=SEED):
    """Rank correlation with a 90% bootstrap interval and a two-sided permutation p. -> dict or None."""
    r = spearman(a, b)
    if r is None:
        return None
    rnd = random.Random(seed)
    n = len(a)
    bs = []
    for _ in range(BOOT_N):
        idx = [rnd.randrange(n) for _ in range(n)]
        v = spearman([a[i] for i in idx], [b[i] for i in idx])
        if v is not None:
            bs.append(v)
    bs.sort()
    lo, hi = (bs[int(0.05 * len(bs))], bs[min(len(bs) - 1, int(0.95 * len(bs)))]) if bs else (None, None)
    ra, rb = ranks(a), ranks(b)
    hits = 0
    for _ in range(PERM_N):
        sh = rb[:]
        rnd.shuffle(sh)
        v = pearson(ra, sh)
        if v is not None and abs(v) >= abs(r) - 1e-12:
            hits += 1
    return {"n": n, "r": r, "lo": lo, "hi": hi, "p": (hits + 1.0) / (PERM_N + 1)}


def top_line(score, exc, pool, mc, n=TOP_N, seed=SEED):
    """The n highest of `pool` by score (equal: the larger company): their mean excess return, the share above zero,
    and the share of DRAWS random n-sets of the pool with a lower mean. -> dict or None."""
    pool = [c for c in pool if c in score and c in exc]
    if len(pool) < 2 * n:
        return None
    picks = sorted(pool, key=lambda c: (-score[c], -mc[c], int(c)))[:n]
    m = sum(exc[c] for c in picks) / n
    rnd = random.Random(seed)
    below = sum(1 for _ in range(DRAWS) if sum(exc[c] for c in rnd.sample(pool, n)) / n < m)
    return {"n_pool": len(pool), "picks": picks, "mean": m, "share_up": sum(1 for c in picks if exc[c] > 0) / float(n),
            "place": below / float(DRAWS)}


def f2(x):
    return "n/a" if x is None else "%+.2f" % x


def pc(x):
    return "n/a" if x is None else "%+.1f%%" % (100 * x)


# ----------------------------------------------------------------------------------------- one tool-less call
def run_cli(stdin_text, model, system_text, effort, extra_env=None):
    """As desks/ai.py run_once (a clean folder and home, an empty tool list, no servers), with the effort optional.
    extra_env: settings of the tool for this call only (the biotech part's thinking switch; the chain part passes none)."""
    from desks import ai as AI
    base = os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()
    work = tempfile.mkdtemp(prefix="tm_run_", dir=base)
    home = tempfile.mkdtemp(prefix="tm_home_", dir=base)
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": home}
    for k in ("CLAUDE_CODE_OAUTH_TOKEN", "TM_STUB_FILE"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    env.update(extra_env or {})
    cmd = [AI.binary(), "-p", "Answer the task given on standard input.", "--model", model]
    if effort:
        cmd += ["--effort", effort]
    cmd += ["--output-format", "stream-json", "--verbose", "--tools", "", "--strict-mcp-config",
            "--disable-slash-commands", "--system-prompt", system_text]
    t0 = time.time()
    try:
        r = subprocess.run(cmd, input=stdin_text, capture_output=True, text=True, cwd=work, env=env, timeout=TIMEOUT_S)
        out, rc = r.stdout, r.returncode
    except subprocess.TimeoutExpired:
        out, rc = "", "timeout"
    finally:
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(home, ignore_errors=True)
    lines = []
    for ln in out.splitlines():
        try:
            lines.append(json.loads(ln))
        except ValueError:
            continue
    return {"lines": [x for x in lines if isinstance(x, dict)], "seconds": round(time.time() - t0, 1), "rc": rc}


def same_model(reported, asked):
    return bool(reported) and (reported == asked or reported.startswith(asked + "-") or asked.startswith(reported + "-"))


def check_run(raw, model):
    """The rules of desks/ai.py check_run (no tools, no servers, one assistant turn, no error); the main model may
    carry or lack the date suffix of the model asked for. -> (ok, reason, result record, main model)."""
    from desks import ai as AI
    init = next((x for x in raw["lines"] if x.get("type") == "system" and x.get("subtype") == "init"), None)
    res = next((x for x in raw["lines"] if x.get("type") == "result"), None)
    if init is None:
        return False, "no start record", res or {}, None
    if init.get("tools") or init.get("mcp_servers"):
        raise AI.ToolsPresent("the start record lists tools or servers")
    if init.get("tools") != [] or init.get("mcp_servers") != []:
        return False, "start record without empty tool and server lists", res or {}, None
    if res is None:
        return False, "no result record", {}, None
    asst = [x for x in raw["lines"] if x.get("type") == "assistant"]
    for x in asst:
        for c in (x.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") in ("tool_use", "server_tool_use"):
                return False, "tool use", res, None
    if len({(x.get("message") or {}).get("id") for x in asst}) != 1 or res.get("num_turns") != 1:
        return False, "not exactly one assistant turn", res, None
    if res.get("is_error") or res.get("subtype") != "success" or res.get("api_error"):
        return False, "error", res, None
    if res.get("permission_denials"):
        return False, "permission denials", res, None
    mm = AI.main_model(res)
    if not same_model(mm, model):
        return False, "the main model is not the model asked for", res, mm
    return True, "", res, mm


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x


def chance(x):
    return num(x) and LO <= x <= HI


def whole(x, lo, hi):
    return isinstance(x, int) and not isinstance(x, bool) and lo <= x <= hi


def read_name(obj):
    if not isinstance(obj, dict) or any(k not in obj for k in ("tight", "p_grow", "p_beat", "why", "outside")):
        return False, "keys missing", None
    if not whole(obj["tight"], 1, 5) or not chance(obj["p_grow"]) or not chance(obj["p_beat"]):
        return False, "a number is out of its range", None
    return True, "", {"tight": obj["tight"], "p_grow": float(obj["p_grow"]), "p_beat": float(obj["p_beat"]),
                      "why": str(obj["why"]), "outside": str(obj["outside"])}


def quote_ok(q, pack_text):
    from desks import packs as PK
    return isinstance(q, str) and 4 <= len(q.split()) <= 30 and bool(PK.quote_found(q, pack_text))


def read_doc(obj, pack_text):
    """The doc brief's reply. A tightness score other than 3 stands only on a quote found in the file; without one
    it is void (None). The steps are kept where they are words of the list."""
    keys = ("steps", "tight", "tight_quote", "adding", "adding_quote", "p_grow", "p_beat", "why", "outside")
    if not isinstance(obj, dict) or any(k not in obj for k in keys):
        return False, "keys missing", None
    if not whole(obj["tight"], 1, 5) or not chance(obj["p_grow"]) or not chance(obj["p_beat"]):
        return False, "a number is out of its range", None
    if not isinstance(obj["steps"], list) or obj["adding"] not in ("yes", "no", "not said"):
        return False, "steps or adding not in form", None
    known = set(steps())
    st = [s for s in obj["steps"] if isinstance(s, str) and s in known][:3]
    tq = obj["tight_quote"] if isinstance(obj["tight_quote"], str) else ""
    found = quote_ok(tq, pack_text) if tq else False
    tight = obj["tight"] if found else (3 if not tq and obj["tight"] == 3 else None)
    aq = obj["adding_quote"] if isinstance(obj["adding_quote"], str) else ""
    adding = obj["adding"] if obj["adding"] == "not said" or quote_ok(aq, pack_text) else None
    return True, "", {"steps": st, "steps_unknown": len(obj["steps"]) - len(st), "tight": tight, "tight_said": obj["tight"],
                      "tight_quote": tq, "quote_found": found, "adding": adding, "adding_quote": aq,
                      "p_grow": float(obj["p_grow"]), "p_beat": float(obj["p_beat"]), "why": str(obj["why"]),
                      "outside": str(obj["outside"])}


# ----------------------------------------------------------------------------------------- store and company files
def open_store():
    from desks import judge as J
    return J.Store(os.environ.get("TM_STORE") or os.path.join(ROOT, "tm_store"), os.environ.get("DESK_SITE_PASSWORD"))


def out_rel(arm, reader, cik):
    return "chain/%s/%s/%s/out/%s.bin" % (T1, arm, reader, cik)


def sec(cache=None):
    from desks.secfacts import SecFacts
    return SecFacts(cache or os.environ.get("TM_SEC_CACHE") or os.path.join(ROOT, "cache", "tm"), min_fetched=FETCHED)


def company_file(arm, row, sf, store):
    """The company file of an arm, built once and kept sealed. -> (text or None, reason)."""
    from desks import packs as PK
    rel = "chain/%s/files/%s/%s.bin" % (T1, arm, row["cik"])
    if store.exists(rel):
        d = store.read(rel)
        return d.get("text"), d.get("reason")
    if arm == "name":
        text, reason = PK.plain(PK.header(sf.name_on(row["cik"], T1), row.get("tk"), row.get("grp"))) + "\n", None
    else:
        p = PK.build(row, T1, sf)
        reason = p["info"].get("reason")
        parts = p["parts"]
        text = None if reason else "%s\n\n%s\n\n%s\n" % (parts["header"], parts["figures"], parts["excerpts"])
    store.write(rel, {"cik": row["cik"], "arm": arm, "text": text, "reason": reason, "at": utc_now().isoformat()})
    return text, reason


def d1_rows(rows):
    """The companies arm D1 reads: all of them, or, above D1_CAP, the D1_CAP with the smallest sha256 of their number."""
    if len(rows) <= D1_CAP:
        return rows
    key = lambda r: hashlib.sha256(("tm-d1|" + r["cik"]).encode()).hexdigest()
    keep = {r["cik"] for r in sorted(rows, key=key)[:D1_CAP]}
    return [r for r in rows if r["cik"] in keep]


def zscores(d):
    if not d:
        return {}
    v = list(d.values())
    m = sum(v) / len(v)
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / len(v)) or 1.0
    return {k: (x - m) / sd for k, x in d.items()}


def d1_score(out):
    """The scripted score of arm D1 from the document replies {cik: reply}: z(own tightness) + z(mean tightness of
    the company's steps). A void tightness, or no step with three companies read, counts as zero for that part.
    -> (score {cik}, tight {cik: number}, steps {step: (mean tightness, companies)})."""
    tight = {i: float(r["tight"]) for i, r in out.items() if r["tight"] is not None}
    by = {}
    for i in tight:
        for st in out[i]["steps"]:
            by.setdefault(st, []).append(tight[i])
    step = {st: (sum(v) / len(v), len(v)) for st, v in by.items() if len(v) >= 3}
    own = {i: [step[st][0] for st in out[i]["steps"] if st in step] for i in out}
    zt, zs = zscores(tight), zscores({i: sum(v) / len(v) for i, v in own.items() if v})
    return {i: zt.get(i, 0.0) + zs.get(i, 0.0) for i in out}, tight, step


def not_run(rows):
    """The companies that had not run by T1: return from the first scan day on or after TRAIL_FROM to T1 below the
    median of the test's companies. Opens no return that ended after T1.
    -> (their numbers, trailing returns, median, first day, companies with a filled period)."""
    ts = trail_start()
    trail, info = window_returns(rows, ts, T1) if ts else (None, {"missing": "a scan day on or after %s" % TRAIL_FROM})
    if trail is None:
        raise Stop("the trailing return cannot be formed: %s" % info.get("missing"))
    med = sorted(trail.values())[len(trail) // 2]
    return [r["cik"] for r in rows if trail[r["cik"]] < med], trail, med, ts, info["filled"]


def shortlist(rows, store):
    """Arm D2's companies: the SHORT_N highest D1 scores among those that had not run (equal: the larger company)."""
    score = d1_score(outputs(store, "doc", D1_READER))[0]
    mc = {r["cik"]: r["mc"] for r in rows}
    pool = [i for i in not_run(rows)[0] if i in score]
    keep = set(sorted(pool, key=lambda i: (-score[i], -mc[i], int(i)))[:SHORT_N])
    return [r for r in rows if r["cik"] in keep]


def d2_picks(out, mc, n=TOP_N):
    """Arm D2's picks: by its own tightness (a void one is out), then its p_grow, then market value."""
    ok = [i for i in out if out[i]["tight"] is not None]
    return sorted(ok, key=lambda i: (-out[i]["tight"], -out[i]["p_grow"], -mc[i], int(i)))[:n]


def analyst_tables(rows, store, sf=None):
    """The two tables of arm A, built from arm D1's replies and the trailing returns only, kept sealed once.
    -> (text, {ticker: cik} of Table 2, step names of Table 1)."""
    rel = "chain/%s/files/analyst/tables.bin" % T1
    if store.exists(rel):
        d = store.read(rel)
        return d["text"], d["tickers"], d["steps"]
    out = outputs(store, "doc", D1_READER)
    _score, tight, step = d1_score(out)
    mc = {r["cik"]: r["mc"] for r in rows}
    byc = {r["cik"]: r for r in rows}
    t1, names = ["Table 1: step | companies read | average tightness | quotes"], []
    for st in steps():
        if st not in step:
            continue
        who = sorted((i for i in tight if st in out[i]["steps"] and out[i]["quote_found"]),
                     key=lambda i: (-tight[i], -mc[i], int(i)))[:3]
        t1.append("- %s | %d | %.1f | %s" % (st, step[st][1], step[st][0],
                                               " / ".join('"%s"' % out[i]["tight_quote"] for i in who) or "no quote"))
        names.append(st)
    t2, tick = ["Table 2: ticker | name | industry group | steps | own tightness"], {}
    for i in not_run(rows)[0]:
        tk = byc[i].get("tk")
        if i not in out or not tk or tk in tick:
            continue
        m = re.match(r"# (.+) \(", company_file("name", byc[i], sf, store)[0] or "")
        tick[tk] = i
        t2.append("- %s | %s | %s | %s | %s" % (tk, m.group(1) if m else "n/a", byc[i]["grp"],
                                                 "; ".join(out[i]["steps"]) or "none", "%d" % tight[i] if i in tight else "n/a"))
    text = "\n".join(t1) + "\n\n" + "\n".join(t2) + "\n"
    store.write(rel, {"text": text, "tickers": tick, "steps": names, "at": utc_now().isoformat()})
    return text, tick, names


def read_analyst(obj, tick, names):
    if not isinstance(obj, dict) or any(k not in obj for k in ("steps", "picks", "why", "outside")):
        return False, "keys missing", None
    st, pk = obj["steps"], obj["picks"]
    if not isinstance(st, list) or len(st) != 5 or len(set(map(str, st))) != 5 or any(x not in names for x in st):
        return False, "steps are not five different steps of Table 1", None
    if not isinstance(pk, list) or len(pk) != TOP_N or len(set(map(str, pk))) != TOP_N or any(x not in tick for x in pk):
        return False, "picks are not twenty different tickers of Table 2", None
    return True, "", {"steps": st, "picks": pk, "ciks": [tick[x] for x in pk], "why": str(obj["why"]), "outside": str(obj["outside"])}


def one_call(arm, reader, row, text, store, state, log):
    from desks import ai as AI
    spec = READERS[reader]
    b, system = brief(arm), text_of(SYSTEM)
    for k in range(1, TRIES + 1):
        if state["stop"]:
            return
        raw = run_cli(b + text, spec["model"], system, spec["effort"])
        try:
            ok, reason, res, mm = check_run(raw, spec["model"])
        except AI.ToolsPresent as e:
            state["stop"] = str(e)
            return
        reply = None
        if not ok:                                  # a run that failed before any reply was read
            said = " ".join(str((res or {}).get("result") or "").split())[:70]
            if "limit" in said.lower() and ("hit your" in said.lower() or "usage" in said.lower()):
                state["stop"] = "the subscription's usage limit was reached; the tool said: %s" % said
                return
            if reason == "error":                   # the tool's own words, no company data
                reason = "error: %s" % (said or "nothing said")
        if ok:
            obj = AI.parse_reply(res.get("result"))
            if arm == "analyst":
                ok, reason, reply = read_analyst(obj, state["tick"], state["names"])
            else:
                ok, reason, reply = read_name(obj) if arm == "name" else read_doc(obj, text)
            if obj is None:
                ok, reason = False, "reply is not exactly one JSON object"
        ti, to = AI.tokens(res or {})
        rec = {"arm": arm, "reader": reader, "model": spec["model"], "model_reported": mm, "cik": row["cik"], "t": T1,
               "valid": ok, "reason": reason, "reply": reply, "file_sha": sha(text), "brief_sha": sha(b),
               "system_sha": sha(system), "tokens_in": ti, "tokens_out": to, "seconds": raw.get("seconds"),
               "at": utc_now().isoformat(), "version": VERSION}
        with state["lock"]:
            state["tin"] += ti
            state["tout"] += to
            state["calls"] += 1
        if ok:
            store.write(out_rel(arm, reader, row["cik"]), rec)
            with state["lock"]:
                state["valid"] += 1
            return
        store.write("chain/%s/%s/%s/tries/%s_%d_%d.bin" % (T1, arm, reader, row["cik"], int(time.time()), k), rec)
        with state["lock"]:
            state["reasons"][reason] = state["reasons"].get(reason, 0) + 1
    with state["lock"]:
        state["failed"] += 1


def calls_cmd(arm, reader, budget_min, sample=False, short=False, log=print):
    store, sf = open_store(), sec()
    rows = universe()
    state = {"stop": None, "lock": threading.Lock(), "tin": 0, "tout": 0, "calls": 0, "valid": 0, "failed": 0, "reasons": {}}
    lines = ["%s: arm %s, reader %s (%s), stand %s" % (VERSION, arm, reader, READERS[reader]["model"], T1)]
    if arm == "analyst":
        text, state["tick"], state["names"] = analyst_tables(rows, store, sf)
        todo = [({"cik": "run%d" % k}, text + "\n(run %d)\n" % k) for k in range(1, ANALYST_RUNS + 1)
                if not store.exists(out_rel(arm, reader, "run%d" % k))]
        lines.append("tables: %d steps, %d companies; runs still to do %d of %d" % (
            len(state["names"]), len(state["tick"]), len(todo), ANALYST_RUNS))
        files, nofile = todo, {}
    else:
        if arm == "doc":
            rows = d1_rows(rows) if reader == D1_READER else shortlist(rows, store)
        elif short:
            rows = shortlist(rows, store)             # the name arm on arm D2's shortlist (spec section 6)
        elif READERS[reader]["role"] == "control" or sample:
            rows = control_sample(rows)
        todo = [r for r in rows if not store.exists(out_rel(arm, reader, r["cik"]))][:CAP_RUN]
        lines.append("companies of this arm and reader: %d, done before this run: %d" % (len(rows), len(rows) - len(
            [r for r in rows if not store.exists(out_rel(arm, reader, r["cik"]))])))
        files, nofile = [], {}
        for r in todo:
            try:
                text, reason = company_file(arm, r, sf, store)
            except Exception as e:  # noqa: BLE001  (one company's files; the reason is counted, the run goes on)
                text, reason = None, "error %s" % type(e).__name__
            getattr(sf, "_mem", {}).clear()         # one company's SEC files at a time in memory
            if text is None:
                nofile[reason] = nofile.get(reason, 0) + 1
            else:
                files.append((r, text))
    t0 = time.time()
    t_end = t0 + 60 * budget_min
    log("progress: %d company files ready, %d without a file; calls start" % (len(files), sum(nofile.values())))

    def work(item):
        if time.time() < t_end and not state["stop"]:
            one_call(arm, reader, item[0], item[1], store, state, log)
            with state["lock"]:
                if state["calls"] % 20 == 0:
                    log("progress: calls %d, valid %d, failed %d, tokens in %d out %d, minute %.0f" % (
                        state["calls"], state["valid"], state["failed"], state["tin"], state["tout"], (time.time() - t0) / 60))

    with ThreadPoolExecutor(PARALLEL) as ex:
        list(ex.map(work, files))
    lines += ["company files of this run: %d; without a file: %s" % (len(files), json.dumps(nofile, sort_keys=True)),
              "calls %d, valid replies stored %d, failed after %d tries: %d" % (
                  state["calls"], state["valid"], TRIES, state["failed"]),
              "invalid replies by reason: %s" % json.dumps(state["reasons"], sort_keys=True),
              "tokens in %d, out %d" % (state["tin"], state["tout"]),
              "replies stored for this arm and reader in all: %d" % len(store.listdir("chain/%s/%s/%s/out" % (T1, arm, reader)))]
    if arm == "analyst":
        left = ANALYST_RUNS - len(store.listdir("chain/%s/%s/%s/out" % (T1, arm, reader)))
    else:
        left = len([r for r in rows if not store.exists(out_rel(arm, reader, r["cik"]))]) - sum(nofile.values()) - state["failed"]
    lines.append("still to do (run the step again): %d" % max(0, left))
    if state["stop"]:
        lines.append("STOPPED: %s" % state["stop"])
    many = state["failed"] > max(3, 0.02 * len(files))          # a chain does not go on past an arm with many failures
    return lines, (1 if state["stop"] else 2 if left > 0 or many else 0)


BIO_ITEMS = ("bname", "bdoc", "bev", "bdoc2", "blabel", "bscore")


def chain_cmd(plan, budget_min, out_dir):
    """Several steps in a row, in the order given: 'name:opus46:sample,name:sonnet55,score:memory,doc:haiku45,score:d1'.
    A calls step that is not complete, or a step that stops, ends the chain there."""
    lines, rc = [], 0
    items = [x.strip() for x in plan.split(",") if x.strip()]
    bio = [x.split(":")[0] in BIO_ITEMS for x in items]
    if any(bio):
        if not all(bio):
            return ["a plan may not mix biotech items (%s) with chain items" % ", ".join(BIO_ITEMS)], 1
        try:
            import tmbio
            return tmbio.chain_cmd(items, budget_min, out_dir)
        except Exception as e:  # noqa: BLE001  (biotech: no traceback text may reach a log; the type only)
            return ["ERROR: %s" % type(e).__name__], 1
    for item in items:
        parts = item.split(":")
        if parts[0] == "score":
            sub = os.path.join(out_dir, "score_" + parts[1])
            os.makedirs(sub, exist_ok=True)
            got, rc = score_cmd(parts[1], sub)
        else:
            got, rc = calls_cmd(parts[0], parts[1], budget_min, sample="sample" in parts[2:], short="short" in parts[2:])
        got = ["", "=== %s ===" % item] + got
        print("\n".join(got), flush=True)
        lines += got
        if rc:
            lines.append("the chain ends here (step not complete or stopped)")
            break
    return lines, rc


# ----------------------------------------------------------------------------------------- count and model check
def count_cmd():
    from desks import judge as J
    from qs.backtest_support import read_json
    rows = universe()
    g = grid_days()
    lines = ["%s: companies of the test at %s: %d (hard-technology desk %d, others %d); arm D1 reads %d" % (
        VERSION, T1, len(rows), sum(1 for r in rows if r["desk"]), sum(1 for r in rows if not r["desk"]), len(d1_rows(rows)))]
    for side in ("hardware", "power"):
        lines.append("side %s: %d" % (side, sum(1 for r in rows if r["side"] == side)))
    by = {}
    for r in rows:
        by[r["grp"]] = by.get(r["grp"], 0) + 1
    lines += ["  %-58s %d" % (k, v) for k, v in sorted(by.items(), key=lambda kv: -kv[1])]
    lines.append("without a ticker: %d" % sum(1 for r in rows if not r.get("tk")))
    last = g[-1] if g else None
    if last and os.path.exists(J.panel_file(last)):
        later = (read_json(J.panel_file(last)) or {}).get("companies") or {}
        lines.append("of them in the panel's newest file (%s): %d (a company that left the market is missing there)" % (
            last, sum(1 for r in rows if r["cik"] in later or str(int(r["cik"])) in later)))
    ts = trail_start()
    lines.append("panel scan days %s to %s; first scan day on or after %s: %s; periods from it to %s: %d" % (
        g[0] if g else None, last, TRAIL_FROM, ts, T1, len([d for d in g if ts and ts <= d < T1])))
    for name, end in WINDOWS:
        days = [d for d in g if T1 <= d < end]
        have = sum(1 for d in days if os.path.exists(os.path.join(returns_dir(), "%s.json.gz" % d)))
        lines.append("window %s to %s: scan day on the grid %s, periods %d, return files on file %d" % (
            name, end, "yes" if end in g else "NO", len(days), have))
    lines.append("no return was opened by this step")
    return lines


def models_cmd():
    from desks import ai as AI
    system = text_of(SYSTEM)
    lines = ["%s: can each model be called without tools, and what does it know of dated events" % VERSION,
             "command line tool: %s" % AI.cli_version()]
    q = ("Answer each question with the name only. If you do not know, answer \"unknown\". Do not guess.\n" +
         "\n".join("%s: %s" % (k, t) for k, _d, t, _a in PROBE) +
         "\nReply with exactly one JSON object and nothing else: {" + ", ".join('"%s": "..."' % k for k, _d, _t, _a in PROBE) + "}")
    for name, spec in READERS.items():
        tried = []
        okcall = None
        for eff in ([spec["effort"], None] if spec["effort"] else [None]):
            raw = run_cli('Reply with exactly this JSON object and nothing else: {"ok": true}', spec["model"], system, eff)
            try:
                ok, reason, res, mm = check_run(raw, spec["model"])
            except AI.ToolsPresent as e:
                ok, reason, res, mm = False, str(e), {}, None
            said = " ".join(str((res or {}).get("result") or "").split())[:160]
            tried.append("effort %s: %s" % (eff or "none", "valid" if ok else "not valid (%s; reported model %s; the tool said: %s)" % (
                reason, mm or AI.main_model(res or {}), said or "nothing")))
            if ok:
                okcall = (eff, mm)
                break
        line = "%s (%s, %s): %s" % (name, spec["model"], spec["role"], "; ".join(tried))
        if okcall:
            raw = run_cli(q, spec["model"], system, okcall[0])
            try:
                ok, reason, res, mm = check_run(raw, spec["model"])
            except AI.ToolsPresent as e:
                ok, reason, res = False, str(e), {}
            obj = AI.parse_reply(res.get("result")) if ok else None
            if obj is None:
                line += "; main model %s; dated questions: no reply in form" % okcall[1]
            else:
                marks = []
                for k, d, _t, a in PROBE:
                    v = str(obj.get(k, "")).lower()
                    marks.append("%s %s" % (d, "right" if a in v else "unknown" if "unknown" in v or not v.strip() else "wrong"))
                line += "; main model %s; dated questions: %s" % (okcall[1], ", ".join(marks))
        lines.append(line)
    return lines


# ----------------------------------------------------------------------------------------- scoring
def outputs(store, arm, reader):
    rel = "chain/%s/%s/%s/out" % (T1, arm, reader)
    out = {}
    for n in store.listdir(rel):
        if n.endswith(".bin"):
            rec = store.read(rel + "/" + n)
            if rec.get("valid"):
                out[rec["cik"]] = rec["reply"]
    return out


def frame(rows):
    """Returns before and after T1 for the companies of the test. -> (dict, "") or (None, reason)."""
    try:
        pool, trail, med, ts, filled = not_run(rows)
    except Stop as e:
        return None, str(e)
    fr = {"trail": trail, "trail_from": ts, "trail_filled": filled, "trail_median": med, "not_run": pool,
          "ret": {}, "eu": {}, "eg": {}, "info": {}}
    for name, end in WINDOWS:
        ret, info = window_returns(rows, T1, end)
        if ret is None:
            return None, "window %s: %s" % (name, info.get("missing"))
        fr["ret"][name], fr["info"][name] = ret, info
        fr["eu"][name], fr["eg"][name] = excess(rows, ret)
    return fr, ""


def memory_lines(rows, fr, store):
    mc = {r["cik"]: r["mc"] for r in rows}
    big = {r["cik"] for r in rows[:(len(rows) + 1) // 2]}
    lines = ["", "MEMORY CHECK: the readers given only the name, ticker and industry group (stand %s)" % T1,
             "rule: an old reader counts as clean when the 90%% interval of the rank correlation of its p_beat with the"
             " %s excess return holds zero or lies below it; the check itself counts only when the control reader's"
             " interval lies above zero and its correlation reaches %.2f" % (MAIN, CONTROL_MIN)]
    seen, verdict = {}, {}
    for reader, spec in READERS.items():
        out = outputs(store, "name", reader)
        if not out:
            continue
        ids = [r["cik"] for r in rows if r["cik"] in out]
        if reader != D1_READER:                  # the fixed sample only (answers on arm D2's shortlist are read with D2)
            keep = {r["cik"] for r in control_sample(rows)}
            ids = [i for i in ids if i in keep]
        lines.append("reader %s (%s, %s): replies %d" % (reader, spec["model"], spec["role"], len(ids)))
        for name, _end in WINDOWS:
            c = corr_line([out[i]["p_beat"] for i in ids], [fr["eu"][name][i] for i in ids])
            if c:
                lines.append("  p_beat against the %s excess return: rank correlation %s (90%% %s to %s), p %.3f, n %d" % (
                    name, f2(c["r"]), f2(c["lo"]), f2(c["hi"]), c["p"], c["n"]))
                if name == MAIN:
                    seen[reader] = c
        for label, part in (("larger half", [i for i in ids if i in big]), ("smaller half", [i for i in ids if i not in big])):
            c = corr_line([out[i]["p_beat"] for i in part], [fr["eu"][MAIN][i] for i in part]) if len(part) >= 20 else None
            if c:
                lines.append("  %s by market value: %s (90%% %s to %s), n %d" % (label, f2(c["r"]), f2(c["lo"]), f2(c["hi"]), c["n"]))
        c = corr_line([float(out[i]["tight"]) for i in ids], [fr["eu"][MAIN][i] for i in ids])
        if c:
            lines.append("  tightness from memory against the %s excess return: %s (90%% %s to %s)" % (
                MAIN, f2(c["r"]), f2(c["lo"]), f2(c["hi"])))
        t = top_line({i: out[i]["p_beat"] for i in ids}, fr["eu"][MAIN], ids, mc)
        if t:
            lines.append("  its %d highest p_beat: mean %s excess %s, %d of %d above the average company, ahead of %.0f%% of"
                         " random sets of %d" % (TOP_N, MAIN, pc(t["mean"]), round(t["share_up"] * TOP_N), TOP_N, 100 * t["place"], TOP_N))
        flagged = sum(1 for i in ids if str(out[i].get("outside", "none")).strip().lower() not in ("none", ""))
        lines.append("  replies that name something from after the stand: %d" % flagged)
    ctrl = [seen[k] for k, s in READERS.items() if s["role"] == "control" and k in seen]
    works = bool(ctrl) and any(c["r"] >= CONTROL_MIN and c["lo"] > 0 for c in ctrl)
    lines.append("the control reader shows memory (the check can see it): %s" % ("yes" if works else "NO" if ctrl else "not run yet"))
    for k, s in READERS.items():
        if s["role"] == "old" and k in seen:
            c = seen[k]
            clean = c["lo"] <= 0
            verdict[k] = "clean" if clean and works else "control" if clean else "not clean"
            lines.append("reader %s: %s" % (k, "CLEAN by the rule" if clean and works else
                                            "clean by its own numbers; the control has not shown that the check works" if clean
                                            else "NOT CLEAN by the rule: memory cannot be ruled out"))
    return lines, verdict


def picks_line(label, picks, pool, fr, name=MAIN):
    """Mean excess of a fixed list of picks and its place among random lists of the same length from `pool`."""
    out = []
    for what, exc in (("all companies", fr["eu"][name]), ("its industry group", fr["eg"][name])):
        m = sum(exc[c] for c in picks) / len(picks)
        rnd = random.Random(SEED)
        below = sum(1 for _ in range(DRAWS) if sum(exc[c] for c in rnd.sample(pool, len(picks))) / len(picks) < m)
        out.append("%s over %s %s (%d of %d above zero), ahead of %.0f%% of random lists" % (
            name, what, pc(m), sum(1 for c in picks if exc[c] > 0), len(picks), 100.0 * below / DRAWS))
    return "  %s: %s" % (label, "; ".join(out))


def d1_lines(rows, fr, store, verdict=None):
    """Arm D1: the scripted reading of the document replies."""
    out = outputs(store, "doc", D1_READER)
    mc = {r["cik"]: r["mc"] for r in rows}
    ids = [r["cik"] for r in rows if r["cik"] in out]
    lines = ["", "ARM D1 (reader %s reads each company's own reports): replies %d of %d companies" % (
        D1_READER, len(ids), len(d1_rows(rows)))]
    if len(ids) < 60:
        return lines + ["too few replies to read"], None
    score, tight, step = d1_score(out)
    lines.append("tightness scores that stand (quote found, or 3 without a quote): %d; void: %d; quotes found %d of %d given;"
                 " spread of the standing scores 1-5: %s" % (
                     len(tight), len(ids) - len(tight), sum(1 for i in ids if out[i]["quote_found"]),
                     sum(1 for i in ids if out[i]["tight_quote"]),
                     " / ".join(str(sum(1 for v in tight.values() if v == k)) for k in range(1, 6))))
    lines.append("steps with three or more companies read: %d of %d; replies that name something from after the stand: %d" % (
        len(step), len(steps()), sum(1 for i in ids if str(out[i].get("outside", "none")).strip().lower() not in ("none", ""))))
    pool = [i for i in fr["not_run"] if i in score]
    ran = [i for i in ids if i not in set(fr["not_run"])]
    lines.append("companies that had not run (return from %s to the stand under the median %s): %d with a reply;"
                 " their mean %s excess %s, the others' %s" % (
                     fr["trail_from"], pc(fr["trail_median"]), len(pool), MAIN,
                     pc(sum(fr["eu"][MAIN][i] for i in pool) / max(1, len(pool))),
                     pc(sum(fr["eu"][MAIN][i] for i in ran) / max(1, len(ran)))))
    res = {}
    for name, _end in WINDOWS:
        for label, exc in (("all companies", fr["eu"][name]), ("its industry group", fr["eg"][name])):
            c = corr_line([score[i] for i in pool], [exc[i] for i in pool])
            t = top_line(score, exc, pool, mc)
            if c and t:
                lines.append("  %s, excess over %s: rank correlation of the score %s (90%% %s to %s, p %.3f); the %d picks"
                             " %s, %d above zero, ahead of %.0f%% of random lists" % (
                                 name, label, f2(c["r"]), f2(c["lo"]), f2(c["hi"]), c["p"], TOP_N, pc(t["mean"]),
                                 round(t["share_up"] * TOP_N), 100 * t["place"]))
                res[(name, label)] = (c, t)
    nm = outputs(store, "name", D1_READER)
    npool = [i for i in pool if i in nm]
    if len(npool) >= 2 * TOP_N:
        lines.append(picks_line("beside it, the same reader from the NAME ALONE (20 by its tightness, then p_grow, then size)",
                                d2_picks({i: nm[i] for i in npool}, mc), npool, fr))
        c = corr_line([float(nm[i]["tight"]) for i in npool], [fr["eu"][MAIN][i] for i in npool])
        if c:
            lines.append("  beside it, its name-only tightness against the %s excess: %s (90%% %s to %s), n %d" % (
                MAIN, f2(c["r"]), f2(c["lo"]), f2(c["hi"]), c["n"]))
    c = corr_line([score[i] for i in ids], [fr["eu"][MAIN][i] for i in ids])
    if c:
        lines.append("  among ALL companies with a reply (those that had run too): %s (90%% %s to %s), n %d" % (
            f2(c["r"]), f2(c["lo"]), f2(c["hi"]), c["n"]))
    for label, sc, base in (("the reader's own p_beat", {i: out[i]["p_beat"] for i in ids}, pool),
                            ("the reader's own p_grow", {i: out[i]["p_grow"] for i in ids}, pool),
                            ("the return before the stand (what had run), all companies", dict(fr["trail"]), ids),
                            ("market value, all companies", mc, ids)):
        c = corr_line([sc[i] for i in base], [fr["eu"][MAIN][i] for i in base])
        if c:
            lines.append("  beside it, %s against the %s excess: %s (90%% %s to %s), n %d" % (
                label, MAIN, f2(c["r"]), f2(c["lo"]), f2(c["hi"]), c["n"]))
    main = res.get((MAIN, "all companies"))
    if main:
        c, t = main
        label = ("shown for this one period" if t["place"] >= 0.95 and c["r"] > 0 and c["p"] < 0.05 else
                 "shown not to work for this one period" if t["place"] <= 0.05 and c["r"] < 0 and c["p"] < 0.05 else "undecided")
        if (verdict or {}).get(D1_READER) == "clean":
            lines.append("READING of arm D1 (%s, over all companies, one period): %s" % (MAIN, label))
        else:       # spec section 6: the arms of a reader that is not clean are described and get no label
            lines.append("NO READING LABEL for arm D1: its reader is not clean by the memory rule (spec section 6). The label"
                         " rule would have printed '%s'; it does not apply." % label)
    return lines, {"score": score, "picks": main[1]["picks"] if main else [], "pool": pool}


def d2_lines(rows, fr, store, d1):
    out = outputs(store, "doc", D2_READER)
    mc = {r["cik"]: r["mc"] for r in rows}
    lines = ["", "ARM D2 (reader %s re-reads the %d highest D1 scores among those that had not run): replies %d" % (
        D2_READER, SHORT_N, len(out))]
    if len(out) < 2 * TOP_N or not d1:
        return lines + ["too few replies to read"], []
    picks = d2_picks(out, mc)
    lines.append(picks_line("its %d picks against all that had not run" % len(picks), picks, d1["pool"], fr))
    lines.append(picks_line("its %d picks against the shortlist it read" % len(picks), picks, list(out), fr))
    nm = {i: r for i, r in outputs(store, "name", D2_READER).items() if i in out}
    if len(nm) >= 2 * TOP_N:
        lines.append(picks_line("beside it, the same reader from the NAME ALONE on the shortlist (same rule; %d answered)" % len(nm),
                                d2_picks(nm, mc), list(nm), fr))
    ids = list(out)
    c = corr_line([float(out[i]["tight"] or 3) for i in ids], [fr["eu"][MAIN][i] for i in ids])
    if c:
        lines.append("  its tightness against the %s excess inside the shortlist: %s (90%% %s to %s), n %d" % (
            MAIN, f2(c["r"]), f2(c["lo"]), f2(c["hi"]), c["n"]))
    return lines, picks


def analyst_lines(rows, fr, store):
    rel = "chain/%s/analyst/%s/out" % (T1, D2_READER)
    recs = [store.read(rel + "/" + n) for n in store.listdir(rel) if n.endswith(".bin")]
    recs = [r for r in recs if r.get("valid")]
    lines = ["", "ARM A (reader %s gets the step table and the companies that had not run, and names five tight steps"
             " and twenty companies): valid runs %d of %d" % (D2_READER, len(recs), ANALYST_RUNS)]
    if not recs:
        return lines, []
    _text, tick, _names = analyst_tables(rows, store)
    pool = sorted(set(tick.values()))
    allp = []
    for k, r in enumerate(recs, 1):
        lines.append(picks_line("run %d" % k, r["reply"]["ciks"], pool, fr))
        allp.append(r["reply"]["ciks"])
    both = sorted({c for pk in allp for c in pk if sum(c in q for q in allp) >= 2})
    if len(recs) >= 2 and len(both) >= 5:
        lines.append(picks_line("companies named in two runs or more (%d)" % len(both), both, pool, fr))
    st = {}
    for r in recs:
        for x in r["reply"]["steps"]:
            st[x] = st.get(x, 0) + 1
    lines.append("  steps named tightest (runs): " + "; ".join("%s (%d)" % kv for kv in sorted(st.items(), key=lambda kv: (-kv[1], kv[0]))))
    return lines, both


def accel(sf, cik, today):
    """Change in sales growth after the stand: growth of the four quarters after the newest quarter known at T1 (as
    on file today) minus growth of the four quarters before. -> (change, growth before) or None."""
    from datetime import date
    from desks.secfacts import quarters

    def joined(q):
        ds = [date.fromisoformat(x[0]) for x in q]
        return all(80 <= (b - a).days <= 100 for a, b in zip(ds, ds[1:]))

    sub, cd = sf.company_data(cik, T1)
    if cd is None or cd.latest_fy() is None:
        return None
    q0 = quarters(sub, cd)[-8:]
    if len(q0) < 8 or not joined(q0):
        return None
    g0 = sum(x[1] for x in q0[4:]) / sum(x[1] for x in q0[:4]) - 1
    sub2, cd2 = sf.company_data(cik, today)
    if cd2 is None or cd2.latest_fy() is None:
        return None
    q1 = quarters(sub2, cd2)
    k = next((j for j, x in enumerate(q1) if x[0] == q0[-1][0]), None)
    if k is None or k < 3 or len(q1) < k + 5 or not joined(q1[k - 3:k + 5]):
        return None
    return sum(x[1] for x in q1[k + 1:k + 5]) / sum(x[1] for x in q1[k - 3:k + 1]) - 1 - g0, g0


def business_lines(rows, store):
    """What came of the business itself (no share price): did sales speed up, set against the readers' answers."""
    sf, today = sec(), utc_now().date().isoformat()
    acc, why = {}, 0
    for r in rows:
        try:
            a = accel(sf, r["cik"], today)
        except Exception:  # noqa: BLE001
            a = None
            why += 1
        getattr(sf, "_mem", {}).clear()
        if a is not None:
            acc[r["cik"]] = a
    lines = ["", "THE BUSINESS ITSELF: sales growth of the four quarters after the stand minus the four before",
             "companies with both: %d of %d (read errors %d); sales sped up at %d" % (
                 len(acc), len(rows), why, sum(1 for a in acc.values() if a[0] > 0))]
    if len(acc) < 60:
        return lines
    series = [("growth before the stand (a plain rule: fast growth slows)", {i: -a[1] for i, a in acc.items()})]
    d1 = outputs(store, "doc", D1_READER)
    if d1:
        series += [("arm D1 p_grow (reports read)", {i: r["p_grow"] for i, r in d1.items()}),
                   ("arm D1 tightness (standing scores)", {i: float(r["tight"]) for i, r in d1.items() if r["tight"] is not None})]
    for k in READERS:
        o = outputs(store, "name", k)
        if o:
            series.append(("%s from the name alone, p_grow" % k, {i: r["p_grow"] for i, r in o.items()}))
    for label, sc in series:
        ids = [i for i in acc if i in sc]
        c = corr_line([sc[i] for i in ids], [acc[i][0] for i in ids]) if len(ids) >= 40 else None
        if c:
            br = ""
            if "p_grow" in label:
                br = "; Brier %.3f (always 0.5: 0.250)" % (sum((sc[i] - (1 if acc[i][0] > 0 else 0)) ** 2 for i in ids) / len(ids))
            lines.append("  %s against the change in sales growth: %s (90%% %s to %s), n %d%s" % (
                label, f2(c["r"]), f2(c["lo"]), f2(c["hi"]), c["n"], br))
    return lines


def sealed_for_lead(obj, pub_path=None):
    """A report only the lead can open: AES-256-GCM under a fresh key, the key wrapped with tm_pub.pem."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    with open(pub_path or os.environ.get("TM_PUB") or os.path.join(HERE, "tm_pub.pem"), "rb") as f:
        pub = serialization.load_pem_public_key(f.read())
    key, nonce = AESGCM.generate_key(bit_length=256), os.urandom(12)
    body = AESGCM(key).encrypt(nonce, json.dumps(obj, ensure_ascii=False).encode("utf-8"), None)
    wrapped = pub.encrypt(key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    return json.dumps({"v": 1, "key": base64.b64encode(wrapped).decode(), "nonce": base64.b64encode(nonce).decode(),
                       "body": base64.b64encode(body).decode()})


def score_cmd(part, out_dir):
    store = open_store()
    rows = universe()
    fr, why = frame(rows)
    if fr is None:
        return ["%s: nothing is scored: %s" % (VERSION, why)], 1
    lines = ["%s: scoring part '%s', stand %s, companies %d" % (VERSION, part, T1, len(rows)),
             "windows: " + "; ".join("%s to %s (%d periods, %d companies with a filled period)" % (
                 n, e, fr["info"][n]["periods"], fr["info"][n]["filled"]) for n, e in WINDOWS),
             "the average company's return: " + ", ".join("%s %s" % (n, pc(sum(fr["ret"][n].values()) / len(rows))) for n, _e in WINDOWS)
             + "; the middle company's: " + ", ".join("%s %s" % (n, pc(sorted(fr["ret"][n].values())[len(rows) // 2])) for n, _e in WINDOWS),
             "the return before the stand runs from %s (%d companies with a filled period)" % (fr["trail_from"], fr["trail_filled"])]
    c = corr_line([fr["trail"][r["cik"]] for r in rows], [fr["eu"][MAIN][r["cik"]] for r in rows])
    if c:
        lines.append("what had run against what came next (return before the stand against the %s excess): %s (90%% %s to %s)" % (
            MAIN, f2(c["r"]), f2(c["lo"]), f2(c["hi"])))
    more, verdict = memory_lines(rows, fr, store)
    lines += more
    d1, d2p, ap = None, [], []
    if part in ("d1", "full"):
        more, d1 = d1_lines(rows, fr, store, verdict)
        lines += more
    if part == "full":
        more, d2p = d2_lines(rows, fr, store, d1)
        lines += more
        more, ap = analyst_lines(rows, fr, store)
        lines += more
    if part in ("d1", "full"):
        lines += business_lines(rows, store)
    if out_dir:
        names = {"version": VERSION, "t": T1, "part": part, "made": utc_now().isoformat(), "rows": []}
        outs = {k: outputs(store, "name", k) for k in READERS}
        docs = {k: outputs(store, "doc", k) for k in (D1_READER, D2_READER)} if part != "memory" else {}
        nr = set(fr["not_run"])
        for r in rows:
            i = r["cik"]
            names["rows"].append({"cik": i, "tk": r["tk"], "nm": r["nm"], "grp": r["grp"], "side": r["side"], "desk": r["desk"],
                                  "mc": r["mc"], "trail": fr["trail"][i], "not_run": i in nr,
                                  "ret": {n: fr["ret"][n][i] for n, _e in WINDOWS},
                                  "name": {k: v[i] for k, v in outs.items() if i in v},
                                  "doc": {k: v[i] for k, v in docs.items() if i in v},
                                  "score": (d1 or {}).get("score", {}).get(i), "d1_pick": i in set((d1 or {}).get("picks", [])),
                                  "d2_pick": i in set(d2p), "a_pick": i in set(ap)})
        with open(os.path.join(out_dir, "names_report.bin"), "w", encoding="utf-8") as f:
            f.write(sealed_for_lead(names))
        lines.append("a report with company names was written for the lead only (sealed with the test's public key)")
    return lines, 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("count", "models", "calls", "score", "chain", "bio-count", "bio-test"))
    ap.add_argument("--plan", default="")
    ap.add_argument("--arm", choices=tuple(ARMS))
    ap.add_argument("--reader", choices=tuple(READERS))
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--part", choices=("memory", "d1", "full"), default="memory")
    ap.add_argument("--budget", type=float, default=200)
    ap.add_argument("--out", default="tm_out")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    if a.step.startswith("bio-"):                # the biotech part (TIME_MACHINE_BIOTECH_ADDENDUM_v1.md)
        try:
            import tmbio
            return tmbio.main([a.step[4:], "--out", a.out, "--budget", str(a.budget)])
        except Exception as e:  # noqa: BLE001  (no traceback text may reach a log; the type only)
            msg = "ERROR: %s" % type(e).__name__
            with open(os.path.join(a.out, "status.md"), "w", encoding="utf-8") as f:
                f.write(msg + "\n")
            print(msg)
            return 1
    rc = 0
    try:
        if a.step == "count":
            lines = count_cmd()
        elif a.step == "models":
            lines = models_cmd()
        elif a.step == "calls":
            if not a.arm or not a.reader:
                raise SystemExit("calls needs --arm and --reader")
            if (a.arm == "analyst" and a.reader != D2_READER) or (a.arm == "doc" and a.reader not in (D1_READER, D2_READER)):
                raise SystemExit("this arm is read by %s" % (D2_READER if a.arm == "analyst" else "%s or %s" % (D1_READER, D2_READER)))
            lines, rc = calls_cmd(a.arm, a.reader, a.budget, sample=a.sample, short=a.short)
        elif a.step == "chain":
            lines, rc = chain_cmd(a.plan, a.budget, a.out)
        else:
            lines, rc = score_cmd(a.part, a.out)
    except Stop as e:
        lines, rc = ["STOPPED: %s" % e], 1
    lines = ["texts: " + ", ".join("%s %s" % (n, sha(text_of(n))[:12]) for n in sorted(set(ARMS.values()) | {SYSTEM}))] + lines
    with open(os.path.join(a.out, "status.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return rc


if __name__ == "__main__":
    sys.exit(main())
