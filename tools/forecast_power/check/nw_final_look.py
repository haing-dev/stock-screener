"""Checker: 'shown not to work' for single playbooks only at the 52-cycle look, one-sided test of skill >= 0.02 at
0.05/5 per playbook (Bonferroni over the five). Uses check_power_part4.py's world (clustered views). Invented data."""
import numpy as np, check_power_part4 as C
C.CLU = True
ev = C.structure(C.os.path.join(C.os.path.dirname(__file__), "..", "..", "..", "macro", "forecasts", "events_v1.json"), False)
rng = np.random.default_rng(4242)
for S in (0.0, 0.02, 0.05):
    a, b, lam = C.calibrate(S, S, np.random.default_rng(5)); w = C.World(a, b, lam, 0.3)
    per = np.zeros(5); anyf = 0; R = 1000
    for r in range(R):
        res = C.one_world(ev, w, rng, 0.3, False)[52]
        hits = np.array([res[i][3] < 0.05 / 5 for i in range(1, 6)])
        per += hits; anyf += hits.any()
    print("S=%.2f: per playbook P(shown not to work at look 52) %s; any of five %.3f" % (S, " ".join("%.3f" % x for x in per / R), anyf / R))
