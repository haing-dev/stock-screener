"""Smoke test of the macro book site (gm_site/, gm/CHANGES.md "Site export (descriptive, after the spent holdout)" item 5)
on an INVENTED series (tests/gm_site_mock.py; no real value). Also checks the committed strategy register against the
result reports and the cloud script tools/bbgq/site_series_from_report.py.

Checks:
  build        encrypted build with a test password: files, Worker name, .assetsignore, no plain JSON in data.bin
  decrypt      the data decrypted in Python with the same algorithm (PBKDF2-SHA256 from keyinfo + AES-256-GCM + gzip):
               check blob {"ok": true}; a wrong password fails; every series = the CSV; periods; stats keys
  statistics   by hand: an exact-line case (alpha, beta, Sharpe, worst fall); Newey-West t = gm.stats.nw_alpha_t;
               payload stats = numpy on the design and holdout months; rolling 36-month alpha / beta = numpy polyfit;
               quarters compounded
  refuse       no password -> RefuseUnencrypted (nothing written); CLI prints "MACRO_BOOK_PASSWORD not set - nothing
               published"; --preview writes plain data marked plain
  series       period labels and gaps are refused
  register     every test row's text = its report line; statuses; every shown series has an entry
  report->csv  the cloud script accepts a well-formed report and refuses a STOP, a changed value, a gap
python3 tests/gm_site_smoke.py      (also run from tests/run_tests.py)
"""
import base64
import csv
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [REPO, HERE, os.path.join(REPO, "tools", "bbgq")]

import gm_site_mock as GM  # noqa: E402
from gm_site import build as B  # noqa: E402


def decrypt(blob, password, info):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode(info["salt"]), iterations=info["iter"])
    key = kdf.derive(password.encode("utf-8"))
    return json.loads(gzip.decompress(AESGCM(key).decrypt(blob[:12], blob[12:], None)))


