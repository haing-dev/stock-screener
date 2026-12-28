"""The eleventh line 'risk' leaves the ten lines unchanged (gm/CHANGES.md risk candidate gm-3.0.0-risk, ADDENDUM item a:
"The ten existing lines must stay bit-identical with the line added (tested)").

Runs the engine part of the strategy record (tools/gm_live/record.py engine_lines: book, BASE and the four pods alone,
on the live data entries) on a raw store twice in one process: without the line and with it (the risk run last, the
gm_risk wrappers installed only around it), and compares every engine line's net series and positions bit for bit.
The four card rules are computed after the engine runs and never pass through the wrappers (record.run_risk checks
that the wrappers are removed). Prints GATE R of the line 'risk' against the deciding run's saved series.
Slow (several engine runs on the full panel): not part of tests/run_tests.py.

    python3 tests/gm_record_risk_identity.py [--raw cache/macro/raw] [--risk2]
With --risk2 (gm/CHANGES.md risk2 entry item 9) a third run adds the twelfth line 'risk2' after 'risk' and every key of
the six engine runs and of 'risk' is compared with the run without it; GATE R of 'risk2' is printed as PASS / FAIL with
its month counts only.
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib")):
    if p not in sys.path:
        sys.path.insert(0, p)

import pandas as pd  # noqa: E402

from tools.gm_live import live as L  # noqa: E402
from tools.gm_live import record as RC  # noqa: E402


def same(a, b):
    if isinstance(a, pd.Series):
        return a.equals(b)
    return a.equals(b)


def run_same(a, b):
    """Every key of two engine runs equal (frames / series bit for bit, other values by ==)."""
    if set(a) != set(b):
        return False
    for k in a:
        x, y = a[k], b[k]
        if isinstance(x, (pd.Series, pd.DataFrame)):
            if not (type(x) is type(y) and x.equals(y)):
                return False
        elif isinstance(x, dict):
            if not (isinstance(y, dict) and run_same(x, y)):
                return False
        else:
            try:
                if not (x == y):
                    return False
            except Exception:  # noqa: BLE001
                if x is not y:
                    return False
    return True


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.path.join(ROOT, "cache", "macro", "raw"))
    ap.add_argument("--risk2", action="store_true", help="also add the twelfth line 'risk2' and compare the eleven")
    a = ap.parse_args(argv)
    M = L.setup(a.raw)
    _ra, _rfa, A = RC.engine_lines(M, a.raw, None, risk=False, risk2=False)
    _rb, _rfb, B = RC.engine_lines(M, a.raw, None, risk=True, risk2=False)
    from tools.gm_risk import risk as RK
    fails = []
    for k in ("book", "base") + RC.PODS:
        ok_net = same(A[k]["net"], B[k]["net"])
        ok_pos = same(A[k]["pos"], B[k]["pos"])
        print("%-6s net identical %s | positions identical %s | months %d" % (k, ok_net, ok_pos, A[k]["net"].notna().sum()))
        if not (ok_net and ok_pos):
            fails.append(k)
    if a.risk2:            # gm/CHANGES.md risk2 entry item 9: the eleven lines with the twelfth line 'risk2' added
        _rc, _rfc, C = RC.engine_lines(M, a.raw, None, risk=True, risk2=True)
        for k in ("book", "base") + RC.PODS + (RC.RISK,):
            ok = run_same(B[k], C[k])
            print("risk2 added: %-6s every key of the run identical %s" % (k, ok))
            if not ok:
                fails.append("risk2:" + k)
        g2 = RC.gate_r_risk2({RC.RISK2: C[RC.RISK2]["net"]})
        print("GATE R of the line 'risk2' (against %s): %s | months %d | missing %d (figures not printed: risk2 live "
              "build rule)" % (os.path.relpath(RC.RISK2_REF, ROOT), "PASS" if g2["ok"] else "FAIL", g2["months"],
                               g2["missing"]))
    print("wrappers installed after the runs: %s" % RK.is_installed())
    if RK.is_installed():
        fails.append("wrappers")
    g = RC.gate_r_risk({RC.RISK: B[RC.RISK]["net"]})
    print("GATE R of the line 'risk' (against %s): %s | months %d | missing %d | non-zero %d | corr %s | largest diff %s "
          "| mean diff %s" % (os.path.relpath(RC.RISK_REF, ROOT), "PASS" if g["ok"] else "FAIL", g["months"],
                              g["missing"], g["nonzero"], "%.5f" % g["corr"] if g.get("corr") is not None else "n/a",
                              "%.5f" % g["maxdiff"] if g.get("maxdiff") is not None else "n/a",
                              "%.5f" % g["meandiff"] if g.get("meandiff") is not None else "n/a"))
    print("SIX ENGINE LINES IDENTICAL WITH THE RISK LINE ADDED (book, base, trend, carry, econ, value); the four card "
          "lines run after the risk run and are not compared here (no card inputs in the cached store)" if not fails
          else "DIFFERENCES: %s" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
