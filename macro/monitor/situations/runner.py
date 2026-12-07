"""History-test runner (MONITOR_PROTOCOL.md part 2; 2.22 M1; commands in 2.23).

    python -m macro.monitor.situations.runner --raw cache/macro/raw --out OUT [--last YYYY-MM]
        builds every input of 2.1 steps 3-7 into OUT and STOPS (no outcome): board scores (checked against
        board_history.json), targets, menu, first-day returns, fund starts, foreign scores and country returns, the
        Macro Compass frozen line, the S17 MONTHLY_CSV / FIRST_DAY_CSV; prints the splice table, line starts and the
        first-day tally.
    ... --truncation            rebuilds the inputs with the raw store cut at the 8 registered dates and compares
    ... --explain-month YYYY-MM one month worked by hand at k = 1 for an ASSUMED switch (S10's alone move switched ON
                                at that month-end; not a situation's state)
    ... --facts --galt counted|not-counted
                                trigger-only facts (2.1 step 3): no return value is read
    ... --run-outcomes --step history|select|portfolio --galt ...
                                the registered outcome steps (2.1 steps 4, 6, 7); NEVER pass this flag before the runner
                                check (2.1 step 2b) and the Galt record (step 1) are committed.

The board scores come from macro.monitor.board.compute on the full grid (1950 on), rounded as board_history.json
stores them; from 1975-01 they must equal macro/site_data/monitor/board_history.json (else the runner stops). The
board's own truncation test (part 1) covers the scores; --truncation covers the series built here.
"""
import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np
import pandas as pd

from .. import registry as MR
from . import VERSION, engine as E, inputs as IN, portfolio as P, spec as SP

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
HISTORY = os.path.join(REPO, "macro", "site_data", "monitor", "board_history.json")
CUTS = ("1985-06-30", "1990-12-31", "1995-06-30", "2000-12-31", "2005-06-30", "2008-09-30", "2010-12-31", "2018-06-30")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _w(out, name, text):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name), "w") as f:
        f.write(text)


# ================================================================== board scores
def board_scores(raw, history=HISTORY, log=print):
    """Full-grid scores rounded like board_history.json; equality with board_history.json from its first month."""
    from .. import board as B
    res = B.compute(raw)
    S = res["scores"].apply(lambda c: c.map(lambda x: np.nan if pd.isna(x) else float(int(round(x)))))
    h = json.load(open(history))
    months = pd.PeriodIndex(h["months"], freq="M")
    bad = 0
    for k, arr in h["score"].items():
        a = pd.Series([np.nan if v is None else float(v) for v in arr], index=months)
        b = S[k].reindex(months) if k in S else pd.Series(np.nan, index=months)
        bad += int(((a != b) & ~(a.isna() & b.isna())).sum())
    meta = {"board_version": h.get("version"), "board_history_sha256": sha256(history), "mismatches": bad,
            "history_months": [str(months[0]), str(months[-1])]}
    log("board %s, board_history.json sha256 %s..., months %s..%s, mismatches %d" % (
        meta["board_version"], meta["board_history_sha256"][:12], months[0], months[-1], bad))
    if bad:
        raise SystemExit("board scores differ from board_history.json in %d cells: rebuild the board first" % bad)
    last = months[-1]
    return S[S.index <= last], meta


def load_scores(out):
    df = pd.read_csv(os.path.join(out, "scores.csv.gz"))
    df.index = pd.PeriodIndex(df.pop("month"), freq="M")
    return df


def load_frame(out, name):
    df = pd.read_csv(os.path.join(out, name))
    df.index = pd.PeriodIndex(df.pop("month").astype(str), freq="M")
    return df


def _csv(df):
    d = df.copy()
    d.insert(0, "month", [str(p) for p in d.index])
    return d.to_csv(index=False, float_format="%.8g")


