#!/usr/bin/env python3
"""Smoke test of tools/unusual/wrds/ut_core.py (unusual-trades test T011, part 1) on a made-up market. No WRDS.

A few hundred made-up stocks on business days 2008-06 to 2025-12, written in the stored-set form the module reads
(ut_dsf_*, ut_del, ut_link, ut_rdq, ut_mkt as csv.gz; ut_in_forms as a packed module), with planted quiet-volume days
and run-ups, jumps, takeovers (merger forms before and after the news, delistings), earnings days, Form 8-K days, a
split, halts, stocks entering and leaving the universe. Each property is a named check. Last line:
UT CORE SMOKE OK (<n> checks).

    python3 tests/ut_core_smoke.py
"""
import base64
import hashlib
import io
import math
import os
import re
import shutil
import sys
import tempfile
import zlib

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "unusual", "wrds"))
import ut_core as ut  # noqa: E402

N_CHECKS = [0]


def check(name, cond, detail=""):
    N_CHECKS[0] += 1
    if not cond:
        raise AssertionError("CHECK FAILED: %s %s" % (name, detail))
    print("  ok  %s" % name)


CAL = pd.bdate_range("2008-06-02", "2025-12-31")
DAYS = np.array(CAL.strftime("%Y%m%d").astype(int))
T = len(DAYS)
PERM0 = 900000001
K_SPLIT, K_HALT, K_PENNY, K_IPO = 1, 2, 3, 4
K_T1, K_T2, K_T3, K_CAUSE, K_8K = 5, 6, 7, 8, 9
SPLIT_AT = 2000
L_T1, L_T2, L_T3, L_C = 3000, 3500, 2600, 2800


def di(yyyymmdd):
    return int(np.searchsorted(DAYS, yyyymmdd))


