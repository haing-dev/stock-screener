"""Portfolios, comparison lists and months of the desks (SYSTEM_REGISTRATION_v1.md section 7, 17.1, 17.2, 17.4,
17.5, 18.2, 18.3, 24.1-24.4, 24.15-24.17). Pure functions: the files are read by desks/engine_cli.py.

  size_groups(desk, mc)                17.1: groups of 8 from the top by market value (ties: lower SEC number first)
  book_n(n)                            section 7: N = 40, a quarter of the desk (rounded) under 160 companies
  rule(prev, score, mc, vol, N)        section 7: keep and fill, weights by max(score, 0.05) / volatility, 5% cap
  plain(z, mc, N)                      17.4: the N highest at equal weight
  rnum(desk, k, c)                     24.15: the random book's number of a company
  random_books(...)                    18.2: the 1,000 random books, as weights written with 10 digits (24.16)
  books_text / parse_text              24.16: the sealed text of the random books and its reading
  volatility(desk, months)             24.4: own volatility, the desk's median, the floor
  month(desk, groups, periods)         24.2, 24.3: a company's month from its periods, with the fill
  matched(w, R, groups)                17.2: the list's return, its size-matched line and the excess
  traded(prev, w)                      17.4, 24.17: the sum of the absolute changes in weight (first set: its whole value)
"""
import hashlib
from functools import lru_cache

VERSION = "book-1.0.0"
K = 1000                     # random books (section 7, 18.2)
CAP = 0.05                   # 5% a name
SCORE_FLOOR = 0.05           # weight in proportion to max(score, 0.05)
COST = 0.001                 # 0.10% of traded value each way
GROUP = 8                    # size groups of 8 (17.1)
N_FULL, N_DESK = 40, 160
VOL_MONTHS, VOL_MIN = 12, 6
DIGITS = 10                  # weights in the random books' text (24.16)


def _k(c):
    return int(c)


# ------------------------------------------------------------------------------------------------- size groups
def size_order(desk, mc):
    """largest first; equal values: the lower SEC company number first (17.1)"""
    return sorted(desk, key=lambda c: (-(mc[c]), _k(c)))


def size_groups(desk, mc):
    """{company: group number from 1}; 1-3 left at the end join the last group, 4-7 are a group"""
    o = size_order(desk, mc)
    n = len(o)
    full, rest = divmod(n, GROUP)
    out = {}
    for i, c in enumerate(o):
        g = i // GROUP + 1
        if full and rest and rest <= 3 and g > full:
            g = full
        out[c] = g
    return out


def halves(desk, mc):
    """22.15: the larger half takes the odd company; in the order of 17.1"""
    o = size_order(desk, mc)
    h = (len(o) + 1) // 2
    return o[:h], o[h:]


# ------------------------------------------------------------------------------------------------- the rule
def book_n(n):
    if n >= N_DESK:
        return N_FULL
    return int(n / 4.0 + 0.5)


def order(desk, score, mc):
    """section 6's tie rule: the larger company first (then the lower SEC number)"""
    return sorted(desk, key=lambda c: (-score[c], -(mc.get(c) or 0), _k(c)))


def keep_fill(prev, ordered, N):
    """section 7: a held name stays while its rank is 2N or better; the freed places go to the best-ranked names
    not held, until the book has N names again. prev: names held (None at the first scan)."""
    rank = {c: i + 1 for i, c in enumerate(ordered)}
    if not prev:
        return ordered[:N]
    keep = sorted((c for c in prev if c in rank and rank[c] <= 2 * N), key=lambda c: rank[c])[:N]
    held = set(keep)
    for c in ordered:
        if len(keep) >= N:
            break
        if c not in held:
            keep.append(c)
            held.add(c)
    return keep


