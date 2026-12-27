"""Scores and the deciding comparisons (4.8). Written here from the text of 4.8; tools/forecast_power is used only as a
cross-check in the tests.

Brier = (p - y)^2; both baselines clipped to [0.02, 0.98] (as the answers are). Deciding answers = 4-week windows
('4', 'to X', 'X to X+5'). A pair enters only if both sides have a record for the cycle, the cycle is on time (late =
no), the answer resolved (not 'not scorable', not void) and its baselines exist (status not 'no baseline').
Test: d_c = mean over the cycle's deciding answers of (Brier B - Brier A); one-sided t of mean d > 0 with a Newey-West
variance (Bartlett, lag 1), N - 1 degrees of freedom; skill = mean d / b (b = mean over the same cycles of the per-cycle
mean Brier of B); 90% interval (mean d -/+ t(0.95, N-1) se) / b; 'skill >= 0.02' test t = (mean d - 0.02 b) / se."""
import json
import math

import numpy as np

from . import events as E

ALPHA = 0.05 / 3
SMALL = 0.02
LOOKS = (26, 39, 52)
REPORT_AT = 13
CLIP = (0.02, 0.98)
COMPARISONS = ["1", "2a", "2b", "2c", "2d", "2e", "3"]
SINGLE = {"2a": "card1", "2b": "card2", "2c": "card3", "2d": "card4", "2e": "card5"}


