"""Independent code check of MONITOR_PROTOCOL part 4 (CHECK_PART4_CODE.md): labels of 4.8 (as corrected by M6, M10,
R1) recomputed by my own code (scipy's t distribution, plain loops) on constructed ledgers, compared with
macro/forecasts/score.report. INVENTED ledgers only.

    python3 tools/forecast_power/check/indep_labels.py
"""
import math
import os
import random
import sys

from scipy.stats import t as T

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
from macro.forecasts import events as E, score as SC  # noqa: E402

EV, _ = E.load()
EVS = {e["id"]: e for e in EV["events"]}
DEC = {"4", "to X", "X to X+5"}
CARDS = {"2a": "card1", "2b": "card2", "2c": "card3", "2d": "card4", "2e": "card5"}


def clip(p):
    return min(0.98, max(0.02, p))


def nw(dc, bc):
    n = len(dc)
    if n < 2:
        return None
    m = sum(dc) / n
    e = [x - m for x in dc]
    g0 = sum(x * x for x in e) / n
    g1 = sum(e[k] * e[k - 1] for k in range(1, n)) / n
    v = g0 + 2 * 0.5 * g1
    se = math.sqrt(max(v, 1e-18) / n)
    b = sum(bc) / n
    q = T.ppf(0.95, n - 1)
    return dict(N=n, skill=m / b, lo=(m - q * se) / b, p=T.sf(m / se, n - 1), ps=T.cdf((m - 0.02 * b) / se, n - 1))


def holm2(a, b):
    if a is None or b is None:
        a = 1.0 if a is None else a
        b = 1.0 if b is None else b
    lo, hi = (a, b) if a <= b else (b, a)
    adj_lo = min(1, 2 * lo)
    adj_hi = max(adj_lo, min(1, hi))
    return (adj_lo, adj_hi) if a <= b else (adj_hi, adj_lo)


def mine(ledger, outcomes, cycles, N):
    late = {c["cycle"] for c in cycles if c["status"] == "late" or c.get("late") == "yes"}
    on = []
    for c in cycles:
        if c["status"] == "logged" and c["cycle"] not in late and c["cycle"] not in on:
            on.append(c["cycle"])
    on = sorted(on, key=int)[:N]
    oc = {(o["cycle"], o["event_id"], o["horizon"]): int(o["outcome"]) for o in outcomes if o["status"] == "resolved"}
    A = {}
    for r in ledger:
        k = (r["cycle"], r["event_id"], r["horizon"])
        if r["cycle"] in on and r["status"] == "logged" and r["late"] != "yes" and k in oc and r["horizon"] in DEC:
            A[(r["cycle"], r["analyst"], r["event_id"], r["horizon"])] = (float(r["p"]), oc[k], float(r["usual_rate"]),
                                                                         float(r["trend_rate"]))
    def stats(pairs):
        by = {}
        for c, a, b in pairs:
            by.setdefault(c, []).append(b - a)
        bb = {}
        for c, a, b in pairs:
            bb.setdefault(c, []).append(b)
        cs = sorted(by, key=int)
        return nw([sum(by[c]) / len(by[c]) for c in cs], [sum(bb[c]) / len(bb[c]) for c in cs])
    res = {}
    for base in ("usual", "trend"):
        pr = [(c, (p - y) ** 2, (clip(u if base == "usual" else t) - y) ** 2) for (c, a, e, h), (p, y, u, t) in A.items()
              if a == "control" and EVS[e]["comparison1"]]
        res["1" + base] = stats(pr)
    pr3 = []
    for w in ("3",) + tuple(CARDS):
        pr = []
        for (c, a, e, h), (p, y, u, t) in A.items():
            if a == "control" or a not in EVS[e]["answered_by"]:
                continue
            if w != "3" and a != CARDS[w]:
                continue
            ctl = A.get((c, "control", e, h))
            if ctl is None:
                continue
            pr.append((c, (p - y) ** 2, (ctl[0] - y) ** 2))
        res[w] = stats(pr)
    lab = {}
    r1u, r1t, r3 = res["1usual"], res["1trend"], res["3"]
    p1 = None if r1u is None or r1t is None else max(r1u["p"], r1t["p"])
    p1s = None if r1u is None or r1t is None else min(1.0, 2 * min(r1u["ps"], r1t["ps"]))
    hs = holm2(p1, None if r3 is None else r3["p"])
    hn = holm2(p1s, None if r3 is None else r3["ps"])
    for key, sp, np_, lo, n in (("1", hs[0], hn[0], r1u is not None and r1u["lo"] > 0 and r1t["lo"] > 0,
                                 None if r1u is None else min(r1u["N"], r1t["N"])),
                                ("3", hs[1], hn[1], r3 is not None and r3["lo"] > 0, None if r3 is None else r3["N"])):
        if n is None or n < 13:
            lab[key] = "too little data"
            continue
        s, nwk = sp < 0.05 / 3 and lo, np_ < 0.05 / 3
        lab[key] = "shown, but below the useful size (0.02)" if s and nwk else "shown" if s else \
            "shown not to work" if nwk else "undecided"
    for w in CARDS:
        r = res[w]
        lab[w] = "too little data" if r is None or r["N"] < 13 else "no label before 52 cycles" if N < 52 else \
            ("shown not to work" if r["ps"] < 0.05 / 5 else "undecided")
    return lab


