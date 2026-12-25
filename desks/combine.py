"""The combiner of the desks (SYSTEM_REGISTRATION_v1.md section 6, with 16.4 for counts, 20.5-20.7 for ranks and
equal values, and section 5 / 19 / 21.7 / 22.15 for what passes on when a signal cannot be computed).

Pure functions on invented or real numbers; no file is read here. Everything a scan needs from this module:
  rank_x(values, desk)          a level signal's x: ranked among the companies with a value, ties at the mean rank
  count_x(values, desk)         a count's x: every desk company has a value (missing = 0), ties at the mean rank
  event_x(values, desk)         an event's x: its value (1 while it runs, else 0)
  standardise(score)            mean off, divided by the standard deviation (divisor n), cut at -3 and +3
  combine(...)                  x of every signal, family scores, standardised scores, weights in force, what was
                                passed on, the combined score and the order of the desk (tie rule of section 6)
"""
VERSION = "combine-1.0.0"
FAMILIES = ("P", "F", "J", "S")
START = {"P": 40, "F": 40, "J": 10, "S": 10}        # section 19: purchases 40 (all on P1n), figures 40, J 10, S 10
CUT = 3.0


class NoScan(Exception):
    """24.6: without the figures family there is no scan"""


def _key(c):
    return int(c)


def mean_ranks(pairs):
    """[(value, company)] -> {company: rank}, ranks 1..n from the lowest value, equal values at the mean rank"""
    s = sorted(pairs, key=lambda p: p[0])
    out, i, n = {}, 0, len(s)
    while i < n:
        j = i
        while j + 1 < n and s[j + 1][0] == s[i][0]:
            j += 1
        r = (i + 1 + j + 1) / 2.0
        for k in range(i, j + 1):
            out[s[k][1]] = r
        i = j + 1
    return out


def _x_from(pairs, desk):
    n = len(pairs)
    x = {c: 0.0 for c in desk}
    if n < 2 or len({v for v, _c in pairs}) < 2:
        return x
    for c, r in mean_ranks(pairs).items():
        x[c] = 2.0 * (r - 1) / (n - 1) - 1.0
    return x


def rank_x(values, desk):
    """level signal (section 6, 20.5, 20.7): ranked among the desk's companies that have a value; missing is 0"""
    return _x_from([(values[c], c) for c in desk if values.get(c) is not None], desk)


def count_x(values, desk):
    """count signal (16.4): every desk company has a value, a company with no running purchase has 0"""
    return _x_from([(values.get(c) or 0, c) for c in desk], desk)


def event_x(values, desk):
    """event signal (section 6): x is the value (1 while it runs, 0 otherwise)"""
    return {c: float(values.get(c) or 0) for c in desk}


X_OF = {"level": rank_x, "count": count_x, "event": event_x}


def standardise(score):
    """{company: score} -> ({company: standardised}, spread?). Divisor n; cut at -3 and +3; no spread -> all 0"""
    cs = list(score)
    n = len(cs)
    if n < 2:
        return {c: 0.0 for c in cs}, False
    mu = sum(score[c] for c in cs) / n
    var = sum((score[c] - mu) ** 2 for c in cs) / n
    if var <= 1e-24:
        return {c: 0.0 for c in cs}, False
    sd = var ** 0.5
    return {c: max(-CUT, min(CUT, (score[c] - mu) / sd)) for c in cs}, True


def order(desk, score, mc):
    """the desk in order of the score, highest first; ties: the larger company first, then the lower SEC number"""
    return sorted(desk, key=lambda c: (-score[c], -(mc.get(c) or 0), _key(c)))


def weights_in_force(start, computable):
    """section 5: a family none of whose weighted signals can be computed passes its weight to figures.
    computable: {family: bool}. Returns ({family: points}, [(from, to, points)])"""
    w, passed = dict(start), []
    for f in FAMILIES:
        if f != "F" and not computable.get(f) and w.get(f):
            passed.append((f, "F", w[f]))
            w["F"] += w[f]
            w[f] = 0
    return w, passed


def combine(desk, mc, registry, values, cannot, start=None):
    """One desk at one scan.
    desk: [SEC number as text]; mc: {company: market value}; registry: [entry] (id, family, kind, status);
    values: {signal id: {company: value or None}}; cannot: {signal id: reason} for signals that cannot be computed.
    Returns a dict with x, family (raw), z (standardised), spread, weights, passed, within, combined, order."""
    start = dict(start or START)
    x = {}
    for e in registry:
        sid = e["id"]
        if sid in cannot:
            x[sid] = None
            continue
        xs = X_OF[e["kind"]](values.get(sid) or {}, desk)
        if e.get("direction", 1) < 0:                       # low is good (21.3-21.5): the sign of x is turned
            xs = {c: (-v if v else 0.0) for c, v in xs.items()}
        x[sid] = xs
    weighted = {f: [e["id"] for e in registry if e["family"] == f and e["status"] == "weighted"] for f in FAMILIES}
    can = {f: [s for s in weighted[f] if s not in cannot] for f in FAMILIES}
    within = {f: {"weighted": len(weighted[f]), "computed": len(can[f]),
                  "not computed": [s for s in weighted[f] if s in cannot]} for f in FAMILIES}
    if not can["F"]:
        raise NoScan("no figure signal can be computed")
    w, passed = weights_in_force(start, {f: bool(can[f]) for f in FAMILIES})
    family, z, spread = {}, {}, {}
    for f in FAMILIES:
        if not can[f]:
            family[f], z[f], spread[f] = None, None, False
            continue
        family[f] = {c: sum(x[s][c] for s in can[f]) / len(can[f]) for c in desk}
        z[f], spread[f] = standardise(family[f])
    comb = {c: sum((w[f] / 100.0) * z[f][c] for f in FAMILIES if z[f] is not None) for c in desk}
    return {"x": x, "family": family, "z": z, "spread": spread, "weights": w, "passed": passed, "within": within,
            "combined": comb, "order": order(desk, comb, mc)}


def rank_corr(a, b, desk):
    """rank correlation of two signals across the desk (ties at the mean rank); None when either has no spread"""
    ra = mean_ranks([(a.get(c) or 0, c) for c in desk])
    rb = mean_ranks([(b.get(c) or 0, c) for c in desk])
    n = len(desk)
    if n < 2:
        return None
    ma, mb = sum(ra.values()) / n, sum(rb.values()) / n
    sab = sum((ra[c] - ma) * (rb[c] - mb) for c in desk)
    saa = sum((ra[c] - ma) ** 2 for c in desk)
    sbb = sum((rb[c] - mb) ** 2 for c in desk)
    if saa <= 0 or sbb <= 0:
        return None
    return sab / (saa * sbb) ** 0.5
