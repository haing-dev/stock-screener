"""Tests T1-T10 of data entry D4 (gm/CHANGES.md, first entry; referee review REFEREE_D4_PRICE_STORE.md section 6):
the append-only price store of the 78 Yahoo files, tools/gm_live/store.py, and its wiring in record.py / week.py.

T1  seed round trip: all 78 files, every month up to 2026-09 equal value or equal gap (frozen inputs; SKIP without them)
T2  positions gate on the frozen inputs read through the store: largest difference 0.0000 in every rule (frozen inputs,
    one engine run; SKIP without them)
T3  truncation: a store and rebuilt files made from inputs cut at a date leave every earlier stored value unchanged
T4  append-only: revised old values, extra old months, missing months, a dividend re-scale (k = 0.98), a split (k = 8),
    a missing file and a new symbol: no stored row changes or disappears; k printed
T5  settled months: runs on a month's last NYSE day, +1 and +2 calendar days: stored only at +2 with the next month's
    first NYSE day present; a monthly run does not decide from an unsettled month
T5b a run dated the 25th: the current month's bar, the live row filed under the next month: used, never stored
T6  Sunday month: bar missing, daily close present -> daily close stored ('daily close'); daily file failing the match
    -> bar; both missing -> open, printed, closed by a later run
T7  invariant: after a PASS run every settled month's price behind an official row is in the store (planted misses)
T8  push order: a moved branch head stops the push; a failed push is reported; in the draft workflow the store is pushed
    first and a failed store push leaves both ledgers unpushed (ERROR); the dry-run workflow pushes nothing but its
    own branch
T9  weekly: reads the store, writes nothing to it; the same rebuilt files and decision month as the monthly run
T10 reproduction: with D4 on and fresh files = frozen files, every panel cell and every engine line up to 2026-09 equals
    D4 off; record.py without --store keeps gm_live-2.3.1 as its tool (frozen inputs for the engine part; SKIP without)
T11 (D4 item 11 (b), check MUST 1) a positions-gate FAIL with --store and new S&P / cash months ends FAIL (exit 0, the
    gate report in status.md), writes no returns row, no ledger row, no d4_append.csv; the store is untouched
T12 end to end (check SHOULD 1): record.run --store on a world whose fresh files differ from the store in old months;
    the same run with the method before D4 patched out gives the same decision month, ledger, lines, deciding gate and
    d4_append.csv; the method before D4 inside the D4 run equals a run without --store on the same fresh files
T11 and T12 need the frozen inputs AND the card input files of branch macro-data at commit 264d0a2 (read from git;
SKIP otherwise); about 6 minutes (four record runs).
Invented files everywhere except T1, T2, T10, T11, T12 (frozen inputs + invented later months). No network.

python3 tests/gm_store_smoke.py      (also run from tests/run_tests.py)
"""
import contextlib
import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from tools.gm_live import store as ST  # noqa: E402

CACHE = os.path.join(ROOT, "cache", "macro", "raw")


def P_(x):
    return pd.Period(x, "M")


def _have_cache():
    if not os.path.isdir(os.path.join(CACHE, "research")):
        return False
    for n, w in ST.scope():
        if not os.path.exists(os.path.join(CACHE, "research", n) if w == "research" else os.path.join(CACHE, n)):
            return False
    return True


def tree_sha(d):
    h = hashlib.sha256()
    for dp, dn, fs in sorted(os.walk(d)):
        dn[:] = sorted(x for x in dn if x != ".git")
        for f in sorted(fs):
            p = os.path.join(dp, f)
            h.update(os.path.relpath(p, d).encode() + b"\0" + open(p, "rb").read())
    return h.hexdigest()


# =====================================================================================================================
# an invented world: 78 Y files, daily files for the 16 front futures, ^GSPC days
# =====================================================================================================================
SUNDAY = ("2025-06", "2026-02", "2026-03", "2026-11")     # months that start on a Sunday in the window


class World:
    def __init__(self, tmp, end="2026-12-04"):
        self.tmp = tmp
        self.days = pd.bdate_range("2024-01-01", end)
        self.names = ST.scope_names()
        self.where = dict(ST.scope())
        self.kf = ST.kind_f_names()
        self.px = {}
        for i, n in enumerate(self.names):
            t = np.arange(len(self.days))
            self.px[n] = pd.Series(50.0 + 3 * i + 0.01 * t + 0.5 * np.sin(t / (7.0 + i % 5)), index=self.days).round(6)

    def monthly(self, n, cut=None, drop=(), scale=1.0):
        """Yahoo-style monthly bars dated the 1st, value = the month's last daily close (cut: data up to that day)."""
        s = self.px[n] if cut is None else self.px[n][self.px[n].index <= pd.Timestamp(cut)]
        m = s.groupby(s.index.to_period("M")).last()
        m = m[[str(p) not in drop for p in m.index]]
        return {"%s-01" % p: v * scale for p, v in m.items()}

    def write_y(self, raw, n, rows):
        d = os.path.join(raw, "research") if self.where[n] == "research" else raw
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, n), "w") as f:
            f.write("date,value\n" + "".join("%s,%r\n" % (k, round(v, 6)) for k, v in sorted(rows.items())))

    def write_d(self, raw, n, cut=None, scale=1.0, drop_after=None):
        s = self.px[n] if cut is None else self.px[n][self.px[n].index <= pd.Timestamp(cut)]
        if drop_after:
            s = s[(s.index < pd.Timestamp(drop_after[0])) | (s.index > pd.Timestamp(drop_after[1]))]
        os.makedirs(os.path.join(raw, "research"), exist_ok=True)
        with open(os.path.join(raw, "research", ST.daily_name(n)), "w") as f:
            f.write("date,value\n" + "".join("%s,%r\n" % (d.date(), round(v * scale, 6)) for d, v in s.items()))

    def frozen(self, raw):
        """Frozen inputs: up to 2026-09 bars; the 15 futures but CT=F miss every Sunday month."""
        for n in self.names:
            drop = SUNDAY if (n in self.kf and n != "Y_CT_F.csv") else ()
            self.write_y(raw, n, self.monthly(n, "2026-09-30", drop))
        return raw

    def fresh(self, raw, cut=None, drop_f=SUNDAY, daily=True):
        cut = cut or str(self.days.max().date())
        for n in self.names:
            drop = drop_f if (n in self.kf and n != "Y_CT_F.csv") else ()
            self.write_y(raw, n, self.monthly(n, cut, drop))
            if daily and n in self.kf:
                self.write_d(raw, n, cut)
        return raw


