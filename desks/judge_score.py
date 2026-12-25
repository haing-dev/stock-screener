"""Outcomes of the judgment seats by script (registration 22.17) and the T008 report (23.4 to 23.9); judge-1.0.1.

  resolve_chances(sf, cik, info, scan, today)    p_accel / p_margin outcomes (22.17), with 'pending' / 'unresolved'
  window_returns(rows, start, rf)                six months of returns from a scan day, filled as 24.3 says
  t008_allowed(ledger, today, rf)                the refusal of 23.4
  t008_report(...)                               the report of 23.7, aggregates only, opening with 23.9

Nothing here prints a company, a ticker, a company's score or a company's return. No line is printed for fewer than
20 companies (23.8). Intervals: 2,000 resamples of companies with a seed fixed in the code."""
import gzip
import hashlib
import json
import math
import os
import random
from datetime import date

from . import combine as C
from . import figures as FG
from . import judge as J
from . import packs as PK

VERSION = "judge-1.0.3"
MIN_LINE = 20
BOOT_N, BOOT_SEED = 2000, 20260630
CHANCE_SCANS = 7
N_BOOK, N_RANDOM = 40, 1000
MEM_N, MEM_BOUND = 150, 0.30
# 23.4 in its own words (the lead's addendum to merge round 2): the scoring waits until part 1 of the scan of 2026-12-31
# is sealed "or the day 2027-01-31 has come without it". 24.8 / 24.19 (the scan's own time limit, 2027-01-29) are not
# touched: between the two days the scan can no longer be made and the scoring still waits.
FIRST_SCAN, LATE_DAY = "2026-12-31", "2027-01-31"
OPENING = ("This is a description, not a test. It covers one half-year, in which the sector fell. The companies' "
           "returns moved together, so the intervals are too narrow as a guide to other periods. The briefs grew out "
           "of a pilot on 40 of these companies and on five of these six months; those 40 are shown apart. The report "
           "prints about 60 numbers with an interval; by chance alone about one in ten of such intervals leaves zero "
           "out. A difference between the judge and the figures-only shadow mixes the report text with the model. A "
           "memory check that passes shows no sign of memory in one chance; it does not prove that there is none. A "
           "memory check that fails does not prove memory: a lean to steady companies in a falling market fails it "
           "too. Nothing here moves a weight.")
F_IDS = ("F1", "F2", "F3")       # the weighted composites of section 20; forms and minimum counts: desks/figures.py


SCORING_FILES = ("judge_score.py", "judge.py", "packs.py", "secfacts.py", "figures.py", "combine.py", "members.py",
                 "days.py")         # round 3 (re-read SHOULD 3): every desks file the scoring runs through


def code_sha():
    """the scoring code's identity, kept at the calls and printed at the scoring: sha256 over the sha256 of each file
    of SCORING_FILES, in that order"""
    h = hashlib.sha256()
    here = os.path.dirname(os.path.abspath(__file__))
    for n in SCORING_FILES:
        with open(os.path.join(here, n), "rb") as f:
            h.update(("%s %s\n" % (n, hashlib.sha256(f.read()).hexdigest())).encode())
    return h.hexdigest()


def _d(s):
    return date.fromisoformat(s[:10])


