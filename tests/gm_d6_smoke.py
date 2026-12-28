"""Tests of data entry D6 (gm/CHANGES.md first entry "data: D6, UK 3-month rate from the Bank of England's 3-month OIS
(SONIA swap) rate, fifth attempt for D2", registered 2026-12-22 in 6cd2b93; referee REFEREE_D6_UK_OIS_RATE.md).
INVENTED workbooks, reference series and later months only: no candidate value of the Bank of England is read, no
download is made.

Cheap (seconds):
  K1  the check function (entry item 4) on constructed series: PASS; FAIL on the whole window only; FAIL on 2022+ only;
      120 of 121 months; not available (old last month / no month after 2026-01); exact pass mark 0.25 unrounded;
      month-end level against a monthly average in fast months: the gap is not averaged or adjusted away
  K2  parser reuse (entry item 1): three layouts the third attempt handled (0.25-year column in row 4; maturities in
      months in a later row; sheet name without the comma, .xls listed); the day-level reading = rates.parse_ois_zip
      and rates.boe_ois exactly; per-workbook first and last observation dates
  K3  d2_check mode d6 (entry items 5, 6): a full PASS run (status, result.json, monthly file, old beside new, values
      after 2026-01 beside the carried value); HTTP errors / a page that is not a zip / a missing sheet = source failure
      (exit 0, not a code fault); an exception in the repo's code and a contradiction with the parse report = CODE
      FAULT (exit 1, status.md still written); the latest file failing alone; mode "check" untouched
  K4  M (item 9 (b)) at several switch-on states; SPLICE_M fixed wins over a later latest.json; unset without a latest.json
      refuses; SPLICE_M is None in this build (not switched on)
  K5  store (item 9 (c)): append-only, a stored month never replaced; SETTLED (archive, or the daily workbook holding a
      date in the month and one on or after f(m + 1)); unsettled months used, not stored; a differing fetched value
      printed and not used; more than half differing = unreadable (nothing used or stored); exactly half = readable;
      verify --prev catches a change; D4's store code accepts the file outside its manifest and `store push` commits it
  K6  per-month fallback (item 9 (e)) on synthetic books (BASE, A1_INCUMBENT): a trailing gap = rates.uk_fallback exactly;
      an interior gap holds the three UK markets at those months only; uk_gaps = uk_stop_month for trailing gaps
  K7  splice (item 9 (a)): months >= M take the D6 value, months before M and months >= M without one keep the engine's
      own (the carried value), other countries untouched, gm.panel.rate3m restored on exit
  K8  D5 (g) (item 9 (f)): out of scope for t - 1 < M; COMPLETE / EARLY by f(t + 1) from the store or a readable fetch;
      the four markets' lines held with the registered reason; the flag names the Bank's series; without (g) the D5
      evaluation is unchanged
  K9  workflows: the three copies of gm_live.yml and of gm_week.yml identical and unchanged (sha256 of 2026-12-22);
      the .d6 drafts minus their D6 lines = the live files; gm_d2_check.yml: two identical copies, no push trigger, pin
      branch; push order in the gm_live draft (D6 append and verify before the store push, the store push before the
      ledgers); gm_live_d4_dry.yml = its .d6 draft since the dry run of item 11 (e) (2026-12-28) and writes only gm-live-dry
  K10 health flag gb_rate (item 9 (h)) and the run report
  K11 record.py --d6 refuses without --store and --d5; both scripts parse as before without --d6
  K12 code check CHECK_D6_CODE.md (each test fails on the code before the corrections): M1 a broken workbook inside the
      zip (ParseError, KeyError) = source failure, a TypeError / other KeyError of the repo's code = CODE FAULT; M2 (c)
      the verdict stays in status.md after a later fault; M2 (b) / S2 refusals before any download (re-run, attempt
      unknown, --prior missing, spent run, two runs, same commit, folder without result.json, unreadable result,
      --today on Actions), an allowed second run with the first run's table beside; M2 (a) / S3 the workflow (pin
      commit, append-only push) and its scripts run on a local bare repository; S1 classification wording; M3 a
      non-dry --d6 run and week.py --d6 refuse while SPLICE_M is unset; S5 latest.json guard; S6 append before 2026-02
Record runs (frozen inputs + invented later months; SKIP without them; about 25 minutes):
  R1  --d6 OFF = byte-identical: record.py --store --d5 with the code BEFORE this build (a git worktree at bc8e8af) and
      with this build, same world: every output file identical apart from the run time
  R2  --d6 ON with M by the rule (latest decision 2026-11 -> 2026-12) on the ledger R1 wrote: no published row restated or
      added, every engine number identical (rate months >= 2026-12 reach no decision yet), the D5 table holds series (g)
      out of scope, d6_append.csv = the settled months from 2026-02; --dry-run writes nothing and lists them; week.py
      --store --d6 reads the same M and months and never writes the store
  R3  the splice reaches the engine (test-only state with M = 2026-10): fx_gbp and eq_gb_ftse returns of 2026-11 move,
      every month before is identical, the US line is identical
  R4  (code check S4 / P14) a positions-gate FAIL with --d6: neither d4_append.csv nor d6_append.csv, store untouched
  (R2's non-dry record run and the week run set SPLICE_M = 2026-12 in-process: code check M3; the dry run keeps it unset)
python3 tests/gm_d6_smoke.py      (also run from tests/run_tests.py)
"""
import contextlib
import datetime as dt
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib"),
          os.path.join(ROOT, "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import gm_d2_smoke as D2S  # noqa: E402
from tools.gm_live import d6 as D6  # noqa: E402
from tools.gm_live import rates as RT  # noqa: E402

BASE_COMMIT = "bc8e8af983654903d20abb8f6a758cf84b5ac568"     # main before the D6 build
WF_SHA = {   # sha256 of the live workflow copies on 2026-12-22 before the D6 build (D4 / D5 in force, D6 not)
    ".github/workflows/gm_live.yml": "2f63041e13215a3c9b400fd37f9b9895bdee478e34b85951c21d2478f8c987fd",
    "tools/gm_live/gm_live.yml.draft": "2f63041e13215a3c9b400fd37f9b9895bdee478e34b85951c21d2478f8c987fd",
    "tools/gm_live/workflows/gm_live.yml.d4": "2f63041e13215a3c9b400fd37f9b9895bdee478e34b85951c21d2478f8c987fd",
    ".github/workflows/gm_week.yml": "96b6e87f39bc842158b6fad31bbcbdc3a78c8b89dfa1d5ba7500b0659948f5bd",
    "tools/gm_live/gm_week.yml.draft": "96b6e87f39bc842158b6fad31bbcbdc3a78c8b89dfa1d5ba7500b0659948f5bd",
    "tools/gm_live/workflows/gm_week.yml.d4": "96b6e87f39bc842158b6fad31bbcbdc3a78c8b89dfa1d5ba7500b0659948f5bd",
    ".github/workflows/gm_live_d4_dry.yml": "da02edf98ead1e44ded2907e27f7a79b6b10788eaa9a99f919ad97c0a8d201b2",
}


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# =====================================================================================================================
# invented Bank of England files
# =====================================================================================================================
def month_end(m):
    """The last weekday of month m (a date)."""
    p = pd.Period(m, "M")
    d = p.to_timestamp(how="end").normalize()
    while d.dayofweek >= 5:
        d -= pd.Timedelta(days=1)
    return d.date()


def sheet_rows(dates_vals, layout="years", row=4):
    """A 'spot, short end' sheet: maturity row `row` (years 1/12..1, or months 1..12), 3 months in column D or E."""
    mats = [1, 2, 3, 6, 12] if layout == "months" else [1 / 12, 2 / 12, 0.25, 0.5, 1.0]
    rows = {1: {1: "OIS spot curve"}, row: {1: "maturity", **{i + 2: float(m) for i, m in enumerate(mats)}}}
    for k, (d, v) in enumerate(dates_vals):
        rows[row + 2 + k] = {1: float((d - RT.XL_EPOCH).days), 2: v - 0.2, 3: v - 0.1, 4: v, 5: v + 0.1, 6: v + 0.2}
    return rows


def boe_zips(cand, daily=(), split="2024-12", layout="years", sheet="3. spot, short end", extra_arch=None):
    """cand {YYYY-MM: month-end value} -> (archive zip, latest zip). Archive: two OIS month-end workbooks (to `split`,
    after it) + an .xls + a nominal-curve workbook that must be ignored; latest: one daily OIS workbook with `daily`
    [(date, value)]."""
    a = sorted((month_end(m), v) for m, v in cand.items() if m <= split)
    b = sorted((month_end(m), v) for m, v in cand.items() if m > split)
    files = {"OIS month end data_2016 to %s.xlsx" % split[:4]: D2S.make_xlsx([("1. fwds, short end", {}),
                                                                           (sheet, sheet_rows(a, layout))]),
             "OIS month end data_%d to present.xlsx" % (int(split[:4]) + 1): D2S.make_xlsx([(sheet, sheet_rows(
                 b, layout, row=3 if layout == "months" else 4))]),
             "OIS month end data_2009 to 2015.xls": b"not read",
             "GLC Nominal month end data_2016 to present.xlsx": D2S.make_xlsx([(sheet, sheet_rows(
                 [(month_end("2026-10"), 9.9)]))])}
    files.update(extra_arch or {})
    arch = D2S.make_zip(files)
    latest = D2S.make_zip({"OIS daily data current month.xlsx": D2S.make_xlsx([(sheet, sheet_rows(list(daily)))])})
    return arch, latest


def ref_series(n0=0.5):
    """An invented monthly reference 2016-01..2026-01 (121 months), values multiples of 1/64."""
    return {m: n0 + (i % 40) / 64.0 for i, m in enumerate(D6.month_range("2016-01", "2026-01"))}


def getter_for(arch, latest, fail=()):
    def g(url, binary=False):
        import urllib.error
        if url == RT.OIS_ARCHIVE:
            if "archive" in fail:
                raise urllib.error.HTTPError(url, 503, "service unavailable", {}, None)
            return arch
        if url == RT.OIS_LATEST:
            if "latest" in fail:
                raise urllib.error.HTTPError(url, 404, "not found", {}, None)
            return latest
        raise AssertionError("unexpected URL")
    return g


# =====================================================================================================================
# K1 the check function
# =====================================================================================================================
def k1(check):
    from tools.gm_d2_check import d6_check as C
    ref = ref_series()
    after = {m: 4.0 for m in D6.month_range("2026-02", "2026-11")}
    tm = "2026-12"
    c = dict({m: v + 0.1 for m, v in ref.items()}, **after)
    r = C.check_d6(c, ref, tm)
    check("K1 check: candidate 0.1 above in every month -> PASS; 121 of 121; gates 121 and 49 months; reported 48 and "
          "24", r["pass"] and r["overlap"]["months"] == 121 and [g["months"] for g in r["gates"]] == [121, 49] and
          [g["months"] for g in r["reported"]] == [48, 24] and abs(r["gates"][0]["mean_abs_diff"] - 0.1) < 1e-12 and
          abs(r["gates"][1]["mean_signed_diff"] - 0.1) < 1e-12, r["verdict"])
    c = dict({m: v + (0.5 if m <= "2021-12" else 0.0) for m, v in ref.items()}, **after)
    r = C.check_d6(c, ref, tm)
    check("K1 check: 0.5 above in 2016-2021 only -> FAIL on the whole window (0.2975 > 0.25), the 2022+ gate passes",
          not r["pass"] and "over 2016-01..2026-01 (whole window)" in r["verdict"] and "2022-01..2026-01 >" not in
          r["verdict"] and abs(r["gates"][0]["mean_abs_diff"] - 0.5 * 72 / 121) < 1e-12, r["verdict"])
    c = dict({m: v + (0.5 if m >= "2022-01" else 0.0) for m, v in ref.items()}, **after)
    r = C.check_d6(c, ref, tm)
    check("K1 check: 0.5 above in 2022-2026 only -> FAIL on the 2022+ gate alone (whole window 0.2025 passes)",
          not r["pass"] and "over 2022-01..2026-01 >" in r["verdict"] and "whole window) >" not in r["verdict"] and
          abs(r["gates"][0]["mean_abs_diff"] - 0.5 * 49 / 121) < 1e-12, r["verdict"])
    c = dict({m: v for m, v in ref.items() if m != "2019-06"}, **after)
    r = C.check_d6(c, ref, tm)
    check("K1 check: 120 of 121 months -> FAIL (overlap incomplete), nothing averaged over the 120",
          not r["pass"] and r["verdict"].startswith("FAIL (overlap incomplete: 120 of 121"), r["verdict"])
    r1 = C.check_d6(dict(ref), ref, tm)
    r2 = C.check_d6(dict(ref, **{"2026-08": 4.0}), ref, tm)
    r3 = C.check_d6(dict(ref, **{"2026-09": 4.0}), ref, tm)
    check("K1 check: not available when no month after 2026-01, or the last month is more than 3 months before the "
          "run month (2026-08 at 2026-12); 2026-09 is available",
          r1["verdict"].startswith("NOT AVAILABLE") and r2["verdict"].startswith("NOT AVAILABLE") and r3["pass"] and
          not r1["pass"], (r1["verdict"], r2["verdict"], r3["verdict"]))
    c = dict({m: v + 0.25 for m, v in ref.items()}, **after)
    r = C.check_d6(c, ref, tm)
    c2 = dict({m: v + 0.25 + 2 ** -20 for m, v in ref.items()}, **after)
    r2 = C.check_d6(c2, ref, tm)
    check("K1 check: mean absolute difference exactly 0.25 -> PASS; 0.25 + 2^-20 -> FAIL (unrounded)",
          r["pass"] and r["gates"][0]["mean_abs_diff"] == 0.25 and not r2["pass"], (r["verdict"], r2["verdict"]))
    # month-end level against a monthly average: a fast rise of 1.2 points a month in 2022-2023
    days = pd.bdate_range("2016-01-01", "2026-01-31")
    lvl = pd.Series(1.0, index=days)
    fast = (days >= "2022-01-01") & (days <= "2023-12-31")
    t = np.where(fast, (days - pd.Timestamp("2022-01-01")).days / 30.4375 * 1.2, 0.0)
    t[days > "2023-12-31"] = t[fast].max()
    lvl = lvl + t
    avg = lvl.groupby(lvl.index.to_period("M")).mean()
    end = lvl.groupby(lvl.index.to_period("M")).last()
    ref2 = {str(k): float(v) for k, v in avg.items()}
    cand2 = dict({str(k): float(v) for k, v in end.items()}, **after)
    hand = [abs(cand2[m] - ref2[m]) for m in D6.month_range("2022-01", "2026-01")]
    r = C.check_d6(cand2, ref2, tm)
    check("K1 check: month-end level vs monthly average in fast months: the mechanical gap counts as it is (2022+ mean "
          "= the hand mean of |month-end - average| over 49 months, > 0.25 -> FAIL; the whole window passes)",
          not r["pass"] and abs(r["gates"][1]["mean_abs_diff"] - sum(hand) / 49) < 1e-12 and
          r["gates"][1]["mean_abs_diff"] > 0.25 and r["gates"][0]["mean_abs_diff"] <= 0.25,
          (r["gates"][0]["mean_abs_diff"], r["gates"][1]["mean_abs_diff"]))


# =====================================================================================================================
# K2 parser reuse
# =====================================================================================================================
def k2(check):
    cand = {m: 0.1 + i / 32.0 for i, m in enumerate(D6.month_range("2016-01", "2026-11"))}
    daily = [(dt.date(2026, 11, 27), 3.0), (dt.date(2026, 12, 1), 3.1), (dt.date(2026, 12, 9), 3.2)]
    ok = True
    det = []
    for layout, sheet in (("years", "3. spot, short end"), ("months", "3. spot short end"),
                          ("years", "4. Spot, Short End ")):
        arch, latest = boe_zips(cand, daily, layout=layout, sheet=sheet)
        m_rt, info_rt = RT.parse_ois_zip(arch, "month end")
        days, info = D6.parse_days(arch, "month end")
        me = {m: v[1] for m, v in D6.month_ends(days).items()}
        g = getter_for(arch, latest)
        full, _i = RT.boe_ois(g)
        fx = D6.read_fetch(None, arch, latest)
        same = (me == m_rt and fx.same_as_rates is True and {m: v[1] for m, v in fx.months.items()} == full and
                [w["workbook"] for w in info["read"]] == [w["workbook"] for w in info_rt["read"]] and
                info["not_read"] == info_rt["not_read"] == ["OIS month end data_2009 to 2015.xls"] and
                fx.months["2026-12"][0] == dt.date(2026, 12, 9) and fx.months["2026-12"][3] == "daily" and
                fx.info["latest_months_added"] == ["2026-12"] and fx.months["2016-01"][0] == month_end("2016-01"))
        firsts = [(w["first"], w["last"]) for w in info["read"]]
        same = same and firsts[0] == (month_end("2016-01").isoformat(), month_end("2024-12").isoformat())
        ok = ok and same
        det.append((layout, sheet, same, firsts))
    check("K2 parser reuse: three layouts (0.25-year column in row 4; months in row 3; sheet name without the comma / "
          "other case) -> the day-level reading = rates.parse_ois_zip and rates.boe_ois exactly; first / last "
          "observation per workbook; the latest file adds only months after the archive", ok, det)
    # the nominal workbook (no 'OIS' in its name) and a workbook without the sheet
    arch, latest = boe_zips(cand, daily, extra_arch={"OIS month end data_extra.xlsx": D2S.make_xlsx([("other", {})])})
    _d, info = D6.parse_days(arch, "month end")
    check("K2 parser: a workbook without a 'spot, short end' sheet is named (sheet_missing), not read; a nominal-curve "
          "workbook is ignored", info["sheet_missing"] == ["OIS month end data_extra.xlsx"] and
          all("GLC" not in w["workbook"] for w in info["read"]), info)


# =====================================================================================================================
# K3 d2_check mode d6
# =====================================================================================================================
def _run_check(tmp, tag, getter, ref, today="2026-12-15", patch=None):
    from tools.gm_d2_check import d6_check as C
    out = os.path.join(tmp, tag)
    rp = os.path.join(tmp, tag + "_ref.csv")
    RT.write_monthly(rp, ref)
    o = RT.boe_ois
    if patch:
        RT.boe_ois = patch
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rc = C.run(out, rp, dt.date.fromisoformat(today), getter=getter, ref_commit="264d0a2", run_id="t",
                       commit="abc")
    finally:
        RT.boe_ois = o
    st = open(os.path.join(out, "status.md")).read() if os.path.exists(os.path.join(out, "status.md")) else ""
    js = json.load(open(os.path.join(out, "result.json"))) if os.path.exists(os.path.join(out, "result.json")) else {}
    return rc, st, js, out


def k3(check, tmp):
    from tools.gm_d2_check import d6_check as C
    ref = ref_series()
    cand = dict({m: v + 0.05 for m, v in ref.items()}, **{m: 3.5 + 0.01 * i for i, m in
                                                           enumerate(D6.month_range("2026-02", "2026-11"))})
    daily = [(dt.date(2026, 12, 1), 3.4), (dt.date(2026, 12, 11), 3.45)]
    arch, latest = boe_zips(cand, daily)
    rc, st, js, out = _run_check(tmp, "pass", getter_for(arch, latest), ref)
    rows_after = js.get("after_2026_01", [])
    carried_ok = all(r["carried_now"] == ref["2026-01"] for r in rows_after if r["month"] <= "2027-01")
    check("K3 d6 run PASS: exit 0; verdict PASS; classification completed; status names the reference branch and commit, "
          "each workbook (sheet, row, column, first and last date), the source, old beside new, the values after "
          "2026-01 beside the carried value (2026-02..2026-12 = the 2026-01 reference value); monthly file written",
          rc == 0 and st.count("## Verdict: PASS") == 1 and js["classification"].startswith("completed") and
          "macro-data-pin-264d0a2, commit 264d0a2" in st and "sheet 3. spot, short end | maturity row 4 | column 4" in st
          and C.OLD_RULE in st and "Bank of England, yield curve data" in st and
          [r["month"] for r in rows_after] == D6.month_range("2026-02", "2026-12") and carried_ok and
          os.path.exists(os.path.join(out, C.CAND_FILE)) and "| 2022-01..2026-01 | GATE | 49 of 49 |" in st and
          "| 2016-01..2019-12 | reported | 48 of 48 |" in st and "| 2020-01..2021-12 | reported | 24 of 24 |" in st and
          js["candidate"]["last_observation_date"] == "2026-12-11" and js["latest_read"] == "read", st[:600])
    want_rows = ["| %s | %.6f | %.6f |" % (m, cand[m] if m in cand else 3.45, ref["2026-01"]) for m in
                 D6.month_range("2026-02", "2026-12")]
    check("K3 (code check S4 / P20) status.md prints the candidate for every month after 2026-01 beside the carried "
          "2026-01 value (11 rows, 2026-02..2026-12)", all(w in st for w in want_rows), [w for w in want_rows
                                                                                       if w not in st][:3])
    rc, st, js, _o = _run_check(tmp, "http", getter_for(arch, latest, fail=("archive", "latest")), ref)
    check("K3 source failure: both downloads HTTP errors -> NOT AVAILABLE, classified as a source failure (not a code "
          "fault), exit 0, only the error type and status code printed",
          rc == 0 and "NOT AVAILABLE" in st and js["classification"].startswith(C.SOURCE_FAIL) and "HTTPError 503" in st
          and "service unavailable" not in st, js.get("classification"))
    rc, st, js, _o = _run_check(tmp, "html", getter_for(b"<html>ShieldSquare Block</html>", latest), ref)
    check("K3 source failure: the archive answer is not a zip -> source failure, exit 0", rc == 0 and
          js["classification"].startswith(C.SOURCE_FAIL) and "not a zip" in js["classification"], js.get("classification"))
    arch2, latest2 = boe_zips(cand, daily, sheet="3. fwds, short end")
    rc, st, js, _o = _run_check(tmp, "nosheet", getter_for(arch2, latest2), ref)
    check("K3 source failure: no 'spot, short end' sheet -> no month read, source failure (not a code fault), the "
          "workbooks named", rc == 0 and js["classification"].startswith(C.SOURCE_FAIL) and
          "without a 'spot, short end' sheet" in st, js.get("classification"))
    rc, st, js, _o = _run_check(tmp, "latestfail", getter_for(arch, latest, fail=("latest",)), ref)
    check("K3 the latest file fails alone: archive months judged (PASS here, available to 2026-11), the latest file "
          "'not read (HTTPError 404)'", rc == 0 and "## Verdict: PASS" in st and js["latest_read"].startswith(
              "not read (HTTPError 404") and js["candidate"]["last"] == "2026-11", js.get("latest_read"))

    def boom(getter=None):
        raise ValueError("bug")
    rc, st, js, _o = _run_check(tmp, "fault", getter_for(arch, latest), ref, patch=boom)
    check("K3 code fault: an exception in the repo's code -> CODE FAULT, exit 1, status.md still written",
          rc == 1 and "CODE FAULT: exception ValueError" in st and "## Verdict: not judged" in st, st[:300])
    orig = RT.boe_ois

    def drop(getter=None):
        m, i = orig(getter)
        return {k: v for k, v in m.items() if k > "2024-12"}, i
    rc, st, js, _o = _run_check(tmp, "contra", getter_for(arch, latest), ref, patch=drop)
    check("K3 code fault: a workbook read with days > 0 that yields no month -> CODE FAULT (contradiction), exit 1",
          rc == 1 and "CONTRADICTION: archive workbook OIS month end data_2016 to 2024.xlsx" in st and
          js["classification"].startswith(C.CODE_FAULT), js.get("faults"))
    # d2_check's own entry point, mode d6 by argument; mode 'check' is gm_d2_smoke's
    from tools.gm_d2_check import d2_check as DC
    rp = os.path.join(tmp, "ref_main.csv")
    RT.write_monthly(rp, ref)
    o = RT.get
    RT.get = getter_for(arch, latest)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rc = DC.main([os.path.join(tmp, "main_d6"), "--ref-gb", rp, "--today", "2026-12-15", "--mode", "d6",
                          "--ref-commit", "264d0a2"])
    finally:
        RT.get = o
    js = json.load(open(os.path.join(tmp, "main_d6", "result.json")))
    check("K3 d2_check.py --mode d6 runs d6_check (tool %s), mode.txt holds 'd6' for the one run" % DC.VERSION,
          rc == 0 and js["check"]["pass"] and js["tool"] == C.VERSION and
          open(os.path.join(ROOT, "tools", "gm_d2_check", "mode.txt")).read().strip() == "d6")


# =====================================================================================================================
# K4 the splice month M
# =====================================================================================================================
def k4(check, tmp):
    cases = [(None, "2026-12"), ("2025-05", "2026-12"), ("2026-10", "2026-12"), ("2026-11", "2026-12"),
             ("2026-12", "2027-01"), ("2027-01", "2027-02"), ("2027-02", "2027-03"), ("2027-12", "2028-01")]
    check("K4 M rule: the month after the latest decision month, never before 2026-12 (%d switch-on states)" % len(cases),
          all(D6.m_rule(a) == b for a, b in cases), [(a, D6.m_rule(a)) for a, _b in cases])
    lj = os.path.join(tmp, "latest.json")
    json.dump({"decision_month": "2026-11"}, open(lj, "w"))
    m1 = D6.resolve_m(lj, None)
    json.dump({"decision_month": "2027-04"}, open(lj, "w"))
    m2 = D6.resolve_m(lj, "2026-12")
    m3 = D6.resolve_m(lj, None)
    refused = []
    for fx in (None, "2026-10", "26-12"):
        try:
            D6.resolve_m(None if fx is None else lj, fx) if fx is None else D6.resolve_m(lj, fx)
        except D6.D6Error:
            refused.append(fx)
    check("K4 M: unset -> provisional by the rule from latest.json (2026-11 -> 2026-12; 2027-04 -> 2027-05); fixed at "
          "switch-on -> used as it stands when later decisions are published (2026-12 with a 2027-04 latest.json); "
          "refused: unset without latest.json, a fixed month before 2026-12 or not a month",
          m1[0] == "2026-12" and m1[1].startswith("provisional") and m2[0] == "2026-12" and m2[1].startswith("fixed")
          and m3[0] == "2027-05" and refused == [None, "2026-10", "26-12"], (m1, m2, m3, refused))
    check("K4 this build does not switch D6 on: SPLICE_M is None", D6.SPLICE_M is None)


# =====================================================================================================================
# K5 the store
# =====================================================================================================================
def _days(end="2027-01-15"):
    d = pd.bdate_range("2026-01-01", end)
    return d[~d.isin(pd.to_datetime(["2026-11-26", "2026-12-25", "2027-01-01"]))]


def k5(check, tmp):
    cand = {m: 3.0 + i / 64.0 for i, m in enumerate(D6.month_range("2016-01", "2026-11"))}
    daily = [(dt.date(2026, 11, 30), 3.3), (dt.date(2026, 12, 15), 3.25), (dt.date(2026, 12, 31), 3.2),
             (dt.date(2027, 1, 4), 3.1), (dt.date(2027, 1, 8), 3.05)]
    arch, latest = boe_zips(cand, daily)
    fx = D6.read_fetch(None, arch, latest)
    days = _days()
    st_dir = os.path.join(tmp, "st5")
    os.makedirs(st_dir)
    rows = D6.plan_store({}, fx, True, days)
    check("K5 store plan: SETTLED months from 2026-02 (archive months 2026-02..2026-11, and 2026-12 because the daily "
          "workbook holds a date in December and one on or after f(2027-01) = 2027-01-04); 2027-01 is not settled",
          [r[0] for r in rows] == D6.month_range("2026-02", "2026-12") and rows[-1][1] == "2026-12-31" and
          rows[-1][3] == "OIS daily data current month.xlsx" and "2027-01" in fx.months, [r[0] for r in rows])
    fx2 = D6.read_fetch(None, arch, D2S.make_zip({"OIS daily data current month.xlsx": D2S.make_xlsx(
        [("3. spot, short end", sheet_rows(daily[:3]))])}))
    rows2 = D6.plan_store({}, fx2, True, days)
    check("K5 store: a month whose next trading day is not yet in the daily workbook is NOT settled (2026-12 with data to "
          "2026-12-31): used in the run, not stored", rows2[-1][0] == "2026-11" and "2026-12" in fx2.months)
    n = D6.append(st_dir, rows2)
    before = open(D6.store_path(st_dir)).read()
    try:
        D6.append(st_dir, [["2026-11", "2026-11-30", "9.0", "x"]])
        refused = False
    except D6.D6Error:
        refused = True
    check("K5 store append-only: %d months appended; a stored month is never replaced (append refused, file "
          "unchanged)" % n, n == 10 and refused and open(D6.store_path(st_dir)).read() == before)
    prev = os.path.join(tmp, "st5_prev")
    shutil.copytree(st_dir, prev)
    st = D6.load_store(st_dir)
    rows3 = D6.plan_store(st, fx, True, days)
    D6.append(st_dir, rows3)
    vr = D6.verify(st_dir, prev)
    check("K5 store: the next run appends only the newly settled month (2026-12); verify --prev passes (11 rows, 1 "
          "added)", [r[0] for r in rows3] == ["2026-12"] and vr == (11, 1), (rows3, vr))
    txt = open(D6.store_path(st_dir)).read().replace("2026-03-31,", "2026-03-31,1") if False else None
    p = D6.store_path(st_dir)
    lines = open(p).read().splitlines()
    lines[3] = ",".join(lines[3].split(",")[:2] + ["9.99"] + lines[3].split(",")[3:])
    open(p, "w").write("\n".join(lines) + "\n")
    try:
        D6.verify(st_dir, prev)
        caught = False
    except D6.D6Error:
        caught = True
    check("K5 store: verify --prev catches a changed stored value", caught)
    # guard: one stored month differs (printed, the stored value used); more than half differ = unreadable
    store = {m: [m, month_end(m).isoformat(), repr(cand[m]), "w"] for m in D6.month_range("2026-02", "2026-11")}
    store["2026-05"][2] = repr(cand["2026-05"] + 0.01)
    st_state = os.path.join(tmp, "st5g")
    D6.write_store(st_state, list(store.values()))
    raw = os.path.join(tmp, "raw5")
    os.makedirs(os.path.join(raw, *D6.FETCH_SUB))
    open(os.path.join(raw, *(D6.FETCH_SUB + (D6.ARCHIVE_FILE,))), "wb").write(arch)
    open(os.path.join(raw, *(D6.FETCH_SUB + (D6.LATEST_FILE,))), "wb").write(latest)
    s1 = D6.prepare(raw, st_state, days, fixed="2026-12")
    check("K5 guard: one of 10 stored months differs by more than 0.005 -> printed, the stored value used, the fetch "
          "readable; 2026-12 stored next, 2027-01 used unsettled",
          s1["readable"] and [d[0] for d in s1["guard"]["differ"]] == ["2026-05"] and s1["values"]["2026-05"] ==
          float(store["2026-05"][2]) and [r[0] for r in s1["rows"]] == ["2026-12"] and s1["values"]["2027-01"] == 3.05,
          s1["guard"])
    for m in D6.month_range("2026-02", "2026-06"):
        store[m][2] = repr(cand[m] + 0.5)
    D6.write_store(st_state, list(store.values()))
    s2 = D6.prepare(raw, st_state, days, fixed="2026-12")
    check("K5 guard: exactly half (5 of 10) differ -> still readable", s2["readable"] and len(s2["guard"]["differ"]) == 5)
    store["2026-07"][2] = repr(cand["2026-07"] + 0.5)
    D6.write_store(st_state, list(store.values()))
    s3 = D6.prepare(raw, st_state, days, fixed="2026-12")
    check("K5 guard: more than half (6 of 10) differ -> UNREADABLE: no fetched month used or stored (values = the store "
          "only), the D5 dates from the store only",
          not s3["readable"] and s3["guard"]["unreadable"] and s3["rows"] == [] and set(s3["values"]) == set(store) and
          max(s3["dates"]) == month_end("2026-11"), (len(s3["guard"]["differ"]), sorted(s3["values"])[-2:]))
    # D4's store code with the file outside its 78-file manifest
    import gm_store_smoke as GS
    from tools.gm_live import store as ST
    if not GS._have_cache():
        check("K5 D4 store accepts rates/ SKIP (no frozen inputs)", True)
        return
    st4 = os.path.join(tmp, "st4")
    with contextlib.redirect_stdout(io.StringIO()):
        ST.seed(GS.CACHE, st4, "2026-12-22 seed")
    subprocess.run(["git", "init", "-q", "-b", "gm-price-store", st4], check=True)
    subprocess.run(["git", "-C", st4, "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A"], check=True)
    subprocess.run(["git", "-C", st4, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "seed"],
                   check=True)
    bare = os.path.join(tmp, "st4_remote.git")
    subprocess.run(["git", "clone", "-q", "--bare", st4, bare], check=True)
    subprocess.run(["git", "-C", st4, "remote", "add", "origin", bare], check=True)
    head = subprocess.run(["git", "-C", st4, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    D6.append(st4, rows)
    ok_load = len(ST.load(st4)) == 78 and ST.verify(st4)["files"] == 78
    ok, txt, now = ST.push(st4, head, message="t")
    files = subprocess.run(["git", "-C", bare, "ls-tree", "-r", "--name-only", "gm-price-store"], capture_output=True,
                           text=True).stdout.split()
    check("K5 D4's store code accepts %s outside its 78-file manifest (load / verify pass) and `store push` commits it "
          "with the 78 files -> the file goes on branch gm-price-store" % D6.STORE_FILE,
          ok_load and ok and D6.STORE_FILE in files and len([f for f in files if f.startswith("Y_")]) == 78, txt)


# =====================================================================================================================
# K6 per-month fallback, K7 splice
# =====================================================================================================================
def k6(check):
    grid = pd.period_range("2025-06", "2027-03", freq="M")

    def stub(last=None, holes=()):
        s = pd.Series(3.7, index=grid)
        if last is not None:
            s = s.where(grid <= pd.Period(last, "M"))
        for h in holes:
            s[pd.Period(h, "M")] = np.nan
        return types.SimpleNamespace(rate3m=lambda cc, s=s: s.copy())
    cases = [(stub(), [], None), (stub("2027-01"), [("2027-02", None)], "2027-02"),
             (stub("2026-05"), [("2026-10", None)], "2026-10"), (stub(None, holes=list(grid.astype(str))),
                                                                 [("2026-10", None)], "2026-10"),
             (stub(None, ("2026-11",)), [("2026-11", "2026-11")], None),
             (stub("2027-02", ("2026-12", "2027-01")), [("2026-12", "2027-01"), ("2027-03", None)], "2027-03")]
    got = [(D6.uk_gaps(P), RT.uk_stop_month(P)) for P, _g, _m in cases]
    check("K6 uk_gaps: none; trailing gaps start where uk_stop_month starts (never before 2026-10); interior gaps as "
          "runs (rates.uk_stop_month sees only a trailing gap)",
          all(g == want and (m == sm or g[-1][1] is not None or g[-1][0] == sm) and
              (not g or g[-1][1] is not None or g[-1][0] == sm) for (g, sm), (_P, want, m) in zip(got, cases)), got)
    from gm import book as B
    from gm import config as CF
    from gm import vol as VM
    orig = VM.estimate
    R, D, S = D2S.scenario()
    ok_tr, ok_in = True, True
    for name in ("BASE", "A1_INCUMBENT"):
        cfg = getattr(CF, name)
        a = B.run(R, cfg=cfg, daily=D, S=S)
        with RT.uk_fallback({"VM": VM}, "2005-01"):
            b = B.run(R, cfg=cfg, daily=D, S=S)
        with D6.uk_fallback_months({"VM": VM}, [("2005-01", None)]):
            c = B.run(R, cfg=cfg, daily=D, S=S)
        ok_tr = ok_tr and b["pos"].equals(c["pos"]) and b["net"].equals(c["net"])
        with D6.uk_fallback_months({"VM": VM}, [("2003-03", "2003-05"), ("2007-11", "2007-11")]):
            e = B.run(R, cfg=cfg, daily=D, S=S)
        hole = [pd.Period(m, "M") for m in ("2003-03", "2003-04", "2003-05", "2007-11")]
        uk = list(RT.UK_MARKETS)
        pa, pe = a["pos"], e["pos"]
        p0 = pd.Period("2003-03", "M")
        zero = float(pe.loc[hole, uk].abs().sum().sum()) == 0.0 and float(pa.loc[hole, uk].abs().sum().sum()) > 0
        before = pa.loc[pa.index < p0].fillna(0).equals(pe.loc[pe.index < p0].fillna(0))
        back = [m for m in ("2003-06", "2005-06", "2007-10", "2007-12", "2010-06")]
        again = all(float(pe.loc[pd.Period(m, "M"), uk].abs().sum()) > 0 for m in back)
        others = float(pe.loc[hole, [c_ for c_ in pe.columns if c_ not in uk]].abs().sum().sum()) > 0
        v0 = VM.estimate(R, cfg, daily=D)
        with D6.uk_fallback_months({"VM": VM}, [("2003-03", "2003-05"), ("2007-11", "2007-11")]):
            v1 = VM.estimate(R, cfg, daily=D)
        dif = (v0.fillna(-1) != v1.fillna(-1))
        cells = sorted((str(i), c_) for i in dif.index for c_ in dif.columns if dif.at[i, c_])
        want = sorted((str(h), c_) for h in hole for c_ in uk if pd.notna(v0.at[h, c_]))
        ok_in = ok_in and zero and before and again and others and cells == want and len(want) == 12
    check("K6 trailing gap (synthetic books BASE and A1_INCUMBENT): per-month fallback = rates.uk_fallback exactly "
          "(positions and net returns identical)", ok_tr)
    check("K6 interior gaps (2003-03..2003-05, 2007-11): the volatility is masked at exactly those 4 months x 3 UK "
          "markets; the three hold no position at those months (they did without it) and hold again after each gap; "
          "every position before the first gap identical; other markets still hold (later months follow the engine's "
          "own rules: the book's scaler sees the changed returns)", ok_in)
    check("K6 gm.vol.estimate restored on exit; no gap changes nothing", VM.estimate is orig and
          D6.uk_fallback_months({"VM": VM}, []).__enter__() == [] and VM.estimate is orig)


def k7(check):
    grid = pd.period_range("2025-06", "2027-03", freq="M")
    carried = pd.Series(4.0, index=grid).where(grid <= pd.Period("2027-01", "M"))
    P = types.SimpleNamespace(rate3m=lambda cc: (carried.copy() if cc == "GB" else pd.Series(2.0, index=grid)))
    orig = P.rate3m
    state = {"M": "2026-12", "values": {"2026-10": 3.1, "2026-11": 3.2, "2026-12": 3.3, "2027-02": 3.5}}
    with D6.spliced_gb({"P": P}, state) as used:
        r = P.rate3m("GB")
        us = P.rate3m("US")
    want = carried.copy()
    want[pd.Period("2026-12", "M")] = 3.3
    want[pd.Period("2027-02", "M")] = 3.5
    check("K7 splice: rate months >= M take the D6 value (2026-12, 2027-02); before M the engine's own (2026-10, 2026-11 "
          "stay carried); 2027-01 without a D6 value keeps the carried value, 2027-03 has none; other countries and "
          "the module attribute restored", r.equals(want) and used == ["2026-12", "2027-02"] and
          (us == 2.0).all() and P.rate3m is orig, (r.tail(6).tolist(), used))


# =====================================================================================================================
# K8 D5 (g)
# =====================================================================================================================
def k8(check):
    from tools.gm_live import sources as SRC
    days = _days()
    st = {"M": "2026-11", "dates": [dt.date(2026, 10, 30), dt.date(2026, 11, 30), dt.date(2026, 12, 31)]}
    s = D6.d5_series(st)
    months = [pd.Period(m, "M") for m in ("2026-10", "2026-11", "2026-12")]
    ev = SRC.evaluate([s], days, "2027-01-03", months)
    states = {t: ev["rows"][0]["states"][t]["state"] for t in ev["months"]}
    check("K8 D5 (g): out of scope for t - 1 < M (t = 2026-10, 2026-11 with M = 2026-11); 2026-12 EARLY (data to "
          "2026-12-31, needs f(2027-01) = 2027-01-04); markets fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse; not on the dead "
          "list", states == {"2026-10": "out of scope", "2026-11": "out of scope", "2026-12": "early"} and
          s.markets == ("bd_gb_10y", "eq_gb_ftse", "fx_gbp", "st_gb_5y") and s.dead is None and s.group == "boe", states)
    st2 = dict(st, dates=st["dates"] + [dt.date(2027, 1, 4)])
    ev2 = SRC.evaluate([D6.d5_series(st2)], days, "2027-01-05", months)
    check("K8 D5 (g): COMPLETE once an observation on or after f(t + 1) is held",
          ev2["rows"][0]["states"]["2026-12"]["state"] == "complete")
    idx = pd.period_range("2026-09", "2026-12", freq="M")
    pos = {ln: pd.DataFrame({"fx_gbp": [0.1] * 4, "eq_us_spx": [0.2] * 4}, index=idx) for ln in
           ("book", "base", "trend", "carry", "econ", "value")}
    pos["value"]["fx_gbp"] = 0.0
    res = {"runs": {k: {"pos": v} for k, v in pos.items()}, "card": {"pos": {}, "held": {"card 4 R1": pd.Series(
        dtype=bool)}}}
    mp = SRC.line_reasons(res, ev, ["book", "base", "trend", "carry", "econ", "value", "c2r1"])
    want = {("2026-12", ln) for ln in ("book", "base", "trend", "carry", "econ")}
    check("K8 D5 (g): every line that held a UK market into 2026-12 is held with D5's registered reason naming the "
          "series; a line that did not hold them (value, card 2 R1) is not",
          set(mp) == want and all(v.startswith(SRC.REASON_OPEN + "2026-12") and D6.D5_NAME in v for v in mp.values()),
          mp)
    fl = SRC.health_flags(ev, pd.Period("2026-12", "M"), mp, {"book": "Macro book"})
    check("K8 D5 (g): the early_source flag names the Bank of England's daily OIS rates",
          fl and "Bank of England's daily OIS" in fl[0]["text"], fl)
    # without (g): the same series list evaluates as before (no 'first_t' attribute anywhere)
    s0 = SRC.Series("x", "fed", ["x.csv"], ["fx_gbp"], "x", lambda: pd.DatetimeIndex(["2026-12-31"]))
    ev0 = SRC.evaluate([s0], days, "2027-01-03", months)
    check("K8 a series without first_t is evaluated as before (2026-10, 2026-11 complete, 2026-12 early)",
          [ev0["rows"][0]["states"][t]["state"] for t in ev0["months"]] == ["complete", "complete", "early"])


# =====================================================================================================================
# K9 workflows, K10 flag and report
# =====================================================================================================================
def strip_d6(txt):
    out = []
    for ln in txt.splitlines(keepends=True):
        s = ln.rstrip("\n")
        if s.startswith("# D6") or s.rstrip().endswith("# D6"):
            continue
        out.append(ln)
    t = "".join(out)
    for a in (" --d6 --d6-latest prev_latest.json", " --d6 ", " d6_report.txt d6_append.csv",
              " live_out/d6_report.txt live_out/d6_append.csv", " live_out/d6_report.txt live_out/d6_would_store.csv"):
        t = t.replace(a, " " if a == " --d6 " else "")
    return t


def k9(check):
    wf = {k: sha(os.path.join(ROOT, k)) for k in WF_SHA}
    # entry item 11 (e), 2026-12-28: for the dry run the .d6 draft of gm_live_d4_dry.yml replaced the live copy
    dry_live = ".github/workflows/gm_live_d4_dry.yml"
    dry_draft = sha(os.path.join(ROOT, "tools", "gm_live", "workflows", "gm_live_d4_dry.yml.d6"))
    exp = dict(WF_SHA, **{dry_live: dry_draft})
    check("K9 the three copies of gm_live.yml and of gm_week.yml are unchanged by the D6 build (sha256 of 2026-12-22); "
          "gm_live_d4_dry.yml = its .d6 draft byte for byte (dry run of item 11 (e))", wf == exp,
          {k: v[:12] for k, v in wf.items() if v != exp[k]})
    pairs = (("gm_live.yml.d6", ".github/workflows/gm_live.yml"), ("gm_week.yml.d6", ".github/workflows/gm_week.yml"),
             ("gm_live_d4_dry.yml.d6", ".github/workflows/gm_live_d4_dry.yml"))
    res = []
    for d, live in pairs:
        a = strip_d6(open(os.path.join(ROOT, "tools", "gm_live", "workflows", d)).read())
        res.append(a == strip_d6(open(os.path.join(ROOT, live)).read()))
    check("K9 the .d6 drafts without their D6 lines and flags = the live files without theirs (gm_live, gm_week, "
          "gm_live_d4_dry; a live file that carries no D6 line is compared as it stands)",
          all(res), res)
    dr = open(os.path.join(ROOT, "tools", "gm_live", "workflows", "gm_live.yml.d6")).read()
    i_app = dr.index("python -m tools.gm_live.d6 append store")
    i_ver = dr.index("python -m tools.gm_live.d6 verify store --prev store_prev")
    i_push = dr.index("python -m tools.gm_live.store push store")
    i_led = dr.index("- name: Record (branch gm-live-record")
    i_fetch = dr.index("python -m tools.gm_live.d6 fetch cache/macro/raw")
    i_run = dr.index("python -m tools.gm_live.record live_out")
    check("K9 gm_live draft: fetch before the run (continue-on-error); D6 append and verify before the store push, the "
          "store push before the ledgers; the run carries --store --d5 --d6",
          i_fetch < i_run < i_app < i_ver < i_push < i_led and "--store store --d5 --d6 --d6-latest" in dr)
    dry = open(os.path.join(ROOT, "tools", "gm_live", "workflows", "gm_live_d4_dry.yml.d6")).read()
    pushes = [ln.strip() for ln in dry.splitlines() if "git push" in ln]
    check("K9 dry-run draft: --dry-run with --d6; the only push is to gm-live-dry (never gm-live-record, gm-price-store "
          "or the site)", "--d6 --d6-latest prev_latest.json --run-id" in dry and "--dry-run" in dry and
          pushes == ['git push -q -f "$REPO_URL" gm-live-dry'] and "gm_site" not in dry, pushes)
    a = open(os.path.join(ROOT, ".github", "workflows", "gm_d2_check.yml")).read()
    b = open(os.path.join(ROOT, "tools", "gm_d2_check", "gm_d2_check.yml")).read()
    import yaml
    y = yaml.safe_load(a)
    on = y.get("on", y.get(True))
    check("K9 gm_d2_check.yml: two identical copies; started by hand only (no push trigger); the reference from the pin "
          "branch macro-data-pin-264d0a2, never macro-data", a == b and list(on) == ["workflow_dispatch"] and
          "--branch macro-data-pin-264d0a2" in a and "--branch macro-data " not in a, list(on))


def k10(check):
    fx = D6.Fetch()
    fx.months = {"2026-11": (dt.date(2026, 11, 30), 3.2, "w", "archive")}
    st = {"M": "2026-12", "how": "fixed at switch-on (SPLICE_M)", "decision_read": "2026-11", "guard":
          {"present": 4, "differ": [("2026-05", 3.0, 3.1)] * 3, "unreadable": True}, "fetch": fx,
          "latest_settled": "2026-11", "store": {}, "settled": ["2026-11"], "rows": [], "values": {"2026-12": 3.3}}
    f = D6.gb_flag(st, [("2027-02", "2027-02"), ("2027-04", None)], pd.Period("2027-05", "M"), "2027-05")
    check("K10 gb_rate flag (item 9 (h)): source and M, latest settled month, months under the fallback (an interior "
          "month and a trailing run up to the decision month), unreadable fetch; level on",
          f["level"] == "on" and "from 2026-12 on" in f["text"] and "Latest settled month: 2026-11" in f["text"] and
          "2027-02, 2027-04, 2027-05" in f["text"] and "UNREADABLE" in f["text"] and "Bank of England" in f["text"], f)
    L = D6.report_lines(st, [("2027-02", "2027-02")], ["2026-12"], pd.Period("2027-01", "M"))
    check("K10 report: M and how, settled months, months to store, spliced months, fallback months, the markets and "
          "signals moved (item 9 (g))", any("M = 2026-12" in x for x in L) and any("eq_gb_ftse" in x and
                                                                                 "monetary theme" in x for x in L)
          and any("2026-12 3.3" in x for x in L))


# =====================================================================================================================
# R1-R3 record runs
# =====================================================================================================================
def _mask(path):
    import re
    b = open(path, "rb").read()
    if path.endswith(".gz"):
        import gzip
        b = gzip.decompress(b)
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        return b
    t = re.sub(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", "<time>", t)
    return t


def _tree(d):
    out = {}
    for dp, dn, fs in os.walk(d):
        dn[:] = sorted(x for x in dn if x != ".git")
        for f in fs:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, d)] = _mask(p)
    return out


def _base_tools(tree):
    """risk2 live build: the record's tool strings of this tree read back to those of BASE_COMMIT (the line 'risk2'
    raised the last number of each: gm_live-2.3.1 / 2.4.2-d4 / 2.5.3-d4 / 2.6.2-d4), gm_sources-1.0.4 and the D5
    running count 14 (referee M9); nothing else is changed."""
    import re
    from tools.gm_live import record as RC
    src = subprocess.run(["git", "-C", ROOT, "show", BASE_COMMIT + ":tools/gm_live/record.py"], capture_output=True,
                         text=True).stdout
    pairs = []
    for k in ("D6_VERSION", "D5_VERSION", "D4_VERSION", "VERSION"):
        m = re.search(r'^%s = "([^"]+)"' % k, src, re.M)
        if m and getattr(RC, k, None) and getattr(RC, k) != m.group(1):
            pairs.append((getattr(RC, k), m.group(1)))
    from tools.gm_live import sources as SRC                    # D5 item 6's list grew by 'risk2': gm_sources-1.0.3
    ssrc = subprocess.run(["git", "-C", ROOT, "show", BASE_COMMIT + ":tools/gm_live/sources.py"], capture_output=True,
                          text=True).stdout
    m = re.search(r'^VERSION = "([^"]+)"', ssrc, re.M)
    if m and SRC.VERSION != m.group(1):
        pairs.append((SRC.VERSION, m.group(1)))
    m = re.search(r'^RUNNING_COUNT = (\d+)', ssrc, re.M)              # referee REFEREE_RISK2_LIVE.md M9: 12 -> 14
    if m and SRC.RUNNING_COUNT != int(m.group(1)):
        pairs.append(("made after a result: %d" % SRC.RUNNING_COUNT, "made after a result: %s" % m.group(1)))
    out = {}
    for n, t in tree.items():
        if isinstance(t, str):
            for a, b in pairs:
                t = t.replace(a, b)
        out[n] = t
    return out


def _sub(cwd, argv, log, splice="keep"):
    """record.py in a subprocess; splice (unless "keep") = a test value of d6.SPLICE_M set in-process, None included
    (code check M3: a non-dry --d6 run needs it; the repo's constant is not changed by the tests)."""
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    cmd = [sys.executable, "-m", "tools.gm_live.record"] if splice == "keep" else [
        sys.executable, "-c", "import sys; import tools.gm_live.d6 as D; D.SPLICE_M = %r; "
        "from tools.gm_live import record as R; raise SystemExit(R.main(sys.argv[1:]))" % splice]
    r = subprocess.run(cmd + argv, cwd=cwd, capture_output=True, text=True, env=env)
    open(log, "w").write(r.stdout + "\n" + r.stderr)
    return r.returncode, r.stdout


def boe_world(raw, months_to="2026-11", daily_to="2026-12-10"):
    """Invented Bank of England zips in RAW/research/boe_yc: month-end values 2016-01..months_to, daily values in
    December 2026 to daily_to (NOT the Bank's data)."""
    cand = {m: 0.4 + (i % 50) / 16.0 for i, m in enumerate(D6.month_range("2016-01", months_to))}
    daily = [(d.date(), 3.9 - 0.001 * k) for k, d in enumerate(pd.bdate_range("2026-12-01", daily_to))]
    arch, latest = boe_zips(cand, daily)
    d = os.path.join(raw, *D6.FETCH_SUB)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, D6.ARCHIVE_FILE), "wb").write(arch)
    open(os.path.join(d, D6.LATEST_FILE), "wb").write(latest)
    return cand