# ================================================================== inputs (default command)
def build_inputs(raw, out, last=None, scores=None, log=print):
    t0 = time.time()
    meta = {"runner": VERSION, "built": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "raw": raw}
    if scores is None:
        scores, bm = board_scores(raw, log=log)
        meta.update(bm)
    last = pd.Period(last, "M") if last else scores.index[-1]
    meta["last_month"] = str(last)
    src = IN.Src(raw)
    inp = IN.Inputs(src, last=last)
    fs, fr = inp.foreign()
    mc, mcv = IN.compass_line(raw)
    os.makedirs(out, exist_ok=True)
    sc = scores[scores.index <= last]
    with open(os.path.join(out, "scores.csv.gz"), "wb") as f:
        import gzip
        f.write(gzip.compress(_csv(sc).encode()))
    _w(out, "targets.csv", _csv(inp.targets))
    _w(out, "menu.csv", _csv(inp.menu))
    _w(out, "menu_first.csv", _csv(inp.first_day))
    _w(out, "fund_start.json", json.dumps(inp.fund_start, indent=1))
    _w(out, "foreign_scores.csv", _csv(fs))
    _w(out, "foreign_returns.csv", _csv(fr))
    if mc is not None:
        _w(out, "compass_line.csv", _csv(pd.DataFrame({"mc_502": mc})))
    meta["compass_version"] = mcv
    _w(out, "s17_monthly.csv", inp.s17_monthly(sc).to_csv(index=False, float_format="%.8g"))
    _w(out, "s17_first_day.csv", inp.s17_first_day().to_csv(index=False, float_format="%.8g"))
    facts = ["# Runner facts (no outcome; MONITOR_PROTOCOL 2.22 M1)", "",
             "Runner %s, board %s (board_history.json sha256 %s), last month %s." % (
                 VERSION, meta.get("board_version"), meta.get("board_history_sha256", "n/a"), last), "",
             "## Splice table", "", IN.splice_table(inp), "",
             "## First month with a line (120 complete windows), per target and horizon", "", IN.line_starts(inp.targets),
             "", "## Fund first months (investable marking)", "", json.dumps(inp.fund_start), "",
             "## First-day returns missing (month-end execution in those months)", "",
             IN.first_day_tally(inp.first_day, inp.menu), "",
             "Foreign scores: %d columns; countries with a return series: %s." % (
                 fs.shape[1], [c for c in fr.columns if fr[c].notna().any()]), "",
             "## Foreign scores per country (2.10; first..last scored month, count)", "",
             IN.foreign_coverage(fs, fr, getattr(inp, "cpi_source", None)), "",
             "Macro Compass frozen line: %s." % ("present (%s)" % mcv if mc is not None else "MISSING (out/compass.json.gz)")]
    _w(out, "runner_facts.md", "\n".join(facts) + "\n")
    meta["seconds"] = round(time.time() - t0)
    _w(out, "manifest.json", json.dumps(meta, indent=1))
    log("\n".join(facts))
    log("inputs written to %s in %d s. STOPPED before any outcome." % (out, meta["seconds"]))
    return inp, sc, meta


def _board_cut(raw, cut=None):
    """Board scores rounded like board_history.json, from the raw store cut at `cut` (None = full)."""
    from .. import board as B
    res = B.compute(raw, cut=cut)
    return res["scores"].apply(lambda c: c.map(lambda x: np.nan if pd.isna(x) else float(int(round(x)))))


def _monthly_frame(df):
    d = df.copy()
    d.index = pd.PeriodIndex(d.pop("month").astype(str), freq="M")
    return d


