"""Recheck of part 4 (CHECK_PART4_CODE.md, RECHECK section): 4.20 item 5 (cocoa, a set-aside market, void from the
start). Plants cocoa files in every store folder part 4 reads, traces every file the code opens, and edits void.json
in a scratch copy. Never prints a value; reports only which files were opened and pass / fail.

    python3 tools/forecast_power/check/cocoa_check.py [RAW_DIR]   (RAW_DIR = a real raw store for the board trace)
"""
import builtins
import datetime as dt
import io
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import forecasts_fixtures as FX  # noqa: E402

OPENED = []
_open, _io_open = builtins.open, io.open


def _trace(f, *a, **k):
    if isinstance(f, (str, bytes, os.PathLike)):
        OPENED.append(os.fsdecode(f))
    return _open(f, *a, **k)


def cocoa_like(p):
    b = os.path.basename(p).upper()
    return "CC_F" in b or "CC=F" in b or "COCOA" in b


def main(raw=None):
    from macro.forecasts import cycle as CY, data as D, events as E, fetch as FE
    ok = True
    t = tempfile.mkdtemp(prefix="cocoa_")
    mon, fc = FX.make(t, start=dt.date(1995, 1, 3), end=dt.date(2026, 12, 18))
    for d in (mon, fc):                                      # cocoa files planted everywhere part 4 reads
        for fn in ("D_CC_F.csv", "CC_F.csv", "Y_CC_F.csv"):
            FX._w(os.path.join(d, fn), [(dt.date(2020, 1, 2) + dt.timedelta(days=k), 2500.0 + k) for k in range(1500)])
    builtins.open = io.open = _trace
    try:
        prep = CY.prepare(mon, fc, dt.date(2026, 12, 18), {"cycle": "t"})
    finally:
        builtins.open, io.open = _open, _io_open
    opened = sorted({p for p in OPENED if cocoa_like(p)})
    asked = [e["id"] for e in prep["sheet"]["events"]]
    r1 = not opened and "CC_F" not in prep["sheet"]["series"] and not any("COCOA" in x for x in asked) \
        and not any("COCOA" in k for k in prep["rates"]) and len(asked) <= 40
    print("A1 prepare with cocoa files planted: cocoa files opened %s; CC_F on sheet %s; cocoa events asked %s; "
          "cocoa rates %s; events on the sheet %d -> %s" % (opened, "CC_F" in prep["sheet"]["series"],
                                                            [x for x in asked if "COCOA" in x],
                                                            [k for k in prep["rates"] if "COCOA" in k], len(asked),
                                                            "PASS" if r1 else "FAIL"))
    ok &= r1
    try:
        D.Data(mon, fc, D.series_map(E.load()[0])).rows("CC_F")
        r2 = False
    except D.RefusedSeries:
        r2 = True
    print("A2 Data.rows('CC_F') refused: %s" % r2)
    ok &= r2
    asked_syms = []
    FE.run(os.path.join(t, "fetch_out"), log=lambda *a: None, sleep=0,
           fred=lambda s: (asked_syms.append(s), [("2020-01-%02d" % k, 1.0) for k in range(1, 20)])[1],
           yahoo=lambda s: (asked_syms.append(s), [("2020-01-%02d" % k, 1.0) for k in range(1, 20)])[1])
    r3 = not any("CC" in s.upper() for s in asked_syms) and not any(cocoa_like(x) for x in os.listdir(os.path.join(t, "fetch_out")))
    print("A3 fetch: %d downloads asked, cocoa among them %s, cocoa file written %s -> %s" % (
        len(asked_syms), [s for s in asked_syms if "CC" in s.upper()],
        [x for x in os.listdir(os.path.join(t, "fetch_out")) if cocoa_like(x)], "PASS" if r3 else "FAIL"))
    ok &= r3
    # planted event edit: a cocoa event taken out of void.json must stop the cycle, not read cocoa
    vj = os.path.join(t, "void.json")
    j = json.load(open(E.VOID_PATH))
    j["void"] = [x for x in j["void"] if x != "C5_COCOA_UP"]
    json.dump(j, open(vj, "w"))
    try:
        E.effective(E.load()[0], path=vj)
        r4 = False
    except ValueError:
        r4 = True
    j["refused_series"] = []
    json.dump(j, open(vj, "w"))
    ev2 = E.effective(E.load()[0], path=vj)
    r5 = any(e["id"] == "C5_COCOA_UP" for e in ev2["events"])          # with BOTH lists edited the event comes back:
    print("A4 a cocoa event taken out of void.json (series still refused) stops the cycle: %s" % r4)
    print("A5 with void.json AND refused_series both edited the event would come back (guarded only by review of the "
          "file, by the refusal in data.py of REFUSED read from the same file, and by the test): %s" % r5)
    ok &= r4
    if raw:
        from macro.monitor import board as B
        OPENED.clear()
        builtins.open = io.open = _trace
        try:
            B.compute(raw, cut="2026-11-13")
        finally:
            builtins.open, io.open = _open, _io_open
        op = sorted({os.path.relpath(p, raw) for p in OPENED if p.startswith(raw) and cocoa_like(p)})
        print("A6 board block on the real raw store (research/Y_CC_F.csv present: %s): cocoa files opened %s -> %s" % (
            os.path.exists(os.path.join(raw, "research", "Y_CC_F.csv")), op, "PASS" if not op else "FAIL"))
        ok &= not op
    shutil.rmtree(t)
    print("COCOA CHECK %s" % ("PASS" if ok else "FAIL"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