def run(check):
    tmp = tempfile.mkdtemp(prefix="gm_site_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _run(check, tmp):
    ser = GM.write(os.path.join(tmp, "series.csv"), live=4)
    salt = os.path.join(tmp, "salt.json")
    out = os.path.join(tmp, "site")
    B.build("test-pass", out_dir=out, series_path=ser, salt_path=salt, log=lambda x: None, built="test",
            preview=True)          # the mock is not the PC export: only a preview may build it (encrypted here)
    files = sorted(os.path.relpath(os.path.join(dp, f), out) for dp, _d, fs in os.walk(out) for f in fs)
    wr = open(os.path.join(out, "wrangler.jsonc"), encoding="utf-8").read()
    wj = json.loads(wr[wr.index("{"):])
    blob = open(os.path.join(out, "data", "data.bin"), "rb").read()
    check("gm_site build: index.html, data.bin, keyinfo.json, wrangler.jsonc (Worker macro-book, static assets),"
          " .assetsignore, _headers, robots.txt; data.bin is not gzip / JSON in the clear",
          files == sorted(["index.html", "data/data.bin", "data/keyinfo.json", "wrangler.jsonc", ".assetsignore",
                           "_headers", "robots.txt"]) and wj["name"] == "macro-book" and
          wj["assets"]["directory"] == "./" and "wrangler.jsonc" in open(os.path.join(out, ".assetsignore")).read()
          and blob[:2] != b"\x1f\x8b" and b"book" not in blob, files)
    html = open(os.path.join(out, "index.html"), encoding="utf-8").read()
    check("gm_site page: no external script or stylesheet, build stamp set, title set",
          "<script src" not in html and "<link" not in html and "__BUILD__" not in html and
          "<title>Macro Book Record</title>" in html)
    info = json.load(open(os.path.join(out, "data", "keyinfo.json"), encoding="utf-8"))
    chk = decrypt(base64.b64decode(info["check"]), "test-pass", info)
    D = decrypt(blob, "test-pass", info)
    try:
        decrypt(blob, "wrong-pass", info)
        wrong = False
    except Exception:  # noqa: BLE001 (InvalidTag)
        wrong = True
    check("gm_site decrypt: PBKDF2-SHA256 250,000 + AES-256-GCM + gzip as qs.portal.Sealer; check blob ok; a wrong "
          "password fails", info.get("iter") == 250000 and info.get("kdf") == "PBKDF2-SHA256" and
          info.get("cipher") == "AES-256-GCM" and chk == {"ok": True} and wrong and not info.get("plain"), info)

    s = B.load_series(ser)
    same = all(D["series"][c] == s[c] for c in B.COLS) and D["months"] == s["months"] and D["period"] == s["period"]
    keys = [p["key"] for p in D["periods"]]
    check("gm_site payload: every series = the CSV; months, periods; periods design / holdout / live + five eras; stats "
          "for 11 shown series x every period; rolling arrays; quarters; register",
          same and keys == ["design", "holdout", "live", "era 1975-89", "era 1990-2010", "era 2011-15", "era 2016-20",
                            "era 2021-26"] and set(D["stats"]) == set(B.SHOWN) and
          all(set(D["stats"][c]) == set(keys) for c in B.SHOWN) and
          all(len(D["rolling"][c]["alpha"]) == len(s["months"]) for c in B.SHOWN) and
          D["meta"]["live_months"] == 4 and D["meta"]["holdout_end"] == "2026-09" and
          len(D["strategies"]) == 20, keys)

    # ---- statistics by hand
    x = [0.01, -0.02, 0.03, 0.0, 0.015, -0.01, 0.02, 0.005, -0.03, 0.04, 0.01, -0.005, 0.02, 0.0]
    y = [0.001 + 0.5 * v for v in x]
    b = B.block(y, x)
    v = np.array(y)
    idx = np.concatenate([[1.0], np.cumprod(1 + v)])
    check("gm_site statistics by hand (exact line y = 0.001 + 0.5 x, 14 months): alpha 1.2%/yr, beta 0.5, correlation "
          "1, Sharpe, return, volatility, worst fall from 1; no t under 36 months",
          abs(b["alpha"] - 0.012) < 1e-12 and abs(b["beta"] - 0.5) < 1e-12 and abs(b["corr"] - 1) < 1e-12 and
          abs(b["sharpe"] - v.mean() / v.std(ddof=1) * np.sqrt(12)) < 1e-12 and abs(b["ann"] - 12 * v.mean()) < 1e-12
          and abs(b["vol"] - v.std(ddof=1) * np.sqrt(12)) < 1e-12 and
          abs(b["maxdd"] - (idx / np.maximum.accumulate(idx) - 1).min()) < 1e-12 and b["alpha_t"] is None, b)
    check("gm_site worst fall counts the start as a peak (first month -5%: -5%)", abs(B.worst_fall([-0.05, 0.1]) + 0.05)
          < 1e-12)
    from gm import stats as ST
    rng = np.random.default_rng(4)
    mx = rng.normal(0.005, 0.04, 120)
    my = 0.002 + 0.3 * mx + rng.normal(0, 0.02, 120)
    a_, b_, t_ = B.ols(list(my), list(mx))
    tw = ST.nw_alpha_t(pd.Series(my), pd.Series(mx), lags=6)
    bb = np.polyfit(mx, my, 1)
    check("gm_site Newey-West t of alpha (6 lags) = gm.stats.nw_alpha_t; alpha / beta = numpy polyfit",
          abs(t_ - tw) < 1e-9 and abs(b_ - bb[0]) < 1e-12 and abs(a_ - bb[1]) < 1e-12, (t_, tw))
    df = pd.read_csv(ser, dtype={"month": str})
    ok_stats = True
    for c in ("book", "value", "c4r1"):
        for key, a, z in (("design", "1975-01", "2010-12"), ("holdout", "2011-01", "2026-09")):
            w = df[(df.month >= a) & (df.month <= z)]
            r, m = w[c].to_numpy(float), w["spx"].to_numpy(float)
            ok_m = ~np.isnan(r)
            st = D["stats"][c][key]
            rr = r[ok_m]
            fit = np.polyfit(m[ok_m], rr, 1)
            ok_stats &= st["n"] == len(rr) and abs(st["sharpe"] - rr.mean() / rr.std(ddof=1) * np.sqrt(12)) < 1e-9 and \
                abs(st["alpha"] - 12 * fit[1]) < 1e-9 and abs(st["beta"] - fit[0]) < 1e-9 and \
                abs(st["corr"] - np.corrcoef(m[ok_m], rr)[0, 1]) < 1e-9 and \
                abs(st["alpha_t"] - ST.nw_alpha_t(pd.Series(rr), pd.Series(m[ok_m]), lags=6)) < 1e-6
    check("gm_site payload statistics = numpy over the design and holdout months (book, value with its late start, "
          "card 4 R1): months, Sharpe, alpha, beta, correlation, Newey-West t", ok_stats)
    i = s["months"].index("2015-06")
    yy = np.array(s["book"][i - 35:i + 1])
    xx = np.array(s["spx"][i - 35:i + 1])
    f = np.polyfit(xx, yy, 1)
    ra, rb = D["rolling"]["book"]["alpha"], D["rolling"]["book"]["beta"]
    j0 = s["months"].index("1982-04")
    check("gm_site rolling 36-month alpha (x12) and beta = numpy polyfit at 2015-06; none before 36 months of data "
          "(value starts 1982-04)",
          abs(ra[i] - 12 * f[1]) < 1e-9 and abs(rb[i] - f[0]) < 1e-9 and ra[34] is None and ra[35] is not None and
          D["rolling"]["value"]["alpha"][j0 + 34] is None and D["rolling"]["value"]["alpha"][j0 + 35] is not None)
    q = [z for z in D["quarters"] if z["q"] == "2022Q1"][0]
    w = df[(df.month >= "2022-01") & (df.month <= "2022-03")]
    check("gm_site quarters: 2011Q1 first, compounded, complete flags; live quarters labelled",
          D["quarters"][0]["q"] == "2011Q1" and abs(q["book"] - (np.prod(1 + w.book.to_numpy()) - 1)) < 1e-12 and
          q["complete"] and D["quarters"][-1]["period"] == "live" and not D["quarters"][-1]["complete"] and
          len(D["quarters"]) == 65, (len(D["quarters"]), D["quarters"][-1]))

    # ---- refuse unencrypted
    out2 = os.path.join(tmp, "site2")
    try:
        B.build("", out_dir=out2, series_path=ser, salt_path=salt, log=lambda x: None)
        ref = False
    except B.RefuseUnencrypted:
        ref = True
    env = dict(os.environ)
    env.pop("MACRO_BOOK_PASSWORD", None)
    env["PYTHONPATH"] = REPO
    r = subprocess.run([sys.executable, "-m", "gm_site", "--out", out2], cwd=REPO, capture_output=True, text=True,
                       env=env, timeout=300)
    cli_ok = (("MACRO_BOOK_PASSWORD not set - nothing published" in r.stdout or "series.csv not found" in r.stdout)
              and r.returncode == 0 and not os.path.exists(out2))
    B.build("", out_dir=out2, series_path=ser, salt_path=os.path.join(tmp, "salt2.json"), preview=True,
            log=lambda x: None)
    pinfo = json.load(open(os.path.join(out2, "data", "keyinfo.json")))
    pdat = json.loads(gzip.decompress(open(os.path.join(out2, "data", "data.bin"), "rb").read()))
    check("gm_site refuses to write unencrypted data without a password (function and CLI, nothing written, exit 0); "
          "--preview writes plain data marked plain and creates no salt",
          ref and cli_ok and pinfo["plain"] is True and pdat["months"] == s["months"] and
          not os.path.exists(os.path.join(tmp, "salt2.json")), (r.stdout[-200:], r.returncode))

    # ---- publish check (CHECK_SITE P1): only the PC job's real export builds outside preview
    def fake_report(rows_, path, tamper=None):
        sl_ = ["SERIES|" + "|".join(r_) for r_ in rows_]
        body = list(sl_)
        if tamper is not None:
            p_ = sl_[tamper].split("|")
            p_[3] = "%.8f" % (float(p_[3]) + 0.01)
            body[tamper] = "|".join(p_)
        rep_ = ["=== gm_site_export_v1 ===", "PASS SITE EXPORT GATES | all", "--- SITE EXPORT",
                "SERIES HEADER|month|period|" + "|".join(B.COLS)] + body + [
            "SERIES SHA %s | lines %d" % (hashlib.sha256("\n".join(body).encode()).hexdigest(), len(body)),
            "SITE EXPORT JOB DONE"]
        open(path, "w", encoding="utf-8").write("\r\n".join(rep_) + "\r\n")
        return path
    ser0 = GM.write(os.path.join(tmp, "series0.csv"), live=0)
    rows0 = [r_ for r_ in list(csv.reader(open(ser0, encoding="utf-8")))[1:] if r_]
    rep_ok = fake_report(rows0, os.path.join(tmp, "rep_ok.txt"))
    rep_bad = fake_report(rows0, os.path.join(tmp, "rep_bad.txt"), tamper=500)
    short = os.path.join(tmp, "short.csv")
    with open(short, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(list(csv.reader(open(ser0, encoding="utf-8")))[:-12])
    refused = {}
    for lab, sp, rp in (("mock with live rows", ser, rep_ok), ("no committed report", ser0, os.path.join(tmp, "none.txt")),
                        ("report differs", ser0, rep_bad), ("short series", short, fake_report(rows0[:-12], os.path.join(
                            tmp, "rep_short.txt"))), ("mock without report", ser0, B.REPORT if not os.path.exists(
                                B.REPORT) else os.path.join(tmp, "none.txt"))):
        try:
            B.build("test-pass", out_dir=os.path.join(tmp, "pub"), series_path=sp, salt_path=salt, log=lambda x: None,
                    report_path=rp)
            refused[lab] = False
        except B.SeriesError:
            refused[lab] = True
    okb = B.build("test-pass", out_dir=os.path.join(tmp, "pub"), series_path=ser0, salt_path=salt, log=lambda x: None,
                  report_path=rep_ok)
    check("gm_site publish check: outside preview the mock CSV is refused (live rows, no committed report, a report "
          "whose SERIES lines differ, a short series); a CSV equal cell for cell to a well-formed report builds; the "
          "meta hash is of the series actually passed",
          all(refused.values()) and okb["meta"]["months"] == 621 and
          okb["meta"]["series_sha256"] == hashlib.sha256(open(ser0, "rb").read()).hexdigest(), refused)

    # ---- series validation
    rows = list(csv.reader(open(ser, encoding="utf-8")))
    bad1 = [r_[:] for r_ in rows]
    bad1[300][1] = "holdout"                       # a design month labelled holdout
    bad2 = rows[:200] + rows[201:]                 # a gap
    errs = []
    for k, bad in enumerate((bad1, bad2)):
        pth = os.path.join(tmp, "bad%d.csv" % k)
        with open(pth, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh, lineterminator="\n").writerows(bad)
        try:
            B.load_series(pth)
            errs.append(False)
        except B.SeriesError:
            errs.append(True)
    check("gm_site series: a wrong period label and a missing month are refused", all(errs), errs)

    # ---- register
    reg = json.load(open(B.STRATEGIES, encoding="utf-8"))["strategies"]
    bad = []
    for st_ in reg:
        for t in st_["tests"]:
            pth, ln = t["source"].rsplit(":", 1)
            L = open(os.path.join(REPO, pth), encoding="utf-8", errors="replace").read().splitlines()
            if L[int(ln) - 1].strip() != t["text"]:
                bad.append(t["source"])
    stats_ = {st_["status"] for st_ in reg}
    keys_ = {st_["key"] for st_ in reg if st_["key"]}
    check("gm_site register: every test row's text = its report line (88 rows); statuses from the five; every shown "
          "series has an entry; shelved items carry no series and a reason",
          not bad and sum(len(z["tests"]) for z in reg) == 88 and stats_ == {
              "book", "benchmark", "pod of the book", "watch list (Incubator)", "watch list (undecided)",
              "set aside (Shelved)"} and
          keys_ == set(B.SHOWN) and all(z["key"] is None and z.get("why") for z in reg
                                        if z["status"] == "set aside (Shelved)"), bad[:5])

    # ---- report -> csv (cloud script)
    import site_series_from_report as SR
    sl = []
    for r_ in rows[1:]:
        sl.append("SERIES|" + "|".join(r_))
    sl = [z for z in sl if z.split("|")[2] != "live"]
    rep = ["=== gm_site_export_v1 ===", "PASS SITE EXPORT GATES | all", "--- SITE EXPORT", SR.HEADER] + sl + [
        "SERIES SHA %s | lines %d" % (hashlib.sha256("\n".join(sl).encode()).hexdigest(), len(sl)),
        "SITE EXPORT JOB DONE", "=== END === 1s"]
    good = SR.parse("\r\n".join(rep))
    outc = os.path.join(tmp, "out.csv")
    SR.write_csv(good, outc)
    s2 = B.load_series(outc)
    fails = []
    for mut in (lambda L: L[:2] + ["STOP: x"] + L[2:],
                lambda L: [z.replace(sl[10], sl[10][:-1] + "9") if z == sl[10] else z for z in L],
                lambda L: [z for z in L if z != sl[50]],
                lambda L: [z for z in L if z != "PASS SITE EXPORT GATES | all"]):
        try:
            SR.parse("\n".join(mut(list(rep))))
            fails.append(False)
        except SR.ReportError:
            fails.append(True)
    check("site_series_from_report: a good report -> series.csv that gm_site loads (621 months to 2026-09); a STOP line, "
          "a changed value (SHA), a missing month and a missing gate line are refused",
          len(good) == 621 and s2["months"][-1] == "2026-09" and s2["book"] == s["book"][:621] and all(fails), fails)


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | %s" % (detail,)))
        if not cond:
            fails.append(name)
    run(check)
    print("GM SITE SMOKE %s" % ("OK" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
