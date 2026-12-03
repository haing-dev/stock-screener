"""Trend against trend funds (gm/CHANGES.md "Site v4 and the monthly paper portfolio", item 3). Descriptive, on spent
years; nothing here changes a rule.

python3 tools/gm_site_data/trend_compare.py  -> gm/site_data/trend_compare.json

Inputs: gm/site_data/rules_detail.csv.gz (exported per-market trend positions x volatility and readings r1 r3 r12),
gm/site_data/series.csv (trend alone after costs, cash), gm/site_data/positions.csv (in-book trend total p_trend), AQR's
public TSMOM file (branch macro-data, research/aqr_tsmom_factors.xlsx) and the Winton Trend Fund's published yearly
returns (typed in below with the source).
"""
import io
import json
import os
import subprocess

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SD = os.path.join(ROOT, "gm", "site_data")
OUT = os.path.join(SD, "trend_compare.json")
YEARS = [str(y) for y in range(2019, 2027)]
SCALE_A, SCALE_B = "2011-01", "2026-05"         # the AQR file's last month; every what-if scaled to 10% a year here
# Winton Trend Fund (UCITS), USD I shares, net, calendar years; 2026 = January-November.
# Source: Winton Trend Fund monthly report, November 2026, https://cdn.winton.com/pdfs/WTFU-Retail-Monthly-Report.pdf
WINTON = {"2019": 7.37, "2020": 6.09, "2021": 8.17, "2022": 17.97, "2023": 2.56, "2024": 2.63, "2025": 1.91, "2026": 10.97}
WINTON_SRC = "https://cdn.winton.com/pdfs/WTFU-Retail-Monthly-Report.pdf"


def aqr():
    raw = subprocess.run(["git", "-C", ROOT, "show", "origin/macro-data:research/aqr_tsmom_factors.xlsx"],
                         capture_output=True, check=True).stdout
    t = pd.read_excel(io.BytesIO(raw), sheet_name=0, header=17)
    t = t.rename(columns={t.columns[0]: "date"}).dropna(subset=["date", "TSMOM"])
    t["month"] = pd.to_datetime(t["date"]).dt.strftime("%Y-%m")
    return t.set_index("month")


def yearly(r, years=YEARS, last=None):
    out = {}
    for y in years:
        x = r[(r.index.str[:4] == y)]
        if last and y == last[:4]:
            x = x[x.index <= last]
        out[y] = None if x.dropna().empty else round(float((1 + x.fillna(0)).prod() - 1) * 100, 1)
    return out


def sharpe(r, a, b):
    x = r.loc[a:b].dropna()
    return round(float(x.mean() / x.std() * np.sqrt(12)), 2)


def main():
    d = pd.read_csv(os.path.join(SD, "rules_detail.csv.gz"), dtype=str)
    licensed = d["flags"].fillna("").str.contains("vendor_return")
    for c in ("trend", "r1", "r3", "r12"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d.loc[licensed, ["r1", "r3", "r12"]] = np.nan                    # directions only: not usable as returns
    months = sorted(set(d["month"]))
    P = lambda v: d.pivot(index="month", columns="market", values=v).reindex(months)  # noqa: E731
    R, R3, R12, T = P("r1"), P("r3"), P("r12"), P("trend")
    v36 = R.rolling(36, min_periods=12).std() * np.sqrt(12)
    v6 = R.rolling(6, min_periods=4).std() * np.sqrt(12)
    ours = (np.sign(R) + np.sign(R3) + np.sign(R12)) / 3
    s12 = np.sign(R12)

    def book(sig, vol):                     # equal risk per market; a position set at month-end m earns month m+1
        w = (sig / vol).shift(1)
        return (w * R).sum(axis=1, min_count=1) / w.notna().sum(axis=1).clip(lower=1)

    t = aqr()
    whatif = {
        "Our signal (1, 3 and 12 months), slow sizing": book(ours, v36),
        "Our signal, fast sizing": book(ours, v6),
        "12 months only, slow sizing": book(s12, v36),
        "12 months only, fast sizing": book(s12, v6),
        "AQR public trend index": t["TSMOM"].reindex(months),
    }
    rows = []
    for name, r in whatif.items():
        r = r.loc["1990-01":]
        sc = 0.10 / (r.loc[SCALE_A:SCALE_B].std() * np.sqrt(12))
        rows.append({"name": name, "build": sharpe(r, "1990-01", "2010-12"), "test": sharpe(r, SCALE_A, SCALE_B),
                     "years": yearly(r * sc, last=SCALE_B)})

    s = pd.read_csv(os.path.join(SD, "series.csv"))
    s = s[s["month"].str.match(r"^\d{4}-\d{2}$", na=False)].set_index("month")
    trend_total = (pd.to_numeric(s["trend"], errors="coerce") + pd.to_numeric(s["cash"], errors="coerce"))
    last = s.index[-1]

    # (c) in-book trend split by type of market, approximate (36-month realised volatility)
    C = (T / v36).shift(1) * R
    pos = pd.read_csv(os.path.join(SD, "positions.csv"), comment="#")
    pos = pos.rename(columns={pos.columns[0]: "month"}).set_index("month")
    exact = pd.to_numeric(pos["p_trend"], errors="coerce")
    approx_total = C.sum(axis=1, min_count=1).reindex(exact.index)
    both = pd.concat([approx_total, exact], axis=1).dropna().loc["1990-01":]
    corr = round(float(both.corr().iloc[0, 1]), 2)
    kind = {"eq": "Stocks", "bd": "Bonds", "st": "Bonds", "fx": "Currencies", "cm": "Commodities"}
    split = {}
    for k_name in ("Stocks", "Bonds", "Currencies", "Commodities"):
        cols = [c for c in C.columns if kind[c[:2]] == k_name]
        split[k_name] = yearly(C[cols].sum(axis=1, min_count=1), last=last)
    split_aqr = {k_name: yearly(t["TSMOM^" + code].reindex(months), last=SCALE_B)
                 for k_name, code in (("Stocks", "EQ"), ("Bonds", "FI"), ("Currencies", "FX"), ("Commodities", "CM"))}

    out = {"years": YEARS, "last_month": last, "aqr_last": SCALE_B,
           "like_for_like": {"ours": yearly(trend_total, last=last), "winton": WINTON, "winton_source": WINTON_SRC,
                             "winton_2026_to": "2026-11", "ours_2026_to": last},
           "whatif": rows, "whatif_scaled": [SCALE_A, SCALE_B],
           "split": {"ours_in_book": split, "aqr": split_aqr, "corr_with_exact": corr}}
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", OUT)
    for r in rows:
        print("%-48s build %.2f  test %.2f  %s" % (r["name"], r["build"], r["test"], r["years"]))
    print("like for like", out["like_for_like"]["ours"])
    print("split corr with exact in-book total", corr)


if __name__ == "__main__":
    main()
