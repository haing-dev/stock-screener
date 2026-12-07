"""Inputs of the situations history test (MONITOR_PROTOCOL.md part 2: 2.5 targets, 2.10 foreign scores, 2.13 menu and
first-trading-day returns, 2.15 S17 public inputs; runner 2.22 M1). Builds SERIES ONLY: no state, hit, outcome or
portfolio statistic is computed here.

fetch(raw): downloads the extra free files the board's fetch does not store into <raw>/situations/ (Kenneth French
daily, size and international files, Siccodes49, Yahoo funds, FRED yields). The cloud sandbox cannot reach these hosts:
run it in GitHub Actions (draft workflow situations_inputs.yml.draft next to this file) or on the PC.

Every loader reads through a Src with a cut date (the truncation test of 2.22 M1 rebuilds everything with the raw store
cut at eight dates and compares)."""
import gzip
import io
import json
import math
import os
import re
import time
import zipfile

import numpy as np
import pandas as pd

from .. import board as B
from .. import registry as MR
from ..store import Store
from . import spec as SP

SUB = "situations"
FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH = {"ind49_m": ["49_Industry_Portfolios_CSV.zip"], "ind49_d": ["49_Industry_Portfolios_daily_CSV.zip"],
          "ff_m": ["F-F_Research_Data_Factors_CSV.zip"], "ff_d": ["F-F_Research_Data_Factors_daily_CSV.zip"],
          "p6_m": ["6_Portfolios_2x3_CSV.zip"], "p6_d": ["6_Portfolios_2x3_daily_CSV.zip"],
          "dev_m": ["Developed_ex_US_3_Factors_CSV.zip"], "dev_d": ["Developed_ex_US_3_Factors_Daily_CSV.zip"],
          "em_m": ["Emerging_5_Factors_CSV.zip"],
          "intl": ["F-F_International_Countries_CSV.zip", "F-F_International_Countries.zip"],
          "sic49": ["Siccodes49.zip"]}
YAHOO = ["SPY", "IWM", "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU", "XLRE", "XLC", "KBE", "TLT", "IEF",
         "SHY", "HYG", "VWEHX", "GLD", "DBC", "EFA", "EEM"]
FRED = ["GS20", "GS30", "GS10", "GS2", "GS1", "TB3MS", "DGS1", "DGS2", "DGS10", "DGS20", "DGS30", "DCOILWTICO", "WTISPLC",
        "TWEXMMTH", "DTWEXBGS"]
COUNTRIES = {"GB": ("UK", "United Kingdom", "U.K.", "Britain"), "DE": ("Germany", "German"), "JP": ("Japan",),
             "CA": ("Canada",), "AU": ("Australia",)}
ISO3 = {"GB": "GBR", "DE": "DEU", "JP": "JPN", "CA": "CAN", "AU": "AUS"}
# monitor-1.1.2 (CHECK_RUNNER S3): the "OECD equivalent" of 2.10 = OECD consumer prices, national, not seasonally adjusted,
# growth over 1 year (the quantity of FRED's CPALTT01..659N copies, which end 2025-03); Australia quarterly
OECD_CPI = ("https://sdmx.oecd.org/public/rest/data/OECD.SDD.TPS,DSD_PRICES@DF_PRICES_ALL,/%s.%s.N.CPI.PA._T.N.GY"
            "?startPeriod=%s&dimensionAtObservation=AllDimensions&format=csvfilewithlabels")
# monitor-1.1.2 (CHECK_RUNNER S2): month-end gold before GLD = LBMA gold price PM in US dollars (free daily file, 1968 on)
LBMA_GOLD = "https://prices.lbma.org.uk/json/gold_pm.json"
FOREIGN_IDS = ("y10_speed", "y10_12m", "realyield", "vol")

# menu (2.13): (fund, French 49 proxy columns) for the sector funds
SECTORS = {"XLK": ["Chips", "Hardw", "Softw"], "XLF": ["Banks", "Insur", "Fin", "RlEst"], "XLE": ["Oil", "Coal"],
           "XLV": ["Hlth", "MedEq", "Drugs"], "XLY": ["Rtail", "Autos", "Clths", "Meals"],
           "XLP": ["Food", "Soda", "Beer", "Smoke", "Hshld"], "XLI": ["Aero", "Mach", "ElcEq", "Trans"],
           "XLB": ["Chems", "Steel", "Paper", "Boxes", "Mines"], "XLU": ["Util"], "XLRE": ["RlEst"], "XLC": ["Telcm"]}
# targets that are board returns (2.5): ETF where it trades, French proxy before (the board's own splice)
BOARD_RET = {"tech": ("XLK", ["Chips", "Hardw", "Softw"]), "banks": ("KBE", ["Banks"]),
             "cons_disc": ("XLY", ["Rtail", "Autos", "Clths", "Meals"]), "energy": ("XLE", ["Oil"])}


