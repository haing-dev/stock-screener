"""Smoke test for tools/bbgq/jobs/b3_datacheck_v3.py (B3 stage 1 on lock v3 / lock v6; gm/CHANGES.md first entry
"data: seal gap closed ...", item 7; build note docs/research/b3/BUILD_SEAL_FOLLOWUP.md).

Everything here is INVENTED. One set of mock Bloomberg workbooks (every row of the NEW list incl. KE1 / KAA1 / QC1-QC12,
support rows, QC1 Index) is built twice with the real bbgdata.build: into local/work with the FROZEN old list (= lock
v2, what v2 read) and into local/work2 with the NEW list (= lock v3); the mock LSEG store (helpers of
tests/b3_datacheck_smoke.py) likewise with the old and the new patterns. v2 runs on local/work and its report is
saved where the runner saves it (local/results/b3_datacheck_v2.txt); local/lib holds the OLD lists, as on the PC.
Checks:
  P0  clean run: header, SELF-CHECK PASS, locks as registered (mock ids patched in), END line
  P1  related instruments: KE1 / KAA1 (Korea) and QC1-QC12 (cocoa) are kind 'related', role 'related', enough '-'; LSEG
      KTBc1 / 10TBc1 / LKTBc1 (Korea) and LCCc1 (cocoa) the same; QC1 Comdty is NOT a cocoa 'front'; rule words of
      every market equal v2's; KTB / 10TB / LKTB -> Korea and LCC -> cocoa in lseg_market_of / lseg_related_of
  P2  seal_warning lines: every related instrument with held-back flag yes; row counts; the nine probes covered
  P3  seal: opens exactly the 6 metadata files of work2, the 2 lists of work2/config and the v2 report; nothing under
      local/work or local/lib; no table, no Panel; work2 unchanged
  P4  refusals, one line each, nothing else printed: every pin (lock v3, lock v6, catalog, seal date, reader hash, list
      file, manifest list hash), the committed job on mock stores
  P5  NOT COMPLETE: work2 missing, a config list missing, a manifest unreadable
  P6  no-value guard: a float cell, value-like text in the v2 report (never reprinted), count bounds, no decimal text
      anywhere outside META
  P7  v3 beside v2: the clean comparison (only the related rows are new: expected), "v2 report not found", a v2 report
      that is not complete, a changed v2 cell / an extra v2 row / a missing v2 row / a changed MARKET line -> DIFFERS
  P8  runner form (subprocess, cwd local, BBG_WORK local/work): the same table; the committed file refuses
  P9  v2 unchanged (sha256 pinned), v3 imports no pandas / numpy / bbgdata / lsegdata, reads no environment variable
      but BBG_WORK

python3 tests/b3_datacheck_v3_smoke.py [--keep]     prints "B3 DATACHECK V3 SMOKE OK"
"""
import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BBGQ = os.path.join(REPO, "tools", "bbgq")
JOB3 = os.path.join(BBGQ, "jobs", "b3_datacheck_v3.py")
JOB2 = os.path.join(BBGQ, "jobs", "b3_datacheck_v2.py")
V2_SHA = "a8474fdb63834967eddec350931bc2411459cefb81346a01ae00d3d09b607228"
sys.path[:0] = [os.path.join(BBGQ, "lib"), os.path.join(REPO, "tools", "lseg"), os.path.dirname(__file__)]
import bbgdata  # noqa: E402
import lsegdata  # noqa: E402


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


S = _load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3_datacheck_smoke.py"), "b3dc_v2_smoke")
J3 = _load(JOB3, "b3_datacheck_v3")
J2 = S.J
FAILS = []
REG0 = (J3.REG_BBG_LOCK, J3.REG_LSEG_LOCK)


def check(name, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "  (%s)" % str(detail)[:900]))
    if not cond:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def rows_of(lines, kind="ROW"):
    out = []
    for ln in lines:
        p = ln.split(" | ")
        if p[0] == kind:
            out.append(dict(zip(J3.ROW_COLS, p[1:])) if kind == "ROW" else p[1:])
    return out


def patch_lseg_manifest(root, list_path):
    """The mock LSEG manifest as lsegdata writes it: list hash in config, reader code fields; LOCK rewritten."""
    mp = os.path.join(root, "manifest.json")
    m = json.load(open(mp))
    m["config"] = {"lseg_untouched.csv": sha(list_path)}
    m["code_sha256"] = sha(os.path.join(REPO, "tools", "lseg", "lsegdata.py"))
    m["code_version"] = lsegdata.VERSION
    json.dump(m, open(mp, "w"))
    lid = J3.lock_id_of(m)
    open(os.path.join(root, "LOCK"), "w").write(lid + "\n")
    return lid


