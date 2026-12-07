"""eq_shf (runs on WRDS Cloud): sector fund leaderboards for the Fund Tracker site (crash-triage fundsite), per
docs/research/equity/SECTOR_HF_LEADERBOARD_REGISTRATION.md. Same method as eq_rhf 1.1.0 / eq_bhf 1.0.0 (HedgeFollow
START returns of the 13F top 20, weights at the previous quarter end), run for four sectors in one pull:
energy (XLE), materials = mining, metals and materials (XME), financials incl. fintech (XLF), tech incl. AI (XLK).
A filer belongs to a sector when its median share of 13F value in that sector is at least half (CRSP header SIC, plus a
ticker list for fintech and AI-infrastructure names coded elsewhere). Seal-exempt job; prints per-filer statistics only.

Jobs: eq_shf_pull_v1 (re-run as v1b ... until ALL PULLS COMPLETE): pull(sql, save, out, DATA, budget=N)
      eq_shf_v1: report(load, out, PART, 9): part 1 overview, parts 2-9 = (energy, materials, financials, tech) x (5y, 3y)
      eq_shf_v2 (1.1.0, no new pull): report(load, out, 10, 10): generalists = filers below 50% in every sector above
      and in biotech (eq_bhf data sets), 13F >= $1bn, 10-300 holdings, top 20 >= 40% of 13F value, ranked on the 5y
      START return; benchmark SPY (consistent = beat SPY over 5y and in >= 3 of 5 calendar years)
"""
import math
import os
import time

import numpy as np
import pandas as pd

VERSION = "eq_shf 1.1.0"
QENDS = ["%d-%s" % (y, d) for y in range(2020, 2026) for d in ("03-31", "06-30", "09-30", "12-31")][3:]  # 2020-12..2025-12
Q3Y = QENDS[8:]
LAST13F = "2026-03-31"
ETFS = ("SPY", "XLE", "XME", "XLF", "XLK", "IWM")
US = {"UNITED STATES", "USA", "US", "UNITED STATES OF AMERICA"}
FIN_TICKERS = ['ACIW', 'ADP', 'AFRM', 'BILL', 'BR', 'CHYM', 'COIN', 'CPAY', 'CRCL', 'DAVE', 'DLO', 'EEFT', 'FI', 'FIS', 'FISV', 'FLT', 'FLYW', 'FOUR', 'GPN', 'HOOD', 'INTU', 'JKHY', 'KLAR', 'LC', 'MA', 'MKTX', 'MQ', 'NU', 'OPFI', 'PAGS', 'PAYO', 'PAYX', 'PYPL', 'RELY', 'SOFI', 'SQ', 'SSNC', 'STNE', 'TOI', 'TOST', 'TW', 'UPST', 'V', 'WEX', 'WU', 'XYZ']
TECH_TICKERS = ['ABNB', 'AMZN', 'APLD', 'ASML', 'BKNG', 'CIFR', 'CRWV', 'DASH', 'DLR', 'ENTG', 'EQIX', 'ETN', 'GEV', 'IREN', 'KLAC', 'LRCX', 'MRVL', 'MU', 'NBIS', 'NFLX', 'ONTO', 'PWR', 'SNDK', 'SPOT', 'STX', 'TER', 'TSLA', 'TSM', 'UBER', 'VRT', 'WDC']
SECTORS = {
    "energy": ("XLE", "p.siccd = 1094 or p.siccd between 1220 and 1241 or p.siccd between 1300 and 1389 or "
               "p.siccd between 2860 and 2869 or p.siccd between 2900 and 2999 or p.siccd = 3533 or "
               "p.siccd between 4610 and 4619 or p.siccd between 4910 and 4939 or p.siccd = 4991 or "
               "p.siccd between 5171 and 5172 or p.siccd = 6792"),
    "materials": ("XME", "p.siccd between 100 and 999 or p.siccd between 1000 and 1099 or p.siccd between 1400 and 1499 or "
                  "p.siccd between 2400 and 2499 or p.siccd between 2610 and 2631 or p.siccd between 2800 and 2829 or "
                  "p.siccd between 2870 and 2879 or p.siccd = 3241 or p.siccd between 3300 and 3399 or p.siccd = 3532 or "
                  "p.siccd between 5050 and 5052 or p.siccd between 5150 and 5159 or p.siccd in (6221, 6795)"),
    "financials": ("XLF", "(p.siccd between 6000 and 6411 and p.siccd not between 6370 and 6399) or "
                   "(p.siccd between 6700 and 6799 and p.siccd not in (6792, 6795, 6798) and p.siccd not between 6720 and 6726) or "
                   + "p.permno in (select permno from crsp.stksecurityinfohist where ticker in ('ACIW','ADP','AFRM','BILL','BR','CHYM','COIN','CPAY','CRCL','DAVE','DLO','EEFT','FI','FIS','FISV','FLT','FLYW','FOUR','GPN','HOOD','INTU','JKHY','KLAR','LC','MA','MKTX','MQ','NU','OPFI','PAGS','PAYO','PAYX','PYPL','RELY','SOFI','SQ','SSNC','STNE','TOI','TOST','TW','UPST','V','WEX','WU','XYZ') and secinfoenddt >= '2020-10-01')"),
    "tech": ("XLK", "p.siccd between 3570 and 3579 or (p.siccd between 3600 and 3699 and p.siccd not between 3630 and 3652) or "
             "p.siccd between 3820 and 3829 or p.siccd = 4899 or p.siccd between 7370 and 7379 or " + "p.permno in (select permno from crsp.stksecurityinfohist where ticker in ('ABNB','AMZN','APLD','ASML','BKNG','CIFR','CRWV','DASH','DLR','ENTG','EQIX','ETN','GEV','IREN','KLAC','LRCX','MRVL','MU','NBIS','NFLX','ONTO','PWR','SNDK','SPOT','STX','TER','TSLA','TSM','UBER','VRT','WDC') and secinfoenddt >= '2020-10-01')"),
}
ORDER = ("energy", "materials", "financials", "tech")
BIO_RULE = 0.50
BIO_SENS = (0.40, 0.50, 0.60)
MIN_VAL = 2.5e8
MIN_POS = 5
TOP = 20
YEARS = (2021, 2022, 2023, 2024, 2025)
MIN_YEARS_BEAT = 3
QPRE = "eq_shf_q_"
GEN_MIN_VAL = 1e9
GEN_POS = (10, 300)
GEN_TOP20 = 0.40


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


