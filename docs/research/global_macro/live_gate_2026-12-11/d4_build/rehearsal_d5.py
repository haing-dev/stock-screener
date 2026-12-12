"""D5 builder's rehearsal (kept as a record; it ran in the builder's scratch folder, never on the real branches). Starts
from the REAL ledgers (branch gm-live-record at ed25800) and the REAL price store (gm-price-store at 624f2ac), read
from git, plus the frozen inputs and INVENTED later months (tests/gm_sources_smoke.py d5_world). Every record run is the
workflow's command (python -m tools.gm_live.record OUT --raw RAW --store STORE [--d5]) in a subprocess; the store step
is the workflow's 'store append' + 'store verify --prev' (no push). Usage: rehearsal_d5.py WORKDIR
R0  today's state (data to 2026-12-11, run date 2026-12-12): --d5 on and off from the same inputs
R1  'on the 4th' (run date 2027-01-04, data to 2027-01-04): the Fed's 17 files end 2026-12-31 (the H.10 week of 4-8
    January is not out), gold's daily futures file ends 2026-12-31; on and off from the same inputs
R2  R1's inputs again, after R1 (on)
R3  a run after 11 January (run date 2027-01-12, data to 2027-01-11, every file complete), after R2
One invented world (data to 2027-01-11) is built; the worlds of R0 and R1 are that world cut at their run's data date
(daily files cut after it; monthly files after the month before; the Yahoo monthly files keep their bars of finished
months and get the current month's rows), so finished months have the same prices in every run.
"""
import csv
import gzip
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
sys.path.insert(0, os.path.join(REPO, "tests"))
sys.path.insert(0, REPO)
import gm_sources_smoke as T  # noqa: E402
from tools.gm_live import record as RC  # noqa: E402

W = sys.argv[1]
os.makedirs(W, exist_ok=True)
LEDGER_COMMIT, STORE_COMMIT = "ed25800", "624f2ac"


def derive(src, dst, upto):
    """The world `src` as it would look on `upto` (see the docstring)."""
    import pandas as pd
    from tools.gm_live import store as ST
    copytree(src, dst)
    upto = pd.Timestamp(upto)
    cur = upto.to_period("M")
    scope = {n for n, _w in ST.scope()}
    for dp, _d, fs in os.walk(dst):
        for f in fs:
            if not f.endswith(".csv"):
                continue
            p = os.path.join(dp, f)
            if f in scope:
                x = pd.read_csv(p)
                d = pd.to_datetime(x["date"])
                keep = x[d < cur.start_time]
                now = x[d.dt.to_period("M") == cur]
                v = now["value"].iloc[0] if len(now) else keep["value"].iloc[-1]
                rows = list(zip(keep["date"], keep["value"])) + [(str(cur) + "-01", v), (upto.strftime("%Y-%m-%d"), v)]
                open(p, "w").write("date,value\n" + "".join("%s,%s\n" % r for r in rows))
                continue
            try:
                x = pd.read_csv(p)
                monthly = list(x.columns)[:2] == ["date", "value"] and len(x) and \
                    (pd.to_datetime(x["date"], errors="coerce").dt.day == 1).all()
            except Exception:                                   # noqa: BLE001
                monthly = False
            T.cut_after(p, (cur - 1).end_time.normalize() if monthly else upto)
    return dst


def git(*a, cwd=REPO):
    return subprocess.run(["git"] + list(a), cwd=cwd, capture_output=True, check=True).stdout


def extract(commit, dst, git_repo=False):
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst)
    tarfile.open(fileobj=io.BytesIO(git("archive", commit))).extractall(dst, filter="data")
    if git_repo:
        for a in (("init", "-q", "-b", "gm-price-store"), ("add", "-A"),
                  ("-c", "user.name=rehearsal", "-c", "user.email=none", "commit", "-q", "-m", "copy of " +
                   commit)):
            git(*a, cwd=dst)
    return dst


def copytree(src, dst):
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, symlinks=False)
    return dst


def ledgers_into(out, src):
    os.makedirs(out, exist_ok=True)
    for f in ("ledger.csv.gz", "returns.csv", "lines.json"):
        if os.path.exists(os.path.join(src, f)):
            shutil.copy(os.path.join(src, f), os.path.join(out, f))


def record(tag, raw, store, ledgers, today, d5, dry=False):
    out = os.path.join(W, "out_" + tag)
    shutil.rmtree(out, ignore_errors=True)
    ledgers_into(out, ledgers)
    cmd = [sys.executable, "-m", "tools.gm_live.record", out, "--raw", raw, "--store", store, "--today", today,
           "--run-id", "reh-" + tag] + (["--d5"] if d5 else []) + (["--dry-run"] if dry else [])
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    open(out + ".log", "w").write(p.stdout + p.stderr)
    return out, p.returncode


def store_step(store, out):
    """The workflow's store step without the push. -> printed text."""
    prev = copytree(store, store + "_prev")
    shutil.rmtree(os.path.join(prev, ".git"), ignore_errors=True)
    txt = ""
    if os.path.exists(os.path.join(out, "d4_append.csv")):
        for a in (["append", store, os.path.join(out, "d4_append.csv")], ["verify", store, "--prev", prev]):
            p = subprocess.run([sys.executable, "-m", "tools.gm_live.store"] + a, cwd=REPO, capture_output=True,
                               text=True)
            txt += p.stdout + p.stderr
        git("add", "-A", cwd=store)
        git("-c", "user.name=rehearsal", "-c", "user.email=none", "commit", "-q", "--allow-empty", "-m", "append " + out,
            cwd=store)
    else:
        txt = "no d4_append.csv (nothing to store)\n"
    return txt


