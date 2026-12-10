"""Smoke test of the D2 third attempt and its fallback (gm/CHANGES.md "data: UK 3-month rate, third attempt for D2, and the
registered fallback", registered 2026-12-10 in d35c35a). Invented files and SYNTHETIC returns only; no download.

Checks:
  xlsx     the stdlib .xlsx reader (shared strings, numbers, sheet names through the workbook relations)
  (c)      BoE OIS zip: only 'OIS' + kind workbooks; .xls listed not read; 'spot, short end' sheet; maturity row 4 (or a
           later one), column 0.25 (or 3 in months); month value = last date of the month; latest file adds only months
           after the archive's last month
  (d)      DMO XML: tender date and average yield by field name; 3 months by term text or by 80-100 days; monthly mean;
           the second report code is tried when the first has no tender rows; 'read in full' needs a month <= 2010-12
  check    d2_check with mocked sources: (c) without overlap is LISTED, never accepted; (d) without a pre-2011 month FAILS
  fallback uk_stop_month (None while the rate reaches the grid end; never before 2026-10); uk_fallback restores
           gm.vol.estimate; on a synthetic book (gm.book.run, BASE and A1_INCUMBENT) fx_gbp, bd_gb_10y, st_gb_5y hold
           no position from m0, every position before m0 is identical, other markets still hold positions
python3 tests/gm_d2_smoke.py      (also run from tests/run_tests.py)
"""
import io
import json
import os
import sys
import tempfile
import zipfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tools.gm_live import rates as RT  # noqa: E402

NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
RNS = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'