Q_SQL = """/* eqshf q %(d)s */
with h as (
  select mgrno, cusip, sum(shares)::float8 as sh, sum(shares * coalesce(prc, 0))::float8 as v13
  from tfn.s34 where fdate = rdate and rdate = '%(d)s' and shares > 0 group by mgrno, cusip),
tot as (select mgrno, count(*) as nall, sum(v13) as vall from h group by mgrno),
n as (select distinct cusip, permno, namedt, coalesce(nameenddt, date '2099-12-31') as ne
      from crsp.stocknames_v2 where cusip is not null),
k as (select distinct on (h.mgrno, h.cusip) h.mgrno, h.cusip, h.sh, n.permno
      from h join n on n.cusip = h.cusip and date '%(d)s' between n.namedt and n.ne
      order by h.mgrno, h.cusip, n.permno),
p as (select permno, abs(mthprc)::float8 as px, siccd from crsp.msf_v2
      where yyyymm = %(ym)d and mthprc is not null and mthprc <> 0),
kv as (select k.mgrno, k.permno, sum(k.sh * p.px) as v, %(flags)s
       from k join p on p.permno = k.permno group by k.mgrno, k.permno),
cnt as (select mgrno, count(*) as ncrsp, sum(v) as vcrsp, %(vb)s from kv group by mgrno),
r as (select kv.*, row_number() over (partition by mgrno order by v desc, permno) as rk from kv),
t as (select * from r where rk <= %(top)d),
e as (%(qe)s),
x as (%(qx)s)
select t.mgrno, max(tot.nall) as nall, max(tot.vall) as vall, max(cnt.ncrsp) as ncrsp, max(cnt.vcrsp) as vcrsp,
  %(vbmax)s, count(*) as n20, sum(t.v) as v20, %(v20b)s,
  sum(case when e.ret is not null then t.v * e.ret end) / nullif(sum(case when e.ret is not null then t.v end), 0) as mw_end,
  avg(e.ret) as ew_end, count(e.ret) as n_end,
  sum(case when x.ret is not null then t.v * x.ret end) / nullif(sum(case when x.ret is not null then t.v end), 0) as mw_next,
  avg(x.ret) as ew_next, count(x.ret) as n_next
from t join tot on tot.mgrno = t.mgrno join cnt on cnt.mgrno = t.mgrno
left join e on e.permno = t.permno left join x on x.permno = t.permno
group by t.mgrno"""


def _sql_parts():
    return {"flags": ", ".join("max(case when %s then 1 else 0 end) as f_%s" % (SECTORS[s][1], s) for s in ORDER),
            "vb": ", ".join("sum(v * f_%s) as vb_%s" % (s, s) for s in ORDER),
            "vbmax": ", ".join("max(cnt.vb_%s) as vb_%s" % (s, s) for s in ORDER),
            "v20b": ", ".join("sum(t.v * t.f_%s) as v20b_%s" % (s, s) for s in ORDER)}


