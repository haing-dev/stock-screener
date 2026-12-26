"""The desk engine (engine-1.0.0): one scan, its month, and the ledger (SYSTEM_REGISTRATION_v1.md sections 2-7, 16,
17.1, 17.2, 17.4, 17.5, 18.2, 18.3, 19-21, 22.13-22.16, 24).

  python -m desks.engine_cli scan --scan YYYY-MM-DD [--desk hardtech] [--dry] [--ledger DIR] [--earlier-try TEXT]
        part 1 of the scan (24.11) into the ledger checkout DIR (env DESK_LEDGER_DIR); --dry writes nothing and
        prints a counts-only status
  python -m desks.engine_cli seal scan --scan YYYY-MM-DD --ledger DIR [--first] [--earlier-try RUNID:cause]
        the sealing run (the same as scan without --dry): refuses an empty ledger without --first, --first on a
        ledger that has folders, a gap of 24.9, and a scan past its time limit
  python -m desks.engine_cli returns --scan YYYY-MM-DD [--ledger DIR]
        part 2 of the folder (the month that ended at the scan day, 24.12) and the restatements of 24.14
  python -m desks.engine_cli restate [--ledger DIR]                            24.14 alone (every run)
  python -m desks.engine_cli snapshot --out F / verify --snapshot F / in-time --scan D   for the pushing workflow
  python -m desks.engine_cli seal no-scan --scan YYYY-MM-DD [--ledger DIR]     24.9: the record of a scan not made
  python -m desks.engine_cli seal rekey [--ledger DIR]                          24.10: the site password changed
        (env DESK_PASSWORD = the new one, DESK_PASSWORD_OLD = the old one)
  python -m desks.engine_cli ledger-check [--ledger DIR] [--desk hardtech] [--empty-ok] [--no-grid]
        the hash chain, the files and the gaps, without the password (a missing folder or grid is a problem)
  python -m desks.engine_cli registry-check     exit 1 when a code hash of desks/registry.json differs from its file

Password: env DESK_PASSWORD (the site password; never printed). Everything printed holds counts only.
The judgment outputs come from desks.judge.outputs_in_use(desk, scan) when that module exists; without it no J
signal can be computed and section 5 passes the weight on.
"""
import gzip
import hashlib
import json
import os
import sys
from datetime import date, datetime, timezone

from . import book as B
from . import combine as C
from . import drivers as DR
from . import figures as FG
from . import ledger as LG

VERSION = "engine-1.0.4"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(ROOT, "desks", "registry.json")
CHANGES = os.path.join(ROOT, "docs", "research", "equity", "newsys", "CHANGES.md")
ZLA_FILE = os.path.join(ROOT, "tools", "equity", "verified", "sectors.py")
CODE = ["desks/engine_cli.py", "desks/combine.py", "desks/book.py", "desks/figures.py", "desks/drivers.py",
        "desks/ledger.py", "desks/feed.py", "desks/registry.json",
        "desks/secfacts.py", "desks/judge.py", "desks/packs.py", "desks/ai.py", "desks/members.py", "desks/days.py",
        "screens/ver.py", "screens/base.py",
        "screens/kan.py", "screens/run.py", "qs/extract.py", "qs/pit.py", "qs/metrics.py", "qs/portal.py",
        "tools/equity/verified/sectors.py"]
DESKS = {"hardtech": "ZLA"}
JUDGE_STORE_ENV = "DESK_JUDGE_STORE"   # the judge's store folder (a checkout of branch desk-judge-store): one name for
#                                        the judgment module (judge.open_store), this engine and the three workflows
SEATS = {"judge": "judge", "second": "second_judge", "fig": "shadow_figures", "name": "shadow_name"}
SCORES = ("dominance", "pricing", "management", "cycle")
J_TAKE = {  # signal id -> (seat, what)
    "J1": ("judge", "dominance"), "J2": ("judge", "pricing"), "J3": ("judge", "management"), "J4": ("judge", "cycle"),
    "J5": ("judge", "p_accel"), "J6": ("judge", "p_margin"), "J7": ("name", "p_beat"), "JB": ("judge", "p_beat")}
for _i, _w in enumerate(SCORES + ("p_accel", "p_margin", "p_beat"), 1):
    J_TAKE["SJ%d" % _i] = ("second", _w)
    J_TAKE["FS%d" % _i] = ("fig", _w)
    if _i <= 6:
        J_TAKE["NS%d" % _i] = ("name", _w)
J_FULL_ONLY = {"NS1", "NS2", "NS3", "NS4", "NS5", "NS6"}            # 22.16
SHADOW = {"fig": ["FS1", "FS2", "FS3", "FS4", "FS5", "FS6"], "name": ["NS1", "NS2", "NS3", "NS4", "NS5", "NS6"]}
FEED_COUNT = {"P1n": "P1", "P0n": "P0", "X1n": "X1", "X0n": "X0", "P1n_24": "P1_24", "P0n_24": "P0_24"}
FEED_EVENT = {"P1": "P1", "P0": "P0", "X1": "X1", "X0": "X0", "P1_24": "P1_24", "P0_24": "P0_24"}
P2_IDS = ("P2", "P2n", "X2", "X2n", "P2_24", "P2n_24")
Y10_FOR_MATCH = 0.04        # kan's match score (its quality place) does not depend on the yield; only its pass does


def log(*a):
    print(*a, flush=True)


def sha_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _sha_or_none(path):
    return sha_file(path) if os.path.exists(path) else None


def code_shas():
    return {p: _sha_or_none(os.path.join(ROOT, p)) for p in CODE}


def load_registry(path=REGISTRY):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def texts_frozen(registry):
    """22.21: the judge's three texts are frozen when the registry's frozen_texts holds the sha256 of each text as it
    is now and CHANGES.md holds the three sha256: desks.judge.frozen, the same test the round and T008 use.
    -> (True/False, reason)"""
    try:
        from desks import judge as J
    except ImportError:
        return False, "no judgment module"
    return J.frozen(registry, CHANGES)


def registry_mismatch(registry, root=ROOT):
    """ids of registry entries whose code file's sha256 differs from the file on disk now (or whose file is gone);
    `registry-check` exits non-zero on any (round 2, the lead's answer 4: a sealing run starts only on registered
    code; the engine itself refuses nothing, the manifest line registry_code_mismatch stays)"""
    bad = [e["id"] for e in registry.get("entries") or [] if e.get("code")
           and _sha_or_none(os.path.join(root, e["code"]["file"])) != e["code"]["sha256"]]
    # round 3 (re-read S6): every desks file a sealing run or a round uses to make a number or a record
    bad += ["file " + f for f, h in sorted((registry.get("code_files") or {}).items())
            if _sha_or_none(os.path.join(root, f)) != h]
    return bad


class LookAhead(Exception):
    """24.5: a scan reads no return that ended after its scan day"""