# ================================================================== fetch (GitHub Actions or PC only)
def fetch(raw, log=print):
    from macro import fetch as FT
    from macro import fetch_research as FR
    out = os.path.join(raw, SUB)
    os.makedirs(os.path.join(out, "french"), exist_ok=True)
    key = os.environ.get("FRED_API_KEY", "").strip()
    man = {"fetched": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "files": {}}

    def attempt(name, fn):
        try:
            man["files"][name] = dict({"ok": True}, **(fn() or {}))
        except Exception as e:  # noqa: BLE001
            man["files"][name] = {"ok": False, "error": "%s: %s" % (type(e).__name__, str(e)[:160])}

    def rows_to(name, rows):
        if len(rows) < 12:
            raise RuntimeError("only %d rows" % len(rows))
        with open(os.path.join(out, name), "w") as f:
            f.write("date,value\n")
            for d, v in rows:
                f.write("%s,%s\n" % (d, v))
        return {"rows": len(rows), "first": rows[0][0], "last": rows[-1][0]}

    for k, names in FRENCH.items():
        def f(names=names):
            last = None
            for nm in names:
                try:
                    b = FT._get(FRENCH_URL + nm).content
                    zipfile.ZipFile(io.BytesIO(b)).namelist()
                    open(os.path.join(out, "french", nm), "wb").write(b)
                    return {"file": nm, "bytes": len(b)}
                except Exception as e:  # noqa: BLE001
                    last = e
            raise RuntimeError("none of %s: %s" % (names, last))
        attempt("french:" + k, f)
        time.sleep(1.0)
    for sym in YAHOO:
        nm = re.sub(r"[^A-Za-z0-9]", "_", sym)
        attempt("Y_" + nm, lambda sym=sym, nm=nm: rows_to("Y_%s.csv" % nm, FT.yahoo(sym)))
        attempt("D_" + nm, lambda sym=sym, nm=nm: rows_to("D_%s.csv" % nm, FR.yahoo_daily(sym)))
        time.sleep(0.6)
    sids = FRED + ["IRLTLT01%sM156N" % c for c in COUNTRIES] + ["CPALTT01%sM661N" % c for c in COUNTRIES] + \
        ["CPALTT01AUQ661N"] + ["CPALTT01%sM659N" % c for c in COUNTRIES if c != "AU"] + ["CPALTT01AUQ659N"]
    for sid in sids:
        attempt(sid, lambda sid=sid: rows_to(sid + ".csv", FT.fred(sid, {}, key)[0]))
        time.sleep(0.5)
    for freq, ccs, start in (("M", [c for c in COUNTRIES if c != "AU"], "1950-01"), ("Q", ["AU"], "1950-Q1")):
        def f(freq=freq, ccs=ccs, start=start):
            txt = FT._get(OECD_CPI % ("+".join(ISO3[c] for c in ccs), freq, start)).text
            got = oecd_rows(txt)
            info = {}
            for c in ccs:
                rows = got.get(ISO3[c], [])
                if len(rows) >= 12:
                    info[c] = rows_to(oecd_name(c), rows)
            if not info:
                raise RuntimeError("no OECD rows for %s" % ccs)
            return {"countries": info}
        attempt("OECD_CPI_GY_%s" % freq, f)
    attempt("LBMA_GOLD_PM", lambda: rows_to("LBMA_GOLD_PM.csv", lbma_rows(FT._get(LBMA_GOLD).json())))
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(man, f, indent=1)
    bad = [k for k, v in man["files"].items() if not v["ok"]]
    log("situations fetch: %d ok, %d failed %s" % (len(man["files"]) - len(bad), len(bad), bad))
    return man


def oecd_name(cc):
    return "OECD_CPI_GY_%s.csv" % (cc + "_Q" if cc == "AU" else cc)


def oecd_rows(text):
    """OECD SDMX csv (labels) -> {ISO3: [(date, value)]}, dates = the period's first day (quarters: first month)."""
    import csv as _csv
    out = {}
    rd = _csv.DictReader(io.StringIO(text))
    for r in rd:
        cc, tp, v = r.get("REF_AREA"), (r.get("TIME_PERIOD") or "").strip(), (r.get("OBS_VALUE") or "").strip()
        if not cc or not tp or v in ("", "NaN"):
            continue
        m = re.match(r"^(\d{4})-Q([1-4])$", tp)
        if m:
            d = "%s-%02d-01" % (m.group(1), 3 * int(m.group(2)) - 2)
        elif re.match(r"^\d{4}-\d{2}$", tp):
            d = tp + "-01"
        else:
            continue
        try:
            out.setdefault(cc, []).append((d, float(v)))
        except ValueError:
            continue
    return {k: sorted(v) for k, v in out.items()}


def lbma_rows(js):
    """LBMA json [{"d": "YYYY-MM-DD", "v": [USD, GBP, EUR]}, ...] -> [(date, USD)] (USD > 0 only)."""
    rows = []
    for x in js:
        try:
            d, v = x["d"], x["v"][0]
        except (KeyError, IndexError, TypeError):
            continue
        if v is not None and re.match(r"^\d{4}-\d{2}-\d{2}$", str(d)) and float(v) > 0:
            rows.append((d, float(v)))
    rows.sort()
    if len(rows) < 1000:
        raise RuntimeError("LBMA gold: only %d rows" % len(rows))
    return rows


# ================================================================== French CSV parser (monthly, daily, annual)
def french_tables(text):
    """French CSV text -> list of (title, DataFrame). Index: Period(M) for 6-digit keys, Timestamp for 8-digit keys,
    int for 4-digit (annual) keys. Values as printed (percent for returns); -99.99 / -999 -> NaN."""
    out, title, header, rows = [], "", None, []

    def flush():
        if header and rows:
            kind = len(rows[0][0])
            if kind == 6:
                idx = pd.PeriodIndex([pd.Period("%s-%s" % (k[:4], k[4:]), "M") for k, _ in rows])
            elif kind == 8:
                idx = pd.DatetimeIndex([pd.Timestamp("%s-%s-%s" % (k[:4], k[4:6], k[6:])) for k, _ in rows])
            else:
                idx = pd.Index([int(k) for k, _ in rows])
            df = pd.DataFrame([v for _, v in rows], index=idx, columns=header)
            out.append((title, df.replace([-99.99, -999.0, -999.99], np.nan)))

    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        parts = [p.strip() for p in s.split(",")]
        if re.match(r"^\d{4}(\d{2}){0,2}$", parts[0]) and header:
            if rows and len(parts[0]) != len(rows[0][0]):
                flush()
                rows = []
            vals = []
            for x in parts[1:len(header) + 1]:
                try:
                    vals.append(float(x))
                except ValueError:
                    vals.append(np.nan)
            vals += [np.nan] * (len(header) - len(vals))
            rows.append((parts[0], vals))
            continue
        if parts[0] == "" and len(parts) > 1:
            flush()
            header, rows = [p for p in parts[1:]], []
            continue
        flush()
        title, header, rows = s.strip(", "), None, []
    flush()
    return out