# ------------------------------------------------------------------ Student t without scipy
def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c
        c = c if abs(c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c
        c = c if abs(c) > 1e-300 else 1e-300
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return h


def _ibeta(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lb) * _betacf(b, a, 1 - x) / b


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * _ibeta(df / 2.0, 0.5, x)
    return 1.0 - p if t > 0 else p


def t_ppf(q, df):
    lo, hi = -50.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ------------------------------------------------------------------ the test of 4.8 item 4
def nw_test(d, bb, lag=1):
    """d: per-cycle mean differences (Brier B - Brier A); bb: per-cycle mean Brier of B. -> dict or None (N < 2)."""
    d, bb = np.asarray(d, float), np.asarray(bb, float)
    n = len(d)
    if n < 2:
        return None
    m = d.mean()
    e = d - m
    v = np.dot(e, e) / n
    for j in range(1, min(lag, n - 1) + 1):
        v += 2 * (1 - j / (lag + 1)) * np.dot(e[j:], e[:-j]) / n
    se = math.sqrt(max(v, 1e-18) / n)
    b = float(bb.mean())
    q = t_ppf(0.95, n - 1)
    return {"N": n, "mean_d": float(m), "b": b, "se": se, "skill": m / b, "lo": (m - q * se) / b, "hi": (m + q * se) / b,
            "p": 1.0 - t_cdf(m / se, n - 1), "p_small": t_cdf((m - SMALL * b) / se, n - 1)}


def holm(ps):
    """Holm-adjusted p-values (step-down, monotone)."""
    ps = [1.0 if p is None else p for p in ps]
    o = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def brier(p, y):
    return (p - y) ** 2


def clip(p):
    return min(CLIP[1], max(CLIP[0], float(p)))


# ------------------------------------------------------------------ assembling the pairs
def on_time_cycles(cycles_rows):
    """Cycle ids (in order) logged on time: status logged, late = no, no later 'late' row."""
    late = {r["cycle"] for r in cycles_rows if r["status"] == "late" or r.get("late") == "yes"}
    out = []
    for r in cycles_rows:
        if r["status"] == "logged" and r["cycle"] not in late and r["cycle"] not in out:
            out.append(r["cycle"])
    return sorted(out, key=lambda c: int(c))


def answers(ledger_rows, outcome_rows):
    """{(cycle, analyst, eid, hl): (p, y, usual, trend)} for logged answers that resolved."""
    oc = {(r["cycle"], r["event_id"], r["horizon"]): int(r["outcome"]) for r in outcome_rows
          if r["status"] == "resolved" and r["outcome"] != ""}
    out = {}
    for r in ledger_rows:
        k = (r["cycle"], r["event_id"], r["horizon"])
        if r["status"] != "logged" or r["p"] == "" or k not in oc or r["late"] == "yes":
            continue
        out[(r["cycle"], r["analyst"], r["event_id"], r["horizon"])] = (
            float(r["p"]), oc[k], clip(float(r["usual_rate"])), clip(float(r["trend_rate"])))
    return out


def per_cycle(pairs):
    """pairs: [(cycle, brier_A, brier_B)] -> (cycles, d_c, b_c)."""
    by = {}
    for c, a, b in pairs:
        by.setdefault(c, []).append((a, b))
    cs = sorted(by, key=int)
    return cs, [float(np.mean([b - a for a, b in by[c]])) for c in cs], [float(np.mean([b for a, b in by[c]])) for c in cs]


def comparison_pairs(ans, events, cycles, which, deciding=True, base="usual"):
    """Pairs of one comparison over the given cycles."""
    evs = {e["id"]: e for e in events["events"]}
    cyc = set(cycles)
    out = []
    for (c, a, eid, hl), (p, y, u, t) in ans.items():
        if c not in cyc or (deciding and hl not in E.DECIDING_H):
            continue
        ev = evs[eid]
        if which == "1":
            if a != "control" or not ev["comparison1"]:
                continue
            out.append((c, brier(p, y), brier(u if base == "usual" else t, y)))
        else:
            pb = SINGLE.get(which)
            if a == "control" or (pb and a != pb):
                continue
            if a not in ev["answered_by"]:
                continue
            ctl = ans.get((c, "control", eid, hl))
            if ctl is None:
                continue
            out.append((c, brier(p, y), brier(ctl[0], y)))
    return out


def run_comparisons(ans, events, cycles):
    res = {}
    for w in COMPARISONS:
        if w == "1":
            r = {}
            for base in ("usual", "trend"):
                cs, d, b = per_cycle(comparison_pairs(ans, events, cycles, "1", base=base))
                r[base] = nw_test(d, b)
            res[w] = r
        else:
            cs, d, b = per_cycle(comparison_pairs(ans, events, cycles, w))
            res[w] = nw_test(d, b)
    return res


def labels(res, n_cycles):
    """4.8 items 5-6 at a look after n_cycles on-time cycles."""
    out = {}
    r1u, r1t, r3 = res["1"].get("usual"), res["1"].get("trend"), res["3"]
    p1 = None if (r1u is None or r1t is None) else max(r1u["p"], r1t["p"])
    p1s = None if (r1u is None or r1t is None) else min(1.0, 2 * min(r1u["p_small"], r1t["p_small"]))
    p3 = None if r3 is None else r3["p"]
    p3s = None if r3 is None else r3["p_small"]
    hs = holm([p1, p3])
    hn = holm([p1s, p3s])
    n1 = None if r1u is None else min(r1u["N"], r1t["N"])
    for key, shown_p, nw_p, lo_ok, N in (
            ("1", hs[0], hn[0], r1u is not None and r1t is not None and r1u["lo"] > 0 and r1t["lo"] > 0, n1),
            ("3", hs[1], hn[1], r3 is not None and r3["lo"] > 0, None if r3 is None else r3["N"])):
        if N is None or N < 13:
            out[key] = "too little data"
            continue
        shown = shown_p < ALPHA and lo_ok
        notw = nw_p < ALPHA
        out[key] = ("shown, but below the useful size (0.02)" if shown and notw else "shown" if shown else
                    "shown not to work" if notw else "undecided")
    for k in SINGLE:
        r = res[k]
        if r is None or r["N"] < 13:
            out[k] = "too little data"
        elif n_cycles < 52:
            out[k] = "no label before 52 cycles"
        else:
            out[k] = "shown not to work" if r["p_small"] < 0.05 / 5 else "undecided"
    out["_holm"] = {"shown": {"1": hs[0], "3": hs[1]}, "not_work": {"1": hn[0], "3": hn[1]}}
    return out


STANDING = ("No view, no situation and no forecaster on this page has been shown to work. "
            "The record so far is too short to tell.")
PAGE_LINES = {"single": "One playbook cannot be shown to work on its own in the time this record runs; it can only be "
                        "found to add nothing, and only at the last look.",
              "not_advice": "Probabilities written by an AI model as a test; not advice.",
              "ai_text": "AI-written text; figures and names in it are unchecked; not the investors' views"}

# 4.17 Known limits, stated on the Forecasts page (the page data carries them; text of 4.17, then the limits that 4.20
# adds to 4.17's list: items 1, 2, 5 and 7).
LIMITS = [
    "The model has read a great deal about markets up to its training date; a good score may measure the model, which "
    "is why the control exists. Scores before the first look mean nothing.",
    "Comparison 1 measures the AI against two naive yardsticks; arithmetic any script could do on the sheet (levels, "
    "base effects) also counts as skill there.",
    "The analyst is \"the current Opus model through this procedure\"; the model may change during the record (4.5 item 9).",
    "The control also differs from a playbook analyst by its longer question list and by having no free questions; the "
    "comparison measures the playbook block together with these.",
    "Answers of one cycle share one surprise: a single month can move many answers together. The deciding test treats "
    "the cycle as the unit and allows for the small overlap of successive cycles.",
    "Only 4-week answers decide; 13- and 52-week answers are shown but cannot be judged with the cycles this record will "
    "have.",
    "One playbook cannot be shown to work on its own in the time this record runs; it can only be found to add nothing, "
    "and only at the last look (4.8 items 6 and 8).",
    "The cards were written in November 2026 by an AI reading transcripts; the playbook analysts test those cards, not "
    "the investors. Several card questions are scored on free stand-ins (EFA for \"the panel's non-US stock indexes\", "
    "continuous front futures for LSEG contracts, NSA core CPI for CPILFESL, WTI spot for the LSEG front contract); 27 "
    "card questions are logged only.",
    "Usual rates come from 1990 on (later for newer series) and carry the history of those years; they are not neutral.",
    "Front-futures series (copper) jump on roll days; WTI spot is not a traded contract.",   # 4.20 item 9 (R1)
    "Nothing checks the free text of an answer; with no tools and no connectors (4.5 item 5) a run cannot obtain data "
    "dated after o, and the model's training ends before o.",
    "The situation ledger's 200-odds checkpoint will not be reached in any useful time (4.10 item 6).",
    "The user's subscription token runs the AI steps; its usage limits are shared with the user's own use, so cycles "
    "can be skipped for that reason. The subscription token expires about a year after it is made; when it does, "
    "cycles are skipped until the user renews the secret; the status page says so.",
    # 4.20 item 1 (check M1)
    "C3_MOVE_EXTENDS: a market qualifies only if it has a value by the value rule on each of the 127 NYSE days to the "
    "origin. At live origins a series published with a lag of more than 5 days (the Fed's H.10 rates) cannot qualify; "
    "at past origins the store holds those values, so the usual rate of C3_MOVE_EXTENDS includes choices a live cycle "
    "cannot make. Where today's trend reading cannot be computed (a value missing at the origin), the question says "
    "'today: no reading' and the trend rate is the usual rate.",
    # 4.20 item 2 (check M2)
    "History: month m counts by rule (a) alone; ALFRED's first-vintage dates are not used. Past origins at which a "
    "release came after its lag therefore count that month a few days early.",
    # 4.20 item 7 (builder reading 20): stand-ins
    "The CFTC net speculative length named by card 5 is not held in any store; the sheet shows it as not held.",
    # 4.20 item 5
    "Two card 5 events on cocoa (C5_COCOA_UP, C5_COCOA_TREND_GOES_ON) are void from the start: cocoa is one of the 45 "
    "markets set aside for one later run of the strategy book, so no rate of its history is computed. 40 events are "
    "scored.",
]


def due_look(on_time, ans_rows_all, outcomes_all, done):
    """The look (26 / 39 / 52) or report (13) due now: N on-time cycles exist, not done before, and every 4-week answer
    of those cycles has resolved or is 'not scorable'. -> N or None."""
    oc = {(r["cycle"], r["event_id"], r["horizon"]) for r in outcomes_all if r["status"] in ("resolved", "not scorable",
                                                                                              "void")}
    for N in (REPORT_AT,) + LOOKS:
        if N in done or len(on_time) < N:
            continue
        cs = set(on_time[:N])
        need = {(r["cycle"], r["event_id"], r["horizon"]) for r in ans_rows_all
                if r["cycle"] in cs and r["horizon"] in E.DECIDING_H}
        if need <= oc:
            return N
    return None


def report(ledger_rows, outcome_rows, cycles_rows, events, N, rule_changes=0, model_by_cycle=None):
    """Checkpoint N: every statistic, labels (looks only), answers used, descriptive tables (4.8 item 9)."""
    on = on_time_cycles(cycles_rows)[:N]
    ans = answers(ledger_rows, outcome_rows)
    res = run_comparisons(ans, events, on)
    out = {"N_cycles": N, "cycles": on, "look": N in LOOKS, "rule_changes_monitor": rule_changes, "results": res,
           "answers_used": {w: len(comparison_pairs(ans, events, on, w)) for w in COMPARISONS}}
    if N in LOOKS:
        out["labels"] = labels(res, N)
    # descriptive tables (never deciding)
    evs = [e["id"] for e in events["events"]]
    per_event = {}
    for (c, a, eid, hl), (p, y, u, t) in ans.items():
        if c not in on:
            continue
        x = per_event.setdefault("%s|%s" % (eid, hl), {})
        for k, v in ((a, brier(p, y)), ("usual", brier(u, y)), ("trend", brier(t, y))):
            x.setdefault(k, []).append(v)
    out["brier_by_event"] = {k: {a: round(float(np.mean(v)), 5) for a, v in x.items()} for k, x in sorted(per_event.items())}
    cal = {}
    for (c, a, eid, hl), (p, y, u, t) in ans.items():
        if c in on:
            b = min(9, int(p * 10))
            z = cal.setdefault(a, {}).setdefault(str(b), [0, 0])
            z[0] += 1
            z[1] += y
    out["calibration"] = cal
    spread, repl, trend = {}, {}, {}
    for r in ledger_rows:
        if r["cycle"] not in on or r["status"] != "logged":
            continue
        ps = [float(r[k]) for k in ("p_run1", "p_run2", "p_run3") if r[k] != ""]
        if len(ps) >= 2:
            spread.setdefault(r["analyst"], []).append(max(ps) - min(ps))
        repl[r["analyst"]] = repl.get(r["analyst"], 0) + int(r["n_replaced"] or 0)
        if r["p"] != "" and r["trend_sign"] in ("1", "-1"):            # 'none' = no reading at o (4.20 item 1)
            with_t = (float(r["p"]) >= 0.5) == (int(r["trend_sign"]) == 1)
            trend.setdefault(r["analyst"], {"with": 0, "against": 0})["with" if with_t else "against"] += 1
    out["run_spread_mean"] = {a: round(float(np.mean(v)), 4) for a, v in spread.items()}
    out["replaced_by_usual_rate"] = repl
    out["with_against_trend"] = trend
    rot = {"jun_aug": [], "other": []}
    for (c, a, eid, hl), (p, y, u, t) in ans.items():
        if eid == "C4_ROTATION_REVERSES" and c in on:
            month = int(next(r["origin"] for r in ledger_rows if r["cycle"] == c)[5:7])
            rot["jun_aug" if month in (6, 7, 8) else "other"].append(brier(p, y))
    out["rotation_june_august"] = {k: (len(v), round(float(np.mean(v)), 5) if v else None) for k, v in rot.items()}
    if model_by_cycle:
        out["per_model_id"] = {}
        for mid in sorted(set(model_by_cycle.values())):
            cs = [c for c in on if model_by_cycle.get(c) == mid]
            out["per_model_id"][mid] = {"cycles": cs, "results": run_comparisons(ans, events, cs)}
    out["standing_sentence"] = STANDING
    out["page_lines"] = PAGE_LINES
    return out


def report_md(rep):
    L = ["# Forecast %s after %d on-time cycles" % ("look" if rep["look"] else "report", rep["N_cycles"]), "",
         "Running count of rule changes (monitor): %d" % rep["rule_changes_monitor"], "", "| Comparison | N | skill | 90% "
         "interval | p | p (skill >= 0.02) | answers |", "|---|---|---|---|---|---|---|"]
    for w in COMPARISONS:
        rs = rep["results"][w]
        for base, r in (rs.items() if w == "1" else [("", rs)]):
            if r is None:
                L.append("| %s %s | - | - | - | - | - | %d |" % (w, base, rep["answers_used"][w]))
                continue
            L.append("| %s %s | %d | %.4f | %.4f to %.4f | %.4f | %.4f | %d |" % (
                w, base, r["N"], r["skill"], r["lo"], r["hi"], r["p"], r["p_small"], rep["answers_used"][w]))
    if rep.get("labels"):
        L += ["", "Labels: " + json.dumps({k: v for k, v in rep["labels"].items() if not k.startswith("_")})]
    L += ["", PAGE_LINES["single"], "", rep["standing_sentence"], ""]
    return "\n".join(L)