# ----------------------------------------------------------------------------------------- 22.17 business chances
def resolve_chances(sf, cik, info, scan, today):
    """info: the pack's chance lines (q_end, q_growth, accel, margin). The quarter after the pack's newest quarter
    (its end 77 to 105 days later) in accounts filed before a later month-end scan day, at most seven scans on. Each
    chance resolves on its own (check S1): the sales chance when that quarter's growth is on file, the margin chance
    when its operating margin and that of the same quarter a year earlier are.
    -> {"accel": 1/0/None, "margin": 1/0/None, "state": overall, "state_accel": ..., "state_margin": ...}; a state is
    "resolved", "pending", "unresolved" or "not asked"; overall: "not asked" when neither is asked, "pending" when
    an asked one is pending, "resolved" when every asked one is, else "unresolved"."""
    from .secfacts import quarters
    want = [k for k in ("accel", "margin") if info.get(k)]
    got, state = {"accel": None, "margin": None}, {"accel": "not asked", "margin": "not asked"}
    if not want:
        return dict(got, state="not asked", state_accel="not asked", state_margin="not asked")
    e = _d(info["q_end"])
    todo = list(want)
    pending = False
    for k in range(1, CHANCE_SCANS + 1):
        i = J.midx(scan) + k
        u = J.month_end(i)
        last = J.grid_last_month()
        if u is None and (last is None or i > last):
            pending = True                                                   # that month's scan day is not on file yet
            break
        if u is None:
            continue                                                         # 24.9: no scan day in that month
        if u > today:
            pending = True
            break
        sub, cd = sf.company_data(cik, u)
        if cd is None:
            continue
        nxt = [q for q in quarters(sub, cd) if 77 <= (_d(q[0]) - e).days <= 105]
        if not nxt:
            continue
        en, _v, g, om, om0 = nxt[0]
        if "accel" in todo and g is not None and info.get("q_growth") is not None:
            got["accel"] = 1 if g > info["q_growth"] else 0
            todo.remove("accel")
        if "margin" in todo and om is not None and om0 is not None:
            got["margin"] = 1 if om > om0 else 0
            todo.remove("margin")
        if not todo:
            break
    for x in want:
        state[x] = "resolved" if x not in todo else ("pending" if pending else "unresolved")
    sts = [state[x] for x in want]
    overall = "pending" if "pending" in sts else "resolved" if all(v == "resolved" for v in sts) else "unresolved"
    return dict(got, state=overall, state_accel=state["accel"], state_margin=state["margin"])


# ----------------------------------------------------------------------------------------- returns (22.17, 24.2, 24.3)
def period_days(start, end):
    """The panel's scan days (the 15th's included, as the panel names them) from start (included) to end (excluded):
    the days whose return files make the periods (24.2)."""
    return [d for d in J.scan_days() if start <= d < end]


def periods_join(start, end):
    """24.2: the periods from start up to end join when start and end are scan days of the panel's grid; the periods
    are then the grid's days between them, each running from its entry day to the next one's, the last to the entry
    day after `end` (the grid's 'e'). -> (days or None, reason)."""
    g = J.scan_days()
    if start not in g:
        return None, "%s is not a scan day of the panel's grid" % start
    if end not in g:
        return None, "%s is not a scan day of the panel's grid yet" % end
    return period_days(start, end), ""


def read_period(rf, day):
    p = os.path.join(rf, "%s.json.gz" % day)
    if not os.path.exists(p):
        return None
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return json.load(f)


def size_groups(rows):
    """17.1: groups of 8 from the top (rows in order of market value, largest first, equal: lower SEC number);
    1 to 3 left join the last group of 8, 4 to 7 left are a group; fewer than 8 companies are one group."""
    n = len(rows)
    out = {}
    if n < 8:
        return {r["cik"]: 0 for r in rows}
    full, rest = divmod(n, 8)
    for i, r in enumerate(rows):
        g = i // 8
        if rest and rest <= 3 and g >= full:
            g = full - 1
        out[r["cik"]] = g
    return out


