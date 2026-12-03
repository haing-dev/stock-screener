"""eq_rhf (runs on WRDS Cloud): the natural-resources fund leaderboard of
docs/research/equity/RESOURCES_HF_LEADERBOARD_REGISTRATION.md. Copy of eq_bhf 1.0.0 (resources) with the sector changed:
filers (any country) whose median share of 13F value in natural resources is >= 50%. 1.1.0 (user 2026-12-03, after the
1.0.0 run): sector = the whole resources and energy chain (RES_COND: farming/forestry, mining incl. uranium, oil and gas
and services, wood/paper, inorganic and organic chemicals, fertilisers, refining, primary metals, mining and oilfield
machinery, pipelines, power generation incl. nuclear, gas utilities, commodity trading, commodity trusts, royalties);
benchmarks SPY, XME, GDX. Internal names still say 'bio' (= sector). Seal-exempt job.

Prints only per-filer statistics (name, country, 13F value, holdings count, resources share, chained returns, calendar
year returns against XME / SPY) and, for named validation funds, their quarterly top-20 returns. No holding, no stock.

Job names (template steps only):
  eq_rhf_pull_v1 / v2 (1.1.0; re-run as v2b ... until ALL PULLS COMPLETE): pull(sql, save, out, DATA, budget=N)
  eq_rhf_v1 / v2: report(load, out, PART, PARTS)
"""
import math
import os
import time

import numpy as np
import pandas as pd

VERSION = "eq_rhf 1.1.0"
QENDS = ["%d-%s" % (y, d) for y in range(2020, 2026) for d in ("03-31", "06-30", "09-30", "12-31")][3:]  # 2020-12..2025-12
Q3Y = QENDS[8:]                       # 2022-12..2025-12 (13 quarter-ends) for the 3-year table
LAST13F = "2026-03-31"
ETFS = ("SPY", "XME", "GDX")
US = {"UNITED STATES", "USA", "US", "UNITED STATES OF AMERICA"}
RES_COND = ("p.siccd between 100 and 999 or "                                   # farming, forestry, fishing
            "p.siccd between 1000 and 1499 or "                                 # mining incl. uranium 1094, coal, oil and gas, quarrying, oilfield services
            "p.siccd between 2400 and 2499 or p.siccd between 2610 and 2631 or "  # wood, pulp and paper mills
            "p.siccd between 2810 and 2819 or p.siccd between 2860 and 2879 or "  # inorganic chemicals (lithium, rare earths, nuclear fuel), organic/biofuels, fertilisers
            "p.siccd between 2900 and 2999 or "                                 # refining, petroleum products
            "p.siccd between 3300 and 3399 or "                                 # primary metals: steel, aluminium, smelting, refining
            "p.siccd in (3532, 3533) or "                                       # mining and oilfield machinery
            "p.siccd between 4610 and 4619 or p.siccd = 4911 or "               # pipelines; power generation (incl. nuclear)
            "p.siccd between 4920 and 4932 or p.siccd = 4991 or "               # gas transmission/distribution; combined; cogeneration
            "p.siccd between 5050 and 5052 or p.siccd between 5150 and 5159 or " # metals, minerals and farm-product trading
            "p.siccd between 5171 and 5172 or p.siccd in (6221, 6792, 6795)")   # petroleum trading; commodity trusts; oil and mineral royalties
BIO_RULE = 0.50
QPRE = "eq_rhf2_q_"                   # 1.1.0: wider sector (energy incl. nuclear power, processing chain); 1.0.0 sets eq_rhf_q_ kept
BIO_SENS = (0.40, 0.50, 0.60)
MIN_VAL = 2.5e8
MIN_POS = 5
TOP = 20
YEARS = (2021, 2022, 2023, 2024, 2025)
MIN_YEARS_BEAT = 3
SEED = ["HELIKON", "SPROTT", "KOPERNIK", "TOCQUEVILLE", "ORION RESOURCE", "ELECTRUM", "GOEHRING", "CRESCAT",
        "EURO PACIFIC", "PAULSON", "FIRST EAGLE", "DONALD SMITH", "SAILINGSTONE", "ENCOMPASS", "CONDIRE", "DELBROOK",
        "BAKER STEEL", "RUFFER", "AMIRAL", "EXPLORATION CAPITAL", "EQUINOX", "KONWAVE", "TORTOISE", "KAYNE",
        "LIBERTY MINING", "VAN ECK", "U S GLOBAL", "CAMBRIA", "ADVISORY RESEARCH", "ELECTRON CAPITAL", "ADAGE",
        "TEMBO", "ZIMMER", "LUMINUS", "SEGRA", "ENERGY INCOME", "CUSHING", "HITE", "AROSA", "MMCAP", "SACHEM"]