def record_runs(check, tmp):
    import gm_store_smoke as GS
    from tools.gm_live import store as ST
    card = GS._card_files() if GS._have_cache() else None
    have_base = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", BASE_COMMIT + "^{commit}"]).returncode == 0
    if card is None or not have_base:
        for k in ("R1", "R2", "R3", "R4"):
            check("%s SKIP (frozen inputs, card files of 264d0a2 or the base commit not available)" % k, True)
        return
    import time
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        st0 = os.path.join(tmp, "rstore0")
        ST.seed(GS.CACHE, st0, "2026-12-22 seed")
        world = GS.real_world(os.path.join(tmp, "rworld"), card)
    boe_world(world)
    wt = os.path.join(tmp, "base_worktree")
    subprocess.run(["git", "-C", ROOT, "worktree", "add", "-q", "--detach", wt, BASE_COMMIT], check=True,
                   capture_output=True)
    try:
        common = ["--today", "2026-12-11", "--run-id", "t", "--d5"]
        # risk2 live build (gm/CHANGES.md risk2 entry item 9): the base commit has no line 'risk2', so the new runs of R1,
        # R2 and R4 leave it out (--no-risk2; its own identity test is tests/gm_record_risk_identity.py --risk2) and the tool
        # strings, whose last number the line raised, are read back to the base commit's before the comparison
        n2 = ["--no-risk2"]
        outs = {}
        for tag, cwd in (("old", wt), ("new", ROOT)):
            raw = GS._copy(world, os.path.join(tmp, "raw_" + tag))
            st = GS._copy(st0, os.path.join(tmp, "st_" + tag))
            out = os.path.join(tmp, "out_" + tag)
            rc, _txt = _sub(cwd, [out, "--raw", raw, "--store", st] + common + (n2 if tag == "new" else []),
                            os.path.join(tmp, tag + ".log"))
            outs[tag] = (rc, out, raw, st)
        ta, tb = _tree(outs["old"][1]), _base_tools(_tree(outs["new"][1]))
        diff = sorted(k for k in set(ta) | set(tb) if ta.get(k) != tb.get(k))
        rta, rtb = _tree(outs["old"][2]), _tree(outs["new"][2])
        rdiff = sorted(k for k in set(rta) | set(rtb) if rta.get(k) != rtb.get(k))
        print("    R1: %.0f s | exit %s / %s | files %d / %d | differing %s | raw folders differing %s" % (
            time.time() - t0, outs["old"][0], outs["new"][0], len(ta), len(tb), diff[:5], rdiff[:5]))
        check("R1 --d6 OFF: record.py --store --d5 with the code before the D6 build and with this build on the same "
              "world: every output file identical apart from the run time (%d files), the rebuilt raw folder too" %
              len(ta), outs["old"][0] == 0 and outs["new"][0] == 0 and not diff and not rdiff and len(ta) > 5 and
              "returns.csv" in ta, diff[:10])
        # R2: --d6 on the ledger R1 wrote (published decision 2026-11 -> M = 2026-12)
        led = outs["new"][1]
        lj = os.path.join(tmp, "prev_latest.json")
        shutil.copy(os.path.join(led, "latest.json"), lj)
        raw = GS._copy(world, os.path.join(tmp, "raw_d6"))
        st = GS._copy(st0, os.path.join(tmp, "st_d6"))
        out = os.path.join(tmp, "out_d6")
        os.makedirs(out)
        rc, txt = _sub(ROOT, [out, "--raw", raw, "--store", st, "--ledger", os.path.join(led, "ledger.csv.gz"),
                              "--returns", os.path.join(led, "returns.csv"), "--lines", os.path.join(led, "lines.json"),
                              "--d6", "--d6-latest", lj] + common + n2, os.path.join(tmp, "d6.log"), splice="2026-12")
        rows_old = open(os.path.join(led, "returns.csv")).read()
        rows_new = open(os.path.join(out, "returns.csv")).read() if os.path.exists(os.path.join(out, "returns.csv")) \
            else ""
        led_same = _mask(os.path.join(led, "ledger.csv.gz")) == _mask(os.path.join(out, "ledger.csv.gz")) if \
            os.path.exists(os.path.join(out, "ledger.csv.gz")) else False
        rep = open(os.path.join(out, "d6_report.txt")).read() if os.path.exists(os.path.join(out, "d6_report.txt")) \
            else ""
        app = open(os.path.join(out, "d6_append.csv")).read().splitlines() if os.path.exists(
            os.path.join(out, "d6_append.csv")) else []
        status = open(os.path.join(out, "status.md")).read() if os.path.exists(os.path.join(out, "status.md")) else ""
        hl = json.load(open(os.path.join(out, "health.json"))) if os.path.exists(os.path.join(out, "health.json")) else {}
        gb = [f for f in hl.get("flags", []) if f["id"] == "gb_rate"]
        print("    R2: %.0f s | exit %s | %s" % (time.time() - t0, rc, [ln for ln in txt.splitlines() if
                                                                    ln.startswith("D6 UK")][:1]))
        check("R2 --d6 ON, M = 2026-12 fixed in-process (SPLICE_M as the switch-on commit would set it from the "
              "published decision 2026-11; code check M3): no returns row added or restated, the positions ledger "
              "unchanged (no published row restated)",
              rc == 0 and rows_new == rows_old and led_same and "M = 2026-12 (fixed at switch-on" in rep,
              (rc, len(rows_old), len(rows_new), led_same))
        check("R2 D6 report and store list: settled months 2026-02..2026-11 to store (2026-12 unsettled: daily data to "
              "2026-12-10), the D5 table holds series (g) out of scope for 2026-10 and 2026-11, gb_rate flag from D6",
              [ln.split(",")[0] for ln in app[1:]] == D6.month_range("2026-02", "2026-11") and
              "boe_ois3m | rates/boe_ois3m_GB.csv" in status and "OUT OF SCOPE | OUT OF SCOPE" in status and
              len(gb) == 1 and "data entry D6" in gb[0]["text"], (app[:3], gb))
        raw = GS._copy(world, os.path.join(tmp, "raw_dry"))
        st = GS._copy(st0, os.path.join(tmp, "st_dry"))
        sb = GS.tree_sha(st)
        outd = os.path.join(tmp, "out_dry")
        rc, txt = _sub(ROOT, [outd, "--raw", raw, "--store", st, "--ledger", os.path.join(led, "ledger.csv.gz"),
                              "--returns", os.path.join(led, "returns.csv"), "--d6", "--d6-latest", lj, "--dry-run"] +
                       common + n2, os.path.join(tmp, "dry.log"), splice=None)
        would = open(os.path.join(outd, "d6_would_store.csv")).read().splitlines() if os.path.exists(
            os.path.join(outd, "d6_would_store.csv")) else []
        repd = open(os.path.join(outd, "d6_report.txt")).read() if os.path.exists(os.path.join(outd, "d6_report.txt")) \
            else ""
        check("R2 --d6 --dry-run with SPLICE_M unset (the dry run of item 11 (e)): still runs, M = 2026-12 provisional "
              "from --d6-latest (code check M3)", rc == 0 and "M = 2026-12 (provisional" in repd, (rc, repd[:200]))
        check("R2 --d6 --dry-run: writes no ledger, no returns file, no d6_append.csv, the store untouched; lists the "
              "months it would store", rc == 0 and not os.path.exists(os.path.join(outd, "returns.csv")) and
              not os.path.exists(os.path.join(outd, "ledger.csv.gz")) and
              not os.path.exists(os.path.join(outd, "d6_append.csv")) and GS.tree_sha(st) == sb and
              [ln.split(",")[0] for ln in would[1:]] == D6.month_range("2026-02", "2026-11"), (rc, would[:2]))
        # R2 (weekly): week.py --store --d6 reads the same, never appends
        from tools.gm_live import week as WK
        raw = GS._copy(world, os.path.join(tmp, "raw_wk"))
        st = GS._copy(st0, os.path.join(tmp, "st_wk"))
        sb = GS.tree_sha(st)
        wo = os.path.join(tmp, "out_wk")
        sm0, D6.SPLICE_M = D6.SPLICE_M, "2026-12"                # code check M3: week.py --d6 needs SPLICE_M
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                rcw = WK.main([wo, "--raw", raw, "--store", st, "--fresh-dir", os.path.join(tmp, "wk_fresh"), "--d6",
                               "--d6-latest", lj, "--today", "2026-12-11"])
        finally:
            D6.SPLICE_M = sm0
        wj = json.load(open(os.path.join(wo, "week.json"))) if os.path.exists(os.path.join(wo, "week.json")) else {}
        check("R2 week.py --store --d6: runs (tool %s), reads M = 2026-12 and the months spliced, never writes the store"
              % WK.D6_VERSION, rcw == 0 and wj.get("tool") == WK.D6_VERSION and wj.get("d6", {}).get("M") == "2026-12"
              and wj["d6"]["used"] == ["2026-12"] and GS.tree_sha(st) == sb, (rcw, wj.get("d6")))
        # R3: the splice reaches the engine (test-only state, M = 2026-10; never possible through resolve_m)
        from tools.gm_live import live as L
        from tools.gm_live import record as RC
        raw = GS._copy(world, os.path.join(tmp, "raw_r3"))
        with contextlib.redirect_stdout(io.StringIO()):
            M = L.setup(raw)
            from gm import daily as DLm
            from gm import execution as EX
            days = EX.nyse_days(seal=None, gspc=DLm.yahoo_daily("^GSPC"))
            s0 = D6.prepare(raw, os.path.join(tmp, "empty_store"), days, fixed="2026-12")
            s0 = dict(s0, M="2026-10")
            a_run, _rf, _a = RC.engine_lines(M, raw, None, risk=False)
            b_run, _rf2, _b = RC.engine_lines(M, raw, None, risk=False, d6=s0)
        Ra, Rb = a_run["R"], b_run["R"]
        p11, p10 = pd.Period("2026-11", "M"), pd.Period("2026-10", "M")
        moved = [k for k in ("fx_gbp", "eq_gb_ftse", "bd_gb_10y", "st_gb_5y") if k in Ra.columns and
                 abs(Ra.at[p11, k] - Rb.at[p11, k]) > 1e-12]
        before = Ra.loc[Ra.index <= p10].fillna(9e9).equals(Rb.loc[Rb.index <= p10].fillna(9e9))
        us = Ra["eq_us_spx"].fillna(9e9).equals(Rb["eq_us_spx"].fillna(9e9))
        print("    R3: %.0f s | moved in 2026-11: %s | spliced %s" % (time.time() - t0, moved, b_run["d6_used"][:3]))
        check("R3 the splice reaches the engine (test state M = 2026-10): the 2026-11 excess returns of the four GB-rate "
              "markets move, every earlier month of every market is identical, the US stock market identical",
              set(moved) == {"fx_gbp", "eq_gb_ftse", "bd_gb_10y", "st_gb_5y"} and before and us and
              b_run["d6_used"][:2] == ["2026-10", "2026-11"], moved)
        # R4 (code check S4 / P14): a positions-gate FAIL with --d6 stores nothing (neither append list written)
        rawf = GS.real_world(os.path.join(tmp, "raw_gfail"), card, fail=True)
        boe_world(rawf)
        stf = GS._copy(st0, os.path.join(tmp, "st_gfail"))
        sbf = GS.tree_sha(stf)
        outf = os.path.join(tmp, "out_gfail")
        rc, txt = _sub(ROOT, [outf, "--raw", rawf, "--store", stf, "--d6", "--d6-latest", lj, "--no-risk"] + common + n2,
                       os.path.join(tmp, "gfail.log"), splice="2026-12")
        stf_txt = open(os.path.join(outf, "status.md")).read() if os.path.exists(os.path.join(outf, "status.md")) else ""
        print("    R4: %.0f s | exit %s | d4_append %s | d6_append %s" % (
            time.time() - t0, rc, os.path.exists(os.path.join(outf, "d4_append.csv")),
            os.path.exists(os.path.join(outf, "d6_append.csv"))))
        check("R4 (code check S4 / P14) record.py --store --d5 --d6 on a positions-gate FAIL world: ends FAIL - nothing "
              "written, neither d4_append.csv nor d6_append.csv, the store untouched",
              rc == 0 and "## Result: FAIL - nothing written" in stf_txt and
              not os.path.exists(os.path.join(outf, "d4_append.csv")) and
              not os.path.exists(os.path.join(outf, "d6_append.csv")) and GS.tree_sha(stf) == sbf and
              os.path.exists(os.path.join(outf, "d6_report.txt")), (rc, stf_txt[:200]))
    finally:
        subprocess.run(["git", "-C", ROOT, "worktree", "remove", "--force", wt], capture_output=True)