def rows(out):
    return list(csv.reader(open(os.path.join(out, "returns.csv"), encoding="utf-8")))


def new_rows(out, before):
    r = rows(out)
    return r[len(rows(before)) if before and os.path.exists(os.path.join(before, "returns.csv")) else 1:]


def health(out):
    return json.load(open(os.path.join(out, "health.json")))["flags"]


def appended(out):
    p = os.path.join(out, "d4_append.csv")
    return list(csv.reader(open(p)))[1:] if os.path.exists(p) else []


def ledger_bytes(out):
    p = os.path.join(out, "ledger.csv.gz")
    return gzip.decompress(open(p, "rb").read()) if os.path.exists(p) else b""


def compare(on, off):
    a, b = rows(on), rows(off)
    diff = [(x[:3], x[3:6], y[3:6]) for x, y in zip(a, b) if x[:6] != y[:6]]
    return {"rows on/off": (len(a), len(b)), "rows that differ (month, period, line | on | off)": diff,
            "ledger identical": ledger_bytes(on) == ledger_bytes(off),
            "append on/off": (len(appended(on)), len(appended(off))),
            "append rows only off": [r[:2] for r in appended(off) if r[:2] not in [x[:2] for x in appended(on)]]}


rec0 = extract(LEDGER_COMMIT, os.path.join(W, "rec0"))
st_real = extract(STORE_COMMIT, os.path.join(W, "store_real"), git_repo=True)
card = T.GS._card_files()
report = {}
# ---- R0: today's state
w3 = T.d5_world(os.path.join(W, "world_r3"), card, end="2027-01-11")
w0 = derive(w3, os.path.join(W, "world_r0"), "2026-12-11")
r0_on, rc0a = record("r0_on", copytree(w0, w0 + "_on"), copytree(st_real, os.path.join(W, "st_r0_on")), rec0,
                     "2026-12-12", True)
r0_off, rc0b = record("r0_off", copytree(w0, w0 + "_off"), copytree(st_real, os.path.join(W, "st_r0_off")), rec0,
                      "2026-12-12", False)
report["R0"] = {"exit": (rc0a, rc0b), **compare(r0_on, r0_off), "flags on": [f["id"] for f in health(r0_on)],
                "flags off": [f["id"] for f in health(r0_off)]}
st = os.path.join(W, "st_r0_on")
report["R0 store step"] = store_step(st, r0_on)
# ---- R1: on the 4th
w1 = derive(w3, os.path.join(W, "world_r1"), "2027-01-04")
T._cut_dex(w1, "2026-12-31")
for p in T.raw_files(w1, "D_GC_F.csv"):
    T.cut_after(p, "2026-12-31")
st1_off = copytree(st, os.path.join(W, "st_r1_off"))
r1_on, rc1a = record("r1_on", copytree(w1, w1 + "_on"), st, r0_on, "2027-01-04", True)
r1_off, rc1b = record("r1_off", copytree(w1, w1 + "_off"), st1_off, r0_on, "2027-01-04", False)
report["R1"] = {"exit": (rc1a, rc1b), "new rows (on)": new_rows(r1_on, r0_on), **compare(r1_on, r1_off),
                "flags on": [(f["id"], f["level"], f["text"]) for f in health(r1_on) if f["id"] in
                             ("early_source", "dead_source")],
                "append on": appended(r1_on)}
st1_dry = copytree(st, os.path.join(W, "st_r1_dry"))
r1_dry, rc1d = record("r1_dry", copytree(w1, w1 + "_dry"), st1_dry, r0_on, "2027-01-04", True, dry=True)
report["R1 dry run (--store --d5 --dry-run, as gm_live_d4_dry.yml)"] = {
    "exit": rc1d, "returns.csv / ledger unchanged": rows(r1_dry) == rows(r0_on) and ledger_bytes(r1_dry) ==
    ledger_bytes(r0_on), "store unchanged": git("status", "--porcelain", cwd=st1_dry) == b"",
    "status head": open(os.path.join(r1_dry, "status.md")).read().splitlines()[:6]}
report["R1 store step"] = store_step(st, r1_on)
# ---- R2: the same inputs again
r2, rc2 = record("r2", copytree(w1, w1 + "_r2"), st, r1_on, "2027-01-04", True)
report["R2"] = {"exit": rc2, "new rows": new_rows(r2, r1_on), "ledger identical to R1": ledger_bytes(r2) ==
                ledger_bytes(r1_on), "append": appended(r2)}
report["R2 store step"] = store_step(st, r2)
# ---- R3: complete
r3, rc3 = record("r3", copytree(w3, w3 + "_r3"), st, r2, "2027-01-12", True)
report["R3"] = {"exit": rc3, "new rows": new_rows(r3, r2), "append": appended(r3),
                "flags": [(f["id"], f["level"]) for f in health(r3) if f["id"] in ("early_source", "dead_source")]}
report["R3 store step"] = store_step(st, r3)
report["store files after R3 (Y_GC_F.csv tail)"] = open(os.path.join(st, "Y_GC_F.csv")).read().splitlines()[-4:]
json.dump(report, open(os.path.join(W, "rehearsal_d5.json"), "w"), indent=1, default=str)
for k, v in report.items():
    print("==", k)
    print(json.dumps(v, indent=1, default=str) if not isinstance(v, str) else v)
print("tool", RC.D5_VERSION)