class Refused(Exception):
    pass


# ------------------------------------------------------------------------------------------------- inputs
class Inputs:
    """the real files: the Triage work cache, the feed's outputs, the SEC's company facts, desks.judge"""

    def __init__(self):
        from triage import paths as P
        self.P = P
        self._grid = None
        self._client = None

    def panel_path(self, scan):
        return os.path.join(self.P.PANEL, "%s.json.gz" % scan)

    def panel(self, scan):
        from qs.backtest_support import read_json
        return read_json(self.panel_path(scan))

    def grid_path(self):
        return os.path.join(self.P.TRI, "grid.json.gz")

    def grid(self):
        if self._grid is None:
            from . import days as DY
            self._grid = DY.read_grid(self.grid_path())
        return self._grid

    def ret_path(self, ym):
        return os.path.join(self.P.RETURNS, "%s.json.gz" % ym)

    def index_path(self):
        return os.path.join(self.P.RETURNS, "index.json.gz")

    def facts(self, cik):
        from qs.btdata import load_facts
        return load_facts(cik)

    def company_facts(self, cik):
        if self._client is None:
            from qs.config import load_config
            from qs.sec import SECClient
            # SCREENER_FIXTURES: a folder of saved SEC answers instead of the network (tests only; as screener.py)
            self._client = SECClient(load_config()["user_agent"], per_sec=8,
                                     fixtures_dir=os.environ.get("SCREENER_FIXTURES") or None)
        return DR.fetch(cik, self._client)

    def feed(self, fscan):
        """(signals {company: {signal: [1, events, pickers]}}, {file: sha256}) of the feed's output for the day fscan
        (feed_day of the scan), or (None, reason). The output counts (24.21 (d): there and complete by the feed's own
        rule, desks/run.py) only when: the signal file and its manifest for fscan exist; both name fscan as their
        scan date and the same feed version; the signal file's sha256 is the manifest's; and the feed's last status
        is not an incomplete run for that same day (a later incomplete run of the day stands above an earlier output).
        The feed's code sha256 from its manifest is returned under 'feed.py' for the manifest of part 1."""
        from desks import run as FR
        sp = os.path.join(FR.OUT, "signals_%s.json.gz" % fscan)
        mp = os.path.join(FR.OUT, "manifest_%s.json" % fscan)
        if not (os.path.exists(sp) and os.path.exists(mp)):
            return None, "the feed's output for %s is missing" % fscan
        with open(mp) as f:
            man = json.load(f)
        if man.get("files", {}).get(os.path.basename(sp)) != sha_file(sp):
            return None, "the feed's signal file does not match its manifest"
        with gzip.open(sp, "rt") as f:
            sig = json.load(f)
        if man.get("scan") != fscan or sig.get("scan") != fscan or man.get("version") != sig.get("version"):
            return None, "the feed's output does not name the day %s (or its version differs)" % fscan
        stp = os.path.join(FR.OUT, "status.json.gz")
        if os.path.exists(stp):
            with gzip.open(stp, "rt") as f:
                st = json.load(f)
            if (st.get("info") or {}).get("scan") == fscan and not st.get("complete"):
                return None, "the feed's last run for %s is incomplete" % fscan
        return sig.get("signals") or {}, {os.path.basename(sp): sha_file(sp), os.path.basename(mp): sha_file(mp),
                                          "feed.py": man.get("feed_sha256")}

    def feed_events(self, fscan):
        """the feed's event rows (manager, q, company, weight, kind, filed, ...) of the run that made the output for
        fscan, for 24.20's count; None when events.json.gz (one file for all scans) is not the one the manifest of
        fscan lists"""
        from desks import run as FR
        p = os.path.join(FR.OUT, "events.json.gz")
        mp = os.path.join(FR.OUT, "manifest_%s.json" % fscan)
        if not (os.path.exists(p) and os.path.exists(mp)):
            return None
        with open(mp) as f:
            man = json.load(f)
        if man.get("files", {}).get("events.json.gz") != sha_file(p):
            return None
        with gzip.open(p, "rt") as f:
            return json.load(f)

    def judge(self, desk, scan, close=True):
        """the judgment outputs in use; close=False for a dry run (the first call with close=True closes the round
        and writes the close time into the judge's store, which the sealing workflow then pushes)"""
        try:
            from desks import judge as J
        except ImportError:
            if close:                             # a sealing run: an input that exists would go unread (24.21)
                raise Refused("the judgment module cannot be imported: the judgment family would go unread (24.21)")
            self.judge_note = "the judgment module cannot be imported (dry run)"
            return None
        root = os.environ.get(JUDGE_STORE_ENV) or ""
        pw = os.environ.get("DESK_SITE_PASSWORD") or os.environ.get("DESK_PASSWORD") or ""   # the same site password
        if not close and not (root and os.path.isdir(root) and pw):
            self.judge_note = "no judgment outputs read (dry run without the judge's store or its password)"
            return None                           # a dry run without the store or the password reads no outputs
        if not root or not os.path.isdir(root):
            raise Refused("the judge's store is not checked out (env %s): an input that exists would go unread "
                          "(24.21)" % JUDGE_STORE_ENV)
        # the judge reads its scan days from the same grid file and panel folder as this engine (desks/days.py)
        J.GRID_FILE, J.PANEL_DIR = self.grid_path(), self.P.PANEL
        return J.outputs_in_use(desk, scan, store=J.open_store(root, pw), close=close)

    def match(self, scan, companies):
        """{screen key: {company: match score}} of the live screens (recorded, section 4 and 20.8)"""
        from screens import kan, ver
        from screens import run as SR
        mods = [kan] + ver.load()
        res = SR.compute(companies, None, scan, Y10_FOR_MATCH, mods=mods, facts=self.facts)
        return {k: {r["cik"]: r.get("q") for r in rows} for k, (rows, _m, _c) in res.items()}


class Returns:
    """Triage period returns, read through a limit: with limit = the scan day nothing that ended after it is read"""

    def __init__(self, inputs, limit=None):
        self.inputs, self.limit = inputs, limit
        self.read = {}
        g = inputs.grid()
        self.idx = {x["ym"]: i for i, x in enumerate(g)}
        self.g = g

    def end(self, ym):
        i = self.idx.get(ym)
        return self.g[i + 1]["e"] if i is not None and i + 1 < len(self.g) else None

    def start(self, ym):
        i = self.idx.get(ym)
        return self.g[i]["e"] if i is not None else None

    def get(self, ym):
        end = self.end(ym)
        if self.limit is not None and (end is None or end > self.limit):
            raise LookAhead("period %s ends after %s" % (ym, self.limit))
        p = self.inputs.ret_path(ym)
        if not os.path.exists(p):
            return None
        self.read[os.path.basename(p)] = sha_file(p)
        with gzip.open(p, "rt") as f:
            return json.load(f)