def truncation(raw, last=None, cuts=CUTS, log=print):
    """2.22 M1 (a): every series built here, rebuilt from the raw store cut at each date, equals the full build in every
    month before the cut month: targets, menu, first-day returns, T-bills, foreign scores and returns, and the S17 public
    inputs (MONTHLY_CSV with the credit leg from a board built on the cut store; FIRST_DAY_CSV) (monitor-1.1.2,
    CHECK_RUNNER S1)."""
    full = IN.Inputs(IN.Src(raw), last=last)
    ffs, ffr = full.foreign()
    fsc = _board_cut(raw)
    f17m, f17f = _monthly_frame(full.s17_monthly(fsc)), _monthly_frame(full.s17_first_day())
    ok_all = True
    for c in cuts:
        cut_inp = IN.Inputs(IN.Src(raw, cut=c), last=last)
        cfs, cfr = cut_inp.foreign()
        csc = _board_cut(raw, c)
        c17m, c17f = _monthly_frame(cut_inp.s17_monthly(csc)), _monthly_frame(cut_inp.s17_first_day())
        cm = pd.Period(c, "M")
        bad = []
        for name, a, b in (("targets", full.targets, cut_inp.targets), ("menu", full.menu, cut_inp.menu),
                           ("first_day", full.first_day, cut_inp.first_day), ("rf", full.rf.to_frame(), cut_inp.rf.to_frame()),
                           ("foreign_scores", ffs, cfs), ("foreign_returns", ffr, cfr),
                           ("s17_monthly", f17m, c17m), ("s17_first_day", f17f, c17f)):
            m = [p for p in b.index if p < cm]
            x, y = a.reindex(m), b.reindex(m)
            diff = ~((x - y).abs().fillna(0) < 1e-12) | (x.isna() != y.isna())
            if diff.values.any():
                bad.append("%s (%d cells, columns %s)" % (name, int(diff.values.sum()),
                                                         list(diff.columns[diff.any()])[:6]))
        log("cut %s: %s" % (c, "PASS" if not bad else "FAIL " + "; ".join(bad)))
        ok_all &= not bad
    log("TRUNCATION %s" % ("PASS at all %d dates" % len(cuts) if ok_all else "FAIL"))
    return ok_all


def explain_month(R, FD, month, log=print):
    """2.22 M1 (c): one month at k = 1 by hand for an ASSUMED switch: S10's alone move (US stocks -> T-bills, 20%)
    switched ON at month-end t = month - 1 (OFF before). Prints every term and the run_portfolio value."""
    t1 = pd.Period(month, "M")
    t = t1 - 1
    idx = R.index[(R.index >= t - 2) & (R.index <= t1)]
    st = {"S10": pd.Series([1.0 if p == t else 0.0 for p in idx], index=idx)}
    port = P.run_portfolio(R.loc[idx], st, ["S10"], first_day=FD.loc[idx])
    wd = dict(SP.BASELINE)                     # drift through month t from the baseline (OFF at t-1)
    r_t = R.loc[t]
    g = 1 + sum(wd[k] * r_t[k] for k in wd)
    wd = {k: wd[k] * (1 + r_t[k]) / g for k in wd}
    wn, _ = P.target_weights(st, ["S10"], t)
    r1, f1 = R.loc[t1], FD.loc[t1]
    keys = sorted(set(wd) | set(wn))
    L = ["Hand-worked k = 1 month %s (assumed switch: S10 alone ON at %s; OFF at %s)" % (t1, t, t - 1),
         "  drifted weights at the close of %s: %s" % (t, {k: round(wd.get(k, 0), 6) for k in keys}),
         "  target weights from the first trading day: %s" % {k: round(wn.get(k, 0), 6) for k in keys},
         "  month returns %s: %s" % (t1, {k: round(float(r1[k]), 6) for k in keys}),
         "  first-day returns: %s" % {k: (round(float(f1[k]), 6) if f1[k] == f1[k] else None) for k in keys}]
    gross = sum(wn.get(k, 0) * r1[k] for k in keys)
    adj = sum((wd.get(k, 0) - wn.get(k, 0)) * (f1[k] if f1[k] == f1[k] else 0.0) for k in keys)
    turn = sum(abs(wn.get(k, 0) - wd.get(k, 0)) for k in keys) / 2
    cost = turn * P.era_cost(t1)
    L += ["  sum new weights x month returns = %.8f" % gross,
          "  + sum (drifted - new) x first-day return = %.8f" % adj,
          "  - cost = turnover %.6f x %.4f = %.8f" % (turn, P.era_cost(t1), cost),
          "  = %.8f   (run_portfolio: %.8f)" % (gross + adj - cost, float(port.loc[t1, "ret"]))]
    log("\n".join(L))
    return gross + adj - cost, float(port.loc[t1, "ret"])


