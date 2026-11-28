"""Holdout power of the six-criterion set (gm/CHANGES.md "Holdout run (one time)", 2026-11-28) against the four-criterion
set of TESTING_PROTOCOL 7.9 item 3, on SYNTHETIC books only (no market data is read).

python3 tools/power/holdout_q_power.py [--reps N]

Generators, seeds and book convention are those of tools/power/power_3_3.py part holdout (10% volatility, GARCH(1,1)
Student-t5 calibrated generator with AR 0.1 = power_3_3.GEN, and the Gaussian iid control; true Sharpe 0 / 0.4 / 0.8 /
1.2; S&P correlation drawn at true 0 and 0.2 as power_3_3 does). The functions are imported from power_3_3 unchanged.
Criteria as registered (the four of 7.9 item 3 and Q1, Q2 of the holdout entry):
  C1 net Sharpe >= 0.3; C2 worst fall > -25% (peak-to-trough of the compounded index, the starting level 1 counts as a
  peak); C3 correlation with the S&P <= 0.3; C4 calendar 2022 compounded return > 0 (months 133-144 of the window from
  2011-01); Q1 share of complete calendar quarters with a positive compounded return >= 0.5; Q2 worst complete calendar
  quarter > -12.5%.
Window lengths: 189 months (2011-01..2026-09, power s3.8) and 190 months (2011-01..2026-10).
Output: docs/research/power/csv/holdout_q.csv and the table printed.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import power_3_3 as PW  # noqa: E402

SRS = (0.0, 0.4, 0.8, 1.2)
GENS = (("GARCH-t5 (calibrated)", PW.GEN), ("Gaussian iid", dict(df=None, a=0, b=0, ar=0.0)))


def maxdd_from_one(y):
    c = np.cumprod(1 + y, axis=1)
    c = np.concatenate([np.ones((c.shape[0], 1)), c], axis=1)
    return (c / np.maximum.accumulate(c, axis=1) - 1).min(1)


def quarters(y):
    nq = y.shape[1] // 3
    q = np.prod(1 + y[:, :nq * 3].reshape(y.shape[0], nq, 3), axis=2) - 1
    return q


def cell(gen_lab, gen, s, months, R, rho_spx):
    rng = PW.rng_for("holdout_q|%s|%.1f|%d|%.1f" % (gen_lab, s, months, rho_spx))
    e = PW.garch_t(rng, (R,), months, df=gen["df"], a=gen["a"], b=gen["b"], ar=gen["ar"])
    y = e * PW.MV + s * PW.VOL / 12
    sr = PW._sr(y)
    dd = maxdd_from_one(y)
    y22 = np.prod(1 + y[:, 132:144], axis=1) - 1
    spx = rho_spx * e + np.sqrt(1 - rho_spx * rho_spx) * rng.standard_normal(e.shape)
    ec, sc = e - e.mean(1, keepdims=True), spx - spx.mean(1, keepdims=True)
    cc = (ec * sc).sum(1) / np.sqrt((ec * ec).sum(1) * (sc * sc).sum(1))
    q = quarters(y)
    q1 = (q > 0).mean(1) >= 0.5
    q2 = q.min(1) > -0.125
    four = (sr >= 0.3) & (dd > -0.25) & (cc <= 0.3) & (y22 > 0)
    six = four & q1 & q2
    return dict(generator=gen_lab, true_SR=s, months=months, quarters=q.shape[1], spx_true_corr=rho_spx, R=R,
                p_sr=float(np.mean(sr >= 0.3)), p_dd=float(np.mean(dd > -0.25)), p_corr=float(np.mean(cc <= 0.3)),
                p_2022=float(np.mean(y22 > 0)), p_q1=float(np.mean(q1)), p_q2=float(np.mean(q2)),
                p_four=float(np.mean(four)), p_six=float(np.mean(six)),
                p_q1q2_given_four=float(np.mean(six) / np.mean(four)) if np.mean(four) > 0 else float("nan"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=20000)
    a = ap.parse_args()
    rows = [cell(gl, g, s, m, a.reps, rho) for gl, g in GENS for m in (189, 190) for rho in (0.0, 0.2) for s in SRS]
    df = pd.DataFrame(rows)
    out = os.path.join(PW.RAW, "holdout_q.csv")
    df.to_csv(out, index=False)
    pd.set_option("display.width", 250)
    print(df[["generator", "months", "spx_true_corr", "true_SR", "p_sr", "p_dd", "p_corr", "p_2022", "p_q1", "p_q2",
              "p_four", "p_six", "p_q1q2_given_four"]].round(3).to_string(index=False))
    print("written", out)


if __name__ == "__main__":
    main()