def cap_weights(w, cap=CAP):
    """5% cap a name, the excess shared out pro rata among the names under the cap; no cash. When N x cap < 1
    the cap cannot hold and is not applied."""
    if not w or len(w) * cap < 1 - 1e-12:
        return dict(w)
    w = dict(w)
    fixed = set()
    while True:
        over = [c for c in w if c not in fixed and w[c] > cap + 1e-15]
        if not over:
            return w
        for c in over:
            fixed.add(c)
            w[c] = cap
        free = [c for c in w if c not in fixed]
        left = 1.0 - cap * len(fixed)
        tot = sum(w[c] for c in free)
        if not free or tot <= 0:
            return w
        for c in free:
            w[c] = w[c] * left / tot


def weigh(names, score, vol):
    raw = {c: max(score[c], SCORE_FLOOR) / vol[c] for c in names}
    tot = sum(raw.values())
    return cap_weights({c: v / tot for c, v in raw.items()})


def rule(prev, score, mc, vol, N, desk=None):
    """section 7 on any score: {company: weight}"""
    desk = list(desk if desk is not None else score)
    names = keep_fill(prev, order(desk, score, mc), N)
    return weigh(names, score, vol)


def plain(z, mc, N):
    """17.4: the N companies with the highest standardised family score, equal weight; None without a score"""
    if z is None:
        return None
    names = order(list(z), z, mc)[:N]
    return {c: 1.0 / len(names) for c in names} if names else None


# ------------------------------------------------------------------------------------------------- random books
@lru_cache(maxsize=None)
def _rnum(desk_id, k, c):
    """24.15: first 16 hex digits of sha256("desk-random-book|" + desk + "|" + k + "|" + c), first digit most"""
    t = "desk-random-book|%s|%d|%d" % (desk_id, k, c)
    return int(hashlib.sha256(t.encode("ascii")).hexdigest()[:16], 16)


def rnum(desk_id, k, c):
    """24.15 (a pure function of desk, k and company, kept in memory once computed)"""
    return _rnum(desk_id, int(k), int(c))


def deal(groups, score, desk_id, k):
    """18.2: inside each size group the group's real scores are handed out again by the book's numbers: the highest
    score to the company with the highest number (equal numbers: the lower SEC number counts as the higher)"""
    by = {}
    for c, g in groups.items():
        by.setdefault(g, []).append(c)
    out = {}
    for g, cs in by.items():
        sc = sorted((score[c] for c in cs), reverse=True)
        who = sorted(cs, key=lambda c: (-rnum(desk_id, k, c), _k(c)))
        for c, s in zip(who, sc):
            out[c] = s
    return out


def written(w):
    """the weights as the text writes them (24.16): exactly 10 digits after the point"""
    return {c: float("%.*f" % (DIGITS, v)) for c, v in w.items()}


def random_books(desk_id, desk, groups, score, mc, vol, N, prev):
    """[weights of book k for k = 1..K], each as written. prev: [holdings of book k at the last scan made] or None"""
    out = []
    for k in range(1, K + 1):
        s = deal(groups, score, desk_id, k)
        p = prev[k - 1] if prev else None
        out.append(written(rule(p, s, mc, vol, N, desk)))
    return out


def books_text(books):
    """24.16: line k = k|cik:weight,... in rising order of SEC number, weights with 10 digits, line feed at the end"""
    L = []
    for k, w in enumerate(books, 1):
        L.append("%d|%s\n" % (k, ",".join("%d:%.*f" % (_k(c), DIGITS, w[c]) for c in sorted(w, key=_k))))
    return "".join(L)


def parse_text(text):
    """[{company: weight}] read from the sealed text (the weights used: 24.16)"""
    out = []
    for i, line in enumerate(text.split("\n")[:-1], 1):
        k, rest = line.split("|", 1)
        if int(k) != i:
            raise ValueError("random books text: line %d holds book %s" % (i, k))
        w = {}
        for part in rest.split(","):
            if part:
                c, v = part.split(":")
                w[str(int(c))] = float(v)
        out.append(w)
    return out


def text_sha(text):
    return hashlib.sha256(text.encode("ascii")).hexdigest()