# ================================================================== steps 3-7
def admitted(galt):
    S = SP.load()
    ids = [k for k in sorted(S) if k != "S17" and (k not in SP.GALT_DEPENDENT or galt == "counted")]
    return S, ids


def returns_dict(targets, menu):
    d = {k: targets[k] for k in targets.columns}
    for k in menu.columns:
        d.setdefault(k, menu[k])
    return d


def facts(out, galt, log=print):
    sc, T = load_scores(out), load_frame(out, "targets.csv")
    S, ids = admitted(galt)
    last = str(T.index[-1])
    L = ["# Trigger-only facts (2.1 step 3; no return value is read)", "",
         "Counted = counted, switch-on in the half, window complete inside the half and a line at the switch-on month "
         "(2.22 S2). Galt: %s." % galt, "",
         "| situation | version | half | first scorable | line start | scorable months | episodes | counted | "
         "complete with a line | complete without a line | smallest placebo p | too few |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for sid in ids:
        tk, d, h = S[sid]["main"]
        av, ls = E.target_avail(T[tk], h)
        tf = E.trigger_facts(S[sid], sc, last, av, ls)
        for (v, hn), x in tf.items():
            L.append("| %s | %s | %s | %s | %s | %d | %d | %d | %d | %d | %s | %s |" % (
                sid, v, hn, x["first_scorable"], x["line_start"], x["scorable_months"], x["episodes"], x["counted"],
                x["counted_complete"], x["complete_without_line"], "%.4f" % x["min_attainable_p"]
                if x["min_attainable_p"] == x["min_attainable_p"] else "n/a", "yes" if x["too_few"] else "no"))
    L += ["", "S17's trigger facts are printed first by mon_s17_v1 on WRDS. S15/S16: %s." % (
        "admitted" if galt == "counted" else "dropped (Galt not counted)")]
    _w(out, "trigger_facts.md", "\n".join(L) + "\n")
    log("\n".join(L))


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k) if not isinstance(k, tuple) else "|".join(map(str, k)): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if x != x else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.Period):
        return str(x)
    return x