VALID = ["HELIKON", "SPROTT", "KOPERNIK", "PAULSON", "TOCQUEVILLE"]


def _ym(d):
    return int(d[:4]) * 100 + int(d[5:7])


def _months(d, after):
    y, m = int(d[:4]), int(d[5:7])
    out = []
    for k in ((1, 2, 3) if after else (-2, -1, 0)):
        mm = m + k
        yy = y + (mm - 1) // 12
        mm = (mm - 1) % 12 + 1
        out.append(yy * 100 + mm)
    return out


def _qret(months):
    return ("select permno, exp(sum(ln(greatest(1 + coalesce(mthretx, mthret), 1e-9)))) - 1 as ret "
            "from crsp.msf_v2 where yyyymm in (%s) and coalesce(mthretx, mthret) is not null group by permno"
            % ",".join(str(x) for x in months))


Q_SQL = """/* eqrhf q %(d)s */
with h as (
  select mgrno, cusip, sum(shares)::float8 as sh, sum(shares * coalesce(prc, 0))::float8 as v13
  from tfn.s34 where fdate = rdate and rdate = '%(d)s' and shares > 0 group by mgrno, cusip),
tot as (select mgrno, count(*) as nall, sum(v13) as vall from h group by mgrno),
n as (select distinct cusip, permno, namedt, coalesce(nameenddt, date '2099-12-31') as ne
      from crsp.stocknames_v2 where cusip is not null),
k as (select distinct on (h.mgrno, h.cusip) h.mgrno, h.cusip, h.sh, n.permno
      from h join n on n.cusip = h.cusip and date '%(d)s' between n.namedt and n.ne
      order by h.mgrno, h.cusip, n.permno),
p as (select permno, abs(mthprc)::float8 as px, %(sic)s as siccd from crsp.msf_v2
      where yyyymm = %(ym)d and mthprc is not null and mthprc <> 0),
kv as (select k.mgrno, k.permno, sum(k.sh * p.px) as v,
              max(case when %(cond)s then 1 else 0 end) as bio
       from k join p on p.permno = k.permno group by k.mgrno, k.permno),
cnt as (select mgrno, count(*) as ncrsp, sum(v) as vcrsp, sum(v * bio) as vbio from kv group by mgrno),
r as (select mgrno, permno, v, bio, row_number() over (partition by mgrno order by v desc, permno) as rk from kv),
t as (select mgrno, permno, v, bio from r where rk <= %(top)d),
e as (%(qe)s),
x as (%(qx)s)
select t.mgrno, max(tot.nall) as nall, max(tot.vall) as vall, max(cnt.ncrsp) as ncrsp, max(cnt.vcrsp) as vcrsp,
  max(cnt.vbio) as vbio, count(*) as n20, sum(t.v) as v20, sum(t.v * t.bio) as v20bio,
  sum(case when e.ret is not null then t.v * e.ret end) / nullif(sum(case when e.ret is not null then t.v end), 0) as mw_end,
  avg(e.ret) as ew_end, count(e.ret) as n_end,
  sum(case when x.ret is not null then t.v * x.ret end) / nullif(sum(case when x.ret is not null then t.v end), 0) as mw_next,
  avg(x.ret) as ew_next, count(x.ret) as n_next
from t join tot on tot.mgrno = t.mgrno join cnt on cnt.mgrno = t.mgrno
left join e on e.permno = t.permno left join x on x.permno = t.permno
group by t.mgrno"""

# SIC expression in msf_v2 (confirmed by job bhf_meta_v1 for eq_bhf)
SIC_EXPR = "siccd"

