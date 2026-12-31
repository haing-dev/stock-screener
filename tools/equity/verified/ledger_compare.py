"""Rehearsal check (A22 item 5 build, the lead's point 2c of 2026-12-31): on two temporary copies of the sealed ledger,
what a run would seal with the record() of this branch and with the record() of main, from the same outputs of the
last picks run. Prints counts and yes / no only: never a company, a list or a return, and nothing of the ledger's
lines (the record's own log goes to /dev/null: rule 24.6 of the desk system for v_zla).

  python3 tools/equity/verified/ledger_compare.py LEDGER_DIR MAIN_RUN_PY

LEDGER_DIR holds ledger.bin (never written); MAIN_RUN_PY is main's screens/run.py (git show origin/main:screens/run.py).
Needs SCREENS_PASSWORD (and SCREENS_PASSWORD_OLD) as the record step has them. Exit 1 when a screen that main's code
also seals differs.
"""
import contextlib
import copy
import importlib.util
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)


def load_main(path):
    import screens
    spec = importlib.util.spec_from_file_location("screens.run_main", path,
                                                  submodule_search_locations=None)
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "screens"
    sys.modules["screens.run_main"] = mod
    spec.loader.exec_module(mod)
    assert mod.__package__ == screens.__name__
    return mod


def seal_with(rec_fn, outs, src_dir, pw, old):
    tmp = tempfile.mkdtemp()
    if os.path.exists(os.path.join(src_dir, "ledger.bin")):
        shutil.copy(os.path.join(src_dir, "ledger.bin"), os.path.join(tmp, "ledger.bin"))
    with open(os.devnull, "w") as dn, contextlib.redirect_stdout(dn):
        summ = rec_fn(copy.deepcopy(outs), pw, tmp, old=old)
    return tmp, summ


def open_ledger(run, d, pw, old):
    led, _bridged = run._open_ledger(os.path.join(d, "ledger.bin"), pw, old, os.path.join(run.DATA, "site_salt.json"))
    return led


def main(argv):
    from qs.backtest_support import read_json
    from screens import run
    ledger_dir, main_py = argv[1], argv[2]
    pw = os.environ.get("SCREENS_PASSWORD") or ""
    old = [os.environ.get("SCREENS_PASSWORD_OLD") or ""]
    if not pw or not os.path.exists(os.path.join(ledger_dir, "ledger.bin")):
        print("ledger compare: no ledger or no password - nothing compared")
        return 0
    mainrun = load_main(main_py)
    outs = {m.KEY: read_json(os.path.join(run.OUT, "%s.json.gz" % m.KEY)) for m in run.SCREENS}
    outs = {k: v for k, v in outs.items() if v}
    before = open_ledger(run, ledger_dir, pw, old) or {"screens": {}}
    da, _sa = seal_with(mainrun.record, outs, ledger_dir, pw, old)
    db, _sb = seal_with(run.record, outs, ledger_dir, pw, old)
    la, lb = open_ledger(run, da, pw, old), open_ledger(run, db, pw, old)
    bad = 0
    keys = sorted(set(la["screens"]) | set(lb["screens"]))
    print("ledger compare: %d screens in the ledger before, %d after main's record(), %d after this branch's" % (
        len(before["screens"]), len(la["screens"]), len(lb["screens"])))
    for k in keys:
        a, b = la["screens"].get(k), lb["screens"].get(k)
        new = k not in before["screens"]
        if k in before["screens"] or k not in run.fin.KEYS:
            same = json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
            bad += not same
            print("- %s: entry identical %s" % (k, "yes" if same else "NO"))     # no count of a list (rule 24.6)
        else:
            ex = {x: y for x, y in (b or {}).items() if x != "first_list_from"}
            print("- %s (new to the ledger: %s): first lists sealed from %s; apart from that field the entry equals "
                  "main's %s" % (k, "yes" if new else "no", (b or {}).get("first_list_from") or "the module's first "
                  "formation", "yes" if json.dumps(ex, sort_keys=True) == json.dumps(a, sort_keys=True) else "no"))
    others = {x: y for x, y in la.items() if x != "screens"} == {x: y for x, y in lb.items() if x != "screens"}
    print("ledger compare: other top-level fields identical %s; screens that differ %d" % ("yes" if others else "NO", bad))
    return 1 if bad or not others else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