DAT_NAMES = {"Austrlia": "Australia", "Nethrlnd": "Netherlands", "NewZland": "New Zealand", "Singapor": "Singapore",
             "Swtzrlnd": "Switzerland", "HongKong": "Hong Kong"}


def dat_market(text):
    """One country's .Dat file of F-F_International_Countries.zip -> its 'Mkt' column (percent) of the FIRST monthly
    table whose title says Dollar returns (value-weight US-dollar returns, 'All 4 Data Items Not Reqd'), PeriodIndex.
    -99.99 / -999 -> NaN. None if no such table."""
    title, header, rows = "", None, []
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        t = s.split()
        if re.match(r"^\d{6}$", t[0]) and header:
            rows.append((t[0], t[1:len(header) + 1]))
            continue
        if rows:
            break                                         # the first monthly table under a Dollar title has ended
        if t[0] == "Mkt" and "dollar" in title.lower():
            header = t
            continue
        if not s.startswith("--"):
            title, header = s, None
    if not rows:
        return None
    i = header.index("Mkt")
    idx = pd.PeriodIndex([pd.Period("%s-%s" % (k[:4], k[4:]), "M") for k, _ in rows])
    v = pd.Series([float(x[i]) if len(x) > i else np.nan for _, x in rows], index=idx)
    return v.replace([-99.99, -999.0, -999.99], np.nan)


def first_table(tables, freq, words=()):
    for t, df in tables:
        if words and not all(w in t.lower() for w in words):
            continue
        if freq == "M" and isinstance(df.index, pd.PeriodIndex):
            return df
        if freq == "D" and isinstance(df.index, pd.DatetimeIndex):
            return df
    return None


# ================================================================== source with a cut date
class Src:
    """Raw store reader: <raw>/situations first, then the board's folders (monitor, research, raw), cut at `cut`."""

    def __init__(self, raw, cut=None, asof=None):
        self.raw = raw
        self.st = Store(raw, MR.GRID_START, cut=cut, asof=asof)
        self.st.dirs = [os.path.join(raw, SUB)] + self.st.dirs
        self.cx = B.Ctx(self.st)
        self.g = self.st.grid
        self.cut = self.st.cut
        self._c = {}

    def c(self, key, fn):
        if key not in self._c:
            self._c[key] = fn()
        return self._c[key]

    # ---------------------------------------------------------- files
    def french_file(self, key):
        def f():
            for nm in FRENCH[key]:
                p = os.path.join(self.raw, SUB, "french", nm)
                if os.path.exists(p):
                    with zipfile.ZipFile(p) as z:
                        names = [n for n in z.namelist() if n.lower().endswith((".csv", ".txt"))]
                        if names:
                            return z.read(names[0]).decode("latin-1")
                        dat = [n for n in z.namelist() if n.lower().endswith(".dat")]
                        if dat:                   # one fixed-width file per country (F-F_International_Countries.zip)
                            return {os.path.splitext(os.path.basename(n))[0]: z.read(n).decode("latin-1") for n in dat}
                        raise ValueError("%s: no .csv, .txt or .dat member" % nm)
            return None
        return self.c(("ff", key), f)

    def ftab(self, key, freq, words=()):
        """First monthly / daily table of a French file, percent -> decimal, cut applied."""
        def f():
            txt = self.french_file(key)
            if txt is None:
                return None
            df = first_table(french_tables(txt), freq, words)
            if df is None:
                return None
            df = df / 100.0
            if self.cut is not None:
                df = df[df.index <= (pd.Period(self.cut, "M") if freq == "M" else self.cut)]
            return df
        return self.c(("ft", key, freq, words), f)

    def series(self, name):
        return self.st.series(name)

    def month_end(self, name):
        """date,value file -> the last value of each month on the grid (no carry)."""
        return self.c(("me", name), lambda: self.st.asof_daily(self.st.series(name), 0, carry=0).v)

    def monthly(self, name, lag=0, quarterly=False, carry=None):
        return self.c(("mo", name, lag, quarterly, carry), lambda: self.st.monthly(name, lag=lag, quarterly=quarterly,
                                                                                   carry=carry).v)

    def etf_m(self, sym):
        """Yahoo monthly adjusted close (Y_ file) -> monthly total return; the first return is the first full month."""
        return self.c(("em", sym), lambda: self.month_end("Y_" + re.sub(r"[^A-Za-z0-9]", "_", sym))
                      .pct_change(fill_method=None))

    def etf_d(self, sym):
        s = self.series("D_" + re.sub(r"[^A-Za-z0-9]", "_", sym))
        return s.dropna() if s is not None else None

    def fr_json(self, tag):
        return self.st.french(tag)


# ================================================================== helpers
def on_grid(s, g):
    return s.reindex(g) if s is not None else pd.Series(np.nan, index=g)