def build_world(tmp):
    local = os.path.join(tmp, "local")
    lib, work, work2 = (os.path.join(local, x) for x in ("lib", "work", "work2"))
    cfg = os.path.join(work2, "config")
    bbg_dir = os.path.join(tmp, "bbg_files")
    for d in (lib, work, cfg, bbg_dir, os.path.join(local, "jobs"), os.path.join(local, "results")):
        os.makedirs(d, exist_ok=True)
    live = os.path.join(BBGQ, "live_sources.csv")
    S.write_bbg(bbg_dir, S.NEW_BBG, S.NEW_EXTRA_BBG)              # the same workbooks for both stores
    bbgdata.build(bbg_dir, work, live, S.FROZEN_BBG)              # = lock v2 (old list)
    shutil.copy(S.NEW_BBG, os.path.join(cfg, "untouched_markets.csv"))
    shutil.copy(S.NEW_LSEG, os.path.join(cfg, "lseg_untouched.csv"))
    rep3 = bbgdata.build(bbg_dir, work2, live, os.path.join(cfg, "untouched_markets.csv"))   # = lock v3 (new list)
    S.write_lseg(work, S.FROZEN_LSEG, S.NEW_EXTRA_LSEG, S.NEW_EMPTY_LSEG, plants=True)
    S.write_lseg(work2, S.NEW_LSEG, S.NEW_EXTRA_LSEG, S.NEW_EMPTY_LSEG, plants=True)
    lid3 = patch_lseg_manifest(os.path.join(work2, "lseg"), os.path.join(cfg, "lseg_untouched.csv"))
    shutil.copy(S.FROZEN_BBG, os.path.join(lib, "untouched_markets.csv"))     # the PC lib keeps the OLD lists
    shutil.copy(S.FROZEN_LSEG, os.path.join(lib, "lseg_untouched.csv"))
    shutil.copy(live, os.path.join(lib, "live_sources.csv"))
    for st in ("bbg", "lseg"):
        for w in (work, work2):
            open(os.path.join(w, st, "sealed_access.log"), "w").write("2026-11-01T00:00:00Z\tmock line\n")
    v2_lines, _ = J2.produce(work, local, "x" * 64, ("bbgdata-mock", "lsegdata-mock"))
    v2_report = os.path.join(local, "results", "b3_datacheck_v2.txt")
    open(v2_report, "w", encoding="utf-8").write("\n".join(v2_lines) + "\n")
    return local, rep3["lock_id"], lid3, v2_lines


def use_ids(b, l):
    J3.REG_BBG_LOCK, J3.REG_LSEG_LOCK = b, l


def run3(local, v2=True):
    return J3.produce(os.path.join(local, "work2"), local if v2 else os.path.join(local, "no_such_dir"), "y" * 64)


def copy_local(local, tmp, name):
    dst = os.path.join(tmp, name)
    shutil.copytree(local, dst)
    return dst


def tree(d):
    h = {}
    for base, _, files in os.walk(d):
        for f in files:
            p = os.path.join(base, f)
            h[os.path.relpath(p, d)] = sha(p)
    return h


def one_line(lines, code, start):
    return code == 0 and len(lines) == 1 and lines[0].startswith(start)