def window_returns(rows, start, rf, months=6):
    """A company's return over the six months that start at `start` (22.17): the product of (1 + period return)
    over the periods from `start` to the sixth month-end scan day after it, minus 1. A period without a return of the
    company's own (none on file, or the -30% stand-in marked 'haircut') takes the mean of the own returns of the
    other companies of its size group at `start`, else of all the desk's companies (24.3).
    -> (returns {cik: r} or None when the periods are not all on file, counts)."""
    end = J.month_end(J.midx(start) + months)
    if end is None:
        return None, {"periods": 0, "missing": "the month-end scan day %d months on" % months}
    days, why = periods_join(start, end)
    if days is None:
        return None, {"periods": 0, "missing": why}
    groups = size_groups(rows)
    ciks = [r["cik"] for r in rows]
    per = []
    for d in days:
        f = read_period(rf, d)
        if f is None:
            return None, {"periods": len(days), "missing": d}
        per.append(f)
    acc = {c: 1.0 for c in ciks}
    filled = set()
    for f in per:
        own = {}
        for c in ciks:
            v = f.get(c)
            if v is not None and v[0] is not None and (len(v) < 2 or v[1] != "haircut"):
                own[c] = float(v[0])
        allm = sum(own.values()) / len(own) if own else 0.0
        for c in ciks:
            if c in own:
                acc[c] *= 1 + own[c]
                continue
            mates = [own[x] for x in ciks if groups[x] == groups[c] and x != c and x in own]
            acc[c] *= 1 + (sum(mates) / len(mates) if mates else allm)
            filled.add(c)
    return {c: v - 1 for c, v in acc.items()}, {"periods": len(days), "filled": len(filled), "end": end}


def median(v):
    v = sorted(v)
    n = len(v)
    return None if not n else (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0)


def excess(rows, ret):
    """23.5: a company's return minus the mean return of the companies of its size group (groups of the stand)."""
    g = size_groups(rows)
    by = {}
    for c, v in ret.items():
        by.setdefault(g[c], []).append(v)
    return {c: v - sum(by[g[c]]) / len(by[g[c]]) for c, v in ret.items()}


# ----------------------------------------------------------------------------------------- refusal (23.4)
def t008_allowed(ledger, today, rf, rows):
    """Scores only when part 1 of the desk's 2026-12-31 scan is sealed (on branch desk-record: a checkout of it at
    `ledger`; sealed = its manifest is there) or LATE_DAY has come, and the twelve return periods of the window are
    on file and join on the panel's grid (24.2)."""
    sealed = bool(ledger) and os.path.exists(os.path.join(ledger, J.DESK, FIRST_SCAN, "part1", "manifest.json"))
    if not sealed and today < LATE_DAY:
        return False, "part 1 of the scan of %s is not sealed and %s has not come" % (FIRST_SCAN, LATE_DAY)
    days, why = periods_join(J.T008_STAND, FIRST_SCAN)
    if days is None:
        return False, "the return periods of the window do not join (24.2): " + why
    miss = [d for d in days if not os.path.exists(os.path.join(rf, "%s.json.gz" % d))]
    if len(days) != 12 or miss:
        return False, "the return periods of the window are not all on file (%d of %d)" % (len(days) - len(miss), len(days))
    return True, ""


# ----------------------------------------------------------------------------------------- section 6 at the stand
def level_x(vals):
    """{cik: x} for the companies with a value: section 6's level x (desks/combine.py rank_x, the engine's one
    implementation): ranks with ties at the mean rank, r = (rank-1)/(n-1), x = 2r - 1; fewer than two values or all
    equal: 0."""
    ks = [c for c, v in vals.items() if v is not None]
    return C.rank_x(vals, ks)


def computable(vals, rows, full):
    """22.15: 80% of the companies with a full pack (or of all, for a signal over all companies) have a value, and
    in each size half at least half of the companies."""
    base = [r["cik"] for r in rows if r["cik"] in full] if full is not None else [r["cik"] for r in rows]
    have = sum(1 for c in base if vals.get(c) is not None)
    if not base or have < 0.8 * len(base):
        return False
    for half in PK.halves(rows):
        if half and sum(1 for c in half if vals.get(c) is not None) < 0.5 * len(half):
            return False
    return True