def history(out, galt, log=print):
    """2.1 step 4: read-outs, placebo, intervals, both halves, other cells, yardstick, misses, behaving line, outside
    checks, per-situation move test on 1975-2010 (raw one-sided p). Holm for labels and moves waits for S17 (step 6)."""
    sc, T, R, FD = load_scores(out), load_frame(out, "targets.csv"), load_frame(out, "menu.csv"), \
        load_frame(out, "menu_first.csv")
    S, ids = admitted(galt)
    last = str(T.index[-1])
    rets = returns_dict(T, R)
    states, firsts = {}, {}
    res = {"runner": VERSION, "galt": galt, "last": last, "situations": {}}
    for sid in ids:
        sit = S[sid]
        tk, d, h = sit["main"]
        tg = E.Target(T[tk], h, d)
        one = {"main": {}, "yardstick": {}, "other": {}, "bae": {}}
        for v in ("with", "without"):
            path, first = E.state_path(sc, SP.version_legs(sit, v))
            if v == sit["deciding"]:
                states[sid], firsts[sid] = path, first
            for hn, half in E.halves(last).items():
                one["main"]["%s|%s" % (v, hn)] = E.evaluate(path, first, tg, half, h)
        ma = E.ma_path(T[tk], d)
        for hn, half in E.halves(last).items():
            one["yardstick"][hn] = E.evaluate(ma, ma.first_valid_index(), tg, half, h, with_placebo=False)
        dp, df_ = states[sid], firsts[sid]
        for (k2, d2) in sorted(set(sit["other"]) | {(tk, d)}):
            if k2 not in rets:
                continue
            for h2 in SP.HORIZONS:
                t2 = E.Target(rets[k2], h2, d2)
                for hn, half in E.halves(last).items():
                    e = E.evaluate(dp, df_, t2, half, h2, with_placebo=False)
                    one["other"]["%s|%s|%d|%s" % (k2, d2, h2, hn)] = {x: e[x] for x in ("episodes", "hit_rate", "usual")}
        bs, bb, exp = SP.BAE_FIRST[sid]
        if bs in rets:
            lr = E.logret(rets[bs], rets.get(bb) if bb else None)
            eps = E.counted(E.episodes(dp, df_), h)
            for hn, half in E.halves(last).items():
                one["bae"][hn] = E.bae_line(eps, lr, tg.hit.to_dict(), exp, half)
        res["situations"][sid] = one
        log("history %s done" % sid)
    # misses per fall target and half
    falls_by = {}
    for sid in ids:
        sit = S[sid]
        for k2, d2 in set(sit["other"]) | {sit["main"][:2]}:
            if d2 == "fall":
                eps = E.counted(E.episodes(states[sid], firsts[sid]), sit["main"][2])
                falls_by.setdefault(k2, {})[sid] = [e["on"] for e in eps if e["counted"]]
    res["misses"] = {}
    for k2, so in falls_by.items():
        cl = E.classify_misses(E.fall_episodes(T[k2] if k2 in T else R[k2]), so)
        for hn, half in E.halves(last).items():
            x = [c for c in cl if E.in_half(c["peak"], half)]
            res["misses"]["%s|%s" % (k2, hn)] = {"falls": len(x), "early": sum(1 for c in x if c["early"]),
                                                 "late": sum(1 for c in x if c["late"] and not c["early"]),
                                                 "miss": sum(1 for c in x if c["miss"])}
    # outside checks (descriptive)
    fs, fr = load_frame(out, "foreign_scores.csv"), load_frame(out, "foreign_returns.csv")
    res["outside"] = {}
    for sid in ("S03", "S10"):
        if sid not in ids:
            continue
        sit = S[sid]
        tk, d, h = sit["main"]
        units = {}
        for cc in IN.COUNTRIES:
            if cc not in fr or fr[cc].notna().sum() == 0:
                continue
            csc = pd.DataFrame({c.split(":")[1]: fs[c] for c in fs.columns if c.startswith(cc + ":")})
            path, first = E.state_path(csc, sit["legs_without"])
            tg = E.Target(fr[cc], h, d)
            units[cc] = (path, first, tg)
            for hn, half in E.halves(last).items():
                res["outside"]["%s|%s|%s" % (sid, cc, hn)] = E.evaluate(path, first, tg, half, h)
        for hn, half in E.halves(last).items():
            if units:
                res["outside"]["%s|pooled|%s" % (sid, hn)] = E.pooled_eval(units, half, h)
    # move tests on 1975-2010, raw p (k = 1 decisive; k = 0, one-month delay, 2x costs beside)
    rf = R["tbills"]
    res["moves"] = {}
    risk = [s for s in ids if S[s]["kind"] == "risk"]
    for sid in ids:
        n_d = res["situations"][sid]["main"]["%s|design" % S[sid]["deciding"]]["episodes"]
        if n_d < SP.MIN_EPISODES:
            res["moves"][sid] = {"family": False, "counted_design": n_d}
            continue
        ctx = risk if sid == "S12" else None
        row = {"family": True, "counted_design": n_d}
        for lag, cm in (("k1", 1.0), ("k0", 1.0), ("m1", 1.0), ("k1", 2.0)):
            a, b = pd.Period(SP.DESIGN[0], "M"), pd.Period(SP.DESIGN[1], "M")
            pb = P.run_portfolio(R, states, list(ctx or []), FD, cost_mult=cm, lag=lag)
            pc = P.run_portfolio(R, states, list(ctx or []) + [sid], FD, cost_mult=cm, lag=lag)
            sel = lambda x: x[(x.index >= a) & (x.index <= b)]
            row["%s_x%d" % (lag, cm)] = P.paired_sr_test(sel(P.excess(pb, rf)), sel(P.excess(pc, rf)))
        if sid == "S12":
            alone = {"S12a": SP.mv(SP.leg(1, ["tsy_7_10"], {"us_stocks": 1}, fallback=None))}
            SP.MOVES.update(alone)
            st2 = dict(states, S12a=states["S12"])
            pb = P.run_portfolio(R, st2, [], FD)
            pc = P.run_portfolio(R, st2, ["S12a"], FD)
            sel = lambda x: x[(x.index >= pd.Period(SP.DESIGN[0], "M")) & (x.index <= pd.Period(SP.DESIGN[1], "M"))]
            row["alone_reported"] = P.paired_sr_test(sel(P.excess(pb, rf)), sel(P.excess(pc, rf)))
            SP.MOVES.pop("S12a")
            row["context_note"] = "context = admitted risk situations %s; S17's states stay in WRDS" % risk
        res["moves"][sid] = row
    st = pd.DataFrame({k: v for k, v in states.items()})
    _w(out, "states_deciding.csv", _csv(st))
    _w(out, "history.json", json.dumps(_jsonable(res), indent=1))
    log("history written: %s (labels and move selection wait for S17: --step select)" % os.path.join(out, "history.json"))
    return res


