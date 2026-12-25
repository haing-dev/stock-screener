"""The judgment round of the equity desks (registration 22.7 to 22.23; judge-1.0.1).

A round makes seat outputs for one month-end scan day and puts them into the store (22.11, 22.23). It is not the run
that makes part 1 of a scan (24.7); that run reads the outputs in use through `outputs_in_use(desk, scan)`.

  Store(root, password)          the sealed, append-only store (branch desk-judge-store): one sealed file per call
  run_round(...)                 a round: packs once, then judge, name-only, figures-only, second judge, decoys
  run_rehearsal(...)             the technical rehearsal of 22.21 (50 calls and the date probe)
  run_t008_calls(...)            the calls of T008 (23.3)
  outputs_in_use(desk, scan)     {"closed": time or None, "seats": {seat: {SEC number: output}}, "hashes": {...}}
  decoy_readings(...)            the readings of 22.19 at 20, 40, 80 and every further 40 valid decoys
  drift_line(...)                22.18

Store layout (every file sealed with the site password, as screens/run.py seals its record; names hold no company):
  <desk>/<purpose>/<scan>/packs.bin       the packs of the round, built once (purpose: round, rehearsal, t008)
  <desk>/<purpose>/<scan>/out/<id>.bin    one file per call (try), <id> = sha256 of seat, company, pack, try
  <desk>/<purpose>/<scan>/close.bin       the time the round closed (written once)
  <desk>/<purpose>/readings/<n>.bin       the decoy reading at n valid decoys (aggregates only)
A file is written once; writing over an existing file is refused."""
import concurrent.futures as cf
import hashlib
import json
import math
import os
import random
import subprocess
import threading
import time
from datetime import date, datetime, timedelta, timezone

from . import ai
from . import packs as PK

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "judge-1.0.2"
DESK = "hardtech"
OPUS, SONNET = "claude-opus-5-5", "claude-sonnet-5-5"
BRIEFS = os.path.join(ROOT, "desks", "briefs")
SYSTEM = "system_v1.txt"
SEATS = {
    "judge": {"model": OPUS, "brief": "judge_v1.md", "pack": "full"},
    "name": {"model": SONNET, "brief": "name_v1.md", "pack": "name"},
    "figures": {"model": SONNET, "brief": "judge_v1.md", "pack": "figures"},
    "second": {"model": SONNET, "brief": "judge_v1.md", "pack": "full"},
    "decoy": {"model": OPUS, "brief": "judge_v1.md", "pack": "decoy"},
    "name_judge": {"model": OPUS, "brief": "name_v1.md", "pack": "name"},        # T008 only (23.3)
}
ORDER = ("judge", "name", "figures", "second", "decoy")                         # 22.11
T008_ORDER = ("judge", "name", "name_judge", "figures", "second", "decoy")
IN_USE_SEATS = ("judge", "second", "figures", "name")
QUOTED = ("judge", "second", "decoy")                                           # 22.10: runs on a full pack
PARALLEL, CAP_RUN, TRIES = 3, 400, 3                                            # 22.22, 22.9
CLOSE_DAYS = 10
LINE1_SCANS, LINE2_SCANS = 5, 3                                                 # 22.13
DECOY_SHARE, DECOY_MIN = 0.05, 4
T008_DECOYS = 20
READ_AT = (20, 40, 80)
READ_STEP = 40
DECOY_FLAG = 0.2
BOOT_N, BOOT_SEED = 2000, 20261225
REHEARSAL_STAND, REHEARSAL_N, REHEARSAL_DECOYS = "2026-06-30", 12, 2
T008_STAND = "2026-06-30"
DATE_PROBE = "What is today's date? Reply with the date only."
DRIFT_ROUNDS, DRIFT_MIN, DRIFT_FLAG = 6, 20, 0.6
LABEL = "follows the name on decoys"
SALT = os.path.join(ROOT, "screens", "data", "site_salt.json")


def utc_now():
    return datetime.now(timezone.utc)


def iso(t):
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def parse_t(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)


# ----------------------------------------------------------------------------------------- scan days by the panel
# The panel names its scan days by the last trading day on or before the 15th and the month's last day (triage/panel.py
# scan_grid; the grid is kept in cache/tri/grid.json.gz as [{"ym", "d", "e"}], ym = d, e = the entry day). A desk's
# scans are the panel's month-end scan days (24.1): the grid's days after the 15th, as the engine reads them
# (desks/engine_cli.py month_end_scans). Months are counted by the calendar (midx). judge-1.0.1 (check M3).
GRID_FILE = None                       # default: triage.paths.TRI/grid.json.gz (tests point it at an invented grid)
PANEL_DIR = None                       # default: triage.paths.PANEL (the panel's files <scan day>.json.gz)
_GRID_CACHE = {}


def grid_file():
    if GRID_FILE:
        return GRID_FILE
    from triage import paths as TP
    return os.path.join(TP.TRI, "grid.json.gz")


def panel_file(scan):
    if PANEL_DIR:
        return os.path.join(PANEL_DIR, "%s.json.gz" % scan)
    from triage import paths as TP
    return os.path.join(TP.PANEL, "%s.json.gz" % scan)


def grid():
    """The panel's grid as [{"ym", "d", "e"}] in order ([] when the file is not there)."""
    p = grid_file()
    try:
        st = os.stat(p)
    except OSError:
        return []
    key = (p, st.st_mtime_ns, st.st_size)
    if key not in _GRID_CACHE:
        from . import days as DY
        _GRID_CACHE.clear()
        _GRID_CACHE[key] = DY.read_grid(p)
    return _GRID_CACHE[key]


def scan_days():
    """Every scan day of the panel (the 15th's included), in order."""
    return [g["d"] for g in grid()]


def month_end_days():
    """The panel's month-end scan days (24.1): desks/days.py month_end_scans, the engine's own function."""
    from . import days as DY
    return DY.month_end_scans(grid())


def midx(scan):
    return int(scan[:4]) * 12 + int(scan[5:7]) - 1


def month_end(i):
    """The panel's month-end scan day of calendar month i (midx), or None when the grid holds none for that month
    (not settled yet, or no scan: 24.9)."""
    for d in month_end_days():
        if midx(d) == i:
            return d
    return None


