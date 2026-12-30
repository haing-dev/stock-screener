"""Write screens/data/verified.json (the frozen criteria of the says-and-does screens) from a small table.

  python3 tools/equity/verified/make_spec.py            check that the file matches the table (exit 1 if not)
  python3 tools/equity/verified/make_spec.py --write    write it (a changed screen needs a new version number: A20)

The table below is the public part of the reconciliation (V04_REGISTRATION A20, VERIFIED_CRITERIA_SPEC_v1.md section 9):
per screen the measures an investor both states and shows in his purchases, the side he asks for, and the class
(A = said by 2016 and shown in purchases from 2018 on; B = says and does). The statements, the purchase figures and
the industry tables behind it are private. Version 2 (2026-12-23) follows from the same rule after the rest of the
documents was read (A20 items 11-12); the hashes of version 1 stay on record in EARLIER. Reading round 3 (A22 items
2-3, 2026-12-30) adds Bloomstran and Greenblatt by the same rule (Einhorn: one criterion of that kind, no screen).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
from screens import ver  # noqa: E402

PATH = os.path.join(ROOT, "screens", "data", "verified.json")
FROZEN = "2026-12-30"      # the latest freeze; each screen carries its own date
LIVE = True      # switched on 2026-12-22 after the rehearsal (screens_dry.yml, counts only) and the code check
V1, V2, V3 = "2026-12-22", "2026-12-23", "2026-12-30"      # V3: reading round 3 (A22)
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
    ("v_pil", 2, V2, "Derek Pilecki", "Gator Capital", False,
     [("ep", "+", "B"), ("bp", "+", "A"), ("c04q", "-", "A"), ("p03", "-", "A")], "PIL",
     "financial companies only, and the public data set holds few banks and insurers"),
    # reading round 3 (A22 items 2-3): three verified criteria of kind explicit or direct with a public form each
    ("v_blo", 1, V3, "Chris Bloomstran", "Semper Augustus", LIVE,
     [("ep", "+", "B"), ("bp", "+", "B"), ("sp", "+", "B"), ("roe", "+", "B"), ("lev", "-", "B"), ("c04q", "-", "B")],
     None, None),
    ("v_grb", 1, V3, "Joel Greenblatt", "Gotham", LIVE,
     [("ey", "+", "A"), ("fcfy", "+", "B"), ("ep", "+", "B"), ("roe", "+", "A"), ("roc", "+", "A"), ("lev", "-", "A"),
      ("c04q", "-", "A")], None, None),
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


def build():
    from tools.equity.verified import sectors
    sec = sectors.RULES
    out = {"note": "Frozen criteria of the says-and-does screens (A20). Do not edit: see tools/equity/verified/make_spec.py.",
           "frozen": FROZEN, "screens": []}
    for key, v, frozen, inv, firm, live, crit, sk, why in SCREENS:
        s = {"key": key, "v": v, "frozen": frozen, "investor": inv, "firm": firm, "live": live,
             "criteria": [[m, d] for m, d, _c in crit], "class": {m: c for m, _d, c in crit},
             "sector": sec.get(sk) if sk else None}
        if why:
            s["not_live"] = why
        if key in EARLIER:
            s["earlier"] = [EARLIER[key]]
        s["sha"] = ver.spec_hash(s)
        out["screens"].append(s)
    return out


if __name__ == "__main__":
    d = build()
    txt = json.dumps(d, indent=1, ensure_ascii=False) + "\n"
    if "--write" in sys.argv:
        open(PATH, "w", encoding="utf-8").write(txt)
        print("written", PATH)
    else:
        ok = os.path.exists(PATH) and open(PATH, encoding="utf-8").read() == txt
        print("verified.json matches the table" if ok else "verified.json DIFFERS from the table")
        sys.exit(0 if ok else 1)