def s17_label(x, p_holm):
    """S17 label (2.22 M4 S17 form) from the WRDS statistics typed into s17_result.json."""
    n, k, u, lo, hi = x["episodes"], x["hits"], x["usual"], x["ci"][0], x["ci"][1]
    if n < SP.MIN_EPISODES:
        return "too few cases"
    if p_holm == p_holm and p_holm < 0.05 and lo == lo and lo > 0:
        return "shown"
    if n >= 10 and hi == hi and hi < SP.NOT_WORK and E.cp_upper(k, n) - u < SP.NOT_WORK:
        return "shown not to work"
    return "undecided"


def select(out, galt, s17_path=None, s17_missing=False, log=print):
    """2.1 step 6: complete the families with S17, Holm, labels, the selected set (2.12)."""
    H = json.load(open(os.path.join(out, "history.json")))
    S, ids = admitted(galt)
    if s17_path:
        s17 = json.load(open(s17_path))
    elif s17_missing:
        s17 = {"missing": True}
    else:
        raise SystemExit("S17's WRDS statistics are needed (--s17 FILE) or, after 60 days without a result, "
                         "--s17-missing (2.17)")
    labels, rows = {}, {}
    for half in ("design", "second"):
        pv, ns = {}, {}
        for sid in ids:
            x = H["situations"][sid]["main"]["%s|%s" % (S[sid]["deciding"], half)]
            ns[sid] = x["episodes"]
            if x["episodes"] >= SP.MIN_EPISODES:
                pv[sid] = x["placebo_p"] if x["placebo_p"] is not None else float("nan")
        if not s17.get("missing") and s17.get(half):
            ns["S17"] = s17[half]["episodes"]
            if ns["S17"] >= SP.MIN_EPISODES:
                pv["S17"] = s17[half]["placebo_p"] if s17[half]["placebo_p"] is not None else float("nan")
        adj = E.holm(pv)
        for sid in ids:
            x = H["situations"][sid]["main"]["%s|%s" % (S[sid]["deciding"], half)]
            ci = tuple(float("nan") if c is None else c for c in x["ci"])
            labels[(sid, half)] = E.label(x["episodes"], x["hits"], x["usual"] if x["usual"] is not None else float("nan"),
                                          ci, adj.get(sid, float("nan")))
            rows[(sid, half)] = (x, adj.get(sid))
        if not s17.get("missing") and s17.get(half):
            labels[("S17", half)] = s17_label(s17[half], adj.get("S17", float("nan")))
            rows[("S17", half)] = (s17[half], adj.get("S17"))
    move_p, counted = {}, {}
    for sid in ids:
        m = H["moves"][sid]
        counted[sid] = m["counted_design"]
        if m.get("family"):
            move_p[sid] = m["k1_x1"]["p"]
    if s17.get("missing"):
        move_p["S17"], counted["S17"] = 1.0, SP.MIN_EPISODES       # enters the family with p = 1 (2.17)
        labels[("S17", "design")] = "no result (60 days): p = 1"
    else:
        counted["S17"] = s17["design"]["episodes"]
        if counted["S17"] >= SP.MIN_EPISODES:
            move_p["S17"] = s17["move_p_design"]
    dl = {sid: labels.get((sid, "design")) for sid in list(ids) + ["S17"]}
    sel, adjm = P.select(dl, move_p, counted)
    outj = {"runner": VERSION, "galt": galt, "selected": sel, "move_p_holm": adjm,
            "labels": {"%s|%s" % k: v for k, v in labels.items()}, "s17": "missing (p = 1)" if s17.get("missing") else "present"}
    _w(out, "selected.json", json.dumps(_jsonable(outj), indent=1))
    L = ["# Selection (2.1 step 6; 2.12)", "", "Selected set: %s" % (sel or "NONE: the monitor portfolio = the baseline"),
         "", "| situation | design label | second-half label | move p (raw) | move p (Holm) | counted design |",
         "|---|---|---|---|---|---|"]
    for sid in list(ids) + ["S17"]:
        L.append("| %s | %s | %s | %s | %s | %s |" % (sid, labels.get((sid, "design")), labels.get((sid, "second")),
                                                     move_p.get(sid), adjm.get(sid), counted.get(sid)))
    _w(out, "selection.md", "\n".join(L) + "\n")
    log("\n".join(L))
    return outj


