"""site_rules_interim: the INTERIM per-market rules file for the site v3 from the sealed free-data run in the cloud
(design months 1975-01..2010-12 only, public data, no A1 vendor cells: added = {}), written with the same lib
(tools/bbgq/lib/site_export3.py) and the same writer as the PC parser (tools/bbgq/site_rules_from_report.py), so the files
have the final form. gm/CHANGES.md "Site v3", item 3. It differs from the book as run in the 4 admitted Bloomberg
commodity cells; the PC export replaces it entirely.

python3 tools/bbgq/site_rules_interim.py [OUT_DIR]
  OUT_DIR  default: the scratch folder x3_interim (never gm/site_data unless named explicitly)

Run pattern as tools/gm_site_data/context.py positions(): gm_engine.run(seal=True), then gm.execution.run_k1 with
seal=SL.DESIGN on the sealed inputs (NYSE days from ^GSPC read under the 2010-12-31 loader cut); the theme readings are
read under the same loader cut. Every gate of the PC job that does not need the PC (2-5, 7, 8, the printed form and the sign agreement) is
run and printed; any FAIL -> nothing written."""
import contextlib
import io
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [REPO, os.path.join(HERE, "lib"), HERE]
DEFAULT_OUT = "/tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/scratchpad/x3_interim"

import pandas as pd  # noqa: E402

import gm_engine as GE  # noqa: E402
import repairs as RP  # noqa: E402
import site_export2 as X2  # noqa: E402
import site_export3 as X3  # noqa: E402
import site_rules_from_report as SR  # noqa: E402


def main(argv):
    out = argv[1] if len(argv) > 1 else DEFAULT_OUT
    from gm import book as B
    from gm import config as CF
    from gm import execution as EX
    from gm import seal as SL
    t0 = time.time()
    res = GE.run(seal=True)
    M = GE.setup()
    T = SL.resolve(SL.DESIGN)
    with GE.Cut(M, str(T.date())), contextlib.redirect_stdout(io.StringIO()):
        gspc = M["DL"].yahoo_daily("^GSPC")
        th = X3.econ_readings(M["G"].themes, res["R"])
    gspc, th = SL.cut_inputs(T, gspc, th)
    J = CF.A1_INCUMBENT
    R, D, S = res["R"], res["D"], res["S"]
    with contextlib.redirect_stdout(io.StringIO()):
        bk = EX.run_k1(R, J, D, S, EX.nyse_days(gspc=gspc), seal=SL.DESIGN)
    cp = X3.config_problems(J)
    mf = X3.market_frame(B, None, bk, R, J, D, S, {}, th)
    dc = RP.decompose(R, J, D, S, bk)
    v2f = X2.month_frame(bk, dc)[0]
    a, b = X3.START, X3.DESIGN_END
    g2 = X3.gate_sums(mf, v2f, a, b)
    g3 = X3.gate_trend(mf, a, b)
    g4 = X3.gate_econ(mf, a, b)
    g5 = X3.gate_carry_value(mf, a, b)
    dv = RP.max_abs_diff(mf["vol_fp"].reindex(index=mf["vol"].index, columns=mf["vol"].columns), mf["vol"])
    rows = X3.long_rows(mf, a, b, lambda p: "design")
    ml = X3.mk_lines(rows)
    pr = X3.parse_lines(ml)
    eq = X3.export_equal(rows, pr)
    leaks = X3.masked_leaks(rows, pr)
    pf = X3.printed_form(pr)
    gl = X3.gate_lines(pr, v2f, v2f, a, b)
    nrisk = X3.risk_masked(rows)
    print("config problems %d | volatility source diff %.1e / %d" % (len(cp), dv[0], dv[1]))
    print("gate 2 per-market sums = v2 frame: %s | months %d | max diff %.1e | pattern %d" % g2)
    print("gate 3 trend: %s | cells %d | readings %.1e | trend_signal %.1e | missing %d" % g3)
    print("gate 4 econ: %s | cells %d | readings %.1e | S['E'] %.1e | missing %d" % g4)
    print("gate 5 carry / value: %s | %s" % (g5[0], g5[1]))
    for r_, v in X3.sign_agreement(mf, a, b).items():
        print("sign agreement %s: n %d share %.4f" % ((r_,) + v))
    print("gate 8 export = source: %s | cells %d | 4-dec %.1e | 6-dec %.1e | mismatches %d" % eq)
    print("scores re-formed from the printed fields alone: %s | %s" % (X3.printed_ok(pf), " | ".join(
        "%s: compared %d, differ %d, not decidable %d" % ((r_,) + v) for r_, v in pf.items())))
    print("gate 7 masked leaks %d | masked market-months %d" % (leaks, sum(X3.masked_counts(rows).values())))
    print("lines = v2 frame (MK): %s | months %d | cells %d | max diff %.1e | failures %d" % gl)
    print("no masked risk reading: lines %d" % nrisk)
    ok = not cp and dv == (0.0, 0) and g2[0] and g3[0] and g4[0] and g5[0] and eq[0] and leaks == 0 and \
        X3.printed_ok(pf) and gl[0] and nrisk == 0
    if not ok:
        print("FAIL: nothing written")
        return 1
    has_e = {x[2] for x in rows if x[3]["s_econ"] == x[3]["s_econ"]}
    mrows = X3.market_table(sorted({x[2] for x in rows}, key=list(bk["pos"].columns).index), has_e)
    mkt = SR.parse_mkt(X3.mkt_lines(mrows))
    SR.LAST = str(X3.DESIGN_END)
    rws = SR.parse_mk(ml, {r[0] for r in mkt})
    SR.write(rws, mkt, out, comment=SR.INTERIM_NOTE)
    print("MK lines %d | text %d bytes | months %d (%s..%s) | markets %d | wrote %s | %.0fs" % (
        len(ml), sum(len(x) + 1 for x in ml), len({x[0] for x in rows}), rows[0][0], rows[-1][0], len(mkt), out,
        time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