def _col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def make_xlsx(sheets):
    """sheets: [(name, {row: {col: value}})] -> .xlsx bytes (strings as shared strings)."""
    shared = []
    buf = io.BytesIO()
    z = zipfile.ZipFile(buf, "w")
    wb = ['<workbook %s %s><sheets>' % (NS, RNS)]
    rels = ['<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i, (name, rows) in enumerate(sheets, 1):
        wb.append('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (name, i, i))
        rels.append('<Relationship Id="rId%d" Target="worksheets/sheet%d.xml" Type="x"/>' % (i, i))
        x = ['<worksheet %s><sheetData>' % NS]
        for r in sorted(rows):
            x.append('<row r="%d">' % r)
            for c in sorted(rows[r]):
                v = rows[r][c]
                ref = "%s%d" % (_col(c), r)
                if isinstance(v, str):
                    shared.append(v)
                    x.append('<c r="%s" t="s"><v>%d</v></c>' % (ref, len(shared) - 1))
                else:
                    x.append('<c r="%s"><v>%r</v></c>' % (ref, v))
            x.append('</row>')
        x.append('</sheetData></worksheet>')
        z.writestr("xl/worksheets/sheet%d.xml" % i, "".join(x))
    wb.append('</sheets></workbook>')
    rels.append('</Relationships>')
    z.writestr("xl/workbook.xml", "".join(wb))
    z.writestr("xl/_rels/workbook.xml.rels", "".join(rels))
    z.writestr("xl/sharedStrings.xml", '<sst %s>%s</sst>' % (NS, "".join("<si><t>%s</t></si>" % s for s in shared)))
    z.close()
    return buf.getvalue()


def serial(y, m, d):
    import datetime as dt
    return float((dt.date(y, m, d) - RT.XL_EPOCH).days)


def ois_sheet(dates_vals, months=False):
    mats = [1, 2, 3, 6, 12] if months else [1 / 12, 2 / 12, 0.25, 0.5, 1.0]
    rows = {1: {1: "OIS spot curve"}, 4: {1: "years:", **{i + 2: float(m) for i, m in enumerate(mats)}}}
    for k, (d, v) in enumerate(dates_vals):
        rows[6 + k] = {1: serial(*d), 2: v - 0.2, 3: v - 0.1, 4: v, 5: v + 0.1, 6: v + 0.2}
    return rows


def make_zip(files):
    buf = io.BytesIO()
    z = zipfile.ZipFile(buf, "w")
    for n, b in files.items():
        z.writestr(n, b)
    z.close()
    return buf.getvalue()


def scenario(seed=7):
    grid = pd.period_range("1960-01", "2010-12", freq="M")
    mk = ["eq_us_spx", "eq_gb_ftse", "bd_us_10y", "bd_gb_10y", "st_gb_5y", "st_de_2y", "fx_jpy", "fx_gbp", "fx_eur",
          "cm_wti", "cm_gold"]
    rng = np.random.default_rng(seed)
    n = len(grid)
    R = pd.DataFrame(rng.normal(0.003, 0.03, (n, len(mk))), index=grid, columns=mk)
    R.loc[R.index < pd.Period("1968-01", "M")] = np.nan
    S = {k: pd.DataFrame(rng.normal(0, 1, (n, len(mk))), index=grid, columns=mk).where(R.notna())
         for k in ("E", "C", "V", "V2")}
    S["E"] = np.tanh(S["E"] / 2)
    S["E_sign"] = np.sign(S["E"])
    days = pd.bdate_range("1968-01-02", "2010-12-31")
    D = pd.DataFrame(rng.normal(0, 0.008, (len(days), 3)), index=days, columns=["eq_us_spx", "bd_us_10y", "fx_jpy"])
    return R, D, S


def run(check):
    # ---- xlsx reader
    xb = make_xlsx([("first", {1: {1: "a", 2: 1.5}}), ("3. spot, short end", {2: {3: "x"}})])
    wb = RT.read_xlsx(xb)
    check("D2c xlsx reader: sheet names, shared strings, numbers",
          wb["first"][1] == {1: "a", 2: 1.5} and wb["3. spot, short end"][2] == {3: "x"})
    # ---- (c) OIS
    arch = make_zip({
        "OIS month end data_2009 to 2015.xlsx": make_xlsx([("1. fwds, short end", {}), ("3. spot, short end", ois_sheet(
            [((2009, 1, 30), 1.0), ((2009, 2, 27), 0.8), ((2010, 12, 31), 0.6)]))]),
        "OIS month end data_2016 to present.xlsx": make_xlsx([("3. spot short end", ois_sheet(
            [((2026, 9, 30), 4.0), ((2026, 10, 30), 3.9)], months=True))]),
        "OIS month end data_old.xls": b"not read",
        "GLC Nominal month end data_2016 to present.xlsx": make_xlsx([("3. spot, short end", ois_sheet(
            [((2026, 10, 30), 9.9)]))]),
    })
    m, info = RT.parse_ois_zip(arch, "month end")
    check("D2c OIS archive: OIS month-end workbooks only, .xls listed not read, 0.25-year column (or 3 months), "
          "month = its last date",
          m == {"2009-01": 1.0, "2009-02": 0.8, "2010-12": 0.6, "2026-09": 4.0, "2026-10": 3.9} and
          info["not_read"] == ["OIS month end data_old.xls"] and len(info["read"]) == 2, (m, info))
    latest = make_zip({"OIS daily data current month.xlsx": make_xlsx([("3. spot, short end", ois_sheet(
        [((2026, 10, 29), 7.0), ((2026, 11, 27), 3.7), ((2026, 11, 30), 3.8)]))])})
    m2, info2 = RT.boe_ois(lambda url, binary=False: arch if url == RT.OIS_ARCHIVE else latest)
    check("D2c OIS latest file: adds only months after the archive's last month (2026-11 = its last date)",
          m2["2026-10"] == 3.9 and m2["2026-11"] == 3.8 and info2["latest_months_added"] == ["2026-11"], m2)
    # ---- (d) DMO
    xml = ("<NewDataSet>"
           "<Row TENDER_DATE='2010-12-03T00:00:00' TERM='3 Months' AVERAGE_YIELD='0.50'/>"
           "<Row TENDER_DATE='2010-12-10T00:00:00' TERM='3 Months' AVERAGE_YIELD='0.60'/>"
           "<Row TENDER_DATE='2010-12-10T00:00:00' TERM='6 Months' AVERAGE_YIELD='0.90'/>"
           "<Row><TENDER_DATE>17/12/2010</TENDER_DATE><SETTLEMENT_DATE>20/12/2010</SETTLEMENT_DATE>"
           "<MATURITY_DATE>21/03/2011</MATURITY_DATE><AVERAGE_YIELD>0.70</AVERAGE_YIELD></Row>"
           "<Row TENDER_DATE='2026-11-20' TERM='1 Month' AVERAGE_YIELD='3.6'/>"
           "<Row TENDER_DATE='2026-11-20' TERM='91' AVERAGE_YIELD='3.7'/>"
           "</NewDataSet>")
    dm, dinfo = RT.parse_dmo_xml(xml)
    check("D2d DMO XML: fields by name; 3 months by term text or 80-100 days; monthly mean; field names reported",
          abs(dm["2010-12"] - 0.6) < 1e-12 and dm["2026-11"] == 3.7 and dinfo["rows"] == 6 and
          dinfo["three_month_rows"] == 4 and dinfo["fields_used"]["average_yield"] == "AVERAGE_YIELD", (dm, dinfo))
    calls = []

    def g(url, binary=False):
        calls.append(url)
        return "<x><y a='1'/></x>" if url.endswith("D2.2A") else xml
    dm2, dinfo2 = RT.dmo_tbill(g)
    check("D2d DMO: the second report code is used when the first returns no tender rows",
          dinfo2["code"] == "D2.2D" and dm2 == dm and len(calls) == 2, dinfo2)
    check("D2d read in full: needs a month up to 2010-12", RT.full_read(dm) and not RT.full_read({"2026-11": 3.7}))
    # ---- d2_check with mocked sources
    from tools.gm_d2_check import d2_check as DC
    tmp = tempfile.mkdtemp()
    ref = os.path.join(tmp, "ref.csv")
    RT.write_monthly(ref, {"2009-01": 1.0, "2010-12": 0.62, "2026-01": 3.9})
    o1, o2 = RT.boe_ois, RT.dmo_tbill
    try:
        RT.boe_ois = lambda: ({"2016-01": 0.5, "2026-11": 3.8}, {"x": 1})
        RT.dmo_tbill = lambda: ({"2026-10": 3.8, "2026-11": 3.7}, {"rows": 2})
        DC.main([os.path.join(tmp, "o1"), "--ref-gb", ref, "--today", "2026-12-10"])
        r1 = json.load(open(os.path.join(tmp, "o1", "result.json")))
        RT.boe_ois = lambda: ({"2009-01": 1.05, "2010-12": 0.6, "2026-11": 3.8}, {})
        RT.dmo_tbill = lambda: ({"2009-01": 1.0, "2010-12": 0.6, "2026-11": 3.7}, {"rows": 3})
        DC.main([os.path.join(tmp, "o2"), "--ref-gb", ref, "--today", "2026-12-10"])
        r2 = json.load(open(os.path.join(tmp, "o2", "result.json")))
    finally:
        RT.boe_ois, RT.dmo_tbill = o1, o2
    check("D2 check: (c) without overlap LISTED (never accepted on definition); (d) with no month up to 2010-12 FAILS "
          "(not read in full); verdict = fallback in force",
          r1["D2"][0]["verdict"].startswith("LISTED") and not r1["D2"][0]["pass"] and
          "not read in full" in r1["D2"][1]["verdict"] and r1["D2_verdict"].startswith("FAIL"), r1["D2_verdict"])
    check("D2 check: (d) passing with overlap -> PASS (adopted as registered)",
          r2["D2"][1]["pass"] and r2["D2_verdict"].startswith("PASS: D2 (d)"), r2["D2_verdict"])
    # ---- fallback
    import types
    grid = pd.period_range("2025-06", "2026-12", freq="M")
    P1 = types.SimpleNamespace(rate3m=lambda cc: pd.Series(3.7, index=grid))
    P2 = types.SimpleNamespace(rate3m=lambda cc: pd.Series(3.7, index=grid).where(grid <= pd.Period("2026-11", "M")))
    P3 = types.SimpleNamespace(rate3m=lambda cc: pd.Series(3.7, index=grid).where(grid <= pd.Period("2026-01", "M")))
    check("D2 fallback start: none while the rate reaches the grid end; last + 1; never before 2026-10",
          RT.uk_stop_month(P1) is None and RT.uk_stop_month(P2) == "2026-12" and RT.uk_stop_month(P3) == "2026-10")
    from gm import book as B
    from gm import config as CF
    from gm import vol as VM
    orig = VM.estimate
    R, D, S = scenario()
    m0 = "2005-01"
    p0 = pd.Period(m0, "M")
    for name in ("BASE", "A1_INCUMBENT"):
        cfg = getattr(CF, name)
        a = B.run(R, cfg=cfg, daily=D, S=S)
        with RT.uk_fallback({"VM": VM}, m0):
            b = B.run(R, cfg=cfg, daily=D, S=S)
        pa, pb = a["pos"], b["pos"]
        uk = list(RT.UK_MARKETS)
        before = pa.loc[pa.index < p0].fillna(0).equals(pb.loc[pb.index < p0].fillna(0))
        zero = float(pb.loc[pb.index >= p0, uk].abs().sum().sum()) == 0.0
        held_before = float(pa.loc[pa.index >= p0, uk].abs().sum().sum()) > 0
        others = float(pb.loc[pb.index >= p0, [c for c in pb.columns if c not in uk]].abs().sum().sum()) > 0
        check("D2 fallback on a synthetic book (%s): the three UK markets hold no position from m0 (they did without "
              "it); every position before m0 identical; other markets still hold positions" % name,
              before and zero and held_before and others)
    check("D2 fallback: gm.vol.estimate restored on exit; m0 None changes nothing",
          VM.estimate is orig and RT.uk_fallback({"VM": VM}, None).__enter__() is None and VM.estimate is orig)


if __name__ == "__main__":
    fails = []

    def _check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)[:400]))
        if not ok:
            fails.append(name)
    run(_check)
    print("GM D2 SMOKE " + ("PASSED" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