def family(signals, rows, full):
    """signals: {name: ({cik: value or None}, over_full: bool)}. -> ({cik: family score} or None, computable names)."""
    xs, ok = [], []
    for name, (vals, over_full) in sorted(signals.items()):
        if computable(vals, rows, full if over_full else None):
            x = level_x(vals)
            xs.append({r["cik"]: x.get(r["cik"], 0.0) for r in rows})
            ok.append(name)
    if not xs:
        return None, ok
    return {r["cik"]: sum(x[r["cik"]] for x in xs) / len(xs) for r in rows}, ok


def seat_signals(outs, seat, full, judge_form):
    """The six (or seven) level signals of a seat's outputs: four scores (void scores count as no value), p_accel,
    p_margin; for the judge's family also J7 (the name-only shadow's p_beat, over every company)."""
    sig = {}
    for k in ("dominance", "pricing", "management", "cycle"):
        sig[k] = ({c: o["scores"][k] for c, o in outs.get(seat, {}).items()}, True)
    for k in ("p_accel", "p_margin"):
        sig[k] = ({c: o[k] for c, o in outs.get(seat, {}).items()}, True)
    if judge_form:
        sig["J7"] = ({c: o["p_beat"] for c, o in outs.get("name", {}).items()}, False)
    return sig


def t008_outputs(store, packs, seats, desk=J.DESK):
    """The valid outputs of T008 per seat for each company's pack at the stand, viewed as outputs_in_use views
    (void scores as None; the name-only seats' scores and chances only for companies with a full pack, 22.16)."""
    recs = [r for r in store.outputs(desk, "t008", J.T008_STAND) if r["valid"]]
    out = {s: {} for s in seats}
    for s in seats:
        kind = J.SEATS[s]["pack"]
        for c, p in packs.items():
            sh = p["sha"].get(kind)
            mine = [r for r in recs if r["seat"] == s and r["cik"] == c and r["pack_sha"] == sh]
            if not sh or not mine:
                continue
            r = max(mine, key=lambda r: r["ended"])
            v = J.output_view(r, 1, bool(p["sha"]["full"]), "name" if s in ("name", "name_judge") else s)
            out[s][c] = v
    return out


# ----------------------------------------------------------------------------------------- figure composites (20)
def composites(rows, sf, stand):
    """Section 20.5 and 20.6 at the stand, by the engine's code (desks/figures.py: company_forms, composites) on the
    accounts of this module's SEC cache, then section 6's x of each composite (missing 0). -> {F1: {cik: x}, ...}."""
    FG.check_engine()
    desk = [r["cik"] for r in rows]
    forms = {f: {} for f in FG.FORMS}
    for r in rows:
        _sub, cd = sf.company_data(r["cik"], stand)
        for f, v in FG.company_forms(cd, r, stand).items():
            forms[f][r["cik"]] = v
    vals, _xs = FG.composites(forms, desk)
    return {f: C.rank_x(vals[f], desk) for f in F_IDS}


