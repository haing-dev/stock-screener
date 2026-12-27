"""gm_live week: the Saturday estimate of the ten lines (gm/CHANGES.md "Strategy record ...", item 8, registered
2026-12-06 in a7cbf2f BEFORE this code). DRAFT: runs only once tools/gm_live/gm_week.yml.draft is copied into
.github/workflows after an independent check. Estimates only: never written to the ledger.

python -m tools.gm_live.week OUT_DIR [--raw RAW_DIR] [--prev PATH] [--today YYYY-MM-DD]
  --prev  the previous week.json (its 'history' is carried: the last estimate of each month, so the pages can show the
          gap to the official figure once)

For each line: the positions of the latest decision (the engine on the refreshed data; decision month = gm_live's
live.decision_month, amendment A4) marked with free daily price returns. month so far = trading days after the trade
day (first NYSE day of the next month) through the latest day; last week = the most recent complete Monday-Friday
week (trading days after the Friday before it through its Friday), not before the trade day. Estimate = held
size x sum over markets of position x compounded daily price return. Left out: carry income, interest on cash and
trading costs (card 4 R1 includes its own costs). Share of risk covered = sum |position x volatility| over markets with
a price on the latest day / sum over all held markets. The 14 MSCI-source stock markets use their country fund's daily
price (D_<fund>.csv) in local currency where gm.daily has the currency's daily change, else in dollars (flagged).

Data entry D4 (gm/CHANGES.md, item 9): with --store DIR (a checkout of branch gm-price-store) the 78 Yahoo files are
rebuilt from the store as in the monthly run (tools/gm_live/store.py) before anything is computed, and the decision month
is never an unsettled month (the monthly run's rule), so the decision month and positions equal the monthly run's on
the same store and other inputs. The weekly run NEVER appends to the store. Without --store nothing changes.

Data entry D6 (gm/CHANGES.md, registered 2026-12-22; NOT IN FORCE until its item 11 is done): with --d6 (needs --store;
week.py has no --d5, the weekly estimate is outside D5) the engine reads the UK 3-month rate as the monthly run does
(tools/gm_live/d6.py: stored months, then a readable fetch; splice from M; fallback per month). Read only: the weekly
run never appends to rates/boe_ois3m_GB.csv. With --d6 it refuses to run while SPLICE_M is unset (code check M3) and
when --d6-latest names a decision on or after SPLICE_M that no D6 run wrote (S5). Without --d6 nothing changes.
"""
import argparse
import datetime as dt
import json
import os
import sys
import traceback

from . import live as L
from . import record as RC

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

VERSION = "gm_live-week-1.1.0"   # 1.1.0: amendment A4 (decision month, last complete week, coverage per window)
D4_VERSION = "gm_live-week-1.2.0-d4"   # used ONLY with --store (data entry D4 item 9)
D6_VERSION = "gm_live-week-1.3.1-d4"   # 1.3.1: code check M3 / S5 refusals; used ONLY with --d6 (data entry D6 item 9; needs --store)
LEFT_OUT = "carry income, interest on cash and trading costs (card 4 R1 includes its costs)"


def fund_fx(P):
    """{stock market: (fund, fx market or None)} for the 14 MSCI-source markets (gm.panel EQUITY / FXM)."""
    cur_fx = {c: k for k, (c, *_r) in P.FXM.items()}
    out = {}
    for k in sorted(L.REPORTED_ONLY):
        etf, _ix, cur, _cc, _d = P.EQUITY[k]
        out[k] = (etf, cur_fx.get(cur))
    return out


def daily_returns(M, D):
    """Daily price returns by market (gm.execution.price_returns) with the 14 MSCI-source stock markets replaced by
    their fund's daily return in local currency. -> (DataFrame, {market: note})."""
    from gm import execution as EX
    P, DL = M["P"], M["DL"]
    pr = EX.price_returns(D)
    notes = {}
    for k, (etf, fxk) in fund_fx(P).items():
        if not etf:
            continue
        v = RC._quiet(DL.yahoo_daily, etf)
        if v is None or not len(v.dropna()):
            notes[k] = "no daily fund price"
            continue
        v = v.dropna()
        v.index = pd.DatetimeIndex(v.index).normalize()
        v = v[~v.index.duplicated(keep="last")].sort_index()
        r = (v / v.shift(1) - 1).iloc[1:]
        if fxk is not None and fxk in D.columns:
            fx = np.expm1(D[fxk]).reindex(r.index)
            r = (1 + r) / (1 + fx) - 1
        else:
            notes[k] = "fund price in dollars (no daily currency rate)"
        pr = pr.reindex(pr.index.union(r.index))
        pr[k] = r.reindex(pr.index)
    return pr.sort_index(), notes