ETF_SQL = """/* eqshf etf */
select m.permno, s.ticker, m.yyyymm, m.mthretx, m.mthret from crsp.msf_v2 m
join (select distinct permno, ticker from crsp.stksecurityinfohist
      where ticker in (%s) and securitytype = 'FUND' and secinfoenddt >= '2020-10-01') s
  on s.permno = m.permno
where m.yyyymm between 202010 and 202512""" % ",".join("'%s'" % t for t in ETFS)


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
    step("eq_shf_names", lambda: sql("/* eqshf names */ select mgrno, mgrname, country, rdate1, rdate2 from tfn.s34names"))
    step("eq_shf_etf", lambda: sql(ETF_SQL))
    step("eq_shf_last", lambda: sql("/* eqshf last */ select mgrno, count(distinct cusip) as nall, "
                                    "sum(shares * coalesce(prc, 0))::float8 as vall from tfn.s34 where fdate = rdate "
                                    "and rdate = '%s' and shares > 0 group by mgrno" % LAST13F))
    parts = _sql_parts()
    for d in QENDS:
        step(QPRE + d[:7].replace("-", ""), lambda d=d: sql(Q_SQL % dict(
            parts, d=d, ym=_ym(d), top=TOP, qe=_qret(_months(d, False)), qx=_qret(_months(d, True)))))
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
    names = load("eq_shf_names")
    names["rdate2"] = pd.to_datetime(names.rdate2, errors="coerce")
    names = names.sort_values(["mgrno", "rdate2"]).groupby("mgrno").tail(1).set_index("mgrno")
    q = []
    for d in QENDS:
        f = load(QPRE + "%s" % d[:7].replace("-", ""))
        f["q"] = d
        q.append(f)
    q = pd.concat(q, ignore_index=True)
    q["mgrno"] = q.mgrno.astype("int64")
    last = load("eq_shf_last").set_index("mgrno")
    return names, q, last


def _etf(load):
    """{ticker: {quarter-end: price return over the quarter ending there}}, plus a check line per ETF."""
    e = load("eq_shf_etf")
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


def _prep(load, sector):
    names, q, last = _table(load)
    q = q.copy()
    q["vbio"] = q["vb_%s" % sector]
    q["v20bio"] = q["v20b_%s" % sector]
    etf, info = _etf(load)
    sb = SECTORS[sector][0]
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
        st["vs_xbi"] = st.ann - bench[sb]["a%d" % yrs]
        if win == "5y":
            st["beat_xbi"] = sum((st["y%d" % y] > bench[sb]["y%d" % y]).astype(int) for y in YEARS)
            st["beat_spy"] = sum((st["y%d" % y] > bench["SPY"]["y%d" % y]).astype(int) for y in YEARS)
            st["consistent"] = ((st.ann > bench[sb]["a5"]) & (st.ann > bench["SPY"]["a5"]) &
                                (st.beat_xbi >= MIN_YEARS_BEAT))
        uni = st[(st.val25 >= MIN_VAL) & (st.bio_med >= BIO_RULE)]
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


def _bio_med(load):
    """Median biotech share per filer over QENDS from the eq_bhf quarter data sets (None when they are gone)."""
    try:
        rows = []
        for d in QENDS:
            f = load("eq_bhf_q_%s" % d[:7].replace("-", ""))
            f = f[["mgrno", "vbio", "vcrsp"]].copy()
            f["s"] = pd.to_numeric(f.vbio, errors="coerce") / pd.to_numeric(f.vcrsp, errors="coerce")
            rows.append(f[["mgrno", "s"]])
        b = pd.concat(rows)
        b["mgrno"] = b.mgrno.astype("int64")
        return b.groupby("mgrno").s.median()
    except Exception:  # noqa: BLE001
        return None


