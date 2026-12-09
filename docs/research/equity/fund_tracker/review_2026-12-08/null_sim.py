"""How often does a fund with NO skill pass the Fund Tracker's "consistent" rule, and how far ahead does luck alone
put the best funds of a screen? Synthetic numbers only (no fund data). Seeded; the output is quoted in SECOND_REVIEW.md
section 3.1. Assumptions: quarterly return against the sector fund is normal with a fixed tracking error."""
import numpy as np
from statistics import NormalDist

rng = np.random.default_rng(20261208)
N = 400_000            # simulated funds per case
Q = 20                 # quarters = 5 years, as on the page


def sim(te_annual, gap_vs_spy=0.0, mu_annual=0.0):
    """Quarterly active return vs the sector fund ~ Normal(mu/4, te/2); no skill when mu = 0.
    gap_vs_spy = how far the sector fund itself trailed SPY, a year (the fund must also beat SPY)."""
    a = rng.normal(mu_annual / 4, te_annual / 2, size=(N, Q))          # sd per quarter = annual te / sqrt(4)
    tot = a.sum(1)                                                      # 5-year active return (log terms)
    blocks = a.reshape(N, 5, 4).sum(2)                                  # five four-quarter blocks
    beat5 = tot > 0
    b3 = (blocks > 0).sum(1) >= 3
    spy = tot > 5 * gap_vs_spy
    return beat5, b3, spy, tot / 5


print("A. Share of NO-SKILL funds that the rule labels 'consistent'")
print("   rule = ahead of the sector fund over 5 years AND in at least 3 of 5 four-quarter blocks AND ahead of SPY")
print(f"   {'tracking error':>15} {'sector = SPY':>13} {'sector 5 pts/yr behind SPY':>28} {'7.5 pts/yr behind':>18}")
for te in (0.10, 0.15, 0.20, 0.30):
    row = []
    for gap in (0.0, 0.05, 0.075):
        beat5, b3, spy, _ = sim(te, gap)
        row.append((beat5 & b3 & spy).mean())
    print(f"   {te*100:>13.0f}%  {row[0]*100:>12.1f}% {row[1]*100:>27.1f}% {row[2]*100:>17.1f}%")
beat5, b3, spy, _ = sim(0.15)
print(f"   parts (15% tracking error, sector = SPY): ahead over 5y {beat5.mean()*100:.1f}%; ahead in >=3 of 5 blocks {b3.mean()*100:.1f}%; "
      f"3-of-5 GIVEN ahead over 5y {(b3 & beat5).sum()/beat5.sum()*100:.1f}%")

print("\nB. What luck alone puts at the top of a table (no skill, average active return zero)")
print(f"   {'funds screened':>15} {'shown':>6} {'tracking error':>15} {'5y lead of the LAST fund shown, pts/yr':>40} {'average lead of those shown':>28}")
for n, k in ((34, 9), (64, 9), (653, 25)):
    for te in (0.10, 0.15, 0.20):
        lead = rng.normal(0, te / np.sqrt(5), size=(4000, n))           # annualised 5-year active return
        s = np.sort(lead, axis=1)[:, ::-1]
        print(f"   {n:>15} {k:>6} {te*100:>13.0f}% {s[:, k-1].mean()*100:>39.1f} {s[:, :k].mean()*100:>27.1f}")

print("\nC. Generalists screen, calibrated to its two published counts (653 screened, 151 ahead of SPY over 5 years)")
z_beat = NormalDist().inv_cdf(1 - 151 / 653)
print(f"   151 of 653 ahead = {151/653*100:.1f}%  ->  the average fund trailed SPY by {z_beat:.2f} standard deviations of the 5-year result")
for te in (0.12, 0.16, 0.20):
    sd5 = te / np.sqrt(5)
    mu = -z_beat * sd5
    beat5, b3, _, ann = sim(te, 0.0, mu)
    lead = np.sort(rng.normal(mu, sd5, size=(4000, 653)), axis=1)[:, ::-1]
    print(f"   tracking error {te*100:.0f}%/yr: mean active {mu*100:+.1f} pts/yr; ahead over 5y {beat5.mean()*100:.1f}%; of those, ahead in >=3 of 5 blocks "
          f"{(b3 & beat5).sum()/beat5.sum()*100:.0f}% (screen: 124 of 151 = {124/151*100:.0f}%); 25th best fund's lead by luck {lead[:, 24].mean()*100:+.1f} pts/yr")