def portfolio(out, galt, log=print):
    """2.1 step 7: the monitor portfolio from the selected set (2.13), both halves; with S17 selected the decisive
    history runs in WRDS (mon_s17_port_v1) and this writes its public inputs."""
    sel = json.load(open(os.path.join(out, "selected.json")))["selected"]
    R, FD = load_frame(out, "menu.csv"), load_frame(out, "menu_first.csv")
    st = load_frame(out, "states_deciding.csv")
    fs = json.load(open(os.path.join(out, "fund_start.json")))
    states = {c: st[c] for c in st.columns}
    rf = R["tbills"]
    last = str(R.index[-1])
    loc = [s for s in sel if s != "S17"]
    L = ["# Monitor portfolio (2.1 step 7; 2.13)", "", "Selected: %s%s" % (
        sel or "none", " (S17's move runs in WRDS: mon_s17_port_v1; lines below are WITHOUT S17)" if "S17" in sel else ""),
        ""]
    if "S17" in sel:
        _w(out, "port_states.csv", _csv(st[[c for c in loc if c in st.columns]]))
        L.append("WRDS inputs: port_states.csv, menu.csv, menu_first.csv, fund_start.json (build_mon_s17_inputs.py)")
    mc = load_frame(out, "compass_line.csv")["mc_502"] if os.path.exists(os.path.join(out, "compass_line.csv")) else None
    for hn, half in E.halves(last).items():
        a, b = pd.Period(half[0], "M"), pd.Period(half[1], "M")
        cut = lambda x: x[(x.index >= a) & (x.index <= b)]
        for lag, cm in (("k1", 1.0), ("k0", 1.0), ("m1", 1.0), ("k1", 2.0)):
            pb = cut(P.run_portfolio(R, states, [], FD, cost_mult=cm, lag=lag, fund_start=fs))
            pc = cut(P.run_portfolio(R, states, loc, FD, cost_mult=cm, lag=lag, fund_start=fs))
            t = P.paired_sr_test(P.excess(pb, rf), P.excess(pc, rf))
            reading = P.oos_from_test(t, loc) if hn == "second" else "in-sample: these years chose the moves"
            L.append("%s %s costs x%d: baseline %s | monitor %s | dSR %s [%s, %s] -> %s" % (
                hn, {"k1": "k = 1 (decisive)", "k0": "k = 0", "m1": "one-month delay"}[lag], cm,
                P.port_stats(pb, rf), P.port_stats(pc, rf), t["dsr"], t["ci90"][0], t["ci90"][1], reading))
        if mc is not None:
            m = cut(mc.dropna())
            if len(m):
                L.append("%s Macro Compass 5.0.2 (tuned on the whole history: not a test): Sharpe %s, months %d" % (
                    hn, P.sharpe((m - rf.reindex(m.index)).dropna()), len(m)))
    if loc:
        H = json.load(open(os.path.join(out, "history.json")))
        S, _ = admitted(galt)
        pv = {s: H["situations"][s]["main"]["%s|second" % S[s]["deciding"]]["placebo_p"] for s in loc}
        adj = E.holm({k: (v if v is not None else float("nan")) for k, v in pv.items()})
        a, b = pd.Period(SP.SECOND_START, "M"), pd.Period(last, "M")
        for s in loc:
            x = H["situations"][s]["main"]["%s|second" % S[s]["deciding"]]
            ci = tuple(float("nan") if c is None else c for c in x["ci"])
            lab = E.label(x["episodes"], x["hits"], x["usual"] if x["usual"] is not None else float("nan"), ci, adj[s])
            pb = P.run_portfolio(R, states, [], FD)
            pc = P.run_portfolio(R, states, [s], FD)
            sel_ = lambda x: x[(x.index >= a) & (x.index <= b)]
            t = P.paired_sr_test(sel_(P.excess(pb, rf)), sel_(P.excess(pc, rf)))
            L.append("OOS %s: label %s (Holm within the selected set); move dSR %s 90%% [%s, %s]" % (
                s, lab, t["dsr"], t["ci90"][0], t["ci90"][1]))
    _w(out, "portfolio.md", "\n".join(str(x) for x in L) + "\n")
    log("\n".join(str(x) for x in L))