# ------------------------------------------------------------------------------------------------- volatility
def volatility(desk, months):
    """24.4. months: up to 12 dicts {company: monthly return of its own} for the months that ended at the twelve
    month-end scans before the scan. Returns ({company: [volatility used, months, 'own'|'median'|'floor'|'none']},
    {'12': n, '6-11': n, 'under 6': n})."""
    own, n = {}, {}
    for c in desk:
        rs = [m[c] for m in months[-VOL_MONTHS:] if m.get(c) is not None]
        n[c] = len(rs)
        if len(rs) >= VOL_MIN:
            mu = sum(rs) / len(rs)
            own[c] = (sum((r - mu) ** 2 for r in rs) / (len(rs) - 1)) ** 0.5
    counts = {"12": sum(1 for c in desk if n[c] >= 12), "6-11": sum(1 for c in desk if 6 <= n[c] < 12),
              "under 6": sum(1 for c in desk if n[c] < 6)}
    vs = sorted(own.values())
    if not vs:
        return {c: [1.0, n[c], "none"] for c in desk}, counts
    m = len(vs)
    med = vs[m // 2] if m % 2 else (vs[m // 2 - 1] + vs[m // 2]) / 2.0
    out = {}
    for c in desk:
        if c in own:
            out[c] = [own[c], n[c], "own"] if own[c] >= med / 2.0 else [med / 2.0, n[c], "floor"]
        else:
            out[c] = [med, n[c], "median"]
    return out, counts


# ------------------------------------------------------------------------------------------------- months
def is_own(entry):
    """24.3: a return of the company's own (a return at the last price counts; the 'haircut' stand-in does not)"""
    return bool(entry) and entry[0] is not None and entry[1] != "haircut"


def month(desk, groups, periods):
    """24.2, 24.3. periods: [{company: [return, how]}] in order. Returns {company: {'p': [[file return, file mark,
    filled, return used]], 'R': month return}}. Raises when no desk company has a return of its own in a period."""
    out = {c: {"p": [], "R": None} for c in desk}
    by = {}
    for c in desk:
        by.setdefault(groups[c], []).append(c)
    for per in periods:
        own = {c: per[c][0] for c in desk if is_own(per.get(c))}
        if not own:
            raise ValueError("a period without any return of the desk's own")
        alld = sum(own.values()) / len(own)
        for c in desk:
            e = per.get(c)
            if c in own:
                out[c]["p"].append([e[0], e[1], False, own[c]])
                continue
            oth = [own[d] for d in by[groups[c]] if d != c and d in own]
            f = sum(oth) / len(oth) if oth else alld
            out[c]["p"].append([e[0] if e else None, e[1] if e else None, True, f])
    for c in desk:
        g = 1.0
        for p in out[c]["p"]:
            g *= 1.0 + p[3]
        out[c]["R"] = g - 1.0
    return out


def own_month(periods, c):
    """a company's monthly return of its own (every period own), or None (24.4)"""
    g = 1.0
    for per in periods:
        e = per.get(c)
        if not is_own(e):
            return None
        g *= 1.0 + e[0]
    return g - 1.0


def matched(w, R, groups):
    """17.2: (return, size-matched line, excess) of a list with weights w"""
    if not w:
        return None
    by = {}
    for c, g in groups.items():
        by.setdefault(g, []).append(c)
    gm = {g: sum(R[c] for c in cs) / len(cs) for g, cs in by.items()}
    ret = sum(v * R[c] for c, v in w.items())
    share = {}
    for c, v in w.items():
        share[groups[c]] = share.get(groups[c], 0.0) + v
    line = sum(s * gm[g] for g, s in share.items())
    return ret, line, ret - line


def plain_return(w, R):
    return sum(v * R[c] for c, v in w.items()) if w else None


def traded(prev, w):
    """17.4 / 24.17: sum of the absolute change in weight; a first set trades its whole value once"""
    if w is None:
        return None
    if prev is None:
        return sum(w.values())
    return sum(abs(w.get(c, 0.0) - prev.get(c, 0.0)) for c in set(w) | set(prev))