ETF_SQL = """/* eqrhf etf */
select m.permno, s.ticker, m.yyyymm, m.mthretx, m.mthret from crsp.msf_v2 m
join (select distinct permno, ticker from crsp.stksecurityinfohist
      where ticker in ('SPY','XME','GDX') and securitytype = 'FUND' and secinfoenddt >= '2020-10-01') s
  on s.permno = m.permno
where m.yyyymm between 202010 and 202512"""


def _clean(e):
    s = str(e).split("[SQL")[0].strip().splitlines()
    return "%s: %s" % (type(e).__name__, (s[0] if s else "")[:200])


def pull(sql, save, out, data, budget=7200):
    t0 = time.time()
    left = 0

    def have(name):
        return bool(data) and os.path.exists(os.path.join(data, name + ".csv.gz"))

    def step(name, fn):
        nonlocal left
        if have(name):
            return
        if time.time() - t0 > budget:
            left += 1
            return
        t1 = time.time()
        try:
            df = fn()
        except Exception as e:  # noqa: BLE001
            raise RuntimeError("%s not pulled: %s" % (name, _clean(e))) from None
        if data:
            save(name + "_part", df)
            os.replace(os.path.join(data, name + "_part.csv.gz"), os.path.join(data, name + ".csv.gz"))
        else:
            save(name, df)
        out("  %-18s %8d rows %6.0f s" % (name, len(df), time.time() - t1))

    out(VERSION)
    step("eq_rhf_names", lambda: sql("/* eqrhf names */ select mgrno, mgrname, country, rdate1, rdate2 from tfn.s34names"))
    step("eq_rhf_etf", lambda: sql(ETF_SQL))
    step("eq_rhf_last", lambda: sql("/* eqrhf last */ select mgrno, count(distinct cusip) as nall, "
                                    "sum(shares * coalesce(prc, 0))::float8 as vall from tfn.s34 where fdate = rdate "
                                    "and rdate = '%s' and shares > 0 group by mgrno" % LAST13F))
    for d in QENDS:
        step(QPRE + "%s" % d[:7].replace("-", ""), lambda d=d: sql(Q_SQL % {
            "d": d, "ym": _ym(d), "top": TOP, "sic": SIC_EXPR, "cond": RES_COND,
            "qe": _qret(_months(d, False)), "qx": _qret(_months(d, True))}))
    out("pull: %s after %.0f s" % (("%d data sets left for the next run" % left) if left else "ALL PULLS COMPLETE",
                                    time.time() - t0))


# ----------------------------------------------------------------------------------------------------- report
def _chain(r):
    r = np.asarray(r, float)
    return float(np.prod(1 + r) - 1) if len(r) and np.all(np.isfinite(r)) else float("nan")


def _ann(c, years):
    return (1 + c) ** (1.0 / years) - 1 if np.isfinite(c) and c > -1 else float("nan")


def _p(x, w=7):
    return ("%*.1f" % (w, 100 * x)) if x is not None and np.isfinite(x) else " " * (w - 2) + "na"


def _table(load):
    names = load("eq_rhf_names")
    names["rdate2"] = pd.to_datetime(names.rdate2, errors="coerce")
    names = names.sort_values(["mgrno", "rdate2"]).groupby("mgrno").tail(1).set_index("mgrno")
    q = []
    for d in QENDS:
        f = load(QPRE + "%s" % d[:7].replace("-", ""))
        f["q"] = d
        q.append(f)
    q = pd.concat(q, ignore_index=True)
    q["mgrno"] = q.mgrno.astype("int64")
    last = load("eq_rhf_last").set_index("mgrno")
    return names, q, last


def _etf(load):
    """{ticker: {quarter-end: price return over the quarter ending there}}, plus a check line per ETF."""
    e = load("eq_rhf_etf")
    e["r"] = pd.to_numeric(e.mthretx, errors="coerce").fillna(pd.to_numeric(e.mthret, errors="coerce"))
    out, info = {}, []
    for t in ETFS:
        g = e[e.ticker.astype(str).str.strip() == t]
        perms = sorted(set(int(x) for x in g.permno))
        if len(perms) != 1:
            info.append("%s: %d permnos %s" % (t, len(perms), perms))
        g = g.drop_duplicates("yyyymm").set_index("yyyymm").r
        info.append("%s permno %s months %d" % (t, perms, len(g)))
        out[t] = {d: _chain([g.get(m, np.nan) for m in _months(d, False)]) for d in QENDS[1:]}
    return out, info