def before(primary, fallback):
    """ETF where it trades, the stand-in BEFORE its first month (gaps after the start stay missing: 2.5)."""
    fv = primary.first_valid_index()
    if fv is None:
        return fallback.copy(), None
    out = primary.copy()
    m = out.index < fv
    out[m] = fallback[m]
    return out, fv


def seg(rows, name, label, s):
    s = s.dropna()
    if len(s):
        rows.append({"series": name, "segment": label, "first": str(s.index[0]), "last": str(s.index[-1]),
                     "months": int(len(s))})


def par_price(y, c, n):
    """Price of a semiannual-coupon bond (coupon c, yield y, decimals) with n years left."""
    if n <= 0:
        return 1.0 + c / 2
    k = 2.0 * n
    if abs(y) < 1e-12:
        return c / 2 * k + 1.0
    v = (1 + y / 2) ** (-k)
    return c / 2 * (1 - v) / (y / 2) + v


def par_monthly(y, n):
    """Monthly total return of an n-year par bond from a monthly yield series in percent: bought at par at the yield of
    month-end t-1, repriced at the yield of month t with n - 1/12 years left, plus one month's coupon (2.5)."""
    yv = y / 100.0
    out = pd.Series(np.nan, index=y.index)
    for j in range(1, len(yv)):
        a, b = yv.iloc[j - 1], yv.iloc[j]
        if a == a and b == b:
            out.iloc[j] = par_price(b, a, n - 1 / 12) - 1 + a / 12
    return out


def par_daily_first(y, n, first_days):
    """First-trading-day return of an n-year par bond from daily yields (percent): bought at par at the last yield of
    month t, repriced at the yield of the first trading day of t+1, plus the coupon accrued over the calendar days.
    Only when the yield's first date in t+1 IS the first trading day. -> Series by month t+1."""
    out = {}
    if y is None or not len(y):
        return pd.Series(out, dtype=float)
    y = y.dropna() / 100.0
    per = y.index.to_period("M")
    last = y.groupby(per).tail(1)
    firsts = y.groupby(per).head(1)
    lastd = {p: (d, v) for d, v, p in zip(last.index, last.values, last.index.to_period("M"))}
    for d1, v1 in zip(firsts.index, firsts.values):
        m1 = d1.to_period("M")
        if first_days.get(m1) != d1 or (m1 - 1) not in lastd:
            continue
        d0, v0 = lastd[m1 - 1]
        days = (d1 - d0).days
        out[m1] = par_price(v1, v0, n - days / 365.0) - 1 + v0 * days / 365.0
    return pd.Series(out, dtype=float)


def first_day_from_levels(px, first_days):
    """Daily price levels -> return from the last close of month t to the first trading day of t+1, by month t+1."""
    out = {}
    if px is None or not len(px):
        return pd.Series(out, dtype=float)
    per = px.index.to_period("M")
    last = px.groupby(per).tail(1)
    lastv = dict(zip(last.index.to_period("M"), last.values))
    firsts = px.groupby(per).head(1)
    for d1, v1 in zip(firsts.index, firsts.values):
        m1 = d1.to_period("M")
        if first_days.get(m1) != d1 or (m1 - 1) not in lastv:
            continue
        out[m1] = v1 / lastv[m1 - 1] - 1
    return pd.Series(out, dtype=float)


def first_day_from_returns(df, first_days):
    """Daily return table (decimal) -> by month t+1, the return from the close of month t through the close of the first
    NYSE trading day of t+1: the file's rows dated in t+1 up to that day, compounded (monitor-1.1.2, CHECK_RUNNER S4: a
    non-US file has rows on US holidays). For a file on NYSE days that is the first day's row itself. A month whose rows
    start after the NYSE first day has no value. A NaN in any compounded row gives NaN."""
    if df is None or not len(df):
        return None
    per = df.index.to_period("M")
    rows, idx = [], []
    for m1, grp in df.groupby(per):
        d1 = first_days.get(m1)
        if d1 is None:
            continue
        sub = grp[grp.index <= d1]
        if not len(sub):
            continue
        rows.append(np.prod(1.0 + sub.values, axis=0) - 1.0)
        idx.append(m1)
    if not rows:
        return pd.DataFrame(columns=df.columns, index=pd.PeriodIndex([], freq="M"), dtype=float)
    return pd.DataFrame(np.vstack(rows), index=pd.PeriodIndex(idx, freq="M"), columns=df.columns)