def _seeded(tmp, w):
    fz = w.frozen(os.path.join(tmp, "frozen"))
    st = os.path.join(tmp, "store")
    ST.seed(fz, st, "2026-12-11 seed")
    return st


def _run(w, raw, st, today, cut=None, fills=None, tag="t"):
    """One store step of a monthly run on invented files: rebuild, plan. -> (rebuild, plan, open, days)."""
    days = w.days if cut is None else w.days[w.days <= pd.Timestamp(cut)]
    fr = raw + "_fresh"
    rb = ST.rebuild(raw, st, fr, days)
    plan, opened = ST.append_plan(ST.load(st), rb, fills or {}, days, pd.Timestamp(today), tag)
    return rb, plan, opened, days


def _copy(src, dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    return dst


# =====================================================================================================================
# T1, T2, T10 (frozen inputs)
# =====================================================================================================================
def t1(check, tmp):
    if not _have_cache():
        check("T1 SKIP (no frozen inputs in cache/macro/raw)", True)
        return None
    st = os.path.join(tmp, "seed")
    ST.seed(CACHE, st, "2026-12-11 seed")
    ok, bad = ST.seed_check(CACHE, st, os.path.join(tmp, "seed_check"))
    print("    T1: %d of 78 files equal in every month up to 2026-09 (value or gap); manifest sha256 %s" % (
        ok, ST.manifest_sha(st)))
    check("T1 seed round trip: all 78 files, every month up to 2026-09 equal value or equal gap", ok == 78 and not bad,
          str(bad[:5]))
    return st


T2_NAME = "T2 gate on the frozen inputs read through the store: largest difference 0.0000 in every rule, PASS"


def t2_t10(check, tmp, st):
    import frozen_store as FS                                   # risk2 live build: precondition of T2 (referee M1, M2)
    if st is None:
        if FS.gate(check, T2_NAME, FS.status(CACHE)):           # no cache: ABSENT -> NOT RUN (never a silent SKIP)
            check(T2_NAME + " [store CORRECT but T1 found no frozen inputs]", False)
        check("T10 SKIP (no frozen inputs)", True)
        return
    from tools.gm_live import live as L
    from tools.gm_live import record as RC
    from gm import daily as DLm
    from gm import execution as EX
    raw_on = _copy(CACHE, os.path.join(tmp, "raw_on"))
    with contextlib.redirect_stdout(io.StringIO()):
        M = L.setup(CACHE)
        days = EX.nyse_days(seal=None, gspc=DLm.yahoo_daily("^GSPC"))
        off, _rf0, runs_off = RC.engine_lines(M, CACHE, None, risk=False)
        M = L.setup(raw_on)
        rb = ST.rebuild(raw_on, st, os.path.join(tmp, "fresh_on"), days)
        on, _rf1, runs_on = RC.engine_lines(M, raw_on, None, risk=False)
        L.setup(CACHE)
    ref_hdr, ref_rows = L.read_csv_gz(os.path.join(ROOT, "gm", "site_data", "rules_detail.csv.gz"))
    ref_book = L.read_series_book(os.path.join(ROOT, "gm", "site_data", "series.csv"))
    g = L.gate(ref_rows, L.rows_from_frame(on["mf"], L.FIRST, L.GATE_LAST), on["bk"]["net"], ref_book)
    mx = max(v["maxdiff"] for v in g["pos"]["fields"].values())
    for x in L.gate_lines(g):
        print("    T2: " + x)
    fs = FS.status(CACHE)                                       # ABSENT -> NOT RUN, WRONG -> FAIL, CORRECT -> assert
    if FS.gate(check, T2_NAME, fs):
        check(T2_NAME, g["ok"] and mx < 0.00005 and all(v["over"] == 0 for v in g["pos"]["fields"].values()),
              "%.5f" % mx)
    end = P_(ST.HIST_END)
    A, B = off["R"].loc[:end], on["R"].loc[:end]
    same_R = A.shape == B.shape and ((A.isna() == B.isna()).all().all()) and ((A == B) | A.isna()).all().all()
    lines_eq = {k: runs_off[k]["net"].loc[:end].equals(runs_on[k]["net"].loc[:end]) for k in runs_off}
    pos_eq = {k: runs_off[k]["pos"].loc[:end].equals(runs_on[k]["pos"].loc[:end]) for k in runs_off}
    print("    T10: panel %d months x %d markets up to 2026-09 equal: %s | lines equal: %s | positions equal: %s" % (
        A.shape[0], A.shape[1], same_R, lines_eq, pos_eq))
    check("T10 reproduction: D4 on with fresh = frozen files: every panel cell and every engine line (book, base, four "
          "pods) and position up to 2026-09 equals D4 off", same_R and all(lines_eq.values()) and all(pos_eq.values()))
    newm = {n: c["info"]["new_months"] for n, c in rb["files"].items() if c["info"]["new_months"]}
    print("    T10: months after 2026-09 taken from the frozen files' later rows (used in-process only): %d files, e.g. %s"
          % (len(newm), sorted(newm.items())[:2]))
    plan, _o = ST.append_plan(ST.load(st), rb, {}, days, pd.Timestamp("2026-12-11"), "x")
    check("T10 the frozen files' 2026-10 rows (downloaded during 2026-10-30) are not settled: nothing would be stored "
          "(2026-11-02 is not in the ^GSPC dates)", plan == [] and not ST.settled("2026-10", days,
                                                                                  pd.Timestamp("2026-12-11"))[0])
    p = RC.parse_args(["out"])
    check("T10 record.py without --store: tool string gm_live-2.3.1 (2.3.0 + the line 'risk2'), no D4 switch set",
          RC.VERSION == "gm_live-2.3.1" and p.store is None and not p.dry_run and RC.D4_VERSION != RC.VERSION)


# =====================================================================================================================
# T3 - T9 (invented files)
# =====================================================================================================================
def t3(check, tmp):
    w = World(tmp)
    st = _seeded(tmp, w)
    cut = "2026-11-04"
    raw = w.fresh(os.path.join(tmp, "raw_cut"), cut=cut)
    rb, plan, _o, days = _run(w, raw, st, cut, cut=cut, tag="cut")
    ST.apply_append(st, plan)
    prev = _copy(st, os.path.join(tmp, "store_after_cut"))
    stored_cut = {(r[0], r[1]): r[2] for r in plan}
    raw2 = w.fresh(os.path.join(tmp, "raw_full"))
    rb2, plan2, _o2, days2 = _run(w, raw2, st, "2026-12-04", tag="full")
    ST.apply_append(st, plan2)
    v = ST.verify(st, prev)
    full = ST.load(st)
    same = all(full[n][m][3] == t for (n, m), t in stored_cut.items())
    reb = all(rb2["files"][n]["vals"][P_(m)] == t for (n, m), t in stored_cut.items())
    hist = all(rb2["files"][n]["vals"].get(P_(m)) == rb["files"][n]["vals"].get(P_(m))
               for n in w.names for m in ST.load(prev)[n])
    print("    T3: cut run stored %d values (%s); the full run %d more (%s); verify against the cut copy: %d rows added" %
          (len(plan), sorted({r[1] for r in plan}), len(plan2), sorted({r[1] for r in plan2}), v["added_rows"]))
    check("T3 truncation: values stored from inputs cut at 2026-11-04 (2026-10) are unchanged after the full run, the "
          "full run's rebuilt files hold them, and every month the cut store holds reads the same in both rebuilds",
          plan and {r[1] for r in plan} == {"2026-10"} and same and reb and hist and
          {r[1] for r in plan2} == {"2026-11"} and v["added_rows"] == len(plan2))


def t4(check, tmp):
    w = World(tmp)
    st = _seeded(tmp, w)
    raw = w.fresh(os.path.join(tmp, "raw"))
    fund, split, cur, gone, rev = "Y_GLD.csv", "Y_QQQ.csv", "Y_EURUSD_X.csv", "Y_EWJ.csv", "Y__N225.csv"
    w.write_y(raw, fund, w.monthly(fund, scale=1 / 0.98))           # dividend re-scale: k = 0.98
    w.write_y(raw, split, w.monthly(split, scale=1 / 8.0))          # split: k = 8
    w.write_y(raw, cur, w.monthly(cur, scale=1 / 0.999))            # a currency re-scaled: warning
    os.remove(os.path.join(raw, "research", gone))                  # a missing file
    r = w.monthly(rev)
    r["2025-03-01"] *= 1.07                                         # revised old value
    r["2023-06-01"] = 11.0                                          # extra old month the store lacks
    del r["2025-08-01"]                                             # a missing month
    w.write_y(raw, rev, r)
    with open(os.path.join(raw, "research", "Y_NEWSYM.csv"), "w") as f:   # a new symbol, not among the 78
        f.write("date,value\n2026-10-01,5.0\n")
    prev = _copy(st, os.path.join(tmp, "store_prev"))
    rb, plan, _o, days = _run(w, raw, st, "2026-12-04")
    ST.apply_append(st, plan)
    v = ST.verify(st, prev)
    rep = "\n".join(ST.report_lines(rb, plan, _o, "x", "y"))
    inf = {n: rb["files"][n]["info"] for n in (fund, split, cur, gone, rev)}
    full = ST.load(st)
    cont = abs(full[fund]["2026-10"][0] / full[fund]["2026-09"][0] -
               w.monthly(fund)["2026-10-01"] / w.monthly(fund)["2026-09-01"]) < 1e-6   # invented files hold 6 decimals
    hist_kept = rb["files"][rev]["vals"][P_("2025-03")] == ST.load(prev)[rev]["2025-03"][3] and \
        P_("2023-06") not in rb["files"][rev]["vals"] and P_("2025-08") in rb["files"][rev]["vals"]
    print("    T4: k %s %.6f, %s %.6f, %s %.8f (warning %s); %s: %s; new symbol named: %s; fresh vs store %s: %s" % (
        fund, inf[fund]["k"], split, inf[split]["k"], cur, inf[cur]["k"], inf[cur]["warn"], gone, inf[gone]["named"],
        "Y_NEWSYM.csv" in " ".join(rb["other_y"]), rev, inf[rev]["fresh_diff"]))
    check("T4 append-only: no stored row changed or removed (verify against the copy before), k printed (0.98, 8), "
          "currency k warned, missing file named with store months only, new symbol named, fresh revisions / extra / "
          "missing old months ignored, re-scaled fund's new month continues the store's scale",
          v["added_rows"] == len(plan) and abs(inf[fund]["k"] - 0.98) < 1e-9 and abs(inf[split]["k"] - 8) < 1e-6 and
          inf[cur]["warn"] and "k 0.98000000" in rep and "k 8.0000" in rep and "WARNING" in rep and
          any("store months only" in x for x in inf[gone]["named"]) and not rb["files"][gone]["new"] and
          "Y_NEWSYM.csv" in " ".join(rb["other_y"]) and hist_kept and inf[rev]["fresh_diff"] == (1, 1, 1) and cont)
    check("T4 the k warning class: Y_000001_SS.csv (Shanghai, no '^') is an index; '^' files index; '=X' currency",
          ST.sym_class("Y_000001_SS.csv") == "index" and ST.sym_class("Y__N225.csv") == "index" and
          ST.sym_class("Y_EURUSD_X.csv") == "currency" and ST.sym_class("Y_GLD.csv") == "fund" and
          "an index" in ST.article("index") and "a currency" == ST.article("currency"))
    tx = ST.fmt_values([4186.700195, 0.00012345678901234567, 1 / 3.0, 97.8195111965309])
    check("T4 stored text: the shortest text that gm.panel's reader and Python both read back to the same float (repr "
          "when it qualifies)", tx[0] == "4186.700195" and tx[3] == "97.8195111965309" and
          all(ST.panel_floats([t])[0] == float(t) for t in tx))
    bad = [[fund, "2026-09", "1.0", "monthly bar", "x"]]
    try:
        ST.apply_append(st, bad)
        refused = False
    except ST.StoreError:
        refused = True
    open(os.path.join(st, fund), "a").write("2027-01,1.0,monthly bar,x\n")
    try:
        ST.load(st)
        caught = False
    except ST.StoreError:
        caught = True
    check("T4 a row for a stored month is refused; a file edited outside the store code fails the manifest check "
          "(ERROR before anything is computed)", refused and caught)


def t5(check, tmp):
    from tools.gm_live import live as L
    w = World(tmp, end="2026-12-02")
    st = _seeded(tmp, w)
    res = {}
    for lab, today, cut in (("+0", "2026-11-30", "2026-11-30"), ("+1", "2026-12-01", "2026-12-01"),
                            ("+2", "2026-12-02", "2026-12-02"), ("+2 no next day", "2026-12-02", "2026-11-30")):
        raw = w.fresh(os.path.join(tmp, "raw" + lab.replace(" ", "_")), cut=cut)
        _rb, plan, _o, _d = _run(w, raw, st, today, cut=cut)
        res[lab] = sorted({r[1] for r in plan})
    print("    T5: months stored by runs dated 2026-11-30 (+0), 12-01 (+1), 12-02 (+2), 12-02 without 12-01 in the data:"
          " %s" % res)
    check("T5 settled: 2026-11 (last NYSE day Mon 11-30) stored only at +2 with 12-01 in the ^GSPC dates",
          "2026-11" not in res["+0"] and "2026-11" not in res["+1"] and "2026-11" in res["+2"] and
          "2026-11" not in res["+2 no next day"])
    idx = pd.period_range("2026-06", "2026-11", freq="M")
    R = pd.DataFrame({"eq_us_spx": 0.01, "fx_eur": 0.0}, index=idx)
    pos = pd.DataFrame({"eq_us_spx": 1.0, "fx_eur": 0.5}, index=idx)
    out = {}
    for today, cut in (("2026-12-01", "2026-12-01"), ("2026-12-02", "2026-12-02")):
        d = w.days[w.days <= pd.Timestamp(cut)]
        out[today] = ST.decide(L.decision_month, R, d, pos, pd.Timestamp(today), pd.Timestamp(today))
    print("    T5: decision on 12-01: %s (too fresh %s); on 12-02: %s" % (out["2026-12-01"][0], out["2026-12-01"][1],
                                                                          out["2026-12-02"][0]))
    check("T5 a monthly run does not decide from an unsettled month: on 12-01 it decides from 2026-10 and names 2026-11 "
          "too fresh; on 12-02 it decides from 2026-11",
          str(out["2026-12-01"][0]) == "2026-10" and str(out["2026-12-01"][1]) == "2026-11" and
          str(out["2026-12-02"][0]) == "2026-11" and out["2026-12-02"][1] is None)


def t5b(check, tmp):
    """Run dated the 25th: the source's answer carries two rows for the current month (the bar stamped on the 1st, here
    lagging a day, and a live bar stamped on the run day); gm.panel files the live row (day >= 20) under the NEXT month."""
    from tools.gm_live import live as L
    w = World(tmp, end="2026-11-25")
    st = _seeded(tmp, w)
    raw = os.path.join(tmp, "raw")
    w.fresh(raw)
    cut = pd.Timestamp("2026-11-25")
    for n in w.names:
        rows = w.monthly(n, "2026-10-31", SUNDAY if (n in w.kf and n != "Y_CT_F.csv") else ())
        if not (n in w.kf and n != "Y_CT_F.csv"):
            rows["2026-11-01"] = float(w.px[n][w.px[n].index < cut].iloc[-1])      # the month's bar, a day behind
        rows["2026-11-25"] = float(w.px[n][cut])                                    # the live bar of the run day
        w.write_y(raw, n, rows)
    rb, plan, opened, days = _run(w, raw, st, "2026-11-25")
    gld, ct, le = rb["files"]["Y_GLD.csv"], rb["files"]["Y_CT_F.csv"], rb["files"]["Y_LE_F.csv"]
    used_next = P_("2026-12") in gld["vals"] and P_("2026-12") in ct["vals"] and P_("2026-12") in le["vals"]
    nov_bar = gld["new"][P_("2026-11")][1] == ST.BAR and ct["new"][P_("2026-11")][1] == ST.BAR
    stored = sorted({r[1] for r in plan})
    idx = pd.period_range("2026-06", "2026-12", freq="M")
    R = pd.DataFrame({"eq_us_spx": 0.01, "fx_eur": 0.0}, index=idx)
    pos = pd.DataFrame({"eq_us_spx": 1.0, "fx_eur": 0.5}, index=idx)
    dm, fresh = ST.decide(L.decision_month, R, days, pos, cut, cut)
    print("    T5b: run dated 2026-11-25: November from the lagging bar (%s), the live row filed under 2026-12 and used "
          "in-process (%s); months stored %s; LE=F (no November bar) November %s; decision %s" % (
              nov_bar, used_next, stored, le["new"].get(P_("2026-11")), dm))
    check("T5b a run dated the 25th: the current month's two rows and the live row filed under the next month are used "
          "in the run but never stored (only the settled 2026-10 is stored); the decision month is 2026-10",
          used_next and nov_bar and stored == ["2026-10"] and P_("2026-11") not in le["new"] and str(dm) == "2026-10"
          and not opened)


def t6(check, tmp):
    w = World(tmp)
    st = _seeded(tmp, w)
    raw = w.fresh(os.path.join(tmp, "raw"))                         # 15 futures miss the 2026-11 bar (Sunday month)
    le, kc, zs = "Y_LE_F.csv", "Y_KC_F.csv", "Y_ZS_F.csv"
    w.write_d(raw, kc, scale=1.02)                                  # daily file 2% off: fails the 95% match
    w.write_y(raw, kc, w.monthly(kc))                               # ... and KC has its bars
    os.remove(os.path.join(raw, "research", ST.daily_name(zs)))     # ZS: no daily file and no November bar
    rb, plan, opened, days = _run(w, raw, st, "2026-12-04")
    pl = {(r[0], r[1]): r for r in plan}
    ok_le = pl[(le, "2026-11")][3] == ST.DAILY and float(pl[(le, "2026-11")][2]) == w.px[le][
        w.px[le].index <= "2026-11-30"].iloc[-1]
    ok_kc = pl[(kc, "2026-11")][3] == ST.BAR and float(pl[(kc, "2026-11")][2]) == round(w.monthly(kc)["2026-11-01"], 6)
    rep = "\n".join(ST.report_lines(rb, plan, opened, "x", "y"))
    ok_zs = (zs, "2026-11") not in pl and opened.get(zs) == ["2026-11"] and "Y_ZS_F.csv 2026-11" in rep
    print("    T6: %s 2026-11 %s; %s 2026-11 %s; %s open %s; LE daily close where the bar is missing: %s" % (
        le, pl[(le, "2026-11")][2:4], kc, pl[(kc, "2026-11")][2:4], zs, opened.get(zs),
        rb["files"][le]["info"]["daily_for_missing_bar"]))
    check("T6 Sunday month: bar missing + daily close -> daily close stored ('daily close'); daily file failing the match "
          "-> bar ('monthly bar'); both missing -> open and printed", ok_le and ok_kc and ok_zs and
          rb["files"][le]["info"]["daily_for_missing_bar"] == ["2026-11"])
    ST.apply_append(st, plan)
    raw2 = w.fresh(os.path.join(tmp, "raw2"), drop_f=())             # a later run: ZS's November bar is there now
    os.remove(os.path.join(raw2, "research", ST.daily_name(zs)))
    _rb2, plan2, opened2, _d = _run(w, raw2, st, "2026-12-10")
    p2 = {(r[0], r[1]): r for r in plan2}
    check("T6 the open month closes on the first later run that has a value (ZS 2026-11 from the bar), nothing else "
          "appended", list(p2) == [(zs, "2026-11")] and p2[(zs, "2026-11")][3] == ST.BAR and not opened2.get(zs))


def t7(check, tmp):
    w = World(tmp)
    st = _seeded(tmp, w)
    raw = w.fresh(os.path.join(tmp, "raw"))
    fills = {"USO": pd.Series({P_("2026-11"): 77.5})}
    os.remove(os.path.join(raw, "research", "Y_USO.csv"))           # USO: no fresh file; D3 fills its November
    rb, plan, _o, days = _run(w, raw, st, "2026-12-04", fills=fills)
    today = pd.Timestamp("2026-12-04")
    used = ST.used_values(rb, fills)
    after = ST.after_append(ST.load(st), plan)
    ok = ST.invariant(after, used, ["2026-10", "2026-11"], days, today)
    d3 = [r for r in plan if r[0] == "Y_USO.csv"]
    miss = ST.invariant(ST.after_append(ST.load(st), [r for r in plan if r[0] != "Y_LE_F.csv"]), used,
                        ["2026-11"], days, today)
    miss_d3 = ST.invariant(ST.after_append(ST.load(st), [r for r in plan if r[0] != "Y_USO.csv"]), used,
                           ["2026-11"], days, today)
    none = ST.invariant(ST.load(st), used, [], days, today)
    print("    T7: violations with the full plan %d; without LE=F's rows %s; without the D3 fill %s" % (
        len(ok), miss, miss_d3))
    check("T7 invariant: after a PASS run every settled month's price behind an official row is in the store (D3 fill "
          "stored as 'daily close (D3)'); a planted miss is caught; no official row -> nothing to check",
          ok == [] and d3 and d3[0][3] == ST.D3 and d3[0][1] == "2026-11" and miss == ["Y_LE_F.csv 2026-10",
                                                                                      "Y_LE_F.csv 2026-11"]
          and miss_d3 == ["Y_USO.csv 2026-11"] and none == [])


def _git(*a, cwd=None):
    return subprocess.run(["git"] + list(a), cwd=cwd, capture_output=True, text=True)


def t8(check, tmp):
    import yaml
    w = World(tmp)
    st0 = _seeded(tmp, w)
    bare = os.path.join(tmp, "remote.git")
    _git("init", "-q", "--bare", bare)
    seedrepo = os.path.join(tmp, "seedrepo")
    _copy(st0, seedrepo)
    _git("init", "-q", "-b", "gm-price-store", cwd=seedrepo)
    _git("add", "-A", cwd=seedrepo)
    _git("-c", "user.name=t", "-c", "user.email=t@x", "commit", "-q", "-m", "seed", cwd=seedrepo)
    _git("push", "-q", bare, "gm-price-store", cwd=seedrepo)
    clone = os.path.join(tmp, "clone")
    _git("clone", "-q", "-b", "gm-price-store", bare, clone)
    head0 = _git("rev-parse", "HEAD", cwd=clone).stdout.strip()
    raw = w.fresh(os.path.join(tmp, "raw"))
    _rb, plan, _o, _d = _run(w, raw, clone, "2026-12-04")
    ST.apply_append(clone, plan)
    other = os.path.join(tmp, "other")                               # someone else moves the branch head meanwhile
    _git("clone", "-q", "-b", "gm-price-store", bare, other)
    open(os.path.join(other, "README.md"), "a").write("x\n")
    _git("-c", "user.name=t", "-c", "user.email=t@x", "commit", "-qam", "moved", cwd=other)
    _git("push", "-q", "origin", "gm-price-store", cwd=other)
    moved = _git("ls-remote", bare, "refs/heads/gm-price-store").stdout.split()[0]
    ok1, txt1, _h = ST.push(clone, head0)
    after1 = _git("ls-remote", bare, "refs/heads/gm-price-store").stdout.split()[0]
    check("T8 a moved branch head stops the store push (nothing pushed)", not ok1 and "nothing pushed" in txt1 and
          after1 == moved)
    clone2 = os.path.join(tmp, "clone2")
    _git("clone", "-q", "-b", "gm-price-store", bare, clone2)
    h2 = _git("rev-parse", "HEAD", cwd=clone2).stdout.strip()
    ST.apply_append(clone2, plan)
    ok2, txt2, new2 = ST.push(clone2, h2)
    ok3, txt3, _h3 = ST.push(clone2, new2)
    _git("remote", "set-url", "origin", os.path.join(tmp, "no_such_remote.git"), cwd=clone2)
    ST.apply_append(clone2, [["Y_SPY.csv", "2026-12", "1.5", ST.BAR, "x"]])
    ok4, txt4, _h4 = ST.push(clone2, new2)
    check("T8 push with the head read at the start succeeds (never forced); a second push has nothing to push; an "
          "unreachable store branch reports failure", ok2 and new2 != h2 and ok3 and "nothing to push" in txt3 and
          not ok4, "%s | %s | %s" % (txt2, txt3, txt4))
    wf = yaml.safe_load(open(os.path.join(ROOT, "tools", "gm_live", "workflows", "gm_live.yml.d4"), encoding="utf-8"))
    steps = wf["jobs"]["live"]["steps"]
    names = [s.get("name", "") for s in steps]
    i_store = next(i for i, s in enumerate(steps) if s.get("id") == "store")
    i_rec = next(i for i, s in enumerate(steps) if s.get("id") == "record")
    i_stat = next(i for i, n in enumerate(names) if n.startswith("Status"))
    stat = steps[i_stat]["run"]
    rec_if = steps[i_rec].get("if", "")
    rec_run = steps[i_rec]["run"]
    check("T8 draft monthly workflow: each run's D4 report (d4_report.txt with the sha256 lists, the store push output) is "
          "kept in a new folder d4/<date>_<run id> of the append-only branch gm-live-record, also when the ledgers do "
          "not change; on a failed store push the status branch's health.json carries the error flag",
          'rec/d4/' in rec_run and "d4_report.txt" in rec_run and "d4_store_push.txt" in rec_run and
          rec_run.index("D4DIR=") < rec_run.index('if [ "$LEDGER" = yes ]') and "'id': 'error'" in stat and
          "st/health.json" in stat)
    check("T8 draft monthly workflow: the store is pushed (step 'store', no continue-on-error) BEFORE the ledgers; the "
          "ledger step runs only after a successful store step; the status says ERROR when the store push failed",
          i_store < i_rec and not steps[i_store].get("continue-on-error") and "success()" in rec_if and
          "steps.store.outcome" in stat and "ERROR" in stat and "store push" in " ".join(steps[i_store]["run"].split())
          .replace("tools.gm_live.store push", "store push"), "%d %d %s" % (i_store, i_rec, rec_if))
    dry = open(os.path.join(ROOT, ".github", "workflows", "gm_live_d4_dry.yml"), encoding="utf-8").read()
    dy = yaml.safe_load(dry)
    trig = dy.get("on", dy.get(True))
    pushes = [ln.strip() for ln in dry.splitlines() if "git push" in ln or "store push" in ln]
    check("T8 the dry-run workflow is started by hand only, runs the record with --store --dry-run and pushes nothing "
          "but its own branch gm-live-dry (force)", list(trig) == ["workflow_dispatch"] and "--dry-run" in dry and
          "--store" in dry and pushes and all("gm-live-dry" in p for p in pushes) and
          "store append" not in dry.replace("tools.gm_live.store append", "store append"), str(pushes))


def t9(check, tmp):
    from tools.gm_live import live as L
    w = World(tmp)
    st = _seeded(tmp, w)
    base = w.fresh(os.path.join(tmp, "raw"))
    a, b = _copy(base, os.path.join(tmp, "raw_month")), _copy(base, os.path.join(tmp, "raw_week"))
    before = tree_sha(st)
    from tools.gm_live import record as RC
    import types
    with contextlib.redirect_stdout(io.StringIO()):
        da = RC.d4_prepare(types.SimpleNamespace(store=st, fresh_dir=a + "_fresh", out=tmp, raw=a), w.days,
                           pd.Timestamp("2026-12-04"))
        db = RC.d4_prepare(types.SimpleNamespace(store=st, fresh_dir=b + "_fresh", out=tmp, raw=b), w.days,
                           pd.Timestamp("2026-12-04"))
    after = tree_sha(st)
    same_files = all(open(os.path.join(a, rel), "rb").read() == open(os.path.join(b, rel), "rb").read()
                     for rel in da["rb"]["rebuilt_sha"]) and da["rb"]["rebuilt_sha"] == db["rb"]["rebuilt_sha"]
    idx = pd.period_range("2026-06", "2026-11", freq="M")
    R = pd.DataFrame({"eq_us_spx": 0.01, "fx_eur": 0.0}, index=idx)
    pos = pd.DataFrame({"eq_us_spx": 1.0, "fx_eur": 0.5}, index=idx)
    ok_dm = True
    for today in ("2026-12-01", "2026-12-02", "2026-12-08"):
        t = pd.Timestamp(today)
        d = w.days[w.days <= t]
        latest = d.max()
        mon = ST.decide(L.decision_month, R, d, pos, t, t)
        wk = ST.decide(L.decision_month, R, d, pos, latest + pd.Timedelta(days=1), t)
        ok_dm = ok_dm and mon == wk
    src = open(os.path.join(ROOT, "tools", "gm_live", "week.py"), encoding="utf-8").read()
    no_write = all(x not in src for x in ("append_plan", "apply_append", "write_list", "ST.push", "d4_append"))
    check("T9 weekly: the store is read only (unchanged byte for byte), the rebuilt files equal the monthly run's, the "
          "decision month follows the monthly run's settled rule, week.py has no store-writing call",
          before == after and same_files and ok_dm and no_write and "ST.decide" in src and "d4_prepare" in src)


# =====================================================================================================================
# T11, T12: record.run on the frozen inputs + card inputs + invented later months
# =====================================================================================================================
CARD_COMMIT = "264d0a2cc2f74d02264b30a52d5e8f0950db9cca"     # card_inputs.COMMIT (branch macro-data-pin-264d0a2)


def _card_files():
    """{path: bytes} of the 19 card input files from git (sha256 = card_inputs.FILES), or None."""
    import card_inputs as CIN
    out = {}
    for k, want in CIN.FILES.items():
        r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (CARD_COMMIT, k)], capture_output=True)
        if r.returncode != 0 or hashlib.sha256(r.stdout).hexdigest() != want:
            return None
        out[k] = r.stdout
    return out