def windows(days, today):
    """-> dict latest, decision (Period), trade_day, month (from, to), week (from, to) on the trading days."""
    days = pd.DatetimeIndex(days).normalize().unique().sort_values()
    days = days[days <= pd.Timestamp(today)]
    latest = days.max()
    cur = latest.to_period("M")
    prev_fri = latest - pd.Timedelta(days=(latest.dayofweek - 4) % 7 or 7)
    # amendment A4: "last week" = the most recent complete Monday-Friday week (its Friday on or before the latest day)
    wk_end = latest - pd.Timedelta(days=(latest.dayofweek - 4) % 7)
    wk_start = wk_end - pd.Timedelta(days=7)                 # trading days strictly after it
    wk_last = days[days <= wk_end].max() if (days <= wk_end).any() else None
    return {"latest": latest, "cur": cur, "prev_friday": prev_fri, "days": days, "week_end": wk_end,
            "week_after": wk_start, "week_last": wk_last}


def compounded(pr, k, a, b):
    """Compounded daily price return of market k over trading days strictly after a through b (None = no price)."""
    if k not in pr.columns:
        return None
    x = pr[k].loc[(pr.index > a) & (pr.index <= b)].dropna()
    return float(np.prod(1 + x.values) - 1) if len(x) else 0.0


def estimate(pos, vol, pr, a, b, factor=1.0):
    """-> (estimate, share of risk covered, markets held, markets without a price on day b, the latest day)."""
    est, tot, cov, held, miss = 0.0, 0.0, 0.0, 0, []
    for k, x in pos.items():
        if x == 0 or x != x:
            continue
        held += 1
        r = compounded(pr, k, a, b)
        w = abs(x * vol.get(k, np.nan)) if vol is not None and vol.get(k, np.nan) == vol.get(k, np.nan) else abs(x)
        tot += w
        ok = k in pr.columns and b in pr.index and pd.notna(pr.at[b, k])
        if ok:
            cov += w
        else:
            miss.append(k)
        if r is not None:
            est += x * r
    return factor * est, (cov / tot if tot > 0 else None), held, sorted(miss)


def c4r1_window(view, gspc, upto):
    """card 4 R1's monthly net (holdout.card4_r1) on the view with days and prices cut at `upto`; the S&P's daily
    excess return completed with its daily price return where the month has no panel return yet."""
    import holdout as HO
    lv = gspc.dropna().copy()
    lv.index = pd.DatetimeIndex(lv.index).normalize()
    lv = lv[~lv.index.duplicated(keep="last")].sort_index()
    lv = lv[lv.index <= upto]
    days = pd.DatetimeIndex(view["days"])
    days = days[days <= upto]
    pr = (lv / lv.shift(1) - 1)
    e = view["e"].reindex(pr.index).combine_first(pr)
    v = dict(view, days=days, gspc=lv, e=e)
    return HO.card4_r1(v)