# ================================================================== the build
class Inputs:
    """All series of the history test, built from one Src. Attributes are DataFrames on the monthly grid."""

    def __init__(self, src, last=None):
        self.s = src
        g = src.g
        self.last = pd.Period(last, "M") if last is not None else None
        self.g = g if self.last is None else g[g <= self.last]
        self.splices = []
        self.rf = self._rf()
        self.first_days = self._first_days()
        self.targets = self._targets()
        self.menu, self.fund_start = self._menu()
        self.first_day = self._menu_first()

    # ---------------------------------------------------------- T-bills and trading days
    def _rf(self):
        g = self.g
        ff = self.s.fr_json("FR_FF")
        fr = on_grid(ff["RF"], g) if ff is not None and "RF" in ff else pd.Series(np.nan, index=g)
        tb = on_grid(self.s.monthly("TB3MS", lag=0, carry=0), g) / 100.0 / 12.0
        out = fr.copy()
        after = fr.last_valid_index()
        m = (out.index > after) if after is not None else np.ones(len(out), bool)
        out[m] = tb[m]
        seg(self.splices, "tbills", "French RF", fr)
        seg(self.splices, "tbills", "TB3MS / 12 after French", tb[m])
        return out

    def _first_days(self):
        """First NYSE trading day of each month: dates of the French daily market file, then ^GSPC daily after it."""
        d = self.s.ftab("ff_d", "D")
        days = list(d.index) if d is not None else []
        gs = self.s.series("D__GSPC")
        if gs is not None:
            end = days[-1] if days else pd.Timestamp("1900-01-01")
            days += [x for x in gs.index if x > end]
        out = {}
        for x in days:
            p = x.to_period("M")
            if p not in out:
                out[p] = x
        return out

    # ---------------------------------------------------------- targets (2.5)
    def _targets(self):
        g, s, cx = self.g, self.s, self.s.cx
        T = {}
        # S&P 500: the board's market splice (SPY, French market before)
        T["spx"] = on_grid(cx.mkt(), g)
        seg(self.splices, "spx", "SPY", s.etf_m("SPY").reindex(g).where(T["spx"].notna()))
        ff = s.fr_json("FR_FF")
        fm = on_grid((ff["Mkt-RF"] + ff["RF"]) if ff is not None else None, g)
        seg(self.splices, "spx", "French market (where SPY has no return)", fm.where(s.etf_m("SPY").reindex(g).isna()))
        for k, (etf, proxy) in BOARD_RET.items():
            T[k] = on_grid(cx.ret(etf, proxy), g)
            e = s.etf_m(etf).reindex(g)
            seg(self.splices, k, etf, e)
            seg(self.splices, k, "French %s (where %s has no return)" % ("+".join(proxy), etf), T[k].where(e.isna()))
        T["small"] = self._spl("small", "IWM", self._small_m(), "French 6 portfolios: average of the three Small")
        T["tsy_long"] = self._spl("tsy_long", "TLT", self._par20(),
                                  "20-year par bond (GS20 return; GS30 return where GS20 has none)")
        T["hy"] = self._spl("hy", "HYG", self._vwehx(), "VWEHX")
        T["gold"] = self._spl("gold", "GLD", self._gold(), "gold price, price only")
        wti = on_grid(s.month_end("DCOILWTICO"), g).pct_change(fill_method=None)
        spl = on_grid(s.monthly("WTISPLC", carry=0), g).pct_change(fill_method=None)
        T["oil"], fv = before(wti, spl)
        seg(self.splices, "oil", "DCOILWTICO month-end", wti)
        seg(self.splices, "oil", "WTISPLC monthly average (before)", spl[spl.index < fv] if fv is not None else spl)
        T["dollar"] = self._dollar()
        T["non_us"] = self._spl("non_us", "EFA", self._dev_m(), "French developed ex US, then equal-weighted countries")
        T["em"] = self._spl("em", "EEM", self._em_m(), "French emerging markets")
        aq = on_grid(s.monthly("AQR_COMMOD", carry=0), g)
        T["commod"] = self._spl("commod", "DBC", aq + self.rf, "AQR commodity index excess return + RF")
        return pd.DataFrame(T, index=g)

    def _spl(self, name, etf, standin, label):
        e = self.s.etf_m(etf).reindex(self.g)
        out, fv = before(e, standin.reindex(self.g))
        seg(self.splices, name, etf, e)
        seg(self.splices, name, label + " (before %s)" % (fv or "never"), standin.reindex(self.g)[out.index < fv]
            if fv is not None else standin.reindex(self.g))
        return out

    def _small_m(self):
        p6 = self.s.ftab("p6_m", "M")
        if p6 is None:
            return pd.Series(np.nan, index=self.g)
        return on_grid(p6.iloc[:, :3].mean(axis=1, skipna=False), self.g)

    def _par20(self):
        """monitor-1.1.2 (CHECK_RUNNER M2): each monthly return is priced from ONE yield series in both months: the GS20
        return where GS20 has both months, else the GS30 return (GS30 priced as a 20-year par bond)."""
        y20 = on_grid(self.s.monthly("GS20", carry=0), self.g)
        y30 = on_grid(self.s.monthly("GS30", carry=0), self.g)
        r20, r30 = par_monthly(y20, 20), par_monthly(y30, 20)
        seg(self.splices, "tsy_long (stand-in)", "GS20 return", r20)
        seg(self.splices, "tsy_long (stand-in)", "GS30 return (where GS20 has none)", r30.where(r20.isna()))
        return r20.where(r20.notna(), r30)

    def _vwehx(self):
        """VWEHX (Yahoo adjusted close): the monthly file's returns; before its first return, month-end to month-end of
        Yahoo's daily adjusted close (monitor-1.1.2, CHECK_RUNNER S5; 1980-1984 the daily file changes once a month,
        between the 25th and the month's last day)."""
        g, s = self.g, self.s
        ym = s.etf_m("VWEHX").reindex(g)
        d = s.etf_d("VWEHX")
        dm = (d.groupby(d.index.to_period("M")).last().pct_change(fill_method=None).reindex(g)
              if d is not None and len(d) else pd.Series(np.nan, index=g))
        out, fv = before(ym, dm)
        seg(self.splices, "hy (stand-in)", "VWEHX monthly file", ym)
        seg(self.splices, "hy (stand-in)", "VWEHX daily file, month-end to month-end (before)",
            dm[dm.index < fv] if fv is not None else dm)
        return out

    def _gold(self):
        """monitor-1.1.2 (CHECK_RUNNER S2): month-end gold = the LBMA gold price PM (US dollars, last fixing of the month)
        where the LBMA file has it; before its first return (or if the file is absent) the Macro Compass GOLD file, which
        holds MONTHLY AVERAGES (labelled so)."""
        g, s = self.g, self.s
        lb = s.series("LBMA_GOLD_PM")
        lbm = (on_grid(s.month_end("LBMA_GOLD_PM"), g).pct_change(fill_method=None) if lb is not None
               else pd.Series(np.nan, index=g))
        avg = on_grid(s.monthly("GOLD", carry=0), g).pct_change(fill_method=None)
        out, fv = before(lbm, avg)
        seg(self.splices, "gold (stand-in)", "LBMA gold price PM, month-end", lbm)
        seg(self.splices, "gold (stand-in)", "Macro Compass GOLD file, MONTHLY AVERAGE (before)",
            avg[avg.index < fv] if fv is not None else avg)
        return out

    def intl_countries(self):
        """French international country returns (US dollars) -> DataFrame by month, one column per country found."""
        def f():
            txt = self.s.french_file("intl")
            if txt is None:
                return None
            if isinstance(txt, dict):                     # layout C: one .Dat file per country
                cols = {}
                for stem, body in sorted(txt.items()):
                    m = dat_market(body)
                    if m is not None:
                        cols[DAT_NAMES.get(stem, stem)] = m / 100.0
                if not cols:
                    return None
                out = pd.DataFrame(cols)
                if self.s.cut is not None:
                    out = out[out.index <= pd.Period(self.s.cut, "M")]
                return out
            tabs = french_tables(txt)
            cols = {}
            for t, df in tabs:
                if not isinstance(df.index, pd.PeriodIndex):
                    continue
                for c in df.columns:                      # layout A: one column per country
                    nm = c.strip()
                    if nm and nm.lower() not in ("mkt", "market", "rf", "hml", "smb") and nm not in cols:
                        if not re.search(r"(?i)\b(be|me|e/p|ce/p|d/p|hi|lo|value|growth|zero|mkt)\b", nm):
                            cols[nm] = df[c] / 100.0
                for alias in [a for v in COUNTRIES.values() for a in v]:    # layout B: one section per country
                    if alias.lower() in t.lower() and alias not in cols:
                        mk = [c for c in df.columns if c.strip().lower() in ("mkt", "market", "mkt-rf")]
                        cols[alias] = (df[mk[0]] if mk else df.iloc[:, 0]) / 100.0
            if not cols:
                return None
            out = pd.DataFrame(cols)
            if self.s.cut is not None:
                out = out[out.index <= pd.Period(self.s.cut, "M")]
            return out
        return self.s.c("intl", f)

    def country(self, cc):
        df = self.intl_countries()
        if df is None:
            return pd.Series(np.nan, index=self.g)
        for a in COUNTRIES[cc]:
            for c in df.columns:
                if c.strip().lower() == a.lower():
                    return on_grid(df[c], self.g)
        return pd.Series(np.nan, index=self.g)

    def _dev_m(self):
        g = self.g
        d = self.s.ftab("dev_m", "M")
        dev = on_grid((d["Mkt-RF"] + d["RF"]) if d is not None else None, g)
        ic = self.intl_countries()
        ew = on_grid(ic.mean(axis=1) if ic is not None else None, g)
        out, fv = before(dev, ew)
        seg(self.splices, "non_us (stand-in)", "French developed ex US market", dev)
        seg(self.splices, "non_us (stand-in)", "equal-weighted French countries (before)",
            ew[ew.index < fv] if fv is not None else ew)
        return out

    def _em_m(self):
        d = self.s.ftab("em_m", "M")
        return on_grid((d["Mkt-RF"] + d["RF"]) if d is not None else None, self.g)

    def _dollar(self):
        """The board's dollar level (DXY; Fed trade-weighted before), price only: DXY change where it has one."""
        cx, g = self.s.cx, self.g
        dxy = on_grid(cx.ypx("DX-Y.NYB").v, g)
        tw = cx.fred("TWEXMMTH")
        tb = cx.daily("DTWEXBGS")
        twex = on_grid(tw.v.combine_first(tb.v), g)
        a, b = dxy.pct_change(fill_method=None), twex.pct_change(fill_method=None)
        seg(self.splices, "dollar", "DXY", a)
        seg(self.splices, "dollar", "Fed trade-weighted (where DXY has no change)", b.where(a.isna()))
        return a.where(a.notna(), b)

    # ---------------------------------------------------------- menu (2.13)
    def _menu(self):
        g, s, T = self.g, self.s, self.targets
        M, start = {}, {}
        M["us_stocks"] = T["spx"]
        start["us_stocks"] = s.etf_m("SPY").first_valid_index()
        M["small"] = T["small"]
        start["small"] = s.etf_m("IWM").first_valid_index()
        for etf, prox in SECTORS.items():          # fund where it trades, French industry average before (2.13)
            M[etf] = self._spl(etf, etf, on_grid(s.cx.proxy(prox), g), "French %s" % "+".join(prox))
            start[etf] = s.etf_m(etf).first_valid_index()
        M["non_us"], start["non_us"] = T["non_us"], s.etf_m("EFA").first_valid_index()
        M["em"], start["em"] = T["em"], s.etf_m("EEM").first_valid_index()
        y2 = on_grid(s.monthly("GS2", carry=0), g)
        y1 = on_grid(s.monthly("GS1", carry=0), g)
        par2 = par_monthly(y2, 2)
        par2 = par2.where(par2.notna() | (par2.index >= pd.Period("1976-07", "M")), par_monthly(y1, 2))   # CHECK_RUNNER S6
        M["tsy_1_3"] = self._spl("tsy_1_3", "SHY", par2, "2-year par bond (GS2 return from 1976-07; GS1-priced before)")
        start["tsy_1_3"] = s.etf_m("SHY").first_valid_index()
        M["tsy_7_10"] = self._spl("tsy_7_10", "IEF", par_monthly(on_grid(s.monthly("GS10", carry=0), g), 10),
                                  "10-year par bond (GS10)")
        start["tsy_7_10"] = s.etf_m("IEF").first_valid_index()
        M["tsy_20"], start["tsy_20"] = T["tsy_long"], s.etf_m("TLT").first_valid_index()
        M["tbills"], start["tbills"] = self.rf, None
        M["gold"], start["gold"] = T["gold"], s.etf_m("GLD").first_valid_index()
        M["commod"], start["commod"] = T["commod"], s.etf_m("DBC").first_valid_index()
        return pd.DataFrame(M, index=g), {k: (str(v) if v is not None else None) for k, v in start.items()}

    def _menu_first(self):
        """First-trading-day returns of every menu asset (2.13; 2.22 M2): ETF daily where the monthly series uses the
        fund, the stand-in's daily before; NaN where none (month-end execution, tallied by the portfolio)."""
        g, s, fdays = self.g, self.s, self.first_days
        ffd = s.ftab("ff_d", "D")
        fd_ff = first_day_from_returns(ffd, fdays)
        mkt_fd = (fd_ff["Mkt-RF"] + fd_ff["RF"]) if fd_ff is not None else pd.Series(dtype=float)
        rf_fd = fd_ff["RF"] if fd_ff is not None else pd.Series(dtype=float)
        ind = first_day_from_returns(s.ftab("ind49_d", "D"), fdays)
        p6 = first_day_from_returns(s.ftab("p6_d", "D"), fdays)
        dev = first_day_from_returns(s.ftab("dev_d", "D"), fdays)
        self.ind_first = ind.reindex(g) if ind is not None else None
        self.mkt_first, self.rf_first = mkt_fd.reindex(g), rf_fd.reindex(g)

        def etf(sym, standin):
            e = first_day_from_levels(s.etf_d(sym), fdays).reindex(g)
            st = self.fund_start.get({"SPY": "us_stocks", "IWM": "small", "EFA": "non_us", "EEM": "em", "SHY": "tsy_1_3",
                                      "IEF": "tsy_7_10", "TLT": "tsy_20", "GLD": "gold", "DBC": "commod"}.get(sym, sym))
            if st is None:
                return standin.reindex(g)
            m = g >= pd.Period(st, "M")
            out = standin.reindex(g).copy()
            out[m] = e[m]
            return out

        avg = lambda cols: (ind[[c for c in cols if c in ind.columns]].mean(axis=1)      # like board.proxy (CHECK_RUNNER N1)
                            if ind is not None else pd.Series(dtype=float))
        F = {"us_stocks": etf("SPY", mkt_fd),
             "small": etf("IWM", p6.iloc[:, :3].mean(axis=1, skipna=False) if p6 is not None else pd.Series(dtype=float))}
        for e_, prox in SECTORS.items():
            F[e_] = etf(e_, avg(prox))
        F["non_us"] = etf("EFA", (dev["Mkt-RF"] + dev["RF"]) if dev is not None else pd.Series(dtype=float))
        F["em"] = etf("EEM", pd.Series(dtype=float))
        y = lambda n: s.series(n)
        d2 = par_daily_first(y("DGS2"), 2, fdays)
        d1 = par_daily_first(y("DGS1"), 2, fdays)
        F["tsy_1_3"] = etf("SHY", d2.reindex(g).where(d2.reindex(g).notna(), d1.reindex(g)))
        F["tsy_7_10"] = etf("IEF", par_daily_first(y("DGS10"), 10, fdays))
        F["tsy_20"] = etf("TLT", par_daily_first(y("DGS30"), 20, fdays))
        F["tbills"] = self.rf / 21.0
        F["gold"] = etf("GLD", pd.Series(dtype=float))
        F["commod"] = etf("DBC", pd.Series(dtype=float))
        return pd.DataFrame({k: v.reindex(g) for k, v in F.items()}, index=g)

    # ---------------------------------------------------------- foreign scores (2.10)
    def foreign(self):
        """-> (scores DataFrame with columns '<CC>:<id>', country returns DataFrame by CC)."""
        s, g = self.s, self.g
        win = {i["id"]: i["window"] for i in MR.INDICATORS}
        S, Rr = {}, {}
        self.cpi_source = {}
        for cc in COUNTRIES:
            y = on_grid(s.monthly("IRLTLT01%sM156N" % cc, lag=1), g)
            cpi, self.cpi_source[cc] = self.foreign_cpi(cc)
            r = self.country(cc)
            Rr[cc] = r
            vals = {"y10_speed": y - y.shift(3), "y10_12m": y - y.shift(12), "realyield": y - cpi,
                    "vol": r.rolling(6).std() * math.sqrt(12) * 100}
            for k, v in vals.items():
                S["%s:%s" % (cc, k)] = B.rank_series(v, 1, win[k])
        return pd.DataFrame(S, index=g), pd.DataFrame(Rr, index=g)

    def foreign_cpi(self, cc):
        """12-month consumer-price change, percent, on the grid (1-month delay; Australia quarterly with part 1's 3-month
        rule), 2.10 / 2.22: the index series (CPALTT01..661N) where FRED serves it; else the growth-rate series FRED
        CPALTT01..659N, and where it has no value the OECD equivalent (same quantity; monitor-1.1.2, CHECK_RUNNER S3)."""
        s, g = self.s, self.g
        q = cc == "AU"
        idx = s.monthly("CPALTT01%s%s661N" % (cc, "Q" if q else "M"), lag=1, quarterly=q)
        if idx.notna().sum():
            return on_grid((idx / idx.shift(12) - 1) * 100, g), "FRED CPALTT01%s%s661N (index)" % (cc, "Q" if q else "M")
        fred = on_grid(s.monthly("CPALTT01%s%s659N" % (cc, "Q" if q else "M"), lag=1, quarterly=q), g)
        oecd = on_grid(s.monthly(oecd_name(cc)[:-4], lag=1, quarterly=q), g)
        src = []
        if fred.notna().any():
            src.append("FRED CPALTT01%s%s659N %s..%s" % (cc, "Q" if q else "M", fred.first_valid_index(),
                                                          fred.last_valid_index()))
        fill = oecd.where(fred.isna())
        if fill.notna().any():
            src.append("OECD growth over 1 year%s where FRED has none %s..%s" % (" (quarterly)" if q else "",
                                                                               fill.first_valid_index(),
                                                                               fill.last_valid_index()))
        return fred.where(fred.notna(), oecd), "; ".join(src) or "none"

    # ---------------------------------------------------------- S17 public inputs (2.15, 2.22 M2)
    def s17_monthly(self, scores):
        ff = self.s.fr_json("FR_FF")
        g = self.g
        from .engine import leg_score
        credit = leg_score(scores.reindex(g), SP.load()["S01"]["legs"][0])
        return pd.DataFrame({"month": [str(p) for p in g],
                             "mkt": on_grid((ff["Mkt-RF"] + ff["RF"]) if ff is not None else None, g).values,
                             "rf": self.rf.values, "us_stocks": self.menu["us_stocks"].values,
                             "tsy_7_10": self.menu["tsy_7_10"].values, "credit_leg": credit.values})

    def s17_first_day(self):
        g = self.g
        df = pd.DataFrame({"month": [str(p) for p in g], "mkt": self.mkt_first.values, "rf": self.rf_first.values,
                           "us_stocks": self.first_day["us_stocks"].values,
                           "tsy_7_10": self.first_day["tsy_7_10"].values})
        if self.ind_first is not None:
            for c in self.ind_first.columns:
                df[c.strip()] = self.ind_first[c].values
        return df