def main():
    keep = "--keep" in sys.argv
    tmp = tempfile.mkdtemp(prefix="b3dc_v3_smoke_")
    try:
        print("building one set of mock workbooks, the old stores (frozen lists) and work2 (new lists); invented values")
        local, bid, lid, v2_lines = build_world(tmp)
        use_ids(bid, lid)
        work2 = os.path.join(local, "work2")
        before2 = tree(work2)
        before_lib = tree(os.path.join(local, "lib"))

        # ------------------------------------------------------------------------------------------- P0, P3 (in process)
        print("P0 clean run / P3 seal")
        panel_calls, pickle_calls = [], []
        orig_bp, orig_lp, orig_rp = bbgdata.Panel, lsegdata.Panel, pd.read_pickle

        def no_panel(*a, **k):
            panel_calls.append(1)
            raise AssertionError("no Panel")

        def spy_rp(*a, **k):
            pickle_calls.append(a[0] if a else k)
            return orig_rp(*a, **k)
        bbgdata.Panel = lsegdata.Panel = no_panel
        pd.read_pickle = spy_rp
        try:
            lines, guard = J3.run(work2, J3.v2_report_of(local), "y" * 64)
        finally:
            bbgdata.Panel, lsegdata.Panel, pd.read_pickle = orig_bp, orig_lp, orig_rp
        out, code = run3(local)
        txt = "\n".join(out)
        check("P0 header, SELF-CHECK PASS, locks as registered, END", code == 0 and out[0] == "=== b3_datacheck_v3 ==="
              and any(l.startswith("SELF-CHECK PASS") for l in out) and out[-1] == "=== END ===" and
              "VERDICT | locks as registered (Bloomberg lock v3 and LSEG lock v6)" in out, out[:3] + out[-3:])
        check("P0 META store line: work2 only; lists from work2/config; reader versions from the manifests",
              any(l.startswith("META | store | local/work2") for l in out) and
              ("META | bbgdata | %s" % bbgdata.VERSION) in txt and ("META | lsegdata | %s" % lsegdata.VERSION) in txt and
              any(l.startswith("META | untouched_csv | work2/config sha256 | " + J3.PIN_LIST_SHA["untouched_markets.csv"])
                  for l in out), [l for l in out if l.startswith("META")][:12])
        opened = sorted(os.path.relpath(p, os.path.realpath(local)) for p in set(guard.opened))
        want = sorted(os.path.normcase(x) for x in
                      [os.path.join("work2", s, n) for s in ("bbg", "lseg") for n in ("manifest.json", "LOCK",
                                                                                       "catalog.csv")] +
                      [os.path.join("work2", "config", "untouched_markets.csv"),
                       os.path.join("work2", "config", "lseg_untouched.csv"),
                       os.path.join("results", "b3_datacheck_v2.txt")])
        check("P3a opens exactly the 6 work2 metadata files, the 2 work2/config lists and the v2 report", opened == want,
              opened)
        check("P3b nothing under local/work or local/lib opened", not any(p.startswith(("work" + os.sep, "lib" + os.sep))
                                                                          for p in opened), opened)
        check("P3c no table read, no Panel, nothing refused", not pickle_calls and not panel_calls and not guard.refused,
              (pickle_calls, panel_calls, guard.refused))
        check("P3d work2 and lib unchanged; sealed_access_log unchanged", tree(work2) == before2 and
              tree(os.path.join(local, "lib")) == before_lib and "META | sealed_access_log | unchanged" in out, "")
        g = J3.Guard([os.path.join(work2, "bbg", "catalog.csv")])
        refused = 0
        with g:
            for pth, mode in ((os.path.join(work2, "bbg", "sealed", "monthly.pkl"), "rb"),
                              (os.path.join(work2, "bbg", "design", "monthly.pkl"), "rb"),
                              (os.path.join(local, "work", "bbg", "catalog.csv"), "r"),
                              (os.path.join(local, "lib", "untouched_markets.csv"), "r"),
                              (os.path.join(work2, "bbg", "catalog.csv"), "w")):
                try:
                    open(pth, mode)
                except J3.GuardError:
                    refused += 1
        check("P3e guard refuses sealed / design tables, local/work, local/lib and a write", refused == 5, refused)

        # ------------------------------------------------------------------------------------------- P1 related
        print("P1 related instruments")
        R = rows_of(out)
        rel = [r for r in R if r["role"] == "related"]
        want_b = sorted(S.ADDED_BBG)
        got_b = sorted(r["code"] for r in rel if r["source"] == "BBG")
        check("P1a Bloomberg related rows = KE1, KAA1, QC1-QC12 Comdty", got_b == want_b, got_b)
        check("P1b KE1 / KAA1 -> Korea (bond), QC -> cocoa (commodity); kind related, enough '-', note says so",
              all((r["market"], r["class"]) == (("Korea", "bond") if r["code"].startswith("K") else ("cocoa", "commodity"))
                  and r["kind"] == "related" and r["enough"] == "-" and "information only" in r["note"]
                  for r in rel if r["source"] == "BBG"), [r for r in rel if r["source"] == "BBG"][:3])
        got_l = sorted((r["code"], r["market"]) for r in rel if r["source"] == "LSEG")
        check("P1c LSEG related rows = KTBc1, 10TBc1, LKTBc1 (Korea) and LCCc1 (cocoa)", got_l == sorted(
            [("KTBc1", "Korea"), ("10TBc1", "Korea"), ("LKTBc1", "Korea"), ("LCCc1", "cocoa")]), got_l)
        check("P1d LKTBc1 (empty row) reported with status empty, identity no data",
              any(r["code"] == "LKTBc1" and r["status"] == "empty" and r["identity"] == "no data" for r in rel), rel)
        check("P1e QC1 Comdty is not a cocoa 'front' / 'second' / 'far' candidate",
              not [r for r in R if r["code"].startswith("QC") and r["kind"] != "related"], "")
        w2 = {p[0]: p[1:6] for p in rows_of(v2_lines, "MARKET")}
        w3 = {p[0]: p[1:6] for p in rows_of(out, "MARKET")}
        check("P1f rule words of every market = v2's (related rows serve nothing)", w2 == w3 and len(w3) == 45,
              {k: (w2.get(k), w3.get(k)) for k in w3 if w2.get(k) != w3.get(k)})
        mp = {"KTBc1": "Korea", "<10TBc3>": "Korea", "LKTBc2": "Korea", "LCCc4": "cocoa", "CCc1": "cocoa",
              "BMKO10Y": "Korea", "BMSA10Y": "South Africa", "KR10YTIL=RR": "Korea", "RUB3M=": "RUB",
              "BMUS10Y": None, "US10YT=RR": None, "CLc1": None, "KTB": None}
        got = {k: J3.lseg_market_of(k) for k in mp}
        check("P1g lseg_market_of: KTB / 10TB / LKTB -> Korea, LCC -> cocoa, BM / Y..=RR of the 19, RUB; others None",
              got == mp, got)
        check("P1h lseg_related_of: only Korea futures and London cocoa", J3.lseg_related_of("LCCc1") ==
              ("commodity", "cocoa") and J3.lseg_related_of("10TBc2") == ("bond", "Korea") and
              J3.lseg_related_of("CCc1") is None and J3.lseg_related_of("KTB") is None, "")
        lst = list(csv.DictReader(open(S.NEW_BBG, newline="", encoding="utf-8")))
        kinds = {r["ticker"]: J3.classify_bbg(r) for r in lst}
        check("P1i classify_bbg on the new list: the 14 related rows -> related; no other row related",
              sorted(t for t, k in kinds.items() if k and k[2] == "related") == want_b, "")

        # ------------------------------------------------------------------------------------------- P2 seal warnings
        print("P2 seal warnings")
        sw = [l for l in out if l.startswith("META | seal_warning")]
        rel_sw = [l for l in sw if "related instrument " in l]
        check("P2a one line per related instrument (18), each flag yes", len(rel_sw) == 18 and
              all("held-back flag yes" in l for l in rel_sw), rel_sw)
        check("P2b row counts: Bloomberg 14 rows all yes, LSEG related rows all yes",
              any("related instruments Bloomberg catalog rows 14 held-back flag yes 14 no 0" in l for l in sw) and
              any(re.search(r"related instruments LSEG catalog rows (\d+) held-back flag yes \1 no 0", l) for l in sw),
              sw)
        check("P2c the nine pattern probes covered", all(any(("pattern check %s covered" % p) in l for l in sw)
                                                         for p in J3.PATTERN_PROBES) and len(J3.PATTERN_PROBES) == 9 and
              not any("NOT covered" in l for l in sw), sw)
        check("P2d the only 'not flagged' warnings are the planted PEN= (as in v2)",
              all("PEN=" in l for l in sw if "not flagged" in l) and any("PEN=" in l for l in sw), sw)

        # ------------------------------------------------------------------------------------------- P7 compare
        print("P7 v3 beside v2")
        tot = [l for l in out if l.startswith("COMPARE_TOTAL")]
        check("P7a clean: same rows = all v2 rows, differ 0, only in v2 0, only in v3 related 18, other 0, MARKET 0",
              tot == ["COMPARE_TOTAL | rows same %d | differ 0 | only in v2 0 | only in v3 related 18 | only in v3 other "
                      "0 | MARKET lines differing 0" % len(rows_of(v2_lines))], tot)
        check("P7b verdict: = v2 beyond lock and related lines", "COMPARE_VERDICT | v3 candidate table = v2 beyond lock "
              "and related lines" in out, [l for l in out if l.startswith("COMPARE_V")])
        check("P7c COMPARE line per market and kind, related groups expected", any(
            l.startswith("COMPARE | Korea | related | v2 rows 0 | v3 rows 5 |") and l.endswith("expected 5 | unexpected 0")
            for l in out) and any(l.startswith("COMPARE | cocoa | related | v2 rows 0 | v3 rows 13 |") for l in out),
            [l for l in out if l.startswith("COMPARE | Korea") or l.startswith("COMPARE | cocoa")])
        check("P7d META v2_report: sha256 printed, not the recorded report (mock)",
              any(l.startswith("META | v2_report | sha256 | %s | NOT the recorded" % sha(J3.v2_report_of(local)))
                  for l in out), [l for l in out if "v2_report" in l])
        o, c = run3(local, v2=False)
        check("P7e v2 report absent -> 'v2 report not found', table still printed",
              c == 0 and "COMPARE | v2 report not found" in o and "META | v2_report | not found" in o and
              any(l.startswith("SELF-CHECK PASS") for l in o), [l for l in o if "v2" in l])
        rp = J3.v2_report_of(local)
        orig = open(rp, encoding="utf-8").read()
        try:
            open(rp, "w").write("DATA CHECK NOT COMPLETE | work/bbg | FileNotFoundError\n")
            o, _ = run3(local)
            check("P7f a v2 report that is not complete -> 'not usable', nothing compared",
                  any("v2 report not usable" in l for l in o) and not any(l.startswith("COMPARE_ROW") for l in o), "")
            lines_ = orig.splitlines()
            i = next(n for n, l in enumerate(lines_) if l.startswith("ROW | ") and " | ok | " in l)
            p = lines_[i].split(" | ")
            p[13] = str(int(p[13]) + 1) if p[13].isdigit() else "7"             # months
            changed = lines_[:i] + [" | ".join(p)] + lines_[i + 1:]
            open(rp, "w").write("\n".join(changed) + "\n")
            o, _ = run3(local)
            check("P7g a changed v2 cell -> COMPARE_ROW differs (unexpected), verdict DIFFERS ... recheck",
                  any(l.startswith("COMPARE_ROW") and "differs (unexpected)" in l and "months: v2=" in l for l in o) and
                  any(l.startswith("COMPARE_VERDICT | DIFFERS from v2 beyond lock and related lines (1)") for l in o),
                  [l for l in o if l.startswith("COMPARE_")][-3:])
            extra = list(p)
            extra[7] = "ZZ9 Comdty"
            extra[13] = "123.45"                                             # value-like text in a v2 cell
            changed = lines_[:i] + [" | ".join(extra)] + lines_[i:]
            open(rp, "w").write("\n".join(changed) + "\n")
            o, _ = run3(local)
            ot = "\n".join(o)
            check("P7h an extra v2 row -> 'only in v2 (unexpected)'; its value-like cell withheld, never printed",
                  any(l.startswith("COMPARE_ROW") and "ZZ9 Comdty" in l and "only in v2 (unexpected)" in l for l in o) and
                  "123.45" not in ot and any(l.startswith("SELF-CHECK PASS") for l in o), "")
            changed = lines_[:i] + lines_[i + 1:]                                # a v2 row missing
            open(rp, "w").write("\n".join(changed) + "\n")
            o, _ = run3(local)
            check("P7j a row only in v3 that is not a related instrument -> 'only in v3 (unexpected)', verdict DIFFERS",
                  any(l.startswith("COMPARE_ROW") and "only in v3 (unexpected)" in l for l in o) and
                  any(l.startswith("COMPARE_TOTAL") and "only in v3 other 1" in l for l in o) and
                  any(l.startswith("COMPARE_VERDICT | DIFFERS") for l in o), [l for l in o if l.startswith("COMPARE_")][-3:])
            j = next(n for n, l in enumerate(lines_) if l.startswith("MARKET | "))
            q = lines_[j].split(" | ")
            q[3] = "no licensed" if q[3] != "no licensed" else "yes"
            changed = lines_[:j] + [" | ".join(q)] + lines_[j + 1:]
            open(rp, "w").write("\n".join(changed) + "\n")
            o, _ = run3(local)
            check("P7i a changed v2 MARKET line -> COMPARE_MARKET DIFFERS, verdict DIFFERS",
                  any(l.startswith("COMPARE_MARKET") and l.endswith("DIFFERS") for l in o) and
                  any(l.startswith("COMPARE_VERDICT | DIFFERS") for l in o), "")
            q[3] = "1.5"
            changed = lines_[:j] + [" | ".join(q)] + lines_[j + 1:]
            open(rp, "w").write("\n".join(changed) + "\n")
            o, _ = run3(local)
            check("P6a value-like text in a v2 MARKET word -> '[withheld]', never printed",
                  "1.5" not in "\n".join(l for l in o if not l.startswith("META")) and
                  any("[withheld]" in l for l in o if l.startswith("COMPARE_MARKET")), "")
        finally:
            open(rp, "w", encoding="utf-8").write(orig)

        # ------------------------------------------------------------------------------------------- P6 no value
        print("P6 no-value guard")
        check("P6b no decimal-looking text outside META in the clean report",
              not [l for l in out if not l.startswith("META") and J3.FLOATY.search(l)], "")
        rep = J3.Report()
        rep.add("ROW", "cocoa", 1.25)
        check("P6c a float cell -> SELF-CHECK FAIL, no table", rep.final()[0].startswith("SELF-CHECK FAIL"), "")
        rep = J3.Report()
        rep.add("COMPARE_ROW", "cocoa", "front", "v2 1,5")
        check("P6d decimal text in a COMPARE cell -> SELF-CHECK FAIL", rep.final()[0].startswith("SELF-CHECK FAIL"), "")
        check("P6e v2_cell never reprints a note, a decimal or a bad shape",
              J3.v2_cell("note", "x") == "[withheld]" and J3.v2_cell("months", "12.5") == "[withheld]" and
              J3.v2_cell("months", "442") == "442" and J3.v2_cell("status", "1234") == "[withheld]" and
              J3.v2_cell("first", "1990-01") == "1990-01" and J3.v2_cell("code", "1234 Comdty") == "[withheld]", "")
        loc6 = copy_local(local, tmp, "p6")
        w6 = os.path.join(loc6, "work2")
        # a count with decimal text in a related row's catalog line -> counts not printed (v2's S2 bound)
        p = os.path.join(w6, "bbg", "catalog.csv")
        rows = list(csv.DictReader(open(p, newline="", encoding="utf-8")))
        for r in rows:
            if r["ticker"] == "KE1 Comdty":
                r["n_design"] = "98.765"
        buf = io.StringIO()
        wr = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
        b = buf.getvalue().encode()
        open(p, "wb").write(b)
        mp_ = os.path.join(w6, "bbg", "manifest.json")
        m = json.load(open(mp_))
        m["catalog"]["sha256"] = hashlib.sha256(b).hexdigest()
        json.dump(m, open(mp_, "w"))
        nid = J3.lock_id_of(m)
        open(os.path.join(w6, "bbg", "LOCK"), "w").write(nid + "\n")
        use_ids(nid, lid)
        o, _ = J3.produce(w6, loc6, "y" * 64)
        use_ids(bid, lid)
        check("P6f a decimal count in a catalog row -> 'counts inconsistent: not printed', the text never printed",
              any("KE1 Comdty" in l and "counts inconsistent" in l for l in o) and "98.765" not in "\n".join(o), "")

        # ------------------------------------------------------------------------------------------- P4 refusals
        print("P4 refusals")
        use_ids(*REG0)
        o, c = run3(local)
        check("P4a committed pins (lock v3 72e17ccd...) on mock stores -> one REFUSED line 'bbg lock v3'",
              one_line(o, c, "DATA CHECK REFUSED | bbg lock v3 | differs"), o[:2])
        use_ids(bid, "0" * 64)
        o, c = run3(local)
        check("P4b LSEG lock not registered -> 'lseg lock v6'", one_line(o, c, "DATA CHECK REFUSED | lseg lock v6"), o[:2])
        use_ids(bid, lid)

        def case(name, mutate, want, reseal=None):
            loc = copy_local(local, tmp, "p4_" + name)
            w = os.path.join(loc, "work2")
            mutate(w)
            if reseal:
                mp2 = os.path.join(w, reseal, "manifest.json")
                m2 = json.load(open(mp2))
                n2 = J3.lock_id_of(m2)
                open(os.path.join(w, reseal, "LOCK"), "w").write(n2 + "\n")
                use_ids(n2 if reseal == "bbg" else bid, n2 if reseal == "lseg" else lid)
            o2, c2 = J3.produce(w, loc, "y" * 64)
            use_ids(bid, lid)
            check("P4 %s -> one line 'DATA CHECK REFUSED | %s'" % (name, want),
                  one_line(o2, c2, "DATA CHECK REFUSED | %s | differs from the registered value" % want), o2[:2])

        def edit_json(path, f):
            m2 = json.load(open(path))
            f(m2)
            json.dump(m2, open(path, "w"))

        case("catalog_edited", lambda w: open(os.path.join(w, "bbg", "catalog.csv"), "a").write("\n"),
             "bbg catalog sha256")
        case("lseg_catalog_edited", lambda w: open(os.path.join(w, "lseg", "catalog.csv"), "a").write("\n"),
             "lseg catalog sha256")
        case("seal_date", lambda w: edit_json(os.path.join(w, "bbg", "manifest.json"),
                                              lambda m2: m2.update(seal_date="2011-12-31")), "bbg seal date", "bbg")
        case("reader_hash", lambda w: edit_json(os.path.join(w, "bbg", "manifest.json"),
                                                lambda m2: m2.update(code_sha256="1" * 64)), "bbg reader code sha256")
        case("lseg_reader_hash", lambda w: edit_json(os.path.join(w, "lseg", "manifest.json"),
                                                     lambda m2: m2.update(code_sha256="1" * 64)),
             "lseg reader code sha256")
        case("old_bbg_list_in_config", lambda w: shutil.copy(S.FROZEN_BBG, os.path.join(w, "config",
                                                                                         "untouched_markets.csv")),
             "work2/config/untouched_markets.csv sha256")
        case("old_lseg_list_in_config", lambda w: shutil.copy(S.FROZEN_LSEG, os.path.join(w, "config",
                                                                                           "lseg_untouched.csv")),
             "work2/config/lseg_untouched.csv sha256")
        case("manifest_list_hash", lambda w: edit_json(os.path.join(w, "bbg", "manifest.json"),
                                                       lambda m2: m2["config"].update({"untouched_markets.csv":
                                                                                      "2" * 64})),
             "bbg manifest list hash", "bbg")
        case("lseg_manifest_list_hash", lambda w: edit_json(os.path.join(w, "lseg", "manifest.json"),
                                                            lambda m2: m2["config"].update({"lseg_untouched.csv":
                                                                                           "2" * 64})),
             "lseg manifest list hash", "lseg")

        # S2 of CHECK_SEAL_FOLLOWUP.md (tests only): the LOCK file pin, the LSEG seal-date pin, safe() in the
        # "belongs to the 45 markets and is not flagged" warning
        case("lock_file_differs", lambda w: open(os.path.join(w, "bbg", "LOCK"), "w").write("f" * 64 + "\n"),
             "bbg lock v3")
        case("lseg_lock_file_differs", lambda w: open(os.path.join(w, "lseg", "LOCK"), "w").write("f" * 64 + "\n"),
             "lseg lock v6")
        case("lseg_seal_date", lambda w: edit_json(os.path.join(w, "lseg", "manifest.json"),
                                                   lambda m2: m2.update(seal_date="2011-12-31")), "lseg seal date",
             "lseg")
        loc13 = copy_local(local, tmp, "s2_v13")
        w13 = os.path.join(loc13, "work2")
        cp = os.path.join(w13, "lseg", "catalog.csv")
        rows13 = list(csv.DictReader(open(cp, newline="", encoding="utf-8")))
        new_row = dict(rows13[0])
        new_row.update({"fn": "RH", "code": "RUB 4711=", "field": "BID", "per": "M", "untouched": "0", "status": "ok",
                        "series_id": "", "duplicate_of": "", "copy_group": ""})
        rows13.append(new_row)
        buf = io.StringIO()
        wr = csv.DictWriter(buf, fieldnames=list(rows13[0].keys()), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows13)
        b13 = buf.getvalue().encode()
        open(cp, "wb").write(b13)
        edit_json(os.path.join(w13, "lseg", "manifest.json"),
                  lambda m2: m2["catalog"].update({"sha256": hashlib.sha256(b13).hexdigest()}))
        n13 = J3.lock_id_of(json.load(open(os.path.join(w13, "lseg", "manifest.json"))))
        open(os.path.join(w13, "lseg", "LOCK"), "w").write(n13 + "\n")
        use_ids(bid, n13)
        o13, c13 = J3.produce(w13, loc13, "y" * 64)
        use_ids(bid, lid)
        t13 = "\n".join(o13)
        # as queued (v3.0.0) the '[withheld]' text is not allowed in a META line, so the self-check refuses the whole
        # report (fail closed, nothing printed); the code itself must never appear (a bypass of safe() would print it)
        check("S2 V13 an unflagged code of the 45 with an odd shape -> never printed (v3.0.0: SELF-CHECK FAIL on META)",
              c13 == 0 and "4711" not in t13 and
              (any("LSEG RH:[withheld] belongs to the 45 markets and is not flagged" in l for l in o13) or
               any(l.startswith("SELF-CHECK FAIL | META line") for l in o13)), o13[:3])

        # ------------------------------------------------------------------------------------------- P5 not complete
        print("P5 not complete")
        loc5 = copy_local(local, tmp, "p5a")
        shutil.rmtree(os.path.join(loc5, "work2"))
        o, c = J3.produce(os.path.join(loc5, "work2"), loc5, "")
        check("P5a work2 missing -> 'DATA CHECK NOT COMPLETE | work2/bbg | FileNotFoundError'",
              one_line(o, c, "DATA CHECK NOT COMPLETE | work2/bbg | FileNotFoundError"), o)
        loc5 = copy_local(local, tmp, "p5b")
        os.remove(os.path.join(loc5, "work2", "config", "untouched_markets.csv"))
        o, c = J3.produce(os.path.join(loc5, "work2"), loc5, "")
        check("P5b config list missing -> NOT COMPLETE work2/config/untouched_markets.csv (local/lib not used instead)",
              one_line(o, c, "DATA CHECK NOT COMPLETE | work2/config/untouched_markets.csv | FileNotFoundError"), o)
        loc5 = copy_local(local, tmp, "p5c")
        open(os.path.join(loc5, "work2", "lseg", "manifest.json"), "w").write("[1.25, 2.5]")
        o, c = J3.produce(os.path.join(loc5, "work2"), loc5, "")
        check("P5c manifest unreadable -> one NOT COMPLETE line, nothing of it echoed",
              one_line(o, c, "DATA CHECK NOT COMPLETE | work2/lseg manifest.json") and "1.25" not in o[0], o)
        check("P5d work2_of: parent of BBG_WORK + work2", J3.work2_of("/x/local", "/x/local/work") ==
              os.path.abspath("/x/local/work2") and J3.work2_of("/x/local") == os.path.abspath("/x/local/work2"), "")

        # ------------------------------------------------------------------------------------------- P8 runner form
        print("P8 runner form")
        src = open(JOB3, encoding="utf-8").read()
        mock_src = src.replace(REG0[0], bid).replace(REG0[1], lid)
        mock_job = os.path.join(local, "jobs", "b3_datacheck_v3_mock.py")
        open(mock_job, "w", encoding="utf-8").write(mock_src)
        shutil.copy(JOB3, os.path.join(local, "jobs", "b3_datacheck_v3.py"))
        env = dict(os.environ, BBG_WORK=os.path.join(local, "work"), PYTHONDONTWRITEBYTECODE="1")
        for mod in ("pandas", "numpy"):                     # S7-style: the job must not need them
            open(os.path.join(local, "lib", mod + ".py"), "w").write("raise ImportError('blocked in this test')\n")
        try:
            pr = subprocess.run([sys.executable, mock_job], cwd=local, env=env, capture_output=True, text=True,
                                timeout=600)
            pc = subprocess.run([sys.executable, os.path.join(local, "jobs", "b3_datacheck_v3.py")], cwd=local, env=env,
                                capture_output=True, text=True, timeout=600)
        finally:
            for mod in ("pandas", "numpy"):
                os.remove(os.path.join(local, "lib", mod + ".py"))
        ro = pr.stdout.splitlines()
        check("P8a runner form (mock ids): exit 0, header, END line with seconds, empty stderr",
              pr.returncode == 0 and ro[0] == "=== b3_datacheck_v3 ===" and re.match(r"=== END === \d+s$", ro[-1])
              and not pr.stderr, (pr.returncode, pr.stderr[-500:]))
        check("P8b same ROW and COMPARE lines as in process", rows_of(ro) == rows_of(out) and
              [l for l in ro if l.startswith("COMPARE")] == [l for l in out if l.startswith("COMPARE")], "")
        check("P8c job_sha256 line = the mock file's sha256", ("META | job_sha256 | " + sha(mock_job)) in ro, "")
        check("P8d the committed file in runner form on mock stores -> one REFUSED line, exit 0",
              pc.returncode == 0 and pc.stdout.strip() == "DATA CHECK REFUSED | bbg lock v3 | differs from the "
              "registered value" and not pc.stderr, (pc.stdout[:200], pc.stderr[-300:]))

        # ------------------------------------------------------------------------------------------- P9 static
        print("P9 static")
        check("P9a b3_datacheck_v2.py unchanged (sha256 a8474fdb...607228)", sha(JOB2) == V2_SHA, sha(JOB2))
        code_lines = [l for l in src.splitlines() if not l.lstrip().startswith("#")]
        check("P9b v3 imports no pandas, numpy, bbgdata, lsegdata, pickle; no __import__",
              not any(re.match(r"\s*(import|from)\s+(pandas|numpy|bbgdata|lsegdata|pickle)\b", l) for l in code_lines)
              and "__import__" not in src and "read_pickle" not in src, "")
        envs = sorted(set(re.findall(r"environ(?:\.get)?\(\s*\"([A-Z_]+)\"", src)) |
                      set(re.findall(r"environ\[\s*\"([A-Z_]+)\"\s*\]", src)))
        check("P9c the only environment variable read is BBG_WORK", envs == ["BBG_WORK"], envs)
        check("P9d pins in the file = lock v3 / v6 and the new list hashes",
              REG0 == ("72e17ccd3a6df6cb9cb20f06469a6d284e9717f6f71c05f94c823cd849e5c627",
                       "6dd796ae36832ff71327dc0ac2b98490467c0b53a5df14ea8b975efbd6c46e4d") and
              J3.PIN_LIST_SHA == {"untouched_markets.csv": sha(S.NEW_BBG), "lseg_untouched.csv": sha(S.NEW_LSEG)} and
              json.load(open(os.path.join(REPO, "docs", "research", "bbg", "LOCK_v3.json")))["lock_id"] == REG0[0] and
              json.load(open(os.path.join(REPO, "docs", "research", "lseg", "LOCK_LSEG_v6.json")))["lock_id"] == REG0[1],
              "")
        check("P9e 'lib' appears in no path the job builds", "\"lib\"" not in src and "'lib'" not in src, "")
        if keep:
            open(os.path.join(tmp, "b3_datacheck_v3.txt"), "w").write("\n".join(out))
            print("kept:", tmp)
    finally:
        use_ids(*REG0)
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)
    print("B3 DATACHECK V3 SMOKE OK" if not FAILS else "B3 DATACHECK V3 SMOKE FAILED: " + ", ".join(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
