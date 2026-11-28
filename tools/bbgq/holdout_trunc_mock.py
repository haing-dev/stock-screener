"""Truncation gate of the holdout path (tools/bbgq/lib/holdout.py truncation) on the MOCK loader set of
tests/holdout_smoke.py (invented data to 2016-12; no market data), at the 11 registered dates, plus the look-ahead
control. python3 tools/bbgq/holdout_trunc_mock.py OUT.txt
Dates after the mock's data (2018-12-31, 2022-12-31) compare the whole mock sample (no input after T exists)."""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, "tests"), os.path.join(HERE, "lib"), REPO]
import holdout_smoke as T  # noqa: E402
import holdout as HO  # noqa: E402
import gm_engine as GE  # noqa: E402
from gm import config as CF  # noqa: E402


def main(out_path):
    lines = []
    tok = HO.Unlock(T.FREEZE, tempfile.mkdtemp(prefix="htm_"), lines.append)
    files = T.card_files()
    for label, la in (("mock loaders", False), ("CONTROL: econ signal reads next month", True)):
        M = T.mock_M(lookahead=la)
        a1 = T.a1_mock(T.mock_M())
        h = HO.build(M, a1, tok)
        bk = HO.run(h, CF.A1_INCUMBENT, tok)
        with T.LockPatch(files):
            ci = HO.card_inputs_open(files, tok)
            cn, _h, _r = HO.card_nets(HO.card_view(h, ci, tok))
            lines.append("--- %s" % label)
            ok = HO.truncation(M, a1, files, tok, h, bk, cn, tuple(GE.CUT_DATES) + tuple(HO.HOLDOUT_CUTS),
                               lines.append)
        lines.append("%s holdout truncation (%s)" % ("PASS" if ok else "FAIL", label))
    open(out_path, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