# ================================================================== Macro Compass frozen line (2.13)
def compass_line(raw, cut=None):
    """Macro Compass 5.0.2 main-action strategy, monthly returns from its frozen output (never recomputed):
    <raw>/out/compass.json.gz, derisk.backtest.curves.strategy (levels on its months)."""
    p = os.path.join(raw, "out", "compass.json.gz")
    if not os.path.exists(p):
        return None, None
    d = json.load(gzip.open(p, "rt"))
    lv = pd.Series(d["derisk"]["backtest"]["curves"]["strategy"], index=pd.PeriodIndex(d["months"], freq="M"),
                   dtype=float)
    r = lv.pct_change(fill_method=None)
    if cut is not None:
        r = r[r.index <= pd.Period(cut, "M")]
    return r, d.get("version")


# ================================================================== facts printed by the runner (no outcome)
def splice_table(inp):
    L = ["| series | segment | first month | last month | months |", "|---|---|---|---|---|"]
    for r in inp.splices:
        L.append("| %s | %s | %s | %s | %d |" % (r["series"], r["segment"], r["first"], r["last"], r["months"]))
    return "\n".join(L)


def line_starts(targets):
    """First month with a line (>= 120 complete windows) per target, horizon, direction: counts completed windows from
    the PRESENCE of returns only (target-only fact, 2.22 M1 b / S2)."""
    from .engine import target_avail
    L = ["| target | first return | 3 m | 6 m | 12 m |", "|---|---|---|---|---|"]
    for k in targets.columns:
        r = targets[k]
        fv = r.first_valid_index()
        cells = []
        for h in SP.HORIZONS:
            _, first = target_avail(r, h)
            cells.append(str(first) if first is not None else "never")
        L.append("| %s | %s | %s |" % (k, fv, " | ".join(cells)))
    return "\n".join(L)


