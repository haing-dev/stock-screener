"""postb2_trunc_mock: the post-B2 overlay truncation gate (gm/CHANGES.md "Post-B2" item 14) in the cloud, on the
synthetic panel and invented card inputs of tests/b2_mocks.py (no LSEG, Bloomberg or FRED value; values planted after
2010). At the 8 cut dates of gm_engine.CUT_DATES every B2 rule stage and every overlay stage (trigger P&L per group,
factors per cell, overlay positions, gross, net) is rebuilt with every input dated after T removed and compared with the
full run; then the planted look-ahead (a trigger reading next month's return, card 4: next day's) must FAIL.
Prints PASS / FAIL and counts only. The PC job gm_postb2_v1 runs the same gate on the registered inputs before any
statistic.
python3 tools/bbgq/postb2_trunc_mock.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [REPO, os.path.join(HERE, "lib"), os.path.join(REPO, "tools", "lseg"), os.path.join(REPO, "tests")]

import b2_batch as B2  # noqa: E402
import b2_batch_smoke as SM  # noqa: E402
import b2_mocks as M  # noqa: E402
import gm_engine as GE  # noqa: E402
import postb2 as PS  # noqa: E402

if __name__ == "__main__":
    m = M.inputs(late=True)
    b = SM.build(m)

    def bc(plant):
        return lambda T: PS.build_cut(T, b["R"], b["D"], b["gspc"], m["ci"], b["fxv"], b["tb3"], b["eps"], plant=plant)
    ok, res = B2.truncation(bc(None), GE.CUT_DATES, print, label="POSTB2 TRUNC")
    c1, _r = B2.truncation(bc("next_return"), GE.CUT_DATES[-2:-1], print, label="CONTROL next_return")
    # inside a card 4 R1 window (1984-12-31 is a Monday between end-October and mid-January): the daily control too
    c2, r2 = B2.truncation(bc("next_return"), ("1984-12-31",), print, label="CONTROL next_return (card 4 window)")
    d4 = any(k.startswith("card 4") for k, _n in r2["1984-12-31"][0])
    print("CONTROL next_return at 1984-12-31 | a card 4 stage differs: %s" % ("yes" if d4 else "NO"))
    c1 = c1 or c2 or not d4
    print("%s | %s | mock inputs (invented) | cut dates %d | stages per date %d | POSTB2 TRUNCATION %s | control %s" % (
        PS.VERSION, GE.VERSION, len(GE.CUT_DATES), next(iter(res.values()))[1], "PASS" if ok else "FAIL",
        "FAIL as required" if not c1 else "DID NOT FAIL"))