def feed_day(scan):
    """the day for which the feed's output is read at a desk scan (S9, open for a referee): today the calendar
    month-end of the scan day's month; the feed counts filings made on or before that day"""
    from desks import feed as F
    return F.month_end(F.mi(scan))


FIXED = {  # fixed forms of what the clear manifest takes from outside the engine (S12)
    "sha": r"[0-9a-f]{64}", "commit": r"[0-9a-f]{7,40}", "time": r"\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2}(\.\d+)?)?Z?)?",
    "tool": r"[A-Za-z0-9 ._()+-]{1,40}", "decoy": r"follows the name on decoys",
    "try": r"\d{1,20}(:\d{1,3})?:(run failed|registered check failed)"}


def fixed(v, kind):
    """v when it is in its fixed form, None when absent, else the words 'not in a fixed form'"""
    import re
    if v is None:
        return None
    return v if isinstance(v, str) and re.fullmatch(FIXED[kind], v) else "not in a fixed form"


FIFTHS = 0.8                 # 24.21: four fifths
from .members import FIRST_MIN  # noqa: E402  24.21 (a): first scan, half of the 164 counted at 2026-11-30 (one dict)


class CheckFailed(Exception):
    """24.21: a registered check of what a run read failed; the run seals nothing"""

    def __init__(self, check, counts):
        Exception.__init__(self, "check (%s) failed" % check)
        self.check, self.counts = check, counts


def part1_checks(ck):
    """24.21 (a) to (g) on counts of inputs only; raises CheckFailed at the first that fails"""
    a = ck["a"]
    if not a["panel read"] or a["companies"] < a["at least"]:
        raise CheckFailed("a", ck)
    if ck["b"]["accounts read with a form"] < FIFTHS * ck["b"]["companies"]:
        raise CheckFailed("b", ck)
    if ck["c"]["company-facts files read"] < FIFTHS * ck["c"]["companies"]:
        raise CheckFailed("c", ck)
    if not ck["d"]["feed output"]:
        raise CheckFailed("d", ck)
    e = ck["e"]
    if e["missing"] or e["own volatility"] < FIFTHS * e["companies"]:
        raise CheckFailed("e", ck)
    f = ck["f"]
    if f["judgment counts"] and (not isinstance(f["store holds"], int) or f["read"] < f["store holds"]):
        raise CheckFailed("f", ck)             # outputs that count and no count of what the store holds: not shown read
    g = ck["g"]
    if g["scan day"][:7] != g["feed day"][:7] or not g["entry day"] or g["entry day"] <= g["feed day"]:
        raise CheckFailed("g", ck)


def after_scan_day(events, desk, scan, fday):
    """24.20: filings dated after the scan day behind the purchases that run for the desk's companies at t"""
    from desks import feed as F
    d = set(desk)
    return len({(e[0], e[1]) for e in events if e[4] == "new1" and str(e[2]) in d and e[5] > scan
                and F.runs(e[1], e[5], fday, F.RUN_M)})


def month_end_scans(grid):
    """the panel's month-end scan days (24.1); the scan on the 15th is not a desk scan (desks/days.py, the one
    function the judgment round uses too)"""
    from . import days as DY
    return DY.month_end_scans(grid)


def periods_of(rr, s0, s1):
    """24.2: the periods that start at s0 and before s1, checked to join. Returns [ym] or raises Refused"""
    yms = [g["ym"] for g in rr.g if s0 <= g["ym"] < s1]
    if not yms or yms[0] != s0 or s1 not in rr.idx:
        raise Refused("the periods of the month %s..%s do not join (24.2)" % (s0, s1))
    for a, b in zip(yms, yms[1:]):
        if rr.end(a) != rr.start(b):
            raise Refused("the periods of the month %s..%s do not join (24.2)" % (s0, s1))
    if rr.end(yms[-1]) != rr.start(s1):
        raise Refused("the periods of the month %s..%s do not join (24.2)" % (s0, s1))
    return yms


# ------------------------------------------------------------------------------------------------- the desk
def zla_ranges():
    """rule ZLA's SIC ranges (desks/members.py, the one implementation of section 2)"""
    from . import members as MB
    return MB.zla_ranges()


def desk_rows(companies):
    """section 2: panel companies with a SIC code in rule ZLA, price $5+, $2m+ a day, market value known
    (desks/members.py rows, which the judgment round's packs use too)"""
    from . import members as MB
    return MB.rows(companies)


# ------------------------------------------------------------------------------------------------- judgment
def _score(out, name):
    if not out or out.get("valid", True) is False:
        return None
    v = (out.get("scores") or {}).get(name)
    if isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 5:
        return None
    if name in (out.get("void") or ()):
        return None
    return v


def _chance(out, key):
    if not out or out.get("valid", True) is False:
        return None
    v = out.get(key)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0.02 <= v <= 0.98:
        return None
    return float(v)


def judge_values(res, desk):
    """{J signal: {company: value}} and the set of companies with a full pack at the scan"""
    seats = (res or {}).get("seats") or {}
    full = set(str(c) for c in (res or {}).get("full_packs") or [])
    if not full:
        full = {str(c) for c, o in (seats.get(SEATS["judge"]) or {}).items() if (o or {}).get("pack") == "full"}
    vals = {}
    for sid, (seat, what) in J_TAKE.items():
        outs = {str(c): o for c, o in (seats.get(SEATS[seat]) or {}).items()}
        v = {}
        for c in desk:
            o = outs.get(c)
            if sid in J_FULL_ONLY and c not in full:
                v[c] = None
                continue
            v[c] = _score(o, what) if what in SCORES else _chance(o, what)
        vals[sid] = v
    return vals, full


def j_cover(sid, vals, desk, full, halves):
    """22.15: (can be computed?, counts)"""
    have = {c for c in desk if vals.get(c) is not None}
    base = set(desk) if sid in ("J7",) else (full & set(desk))
    ok = bool(base) and len(have & base) >= 0.8 * len(base)
    for h in halves:
        if h and len(have & set(h)) < 0.5 * len(h):
            ok = False
    return ok, {"base": len(base), "with value": len(have & base), "halves": [len(have & set(h)) for h in halves]}