def real_world(dst, card, old_diff=False, fail=False):
    """Frozen inputs + card files + INVENTED rows after 2026-09 to 2026-12-10 (Oct / Nov bars, a December bar + live
    row; 15 futures without the November bar; daily files; other date,value files and the CA / DE / GB / JP central-bank
    files carried forward). old_diff: the fresh Y files also differ from the store in old months (Sunday months put back
    for six futures, two values changed, three files re-scaled). fail: US 10-year yields shifted up 1 point from 2023
    (an input outside the 78: the positions gate fails)."""
    _copy(CACHE, dst)
    for k, b in card.items():
        p = os.path.join(dst, *k.split("/"))
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(b)
    rs = os.path.join(dst, "research")
    days = pd.bdate_range("2026-10-01", "2026-12-10")
    days = days[~days.isin(pd.to_datetime(["2026-11-26"]))]
    rng = np.random.default_rng(7)

    def walk(last, n):
        return last * np.cumprod(1 + rng.normal(0.0002, 0.008, n))

    def write(p, rows):
        open(p, "w").write("date,value\n" + "".join("%s,%s\n" % r for r in rows))
    dl = {}
    for f in sorted(os.listdir(rs)):
        if f.startswith("D_") and f.endswith(".csv"):
            x = pd.read_csv(os.path.join(rs, f))
            x = x[pd.to_datetime(x["date"]) < pd.Timestamp("2026-10-30")]
            new = days[days >= "2026-10-30"]
            rows = list(zip(x["date"], x["value"])) + [(d.strftime("%Y-%m-%d"), round(v, 6)) for d, v in
                                                       zip(new, walk(float(x["value"].iloc[-1]), len(new)))]
            write(os.path.join(rs, f), rows)
            dl[f] = pd.Series([float(v) for _d, v in rows], index=pd.to_datetime([d for d, _v in rows]))
    kf = ST.kind_f_names()
    back = {"Y_LE_F.csv", "Y_KC_F.csv", "Y_SB_F.csv", "Y_ZS_F.csv", "Y_ZW_F.csv", "Y_GC_F.csv"}
    for n, where in ST.scope():
        p = os.path.join(rs, n) if where == "research" else os.path.join(dst, n)
        x = pd.read_csv(p)
        x = x[pd.to_datetime(x["date"]) < pd.Timestamp("2026-10-01")]
        rows = [(d, float(v)) for d, v in zip(x["date"], x["value"])]
        dn = "D_" + n[2:]
        if dn in dl:
            s = dl[dn]
            bars = {m: float(s[s.index.to_period("M") == pd.Period(m)].iloc[-1]) for m in ("2026-10", "2026-11")}
            dec = float(s.iloc[-1])
        else:
            v = walk(rows[-1][1], 3)
            bars, dec = {"2026-10": round(v[0], 6), "2026-11": round(v[1], 6)}, round(v[2], 6)
        for m in ("2026-10", "2026-11"):
            if not (n in kf and n != "Y_CT_F.csv" and m == "2026-11"):
                rows.append((m + "-01", bars[m]))
        rows += [("2026-12-01", dec), ("2026-12-10", dec)]
        if old_diff:
            if n in back and dn in dl:
                for m in ("2025-06", "2026-02", "2026-03"):
                    s = dl[dn]
                    rows.append((m + "-01", float(s[s.index.to_period("M") == pd.Period(m)].iloc[-1])))
            sc = {"Y_SPY.csv": 1.02, "Y_EWG.csv": 0.97, "Y__GSPC.csv": 1.01}.get(n, 1.0)
            rows = [(d, v * sc * (1.03 if (n == "Y__N225.csv" and d == "2026-07-01") or
                                          (n == "Y_EWJ.csv" and d == "2026-08-01") else 1.0)) for d, v in rows]
            rows.sort()
        write(p, [(d, round(v, 6)) for d, v in rows])
    for dp, _d, fs in os.walk(dst):
        for f in fs:
            if not f.endswith(".csv") or f.startswith(("Y_", "D_")):
                continue
            p = os.path.join(dp, f)
            try:
                x = pd.read_csv(p)
            except Exception:                                   # noqa: BLE001
                continue
            if list(x.columns)[:2] != ["date", "value"] or not len(x):
                continue
            d = pd.to_datetime(x["date"], errors="coerce")
            if d.isna().any() or not (pd.Timestamp("2026-08-31") <= d.max() < pd.Timestamp("2026-11-01")):
                continue
            last = x["value"].iloc[-1]
            if (d.dt.day == 1).all():
                rows = [(str(m) + "-01", last) for m in pd.period_range(d.max().to_period("M") + 1, "2026-11", freq="M")]
            else:
                rows = [(t.strftime("%Y-%m-%d"), last) for t in days if t > d.max()]
            txt = open(p).read()
            open(p, "a").write(("" if txt.endswith("\n") else "\n") + "".join("%s,%s\n" % r for r in rows))
    for f, fmt, mon in (("cb_ca_yields.csv", "%Y-%m-%d", False), ("cb_de_10y.csv", "%Y-%m-%d", False),
                        ("cb_de_2y.csv", "%Y-%m-%d", False), ("cb_de_10y_m.csv", None, True),
                        ("cb_de_2y_m.csv", None, True), ("cb_gb_yields.csv", "%d %b %Y", False),
                        ("cb_jp_jgb_all.csv", "%Y/%m/%d", False)):
        p = os.path.join(rs, f)
        lines = [ln for ln in open(p, encoding="utf-8", errors="replace").read().splitlines() if ln.strip()]
        head, rest = lines[-1].split(",", 1)
        q = '"' if head.startswith('"') else ""
        d0 = head.strip('"')
        if mon:
            add = [str(m) for m in pd.period_range(pd.Period(d0, "M") + 1, "2026-11", freq="M")]
        else:
            t0 = pd.to_datetime(d0, format=fmt)
            add = [("%d/%d/%d" % (t.year, t.month, t.day)) if fmt == "%Y/%m/%d" else t.strftime(fmt)
                   for t in days if t > t0]
        open(p, "a", encoding="utf-8").write("".join("%s%s%s,%s\n" % (q, a, q, rest) for a in add))
    if fail:
        for rel in ("research/DGS10.csv", "DGS10.csv", "research/GS10.csv", "GS10.csv"):
            p = os.path.join(dst, rel)
            if os.path.exists(p):
                x = pd.read_csv(p)
                v = pd.to_numeric(x["value"], errors="coerce")
                x["value"] = np.where(pd.to_datetime(x["date"]) >= pd.Timestamp("2023-01-01"), v + 1.0, v)
                x.to_csv(p, index=False)
    return dst