def _generalists(load, out):
    shares = {}
    tab = None
    for s in ORDER:
        names, q, bench, info, tabs = _prep(load, s)
        st = tabs["5y"]["all"]
        shares[s] = st.set_index("mgrno").bio_med
        if tab is None:
            tab = st.copy()
    tab = tab.set_index("mgrno")
    for s in ORDER:
        tab["sh_" + s] = shares[s].reindex(tab.index)
    bio = _bio_med(load)
    tab["sh_bio"] = bio.reindex(tab.index) if bio is not None else np.nan
    spy = bench["SPY"]
    tab["beat_spy"] = sum((tab["y%d" % y] > spy["y%d" % y]).astype(int) for y in YEARS)
    tab["consistent"] = (tab.ann > spy["a5"]) & (tab.beat_spy >= MIN_YEARS_BEAT)
    spec = (tab[["sh_" + s for s in ORDER]].max(axis=1) >= BIO_RULE) | (tab.sh_bio.fillna(0) >= BIO_RULE)
    size = (tab.val25 >= GEN_MIN_VAL) & tab.nall25.between(*GEN_POS) & (tab.top20w >= GEN_TOP20)
    out("biotech shares from eq_bhf: %s" % ("found" if bio is not None else "NOT FOUND (biotech specialists not removed)"))
    out("5y filers %d; >= $1bn with 10-300 holdings and top 20 >= 40%%: %d; of these sector specialists (>= 50%% in "
        "energy, materials, financials, tech or biotech): %d; generalists: %d; beat SPY over 5y: %d; consistent: %d" % (
            len(tab), int(size.sum()), int((size & spec).sum()), int((size & ~spec).sum()),
            int((size & ~spec & (tab.ann > spy["a5"])).sum()), int((size & ~spec & tab.consistent).sum())))
    g = tab[size & ~spec & (tab.ann > spy["a5"])].sort_values("ann", ascending=False).reset_index()
    out("SPY years " + " ".join(_p(spy["y%d" % y], 6) for y in YEARS) + "; 5y %s%%/yr" % _p(spy["a5"]))
    out("rank mgrno    name                               ctry   val25  hold top20 | 5y ann  3y ann | "
        "  2021   2022   2023   2024   2025 | S C | max sector share")
    for i, r in g.iterrows():
        top = max(ORDER + ("bio",), key=lambda s: -1 if pd.isna(r["sh_" + s]) else r["sh_" + s])
        out("%4d %-8d %-34s %-5s %6.1f %5d %5.0f | %6s  %6s | %s | %d %s | %s %s" % (
            i + 1, r.mgrno, str(r["name"])[:34], str(r.country)[:5], r.val25 / 1e9, r.nall25, 100 * r.top20w,
            _p(r.ann), _p(r.ann3), " ".join(_p(r["y%d" % y], 6) for y in YEARS), r.beat_spy,
            "C" if r.consistent else " ", top, _p(r["sh_" + top])))


def report(load, out, part=1, parts=9):
    if part == 10:
        out("%s report part 10: GENERALISTS (not specialists in any tab), 5-year table vs SPY" % VERSION)
        _generalists(load, out)
        return
    if part == 1:
        out("%s report part 1 of %d: universe per sector, benchmarks" % (VERSION, parts))
        info = bench = None
        for s in ORDER:
            names, q, bench, info, tabs = _prep(load, s)
            for win in ("5y", "3y"):
                t = tabs[win]
                st = t["all"]
                big = st[st.val25 >= MIN_VAL]
                line = "%-10s %s: full-history filers %d, >= $250m %d; sector median share >= 40/50/60 pct: %s" % (
                    s, win, t["nfull"], len(big), " / ".join(str(int((big.bio_med >= x).sum())) for x in BIO_SENS))
                if win == "5y":
                    line += "; consistent vs %s and SPY: %d" % (SECTORS[s][0], int(t["uni"].consistent.sum()))
                out(line)
        out("ETF check: " + "; ".join(info))
        for tk in ETFS:
            b = bench[tk]
            out("%s price return: 5y %s%% (%s%%/yr), 3y %s%% (%s%%/yr); years %s" % (
                tk, _p(b["c5"]), _p(b["a5"]), _p(b["c3"]), _p(b["a3"]),
                " ".join("%d %s" % (y, _p(b["y%d" % y], 6)) for y in YEARS)))
        return
    s = ORDER[(part - 2) // 2]
    win = "5y" if part % 2 == 0 else "3y"
    sb = SECTORS[s][0]
    names, q, bench, info, tabs = _prep(load, s)
    hdr = ("rank mgrno    name                               ctry  val25  val26  n25 top20 secMd sec25 | {w} MW cum "
           "   ann |  EW ann | 3y ann | Q4'25 | vs" + sb)
    if win == "5y":
        u = tabs["5y"]["uni"]
        out("%s report part %d of %d: %s, 5-year table (13F >= $250m at 2025-12, median %s share >= 50 pct, all 21 "
            "quarter-ends 2020-12..2025-12); years = calendar-year START MW returns; then years beating %s, SPY; "
            "C = consistent" % (VERSION, part, parts, s.upper(), s, sb))
        out("%s years " % sb + " ".join(_p(bench[sb]["y%d" % y], 6) for y in YEARS) + " | SPY years " +
            " ".join(_p(bench["SPY"]["y%d" % y], 6) for y in YEARS))
        out(hdr.format(w="5y") + " |   2021   2022   2023   2024   2025 | X S C")
        for _, r in u.iterrows():
            out(_row(r, "5y", set()))
        return
    u = tabs["3y"]["uni"]
    both = set(tabs["5y"]["uni"].mgrno)
    out("%s report part %d of %d: %s, 3-year table (13 quarter-ends 2022-12..2025-12), same filters; 5y = also in "
        "the 5-year table" % (VERSION, part, parts, s.upper()))
    out(hdr.format(w="3y") + " | 5y")
    for _, r in u.iterrows():
        out(_row(r, "3y", both))