def _stats(q, ends):
    """Per filer over the quarter-ends `ends` (all present, >= MIN_POS CRSP holdings each): START returns (weights at
    q-1, return over q) for the quarters ending at ends[1:], resources shares, calendar years (5-year window only)."""
    piv = {c: q.pivot(index="mgrno", columns="q", values=c) for c in
           ("mw_next", "ew_next", "ncrsp", "vall", "nall", "v20", "vcrsp", "vbio", "v20bio")}
    full = piv["ncrsp"].reindex(columns=ends)
    ok = full.notna().all(axis=1) & (full.fillna(0) >= MIN_POS).all(axis=1)
    rows = []
    last = ends[-1]
    for m in full.index[ok]:
        sm = piv["mw_next"].loc[m, ends[:-1]].to_numpy(float)
        se = piv["ew_next"].loc[m, ends[:-1]].to_numpy(float)
        vc = piv["vcrsp"].loc[m, ends].to_numpy(float)
        vb = piv["vbio"].loc[m, ends].to_numpy(float)
        share = np.where(vc > 0, np.nan_to_num(vb) / np.where(vc > 0, vc, 1), np.nan)
        v20 = piv["v20"].loc[m, last]
        row = {"mgrno": m, "mw": _chain(sm), "ew": _chain(se), "mw3": _chain(sm[-12:]), "ew3": _chain(se[-12:]),
               "q4": sm[-1], "val25": piv["vall"].loc[m, last], "nall25": piv["nall"].loc[m, last],
               "top20w": v20 / piv["vall"].loc[m, last] if piv["vall"].loc[m, last] else float("nan"),
               "bio_med": float(np.nanmedian(share)), "bio25": share[-1],
               "top20bio": (piv["v20bio"].loc[m, last] / v20) if v20 else float("nan")}
        if len(sm) == 20:
            for i, y in enumerate(YEARS):
                row["y%d" % y] = _chain(sm[4 * i:4 * i + 4])
        rows.append(row)
    return pd.DataFrame(rows), piv, int(ok.sum())


def _region(c):
    c = (c or "").strip().upper()
    return "US" if c in US else ("other" if c else "blank")


def _prep(load):
    names, q, last = _table(load)
    etf, info = _etf(load)
    bench = {}
    for t in ETFS:
        r = [etf[t][d] for d in QENDS[1:]]
        b = {"c5": _chain(r), "c3": _chain(r[-12:]), "q4": r[-1]}
        b["a5"], b["a3"] = _ann(b["c5"], 5), _ann(b["c3"], 3)
        for i, y in enumerate(YEARS):
            b["y%d" % y] = _chain(r[4 * i:4 * i + 4])
        bench[t] = b
    tabs = {}
    for win, ends, yrs in (("5y", QENDS, 5), ("3y", Q3Y, 3)):
        st, piv, nfull = _stats(q, ends)
        st["name"] = st.mgrno.map(names.mgrname).fillna("?").astype(str).str.strip()
        st["country"] = st.mgrno.map(names.country).fillna("").astype(str).str.strip()
        st["region"] = st.country.map(_region)
        st["val26"] = st.mgrno.map(last.vall)
        st["ann"] = st.mw.map(lambda x: _ann(x, yrs))
        st["ann_ew"] = st.ew.map(lambda x: _ann(x, yrs))
        st["ann3"] = st.mw3.map(lambda x: _ann(x, 3))
        st["ann3_ew"] = st.ew3.map(lambda x: _ann(x, 3))
        st["vs_xbi"] = st.ann - bench["XME"]["a%d" % yrs]
        if win == "5y":
            st["beat_xbi"] = sum((st["y%d" % y] > bench["XME"]["y%d" % y]).astype(int) for y in YEARS)
            st["beat_spy"] = sum((st["y%d" % y] > bench["SPY"]["y%d" % y]).astype(int) for y in YEARS)
            st["consistent"] = ((st.ann > bench["XME"]["a5"]) & (st.ann > bench["SPY"]["a5"]) &
                                (st.beat_xbi >= MIN_YEARS_BEAT))
        uni = st[(st.val25 >= MIN_VAL) & (st.bio_med >= BIO_RULE)]       # any country
        uni = uni.sort_values("ann", ascending=False).reset_index(drop=True)
        uni["rank"] = np.arange(1, len(uni) + 1)
        tabs[win] = {"all": st, "uni": uni, "nfull": nfull, "piv": piv}
    return names, q, bench, info, tabs