def k11(check, tmp):
    from tools.gm_live import record as RC
    from tools.gm_live import week as WK
    bad = []
    for argv in (["o", "--d6"], ["o", "--d6", "--store", "s"], ["o", "--d6", "--d5"]):
        try:
            RC.run(RC.parse_args([os.path.join(tmp, "k11")] + argv[1:]))
            bad.append(argv)
        except ValueError as e:
            if "--d6 is for runs with --store and --d5" not in str(e) and "--d5 is for runs with --store" not in str(e):
                bad.append(argv)
    a = WK.parse_args(["o"])
    check("K11 record.py --d6 refuses to run without both --store and --d5 (before anything is read); week.py and "
          "record.py without --d6 parse as before (d6 False, d6_latest None)", not bad and a.d6 is False and
          a.d6_latest is None and RC.parse_args(["o"]).d6 is False, bad)


# =====================================================================================================================
# K12 code check CHECK_D6_CODE.md: M1-M3, S1-S6 (each fails on the code before the corrections)
# =====================================================================================================================
def _rezip(xlsx, mode):
    """An .xlsx with one part broken: 'cut' = every worksheet XML cut in half; 'noworkbook' = xl/workbook.xml left out."""
    zi = zipfile.ZipFile(io.BytesIO(xlsx))
    buf = io.BytesIO()
    zo = zipfile.ZipFile(buf, "w")
    for n in zi.namelist():
        b = zi.read(n)
        if mode == "cut" and n.startswith("xl/worksheets/"):
            b = b[:len(b) // 2]
        if mode == "noworkbook" and n == "xl/workbook.xml":
            continue
        zo.writestr(n, b)
    zo.close()
    return buf.getvalue()


def _broken_arch(arch, mode, name="OIS month end data_2016 to 2024.xlsx"):
    zi = zipfile.ZipFile(io.BytesIO(arch))
    files = {n: zi.read(n) for n in zi.namelist()}
    files[name] = _rezip(files[name], mode)
    return D2S.make_zip(files)


def _prior(root, folder, cls=None, commit="old1", outcome="success", check=None, raw=None):
    d = os.path.join(root, folder)
    os.makedirs(d, exist_ok=True)
    if raw is not None:
        open(os.path.join(d, "result.json"), "w").write(raw)
    elif cls is not None:
        json.dump({"classification": cls, "commit": commit, "check": check}, open(os.path.join(d, "result.json"), "w"))
    open(os.path.join(d, "commit.txt"), "w").write(commit + "\n")
    open(os.path.join(d, "check_outcome.txt"), "w").write(outcome + "\n")


def _wf_steps():
    import yaml
    y = yaml.safe_load(open(os.path.join(ROOT, ".github", "workflows", "gm_d2_check.yml")))
    return {s["name"].split(" (")[0]: s for s in y["jobs"]["check"]["steps"] if "name" in s}


def _wf_sim(tmp, tag, bare, run_id, outcome="failure", status="# D6 check\n", cls="CODE FAULT: x"):
    """Runs the workflow's 'Earlier runs' and 'Result' scripts (bash -eo pipefail, as on the runner) against a local
    bare repository, with an invented check output in between. -> (rc earlier, rc result, prior/d6 listing)."""
    st = _wf_steps()
    sub = {"${{ github.run_id }}": run_id, "${{ github.run_attempt }}": "1", "${{ github.sha }}": "sha" + run_id,
           "${{ steps.check.outcome }}": outcome}
    work = os.path.join(tmp, "wf_" + tag)
    os.makedirs(work)
    env = dict(os.environ, REPO_URL=bare, GIT_TERMINAL_PROMPT="0")

    def sh(script):
        for a, b in sub.items():
            script = script.replace(a, b)
        return subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script], cwd=work, env=env,
                              capture_output=True, text=True).returncode
    rc1 = sh(st["Earlier runs"]["run"])
    listing = sorted(os.listdir(os.path.join(work, "prior", "d6"))) if os.path.isdir(os.path.join(work, "prior", "d6")) \
        else None
    if status is not None:
        os.makedirs(os.path.join(work, "d2_out"))
        open(os.path.join(work, "d2_out", "status.md"), "w").write(status)
        json.dump({"classification": cls}, open(os.path.join(work, "d2_out", "result.json"), "w"))
    rc2 = sh(st["Result"]["run"])
    return rc1, rc2, listing


