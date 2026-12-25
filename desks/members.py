"""Who is on a desk at a scan (SYSTEM_REGISTRATION_v1.md section 2): the one implementation, used by the judgment
round's pack builder (desks/packs.py desk) and by the engine (desks/engine_cli.py desk_rows). merge round 2.

  zla_ranges()          the SIC ranges of rule ZLA (tools/equity/verified/sectors.py of the repository that holds qs/;
                        found through qs, so a planted-fault copy of desks/ in a temporary folder finds it too)
  rows(companies)       panel companies with a SIC code in rule ZLA, price $5 or more, $2m or more traded a day,
                        market value known (screens/run.py base_rows: the live screens' floors); ordered by market
                        value, largest first, equal values the lower SEC number first (17.1). Each row: cik (str, no
                        leading zeros), tk, nm, sic, grp (the ZLA range's label), mc, px, dd.
"""
import importlib.util
import os

VERSION = "members-1.0.1"
FIRST_MIN = {"hardtech": 82}   # 24.21 (a): the first scan's floor (half of the 164 counted at 2026-11-30); the engine's
#                                check and the judge's floor for packs (round 3, the lead's choice) read this one dict


def sectors_file():
    import qs
    repo = os.path.dirname(os.path.dirname(os.path.abspath(qs.__file__)))
    return os.path.join(repo, "tools", "equity", "verified", "sectors.py")


def zla_ranges():
    spec = importlib.util.spec_from_file_location("desk_sectors_members", sectors_file())
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return [tuple(r) for r in m.RULES["ZLA"]["ranges"]]


def rows(companies):
    from qs.industry import in_ranges
    from screens.run import base_rows
    rng = zla_ranges()
    out = []
    for r in base_rows(companies):
        hit = in_ranges(r.get("sic"), rng)
        if hit:
            out.append(dict(r, cik=str(int(r["cik"])), grp=hit[2]))
    out.sort(key=lambda r: (-r["mc"], int(r["cik"])))
    return out