def _record(argv, patch=None):
    """record.run in-process (stdout captured). patch: 'no_old' = the method before D4 replaced by the D4 run itself
    (the check's run B); 'capture' = the old-method result and the first run_lines result kept. -> (rc, stdout, cap)."""
    from tools.gm_live import record as RC
    cap = {}
    o_rl, o_old = RC.run_lines, RC.d4_old_method

    def rl(*a, **k):
        r = o_rl(*a, **k)
        cap.setdefault("main", r)
        cap["last"] = r
        return r

    def old_cap(*a, **k):
        r = o_old(*a, **k)
        cap["old"] = r[0]
        return r
    RC.run_lines = rl
    if patch == "no_old":
        RC.d4_old_method = lambda *a, **k: (cap["last"] if "last" in cap else o_rl(a[0], a[1], None, risk=a[3]), [])
    else:
        RC.d4_old_method = old_cap
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            try:
                rc = RC.run(RC.parse_args(argv))
            except Exception as e:                          # noqa: BLE001  (record.main would end ERROR)
                rc = 2
                print("ERROR %s: %s" % (type(e).__name__, str(e)[:200]))
    finally:
        RC.run_lines, RC.d4_old_method = o_rl, o_old
    return rc, buf.getvalue(), cap


def _block(txt, start):
    """The gate lines printed after the line starting with `start`, up to 'GATE CONTINUITY'."""
    L_, on = [], False
    for ln in txt.splitlines():
        if ln.startswith(start):
            on = True
            continue
        if on:
            L_.append(ln)
            if ln.startswith("GATE CONTINUITY"):
                break
    return L_