def _row(r, win, both):
    s = "%4d %-8d %-34s %-5s %6.2f %6s %4d %5s %5s %5s | %8s %6s | %6s | %6s | %7s | %6s" % (
        r["rank"], r.mgrno, r["name"][:34], r.country[:5], r.val25 / 1e9,
        ("%6.2f" % (r.val26 / 1e9)) if np.isfinite(r.val26) else "    na", int(r.nall25), _p(r.top20w, 5),
        _p(r.bio_med, 5), _p(r.bio25, 5), _p(r.mw, 8), _p(r.ann, 6), _p(r.ann_ew, 6), _p(r.ann3, 6), _p(r.q4, 7),
        _p(r.vs_xbi, 6))
    if win == "5y":
        s += " | " + " ".join(_p(r["y%d" % y], 6) for y in YEARS) + " | %d %d %s" % (
            r.beat_xbi, r.beat_spy, "C" if r.consistent else "-")
    else:
        s += " | %s" % ("5y" if r.mgrno in both else "")
    return s


def report(load, out, part=1, parts=3):
    names, q, bench, info, tabs = _prep(load)
    t5, t3 = tabs["5y"], tabs["3y"]
    if part == 1:
        out("%s report part 1 of %d: universe, benchmarks, seed list, validation" % (VERSION, parts))
        for win, t in (("5y", t5), ("3y", t3)):
            st = t["all"]
            out("%s window: filers with a 13F at every quarter-end and >= %d CRSP holdings each: %d" % (win, MIN_POS, t["nfull"]))
            big = st[st.val25 >= MIN_VAL]
            out("  all countries: %d (US %d); 13F value >= $250m at 2025-12: %d (>= $500m: %d; >= $1bn: %d; $100m-$250m: %d)" % (
                len(st), int((st.region == "US").sum()), len(big), int((st.val25 >= 5e8).sum()),
                int((st.val25 >= 1e9).sum()), int(((st.val25 >= 1e8) & (st.val25 < MIN_VAL)).sum())))
            out("  resources median share >= 40%% / 50%% / 60%%: %s  (rule: 50%%)" % " / ".join(
                str(int((big.bio_med >= s).sum())) for s in BIO_SENS))
            out("  of the universe, not US filers: %d" % int(
                ((st.region != "US") & (st.val25 >= MIN_VAL) & (st.bio_med >= BIO_RULE)).sum()))
            if win == "5y":
                u = t["uni"]
                out("  resources universe: %d; consistent (5y ann > XME and > SPY, beat XME in >= %d of 5 years): %d" % (
                    len(u), MIN_YEARS_BEAT, int(u.consistent.sum())))
        out("ETF check: " + "; ".join(info))
        for tk in ETFS:
            b = bench[tk]
            out("%s price return: 5y %s%% (%s%%/yr), 3y %s%% (%s%%/yr); years %s" % (
                tk, _p(b["c5"]), _p(b["a5"]), _p(b["c3"]), _p(b["a3"]),
                " ".join("%d %s" % (y, _p(b["y%d" % y], 6)) for y in YEARS)))
        out("benchmark quarters 2023-12..2025-12 (%):")
        etf, _ = _etf(load)
        for tk in ETFS:
            out("  %-4s " % tk + " ".join(_p(etf[tk][d], 6) for d in QENDS[-9:]))
        out("share of top-20 value with a quarter return (median over filer-quarters): %s" %
            _p(np.nanmedian((q.n_next / q.n20).to_numpy(float))))
        out("")
        out("SEED LIST (checks the filter, never selects): pattern | mgrno name country | val25 $bn | bio median | "
            "5y 3y history | in 5y / 3y universe (failing filter)")
        a5 = t5["all"].set_index("mgrno")
        a3 = t3["all"].set_index("mgrno")
        u5, u3 = set(t5["uni"].mgrno), set(t3["uni"].mgrno)
        for pat in SEED:
            hit = names[names.mgrname.astype(str).str.upper().str.contains(pat, regex=False)]
            if not len(hit):
                out("  %-20s no filer name matches" % pat)
                continue
            for m, r in hit.iterrows():
                if m not in q.mgrno.values:
                    continue
                src = a5 if m in a5.index else (a3 if m in a3.index else None)
                if src is None:
                    out("  %-20s %-8d %-34s %-14s no full history" % (pat, m, str(r.mgrname).strip()[:34],
                                                                       str(r.country).strip()[:14]))
                    continue
                x = src.loc[m]
                why = []
                if not x.val25 >= MIN_VAL:
                    why.append("value")
                if not x.bio_med >= BIO_RULE:
                    why.append("resources share")
                out("  %-20s %-8d %-34s %-14s %6.2f %5s %s %s | %s / %s %s" % (
                    pat, m, str(r.mgrname).strip()[:34], str(r.country).strip()[:14], x.val25 / 1e9, _p(x.bio_med, 5),
                    "5y" if m in a5.index else "--", "3y" if m in a3.index else "--", "yes" if m in u5 else "no",
                    "yes" if m in u3 else "no", ",".join(why)))
        out("")
        out("VALIDATION: START quarterly top-20 returns, % (weights at the previous quarter end, return over the quarter)")
        out("      quarter  " + " ".join("%7s" % d[:7] for d in QENDS[-9:]))
        piv = t5["piv"]
        for pat in VALID:
            hit = names[names.mgrname.astype(str).str.upper().str.contains(pat, regex=False)]
            for m, r in hit.iterrows():
                if m not in piv["mw_next"].index:
                    continue
                mn = piv["mw_next"].reindex(columns=QENDS).loc[m]
                en = piv["ew_next"].reindex(columns=QENDS).loc[m]
                pm = {QENDS[i + 1]: mn.get(QENDS[i]) for i in range(len(QENDS) - 1)}
                pe = {QENDS[i + 1]: en.get(QENDS[i]) for i in range(len(QENDS) - 1)}
                out("  %-8d %s (%s)" % (m, str(r.mgrname).strip(), str(r.country).strip()))
                out("      ST MW    " + " ".join(_p(pm.get(d)) for d in QENDS[-9:]))
                out("      ST EW    " + " ".join(_p(pe.get(d)) for d in QENDS[-9:]))
        return
    hdr = ("rank mgrno    name                               ctry  val25  val26  n25 top20 bioMd bio25 | {w} MW cum "
           "   ann |  EW ann | 3y ann | Q4'25 | vsXME")
    if part == 2:
        u = t5["uni"]
        out("%s report part 2 of %d: 5-year table, resources funds (any country) (13F >= $250m at 2025-12, median resources share "
            ">= 50%%, all 21 quarter-ends 2020-12..2025-12); ranked on 5y START MW annualised; returns %%, value $bn; "
            "years = START MW calendar-year returns; then years beating XME, SPY; C = consistent" % (VERSION, parts))
        out("XME years " + " ".join(_p(bench["XME"]["y%d" % y], 6) for y in YEARS) + " | SPY years " +
            " ".join(_p(bench["SPY"]["y%d" % y], 6) for y in YEARS))
        out(hdr.format(w="5y") + " |   2021   2022   2023   2024   2025 | X S C")
        for _, r in u.iterrows():
            out(_row(r, "5y", set()))
        return
    u = t3["uni"]
    both = set(t5["uni"].mgrno)
    out("%s report part 3 of %d: 3-year table (13 quarter-ends 2022-12..2025-12, START returns Q1 2023-Q4 2025), "
        "same filters, resources median over those 13; 5y = also in part 2" % (VERSION, parts))
    out(hdr.format(w="3y") + " | 5y")
    for _, r in u.iterrows():
        out(_row(r, "3y", both))