def foreign_coverage(fs, fr, cpi_source=None):
    """Per country and indicator: first and last scored month and the count (2.10; CHECK_RUNNER S3). No outcome."""
    L = ["| country | CPI source | return months | %s |" % " | ".join(FOREIGN_IDS), "|---|---|---|%s" % ("---|" * len(FOREIGN_IDS))]
    for cc in COUNTRIES:
        cells = []
        for k in FOREIGN_IDS:
            c = fs.get("%s:%s" % (cc, k))
            if c is None or not c.notna().any():
                cells.append("none")
            else:
                cells.append("%s..%s (%d)" % (c.first_valid_index(), c.last_valid_index(), int(c.notna().sum())))
        r = fr[cc] if cc in fr else pd.Series(dtype=float)
        L.append("| %s | %s | %s | %s |" % (cc, (cpi_source or {}).get(cc, "?"),
                                            "%s..%s (%d)" % (r.first_valid_index(), r.last_valid_index(), int(r.notna().sum()))
                                            if r.notna().any() else "none", " | ".join(cells)))
    return "\n".join(L)


def first_day_tally(fd, menu):
    L = ["| asset | months with a monthly return | of which without a first-day return |", "|---|---|---|"]
    for k in fd.columns:
        have = menu[k].notna() if k in menu else fd[k].notna()
        L.append("| %s | %d | %d |" % (k, int(have.sum()), int((have & fd[k].isna()).sum())))
    return "\n".join(L)
