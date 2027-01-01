"""Write screens/data/verified.json (the frozen criteria of the says-and-does screens) from a small table.

  python3 tools/equity/verified/make_spec.py            check that the file matches the table (exit 1 if not)
  python3 tools/equity/verified/make_spec.py --write    write it (a changed screen needs a new version number: A20)

It writes two files: screens/data/verified.json (the screens of screens/ver.py, whose forms the desk system pins) and
screens/data/verified_x.json (the screens of screens/verx.py, which use forms that ver.py does not hold: A22).

The table below is the public part of the reconciliation (V04_REGISTRATION A20, VERIFIED_CRITERIA_SPEC_v1.md section 9):
per screen the measures an investor both states and shows in his purchases, the side he asks for, and the class
(A = said by 2016 and shown in purchases from 2018 on; B = says and does). The statements, the purchase figures and
the industry tables behind it are private. Version 2 (2026-12-23) follows from the same rule after the rest of the
documents was read (A20 items 11-12); the hashes of version 1 stay on record in EARLIER. Reading round 3 (A22 items
2-3, 2026-12-30) adds Bloomstran and Greenblatt by the same rule (Einhorn: one criterion of that kind, no screen).
Reading round 4 (A23 item 2, run record (j), 2027-01-01) adds Davis by the same rule (Begg: no screen).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
from screens import ver  # noqa: E402

PATH = os.path.join(ROOT, "screens", "data", "verified.json")
PATH_X = os.path.join(ROOT, "screens", "data", "verified_x.json")
FROZEN = "2026-12-23"      # the latest freeze; each screen carries its own date
LIVE = True      # switched on 2026-12-22 after the rehearsal (screens_dry.yml, counts only) and the code check
V1, V2, V3 = "2026-12-22", "2026-12-23", "2026-12-30"      # V3: reading round 3 (A22)
V4 = "2026-12-31"      # v_pil version 3: health plans (SIC 6324) out of its field (A22 item 5)
V5 = "2027-01-01"      # reading round 4 (A23)
FROZEN_X = V5      # the latest freeze of verified_x.json
# key, version, frozen, investor, firm, live, criteria [(measure, side, class)], sector rule or None, why not live
SCREENS = [
    ("v_nyg", 2, V2, "Bill Nygren and Alex Fitch", "Oakmark", LIVE,
     [("ey", "+", "B"), ("fcfy", "+", "B"), ("roc", "+", "A"), ("fcfm", "+", "B"), ("c04q", "-", "A"),
      ("p03", "-", "A")], None, None),
    ("v_rob", 2, V2, "Bob Robotti", "Robotti & Company", LIVE,
     [("fcfy", "+", "B"), ("ep", "+", "A"), ("bp", "+", "A"), ("roc", "+", "B"), ("p03", "-", "B"),
      ("size", "-", "B")], None, None),
    ("v_zla", 1, V1, "Val Zlatev", "Analog Century", LIVE,
     [("fcfm", "+", "B"), ("dopm", "+", "B"), ("b01", "-", "B"), ("c04q", "-", "B"), ("size", "+", "B")], "ZLA", None),
    ("v_kan", 2, V2, "Dev Kantesaria", "Valley Forge Capital", LIVE,
     [("opm", "+", "B"), ("s01", "-", "B"), ("s02", "-", "B"), ("sg", "+", "B"), ("gr3", "+", "B"), ("g02", "+", "B"),
      ("dopm", "+", "B"), ("c04q", "-", "B"), ("c01", "-", "B"), ("size", "+", "B")], None, None),
    ("v_hoh", 1, V2, "Chris Hohn", "TCI", LIVE,
     [("roc", "+", "B"), ("s01", "-", "B"), ("size", "+", "B")], "HOH", None),
    # version 3 (2026-12-31, A22 item 5): the criteria of version 2 unchanged; its field leaves out health plans (SIC
    # 6324); it runs on the panel plus the financial companies of screens/fin.py
    ("v_pil", 3, V4, "Derek Pilecki", "Gator Capital", LIVE,
     [("ep", "+", "B"), ("bp", "+", "A"), ("c04q", "-", "A"), ("p03", "-", "A")], "PIL", None),
]
# reading round 3 (A22 items 2-3): three verified criteria of kind explicit or direct with a public form each; the
# forms roe, lev and sp are in screens/verx.py (VERIFIED_CRITERIA_SPEC_v1.md section 10a)
SCREENS_X = [
    ("v_blo", 1, V3, "Chris Bloomstran", "Semper Augustus", LIVE,
     [("ep", "+", "B"), ("bp", "+", "B"), ("sp", "+", "B"), ("roe", "+", "B"), ("lev", "-", "B"), ("c04q", "-", "B")],
     None, None),
    ("v_grb", 1, V3, "Joel Greenblatt", "Gotham", LIVE,
     [("ey", "+", "A"), ("fcfy", "+", "B"), ("ep", "+", "B"), ("roe", "+", "A"), ("roc", "+", "A"), ("lev", "-", "A"),
      ("c04q", "-", "A")], None, None),
    # reading round 4 (A23 item 2): the 13F filing behind the purchases is firm-wide (Davis Selected Advisers)
    ("v_dav", 1, V5, "Chris Davis", "Davis Advisors", LIVE,
     [("ep", "+", "B"), ("roe", "+", "B"), ("gr3", "+", "B"), ("c04q", "-", "B"), ("p03", "-", "B")],
     None, None),
]
# Version 1 of 2026-12-22, replaced on 2026-12-23 after the rest of the documents was read (A20 items 11-12). It was
# on the site for one day and formed no list: the first formation is 2026-12-31.
EARLIER = {
    "v_nyg": {"v": 1, "frozen": V1, "sha": "63e72fdf825c89951d2597971aa87ff3275a1745b491023c06fe79d8a2835bf8",
              "criteria": [["ey", "+"], ["fcfy", "+"], ["roc", "+"], ["fcfm", "+"], ["c04q", "-"], ["p03", "-"], ["size", "+"]],
              "change": "size left out: said both ways in the fuller reading"},
    "v_rob": {"v": 1, "frozen": V1, "sha": "313e149e6aad1e50a294572ea1074b873ae8720d8bfa7cf2cb703447ef39c3bf",
              "criteria": [["fcfy", "+"], ["ep", "+"], ["bp", "+"], ["roc", "+"], ["p03", "-"]],
              "change": "a smaller company added: stated in a document read in version 2, shown in his purchases"},
    "v_kan": {"v": 1, "frozen": V1, "sha": "2c986cd373b522f23ebf7c466fbc6837fcc7d432ad02f389b3d93630f22853a3",
              "criteria": [["s01", "-"], ["s02", "-"], ["gr3", "+"], ["g02", "+"], ["dopm", "+"], ["c04q", "-"], ["c01", "-"],
                           ["size", "+"]],
              "change": "a high operating margin and sales growth of the last year added: stated in the documents read "
                        "afresh, shown in his purchases"},
    "v_pil": {"v": 1, "frozen": V1, "sha": "f91df4ad7b482c5e4dd0c735265a30776ad2fa49f0f12eb95c47558a2a9aabba",
              "criteria": [["ep", "+"], ["c04q", "-"], ["p03", "-"]],
              "change": "cheap on book value added: he names the figure in his letters, shown in his purchases"},
}
# a third version names both earlier ones, oldest first (A22 item 5: v_pil's field without health plans)
EARLIER_MORE = {
    "v_pil": [{"v": 2, "frozen": V2, "sha": "d6ebbf9f756eb6a8466132564b43bc4b663d3a237cdf81d2a2228b137b3562ac",
               "criteria": [["ep", "+"], ["bp", "+"], ["c04q", "-"], ["p03", "-"]],
               "change": "health plans (SIC 6324) left out of his field, which the sector map classes as health care; "
                         "the criteria unchanged"}],
}


def build(table=None, frozen_all=FROZEN, note=None):
    from tools.equity.verified import sectors
    sec = sectors.RULES
    out = {"note": note or "Frozen criteria of the says-and-does screens (A20). Do not edit: see "
                           "tools/equity/verified/make_spec.py.",
           "frozen": frozen_all, "screens": []}
    for key, v, frozen, inv, firm, live, crit, sk, why in (SCREENS if table is None else table):
        s = {"key": key, "v": v, "frozen": frozen, "investor": inv, "firm": firm, "live": live,
             "criteria": [[m, d] for m, d, _c in crit], "class": {m: c for m, _d, c in crit},
             "sector": sec.get(sk) if sk else None}
        if why:
            s["not_live"] = why
        if key in EARLIER:
            s["earlier"] = [EARLIER[key]] + EARLIER_MORE.get(key, [])
        s["sha"] = ver.spec_hash(s)
        out["screens"].append(s)
    return out


def build_x():
    return build(SCREENS_X, FROZEN_X, "Frozen criteria of the says-and-does screens of screens/verx.py (A22: forms that "
                                      "screens/ver.py does not hold). Do not edit: see tools/equity/verified/make_spec.py.")


if __name__ == "__main__":
    bad = 0
    for path, d in ((PATH, build()), (PATH_X, build_x())):
        txt = json.dumps(d, indent=1, ensure_ascii=False) + "\n"
        name = os.path.basename(path)
        if "--write" in sys.argv:
            open(path, "w", encoding="utf-8").write(txt)
            print("written", path)
        else:
            ok = os.path.exists(path) and open(path, encoding="utf-8").read() == txt
            print("%s matches the table" % name if ok else "%s DIFFERS from the table" % name)
            bad += not ok
    sys.exit(1 if bad else 0)