def k12(check, tmp):
    from tools.gm_d2_check import d6_check as C
    from tools.gm_d2_check import d2_check as DC
    ref = ref_series()
    cand = dict({m: v + 0.05 for m, v in ref.items()}, **{m: 3.5 + 0.01 * i for i, m in
                                                           enumerate(D6.month_range("2026-02", "2026-11"))})
    daily = [(dt.date(2026, 12, 1), 3.4), (dt.date(2026, 12, 11), 3.45)]
    arch, latest = boe_zips(cand, daily)
    # M1: a workbook the Bank broke = a source failure; an exception of the repo's code stays a CODE FAULT
    res = []
    for mode in ("cut", "noworkbook"):
        rc, st, js, _o = _run_check(tmp, "m1_" + mode, getter_for(_broken_arch(arch, mode), latest), ref)
        res.append((mode, rc, js.get("classification")))
        ok = (rc == 0 and js["classification"].startswith(C.SOURCE_FAIL) and "## Verdict: NOT AVAILABLE" in st and
              "not readable as a workbook" in js["classification"])
        check("K12 M1 a workbook inside the zip that cannot be read (%s) -> source failure (not a code fault), exit 0, "
              "verdict NOT AVAILABLE" % ("worksheet XML cut in half: ParseError" if mode == "cut" else
                                         "no xl/workbook.xml: KeyError"), ok, (rc, js.get("classification")))
    for exc in (TypeError("bug"), KeyError("old_rule")):
        def bad(getter=None, _e=exc):
            raise _e
        rc, st, js, _o = _run_check(tmp, "m1_" + type(exc).__name__, getter_for(arch, latest), ref, patch=bad)
        check("K12 M1 a %s raised inside rates.boe_ois (the repo's code) stays a CODE FAULT, exit 1" % type(exc).__name__,
              rc == 1 and js["classification"].startswith(C.CODE_FAULT + ": exception " + type(exc).__name__),
              js.get("classification"))
    # M2 (c): the verdict stays in status.md when a fault comes after it
    o_check = RT.check

    def raise_check(*a, **k):
        raise RuntimeError("after the verdict")
    RT.check = raise_check
    try:
        rc, st, js, _o = _run_check(tmp, "m2c_check", getter_for(arch, latest), ref)
    finally:
        RT.check = o_check
    check("K12 M2 (c) an exception after the verdict was computed: CODE FAULT, exit 1, and status.md still carries the "
          "verdict line (## Verdict: PASS) with 'after the verdict was computed'",
          rc == 1 and "## Verdict: PASS" in st and "after the verdict was computed" in st and
          js["check"]["verdict"] == "PASS", st[:400])
    o_st = C.status_text

    def raise_st(res_):
        raise KeyError("status")
    C.status_text = raise_st
    try:
        rc, st, js, _o = _run_check(tmp, "m2c_status", getter_for(arch, latest), ref)
    finally:
        C.status_text = o_st
    check("K12 M2 (c) the status writer fails: CODE FAULT, exit 1, the fallback status.md still prints the verdict",
          rc == 1 and "## Verdict: PASS" in st and "while writing status.md" in st and
          "after the verdict was computed" in st, st[:400])
    # M2 (b): refusals before any download
    calls = []

    def counting(url, binary=False):
        calls.append(url)
        return getter_for(arch, latest)(url, binary)

    def run_b(tag, prior=None, attempt="1", commit="new2", in_actions=True, today_flag=False):
        out = os.path.join(tmp, "m2b_" + tag)
        rp = os.path.join(tmp, "m2b_ref.csv")
        RT.write_monthly(rp, ref)
        n0 = len(calls)
        with contextlib.redirect_stdout(io.StringIO()):
            rc = C.run(out, rp, dt.date(2026, 12, 15), getter=counting, ref_commit="264d0a2", run_id="t", commit=commit,
                       prior_dir=prior, run_attempt=attempt, in_actions=in_actions, today_flag=today_flag)
        st = open(os.path.join(out, "status.md")).read()
        js = json.load(open(os.path.join(out, "result.json")))
        return rc, st, js, len(calls) - n0
    pd_ = lambda t: os.path.join(tmp, "prior_" + t)   # noqa: E731
    os.makedirs(pd_("empty"))
    rc, st, js, n = run_b("ok_empty", pd_("empty"))
    check("K12 M2 (b) no earlier run (empty d6/ folder), attempt 1 on Actions: the run goes ahead (PASS), the run "
          "attempt printed beside the run id (S2)", rc == 0 and n == 2 and "## Verdict: PASS" in st and
          "(attempt 1)" in st and "Earlier runs of mode d6 on branch gm-d2-check (code check M2): none" in st, st[:300])
    cases = []
    rc, st, js, n = run_b("attempt2", pd_("empty"), attempt="2")
    cases.append(("GitHub re-run (attempt 2)", rc, n, js["classification"], "run attempt 2"))
    rc, st, js, n = run_b("noattempt", pd_("empty"), attempt=None)
    cases.append(("attempt unknown on Actions", rc, n, js["classification"], "run attempt is not known"))
    rc, st, js, n = run_b("noprior", None)
    cases.append(("--prior missing on Actions", rc, n, js["classification"], "were not given (--prior)"))
    for t, cls in (("done", "completed: the verdict stands (no code fault)"),
                   ("srcfail", C.SOURCE_FAIL + ": archive HTTPError 503")):
        _prior(pd_(t), "900_1", cls)
        rc, st, js, n = run_b(t, pd_(t))
        cases.append(("earlier run %s" % t, rc, n, js["classification"], "the one run is spent"))
    _prior(pd_("two"), "901_1", C.CODE_FAULT + ": exception X", commit="a")
    _prior(pd_("two"), "902_1", C.CODE_FAULT + ": exception Y", commit="b")
    rc, st, js, n = run_b("two", pd_("two"))
    cases.append(("two CODE FAULT runs", rc, n, js["classification"], "not judged"))
    _prior(pd_("same"), "903_1", C.CODE_FAULT + ": exception X", commit="new2")
    rc, st, js, n = run_b("same", pd_("same"))
    cases.append(("one CODE FAULT run, same commit", rc, n, js["classification"], "has the same commit"))
    _prior(pd_("nores"), "904_1", None, commit="new2", outcome="failure")
    rc, st, js, n = run_b("nores", pd_("nores"))
    cases.append(("folder without result.json (status.md not written = CODE FAULT), same commit", rc, n,
                  js["classification"], "has the same commit"))
    _prior(pd_("garbled"), "905_1", raw="{not json")
    rc, st, js, n = run_b("garbled", pd_("garbled"))
    cases.append(("unreadable earlier result.json", rc, n, js["classification"], "result.json unreadable"))
    rc, st, js, n = run_b("todayflag", pd_("empty"), today_flag=True)
    cases.append(("--today on Actions (S2)", rc, n, js["classification"], "--today was given on GitHub Actions"))
    bad = [c for c in cases if not (c[1] == 1 and c[2] == 0 and c[3].startswith(C.REFUSED + ": ") and c[4] in c[3])]
    check("K12 M2 (b) / S2 REFUSED before any download (exit 1, no verdict, nothing fetched): %s" % "; ".join(
        c[0] for c in cases), not bad and len(cases) == 10, bad)
    # allowed second run: one CODE FAULT run with another commit; its gate table printed beside this run's
    first = C.check_d6(dict(cand, **{"2026-12": 3.45}), ref, "2026-12")
    _prior(pd_("fixed"), "906_1", C.CODE_FAULT + ": exception X" + C.AFTER_VERDICT, commit="old1", check=first)
    _prior(pd_("fixed"), "907_1", C.REFUSED + ": run attempt 2", commit="old1")
    _prior(pd_("fixed"), "908_1", None, commit="old1", outcome="skipped")
    rc, st, js, n = run_b("fixed", pd_("fixed"))
    check("K12 M2 (b) one earlier CODE FAULT run with another commit (a REFUSED run and a run whose Check step never "
          "started are not runs): the second run goes ahead and prints the first run's table beside its own (same: yes)",
          rc == 0 and n == 2 and "## Verdict: PASS" in st and [p["folder"] for p in js["prior_runs"]] == ["906_1"] and
          "same table and verdict: yes" in st and "first run 906_1, verdict PASS" in st, (js["classification"], st[:300]))
    # S2 through d2_check's entry point: GITHUB_ACTIONS = true and --today -> REFUSED, nothing downloaded
    rp = os.path.join(tmp, "s2_ref.csv")
    RT.write_monthly(rp, ref)
    o_get = RT.get
    n0 = len(calls)
    RT.get = counting
    env0 = {k: os.environ.get(k) for k in ("GITHUB_ACTIONS", "GITHUB_RUN_ATTEMPT")}
    os.environ["GITHUB_ACTIONS"] = "true"
    os.environ["GITHUB_RUN_ATTEMPT"] = "1"
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rc = DC.main([os.path.join(tmp, "s2_main"), "--ref-gb", rp, "--today", "2026-12-15", "--mode", "d6",
                          "--prior", pd_("empty")])
    finally:
        RT.get = o_get
        for k, v in env0.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    js = json.load(open(os.path.join(tmp, "s2_main", "result.json")))
    check("K12 S2 d2_check.py mode d6 with --today on GitHub Actions: REFUSED, exit 1, nothing downloaded",
          rc == 1 and len(calls) == n0 and js["classification"].startswith(C.REFUSED) and "--today" in
          js["classification"], js.get("classification"))
    # S1: classification wording
    rc, st, js, _o = _run_check(tmp, "s1_latest", getter_for(arch, latest, fail=("latest",)), ref)
    check("K12 S1 (and S4 / P21) the latest file fails alone beside a computed verdict: 'completed: the verdict stands "
          "(no code fault); latest file not read: HTTPError 404'", rc == 0 and "## Verdict: PASS" in st and
          js["classification"] == "completed: the verdict stands (no code fault); latest file not read: HTTPError 404",
          js.get("classification"))
    nocol = {1: {1: "OIS spot curve"}, 4: {1: "maturity", 2: 1 / 12, 3: 2 / 12, 4: 0.5, 5: 1.0, 6: 2.0}}
    for k, (d, v) in enumerate(sorted((month_end(m), x) for m, x in cand.items() if m > "2024-12")):
        nocol[6 + k] = {1: float((d - RT.XL_EPOCH).days), 2: v, 3: v, 4: v, 5: v, 6: v}
    arch0 = _broken_arch(arch, "none")
    zi = zipfile.ZipFile(io.BytesIO(arch0))
    files = {n_: zi.read(n_) for n_ in zi.namelist()}
    files["OIS month end data_2025 to present.xlsx"] = D2S.make_xlsx([("3. spot, short end", nocol)])
    rc, st, js, _o = _run_check(tmp, "s1_zero", getter_for(D2S.make_zip(files), latest), ref)
    check("K12 S1 a workbook read with 0 days (no 3-month column) is named in the classification line",
          rc == 0 and "a workbook read with 0 days (archive OIS month end data_2025 to present.xlsx)" in
          js["classification"] and "FAIL (overlap incomplete" in st, js.get("classification"))
    # S3 and M2 (a): the workflow
    a = open(os.path.join(ROOT, ".github", "workflows", "gm_d2_check.yml")).read()
    st_ = _wf_steps()
    names = list(st_)
    res_ = st_["Result"]["run"]
    check("K12 M2 (a) / S3 gm_d2_check.yml: 'Earlier runs' (branch gm-d2-check, read only) before 'Check'; Check passes "
          "--prior prior/d6 and --run-attempt; Result appends (push without -f, folder d6/<run id>_<attempt>/, commit "
          "and Check outcome recorded); the reference commit must be the pin 264d0a2...",
          names.index("Earlier runs") < names.index("Check") < names.index("Result") and
          "--prior prior/d6 --run-attempt \"${{ github.run_attempt }}\"" in st_["Check"]["run"] and
          not [ln for ln in a.splitlines() if "git" in ln and "push" in ln and (" -f" in ln or "--force" in ln)] and
          "HEAD:gm-d2-check" in res_ and
          'res/d6/${{ github.run_id }}_${{ github.run_attempt }}' in res_ and "check_outcome.txt" in res_ and
          '[ "$(cat ref_commit.txt)" = 264d0a2cc2f74d02264b30a52d5e8f0950db9cca ]' in a and
          st_["Check"].get("id") == "check", names)
    # M2 (a) simulated on a local bare repository: two runs keep both folders and the earlier history
    bare = os.path.join(tmp, "d2remote.git")
    subprocess.run(["git", "init", "-q", "--bare", bare], check=True)
    seed = os.path.join(tmp, "d2seed")
    os.makedirs(seed)
    open(os.path.join(seed, "status.md"), "w").write("# run 4 (probe)\n")
    g = ["git", "-C", seed, "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", "-b", "gm-d2-check", seed], check=True)
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-q", "-m", "run 4"], check=True)
    subprocess.run(g + ["push", "-q", bare, "gm-d2-check"], check=True, capture_output=True)
    r1 = _wf_sim(tmp, "a", bare, "101", status="# first\n")
    r2 = _wf_sim(tmp, "b", bare, "102", status="# second\n", outcome="success", cls="completed: x")
    chk = os.path.join(tmp, "d2check_clone")
    subprocess.run(["git", "clone", "-q", "--branch", "gm-d2-check", bare, chk], check=True)
    log = subprocess.run(["git", "-C", chk, "log", "--format=%s"], capture_output=True, text=True).stdout.split("\n")
    ok = (r1[:2] == (0, 0) and r2[:2] == (0, 0) and r1[2] == [] and r2[2] == ["101_1"] and
          open(os.path.join(chk, "d6", "101_1", "status.md")).read() == "# first\n" and
          open(os.path.join(chk, "d6", "102_1", "status.md")).read() == "# second\n" and
          open(os.path.join(chk, "status.md")).read() == "# second\n" and
          open(os.path.join(chk, "d6", "101_1", "commit.txt")).read().strip() == "sha101" and
          open(os.path.join(chk, "d6", "102_1", "check_outcome.txt")).read().strip() == "success" and
          [x for x in log if x][-1] == "run 4" and len([x for x in log if x]) == 3)
    check("K12 M2 (a) the workflow's scripts on a local bare repository (bash -eo pipefail): the second run sees the "
          "first in prior/d6; both runs' folders and the earlier history stay on gm-d2-check (no force-push); top-level "
          "status.md = the latest run", ok, (r1, r2, log))
    bare2 = os.path.join(tmp, "d2remote_new.git")
    subprocess.run(["git", "init", "-q", "--bare", bare2], check=True)
    r3 = _wf_sim(tmp, "c", bare2, "103")
    has = subprocess.run(["git", "-C", bare2, "ls-tree", "-r", "--name-only", "gm-d2-check"], capture_output=True,
                         text=True).stdout.split()
    check("K12 M2 (a) without the branch the first run creates it (d6/103_1/ holds status.md, result.json, commit.txt, "
          "check_outcome.txt)", r3[:2] == (0, 0) and r3[2] == [] and "d6/103_1/result.json" in has and
          "d6/103_1/commit.txt" in has and "status.md" in has, (r3, has))
    # M3 / S5: a provisional M never reaches a real run; no decision published since switch-on
    from tools.gm_live import record as RC
    from tools.gm_live import week as WK
    lj = os.path.join(tmp, "m3_latest.json")
    json.dump({"decision_month": "2026-11", "tool": "gm_live-2.5.2-d4"}, open(lj, "w"))
    nowhere = os.path.join(tmp, "no_such_dir")
    sm0, D6.SPLICE_M = D6.SPLICE_M, None                         # the state before switch-on, whatever the constant
    msgs = []
    for fn, argv in ((RC, ["--store", nowhere, "--d5", "--d6", "--d6-latest", lj]),
                     (WK, ["--store", nowhere, "--d6", "--d6-latest", lj])):
        try:
            fn.run(fn.parse_args([os.path.join(tmp, "m3_out"), "--raw", nowhere] + argv))
            msgs.append("no refusal")
        except Exception as e:                                   # noqa: BLE001
            msgs.append("%s: %s" % (type(e).__name__, e))
    check("K12 M3 record.py --d6 without --dry-run and week.py --d6 refuse while SPLICE_M is unset (ValueError naming "
          "SPLICE_M, before anything is read)", all(m.startswith("ValueError") and "SPLICE_M" in m for m in msgs), msgs)
    out11 = os.path.join(tmp, "m3_main")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        rcm = RC.main([out11, "--raw", nowhere, "--store", nowhere, "--d5", "--d6", "--d6-latest", lj])
    stm = open(os.path.join(out11, "status.md")).read() if os.path.exists(os.path.join(out11, "status.md")) else ""
    check("K12 M3 the monthly run (record.py main) with --d6 and no SPLICE_M ends ERROR - nothing written (exit 2)",
          rcm == 2 and "ERROR - nothing written" in stm and "SPLICE_M" in stm and
          not os.path.exists(os.path.join(out11, "ledger.csv.gz")), stm[:300])
    D6.SPLICE_M = sm0
    g_ = []
    for js_, fixed, dry in (({"decision_month": "2026-12", "tool": "gm_live-2.5.2-d4"}, "2026-12", False),
                            ({"decision_month": "2027-01", "tool": "gm_live-2.5.2-d4"}, "2026-12", True),
                            ({"decision_month": "2026-12", "tool": "gm_live-2.6.1-d4"}, "2026-12", False),
                            ({"decision_month": "2027-03", "tool": "gm_live-2.6.7-d4"}, "2026-12", False),
                            ({"decision_month": "2026-11", "tool": "gm_live-2.5.2-d4"}, "2026-12", False),
                            ({"decision_month": "2026-11", "tool": "gm_live-2.5.2-d4"}, None, True),
                            ({"decision_month": "2026-11", "tool": "gm_live-2.5.2-d4"}, None, False)):
        json.dump(js_, open(lj, "w"))
        try:
            g_.append(D6.live_guard(lj, dry_run=dry, fixed=fixed))
        except D6.D6Error as e:
            g_.append("refused" + (" S5" if "check S5" in str(e) else " M3" if "SPLICE_M" in str(e) else ""))
    check("K12 S5 with SPLICE_M set, a --d6-latest naming a decision on or after SPLICE_M not written by a D6 run "
          "(gm_live-2.6.x-d4) is refused (dry run too); a D6 run's latest.json or an earlier decision passes; unset: "
          "the dry run passes, a real run is refused (M3)",
          g_ == ["refused S5", "refused S5", "2026-12", "2026-12", "2026-12", None, "refused M3"], g_)
    json.dump({"decision_month": "2026-12", "tool": "gm_live-2.5.2-d4"}, open(lj, "w"))
    sm0, D6.SPLICE_M = D6.SPLICE_M, "2026-12"
    try:
        try:
            RC.run(RC.parse_args([os.path.join(tmp, "s5_out"), "--raw", nowhere, "--store", nowhere, "--d5", "--d6",
                                  "--d6-latest", lj]))
            m5 = "no refusal"
        except Exception as e:                                   # noqa: BLE001
            m5 = "%s: %s" % (type(e).__name__, e)
    finally:
        D6.SPLICE_M = sm0
    check("K12 S5 record.py refuses (before anything is read) when SPLICE_M is set and --d6-latest holds a decision "
          "published after it by a run without D6", m5.startswith("D6Error") and "check S5" in m5, m5)
    # S6: append refuses months before STORE_FROM
    s6 = os.path.join(tmp, "s6_store")
    D6.append(s6, [["2026-03", "2026-03-31", "3.1", "w"]])
    before = open(D6.store_path(s6)).read()
    ref6 = []
    for m in ("2026-01", "2015-12", "26-03"):
        try:
            D6.append(s6, [[m, "2026-01-30", "3.0", "w"]])
            ref6.append(None)
        except D6.D6Error:
            ref6.append(m)
    check("K12 S6 d6 append refuses a month before STORE_FROM (2026-02) or not a month; the file is unchanged",
          ref6 == ["2026-01", "2015-12", "26-03"] and open(D6.store_path(s6)).read() == before, ref6)
    D6.write_list(os.path.join(tmp, "s6_list.csv"), [["2026-01", "2026-01-30", "3.0", "w"]])
    with contextlib.redirect_stdout(io.StringIO()):
        rc_cli = D6.main(["append", s6, os.path.join(tmp, "s6_list.csv")])
    check("K12 S6 the CLI `d6 append` with a month before 2026-02 exits 2 (ERROR), store unchanged",
          rc_cli == 2 and open(D6.store_path(s6)).read() == before, rc_cli)


def run(check):
    tmp = tempfile.mkdtemp(prefix="gm_d6_")
    try:
        k1(check)
        k2(check)
        k3(check, tmp)
        k4(check, tmp)
        k5(check, tmp)
        k6(check)
        k7(check)
        k8(check)
        k9(check)
        k10(check)
        k11(check, tmp)
        k12(check, tmp)
        if os.environ.get("GM_D6_QUICK"):
            check("R1-R3 SKIP (GM_D6_QUICK set)", True)
        else:
            record_runs(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    fails = []

    def _check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)[:600]))
        if not ok:
            fails.append(name)
    run(_check)
    print("GM D6 SMOKE " + ("PASSED" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