def _mask_returns(p):
    import csv
    rows = list(csv.reader(open(p, encoding="utf-8")))
    return [r[:6] + r[7:] for r in rows]


def t11_t12(check, tmp):
    card = _card_files() if _have_cache() else None
    if card is None:
        check("T11 SKIP (frozen inputs or the card input files of commit 264d0a2 not available)", True)
        check("T12 SKIP (frozen inputs or the card input files of commit 264d0a2 not available)", True)
        return
    import json
    import time
    t0 = time.time()
    st0 = os.path.join(tmp, "store0")
    ST.seed(CACHE, st0, "2026-12-12 seed")
    common = ["--today", "2026-12-11", "--no-risk", "--run-id", "t"]
    # T11
    rawf = real_world(os.path.join(tmp, "raw_fail"), card, fail=True)
    stf = _copy(st0, os.path.join(tmp, "store_f"))
    before = tree_sha(stf)
    outf = os.path.join(tmp, "out_fail")
    rc, txt, _c = _record([outf, "--raw", rawf, "--store", stf] + common)
    status = open(os.path.join(outf, "status.md")).read() if os.path.exists(os.path.join(outf, "status.md")) else ""
    rets = open(os.path.join(outf, "returns.csv")).read().splitlines() if os.path.exists(
        os.path.join(outf, "returns.csv")) else ["?", "?"]
    if rc != 0:
        print("    T11: " + " ".join(ln for ln in txt.splitlines() if ln.startswith("ERROR"))[:300])
    print("    T11: exit %s | %s | returns rows %d | ledger written %s | d4_append.csv %s | store unchanged %s" % (
        rc, [ln for ln in txt.splitlines() if ln.startswith("D4 item 11")][:1], len(rets) - 1,
        os.path.exists(os.path.join(outf, "ledger.csv.gz")), os.path.exists(os.path.join(outf, "d4_append.csv")),
        tree_sha(stf) == before))
    check("T11 gate FAIL with --store and new S&P / cash months: ends FAIL (exit 0, gate report in status.md), no "
          "returns row, no ledger row, no d4_append.csv, store untouched",
          rc == 0 and "## Result: FAIL - nothing written" in status and "GATE CONTINUITY: FAIL" in status and
          "nothing recorded, nothing appended" in status and len(rets) == 1 and
          not os.path.exists(os.path.join(outf, "ledger.csv.gz")) and
          not os.path.exists(os.path.join(outf, "d4_append.csv")) and tree_sha(stf) == before and
          "ERROR" not in status.split("## Health flags")[0])
    # T12
    base = real_world(os.path.join(tmp, "raw_e2e"), card, old_diff=True)
    ra, rb_, rc_ = (_copy(base, os.path.join(tmp, x)) for x in ("raw_a", "raw_b", "raw_c"))
    sa, sb = _copy(st0, os.path.join(tmp, "store_a")), _copy(st0, os.path.join(tmp, "store_b"))
    oa, ob, oc = (os.path.join(tmp, x) for x in ("out_a", "out_b", "out_c"))
    rcA, tA, cA = _record([oa, "--raw", ra, "--store", sa] + common)
    rcB, tB, cB = _record([ob, "--raw", rb_, "--store", sb] + common, patch="no_old")
    rcC, tC, cC = _record([oc, "--raw", rc_] + common)

    def js(p):
        j = json.load(open(p))
        j.pop("run_utc", None)
        return j
    if not (rcA == rcB == rcC == 0 and os.path.exists(os.path.join(oa, "latest.json")) and
            os.path.exists(os.path.join(ob, "latest.json"))):
        print("    T12: exit %s %s %s %s" % (rcA, rcB, rcC, " ".join(ln for ln in (tA + tB + tC).splitlines()
                                                                   if ln.startswith(("ERROR", "GATE CONTINUITY")))))
        check("T12 end to end: D4 run = the same run without the method before D4 ...", False, "a run did not finish "
              "with a recorded decision")
        return
    dmA = js(os.path.join(oa, "latest.json"))["decision_month"]
    dmB = js(os.path.join(ob, "latest.json"))["decision_month"]
    same = {
        "decision month": dmA == dmB,
        "ledger.csv.gz": open(os.path.join(oa, "ledger.csv.gz"), "rb").read() ==
        open(os.path.join(ob, "ledger.csv.gz"), "rb").read(),
        "lines.json": js(os.path.join(oa, "lines.json")) == js(os.path.join(ob, "lines.json")),
        "returns.csv (run time masked)": _mask_returns(os.path.join(oa, "returns.csv")) ==
        _mask_returns(os.path.join(ob, "returns.csv")),
        "deciding gate": _block(tA, "D4 positions gate on the rebuilt files") ==
        _block(tB, "D4 positions gate on the rebuilt files") != [],
        "d4_append.csv": open(os.path.join(oa, "d4_append.csv")).read() == open(os.path.join(ob, "d4_append.csv")).read(),
    }
    old_lines = {k: cA["old"]["lines"][k].equals(cC["main"]["lines"][k]) for k in cC["main"]["lines"]}
    gA_old = _block(tA, "D4 positions gate on the fresh downloads alone")
    gC = [ln for ln in tC.splitlines() if ln.startswith(("positions x volatility", "  ", "reported only", "book monthly",
                                                          "GATE CONTINUITY"))][:len(gA_old)]
    dm_old = [ln for ln in tA.splitlines() if "decision month it would take" in ln]
    dmC = js(os.path.join(oc, "latest.json"))["decision_month"] if os.path.exists(os.path.join(oc, "latest.json")) \
        else None
    diff_rows = sum(1 for ln in tA.splitlines() if ln.startswith("  Y_") and " / " in ln and "sha" not in ln)
    print("    T12: exit %s %s %s | decision month D4 %s, without the old method %s, the method before D4 %s (run without "
          "--store: %s) | equal: %s | old-method lines = run without --store: %s | old-method gate = run without "
          "--store: %s (deciding %s, old %s) | files whose fresh download differs from the store in old months: %d | "
          "%.0f s for T11 + T12" % (
              rcA, rcB, rcC, dmA, dmB, dm_old[0].split("take ")[-1].rstrip("):") if dm_old else None, dmC, same,
              all(old_lines.values()), gA_old == gC, _block(tA, "D4 positions gate on the rebuilt files")[-1:],
              gA_old[-1:], diff_rows, time.time() - t0))
    check("T12 end to end: D4 run = the same run without the method before D4 (decision month, ledger, lines, returns, "
          "deciding gate, d4_append.csv) and its method-before-D4 lines and gate = a run without --store on the same "
          "fresh files", rcA == rcB == rcC == 0 and all(same.values()) and all(old_lines.values()) and gA_old == gC and
          diff_rows > 0, str(same))


def run(check):
    tmp = tempfile.mkdtemp(prefix="gm_store_")
    try:
        st = t1(check, os.path.join(tmp, "t1"))
        t2_t10(check, os.path.join(tmp, "t2"), st)
        for i, f in enumerate((t3, t4, t5, t5b, t6, t7, t8, t9, t11_t12), 3):
            d = os.path.join(tmp, "t%d" % i)
            os.makedirs(d)
            f(check, d)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    fails = []

    def _check(name, cond, detail=""):
        print(("  ok   " if cond else "  FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
        if not cond:
            fails.append(name)
    run(_check)
    import frozen_store as FS
    print(FS.final_line(fails).replace("ALL TESTS PASSED", "GM STORE SMOKE OK", 1) if not fails else
          "GM STORE SMOKE FAILED: %d" % len(fails) + FS.summary_suffix())
    sys.exit(1 if fails else 0)