def world(seed, n_cycles, sc, sp, extras):
    R = random.Random(seed)
    L, O, C = [], [], []
    for c in range(1, n_cycles + 1):
        st = "logged"
        if "late" in extras and R.random() < 0.15:
            st = "late"
        if "skipped" in extras and R.random() < 0.1:
            C.append({"cycle": str(c), "status": "skipped", "late": ""})
            continue
        C.append({"cycle": str(c), "status": st, "late": "yes" if st == "late" else "no"})
        common = R.gauss(0, 0.3)                          # one surprise per cycle
        for e in EV["events"]:
            for h in [str(x) for x in e["horizons"]]:
                u = R.uniform(0.2, 0.8)
                tr = min(0.98, max(0.02, u + R.gauss(0, 0.1)))
                y = int(R.random() < min(0.95, max(0.05, u + common * 0.3)))
                ost = "resolved"
                if "notscorable" in extras and R.random() < 0.05:
                    ost = "not scorable"
                O.append({"cycle": str(c), "event_id": e["id"], "horizon": h, "status": ost,
                          "outcome": str(y) if ost == "resolved" else ""})
                pc = min(0.98, max(0.02, u + (y - u) * sc + R.gauss(0, 0.15)))
                for a in e["answered_by"]:
                    p = pc if a == "control" else min(0.98, max(0.02, pc + (y - pc) * sp[int(a[-1]) - 1] + R.gauss(0, 0.05)))
                    status = "logged"
                    if "missing" in extras and a == "card2" and R.random() < 0.2:
                        status = "missing"
                    if "nobase" in extras and e["id"] == "C2_FWD_INFL_UP":
                        status = "no baseline"
                    L.append({"cycle": str(c), "analyst": a, "event_id": e["id"], "horizon": h,
                              "p": "" if status == "missing" else repr(p), "usual_rate": repr(u), "trend_rate": repr(tr),
                              "status": status, "late": "yes" if st == "late" else "no", "origin": "2027-01-08",
                              "p_run1": repr(p), "p_run2": repr(p), "p_run3": "", "n_replaced": "0", "trend_sign": "1"})
    return L, O, C


def main():
    cases = []
    R = random.Random(5)
    for k in range(24):
        n = [12, 13, 26, 39, 52][k % 5]
        look = n if n in (26, 39, 52) else 26
        sc = [0.0, 0.03, 0.08, -0.05, 0.2][k % 5] * (1 if k % 2 else 1.5)
        sp = [R.choice([0.0, 0.05, -0.15, 0.2]) for _ in range(5)]
        ex = set(R.sample(["late", "skipped", "missing", "nobase", "notscorable"], k % 4))
        cases.append((k, n, look, sc, sp, ex))
    bad = 0
    seen = {}
    for k, n, look, sc, sp, ex in cases:
        L, O, C = world(100 + k, n, sc, sp, ex)
        ontime = SC.on_time_cycles(C)
        N = min(look, len(ontime))
        rep = SC.report(L, O, C, EV, look if len(ontime) >= look else N)
        code = rep.get("labels") or SC.labels(SC.run_comparisons(SC.answers(L, O), EV, ontime[:N]), N)
        mn = mine(L, O, C, look if len(ontime) >= look else N)
        same = all(code[w] == mn[w] for w in mn)
        bad += not same
        for w in mn:
            seen[mn[w]] = seen.get(mn[w], 0) + 1
        print("case %2d cycles %2d on-time %2d extras %-40s %s  1=%s 3=%s 2a=%s" % (
            k, n, len(ontime), ",".join(sorted(ex)), "SAME" if same else "DIFFER", mn["1"], mn["3"], mn["2a"]))
        if not same:
            print("   code", {w: code[w] for w in mn})
            print("   mine", mn)
    # unit cases on the label rule itself (fixed test results, N 30): Holm over 1 and 3; comparison 1 needs both bases
    def R(p, ps, lo):
        return {"N": 30, "p": p, "p_small": ps, "lo": lo, "skill": 0.05, "hi": 0.1, "mean_d": 0.01, "b": 0.2, "se": 0.01}
    units = [
        ("Holm: p1 0.012 alone below 0.05/3 but not after Holm with p3 0.4", R(0.001, 0.9, 0.01), R(0.012, 0.9, 0.01),
         R(0.4, 0.9, -0.01), {"1": "undecided", "3": "undecided"}),
        ("comparison 1 'shown' needs BOTH baselines (larger p)", R(0.001, 0.9, 0.01), R(0.3, 0.9, 0.01),
         R(0.001, 0.9, 0.01), {"1": "undecided", "3": "shown"}),
        ("shown not to work: smaller p_small x 2", R(0.9, 0.004, -0.1), R(0.9, 0.5, -0.1), R(0.9, 0.9, -0.1),
         {"1": "shown not to work", "3": "undecided"}),
        ("Bonferroni x2 bites: p_small 0.006 -> 0.012, Holm x2 -> 0.024 > 0.0167", R(0.9, 0.006, -0.1), R(0.9, 0.5, -0.1),
         R(0.9, 0.9, -0.1), {"1": "undecided", "3": "undecided"}),
    ]
    for name, u, t, r3, want in units:
        res = {"1": {"usual": u, "trend": t}, "3": r3}
        res.update({k: R(0.5, 0.5, -0.1) for k in CARDS})
        got = SC.labels(res, 26)
        ok = all(got[k] == v for k, v in want.items())
        bad += not ok
        print("unit %-80s %s %s" % (name, "SAME" if ok else "DIFFER", {k: got[k] for k in want}))
    print("label kinds seen:", seen)
    print("INDEPENDENT LABELS: %d of %d ledgers and unit cases differ" % (bad, len(cases) + 4))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