def ymd_str(x):
    x = int(x)
    return "%04d-%02d-%02d" % (x // 10000, x // 100 % 100, x % 100)


def cal_shift(yyyymmdd, days):
    return int((pd.Timestamp(str(int(yyyymmdd))) + pd.Timedelta(days=days)).strftime("%Y%m%d"))


def make_market(seed=7, n=200, effect=True):
    rng = np.random.default_rng(seed)
    mkt = rng.normal(0.0003, 0.008, T)
    rows, dels, links, rdqs, forms = [], [], [], [], []
    plant = {"spikes": 0, "runups": 0}
    for k in range(n):
        perm = PERM0 + k
        start, end = 0, T - 1
        if k == K_IPO or (k % 25 == 11):
            start = int(rng.integers(600, 2600))
        if k == K_T1:
            end = L_T1
        if k == K_T2:
            end = L_T2
        if k == K_T3:
            end = L_T3
        if k == K_CAUSE:
            end = L_C
        shr = 10 ** rng.uniform(3.8, 5.3)
        if k in (K_SPLIT, K_T1, K_T2, K_PENNY):
            shr = 60000.0
        eps = rng.normal(0, 0.015, T)
        ret = mkt + eps
        jm = rng.random(T) < 0.002
        ret[jm] += np.where(rng.random(jm.sum()) < 0.5, 0.15, -0.15)
        vol = shr * 1000 * 0.005 * rng.lognormal(0, 0.3, T)
        tk = k in (K_T1, K_T2, K_T3, K_CAUSE, K_SPLIT, K_8K)
        if not tk:
            t = start + 300 + int(rng.integers(0, 60))
            while t < end - 40:
                if rng.random() < 0.6:                             # quiet-volume day
                    vol[t] *= rng.uniform(6, 12)
                    ret[t] = mkt[t] + rng.normal(0, 0.003)
                    plant["spikes"] += 1
                    if effect and rng.random() < 0.6:
                        j = t + int(rng.integers(1, 21))
                        ret[j] = mkt[j] + 0.15
                else:                                              # run-up
                    ret[t - 4:t + 1] = mkt[t - 4:t + 1] + 0.035
                    vol[t - 4:t + 1] *= 3.0
                    plant["runups"] += 1
                    if effect and rng.random() < 0.6:
                        j = t + int(rng.integers(1, 21))
                        ret[j] = mkt[j] + 0.15
                t += int(rng.integers(40, 80))
        if k == K_T1:                                              # takeover, branch 1
            f = L_T1 - 100
            ret[f - 125:f + 15] = mkt[f - 125:f + 15] + rng.normal(0, 0.004, 140)
            ret[f - 30] = mkt[f - 30] + 0.40
        if k == K_T2:                                              # takeover, branch 2
            f = L_T2 - 60
            ret[f - 125:f + 15] = mkt[f - 125:f + 15] + rng.normal(0, 0.004, 140)
            ret[f - 2] = mkt[f - 2] + 0.05
        if k == K_SPLIT:
            vol = shr * 1000 * 0.005 * rng.lognormal(0, 0.05, T)
        price = rng.uniform(15, 60) * np.cumprod(1 + ret)
        if k == K_PENNY:
            price = price / price[2800] * 1.5 * np.where((np.arange(T) > 2700) & (np.arange(T) < 2900), 1.0, 1.0)
            price[:2700] = price[:2700] / price[2699] * 20
            ret[2700] = price[2700] / price[2699] - 1
            price[2900:] = price[2900:] / price[2900] * 20
            ret[2900] = price[2900] / price[2899] - 1
        shr_a = np.full(T, shr)
        cfs = np.ones(T)
        if k == K_SPLIT:
            price[SPLIT_AT:] /= 2.0
            shr_a[SPLIT_AT:] *= 2.0
            vol[SPLIT_AT:] *= 2.0
            cfs[:SPLIT_AT] = 2.0
        if k in (K_IPO,) or k % 25 == 11:
            vol *= 1.0
        if k == 13:                                                # illiquid: fails the $1m dollar volume
            vol = 2e5 / price * rng.lognormal(0, 0.3, T)
        sic = [2000, 3570, 6020, 4911][k % 4]
        idx = np.arange(start, end + 1)
        if k == K_HALT:
            idx = np.setdiff1d(idx, np.array([1500, 1501, 2222, 3100, 3333, 4000]))
        for t in idx:
            rows.append((perm, DAYS[t], sic, price[t], ret[t], vol[t], shr_a[t], cfs[t], 0))
        if end < T - 1:
            act, dr = {K_T1: ("MER", 0.01), K_T2: ("MER", np.nan), K_T3: ("MER", 0.02),
                       K_CAUSE: ("DEL", np.nan)}.get(k, ("EXC", 0.0))
            dels.append((perm, ymd_str(DAYS[end + 1]), act, dr))
            rows.append((perm, DAYS[end + 1], sic, np.nan, dr, np.nan, shr, 1.0, 1))   # a delisting row, set apart
        gv, cik = 500000 + k, 700000 + k
        links.append((gv, perm, "LC", "P", "1990-01-01", "" if end == T - 1 else ymd_str(DAYS[end + 1]), cik))
        for y in range(2007, 2026):
            for mth in (3, 6, 9, 12):
                dd = int("%d%02d%02d" % (y, mth, 30 if mth in (6, 9) else 31))
                r = cal_shift(dd, 30 + int(rng.integers(0, 10)))
                if rng.random() < 0.05:
                    r = None
                rdqs.append((gv, ymd_str(dd), ymd_str(r) if r else ""))
        t = start + int(rng.integers(0, 30))
        while t < end:
            fd = cal_shift(DAYS[t], int(rng.integers(0, 3)))
            if k != K_8K:
                forms.append((cik, fd, 2, 0))
            t += int(rng.integers(10, 40))
        if k == K_T1:
            forms += [(cik, DAYS[L_T1 - 100], 1, 6), (cik, DAYS[L_T1 - 50], 1, 0), (cik, DAYS[L_T1 - 500], 1, 0)]
        if k == K_T2:
            sat = cal_shift(DAYS[L_T2 - 60], -1)                  # a Sunday before day L-60 (a Monday or so)
            forms += [(cik, sat, 1, 3), (cik, DAYS[L_T2 - 20], 1, 0)]
        if k == K_T3:
            forms += [(cik, DAYS[L_T3 - 450], 1, 0)]
    # planted 8-K days of K_8K: a Friday and a Saturday filing
    fri = [d for d in DAYS[2500:2600] if pd.Timestamp(str(d)).weekday() == 4][0]
    sat = cal_shift(fri, 8)
    forms += [(700000 + K_8K, fri, 2, 0), (700000 + K_8K, sat, 2, 0)]
    dsf = pd.DataFrame(rows, columns=["permno", "d", "sic", "prc", "ret", "vol", "shr", "cfs", "dl"])
    dele = pd.DataFrame(dels, columns=["permno", "delistingdt", "delactiontype", "delret"])
    dele["delstatustype"], dele["delreasontype"], dele["delretmisstype"] = "", "", ""
    link = pd.DataFrame(links, columns=["gvkey", "permno", "linktype", "linkprim", "linkdt", "linkenddt", "cik"])
    rdq = pd.DataFrame(rdqs, columns=["gvkey", "datadate", "rdq"])
    fm = pd.DataFrame(forms, columns=["cik", "day", "kind", "form"]).drop_duplicates().sort_values(
        ["cik", "day", "kind", "form"])
    mk = pd.DataFrame({"date": [ymd_str(d) for d in DAYS], "vwretd": mkt})
    return {"dsf": dsf, "del": dele, "link": link, "rdq": rdq, "forms": fm, "mkt": mk, "fri": fri, "sat": sat,
            "plant": plant}


def write_market(m, d):
    os.makedirs(d, exist_ok=True)
    dsf = m["dsf"]
    for nm in ut.DSF_BLOCKS:
        y = int(nm.split("_")[-1])
        lo = 20080601 if y == 2008 else y * 10000 + 101
        hi = (y + 1) * 10000 + 1231
        dsf[(dsf.d >= lo) & (dsf.d <= hi)].to_csv(os.path.join(d, nm + ".csv.gz"), index=False)
    m["del"].to_csv(os.path.join(d, "ut_del.csv.gz"), index=False)
    m["link"].to_csv(os.path.join(d, "ut_link.csv.gz"), index=False)
    m["rdq"].to_csv(os.path.join(d, "ut_rdq.csv.gz"), index=False)
    if m.get("mkt") is not None:
        m["mkt"].to_csv(os.path.join(d, "ut_mkt.csv.gz"), index=False)
    lib = os.path.join(d, "lib")
    os.makedirs(lib, exist_ok=True)
    fm = m["forms"]
    buf = io.BytesIO()
    np.savez(buf, cik=fm.cik.to_numpy(np.uint32), day=fm.day.to_numpy(np.int32), kind=fm.kind.to_numpy(np.uint8),
             form=fm.form.to_numpy(np.uint8))
    raw = buf.getvalue()
    payload = base64.b64encode(zlib.compress(raw, 9)).decode()
    src = ('import base64, io, zlib, hashlib\nimport numpy\nVERSION = "test-forms"\nMADE = "2027-01-02"\n'
           'SPAN = ("2005Q1", "2025Q4")\nROWS = %d\nSHA256 = "%s"\nMFORMS = %r\nPAYLOAD = "%s"\n'
           'def load():\n    raw = zlib.decompress(base64.b64decode(PAYLOAD))\n'
           '    assert hashlib.sha256(raw).hexdigest() == SHA256\n'
           '    z = numpy.load(io.BytesIO(raw))\n    return {k: z[k] for k in z.files}\n'
           % (len(fm), hashlib.sha256(raw).hexdigest(), ut.MFORMS, payload))
    open(os.path.join(lib, "ut_in_forms.py"), "w").write(src)
    return lib


def nosql(q):
    raise RuntimeError("the module must not query WRDS")


def run_stage(d, stage):
    buf = []

    def out(*a):
        buf.append(" ".join(str(x) for x in a))

    def load(name, **kw):
        return pd.read_csv(os.path.join(d, name + ".csv.gz"), **kw)

    r = getattr(ut, stage)(load, out, sql=nosql, DATA=d)
    return buf, r


def run_all(d, lib):
    if lib in sys.path:
        sys.path.remove(lib)
    sys.path.insert(0, lib)
    outs, res = {}, None
    for st in ("panel", "cutoffs", "flags_a", "test_a"):
        outs[st], r = run_stage(d, st)
        if st == "test_a":
            res = r
    sys.path.remove(lib)
    return outs, res


def load_work(d):
    M = ut._load_npz(d, "main")
    M["_s0"], M["_s1"] = ut._s01(M)
    O = ut._load_npz(d, "outcomes")
    F = {mid: ut._load_npz(d, "flags_" + mid) for mid in ("A1", "A2")}
    return M, O, F


def cell_of(M, k, t):
    st0, c0, n = M["st0"][k], M["c0"][k], M["nspan"][k]
    assert c0 <= t < c0 + n
    return int(st0 + t - c0)


def output_guard(outs, m, name):
    txt = "\n".join("\n".join(v) for v in outs.values())
    perms = set(str(p) for p in m["dsf"].permno.unique())
    hit = [p for p in perms if p in txt]
    check("%s: no stock number in any stage's output" % name, not hit, str(hit[:3]))
    bad = []
    for v in outs.values():
        for line in v:
            for tok in re.findall(r"\b(?:19|20)\d{6}\b", line):
                if ".." not in line:
                    bad.append(tok)
    check("%s: day-level dates appear only as date ranges" % name, not bad, str(bad[:3]))
    words = [w for w in ("PASSED", "PARTLY", "NOT SHOWN") if w in txt]
    check("%s: no label printed" % name, not words, str(words))


def keyed_flags(M, F, mid, upto):
    perm = M["perms"][M["stk"]]
    day = M["cal"][M["cix"]]
    fl, ct = F[mid]["cells"], F[mid]["ctrl"]
    res = {}
    for j, c in enumerate(fl):
        if day[c] <= upto:
            res[(int(perm[c]), int(day[c]))] = tuple(sorted(int(perm[x]) for x in ct[j] if x >= 0))
    return res


def main():
    tmp = tempfile.mkdtemp(prefix="ut_smoke_")
    try:
        _main(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("UT CORE SMOKE OK (%d checks)" % N_CHECKS[0])


def _main(tmp):
    import time
    t0 = time.time()
    m = make_market(seed=7, effect=True)
    dA = os.path.join(tmp, "A")
    libA = write_market(m, dA)
    # stage order: a stage refuses when the stage before it has not finished
    try:
        run_stage(dA, "cutoffs")
        refused = False
    except RuntimeError as e:
        refused = "REFUSED" in str(e)
    check("stage order: cutoffs refuses before panel", refused)
    outs, res = run_all(dA, libA)
    print("  (pipeline on %d rows: %.0f s)" % (len(m["dsf"]), time.time() - t0))
    output_guard(outs, m, "effect market")
    check("flags_a never opened the outcome arrays (assertion in the stage)",
          any(l.startswith("A1 COUNTS FIRST") for l in outs["flags_a"]))
    check("market return source: ut_mkt used", any("ut_mkt" in l and "covers all" in l for l in outs["panel"]))
    M, O, F = load_work(dA)
    s0, s1 = M["_s0"], M["_s1"]
    perm = M["perms"][M["stk"]]
    day = M["cal"][M["cix"]]

    # ---- universe rule, computed independently with pandas
    dsf = m["dsf"][m["dsf"].dl == 0]
    bad = 0
    for k in (0, K_SPLIT, K_HALT, K_PENNY, K_IPO, 11, 13, 20, 21, K_T1):
        g = dsf[dsf.permno == PERM0 + k].set_index("d")
        full = pd.DataFrame(index=DAYS[(DAYS >= g.index.min()) & (DAYS <= g.index.max())])
        g = full.join(g)
        have = g.prc.notna()
        mv = g.prc * g.shr * 1000
        dv = (g.prc * g.vol).shift(1).rolling(60, min_periods=1).median()
        hist = have.astype(int).cumsum().shift(1)
        exp = ((g.prc.shift(1) >= 2) & (mv.shift(1) >= 1e8) & (dv >= 1e6) & (hist >= 250) & have.shift(1, fill_value=False))
        got = M["univ"][M["st0"][k]:M["st0"][k] + M["nspan"][k]]
        bad += int((exp.to_numpy() != got).sum())
    check("universe rule: equals an independent computation on ten stocks (IPO, penny, halts, illiquid, split)",
          bad == 0, "mismatches %d" % bad)
    uk = lambda k: M["univ"][M["st0"][k]:M["st0"][k] + M["nspan"][k]]  # noqa: E731
    check("universe: a new stock enters only after 250 trading days", not uk(K_IPO)[:250].any() and uk(K_IPO)[300:].any())
    check("universe: a stock under $2 leaves and comes back", uk(K_PENNY)[2800] == False and uk(K_PENNY)[2600] and uk(K_PENNY)[3000])  # noqa: E712
    check("universe: an illiquid stock (median dollar volume under $1m) is never in", not uk(13).any())

    # ---- public dates (rule 4.1)
    k8 = K_8K
    fri, sat = m["fri"], m["sat"]
    mon1 = DAYS[np.searchsorted(DAYS, fri, side="right")]
    mon2 = DAYS[np.searchsorted(DAYS, sat, side="right")]
    c_fri, c_mon1, c_mon2 = cell_of(M, k8, di(fri)), cell_of(M, k8, di(mon1)), cell_of(M, k8, di(mon2))
    check("public date: a Form 8-K filed on a Friday is public the next trading day, not on the Friday",
          M["f8k"][c_mon1] == 1 and M["f8k"][c_fri] == 0)
    check("public date: a Form 8-K filed on a Saturday is public on the Monday", M["f8k"][c_mon2] == 1)
    check("public date: the 8-K stock has exactly its two planted public days",
          int(M["f8k"][M["st0"][k8]:M["st0"][k8] + M["nspan"][k8]].sum()) == 2)
    check("rule_4_1_public_date on a trading day gives the next trading day",
          int(ut.rule_4_1_public_date(DAYS, [DAYS[100]])[0]) == 101)

    # ---- ratio's share units across a split
    a = M["st0"][K_SPLIT]
    r_after = np.nanmedian(M["ratio"][a + SPLIT_AT:a + SPLIT_AT + 40])
    vs = m["dsf"][(m["dsf"].permno == PERM0 + K_SPLIT) & (m["dsf"].dl == 0)].vol.to_numpy()
    raw = vs[SPLIT_AT:SPLIT_AT + 40] / pd.Series(vs).shift(1).rolling(60, min_periods=40).median().to_numpy()[SPLIT_AT:SPLIT_AT + 40]
    check("ratio: restated to the share units of day p across a 2-for-1 split (median ratio near 1, not 2)",
          0.85 < r_after < 1.15 and np.nanmedian(raw) > 1.6, "%.3f raw %.3f" % (r_after, np.nanmedian(raw)))
    check("share factor direction read from the data (+1)", any("share factor direction +1" in l for l in outs["panel"]))
    # direction test with the opposite convention
    stk = np.zeros(4, dtype=np.int32)
    d_, n_ = ut.share_factor_direction(stk, np.array([1., 1., 2., 2.]), np.array([1., 1., 2., 2.]), np.ones(4, bool))
    check("share factor direction: a factor that rises with the shares gives -1", d_ == -1 and n_ == 1)
    # a ratio needs 40 of 60 values
    x = np.r_[np.full(39, 1.0), [5.0]].astype(np.float32)
    check("ratio: fewer than 40 values in the 60 days give no median", not np.isfinite(ut.roll_median_prev(x, 60, 40)[-1]))
    x = np.r_[np.full(40, 1.0), [5.0]].astype(np.float32)
    check("ratio: 40 values give a median", ut.roll_median_prev(x, 60, 40)[-1] == 1.0)
    x = np.array([1, 2, 3, 100, 5, 6], np.float32)
    check("rolling median over the days BEFORE (not including the day)", ut.roll_median_prev(x, 3, 1)[4] == 3.0)

    # ---- takeover days, both branches
    tk1 = np.where(O["tko"][M["st0"][K_T1]:M["st0"][K_T1] + M["nspan"][K_T1]])[0]
    tk2 = np.where(O["tko"][M["st0"][K_T2]:M["st0"][K_T2] + M["nspan"][K_T2]])[0]
    check("announcement day, branch 1: the +40% day 30 trading days before the first form", list(tk1) == [L_T1 - 130])
    f2 = int(np.searchsorted(DAYS, cal_shift(DAYS[L_T2 - 60], -1), side="left"))
    check("announcement day, branch 2: the largest return of the six days ending on the first form (filed on a "
          "weekend: first trading day on or after)", list(tk2) == [L_T2 - 62] and f2 == L_T2 - 60, str(tk2))
    tl = [l for l in outs["panel"] if l.startswith("takeover set")][0]
    check("takeover set: both branches counted (one each), the stock with only an old form is not in it",
          "branch 1 (largest return of +10% or more) 1," in tl and "ending on the first form) 1;" in tl, tl)
    check("takeover set: exactly two announcement days", int(O["tko"].sum()) == 2)
    mv_ = ut.takeover_day_3(np.array([0.0, 0.2, 0.01, 0.03, 0.02]), 3, 0, 4)
    check("takeover_day_3: a +10% day in the window wins", mv_ == (1, 1))
    mv_ = ut.takeover_day_3(np.array([0.09, 0.0, 0.01, 0.03, 0.02, 0.0, 0.0, 0.08]), 7, 0, 7)
    check("takeover_day_3: else the best of the six days ending on the form", mv_ == (7, 2), str(mv_))

    # ---- rule 4.4
    react44 = ut.rule_4_4_not_a_reaction(M)
    a1 = M["st0"][K_T1]
    pub_first = L_T1 - 99
    check("rule 4.4: a merger form public in the 250 days to p drops (from its public day for 250 days)",
          react44[a1 + pub_first] and M["mrg250"][a1 + L_T1 - 499] and M["mrg250"][a1 + L_T1 - 250]
          and not M["mrg250"][a1 + L_T1 - 500] and not M["mrg250"][a1 + L_T1 - 249])
    check("rule 4.4: before the first form became public the later merger delisting decides nothing",
          not M["mrg250"][a1 + L_T1 - 240:a1 + pub_first].any())
    ec = np.where(M["earn"] == 1)[0]
    e = int(ec[(ec > s0[ec] + 10) & (ec < s1[ec] - 10)][5])
    check("rule 4.4: an earnings day in p-4..p drops, p-5 does not (unless something else)",
          react44[e] and react44[e + 4] and (M["react"][e + 5] == bool(
              (O["upj"][e + 1:e + 6].sum() + O["dnj"][e + 1:e + 6].sum() + M["earn"][e + 1:e + 6].sum()) > 0)))
    j = np.where(O["upj"] == 1)[0]
    j = int(j[(j > s0[j] + 10) & (j < s1[j] - 10)][3])
    check("rule 4.4: a jump on p-4 drops a flag on p", M["react"][j + 4])

    # ---- earnings days
    rq = m["rdq"]
    g = rq[(rq.gvkey == 500000 + 20) & (rq.rdq != "")]
    rd = [int(x.replace("-", "")) for x in g.rdq]
    okd = True
    for r in rd:
        if r < DAYS[M["c0"][20]] or r > 20251201:
            continue
        nxt = int(np.searchsorted(DAYS, r, side="right"))
        on = DAYS[min(np.searchsorted(DAYS, r), T - 1)] == r
        if M["earn"][cell_of(M, 20, nxt)] != 1:
            okd = False
        if on and M["earn"][cell_of(M, 20, int(np.searchsorted(DAYS, r)))] != 1:
            okd = False
    check("earnings days: the report date (when a trading day) and the next trading day", okd)
    el = [l for l in outs["panel"] if l.startswith("earnings")][0]
    q = m["rdq"].merge(m["link"], on="gvkey")
    l1 = q.linkenddt.replace("", "2099-12-31")
    nmiss = int(((q.rdq == "") & (q.datadate >= q.linkdt) & (q.datadate <= l1)).sum())
    check("earnings: quarters without a report date are counted", ("without a report date (no earnings day) %d" % nmiss) in el, el)

    # ---- order of rule 4.3 on a small made-up panel
    Mx = {"univ": np.ones(100, bool), "react": np.zeros(100, bool), "mrg250": np.zeros(100, bool),
          "stk": np.zeros(100, np.int32)}
    Mx["univ"][10] = False
    Mx["react"][50] = True
    met = ut.Metric("X", "up", "UP", True, None, None)
    fl, sd, cnt = ut.rule_4_3_order(met, Mx, np.array([36, 10, 15, 30, 50, 57, 80]), np.ones(7))
    check("order 4.3: universe and rule 4.4 drops come before one-flag-a-stock, and only kept flags block",
          list(fl) == [15, 36, 57, 80] and cnt["(ii) not in universe"] == 1 and cnt["(iii) rule 4.4"] == 1
          and cnt["(iv) one flag a stock"] == 1, "%s %s" % (fl, cnt))
    met_b = ut.Metric("X", "up", "UP", False, None, None)
    fl, _, cnt = ut.rule_4_3_order(met_b, Mx, np.array([50]), np.ones(1))
    check("order 4.3: a metric outside rule 4.4 keeps a flag on a reaction day", list(fl) == [50])
    met_s = ut.Metric("X", "up", "UP", False, None, None, state=True)
    fl, _, cnt = ut.rule_4_3_order(met_s, Mx, np.array([20, 22]), np.ones(2))
    check("order 4.3: a state metric is not under the 20 days", list(fl) == [20, 22])
    Mx["stk"][60:] = 1
    fl, _, _ = ut.rule_4_3_order(met, Mx, np.array([55, 61]), np.ones(2))
    check("order 4.3: the 20 days hold per stock", list(fl) == [55, 61])

    # ---- flags meet their definitions; controls meet the flag's conditions, no day after p-1
    cuts = {k: v for k, v in __import__("json").load(open(os.path.join(dA, "ut_work", "cutoffs.json"))).items()}
    f1, c1 = F["A1"]["cells"], F["A1"]["ctrl"]
    f2_, c2 = F["A2"]["cells"], F["A2"]["ctrl"]
    check("A1 flags: ratio at or above the cut-off, quiet day, no 8-K on p-1 or p, in universe, not a reaction",
          (M["ratio"][f1] >= cuts["A1.ratio"]).all() and (np.abs(M["mar"][f1]) < 0.02).all()
          and (M["f8k"][f1] == 0).all() and (M["f8k"][f1 - 1] == 0).all() and M["univ"][f1].all()
          and not react44[f1].any())
    no8k5 = ut.wsum(M["f8k"], -5, 0, s0, s1)
    check("A2 flags: both quantities at their cut-offs, no 8-K on p-5..p",
          (M["r5"][f2_] >= cuts["A2.r5"]).all() and (M["rmean5"][f2_] >= cuts["A2.rmean5"]).all()
          and (no8k5[f2_] == 0).all())
    check("flags: one flag a stock in 20 trading days",
          all(((np.diff(np.sort(f)) > 20) | (np.diff(M["stk"][np.sort(f)]) != 0)).all() for f in (f1, f2_)))
    ind1 = np.zeros(len(M["univ"]), np.int8)
    ind1[f1] = 1
    rec = ut.wsum(ind1, -20, 0, s0, s1)
    cc = c1[c1 >= 0]
    fr = np.repeat(f1, 3).reshape(-1, 3)[c1 >= 0]
    check("controls (A1): in the universe, no flag on p or in the 20 days before, not a reaction, quiet, no 8-K",
          M["univ"][cc].all() and (rec[cc] == 0).all() and not react44[cc].any()
          and (np.abs(M["mar"][cc]) < 0.02).all() and (M["f8k"][cc] == 0).all() and (M["f8k"][cc - 1] == 0).all())
    check("controls (A1): same day, same fifth, same industry, same earnings-in-window answer, other stock",
          (M["cix"][cc] == M["cix"][fr]).all() and (M["fifth"][cc] == M["fifth"][fr]).all()
          and (M["ff12"][cc] == M["ff12"][fr]).all() and (M["ein20"][cc] == M["ein20"][fr]).all()
          and (M["stk"][cc] != M["stk"][fr]).all())
    cc2 = c2[c2 >= 0]
    check("controls (A2): no 8-K on p-5..p (the flag's condition other than the quantity)", (no8k5[cc2] == 0).all())
    # brute force: the three closest for some flags
    okb = True
    met1 = ut.METRICS["A1"]
    pool_ok = (M["univ"] & (rec == 0) & ~react44 & met1.control_ok(M) & np.isfinite(M["sd60"]) & np.isfinite(M["r20"])
               & (M["fifth"] > 0))
    for j in range(0, len(f1), max(1, len(f1) // 25)):
        f = f1[j]
        cand = np.where(pool_ok & (M["cix"] == M["cix"][f]) & (M["fifth"] == M["fifth"][f]) & (M["ff12"] == M["ff12"][f])
                        & (M["ein20"] == M["ein20"][f]) & (M["stk"] != M["stk"][f]))[0]
        if not len(cand):
            okb &= (c1[j] == -1).all()
            continue
        d = pd.DataFrame({"c": np.r_[cand, f], "sd": np.r_[M["sd60"][cand], M["sd60"][f]].astype(float),
                          "r": np.r_[M["r20"][cand], M["r20"][f]].astype(float)})
        d["q1"] = d.sd.rank(method="average") / len(d)
        d["q2"] = d.r.rank(method="average") / len(d)
        fq1, fq2 = d.q1.iloc[-1], d.q2.iloc[-1]
        d = d.iloc[:-1].copy()
        d["dist"] = (d.q1 - fq1).abs() + (d.q2 - fq2).abs()
        d["perm"] = perm[d.c]
        exp = d.sort_values(["dist", "perm"]).c.to_numpy()[:3]
        got = c1[j][c1[j] >= 0]
        okb &= list(exp) == list(got)
    check("controls: the three closest by the sum of two percentile-rank differences, ties by the lower number", okb)

    # ---- outcome window and paper position on made-up arrays
    n = 60
    My = {"_s0": np.zeros(n, np.int64), "_s1": np.full(n, n - 1, np.int64), "cal": np.arange(20240101, 20240101 + n),
          "cix": np.arange(n)}
    Oy = {"upj": np.zeros(n, np.int8), "dnj": np.zeros(n, np.int8), "tko": np.zeros(n, np.int8)}
    Oy["upj"][[10, 31]] = 1
    res_ = [int(ut.outcome_3(Oy, dict(My), [p], "UP", 20)[0]) for p in (10, 11, 9, 30, 31)]
    check("outcome window p+1..p+20: an event on p or on p+21 does not count, on p+1 and p+20 it does",
          res_ == [0, 1, 1, 1, 0], str(res_))
    Oy["upj"][:] = 0
    Oy["tko"][15] = 1
    My2 = dict(My)
    My2["cal"] = np.r_[np.arange(20241221, 20241232), np.arange(20250101, 20250101 + n - 11)]
    check("a flag dated after 2024-12-31 is judged on the jump part only (takeover days do not count)",
          int(ut.outcome_3(Oy, dict(My), [10], "UP", 20)[0]) == 1 and
          int(ut.outcome_3(Oy, My2, [11], "BIG", 20)[0]) == 0 and
          int(ut.outcome_3(Oy, My2, [10], "BIG", 20)[0]) == 1)
    ret = np.linspace(0.001, 0.06, n)
    s0y, s1y = np.zeros(n, np.int64), np.full(n, n - 1, np.int64)
    fw = ut.forward_paper_3(ret, s0y, s1y, np.zeros(n, bool), np.zeros(n), np.zeros(n, bool))
    exp = np.prod(1 + ret[7:27]) - 1                    # p = 5: close of p+1 = 6 to close of p+21 = 26
    check("paper position: close of p+1 to close of p+21", abs(fw[5] - exp) < 1e-5, "%g %g" % (fw[5], exp))
    # delisting: stock ends at cell 40 (last trading day), delisting return -0.5
    s1d = np.full(n, 40, np.int64)
    fw = ut.forward_paper_3(ret, s0y, s1d, np.ones(n, bool), np.full(n, -0.5), np.zeros(n, bool))
    exp = np.prod(1 + ret[31:41]) * 0.5 - 1            # p = 29: from 30 to 40, then the delisting return
    check("delisting: returns to the last trading day, then the delisting return, then the value stands still",
          abs(fw[29] - exp) < 1e-5 and np.isnan(fw[40]) and abs(fw[39] - (0.5 - 1)) < 1e-6)
    fw = ut.forward_paper_3(ret, s0y, s1d, np.zeros(n, bool), np.zeros(n), np.ones(n, bool))
    check("a position that would pass the end of the data is missing", np.isnan(fw[29]) and np.isfinite(fw[15]))
    # panel level: cause delisting with a missing return counts -30%, a merger with a missing one 0
    kc = K_CAUSE
    rc = m["dsf"][(m["dsf"].permno == PERM0 + kc) & (m["dsf"].dl == 0)].ret.to_numpy()
    c = cell_of(M, kc, L_C - 5)
    exp = np.prod(1 + rc[L_C - 3:L_C + 1]) * 0.7 - 1
    check("delisting for cause with a missing return counts -30%", abs(O["fwd"][c] - exp) < 1e-4,
          "%g %g" % (O["fwd"][c], exp))
    r2 = m["dsf"][(m["dsf"].permno == PERM0 + K_T2) & (m["dsf"].dl == 0)].ret.to_numpy()
    c = cell_of(M, K_T2, L_T2 - 5)
    exp = np.prod(1 + r2[L_T2 - 3:L_T2 + 1]) - 1
    check("a merger delisting with a missing return counts 0", abs(O["fwd"][c] - exp) < 1e-4)
    r1 = m["dsf"][(m["dsf"].permno == PERM0 + K_T1) & (m["dsf"].dl == 0)].ret.to_numpy()
    c = cell_of(M, K_T1, L_T1 - 5)
    check("a delisting return on file is used", abs(O["fwd"][c] - (np.prod(1 + r1[L_T1 - 3:L_T1 + 1]) * 1.01 - 1)) < 1e-4)
    ndl = int((m["dsf"].dl == 1).sum())
    check("delisting rows are set apart (no cell after the last trading day; counted)",
          M["nspan"][K_T1] == L_T1 + 1 and any(("delisting rows %d set apart" % ndl) in l for l in outs["panel"]))

    # ---- costs and the paper return
    check("cost: 0.30% at $2bn or more at p-1, 0.60% below",
          list(ut.cost_7(np.array([2e9, 1.99e9, 5e10]))) == [0.003, 0.006, 0.003])
    Mz = {"r5": np.array([0.01, -0.02, 0.0, 0.0, 0.0, 0.0]), "mvp": np.array([3e9, 1e9, 1e9, 1e9, 1e9, 1e9])}
    Oz = {"fwd": np.array([0.10, 0.05, 0.02, -0.04, 0.0, np.nan])}
    ctrl = np.array([[2, 3, -1], [2, 5, -1]])
    pr = ut.paper_return_7(Oz, Mz, ut.METRICS["A1"], np.array([0, 1]), np.zeros(2), ctrl)
    check("paper return: side of p-4..p return for A1, controls on the flag's side, minus costs",
          abs(pr[0] - (0.10 - (-0.01) - 0.003)) < 1e-12 and abs(pr[1] - (-0.05 + 0.02 - 0.006)) < 1e-12, str(pr))
    pr = ut.paper_return_7(Oz, Mz, ut.Metric("D", "down", "DOWN", True, None, None), np.array([0]), np.zeros(1),
                           np.array([[2, -1, -1]]))
    check("paper return: a down-side metric is short", abs(pr[0] - (-0.10 + 0.02 - 0.003)) < 1e-12)

    # ---- monthly statistic and Newey-West against a hand computation
    x = np.array([0.02, -0.01, 0.03, 0.00, 0.05, 0.01])
    T_ = len(x)
    mu = sum(x) / T_
    e_ = [v - mu for v in x]
    g0 = sum(v * v for v in e_) / T_
    g1 = sum(e_[i] * e_[i - 1] for i in range(1, T_)) / T_
    se = math.sqrt((g0 + 2 * 0.5 * g1) / T_)
    mm, ss, tt = ut.newey_west_t(x)
    check("Newey-West (one lag) equals a hand computation", abs(ss - se) < 1e-12 and abs(tt - mu / se) < 1e-9)
    check("one-sided p from the normal distribution", abs(ut.p_one_sided(1.6448536) - 0.05) < 1e-6)
    days_ = []
    fo, co = [], []
    # month 1: 12 flags on 6 days (usable); month 2: 12 flags on 4 days (not); month 3: 9 flags (not); month 4: 10/5
    for mth, nf, nd, fs, cs in ((201801, 12, 6, 0.5, 0.25), (201802, 12, 4, 1.0, 0.0), (201803, 9, 9, 1.0, 0.0),
                                (201804, 10, 5, 0.3, 0.1)):
        for i in range(nf):
            days_.append(mth * 100 + 1 + (i % nd))
            fo.append(1.0 if i < round(fs * nf) else 0.0)
            co.append(cs)
    mt = ut.monthly_test_7(np.array(days_), np.array(fo), np.array(co))
    d_exp = [0.5 - 0.25, 0.3 - 0.1]
    check("usable months: ten or more flags on five or more days", list(mt["usable"]) == [201801, 201804], str(mt["usable"]))
    check("monthly statistic: mean of d over its Newey-West error", abs(mt["mean"] - np.mean(d_exp)) < 1e-12
          and abs(mt["t"] - ut.newey_west_t(np.array(d_exp))[2]) < 1e-9)
    check("Holm is not applied here (no Holm code in the module; raw p-values printed)",
          not any("holm" in n.lower() for n in dir(ut)) and
          any("Holm's method is not applied" in l for l in outs["test_a"]))

    # ---- planted effect: lift above 1 and a small p
    r = res
    for mid in ("A1", "A2"):
        t = r[mid][0][("TEST", 20)]
        check("planted effect, %s: lift above 1 and p under 0.01 in the test years (lift %.2f, p %.2g, flags %d, "
              "usable months %d)" % (mid, t["lift"], t["p"], t["n"], t["usable"]),
              t["lift"] > 1.5 and t["p"] < 0.01 and (mid == "A1" or t["paper_t"] > 2), "paper t %s" % t["paper_t"])
    p_line = [l for l in outs["test_a"] if l.startswith("A1 TEST H=20")][0]
    check("the printed p is the raw p of the statistic", ("one-sided p %s" % ut._fmt(r["A1"][0][("TEST", 20)]["p"], "%.4g")) in p_line)
    bw = r["A1"][1]
    check("backward reading: printed for up-jumps, down-jumps and takeover days",
          set(bw) == {"up-jumps", "down-jumps", "takeover days"} and bw["up-jumps"][0] > 0
          and sum(1 for l in outs["test_a"] if "BACKWARD" in l) == 6)
    check("backward reading: with the planted effect, up-jumps are flagged more often than their controls",
          bw["up-jumps"][3] > bw["up-jumps"][4])
    check("counts first: flags by year printed in flags_a before any outcome",
          any(l.startswith("A2 COUNTS FIRST") for l in outs["flags_a"]) and not any("LIFT" in l for l in outs["flags_a"]))

    # ---- HINDSIGHT: change every value of some stocks after day T0; nothing dated up to T0 may move
    T0 = 20190628
    t0i = di(T0)
    h = {k: v.copy() if hasattr(v, "copy") else v for k, v in m.items()}
    dsf = h["dsf"]
    rng = np.random.default_rng(99)
    ch = [PERM0 + k for k in range(0, 200, 3)] + [PERM0 + K_T1, PERM0 + K_T2]
    sel = dsf.permno.isin(ch) & (dsf.d > T0)
    dsf.loc[sel, "ret"] = rng.normal(0, 0.05, sel.sum())
    dsf.loc[sel, "vol"] = dsf.loc[sel, "vol"] * rng.lognormal(0, 1.0, sel.sum())
    dsf.loc[sel, "prc"] = dsf.loc[sel, "prc"] * rng.uniform(0.2, 3.0, sel.sum())
    dsf.loc[sel, "shr"] = dsf.loc[sel, "shr"] * 1.7
    cut = dsf.permno.isin([PERM0 + 30]) & (dsf.d > 20200101)                   # a stock now ends in 2020
    dsf = dsf[~cut]
    h["dsf"] = dsf
    h["del"] = pd.concat([h["del"], pd.DataFrame([(PERM0 + 30, "2020-01-03", "MER", np.nan, "", "", "")],
                                                 columns=h["del"].columns)])
    fm = h["forms"]
    extra = pd.DataFrame([(700000 + k, cal_shift(T0, 3 + k), kd, 0) for k in range(0, 200, 3) for kd in (1, 2)],
                         columns=fm.columns)
    h["forms"] = pd.concat([fm[~((fm.day > T0) & fm.cik.isin([700000 + k for k in range(0, 200, 6)]))], extra]) \
        .drop_duplicates().sort_values(["cik", "day", "kind", "form"])
    mk = h["mkt"].copy()
    mk.loc[pd.to_datetime(mk.date) > pd.Timestamp(str(T0)), "vwretd"] += 0.001
    h["mkt"] = mk
    dB = os.path.join(tmp, "B")
    libB = write_market(h, dB)
    outsB, resB = run_all(dB, libB)
    MB, OB, FB = load_work(dB)
    cutB = __import__("json").load(open(os.path.join(dB, "ut_work", "cutoffs.json")))
    check("hindsight: cut-offs unchanged", cutB == cuts, "%s %s" % (cutB, cuts))
    for mid in ("A1", "A2"):
        ka, kb = keyed_flags(M, F, mid, T0), keyed_flags(MB, FB, mid, T0)
        check("hindsight, %s: every flag dated up to T and its controls unchanged (%d flags)" % (mid, len(ka)),
              ka == kb and len(ka) > 100)
    yl = lambda o, mid: [l for l in o["flags_a"] if l.startswith(mid + " COUNTS FIRST")][0]  # noqa: E731
    for mid in ("A1", "A2"):
        ya = dict(re.findall(r"(\d{4}): (\d+)", yl(outs, mid)))
        yb = dict(re.findall(r"(\d{4}): (\d+)", yl(outsB, mid)))
        check("hindsight, %s: counts by year up to 2018 unchanged" % mid,
              all(ya[y] == yb[y] for y in ya if int(y) <= 2018))
    pa, pb = M["perms"][M["stk"]], MB["perms"][MB["stk"]]
    da, db_ = M["cal"][M["cix"]], MB["cal"][MB["cix"]]
    ia = pd.DataFrame({"p": pa, "d": da, "i": np.arange(len(pa))})
    ib = pd.DataFrame({"p": pb, "d": db_, "j": np.arange(len(pb))})
    jn = ia[ia.d <= T0].merge(ib, on=["p", "d"])
    check("hindsight: cells up to T are all still there", len(jn) == int((da <= T0).sum()))
    ok = True
    for key in ("univ", "ratio", "r5", "rmean5", "sd60", "r20", "fifth", "ff12", "react", "mrg250", "mvp", "f8k"):
        x, y = M[key][jn.i.to_numpy()], MB[key][jn.j.to_numpy()]
        same = (x == y) | (pd.isna(x) & pd.isna(y)) if x.dtype.kind == "f" else (x == y)
        if not same.all():
            ok = False
            print("    differs:", key, int((~same).sum()))
    check("hindsight: universe, ratios, matching quantities and rule 4.4 inputs up to T unchanged", ok)
    output_guard(outsB, h, "hindsight market")

    # ---- a market without an effect: no lift above 1 with a small p
    mN = make_market(seed=11, effect=False)
    mN["mkt"] = None                                             # also exercises the market-return fallback
    dN = os.path.join(tmp, "N")
    libN = write_market(mN, dN)
    outsN, resN = run_all(dN, libN)
    check("fallback market return used when ut_mkt is absent", any("fallback" in l for l in outsN["panel"]))
    for mid in ("A1", "A2"):
        t = resN[mid][0][("TEST", 20)]
        check("no effect, %s: not (lift above 1 and p under 0.05) (lift %.2f, p %.2g, flags %d)"
              % (mid, t["lift"], t["p"], t["n"]), not (t["lift"] > 1 and t["p"] < 0.05) and t["n"] > 300)
    output_guard(outsN, mN, "no-effect market")
    print("  (all: %.0f s)" % (time.time() - t0))


if __name__ == "__main__":
    main()