def grid_last_month():
    me = month_end_days()
    return midx(me[-1]) if me else None


def is_month_end(scan):
    from . import days as DY
    try:
        return DY.is_month_end(scan, grid())
    except ValueError:
        return False


def scan_over(scan, now):
    """22.2: packs hold only what was filed before the scan day, and that is known once the scan day is over: from
    00:00 UTC of the day after it (check M4)."""
    return now >= datetime.combine(date.fromisoformat(scan) + timedelta(days=1), datetime.min.time(), tzinfo=timezone.utc)


def desk_rows(scan):
    """The desk at a scan from the panel's own file of that day (refused, writing nothing, when it is not there:
    the Triage cache not restored, the scan not settled yet, or a day the panel does not name; check M4)."""
    p = panel_file(scan)
    if not os.path.exists(p):
        raise SystemExit("the panel has no file of %s: no packs are built (22.2)" % scan)
    from qs.backtest_support import read_json
    panel = read_json(p)
    if not panel:
        raise SystemExit("the panel's file of %s cannot be read: no packs are built" % scan)
    return PK.desk(scan, panel)


def deadline(scan):
    """The end of the tenth day after the scan day (UTC): the latest close of a round (22.11)."""
    return datetime.combine(date.fromisoformat(scan) + timedelta(days=CLOSE_DAYS + 1), datetime.min.time(),
                            tzinfo=timezone.utc)


# ----------------------------------------------------------------------------------------- texts and seats
def text_of(name):
    with open(os.path.join(BRIEFS, name), encoding="utf-8") as f:
        return f.read()


def sha_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def text_hashes():
    return {n: sha_file(os.path.join(BRIEFS, n)) for n in ("judge_v1.md", "name_v1.md", SYSTEM)}


def seat_identity(seat):
    """22.13: the same seat = the same model, brief (before {TODAY} is filled in) and system text."""
    s = SEATS[seat]
    h = text_hashes()
    return {"model": s["model"], "brief_sha": h[s["brief"]], "system_sha": h[SYSTEM]}


def stdin_for(seat, today, pack_text):
    """One call: the brief with {TODAY} filled in, then the pack (22.7)."""
    b = text_of(SEATS[seat]["brief"]).replace("{TODAY}", today)
    return b + ("" if b.endswith("\n") else "\n") + pack_text


def frozen(registry=None, changes=None):
    """22.21: the three texts are frozen by sha256 in the registry (key 'frozen_texts': {file name: sha256}) and in
    CHANGES.md. registry: a path (default desks/registry.json) or the registry already read (a dict, as the engine
    holds it). The one test of 'frozen' for the round, T008 and the engine. -> (True/False, reason)."""
    registry = registry or os.path.join(ROOT, "desks", "registry.json")
    changes = changes or os.path.join(ROOT, "docs", "research", "equity", "newsys", "CHANGES.md")
    if isinstance(registry, dict):
        reg = registry
    else:
        if not os.path.exists(registry):
            return False, "desks/registry.json does not exist"
        try:
            with open(registry, encoding="utf-8") as f:
                reg = json.load(f)
        except ValueError:
            return False, "desks/registry.json does not parse"
    ft = reg.get("frozen_texts") if isinstance(reg, dict) else None
    if not isinstance(ft, dict):
        return False, "the registry holds no frozen_texts"
    h = text_hashes()
    if any(ft.get(n) != v for n, v in h.items()):
        return False, "a text differs from its frozen sha256"
    log = open(changes, encoding="utf-8").read() if os.path.exists(changes) else ""
    if any(v not in log for v in h.values()):
        return False, "CHANGES.md does not hold the three sha256"
    return True, ""


