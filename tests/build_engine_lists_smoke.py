"""Smoke test for check M1 of the seal entry (docs/research/b3/CHECK_SEAL_CODE.md section 9): tools/bbgq/build_engine.py
must ship the OLD set-aside lists (lock v2 / lock v5, frozen in tests/data) into engine_pkg/lib = local\\lib, never the
repo's new lists, and must refuse to build otherwise. Names and hashes only; no data.

  E1 copy_libs into an empty folder: untouched_markets.csv and lseg_untouched.csv = the old registered sha256; every
     other shipped file byte-equal to its repo source; the repo's NEW lists are not shipped under any name
  E2 LIBS and the LSEG copy loop name no set-aside list (a list added to LIBS -> SystemExit)
  E3 a frozen copy that is not the old list -> SystemExit before anything is shipped under the list name
  E4 check_shipped_lists: the new list in lib -> SystemExit; a missing list -> SystemExit; the old lists -> passes
  E5 main() calls copy_libs and check_shipped_lists before DEPLOY.txt is written (source order)

python3 tests/build_engine_lists_smoke.py     prints "BUILD ENGINE LISTS SMOKE OK"
"""
import ast
import hashlib
import importlib.util
import os
import shutil
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BE_PATH = os.path.join(REPO, "tools", "bbgq", "build_engine.py")
OLD = {"untouched_markets.csv": "95bce64e4313716abc0297796272db77b4a5ed505c0f90a0f2e553ae92395454",
       "lseg_untouched.csv": "17ec5fb38c2cc3b3f337adac2478d04c100fb949bcbcfe159fd53f26ef705185"}
NEW = {"untouched_markets.csv": os.path.join(REPO, "tools", "bbgq", "untouched_markets.csv"),
       "lseg_untouched.csv": os.path.join(REPO, "tools", "lseg", "lseg_untouched.csv")}
FAILS = []


def check(name, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "  (%s)" % str(detail)[:600]))
    if not cond:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load():
    spec = importlib.util.spec_from_file_location("build_engine_m1", BE_PATH)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def exits(fn, *a):
    try:
        fn(*a)
    except SystemExit:
        return True
    return False


def main():
    BE = load()
    tmp = tempfile.mkdtemp(prefix="be_lists_")
    try:
        lib = os.path.join(tmp, "lib")
        os.makedirs(lib)
        BE.copy_libs(lib)
        got = {n: sha(os.path.join(lib, n)) for n in OLD if os.path.exists(os.path.join(lib, n))}
        check("E1 shipped set-aside lists = the old registered lists (lock v2 / v5)", got == OLD, got)
        new_sha = {sha(p) for p in NEW.values()}
        shipped = {f: sha(os.path.join(lib, f)) for f in os.listdir(lib)}
        check("E1 the repo's new lists are not shipped under any name", not (set(shipped.values()) & new_sha), "")
        src = {}
        for rel in BE.LIBS + [r for r in BE.OPTIONAL_LIBS if os.path.exists(os.path.join(BE.HERE, r))]:
            src[os.path.basename(rel)] = os.path.join(BE.HERE, rel)
        ld = os.path.join(REPO, "tools", "lseg")
        for f in os.listdir(ld):
            if f not in BE.LIST_NAMES and (f in ("lsegdata.py", "lseg_rules.py") or
                                           (f.startswith("lseg_") and f.endswith(".csv"))):
                src[f] = os.path.join(ld, f)
        bad = [f for f in shipped if f not in OLD and (f not in src or shipped[f] != sha(src[f]))]
        check("E1 every other shipped file byte-equal to its repo source (%d files)" % (len(shipped) - 2),
              not bad and set(shipped) == set(src) | set(OLD), (bad, sorted(set(shipped) ^ (set(src) | set(OLD)))))

        check("E2 LIBS names no set-aside list", not [r for r in BE.LIBS if os.path.basename(r) in BE.LIST_NAMES], "")
        orig_libs = list(BE.LIBS)
        BE.LIBS.append("untouched_markets.csv")
        lib2 = os.path.join(tmp, "lib2")
        os.makedirs(lib2)
        check("E2 a list added to LIBS -> SystemExit", exits(BE.copy_libs, lib2), "")
        BE.LIBS[:] = orig_libs

        orig_frozen = dict(BE.FROZEN_LISTS)
        BE.FROZEN_LISTS["untouched_markets.csv"] = (NEW["untouched_markets.csv"], OLD["untouched_markets.csv"])
        lib3 = os.path.join(tmp, "lib3")
        os.makedirs(lib3)
        stop = exits(BE.copy_libs, lib3)
        check("E3 frozen source = the new list -> SystemExit, nothing shipped under the list name",
              stop and not os.path.exists(os.path.join(lib3, "untouched_markets.csv")), os.listdir(lib3))
        BE.FROZEN_LISTS.clear()
        BE.FROZEN_LISTS.update(orig_frozen)

        lib4 = os.path.join(tmp, "lib4")
        shutil.copytree(lib, lib4)
        check("E4 old lists in lib -> check passes", not exits(BE.check_shipped_lists, lib4), "")
        shutil.copy(NEW["untouched_markets.csv"], os.path.join(lib4, "untouched_markets.csv"))
        check("E4 the new Bloomberg list in lib -> SystemExit", exits(BE.check_shipped_lists, lib4), "")
        shutil.copytree(lib, os.path.join(tmp, "lib5"))
        lib5 = os.path.join(tmp, "lib5")
        shutil.copy(NEW["lseg_untouched.csv"], os.path.join(lib5, "lseg_untouched.csv"))
        check("E4 the new LSEG list in lib -> SystemExit", exits(BE.check_shipped_lists, lib5), "")
        os.remove(os.path.join(lib5, "lseg_untouched.csv"))
        check("E4 a missing list -> SystemExit", exits(BE.check_shipped_lists, lib5), "")

        s = open(BE_PATH, encoding="utf-8").read()
        body = s[s.index("def main():"):]
        tree = ast.parse(s)
        mainf = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
        calls = {}
        for n in ast.walk(mainf):                      # real calls only: a commented-out line is not a node (S2 B4)
            if isinstance(n, ast.Call):
                f = n.func
                nm = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
                if nm in ("copy_libs", "check_shipped_lists"):
                    calls.setdefault(nm, []).append(n.lineno)
                if nm == "open" and any(isinstance(a, ast.Call) and any(isinstance(c, ast.Constant) and
                                                                        c.value == "DEPLOY.txt" for c in a.args)
                                        for a in n.args):
                    calls.setdefault("deploy", []).append(n.lineno)
        ok5 = calls.get("copy_libs") and calls.get("check_shipped_lists") and calls.get("deploy") and \
            min(calls["copy_libs"]) < max(calls["check_shipped_lists"]) < min(calls["deploy"])
        check("E5 main() (ast): copy_libs, then check_shipped_lists, then the DEPLOY.txt write", bool(ok5), calls)
        check("E5 main() copies no lseg_*.csv itself (only copy_libs does)", "lseg_dir" not in body, "")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("BUILD ENGINE LISTS SMOKE OK" if not FAILS else "BUILD ENGINE LISTS SMOKE FAILED: " + ", ".join(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