# ------------------------------------------------------------------------------------------------- part 1
def build_part1(desk_id, scan, inputs, registry, prev=None, dry=False):
    """Everything part 1 of a scan seals (24.11) and its manifest lines (24.13). prev: the last scan made
    ({'lists', 'random'}) or None. Returns (sealed {name: obj}, lines, status)."""
    grid = inputs.grid()
    if scan not in month_end_scans(grid):
        raise Refused("not a month-end scan day of the panel")
    panel = inputs.panel(scan)
    if not panel or not panel.get("companies"):
        raise Refused("no panel file for the scan day")
    rows = desk_rows(panel["companies"])
    desk = [r["cik"] for r in rows]
    if not desk:
        raise Refused("the desk is empty")
    mc = {r["cik"]: r["mc"] for r in rows}
    grp_of = {r["cik"]: r["grp"] for r in rows}
    groups = B.size_groups(desk, mc)
    halves = B.halves(desk, mc)
    entries = registry["entries"]
    cannot, values = {}, {}
    n = len(desk)
    entry_day = panel.get("e")

    # ---------------------------------------------------------------- reading (24.21: counted before computing)
    # returns before the scan day only (24.5): the twelve months that ended at the scans before
    rr = Returns(inputs, limit=scan)
    me = [s for s in month_end_scans(grid) if s < scan][-(B.VOL_MONTHS + 1):]
    months, ret_need, ret_missing = [], 0, 0
    for a, b in zip(me, me[1:]):
        yms = [g["ym"] for g in grid if a <= g["ym"] < b]
        pers = []
        for y in yms:
            ret_need += 1
            got = rr.get(y)
            ret_missing += got is None
            pers.append(got or {})
        try:
            periods_of(rr, a, b)
        except Refused:
            months.append({})
            continue
        months.append({c: B.own_month(pers, c) for c in desk})
    vol, vol_counts = B.volatility(desk, months)
    own_vol = sum(1 for c in desk if vol[c][1] >= B.VOL_MIN)
    FG.check_engine()
    forms, n_acc = FG.measures(rows, scan, inputs.facts)
    acc_forms = [f for f in FG.FORMS if f not in FG.MARKET_FORMS]
    acc_ok = sum(1 for c in desk if any(forms[f].get(c) is not None for f in acc_forms))
    raws = {c: inputs.company_facts(c) for c in desk}
    n_read = sum(1 for c in desk if raws[c] and raws[c].get("facts"))
    fday = feed_day(scan)
    sig, feed_files = inputs.feed(fday)
    res = inputs.judge(desk_id, scan, close=not dry)
    j_frozen = texts_frozen(registry)[0]
    j_live = res is not None and j_frozen
    held = set(str(c) for c in (res or {}).get("round_companies") or []) & set(desk)
    j_read = set()                                 # 24.21 (f): companies with an output read, any of the four seats
    for _seat in SEATS.values():
        j_read |= set(str(c) for c in (((res or {}).get("seats") or {}).get(_seat) or {}))
    prev_n = (prev or {}).get("n_companies")
    checks = {
        "a": {"panel read": True, "companies": n, "last scan made": prev_n,
              "at least": (prev_n + 1) // 2 if prev_n else FIRST_MIN[desk_id]},
        "b": {"accounts read with a form": acc_ok, "accounts read": n_acc, "companies": n},
        "c": {"company-facts files read": n_read, "companies": n},
        "d": {"feed output": sig is not None, "feed day": fday},
        "e": {"return files needed": ret_need, "missing": ret_missing, "own volatility": own_vol, "companies": n},
        "f": {"judgment counts": j_live, "store holds": len(held) if res and "round_companies" in res else
              "not given", "read": len(j_read & set(desk))},
        "g": {"scan day": scan, "feed day": fday, "entry day": entry_day}}
    part1_checks(checks)

    # ---------------------------------------------------------------- computing
    comp, _fx = FG.composites(forms, desk)
    values.update(comp)
    sig = {str(k): v for k, v in sig.items()}
    for sid, sname in FEED_COUNT.items():
        values[sid] = {c: ((sig.get(c) or {}).get(sname) or [0, 0, 0])[2] for c in desk}
    for sid, sname in FEED_EVENT.items():
        values[sid] = {c: 1 if sname in (sig.get(c) or {}) else 0 for c in desk}
    values["N1"] = {c: values["P1n"][c] - values["X1n"][c] for c in desk}
    values["N0"] = {c: values["P0n"][c] - values["X0n"][c] for c in desk}
    for sid in P2_IDS:
        cannot[sid] = "P2 cannot be computed (no picker record from public data yet)"
    after_d = None
    if fday > scan:
        ev = inputs.feed_events(fday)
        if ev is None:
            raise Refused("the feed's events are not those of its output for %s: the count of 24.20 cannot be made"
                          % fday)
        after_d = after_scan_day(ev, desk, scan, fday)

    # sector drivers (21)
    sv, s2form, _nr = DR.desk(desk, scan, lambda c: raws[c])
    values.update(sv)
    cannot.update(DR.cannot(sv, len(desk), n_read))

    # judgment (22.13-22.16)
    jv, full = judge_values(res, desk)
    values.update(jv)
    j_ids = set(J_TAKE)
    j_counts = {}
    if res is None:
        for sid in j_ids:
            cannot[sid] = getattr(inputs, "judge_note", None) or "no judgment outputs"
    elif not j_frozen:
        for sid in j_ids:
            cannot[sid] = "the texts are not frozen (22.21)"
    else:
        for sid in ["J%d" % i for i in range(1, 8)] + SHADOW["fig"] + SHADOW["name"]:
            ok, cnt = j_cover(sid, jv[sid], desk, full, halves)
            j_counts[sid] = cnt
            by_grp = {}
            for c in desk:
                if jv[sid].get(c) is not None:
                    by_grp[grp_of[c]] = by_grp.get(grp_of[c], 0) + 1
            cnt["groups"] = by_grp
            if not ok:
                cannot[sid] = "fewer than 80% with a value, or a half under one half (22.15)"

    # the live screens' match scores (recorded)
    try:
        ms = inputs.match(scan, panel["companies"])
    except Exception as ex:  # noqa: BLE001 - recorded only: a failure makes them not computed
        ms, why = None, "match scores not computed (%s)" % type(ex).__name__
    for e in entries:
        if e["id"].startswith("M_") and not e["id"].endswith(".opp"):
            key = e["id"][2:]
            if ms is None or key not in ms:
                cannot[e["id"]] = why if ms is None else "screen not run"
            else:
                values[e["id"]] = {c: ms[key].get(c) for c in desk}

    # opposites, and definitions not on main before the scan day (24.6)
    for e in entries:
        sid = e["id"]
        if sid.endswith(".opp"):
            src = sid[:-4]
            if src in cannot:
                cannot[sid] = cannot[src]
            else:
                values[sid] = {c: (None if v is None else -v) for c, v in (values.get(src) or {}).items()}
        if e.get("defined", "9999") >= scan:
            cannot[sid] = "definition not on main before the scan day (24.6)"
    comb = C.combine(desk, mc, entries, values, cannot)
    empty = sorted(e["id"] for e in entries if e["status"] == "weighted" and e["id"] not in cannot
                   and len({v for v in comb["x"][e["id"]].values()}) < 2)

    # lists (section 7, 17.4, 17.5, 18.2, 18.3)
    N = B.book_n(len(desk))
    vv = {c: vol[c][0] for c in desk}
    pl = (prev or {}).get("lists") or {}
    held = lambda w: list(w) if w else None                                          # noqa: E731
    book = B.rule(held(pl.get("book")), comb["combined"], mc, vv, N, desk)
    zf = comb["z"]["F"]
    fbook = B.rule(held(pl.get("figures_book")), zf, mc, vv, N, desk)
    plain = {f: (B.plain(comb["z"][f], mc, N) if comb["spread"][f] else None) for f in C.FAMILIES}
    shadow = {}
    for seat, sids in SHADOW.items():
        can = [s for s in sids if s not in cannot]
        if not can:
            shadow[seat] = None
            continue
        fam = {c: sum(comb["x"][s][c] for s in can) / len(can) for c in desk}
        z, sp = C.standardise(fam)
        shadow[seat] = B.plain(z, mc, N) if sp else None
    prev_r = B.parse_text(prev["random"]) if prev and prev.get("random") else None
    rbooks = B.random_books(desk_id, desk, groups, comb["combined"], mc, vv, N, [list(w) for w in prev_r] if prev_r else None)
    rtext = B.books_text(rbooks)
    pp, ps = pl.get("plain") or {}, pl.get("shadow_plain") or {}
    trd = {"book": B.traded(pl.get("book"), book), "figures_book": B.traded(pl.get("figures_book"), fbook)}
    for f in C.FAMILIES:
        trd["plain_" + f] = B.traded(pp.get(f), plain[f])
    for seat in SHADOW:
        trd["shadow_" + seat] = B.traded(ps.get(seat), shadow[seat])

    # what part 1 seals (24.11)
    companies = {}
    for c in desk:
        companies[c] = {
            "mc": mc[c], "group": groups[c], "vol": vol[c],
            "signals": {e["id"]: [(values.get(e["id"]) or {}).get(c),
                                  None if comb["x"][e["id"]] is None else comb["x"][e["id"]][c]] for e in entries},
            "family": {f: [None if comb["family"][f] is None else comb["family"][f][c],
                           None if comb["z"][f] is None else comb["z"][f][c]] for f in C.FAMILIES},
            "combined": comb["combined"][c], "S2_form": s2form.get(c)}
    lists = {"N": N, "book": book, "figures_book": fbook, "plain": plain, "shadow_plain": shadow, "traded": trd}
    sealed = {"companies": companies, "lists": lists, "random_books": rtext,
              "seats": {"seats": (res or {}).get("seats"), "hashes": (res or {}).get("hashes"),
                        "closed": (res or {}).get("closed")},
              "feed": {c: (sig or {}).get(c) for c in desk} if sig is not None else None}
    rc = C.rank_corr(values.get("P1n") or {}, mc, desk) if "P1n" not in cannot else None
    hashes = (res or {}).get("hashes") or {}
    outside = sum(1 for o in ((res or {}).get("seats") or {}).get(SEATS["judge"], {}).values()
                  if (o or {}).get("outside") not in (None, "none"))
    reg_code = sum(1 for e in entries if e.get("code") and _sha_or_none(os.path.join(ROOT, e["code"]["file"]))
                   != e["code"]["sha256"])
    lines = {
        "kind": "scan", "engine": VERSION, "panel_sha256": _sha_or_none(inputs.panel_path(scan)),
        "return_files": dict(sorted(rr.read.items())), "feed_files": feed_files,
        "feed_code_registered": (feed_files.get("feed.py") == next(
            (e["code"]["sha256"] for e in entries if e["id"] == "P1n" and e.get("code")), None)),
        "counts": {"companies": len(desk), "size_groups": len(set(groups.values())),
                   "accounts read": n_acc, "company-facts files read": n_read,
                   "with family score": {f: (len(desk) if comb["family"][f] is not None else 0) for f in C.FAMILIES},
                   "names": {"book": len(book), "figures_book": len(fbook),
                             "plain": {f: len(plain[f] or {}) for f in C.FAMILIES},
                             "shadow_plain": {s: len(shadow[s] or {}) for s in SHADOW}, "random books": B.K},
                   "S2 forms": {str(k): sum(1 for v in s2form.values() if v == k) for k in range(1, 6)},
                   "full packs": len(full & set(desk)),
                   "with a value": {k: sum(1 for c in desk if comp[k].get(c) is not None) for k in sorted(comp)}},
        "accounts_read": n_acc,
        "volatility_months": vol_counts, "weights_start": C.START, "weights_in_force": comb["weights"],
        "passed_on": [list(p) for p in comb["passed"]], "within_families": comb["within"],
        "cannot_be_computed": dict(sorted(cannot.items())), "empty": empty, "spread": comb["spread"],
        "random_books_sha256": B.text_sha(rtext), "p1n_market_value_rank_corr": "none" if rc is None else round(rc, 4),
        "j_cover": j_counts, "outside_not_none": outside,
        "pack_builder_sha256": fixed(hashes.get("pack_builder"), "sha"),
        "tool_version": fixed(hashes.get("tool_version"), "tool"), "store_commit": fixed(hashes.get("store_commit"), "commit"),
        "round_closed": fixed((res or {}).get("closed"), "time"), "decoy_label": fixed((res or {}).get("decoy_label"), "decoy"),
        "registry_code_mismatch": reg_code, "N": N, "scan_day": scan, "feed_day": fday, "entry_day": entry_day,
        "filings_after_scan_day": after_d if fday > scan else "feed day = scan day", "checks": checks}
    return sealed, lines


def prev_state(ledger, scan):
    """the lists of the last scan made before this one (24.9), read from the sealed files"""
    if ledger is None:
        return None
    s = ledger.last_made(scan)
    if s is None:
        return None
    return {"scan": s, "lists": ledger.read(s, "part1", "lists"), "random": ledger.read(s, "part1", "random_books"),
            "n_companies": ledger.manifest(s)["counts"]["companies"]}


def status_lines(scan, lines):
    """counts only (no company, score, weight or return)"""
    c = lines["counts"]
    L = ["# Desk scan %s (%s)" % (scan, lines["engine"]),
         "companies %d, size groups %d, accounts read %d, company-facts files read %d, full packs %d" % (
             c["companies"], c["size_groups"], c["accounts read"], c["company-facts files read"], c["full packs"]),
         "companies with accounts read (S8, for the referee): %d of %d; figure composites with a value: %s" % (
             lines["accounts_read"], c["companies"], ", ".join("%s %d" % kv for kv in c["with a value"].items())),
         "volatility months: " + ", ".join("%s %d" % kv for kv in lines["volatility_months"].items()),
         "weights in force: " + ", ".join("%s %s" % kv for kv in lines["weights_in_force"].items()),
         "passed on: " + (", ".join("%s -> %s %s" % tuple(p) for p in lines["passed_on"]) or "nothing"),
         "families with spread: " + ", ".join("%s %s" % (f, "yes" if v else "no") for f, v in lines["spread"].items()),
         "names: book %d, figures book %d, plain %s, shadow plain %s, random books %d" % (
             c["names"]["book"], c["names"]["figures_book"], c["names"]["plain"], c["names"]["shadow_plain"],
             c["names"]["random books"]),
         "S2 forms used: %s" % c["S2 forms"],
         "rank correlation of P1n with market value: %s" % lines["p1n_market_value_rank_corr"],
         "weighted signals empty at the scan: %s" % (", ".join(lines["empty"]) or "none"),
         "return files read (all ended on or before the scan day): %d" % len(lines["return_files"]),
         "signals that cannot be computed: %d" % len(lines["cannot_be_computed"])]
    reasons = {}
    for sid, why in lines["cannot_be_computed"].items():
        reasons.setdefault(why, []).append(sid)
    for why, sids in sorted(reasons.items()):
        L.append("- %s: %d (%s)" % (why, len(sids), ", ".join(sorted(sids)[:12]) + (" ..." if len(sids) > 12 else "")))
    for sid, cnt in sorted(lines["j_cover"].items()):
        L.append("J cover %s: base %d, with a value %d, halves %s" % (sid, cnt["base"], cnt["with value"], cnt["halves"]))
    return L


def gaps(ledger, grid, before):
    """S3 / 24.9: (month-end scan days from the desk's first folder on, before `before`, with no part 1;
    folders after the desk's first scan made whose month has no part 2 although a later folder has one)"""
    have = ledger.scans()
    if not have:
        return [], []
    me = month_end_scans(grid)
    no1 = [d for d in me if have[0] <= d < before and not ledger.has(d)]
    made = [s for s in have if ledger.made(s)]
    later2 = [s for s in have if ledger.part2_latest(s)]
    no2 = [s for s in have if made and s > made[0] and s < before and not ledger.part2_latest(s)
           and any(x > s for x in later2)]
    return no1, no2


def scan_cmd(desk_id, scan, inputs, ledger, registry, dry=False, run=None, tries=(), now=None, first=False):
    """part 1 of a scan. now: a fixed clock (tests); else the time is read at the start (limit) and again when the
    manifest is written (the stamp, and the limit once more)"""
    clock = (lambda: now) if now else LG.now_utc                                    # noqa: E731
    t0 = clock()
    if scan > t0[:10]:
        raise Refused("the scan day is after today")
    if ledger is not None and ledger.has(scan):
        raise Refused("part 1 of %s exists already (a part is written once)" % scan)
    if not dry:
        if not LG.in_time(scan, t0):
            raise Refused("the time limit has passed: the scan is not made (24.7, 24.9)")
        if not ledger.scans() and not first:
            raise Refused("the ledger holds no folder of this desk: a first scan needs --first (an empty or stale "
                          "checkout must never be read as a first scan)")
        if ledger.scans() and first:
            raise Refused("--first given, but the ledger already holds folders of this desk")
        no1, _no2 = gaps(ledger, inputs.grid(), scan)
        if no1:
            raise Refused("month-end scan days with no folder before this scan (24.9): %d" % len(no1))
    tries = [fixed(t, "try") for t in tries]
    if "not in a fixed form" in tries:
        raise Refused("--earlier-try must read RUNID[:ATTEMPT]:run failed|registered check failed")
    if ledger is not None and ledger.password:
        prev = prev_state(ledger, scan)
    else:                                  # a dry run without the password: the count of the last scan made, from its
        s_last = ledger.last_made(scan) if ledger is not None else None     # clear manifest (24.21 (a)'s minimum)
        prev = {"scan": s_last, "n_companies": ledger.manifest(s_last)["counts"]["companies"]} if s_last else None
    try:
        sealed, lines = build_part1(desk_id, scan, inputs, registry, prev=prev, dry=dry)
    except CheckFailed as cf:
        if not dry:                                   # 24.21: nothing in the scan's folder, one clear line
            ledger.write_try(scan, "part1", cf.check, cf.counts, clock(), run)
        raise
    lines["earlier_tries"] = tries
    lines["earlier_failed_checks"] = ledger.tries(scan, "part1") if ledger is not None else []
    lines["prev_scan_made"] = (prev or {}).get("scan")
    if dry:
        lines["sealed_late"] = LG.late(scan, t0)
        return sealed, lines
    stamp = clock()
    if not LG.in_time(scan, stamp):
        raise Refused("the time limit passed while the scan was computed: nothing written")
    lines["sealed_late"] = LG.late(scan, stamp)
    man = ledger.write_part(os.path.join(scan, "part1"), sealed, {}, lines, code_shas(), sha_file(REGISTRY),
                            _sha_or_none(CHANGES), scan, run=run, sealed_at=stamp)
    return sealed, man


# ------------------------------------------------------------------------------------------------- part 2
def month_lists(src_lists, R, groups, traded_now):
    """17.2, 24.12, 24.17: return, size-matched line, excess, traded value and cost of every list"""
    out = {}
    named = [("book", src_lists.get("book")), ("figures_book", src_lists.get("figures_book"))]
    named += [("plain_" + f, (src_lists.get("plain") or {}).get(f)) for f in C.FAMILIES]
    named += [("shadow_" + s, (src_lists.get("shadow_plain") or {}).get(s)) for s in SHADOW]
    for name, w in named:
        if not w:
            out[name] = None
            continue
        ret, line, ex = B.matched(w, R, groups)
        t = (traded_now or {}).get(name) or 0.0
        out[name] = {"ret": ret, "line": line, "excess": ex, "traded": t, "cost": B.COST * t}
    return out


def month_part(desk, groups, pers, src_lists, rtext, traded_now, idx_rows):
    m = B.month(desk, groups, pers)
    R = {c: m[c]["R"] for c in desk}
    lists = month_lists(src_lists, R, groups, traded_now)
    rand = [B.plain_return(w, R) for w in B.parse_text(rtext)]
    ew = sum(R.values()) / len(R)
    index = {}
    for sym in sorted({s for r in idx_rows for s in (r or {})}):
        g, ok = 1.0, True
        for r in idx_rows:
            v = (r or {}).get(sym)
            if v is None:
                ok = False
                break
            g *= 1 + v
        index[sym] = (g - 1) if ok else None
    sealed = {"companies": m, "lists": lists, "random": rand, "desk_ew": ew, "index": index}
    counts = {"none on file": 0, "stand-in": 0, "fills": 0, "above +100%": 0, "below -50%": 0}
    for c in desk:
        for p in m[c]["p"]:
            if p[2]:
                counts["fills"] += 1
                counts["stand-in" if p[1] == "haircut" else "none on file"] += 1
            if p[0] is not None and p[0] > 1.0:
                counts["above +100%"] += 1
            if p[0] is not None and p[0] < -0.5:
                counts["below -50%"] += 1
    return sealed, counts


def _source(ledger, s0):
    """24.9: the part 1 that sets the month starting at s0: s0 itself when made, else the last scan made"""
    if not ledger.has(s0):
        raise Refused("part 1 of %s is not in the ledger: part 1 comes first" % s0)
    if ledger.made(s0):
        return s0, True
    src = ledger.last_made(s0)
    if src is None:
        raise Refused("no scan made before %s" % s0)
    return src, False


def returns_cmd(desk_id, s_end, inputs, ledger, run=None, now=None):
    """part 2 of the folder s_end, then the restatements of earlier months (24.14). Returns the manifests written."""
    now = now or LG.now_utc()
    if not ledger.has(s_end):
        raise Refused("part 1 of %s is not in the ledger: part 1 comes first (24.7)" % s_end)
    if ledger.has(s_end, "part2"):
        raise Refused("part 2 of %s exists already" % s_end)
    grid = inputs.grid()
    me = month_end_scans(grid)
    if s_end not in me:
        raise Refused("not a month-end scan day of the panel")
    before = [s for s in me if s < s_end]
    if not before or not any(ledger.made(s) for s in ledger.scans() if s < s_end):
        raise Refused("the desk's first scan has no part 2")
    no1, no2 = gaps(ledger, grid, s_end)
    if no1 or no2:
        raise Refused("earlier month-end scan days without part 1 (%d) or months without part 2 (%d) (24.9)" % (
            len(no1), len(no2)))
    s0 = before[-1]
    src, made = _source(ledger, s0)
    rr = Returns(inputs, limit=None)
    yms = periods_of(rr, s0, s_end)
    pers = [rr.get(y) for y in yms]
    comp = ledger.read(src, "part1", "companies")
    desk = sorted(comp, key=int)
    ck2 = {"periods": len(yms), "files there": sum(1 for p in pers if p is not None), "companies": len(desk),
           "own return in each period": sum(1 for c in desk if all(B.is_own((p or {}).get(c)) for p in pers))}
    if ck2["files there"] < len(yms) or ck2["own return in each period"] < FIFTHS * len(desk):
        ledger.write_try(s_end, "part2", "part 2", ck2, now or LG.now_utc(), run)
        raise CheckFailed("part 2", ck2)
    from qs.backtest_support import read_json
    idx = read_json(inputs.index_path()) or {}
    groups = {c: comp[c]["group"] for c in desk}
    lists = ledger.read(src, "part1", "lists")
    rtext = ledger.read(src, "part1", "random_books")
    sealed, counts = month_part(desk, groups, pers, lists, rtext, lists.get("traded") if made else None,
                                [idx.get(y) for y in yms])
    sealed["source_scan"], sealed["month"] = src, [s0, s_end]
    differs, _restate = look_again(ledger, inputs)
    lines = {"kind": "month", "engine": VERSION, "periods": [[y, rr.start(y), rr.end(y)] for y in yms],
             "return_files": dict(sorted(rr.read.items())), "counts": counts, "source_scan": src,
             "source_made": made, "own_returns_now_different": differs, "check": ck2,
             "earlier_failed_checks": ledger.tries(s_end, "part2")}
    sealed_m = dict(sealed, periods=yms)
    stamp = now or LG.now_utc()
    out = [ledger.write_part(os.path.join(s_end, "part2"), {"month": sealed_m}, {}, lines, code_shas(),
                             sha_file(REGISTRY), _sha_or_none(CHANGES), s_end, run=run, sealed_at=stamp)]
    return out + restate_cmd(desk_id, inputs, ledger, run=run, now=now, before=s_end)


def look_again(ledger, inputs, before="9999"):
    """24.14: every sealed month (its part 2 written last) read again against the Triage files as they are now.
    Returns (own returns that differ now, [(scan, part, sealed month, periods now, Returns reader)] to restate)"""
    differs, restate = 0, []
    for s in ledger.scans():
        if s >= before:
            continue
        part = ledger.part2_latest(s)
        if part is None:
            continue
        old = ledger.read(s, part, "month")
        new_pers, changed = [], False
        r2 = Returns(inputs, limit=None)
        for k, y in enumerate(old["periods"]):
            cur = r2.get(y) if os.path.exists(inputs.ret_path(y)) else None
            per = {}
            for c, info in old["companies"].items():
                p = info["p"][k]
                now_e = (cur or {}).get(c)
                if not p[2]:
                    per[c] = [p[0], p[1]]
                    if cur is not None and B.is_own(now_e) and abs(now_e[0] - p[0]) > 1e-9:
                        differs += 1
                    elif cur is not None and not B.is_own(now_e):
                        differs += 1
                elif cur is not None and B.is_own(now_e):
                    per[c] = [now_e[0], now_e[1]]
                    changed = True
                elif p[0] is not None:
                    per[c] = [p[0], p[1]]
            new_pers.append(per)
        if changed:
            restate.append((s, part, old, new_pers, r2))
    return differs, restate


def restate_cmd(desk_id, inputs, ledger, run=None, now=None, before="9999"):
    """24.14 at every run: a month whose filled period now has a return of its own gets a new part 2 marked
    'restated' beside the old one"""
    from qs.backtest_support import read_json
    idx = read_json(inputs.index_path()) or {}
    _d, restate = look_again(ledger, inputs, before)
    out = []
    for s, part, old, new_pers, r2 in restate:
        o_desk = sorted(old["companies"], key=int)
        o_src = old["source_scan"]
        o_lists = ledger.read(o_src, "part1", "lists")
        o_text = ledger.read(o_src, "part1", "random_books")
        o_comp = ledger.read(o_src, "part1", "companies")
        o_groups = {c: o_comp[c]["group"] for c in o_desk}
        o_made = old["source_scan"] == old["month"][0]
        sm, cnt = month_part(o_desk, o_groups, new_pers, o_lists, o_text, o_lists.get("traded") if o_made else None,
                             [idx.get(y) for y in old["periods"]])
        sm.update(source_scan=o_src, month=old["month"], periods=old["periods"])
        stamp = now or LG.now_utc()
        name = "part2-restated-%s" % stamp[:10]
        n = 2
        while os.path.exists(ledger.part_dir(s, name)):
            name = "part2-restated-%s-%d" % (stamp[:10], n)
            n += 1
        lines = {"kind": "restated", "engine": VERSION, "stands_for": os.path.join(s, part), "counts": cnt,
                 "restated": True, "periods": [[y, r2.start(y), r2.end(y)] for y in old["periods"]],
                 "return_files": dict(sorted(r2.read.items()))}
        out.append(ledger.write_part(os.path.join(s, name), {"month": sm}, {}, lines, code_shas(), sha_file(REGISTRY),
                                     _sha_or_none(CHANGES), s, run=run, sealed_at=stamp))
    return out


def no_scan_cmd(desk_id, scan, ledger, inputs, run=None, now=None):
    """24.9: a scan whose part 1 was not sealed in time is never made; its folder says so. Only for a month-end scan
    day of the panel after the desk's first scan"""
    now = now or LG.now_utc()
    if ledger.has(scan):
        raise Refused("part 1 of %s exists already" % scan)
    if scan not in month_end_scans(inputs.grid()):
        raise Refused("not a month-end scan day of the panel")
    if ledger.last_made(scan) is None:
        raise Refused("the desk has not started before this day")
    if LG.in_time(scan, now):
        raise Refused("the time limit has not passed yet")
    return ledger.write_part(os.path.join(scan, "part1"), {}, {}, {"kind": "no scan", "engine": VERSION},
                             code_shas(), sha_file(REGISTRY), _sha_or_none(CHANGES), scan, run=run, sealed_at=now)


# ------------------------------------------------------------------------------------------------- command line
def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    sub = argv[2] if len(argv) > 2 and not argv[2].startswith("--") else None
    desk_id = _arg(argv, "--desk", "hardtech")
    if desk_id not in DESKS:
        print("unknown desk")
        return 2
    root = _arg(argv, "--ledger", os.environ.get("DESK_LEDGER_DIR") or "")
    pw = os.environ.get("DESK_PASSWORD") or ""
    run = os.environ.get("GITHUB_RUN_ID")
    run = run if run and run.isdigit() else None
    try:
        if cmd == "ledger-check":
            # round 2 (re-read SHOULD 6): a missing --ledger folder or a desk without its folder is a problem unless
            # --empty-ok (the workflow passes it only for a first scan on an empty branch); the gap check needs the
            # panel's grid: without it the check fails unless --no-grid is given
            if not root or not os.path.isdir(root):
                print("manifests 0, problems 1\n- the ledger folder does not exist")
                return 1
            if not os.path.isdir(os.path.join(root, desk_id)) and "--empty-ok" not in argv:
                print("manifests 0, problems 1\n- the ledger holds no folder of the desk (an empty or wrong checkout; "
                      "--empty-ok for a first scan)")
                return 1
            probs, n = LG.ledger_check(root, desk_id)
            lg = LG.Ledger(root, desk_id, "")
            if lg.scans():
                try:                                   # gaps against the panel's month-end scan days (S3)
                    newest = lg.scans()[-1]            # days after the newest folder are not yet due
                    grid = Inputs().grid()
                    if not grid:
                        raise LookupError("no panel grid")
                    no1, no2 = gaps(lg, grid, newest)
                    probs += ["month-end scan day without part 1: %s" % d for d in no1]
                    probs += ["month without part 2: %s" % d for d in no2]
                except Exception as ex:  # noqa: BLE001 - no panel grid on this machine
                    if "--no-grid" not in argv:
                        probs.append("gaps not checked: the panel's grid could not be read (%s)" % type(ex).__name__)
                    else:
                        print("gaps not checked (--no-grid)")
            print("manifests %d, problems %d" % (n, len(probs)))
            for p in probs:
                print("- " + p)
            return 1 if probs else 0
        if cmd == "registry-check":
            bad = registry_mismatch(load_registry())
            files = sorted({e["code"]["file"] for e in load_registry()["entries"] if e["id"] in set(bad)}
                           | {b[5:] for b in bad if b.startswith("file ")})
            print("registry entries whose code differs from the file on disk: %d%s" % (
                len([b for b in bad if not b.startswith("file ")]), (" (files: %s)" % ", ".join(files)) if files else ""))
            print("registered code files that differ: %d" % len([b for b in bad if b.startswith("file ")]))
            return 1 if bad else 0
        if cmd == "snapshot":
            with open(_arg(argv, "--out"), "w") as f:
                json.dump(LG.snapshot(root), f)
            return 0
        if cmd == "verify":
            with open(_arg(argv, "--snapshot")) as f:
                gone = LG.verify_append(json.load(f), root)
            print("paths that changed or went away: %d" % len(gone))
            return 1 if gone else 0
        scan = _arg(argv, "--scan")
        if cmd == "in-time":
            ok = LG.in_time(scan, LG.now_utc())
            print("in time" if ok else "the time limit has passed")
            return 0 if ok else 1
        if (cmd in ("seal", "returns", "restate")) and os.environ.get("SCREENER_FIXTURES"):
            print("REFUSED: SCREENER_FIXTURES is set (a test hook): no sealing run reads saved answers")
            return 1
        if cmd == "scan" or (cmd == "seal" and sub == "scan"):
            dry = "--dry" in argv and cmd == "scan"
            tries = [argv[i + 1] for i, a in enumerate(argv) if a == "--earlier-try" and i + 1 < len(argv)]
            ledger = LG.Ledger(root, desk_id, pw) if root and (os.path.isdir(root) or not dry) else None
            if not dry and (ledger is None or not pw):
                print("a scan needs --ledger and DESK_PASSWORD")
                return 2
            _s, lines = scan_cmd(desk_id, scan, Inputs(), ledger, load_registry(), dry=dry, run=run, tries=tries,
                                 first="--first" in argv)
            if dry:
                print("\n".join(status_lines(scan, lines)))
            else:
                print("part 1 written (seq %s)" % lines.get("seq"))
            return 0
        ledger = LG.Ledger(root, desk_id, pw, old=[os.environ.get("DESK_PASSWORD_OLD") or ""])
        if cmd == "returns":
            ms = returns_cmd(desk_id, scan, Inputs(), ledger, run=run)
            print("parts written: %d (restated %d)" % (len(ms), len(ms) - 1))
            return 0
        if cmd == "restate":
            ms = restate_cmd(desk_id, Inputs(), ledger, run=run)
            print("restated parts written: %d" % len(ms))
            return 0
        if cmd == "seal" and sub == "no-scan":
            no_scan_cmd(desk_id, scan, ledger, Inputs(), run=run)
            print("no-scan record written")
            return 0
        if cmd == "seal" and sub == "rekey":
            old = LG.Ledger(root, desk_id, os.environ.get("DESK_PASSWORD_OLD") or "",
                            old=[x for x in (os.environ.get("DESK_PASSWORD_OLDER") or "").split("\n") if x])
            m = old.rekey(pw, datetime.now(timezone.utc).date().isoformat(), run=run, code=code_shas(),
                          registry_sha=sha_file(REGISTRY), changes_sha=_sha_or_none(CHANGES))
            print("files sealed again: %d" % len(m["pairs"]))
            return 0
    except CheckFailed as e:
        print("CHECK FAILED (%s): %s" % (e.check, json.dumps(e.counts, sort_keys=True)))
        return 1
    except (Refused, LookAhead, LG.LedgerError, C.NoScan) as e:
        print("REFUSED: %s" % e)
        return 1
    except Exception as e:  # noqa: BLE001 - the public log gets the class only
        print("ERROR %s" % type(e).__name__)
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