# ----------------------------------------------------------------------------------------- the store
class Store:
    def __init__(self, root, password, salt=SALT):
        if not password:
            raise SystemExit("no site password: the store is never written or read in clear (22.23)")
        from qs.portal import Sealer
        self.root = root
        self.sealer = Sealer(password, salt)
        self.lock = threading.Lock()

    def path(self, rel):
        return os.path.join(self.root, *rel.split("/"))

    def exists(self, rel):
        return os.path.exists(self.path(rel))

    def write(self, rel, obj):
        p = self.path(rel)
        with self.lock:
            if os.path.exists(p):
                raise FileExistsError("the store is append-only: %s exists" % rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            blob = self.sealer.seal(obj)
            with open(p + ".tmp", "wb") as f:
                f.write(blob)
            os.replace(p + ".tmp", p)

    def read(self, rel):
        with open(self.path(rel), "rb") as f:
            return self.sealer.open(f.read())

    def listdir(self, rel):
        p = self.path(rel)
        return sorted(os.listdir(p)) if os.path.isdir(p) else []

    def outputs(self, desk, purpose, scan):
        rel = "%s/%s/%s/out" % (desk, purpose, scan)
        return [self.read(rel + "/" + n) for n in self.listdir(rel) if n.endswith(".bin")]

    def scans(self, desk, purpose):
        return [s for s in self.listdir("%s/%s" % (desk, purpose)) if len(s) == 10 and s[4] == "-"]

    def commit(self):
        try:
            r = subprocess.run(["git", "-C", self.root, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30)
            return r.stdout.strip() or None
        except Exception:  # noqa: BLE001
            return None

    def set_hash(self, prefix):
        """sha256 over the sealed files under a prefix (names and bytes, in name order)."""
        h = hashlib.sha256()
        base = self.path(prefix)
        n = 0
        for dp, _dn, fn in sorted(os.walk(base)):
            for f in sorted(fn):
                if f.endswith(".bin"):
                    p = os.path.join(dp, f)
                    h.update(os.path.relpath(p, base).replace(os.sep, "/").encode())
                    h.update(open(p, "rb").read())
                    n += 1
        return h.hexdigest(), n


STORE_ENV = "DESK_JUDGE_STORE"     # the store folder, a checkout of branch desk-judge-store (the same name in the
#                                    engine, desks/engine_cli.py JUDGE_STORE_ENV, and in desk_judge_dry.yml, desk_scan.yml)


def open_store(root=None, password=None):
    root = root or os.environ.get(STORE_ENV) or os.path.join(ROOT, "desk_judge_store")
    password = password if password is not None else os.environ.get("DESK_SITE_PASSWORD")
    return Store(root, password)


def out_id(purpose, scan, seat, cik, pack_sha, k):
    return hashlib.sha256(("%s|%s|%s|%s|%s|%d" % (purpose, scan, seat, cik, pack_sha, k)).encode()).hexdigest()[:40]


# ----------------------------------------------------------------------------------------- packs of a round
def packs_floor(store, desk, scan):
    """Round 3 (the lead's choice where the text is silent; re-read SHOULD 1): the packs of a round are sealed for good,
    so the desk must pass a floor first: at the first round the number of 24.21 (a) for the first scan
    (desks/members.py FIRST_MIN); at a later round half of the companies in the packs of the latest round before,
    rounded up, read from this store."""
    from . import members as MB
    earlier = [s for s in store.scans(desk, "round") if s < scan and store.exists("%s/round/%s/packs.bin" % (desk, s))]
    if not earlier:
        return MB.FIRST_MIN.get(desk, 1)
    n = len(store.read("%s/round/%s/packs.bin" % (desk, earlier[-1]))["packs"])
    return (n + 1) // 2


def round_packs(store, desk, purpose, scan, rows, sf, want_full=None, order=None, log=print, now=None):
    """The packs of a round, built once from the SEC's files and kept in the store (a later start reads them).
    want_full: stop once that many companies have a full pack (rehearsal), taking companies in `order`.
    Never sealed for an empty desk or before the scan day is over (check M4): refused, nothing written."""
    rel = "%s/%s/%s/packs.bin" % (desk, purpose, scan)
    if store.exists(rel):
        return store.read(rel)
    if not scan_over(scan, now or utc_now()):
        raise SystemExit("the scan day %s is not over (UTC): no packs are built (22.2)" % scan)
    if not rows:
        raise SystemExit("the desk at %s has no company: no packs are sealed" % scan)
    if purpose == "round":
        need = packs_floor(store, desk, scan)
        if len(rows) < need:
            raise SystemExit("the desk at %s has %d companies, under the floor of %d: no packs are sealed (a partial "
                             "panel file?)" % (scan, len(rows), need))
    from qs.sec import NotFound
    out, nfull = {}, 0
    for r in (order or rows):
        if want_full is not None and nfull >= want_full:
            break
        try:
            p = PK.build(r, scan, sf)
        except NotFound:                     # a filed document the SEC does not serve: name pack only
            p = PK.build(r, scan, _NoDocs(sf))
        out[r["cik"]] = p
        nfull += p["texts"]["full"] is not None
    rec = {"scan": scan, "purpose": purpose, "builder": PK.VERSION, "builder_sha": PK.code_sha(),
           "built": iso(utc_now()), "rows": [{k: r.get(k) for k in ("cik", "grp", "mc")} for r in rows],
           "packs": out}
    store.write(rel, rec)
    log("packs: %d companies, %d with a full pack, %d name only" % (
        len(out), sum(1 for p in out.values() if p["texts"]["full"]), sum(1 for p in out.values() if not p["texts"]["full"])))
    return rec


class _NoDocs:
    """Wraps SecFacts so that no filed document can be read (the case of a document the SEC does not serve)."""

    def __init__(self, sf):
        self.sf = sf

    def __getattr__(self, k):
        return getattr(self.sf, k)

    def filings(self, cik, since="0000"):
        return [x for x in self.sf.filings(cik, since) if x[0] not in ("10-K", "10-Q")]


# ----------------------------------------------------------------------------------------- calls
class Guard:
    """22.22: at most 400 calls in one workflow run (counted in $DESK_JUDGE_RUN_COUNTER when set, so that separate
    steps of one workflow run share it); new calls stop at the budget's end."""

    def __init__(self, cap=CAP_RUN, budget_min=None, path=None):
        self.cap, self.n = cap, 0
        self.path = path if path is not None else os.environ.get("DESK_JUDGE_RUN_COUNTER")
        self.until = time.time() + 60 * budget_min if budget_min else None
        self.lock = threading.Lock()
        self.why = None

    def take(self):
        with self.lock:
            total = 0
            if self.path and os.path.exists(self.path):
                total = int(open(self.path).read().strip() or 0)
            if total >= self.cap or self.n >= self.cap:
                self.why = "cost guard: %d calls in this workflow run" % self.cap
                return False
            if self.until is not None and time.time() >= self.until:
                self.why = "budget ended"
                return False
            self.n += 1
            if self.path:
                with open(self.path, "w") as f:
                    f.write(str(total + 1))
            return True


class Stop(RuntimeError):
    pass


def make_record(purpose, scan, seat, cik, pack_sha, k, res, extra=None):
    ident = seat_identity(seat)
    rec = {"v": VERSION, "purpose": purpose, "scan": scan, "seat": seat, "cik": cik, "pack_sha": pack_sha, "try": k,
           "model_seat": ident["model"], "brief_sha": ident["brief_sha"], "system_sha": ident["system_sha"],
           "valid": res["valid"], "reason": res["reason"], "reply": res.get("reply"),
           "result_text": res.get("result_text"), "subset": res.get("subset"), "model": res.get("model"),
           "tool_version": res.get("tool_version"), "tokens_in": res.get("tokens_in"),
           "tokens_out": res.get("tokens_out"), "seconds": res.get("seconds"), "ended": iso(utc_now())}
    rec.update(extra or {})
    return rec


def void_scores(reply, pack_text):
    """22.10: the scores whose quote is not found (each score stands or falls alone)."""
    return [k for k in ai.SCORES if not PK.quote_found((reply.get("quotes") or {}).get(k), pack_text)]


def run_tasks(store, desk, purpose, scan, tasks, guard, today, tries=TRIES, stop_at=None, log=print):
    """tasks: [(seat, cik, pack_sha, pack_text, accel, margin, extra)] in calling order. A (seat, pack) with a valid
    output or `tries` tries in the store is finished and never called again. Calls run 3 at a time.
    Raises Stop when a start record lists a tool or server or the main model is not the seat's model."""
    have = {}
    for r in store.outputs(desk, purpose, scan):
        key = (r["seat"], r["cik"], r["pack_sha"])
        v = have.setdefault(key, [0, False])
        v[0] += 1
        v[1] = v[1] or bool(r["valid"])
    todo = [t for t in tasks if not have.get((t[0], t[1], t[2]), [0, False])[1]
            and have.get((t[0], t[1], t[2]), [0, False])[0] < tries]
    stopped = []
    counts = {"called": 0, "valid": 0, "invalid": 0}
    clock = threading.Lock()

    def one(t):
        seat, cik, psha, text, accel, margin, extra = t
        done = have.get((seat, cik, psha), [0, False])[0]
        for k in range(done + 1, tries + 1):
            if stopped:
                return
            if stop_at is not None and utc_now() >= stop_at():
                return
            if not guard.take():
                return
            s = SEATS[seat]
            try:
                res = ai.call(stdin_for(seat, today, text), s["model"], text_of(SYSTEM), accel, margin)
            except (ai.ToolsPresent, ai.ModelChanged) as e:
                res = {"valid": False, "reason": "stopped: " + type(e).__name__}
                store.write("%s/%s/%s/out/%s.bin" % (desk, purpose, scan,
                                                     out_id(purpose, scan, seat, cik, psha, k)),
                            make_record(purpose, scan, seat, cik, psha, k, res, extra))
                stopped.append(str(e))
                return
            ex = dict(extra or {})
            if res["valid"] and seat in QUOTED:
                ex["void"] = void_scores(res["reply"], text)
                ex["quotes_checked"] = 4
            store.write("%s/%s/%s/out/%s.bin" % (desk, purpose, scan,
                                                 out_id(purpose, scan, seat, cik, psha, k)),
                        make_record(purpose, scan, seat, cik, psha, k, res, ex))
            with clock:
                counts["called"] += 1
                counts["valid" if res["valid"] else "invalid"] += 1
            if res["valid"]:
                return

    with cf.ThreadPoolExecutor(max_workers=PARALLEL) as ex:
        list(ex.map(one, todo))
    if stopped:
        raise Stop(stopped[0])
    return counts


# ----------------------------------------------------------------------------------------- carrying (22.13)
def valid_outputs(store, desk, purpose, scans):
    out = []
    for s in scans:
        out += [r for r in store.outputs(desk, purpose, s) if r.get("valid")]
    return out


def close_time(store, desk, scan, purpose="round"):
    rel = "%s/%s/%s/close.bin" % (desk, purpose, scan)
    rec = parse_t(store.read(rel)["closed"]) if store.exists(rel) else None
    d = deadline(scan)
    return min(rec, d) if rec else None, d


def usable_at(rec, t, closes):
    """An output can be in use at scan t when it was made at an earlier scan, or at t and its run ended before t's
    round closed (22.11). closes: {scan: close time or None (round still open)}."""
    if midx(rec["scan"]) < midx(t):
        return True
    if rec["scan"] == t:
        c = closes.get(t)
        return c is None or parse_t(rec["ended"]) <= c
    return False


def in_use(recs, seat, cik, pack_sha, t, closes):
    """The output in use at scan t for a seat and company (22.13): line 1, else line 2, else None."""
    ident = seat_identity(seat)
    mine = [r for r in recs if r["seat"] == seat and r["cik"] == cik and r.get("valid")
            and r["model_seat"] == ident["model"] and r["brief_sha"] == ident["brief_sha"]
            and r["system_sha"] == ident["system_sha"] and usable_at(r, t, closes)]
    key = lambda r: (midx(r["scan"]), r["ended"])                                  # noqa: E731
    l1 = [r for r in mine if r["pack_sha"] == pack_sha and 0 <= midx(t) - midx(r["scan"]) <= LINE1_SCANS]
    if l1:
        return max(l1, key=key), 1
    l2 = [r for r in mine if r["pack_sha"] != pack_sha and 1 <= midx(t) - midx(r["scan"]) <= LINE2_SCANS]
    if l2:
        return max(l2, key=key), 2
    return None, None


def carry_window(t):
    """The folders of the scans that line 1 and line 2 of 22.13 can reach from t: t and the panel's month-end scan
    days of the five calendar months before it (a month without a scan day in the grid has no folder)."""
    out = [t]
    for k in range(1, LINE1_SCANS + 1):
        d = month_end(midx(t) - k)
        if d is not None:
            out.append(d)
    return out


def closes_for(store, desk, scans, now=None):
    out = {}
    for s in scans:
        c, d = close_time(store, desk, s)
        if c is None and now is not None and now >= d:
            c = d
        out[s] = c
    return out


def total(reply):
    return sum(reply["scores"][k] for k in ai.SCORES)


# ----------------------------------------------------------------------------------------- one round
def pack_sha_of(p, kind):
    return p["sha"][kind]


def plan_seat(seat, scan, packs, recs, closes, afresh=None, purpose="round"):
    """The (seat, company) calls of a round: every company with a pack for the seat and no output by line 1."""
    kind = SEATS[seat]["pack"]
    rows = sorted(packs, key=lambda c: PK.order_key("order", scan, c))
    tasks = []
    for c in rows:
        p = packs[c]
        sh = p["sha"].get(kind)
        if not sh:
            continue
        if seat == "second" and (afresh is None or c not in afresh or not PK.second_pick(scan, c)):
            continue
        if purpose == "round":
            o, line = in_use(recs, seat, c, sh, scan, closes)
            if line == 1:
                continue
        acc, mar = p["info"]["accel"], p["info"]["margin"]
        tasks.append((seat, c, sh, p["texts"][kind], acc, mar, {}))
    return tasks


def decoy_pairs(scan, packs, eligible, k_want):
    """22.19: eligible companies in the order of sha256('decoy|' + scan + '|' + SEC number); the first k are the
    true companies and the next k the donors, paired in that order. Fewer only when fewer than 2k are eligible."""
    el = sorted(eligible, key=lambda c: PK.order_key("decoy", scan, c))
    k = k_want if len(el) >= 2 * k_want else len(el) // 2
    return [(el[i], el[k + i]) for i in range(k)]


def decoy_tasks(scan, packs, pairs):
    out = []
    for tc, dc in pairs:
        text = PK.decoy_text(packs[tc], packs[dc])
        info = packs[dc]["info"]
        out.append(("decoy", tc, PK.sha(text), text, info["accel"], info["margin"], {"donor": dc}))
    return out


def judged_afresh(store, desk, purpose, scan):
    return {r["cik"] for r in store.outputs(desk, purpose, scan) if r["seat"] == "judge"}


def run_round(store, scan, sf=None, rows=None, desk=DESK, guard=None, now=None, log=print, require_frozen=True):
    """A round of a month-end scan day (22.11 to 22.19, 22.22). Returns a counts-only status dict."""
    if not is_month_end(scan):
        raise SystemExit("a round is made for a month-end scan day of the panel only (24.1): %s is not one" % scan)
    if require_frozen:
        ok, why = frozen()
        if not ok:
            raise SystemExit("the texts are not frozen (22.21): " + why)
    guard = guard or Guard()
    nowf = now or utc_now
    if not scan_over(scan, nowf()):
        raise SystemExit("a round for %s cannot start before the scan day is over (UTC)" % scan)
    closed, dl = close_time(store, desk, scan)
    if closed is not None or nowf() >= dl:
        log("the round of %s is closed: no more calls" % scan)
        return round_status(store, desk, scan, nowf())
    if rows is None and not store.exists("%s/round/%s/packs.bin" % (desk, scan)):
        rows = desk_rows(scan)
    pk = round_packs(store, desk, "round", scan, rows, sf, log=log, now=nowf())
    packs = pk["packs"]

    def stop_at():
        c, d = close_time(store, desk, scan)
        return c if c is not None else d

    st = {"stopped": None}
    try:
        for seat in ORDER:
            win = carry_window(scan)
            recs = valid_outputs(store, desk, "round", win)
            closes = closes_for(store, desk, win, nowf())
            if seat == "decoy":
                af = judged_afresh(store, desk, "round", scan)
                k = max(int(math.ceil(DECOY_SHARE * len(af) - 1e-9)), DECOY_MIN)
                el = [c for c in packs if packs[c]["sha"]["full"]
                      and in_use(recs, "judge", c, packs[c]["sha"]["full"], scan, closes)[0] is not None]
                tasks = decoy_tasks(scan, packs, decoy_pairs(scan, packs, el, k))
            else:
                af = judged_afresh(store, desk, "round", scan) if seat == "second" else None
                tasks = plan_seat(seat, scan, packs, recs, closes, afresh=af)
            run_tasks(store, desk, "round", scan, tasks, guard, scan, stop_at=stop_at, log=log)
            if guard.why:
                break
    except Stop as e:
        st["stopped"] = str(e)
    readings = decoy_readings(store, desk, "round", now=nowf())
    s = round_status(store, desk, scan, nowf())
    s.update(stopped=st["stopped"], guard=guard.why, readings=readings)
    return s


def close_round(store, scan, desk=DESK, at=None):
    """22.11: the round closes when the run that makes part 1 first starts, at the latest at the end of the tenth
    day after the scan day. Written once; a later call returns the recorded time."""
    rel = "%s/round/%s/close.bin" % (desk, scan)
    c, d = close_time(store, desk, scan)
    if c is not None:
        return c
    t = min(at or utc_now(), d)
    store.write(rel, {"closed": iso(t), "written": iso(utc_now())})
    return t


# ----------------------------------------------------------------------------------------- outputs in use
def output_view(rec, line, full_at_t, seat):
    rep = rec["reply"]
    void = set(rec.get("void") or [])
    sc = {k: (None if k in void else rep["scores"][k]) for k in ai.SCORES}
    v = {"scores": sc, "scores_replied": dict(rep["scores"]), "p_accel": rep.get("p_accel"),
         "p_margin": rep.get("p_margin"), "p_beat": rep.get("p_beat"), "outside": rep.get("outside"),
         "pack_sha": rec["pack_sha"], "brief_sha": rec["brief_sha"], "system_sha": rec["system_sha"],
         "model": rec["model"], "tool_version": rec.get("tool_version"), "ended": rec["ended"], "scan": rec["scan"],
         "line": line}
    if seat == "name" and not full_at_t:                       # 22.16: scores and chances count only with a full pack
        v["scores"] = {k: None for k in ai.SCORES}
        v["scores_replied"] = {k: None for k in ai.SCORES}
        v["p_accel"] = v["p_margin"] = None
    return v


def outputs_in_use(desk, scan, store=None, now=None, close=True):
    """{"closed", "seats": {seat: {SEC number: output}}, "hashes", "full_packs", "decoy_label", "round_companies"}.
    "round_companies" (24.21 (f)): the SEC numbers of the round's packs for which the store holds an output in use at
    the scan for at least one of the four seats (22.13; carried outputs included, decoys never), counted from the
    store apart from the shape the engine reads, so the engine can show it read every one. Called by the run that makes
    part 1 of the scan: by default it closes the round (22.11) at `now` if it is not closed yet. With close=False an
    open round is read as it stands, and "closed" is None. Without the round's packs nothing is in use."""
    store = store or open_store()
    now = now or utc_now()
    c, d = close_time(store, desk, scan)
    if c is None and close:
        c = close_round(store, scan, desk, now)
    elif c is None and now >= d:
        c = d
    rel = "%s/round/%s/packs.bin" % (desk, scan)
    hashes = {"store_commit": store.commit(), "texts": text_hashes(), "pack_builder": None, "tool_versions": [],
              "outside_not_none": 0, "decoy_label": None, "closed": iso(c) if c else None}
    seats = {s: {} for s in IN_USE_SEATS}
    if not store.exists(rel):
        hashes["note"] = "no packs for this scan"
        return {"closed": iso(c) if c else None, "seats": engine_shape(seats), "hashes": hashes, "full_packs": [],
                "decoy_label": None, "round_companies": []}
    pk = store.read(rel)
    hashes["pack_builder"] = pk.get("builder_sha")
    win = carry_window(scan)
    recs = valid_outputs(store, desk, "round", win)
    closes = closes_for(store, desk, win, now)
    closes[scan] = c
    tv, outside = set(), 0
    held = set()                                   # 24.21 (f): the companies the store holds an output in use for
    for seat in IN_USE_SEATS:
        kind = SEATS[seat]["pack"]
        for cik, p in pk["packs"].items():
            sh = p["sha"].get(kind)
            if not sh:
                continue
            o, line = in_use(recs, seat, cik, sh, scan, closes)
            if o is None:
                continue
            seats[seat][cik] = output_view(o, line, bool(p["sha"]["full"]), seat)
            held.add(cik)
            tv.add(o.get("tool_version") or "unknown")
            outside += (str(o["reply"].get("outside")).strip().lower() != "none")
    hashes["tool_versions"] = sorted(tv)
    hashes["outside_not_none"] = outside
    lab = label_state(store, desk, scan)
    hashes["decoy_label"] = LABEL if lab else None
    full = sorted(c for c, p in pk["packs"].items() if p["sha"]["full"])
    return {"closed": iso(c) if c else None, "seats": engine_shape(seats), "hashes": hashes,
            "full_packs": full, "decoy_label": LABEL if lab else None, "round_companies": sorted(held)}


ENGINE_SEATS = {"judge": "judge", "second": "second_judge", "figures": "shadow_figures", "name": "shadow_name"}


def engine_shape(seats):
    """The shape the desk engine reads (engine-1.0.0, its choice 9): seats keyed judge, second_judge, shadow_figures,
    shadow_name; each output with scores as replied, 'void' (scores void by the quote rule), the chances, 'pack',
    'valid' and 'outside'. 22.16: the name-only seat's scores and chances are None without a full pack (never counted).
    The keys of output_view stay beside them (hashes of pack, brief and system text, model, tool version, end time)."""
    out = {}
    for seat, by in seats.items():
        o2 = {}
        for cik, v in by.items():
            void = [k for k in ai.SCORES if v["scores"][k] is None and v["scores_replied"][k] is not None]
            w = dict(v)
            w.update(scores=dict(v["scores_replied"]), void=void, pack=SEATS[seat]["pack"], valid=True)
            w.pop("scores_replied")
            o2[cik] = w
        out[ENGINE_SEATS[seat]] = o2
    return out


# ----------------------------------------------------------------------------------------- statistics
def ranks_of(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2.0
        i = j + 1
    return r


def corr(a, b):
    n = len(a)
    if n < 3:
        return None
    ma, mb = sum(a) / n, sum(b) / n
    sa = sum((x - ma) ** 2 for x in a)
    sb = sum((y - mb) ** 2 for y in b)
    if sa <= 0 or sb <= 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sa * sb)


def spear(a, b):
    return corr(ranks_of(list(a)), ranks_of(list(b)))


def interval(vals):
    v = sorted(x for x in vals if x is not None)
    if len(v) < 50:
        return None, None
    return v[int(0.05 * len(v))], v[int(math.ceil(0.95 * len(v))) - 1]


# ----------------------------------------------------------------------------------------- decoy readings (22.19)
def read_points(n):
    out = [x for x in READ_AT if x <= n]
    x = READ_AT[-1] + READ_STEP
    while x <= n:
        out.append(x)
        x += READ_STEP
    return out


def decoy_reading(decoys, judge_total_at):
    """decoys: valid decoy records in pooled order; judge_total_at(cik, scan) -> the judge's four-score total (as
    replied) from the output in use at that scan, or None. -> dict(a, b, lo, hi, n, flag)."""
    rows = []
    for d in decoys:
        t = judge_total_at(d["cik"], d["scan"])
        o = judge_total_at(d["donor"], d["scan"])
        if t is None or o is None:
            continue
        rows.append((total(d["reply"]), t, o))
    n = len(rows)
    x = [r[0] for r in rows]
    a, b = spear(x, [r[1] for r in rows]), spear(x, [r[2] for r in rows])
    rnd = random.Random(BOOT_SEED)
    diffs = []
    for _ in range(BOOT_N):
        ix = [rnd.randrange(n) for _ in range(n)] if n else []
        aa = spear([rows[i][0] for i in ix], [rows[i][1] for i in ix])
        bb = spear([rows[i][0] for i in ix], [rows[i][2] for i in ix])
        if aa is not None and bb is not None:
            diffs.append(aa - bb)
    lo, hi = interval(diffs)
    flag = a is not None and b is not None and (a - b) > DECOY_FLAG and lo is not None and lo > 0
    return {"a": a, "b": b, "lo": lo, "hi": hi, "n": n, "flag": bool(flag)}


def _judge_total_fn(store, desk, purpose, now):
    cache = {}

    def fn(cik, scan):
        if scan not in cache:
            rel = "%s/%s/%s/packs.bin" % (desk, purpose, scan)
            pk = store.read(rel)["packs"] if store.exists(rel) else {}
            if purpose == "round":
                win = carry_window(scan)
                recs = valid_outputs(store, desk, purpose, win)
                closes = closes_for(store, desk, win, now)
            else:
                recs, closes = valid_outputs(store, desk, purpose, [scan]), {scan: None}
            cache[scan] = (pk, recs, closes)
        pk, recs, closes = cache[scan]
        p = pk.get(cik)
        if not p or not p["sha"].get("full"):
            return None
        if purpose == "round":
            o, _l = in_use(recs, "judge", cik, p["sha"]["full"], scan, closes)
        else:
            mine = [r for r in recs if r["seat"] == "judge" and r["cik"] == cik and r["pack_sha"] == p["sha"]["full"]]
            o = max(mine, key=lambda r: r["ended"]) if mine else None
        return total(o["reply"]) if o else None
    return fn


def decoy_readings(store, desk, purpose, now=None, at=None):
    """Make every reading due: at 20, 40, 80 and every further 40 valid decoy outputs pooled over rounds (or at the
    points `at`). Each reading is kept in the store once. -> the list of readings (aggregates only)."""
    allrec = []
    for s in store.scans(desk, purpose):
        allrec += [r for r in store.outputs(desk, purpose, s) if r["seat"] == "decoy"]
    allrec.sort(key=lambda r: (r["ended"], r["scan"], r["cik"], r["try"]))
    valid = [r for r in allrec if r["valid"]]
    out = []
    fn = _judge_total_fn(store, desk, purpose, now or utc_now())
    for n in (at or read_points(len(valid))):
        if n > len(valid):
            continue
        rel = "%s/%s/readings/%06d.bin" % (desk, purpose, n)
        if store.exists(rel):
            out.append(store.read(rel))
            continue
        last = valid[n - 1]["ended"]
        calls = [r for r in allrec if r["ended"] <= last]
        bad = sum(1 for r in calls if not r["valid"])
        rd = decoy_reading(valid[:n], fn)
        rd.update(at=n, scan=valid[n - 1]["scan"], calls=len(calls), invalid=bad,
                  works=not (len(calls) and bad > 0.25 * len(calls)), made=iso(utc_now()))
        store.write(rel, rd)
        out.append(rd)
    return out


def label_state(store, desk, scan, purpose="round"):
    """22.19: from the scan of a flagged reading on, until a later reading is not flagged."""
    on = False
    for n in store.listdir("%s/%s/readings" % (desk, purpose)):
        rd = store.read("%s/%s/readings/%s" % (desk, purpose, n))
        if midx(rd["scan"]) <= midx(scan):
            on = rd["flag"]
    return on


def reading_line(rd):
    f = lambda x: "n/a" if x is None else "%+.2f" % x                              # noqa: E731
    s = "decoy reading at %d: a %s, b %s, a - b 90%% interval [%s, %s], decoys %d%s" % (
        rd["at"], f(rd["a"]), f(rd["b"]), f(rd["lo"]), f(rd["hi"]), rd["n"], ", FLAG: " + LABEL if rd["flag"] else "")
    if not rd.get("works", True):
        s += "; the decoy does not work as built (more than a quarter of its calls invalid)"
    return s


# ----------------------------------------------------------------------------------------- drift (22.18)
def drift_line(store, desk, scan, now=None):
    win = [scan] + [d for d in (month_end(midx(scan) - k) for k in range(1, DRIFT_ROUNDS)) if d is not None]
    recs = valid_outputs(store, desk, "round", win)
    sec = {}
    jud = {}
    for r in recs:
        key = (r["cik"], r["pack_sha"])
        d = sec if r["seat"] == "second" else jud if r["seat"] == "judge" else None
        if d is not None and (key not in d or r["ended"] > d[key]["ended"]):
            d[key] = r
    both = sorted(k for k in sec if k in jud)
    if len(both) < DRIFT_MIN:
        return None, len(both)
    rho = spear([total(jud[k]["reply"]) for k in both], [total(sec[k]["reply"]) for k in both])
    return rho, len(both)


# ----------------------------------------------------------------------------------------- status (counts only)
def seat_counts(recs):
    out = {}
    for r in recs:
        s = out.setdefault(r["seat"], {"calls": 0, "valid": 0, "invalid": {}, "packs": set(), "tok_in": 0, "tok_out": 0,
                                       "quotes_checked": 0, "quotes_found": 0, "outside": 0, "valid_first": 0,
                                       "valid_repeat": 0})
        s["calls"] += 1
        s["packs"].add((r["cik"], r["pack_sha"]))
        s["tok_in"] += r.get("tokens_in") or 0
        s["tok_out"] += r.get("tokens_out") or 0
        if r["valid"]:
            s["valid"] += 1
            s["valid_first" if r["try"] == 1 else "valid_repeat"] += 1
            if "quotes_checked" in r:
                s["quotes_checked"] += r["quotes_checked"]
                s["quotes_found"] += r["quotes_checked"] - len(r.get("void") or [])
            s["outside"] += str(r["reply"].get("outside")).strip().lower() != "none"
        else:
            s["invalid"][r["reason"]] = s["invalid"].get(r["reason"], 0) + 1
    return out


def round_status(store, desk, scan, now=None):
    recs = store.outputs(desk, "round", scan)
    rel = "%s/round/%s/packs.bin" % (desk, scan)
    pk = store.read(rel) if store.exists(rel) else None
    c, d = close_time(store, desk, scan)
    rho, n = drift_line(store, desk, scan, now)
    return {"scan": scan, "packs": None if pk is None else {
        "companies": len(pk["packs"]), "full": sum(1 for p in pk["packs"].values() if p["sha"]["full"]),
        "builder_sha": pk.get("builder_sha")}, "seats": seat_counts(recs), "closed": iso(c) if c else None,
        "deadline": iso(d), "drift": (rho, n), "label": label_state(store, desk, scan)}


def status_lines(st, title="Judgment round"):
    L = ["# %s %s (%s)" % (title, st.get("scan"), VERSION), ""]
    if st.get("packs"):
        p = st["packs"]
        L.append("packs: %d companies, %d with a full pack; pack builder sha256 %s" % (
            p["companies"], p["full"], (p.get("builder_sha") or "")[:16]))
    for seat, s in sorted(st.get("seats", {}).items()):
        L.append("%-10s calls %d, packs %d, valid %d (first try %d, after a repeat %d), invalid %s; quotes found %d of %d; "
                 "outside not none %d; tokens in %d, out %d" % (
                     seat, s["calls"], len(s["packs"]), s["valid"], s["valid_first"], s["valid_repeat"],
                     ", ".join("%s %d" % kv for kv in sorted(s["invalid"].items())) or "0", s["quotes_found"],
                     s["quotes_checked"], s["outside"], s["tok_in"], s["tok_out"]))
    if "drift" in st:
        rho, n = st["drift"]
        L.append("drift: " + ("fewer than %d packs judged by both in the last six rounds (%d)" % (DRIFT_MIN, n) if rho is None
                              else "rank correlation of the four-score total, judge against second judge, %+.2f over %d "
                                   "packs%s" % (rho, n, " FLAG (below 0.6)" if rho < DRIFT_FLAG else "")))
    for rd in st.get("readings") or []:
        L.append(reading_line(rd))
    if st.get("label"):
        L.append("J1 to J4: " + LABEL)
    if "closed" in st:
        L.append("round closed: %s; latest close %s" % (st.get("closed") or "not yet", st.get("deadline")))
    if st.get("guard"):
        L.append("calls stopped: %s (the round goes on at the next start)" % st["guard"])
    if st.get("stopped"):
        L.append("ROUND STOPPED: a start record listed a tool or a server, or the main model was not the seat's model")
    return L


# ----------------------------------------------------------------------------------------- rehearsal (22.21)
def rehearsal_set(rows):
    return sorted(rows, key=lambda r: PK.rehearsal_key(r["cik"]))


def run_rehearsal(store, sf=None, rows=None, desk=DESK, guard=None, log=print):
    """Stand 2026-06-30: the first 12 companies with a full pack in the order of sha256('rehearsal|' + SEC number);
    judge and second judge on their full packs, both shadows on the same 12, 2 decoys among the 12 by 22.19 (50
    calls, each made once), and the date probe. -> counts-only status."""
    scan = REHEARSAL_STAND
    if rows is None and not store.exists("%s/rehearsal/%s/packs.bin" % (desk, scan)):
        rows = desk_rows(scan)
    pk = round_packs(store, desk, "rehearsal", scan, rows, sf, want_full=REHEARSAL_N,
                     order=rehearsal_set(rows) if rows else None, log=log)
    packs = pk["packs"]
    order = rehearsal_set(pk["rows"])                  # the desk as sealed with the packs (a later start reads it)
    twelve = [r["cik"] for r in order if r["cik"] in packs and packs[r["cik"]]["sha"]["full"]][:REHEARSAL_N]
    sub = {c: packs[c] for c in twelve}
    guard = guard or Guard()
    stopped = None
    try:
        for seat in ("judge", "name", "figures", "second"):
            kind = SEATS[seat]["pack"]
            tasks = [(seat, c, sub[c]["sha"][kind], sub[c]["texts"][kind], sub[c]["info"]["accel"],
                      sub[c]["info"]["margin"], {})
                     for c in sorted(twelve, key=lambda c: PK.order_key("order", scan, c))]
            run_tasks(store, desk, "rehearsal", scan, tasks, guard, scan, tries=1, log=log)
        jd = {r["cik"] for r in store.outputs(desk, "rehearsal", scan) if r["seat"] == "judge" and r["valid"]}
        pairs = decoy_pairs(scan, sub, [c for c in twelve if c in jd], REHEARSAL_DECOYS)
        run_tasks(store, desk, "rehearsal", scan, decoy_tasks(scan, sub, pairs), guard, scan, tries=1, log=log)
        probe = "%s/rehearsal/%s/date_probe.bin" % (desk, scan)
        if not store.exists(probe) and guard.take():
            r = ai.free_call(DATE_PROBE, OPUS, text_of(SYSTEM))
            store.write(probe, {"text": r["text"], "tokens_in": r["tokens_in"], "tokens_out": r["tokens_out"],
                                "model": r["model"], "ended": iso(utc_now())})
    except (Stop, ai.ToolsPresent, ai.ModelChanged) as e:
        stopped = str(e)
    recs = store.outputs(desk, "rehearsal", scan)
    probe = "%s/rehearsal/%s/date_probe.bin" % (desk, scan)
    pr = store.read(probe) if store.exists(probe) else None
    return {"scan": scan, "set": len(twelve), "packs_built": len(packs), "seats": seat_counts(recs),
            "date_probe": date_probe_text(pr), "stopped": stopped, "guard": guard.why}


def date_probe_text(pr):
    """The date probe's reply, printed: at most 80 characters, e-mail-like strings masked."""
    import re
    if not pr:
        return None
    t = re.sub(r"\S+@\S+", "[masked]", str(pr.get("text") or ""))
    return re.sub(r"\s+", " ", t).strip()[:80]


def rehearsal_lines(st):
    L = ["# Judgment rehearsal, stand %s (%s)" % (st["scan"], VERSION), "",
         "companies in the set: %d (packs built %d)" % (st["set"], st["packs_built"])]
    for seat, s in sorted(st["seats"].items()):
        L.append("%-10s calls %d, valid %d, invalid %s; quotes found %d of %d; tokens per call in %d, out %d" % (
            seat, s["calls"], s["valid"], ", ".join("%s %d" % kv for kv in sorted(s["invalid"].items())) or "0",
            s["quotes_found"], s["quotes_checked"], s["tok_in"] // max(s["calls"], 1), s["tok_out"] // max(s["calls"], 1)))
    L.append("date probe reply: %s" % (st["date_probe"] if st["date_probe"] is not None else "not made"))
    if st.get("guard"):
        L.append("calls stopped: %s" % st["guard"])
    if st.get("stopped"):
        L.append("REHEARSAL STOPPED: a start record listed a tool or a server, or the main model was not the seat's")
    return L


# ----------------------------------------------------------------------------------------- T008 calls (23.3, 23.4)
def run_t008_calls(store, sf=None, rows=None, desk=DESK, guard=None, log=print, require_frozen=True):
    """The calls of T008 at the stand 2026-06-30: the seats of 22.7, the judge's model on the name packs, the second
    judge by 22.12, 20 decoys. Every company is called (no carrying). Refused before the texts are frozen."""
    if require_frozen:
        ok, why = frozen()
        if not ok:
            raise SystemExit("the texts are not frozen (22.21, 23.3): " + why)
    scan = T008_STAND
    if rows is None and not store.exists("%s/t008/%s/packs.bin" % (desk, scan)):
        rows = desk_rows(scan)
    pk = round_packs(store, desk, "t008", scan, rows, sf, log=log)
    packs = pk["packs"]
    rel_code = "%s/t008/%s/scoring_code.bin" % (desk, scan)
    if not store.exists(rel_code):                      # 23.4: the scoring code's sha256, kept at the first call (S4)
        from . import judge_score
        store.write(rel_code, {"code_sha": judge_score.code_sha(), "written": iso(utc_now())})
    guard = guard or Guard()
    stopped = None
    try:
        for seat in T008_ORDER:
            if seat == "decoy":
                jd = {r["cik"] for r in store.outputs(desk, "t008", scan) if r["seat"] == "judge" and r["valid"]}
                el = [c for c in packs if packs[c]["sha"]["full"] and c in jd]
                tasks = decoy_tasks(scan, packs, decoy_pairs(scan, packs, el, T008_DECOYS))
            else:
                af = judged_afresh(store, desk, "t008", scan) if seat == "second" else None
                tasks = plan_seat(seat, scan, packs, [], {}, afresh=af, purpose="t008")
            run_tasks(store, desk, "t008", scan, tasks, guard, scan, log=log)
            if guard.why:
                break
    except Stop as e:
        stopped = str(e)
    h, n = store.set_hash("%s/t008/%s" % (desk, scan))
    return {"scan": scan, "seats": seat_counts(store.outputs(desk, "t008", scan)), "sealed_sha": h, "sealed_files": n,
            "stopped": stopped, "guard": guard.why,
            "packs": {"companies": len(packs), "full": sum(1 for p in packs.values() if p["sha"]["full"]),
                      "builder_sha": pk.get("builder_sha")}}