def run(args):
    if args.d6:                                                  # D6 code check M3 / S5 (week.py is never a dry run)
        from . import d6 as D6
        if D6.SPLICE_M is None:
            raise ValueError("--d6 needs SPLICE_M, set only by the switch-on commit (data entry D6 item 11 (f)); the "
                             "weekly estimate is never a dry run, so it never takes M from --d6-latest")
        D6.live_guard(args.d6_latest, dry_run=False)
    os.makedirs(args.out, exist_ok=True)
    run_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    today = pd.Timestamp(args.today) if args.today else pd.Timestamp(dt.datetime.now(dt.timezone.utc).date())
    prev = {}
    if args.prev and os.path.exists(args.prev):
        with open(args.prev, encoding="utf-8") as f:
            prev = json.load(f)
    M = L.setup(args.raw)
    from gm import daily as DLm
    from gm import execution as EX
    import b2_batch as B2
    gs = RC._quiet(DLm.yahoo_daily, "^GSPC")
    days0 = EX.nyse_days(seal=None, gspc=gs)
    if args.d6 and not args.store:
        raise ValueError("--d6 is for runs with --store (data entry D6 item 9)")
    d4 = RC.d4_prepare(args, days0, today) if args.store else None   # D4 item 9: read only, never appended
    tool = D6_VERSION if args.d6 else D4_VERSION if d4 is not None else VERSION
    d6 = None
    if args.d6:                                                  # D6 item 9: the monthly run's reading, never appended
        from . import d6 as D6
        d6 = D6.prepare(args.raw, args.store, days0, args.d6_latest)
    _rows, fills = RC._quiet(RC.fill_plan, M["P"], M["DL"], days0)
    res = RC.run_lines(M, args.raw, fills) if d6 is None else RC.run_lines(M, args.raw, fills, d6=d6)
    run_ = res["run"]
    W = windows(run_["days"], today)
    latest, cur = W["latest"], W["cur"]
    fd = RC.first_days(W["days"])
    pos_b = res["runs"]["book"]["pos"]
    dec = L.decision_month(run_["R"], run_["days"], pos_b, latest + pd.Timedelta(days=1))   # amendment A4
    if d4 is not None:                                       # D4 item 9: the monthly run's rule (never unsettled)
        from . import store as ST
        dec, d4["too_fresh"] = ST.decide(L.decision_month, run_["R"], run_["days"], pos_b,
                                         latest + pd.Timedelta(days=1), today)
    out = {"tool": tool, "run_utc": run_utc, "latest_day": str(latest.date()), "left_out": LEFT_OUT,
           "decision": str(dec) if dec is not None else None, "lines": {}, "notes": {}, "history": prev.get("history", {})}
    if d4 is not None:
        out["d4"] = {"store_commit": d4["commit"], "manifest_sha256": d4["manifest"],
                     "too_fresh": str(d4["too_fresh"]) if d4["too_fresh"] is not None else None,
                     "named": {n: c["info"]["named"] for n, c in d4["rb"]["files"].items() if c["info"]["named"]}}
    if d6 is not None:                                           # D6: what the engine read (no value printed)
        out["d6"] = {"M": d6["M"], "how": d6["how"], "used": run_["d6_used"], "fallback": run_["uk_gaps"],
                     "readable": d6["readable"], "unreadable": d6["guard"]["unreadable"]}
    if dec is None or (dec + 1) != cur or cur not in fd.index:
        out["state"] = "no estimate yet: the decision for this month is not on file"
    else:
        trade = pd.Timestamp(fd[cur]).normalize()
        wk_from = max(W["week_after"], trade)
        wk_to = W["week_last"] if W["week_last"] is not None else latest
        has_wk = wk_to > wk_from
        out.update(state="ok", month=str(cur), trade_day=str(trade.date()),
                   week_from=str((wk_from + pd.Timedelta(days=1)).date()) if has_wk else None,
                   week_to=str(wk_to.date()) if has_wk else None)
        pr, notes = daily_returns(M, run_["D"])
        out["notes"] = notes
        for ln in ("book", "base") + RC.PODS:
            r = res["runs"][ln]
            p = r["pos"].loc[dec].fillna(0) if dec in r["pos"].index else pd.Series(dtype=float)
            v = r["vol"].loc[dec] if r.get("vol") is not None and dec in r["vol"].index else None
            m_est, cov, n, miss = estimate(p, v, pr, trade, latest, 1.0)
            w_est, wcov, _n, _m = estimate(p, v, pr, wk_from, wk_to, 1.0) if has_wk else (None, None, 0, [])
            out["lines"][ln] = {"month_so_far": m_est, "week": w_est, "covered": cov, "covered_week": wcov,
                                "markets": n, "no_price": miss}
        cv = res["card"]["view"]["vol"]
        vrow = cv.loc[dec] if dec in cv.index else None
        for c, pos in res["card"]["pos"].items():
            p = pos.loc[dec].fillna(0) if dec in pos.index else pd.Series(dtype=float)
            m_est, cov, n, miss = estimate(p, vrow, pr, trade, latest, B2.HELD)
            w_est, wcov, _n, _m = estimate(p, vrow, pr, wk_from, wk_to, B2.HELD) if has_wk else (None, None, 0, [])
            out["lines"][c] = {"month_so_far": m_est, "week": w_est, "covered": cov, "covered_week": wcov,
                               "markets": n, "no_price": miss}
        full = c4r1_window(res["card"]["view"], res["gspc"], latest)
        mf = float(full["net"].get(cur, 0.0))
        wk = None
        if has_wk:
            end = c4r1_window(res["card"]["view"], res["gspc"], wk_to)
            cut = c4r1_window(res["card"]["view"], res["gspc"], wk_from)
            wk = float(sum(end["net"].get(t, 0.0) - cut["net"].get(t, 0.0) for t in end["net"].index if t >= cur))
        on = bool(full["held"].get(cur, False))
        out["lines"]["c4r1"] = {"month_so_far": mf, "week": wk, "covered": 1.0 if on else None,
                                "covered_week": (1.0 if on else None) if has_wk else None,
                                "markets": 1 if on else 0, "no_price": []}
        spx_m = compounded(pr, "eq_us_spx", trade, latest)
        spx_w = compounded(pr, "eq_us_spx", wk_from, wk_to) if has_wk else None
        out["spx"] = {"month_so_far": spx_m, "week": spx_w}
        hist = out["history"].setdefault(str(cur), {})
        for k, v in out["lines"].items():
            hist[k] = {"estimate": v["month_so_far"], "as_of": str(latest.date())}
        hist["spx"] = {"estimate": spx_m, "as_of": str(latest.date())}
    with open(os.path.join(args.out, "week.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, default=float)
    lines = ["# Global Macro Book: weekly estimate", "", "Run %s UTC by %s. ESTIMATE, not the official monthly figure; "
             "left out: %s." % (run_utc, tool, out["left_out"]), "", "State: %s" % out.get("state")]
    if d4 is not None:
        lines += ["", "Monthly prices of the 78 Yahoo files from the price store (data entry D4), commit %s; read only." %
                  d4["commit"]]
        if d4["too_fresh"] is not None:
            lines.append("Month too fresh to store: %s; positions are the decision of %s, as in the monthly run." % (
                d4["too_fresh"], dec))
    if d6 is not None:
        gaps = run_["uk_gaps"]
        lines.append("UK 3-month rate from the Bank of England's 3-month OIS rate from %s (data entry D6, %s); months "
                     "spliced %s; months under the fallback %s; read only." % (
                         d6["M"], d6["how"], ", ".join(run_["d6_used"]) or "none",
                         ", ".join("%s..%s" % (a, b or "on") for a, b in gaps) or "none"))
    if out.get("state") == "ok":
        lines += ["", "Month %s, positions decided at the end of %s, traded %s; week %s..%s." % (
            out["month"], out["decision"], out["trade_day"], out["week_from"], out["week_to"]), "",
            "| Line | Last week | Month so far | Risk covered (month) |", "|---|---|---|---|"]
        for k, v in out["lines"].items():
            lines.append("| %s | %s | %+.2f%% | %s |" % (RC.NAMES[k], "%+.2f%%" % (100 * v["week"]) if v["week"] is not None
                                                       else "n/a", 100 * v["month_so_far"],
                                                         "%.0f%%" % (100 * v["covered"]) if v["covered"] is not None
                                                         else "n/a"))
        lines.append("| S&P 500 (price) | %+.2f%% | %+.2f%% | |" % (100 * (out["spx"]["week"] or 0),
                                                                    100 * (out["spx"]["month_so_far"] or 0)))
    with open(os.path.join(args.out, "week.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def parse_args(argv):
    ap = argparse.ArgumentParser(prog="python -m tools.gm_live.week")
    ap.add_argument("out")
    ap.add_argument("--raw", default=os.path.join(L.REPO, "cache", "macro", "raw"))
    ap.add_argument("--prev", default=None)
    ap.add_argument("--today", default=None)
    ap.add_argument("--store", default=None, help="data entry D4: a checkout of branch gm-price-store (read only)")
    ap.add_argument("--fresh-dir", default=None, help="D4: where the fresh Y files are moved (default OUT/d4_fresh)")
    ap.add_argument("--d6", action="store_true", help="data entry D6 (needs --store): UK 3-month rate from the Bank of "
                                                     "England's 3-month OIS rate from month M on (read only)")
    ap.add_argument("--d6-latest", default=None, help="D6: the previous latest.json of gm-live-record (checked by "
                                                      "the S5 guard only; M is SPLICE_M)")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return run(args)
    except Exception:                                            # noqa: BLE001
        traceback.print_exc()
        return 2


if __name__ == "__main__":
    sys.exit(main())