# ================================================================== CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default=os.path.join("cache", "macro", "raw"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--last")
    ap.add_argument("--truncation", action="store_true")
    ap.add_argument("--explain-month")
    ap.add_argument("--facts", action="store_true")
    ap.add_argument("--galt", choices=("counted", "not-counted"))
    ap.add_argument("--run-outcomes", action="store_true")
    ap.add_argument("--step", choices=("history", "select", "portfolio"))
    ap.add_argument("--s17")
    ap.add_argument("--s17-missing", action="store_true")
    ap.add_argument("--skip-build", action="store_true", help="reuse the inputs already in OUT")
    a = ap.parse_args(argv)
    if a.truncation:
        sys.exit(0 if truncation(a.raw, a.last) else 1)
    if not a.skip_build:
        build_inputs(a.raw, a.out, a.last)
    if a.explain_month:
        explain_month(load_frame(a.out, "menu.csv"), load_frame(a.out, "menu_first.csv"), a.explain_month)
    if a.facts:
        if not a.galt:
            raise SystemExit("--facts needs --galt counted|not-counted (the committed Galt record, 2.1 step 1)")
        facts(a.out, a.galt)
    if a.step and not a.run_outcomes:
        raise SystemExit("--step computes outcomes: it needs --run-outcomes (only after 2.1 steps 1, 2, 2b, 3)")
    if a.run_outcomes:
        if not a.galt or not a.step:
            raise SystemExit("--run-outcomes needs --galt and --step")
        if a.step == "history":
            history(a.out, a.galt)
        elif a.step == "select":
            select(a.out, a.galt, a.s17, a.s17_missing)
        else:
            portfolio(a.out, a.galt)


if __name__ == "__main__":
    main()
