"""Dials of MONITOR_PROTOCOL.md 3.3 / 3.12 item 5, read at month-end t as the board knew them.

- Growth level: strong if G(growth) < 50, weak if > 50; at exactly 50 the previous month's level holds (unread if none).
- Growth direction: the mean of the growth members' A and B scores that are scored at both t and t - 6 (at least two),
  at t against t - 6: improving if lower, deteriorating if higher, equal = the previous month's direction (unread if
  none). Unread when fewer than two members are scored at both dates. (Same members at both dates, so the means are
  compared through their sums: exact on the stored whole numbers.)
- Inflation direction: rising if val(cpi_speed) > 0, falling if < 0, equal = the previous month's direction.
"Previous month" = the dial's own value at t - 1 (itself possibly carried); the chain runs from the first month of the
readings' index (the full grid; 3.12 item 1)."""
from ..monitor import registry as MR

GROWTH_MEMBERS = [i["id"] for i in MR.INDICATORS
                  if i["group"] == "growth" and i["cls"] in ("A", "B") and i["window"] != "none"]


def dials(R):
    """-> dict of lists on R.months: growth_level ('strong'/'weak'/None), growth_dir ('improving'/'deteriorating'/None),
    infl_dir ('rising'/'falling'/None), plus growth_members_n (members scored at both t and t-6)."""
    n = len(R.months)
    gl, gd, inf, nm = [None] * n, [None] * n, [None] * n, [0] * n
    for k in range(n):
        g = R.G_("growth", k)
        if g is None:
            gl[k] = None
        elif g < 50:
            gl[k] = "strong"
        elif g > 50:
            gl[k] = "weak"
        else:
            gl[k] = gl[k - 1] if k > 0 else None
        pairs = []
        for x in GROWTH_MEMBERS:
            a, b = R.S_(x, k), R.S_(x, k - 6)
            if a is not None and b is not None:
                pairs.append((a, b))
        nm[k] = len(pairs)
        if len(pairs) < 2:
            gd[k] = None
        else:
            sa, sb = sum(p[0] for p in pairs), sum(p[1] for p in pairs)
            if sa < sb:
                gd[k] = "improving"
            elif sa > sb:
                gd[k] = "deteriorating"
            else:
                gd[k] = gd[k - 1] if k > 0 else None
        c = R.val("cpi_speed", k)
        if c is None:
            inf[k] = None
        elif c > 0:
            inf[k] = "rising"
        elif c < 0:
            inf[k] = "falling"
        else:
            inf[k] = inf[k - 1] if k > 0 else None
    return {"growth_level": gl, "growth_dir": gd, "infl_dir": inf, "growth_members_n": nm}


CLOCK = {("deteriorating", "falling"): "reflation", ("improving", "falling"): "recovery",
         ("improving", "rising"): "overheat", ("deteriorating", "rising"): "stagflation"}
CYCLE = {("weak", "improving"): "early", ("strong", "improving"): "mid", ("strong", "deteriorating"): "late",
         ("weak", "deteriorating"): "recession"}