def residuals(y, X):
    """Least squares of y on X (with an intercept); -> residuals. Pure Python normal equations."""
    n = len(y)
    A = [[1.0] + list(x) for x in X]
    p = len(A[0])
    M = [[sum(A[i][a] * A[i][b] for i in range(n)) for b in range(p)] for a in range(p)]
    v = [sum(A[i][a] * y[i] for i in range(n)) for a in range(p)]
    for c in range(p):                                     # Gauss-Jordan with partial pivoting
        piv = max(range(c, p), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-12:
            continue
        M[c], M[piv] = M[piv], M[c]
        v[c], v[piv] = v[piv], v[c]
        for r in range(p):
            if r != c and M[c][c]:
                f = M[r][c] / M[c][c]
                M[r] = [M[r][k] - f * M[c][k] for k in range(p)]
                v[r] -= f * v[c]
    beta = [v[c] / M[c][c] if abs(M[c][c]) > 1e-12 else 0.0 for c in range(p)]
    return [y[i] - sum(beta[k] * A[i][k] for k in range(p)) for i in range(n)]


def partial_rank(a, b, X):
    ra, rb = J.ranks_of(a), J.ranks_of(b)
    RX = [J.ranks_of([x[k] for x in X]) for k in range(len(X[0]))] if X else []
    Xr = [[RX[k][i] for k in range(len(RX))] for i in range(len(a))]
    return J.corr(residuals(ra, Xr), residuals(rb, Xr))


# ----------------------------------------------------------------------------------------- lines with intervals
def boot(fn, n, seed=BOOT_SEED):
    rnd = random.Random(seed)
    vals = []
    for _ in range(BOOT_N):
        ix = [rnd.randrange(n) for _ in range(n)]
        v = fn(ix)
        if v is not None:
            vals.append(v)
    return J.interval(vals)


def f2(x):
    return "n/a" if x is None else "%+.2f" % x


def corr_line(label, a, b, X=None):
    """A rank correlation with its interval and n; nothing for fewer than 20 companies. With X (rows of the three
    composites, aligned with a and b) the correlation is taken after a straight-line fit on ranks, and the resamples
    carry X along."""
    n = len(a)
    if n < MIN_LINE:
        return "%s: fewer than %d companies" % (label, MIN_LINE)
    if X is None:
        v = J.spear(a, b)
        lo, hi = boot(lambda ix: J.spear([a[i] for i in ix], [b[i] for i in ix]), n)
    else:
        v = partial_rank(a, b, X)
        lo, hi = boot(lambda ix: partial_rank([a[i] for i in ix], [b[i] for i in ix], [X[i] for i in ix]), n)
    return "%s: n %d, rank correlation %s [%s, %s]" % (label, n, f2(v), f2(lo), f2(hi))


def brier(p, y):
    return sum((a - b) ** 2 for a, b in zip(p, y)) / len(p)


def chance_line(label, p, y):
    n = len(p)
    if n < MIN_LINE:
        return "%s: asked and resolved %d (fewer than %d)" % (label, n, MIN_LINE)
    rate = sum(y) / n
    v = J.spear(p, y)
    lo, hi = boot(lambda ix: J.spear([p[i] for i in ix], [y[i] for i in ix]), n)
    return "%s: asked and resolved %d, happened %.2f, rank correlation %s [%s, %s], Brier %.3f (constant %.3f)" % (
        label, n, rate, f2(v), f2(lo), f2(hi), brier(p, y), brier([rate] * n, y))


def diff_line(label, p1, p2, y):
    """judge minus figures-only shadow over the companies both have: rank correlation and Brier differences."""
    n = len(y)
    if n < MIN_LINE:
        return "%s: fewer than %d companies" % (label, MIN_LINE)

    def dc(ix):
        a, b = J.spear([p1[i] for i in ix], [y[i] for i in ix]), J.spear([p2[i] for i in ix], [y[i] for i in ix])
        return None if a is None or b is None else a - b

    def db(ix):
        return brier([p1[i] for i in ix], [y[i] for i in ix]) - brier([p2[i] for i in ix], [y[i] for i in ix])
    al = list(range(n))
    lo, hi = boot(dc, n)
    lo2, hi2 = boot(db, n)
    return "%s: n %d, rank correlation difference %s [%s, %s], Brier difference %+.3f [%s, %s]" % (
        label, n, f2(dc(al)), f2(lo), f2(hi), db(al), "%+.3f" % lo2 if lo2 is not None else "n/a",
        "%+.3f" % hi2 if hi2 is not None else "n/a")


def random_number(desk, k, cik):
    return int(hashlib.sha256(("desk-random-book|%s|%d|%d" % (desk, k, int(cik))).encode("ascii")).hexdigest()[:16], 16)


def plain_book(score, rows):
    """17.4: the N companies with the highest family score at equal weight; equal: larger company, lower number."""
    pos = {r["cik"]: i for i, r in enumerate(rows)}
    return sorted(score, key=lambda c: (-score[c], pos[c]))[:N_BOOK]


def book_line(label, book, exc, pool, desk=J.DESK):
    """Mean excess of a plain book and its place among 1,000 random books of 40 of the companies with a return
    (book k = the 40 with the highest numbers of 24.15)."""
    b = [c for c in book if c in exc]
    if len(pool) < MIN_LINE or len(b) < MIN_LINE:
        return "%s: fewer than %d companies" % (label, MIN_LINE)
    m = sum(exc[c] for c in b) / len(b)
    below = ties = 0
    for k in range(1, N_RANDOM + 1):
        rb = sorted(pool, key=lambda c: (-random_number(desk, k, c), int(c)))[:N_BOOK]
        mr = sum(exc[c] for c in rb) / len(rb)
        below += mr < m
        ties += mr == m
    return "%s: n %d, mean excess %+.4f, place among %d random books %.3f" % (
        label, len(b), m, N_RANDOM, (below + 0.5 * ties) / N_RANDOM)


# ----------------------------------------------------------------------------------------- the report (23.7)
def t008_report(store, sf, rows, rf, today, ledger=None, pilot_ciks=(), desk=J.DESK, repeat=None):
    """-> list of lines (aggregates only). Refuses as 23.4 says; made once (a repeat needs a reason, kept)."""
    ok, why = t008_allowed(ledger, today, rf, rows)
    if not ok:
        raise SystemExit("T008 is not scored yet: " + why)
    pk = store.read("%s/t008/%s/packs.bin" % (desk, J.T008_STAND))
    if sorted(str(r["cik"]) for r in rows) != sorted(str(x["cik"]) for x in pk["rows"]):
        raise SystemExit("T008 is not scored: the desk formed now differs from the desk sealed with the packs (S9)")
    runs = [n for n in store.listdir("%s/t008/score" % desk) if n.endswith(".bin")]
    if runs and not repeat:
        raise SystemExit("T008 has been scored once; a repeat after a fault needs --repeat REASON (it is logged)")
    started = J.iso(J.utc_now())
    stand = J.T008_STAND
    packs = pk["packs"]
    full = {c for c, p in packs.items() if p["sha"]["full"]}
    seats = ("judge", "second", "figures", "name", "name_judge")
    outs = t008_outputs(store, packs, seats, desk)
    ret, rc = window_returns(rows, stand, rf)
    if ret is None:
        raise SystemExit("the return periods do not join")
    exc = excess(rows, ret)
    med = median(list(ret.values()))
    above = {c: 1 if v > med else 0 for c, v in ret.items()}
    pilot = set(pilot_ciks)
    rel_code = "%s/t008/%s/scoring_code.bin" % (desk, stand)
    then = store.read(rel_code)["code_sha"] if store.exists(rel_code) else None
    same = ("not recorded at the calls" if then is None else "same as at the calls" if then == code_sha()
            else "CHANGED since the calls (then %s)" % then)
    L = [OPENING, "", "# T008, the clean-window test (%s; scoring code sha256 %s: %s)" % (VERSION, code_sha(), same), "",
         "stand %s; desk %d companies, %d with a full pack; periods %d (joined on the panel's grid, 24.2), companies with a "
         "filled period %d" % (
             stand, len(rows), len(full), rc["periods"], rc["filled"])]
    tagged = []                               # (models, line)

    def add(models, line):
        tagged.append((frozenset(models), line))

    # a. runs
    recs = store.outputs(desk, "t008", stand)
    sc = J.seat_counts(recs)
    for seat in J.T008_ORDER:
        s = sc.get(seat)
        if not s:
            continue
        vr = [r for r in recs if r["seat"] == seat and r["valid"]]
        nsc = sum(1 for r in vr for k in J.ai.SCORES)
        n3 = sum(1 for r in vr for k in J.ai.SCORES if r["reply"]["scores"][k] == 3)
        chs = [r["reply"][k] for r in vr for k in ("p_accel", "p_margin", "p_beat") if r["reply"].get(k) is not None]
        mins = sum((r.get("seconds") or 0) for r in recs if r["seat"] == seat) / 60.0
        add({J.SEATS[seat]["model"]}, "a. %s: calls %d, valid at the first try %d, after a repeat %d, invalid %s; quotes "
            "found %d of %d; outside not none %d; scores equal to 3 %.2f; chances equal to 0.5 %.2f; tokens in %d, out "
            "%d; minutes %.1f" % (seat, s["calls"], s["valid_first"], s["valid_repeat"],
                                  ", ".join("%s %d" % kv for kv in sorted(s["invalid"].items())) or "0",
                                  s["quotes_found"], s["quotes_checked"], s["outside"], n3 / nsc if nsc else 0,
                                  sum(1 for x in chs if x == 0.5) / len(chs) if chs else 0, s["tok_in"], s["tok_out"], mins))
    pr = "%s/rehearsal/%s/date_probe.bin" % (desk, J.REHEARSAL_STAND)
    L.append("a. date probe of the rehearsal: %s" % (J.date_probe_text(store.read(pr)) if store.exists(pr) else "not made"))

    # b. agreement
    def tot(o):
        return sum(o["scores_replied"][k] for k in J.ai.SCORES)
    for other in ("second", "figures"):
        ks = sorted(c for c in outs["judge"] if c in outs[other])
        add({J.OPUS, J.SONNET}, corr_line("b. four-score total, judge against %s" % other,
                                          [tot(outs["judge"][c]) for c in ks], [tot(outs[other][c]) for c in ks]))

    # c. business chances
    res = {c: resolve_chances(sf, c, packs[c]["info"], stand, today) for c in packs}
    for part, sel in (("all", None), ("pilot 40", pilot), ("others", "rest")):
        for seat in seats:
            for key, ok_k in (("p_accel", "accel"), ("p_margin", "margin")):
                ks = [c for c, o in outs[seat].items() if o.get(key) is not None and res[c][ok_k] is not None
                      and _in(c, sel, pilot)]
                add({J.SEATS[seat]["model"]}, chance_line("c. [%s] %s %s" % (part, seat, key),
                                                          [outs[seat][c][key] for c in ks], [res[c][ok_k] for c in ks]))
        for key, ok_k in (("p_accel", "accel"), ("p_margin", "margin")):
            ks = [c for c in outs["judge"] if c in outs["figures"] and outs["judge"][c].get(key) is not None
                  and outs["figures"][c].get(key) is not None and res[c][ok_k] is not None and _in(c, sel, pilot)]
            add({J.OPUS, J.SONNET}, diff_line("c. [%s] judge minus figures-only %s" % (part, key),
                                              [outs["judge"][c][key] for c in ks], [outs["figures"][c][key] for c in ks],
                                              [res[c][ok_k] for c in ks]))

    # d. stock returns
    jfam, jok = family(seat_signals(outs, "judge", full, True), rows, full)
    comp = composites(rows, sf, stand)
    shadows = {}
    for s in ("figures", "name"):
        shadows[s], _ok = family(seat_signals(outs, s, full, False), rows, full)
    L.append("d. J signals that can be computed at the stand: %s" % (", ".join(jok) or "none"))
    for part, sel in (("all", None), ("pilot 40", pilot), ("others", "rest")):
        ks = [c for c in sorted(exc) if c in full and _in(c, sel, pilot)]
        if jfam is not None:
            add({J.OPUS, J.SONNET}, corr_line("d. [%s] J family score against the excess" % part,
                                              [jfam[c] for c in ks], [exc[c] for c in ks]))
            X = [[comp[f][c] for f in ("F1", "F2", "F3")] for c in ks]
            add({J.OPUS, J.SONNET}, corr_line("d. [%s] the same after the figure composites are taken out" % part,
                                              [jfam[c] for c in ks], [exc[c] for c in ks],
                                              X=X))
        for s, fam in shadows.items():
            if fam is not None:
                add({J.SONNET}, corr_line("d. [%s] %s shadow's score against the excess" % (part, s),
                                          [fam[c] for c in ks], [exc[c] for c in ks]))
        kb = [c for c in ks if c in outs["judge"]]
        add({J.OPUS}, corr_line("d. [%s] judge's p_beat against return above the median" % part,
                                [outs["judge"][c]["p_beat"] for c in kb], [above[c] for c in kb]))

    # e. plain books
    pool = sorted(exc)
    for label, fam, models in (("J family", jfam, {J.OPUS, J.SONNET}), ("figures shadow", shadows.get("figures"), {J.SONNET}),
                               ("name shadow", shadows.get("name"), {J.SONNET})):
        if fam is None or len({round(v, 12) for v in fam.values()}) < 2:
            add(models, "e. %s: no plain book (cannot be computed or no spread)" % label)
            continue
        add(models, book_line("e. %s plain book" % label, plain_book({c: fam[c] for c in pool}, rows), exc, pool, desk))

    # f. decoys
    rds = J.decoy_readings(store, desk, "t008", at=(J.T008_DECOYS,))
    add({J.OPUS}, ("f. " + J.reading_line(rds[0])) if rds else "f. decoys: fewer than 20 valid decoy outputs, no reading")

    # 23.6 memory check
    passed = {}
    L.append("")
    L.append("## Memory check (23.6)")
    for model, seat in ((J.OPUS, "name_judge"), (J.SONNET, "name")):
        ks = sorted(c for c in outs[seat] if c in ret and outs[seat][c].get("p_beat") is not None)
        line, ok_m = memory_line(model, [outs[seat][c]["p_beat"] for c in ks], [ret[c] for c in ks])
        passed[model] = ok_m
        L.append(line)
    L.append("")
    L.append("## Lines")
    L += [ln for m, ln in tagged if all(passed.get(x) for x in m)]
    aside = [ln for m, ln in tagged if not all(passed.get(x) for x in m)]
    if aside:
        L += ["", "## set aside"] + aside
    # 23.4 "made once": the record is written only now, with the report, after everything is computed (round 3,
    # re-read SHOULD 5); a failure before this point writes nothing and returns no line
    store.write("%s/t008/score/run_%02d.bin" % (desk, len(runs) + 1),
                {"started": started, "ended": J.iso(J.utc_now()), "repeat_reason": repeat, "code_sha": code_sha(),
                 "report": L})
    return L


def memory_line(model, a, b):
    """23.6 for one model: name-only p_beat (a) against the return (b). No correlation is printed for fewer than 20
    companies (23.8, check S2); the check then fails (it needs 150). -> (line, passes)."""
    n = len(a)
    if n < MIN_LINE:
        return ("memory check %s (name-only p_beat against the return): fewer than %d companies: FAILS" % (
            model, MIN_LINE), False)
    v = J.spear(a, b)
    lo, hi = boot(lambda ix: J.spear([a[i] for i in ix], [b[i] for i in ix]), n)
    ok_m = (n >= MEM_N and lo is not None and lo <= 0 <= hi and lo >= -MEM_BOUND and hi <= MEM_BOUND)
    return ("memory check %s (name-only p_beat against the return): n %d, rank correlation %s [%s, %s]: %s" % (
        model, n, f2(v), f2(lo), f2(hi), "passes" if ok_m else "FAILS"), ok_m)


def _in(c, sel, pilot):
    if sel is None:
        return True
    if sel == "rest":
        return c not in pilot
    return c in sel


def pilot_ciks(path, rows):
    """The pilot's 40 companies (docs/research/equity/newsys/pilot/set.json: tickers), as SEC numbers of the desk at
    the stand. Never printed."""
    if not path or not os.path.exists(path):
        return set()
    tks = {s.get("ticker") for s in json.load(open(path))}
    return {r["cik"] for r in rows if r.get("tk") in tks}
