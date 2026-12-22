"""Write screens/data/verified.json (the frozen criteria of the says-and-does screens) from a small table.

  python3 tools/equity/verified/make_spec.py            check that the file matches the table (exit 1 if not)
  python3 tools/equity/verified/make_spec.py --write    write it (a changed screen needs a new version number: A20)

The table below is the public part of the reconciliation (V04_REGISTRATION A20, VERIFIED_CRITERIA_SPEC_v1.md section 9):
per screen the measures an investor both states and shows in his purchases, the side he asks for, and the class
(A = said by 2016 and shown in purchases from 2018 on; B = says and does). The statements, the purchase figures and
the industry tables behind it are private.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
from screens import ver  # noqa: E402

PATH = os.path.join(ROOT, "screens", "data", "verified.json")
FROZEN = "2026-12-22"
LIVE = True      # switched on 2026-12-22 after the rehearsal (screens_dry.yml, counts only) and the code check
# key, investor, firm, live, criteria [(measure, side, class)], sector rule or None, why not live
SCREENS = [
    ("v_nyg", "Bill Nygren and Alex Fitch", "Oakmark", LIVE,
     [("ey", "+", "B"), ("fcfy", "+", "B"), ("roc", "+", "A"), ("fcfm", "+", "B"), ("c04q", "-", "A"),
      ("p03", "-", "A"), ("size", "+", "A")], None, None),
    ("v_rob", "Bob Robotti", "Robotti & Company", LIVE,
     [("fcfy", "+", "B"), ("ep", "+", "A"), ("bp", "+", "A"), ("roc", "+", "B"), ("p03", "-", "B")], None, None),
    ("v_zla", "Val Zlatev", "Analog Century", LIVE,
     [("fcfm", "+", "B"), ("dopm", "+", "B"), ("b01", "-", "B"), ("c04q", "-", "B"), ("size", "+", "B")], "ZLA", None),
    ("v_kan", "Dev Kantesaria", "Valley Forge Capital", LIVE,
     [("s01", "-", "B"), ("s02", "-", "B"), ("gr3", "+", "B"), ("g02", "+", "B"), ("dopm", "+", "B"),
      ("c04q", "-", "B"), ("c01", "-", "B"), ("size", "+", "B")], None, None),
    ("v_pil", "Derek Pilecki", "Gator Capital", False,
     [("ep", "+", "B"), ("c04q", "-", "A"), ("p03", "-", "A")], "PIL",
     "financial companies only, and the public data set holds few banks and insurers"),
]


def build():
    from tools.equity.verified import sectors
    sec = sectors.RULES
    out = {"note": "Frozen criteria of the says-and-does screens (A20). Do not edit: see tools/equity/verified/make_spec.py.",
           "frozen": FROZEN, "screens": []}
    for key, inv, firm, live, crit, sk, why in SCREENS:
        s = {"key": key, "v": 1, "investor": inv, "firm": firm, "live": live,
             "criteria": [[m, d] for m, d, _c in crit], "class": {m: c for m, _d, c in crit},
             "sector": sec.get(sk) if sk else None}
        if why:
            s["not_live"] = why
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
