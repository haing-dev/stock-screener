"""The registered situations (MONITOR_PROTOCOL.md part 2, 2.2, 2.3, 2.13): legs, priced-in legs, main claims, other
targets, behaving-as-expected items and pre-set moves. S01-S16 are read from the draft json (unchanged), S17 is
defined here (2.15). No data and no outcome here."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DRAFT = os.path.join(REPO, "docs", "research", "monitor", "situations_draft.json")

ON, OFF = 65.0, 55.0            # plan 3.2: ON when every leg >= 65, OFF when any leg < 55
DESIGN = ("1975-01", "2010-12")
SECOND_START = "2011-01"
HORIZONS = (3, 6, 12)
MIN_EPISODES = 5
MIN_WINDOWS = 120
SEED = 20261207
NOT_WORK = 0.10                 # upper end of the 90% interval of D below +10 points = "shown not to work"
GALT_DEPENDENT = ("S15", "S16")

# target name (as written in the draft) -> key of the target return series (2.5)
TARGETS = {"S&P 500": "spx", "tech": "tech", "small caps": "small", "banks": "banks",
           "consumer discretionary": "cons_disc", "energy": "energy", "long Treasuries": "tsy_long",
           "high-yield bonds": "hy", "gold": "gold", "oil": "oil", "the dollar": "dollar",
           "non-US developed stocks": "non_us", "emerging-market stocks": "em", "broad commodities": "commod"}

# first behaving-as-expected item per situation (2.11): (series, benchmark or None, expected direction)
BAE_FIRST = {"S01": ("hy", "tsy_7_10", "down"), "S02": ("spx", None, "down"), "S03": ("tsy_long", None, "down"),
             "S04": ("cons_disc", "spx", "down"), "S05": ("tsy_long", None, "down"), "S06": ("spx", None, "down"),
             "S07": ("spx", None, "down"), "S08": ("tech", "spx", "down"), "S09": ("em", "spx", "down"),
             "S10": ("spx", None, "down"), "S11": ("spx", None, "down"), "S12": ("spx", None, "up"),
             "S13": ("tsy_long", None, "up"), "S14": ("oil", None, "up"), "S15": ("gold", None, "up"),
             "S16": ("cons_disc", "spx", "down"), "S17": ("industry", "market", "down")}

STOCK_FUNDS = {"us_stocks", "small", "non_us", "em", "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU",
               "XLRE", "XLC", "us_ex_s17"}
TSY_FUNDS = {"tsy_1_3", "tsy_7_10", "tsy_20"}
DOUBLE_COST = {"gold", "commod"}
BASELINE = {"us_stocks": 0.60, "tsy_7_10": 0.40}
MOVE_SIZE, MOVES_CAP = 0.20, 0.60


def mv(*legs, cap_stock=None, special=None):
    return {"legs": list(legs), "cap_stock": cap_stock, "special": special}


def leg(share, sources, dest, fallback="auto"):
    """share of the move; sources in order; dest {asset: share of this leg}; fallback 'auto' = by the class of the
    first source (stock funds -> us_stocks, Treasury funds -> tsy_7_10, T-bills / 1-3 yr: none), or an explicit asset
    already listed in sources (then no further fallback)."""
    return {"share": share, "sources": list(sources), "dest": dict(dest), "fallback": fallback}


# pre-set moves (2.13): the draft's combined text; the fallback rule gives the "alone" column
MOVES = {
    "S01": mv(leg(1, ["small", "XLK"], {"tbills": 1})),
    "S02": mv(leg(1, ["us_stocks"], {"tsy_7_10": 1})),
    "S03": mv(leg(0.5, ["tsy_20"], {"tbills": 1}), leg(0.5, ["us_stocks"], {"tbills": 1})),
    "S04": mv(leg(1, ["XLY", "XLI"], {"XLE": 1})),
    "S05": mv(leg(1, ["tsy_7_10", "tsy_20"], {"tbills": 0.5, "commod": 0.5})),
    "S06": mv(leg(1, ["small", "us_stocks"], {"tsy_7_10": 1})),
    "S07": mv(leg(1, ["XLK", "us_stocks"], {"tbills": 1})),
    "S08": mv(leg(1, ["XLK"], {"tbills": 1})),
    "S09": mv(leg(1, ["em", "non_us", "commod"], {"tbills": 1})),
    "S10": mv(leg(1, ["us_stocks"], {"tbills": 1})),
    "S11": mv(leg(1, ["us_stocks"], {"tbills": 1})),
    "S12": mv(leg(1, ["tbills", "tsy_1_3"], {"us_stocks": 1}, fallback=None), cap_stock=BASELINE["us_stocks"]),
    "S13": mv(leg(1, ["tbills", "us_stocks"], {"tsy_20": 1}, fallback=None)),
    "S14": mv(leg(1, ["us_stocks"], {"XLE": 0.5, "commod": 0.5})),
    "S15": mv(leg(1, ["tbills", "tsy_7_10"], {"gold": 1}, fallback=None)),
    "S16": mv(leg(1, ["XLY", "XLF", "XLI"], {"XLP": 1 / 3, "XLV": 1 / 3, "XLU": 1 / 3})),
    "S17": mv(leg(1, ["us_stocks"], {"us_ex_s17": 1}), special="s17"),
}

S17 = {
    "id": "S17", "name": "Borrowed-money boom in one sector", "kind": "risk", "panel": True,
    "legs": [[("capex_g", False)], [("debt_g", False)], [("rel12", False), ("ptb", False)],
             [("baa", False), ("baa_speed", False), ("quality", False)]],
    "legs_without": [[("capex_g", False)], [("debt_g", False)], [("rel12", False)],
                     [("baa", False), ("baa_speed", False), ("quality", False)]],
    "main": ("industry", "fall", 12), "other": [],
}


def _target_dirs(text):
    t = text.strip()
    key = None
    for name in sorted(TARGETS, key=len, reverse=True):
        if t.startswith(name):
            key = TARGETS[name]
            break
    dirs = [d for d in ("fall", "rise") if re.search(r"\b%s\b" % d, t)]
    return key, dirs


def _legs(legs):
    return [[(i["id"], i["use"] != "score") for i in l["indicators"]] for l in legs]


def load(path=DRAFT):
    """-> {id: situation} with legs as lists of (indicator id, mirrored)."""
    d = json.load(open(path))
    out = {}
    for s in d["situations"]:
        main = s["main_claim"]
        others = []
        for o in s["other_targets"]:
            k, dirs = _target_dirs(o)
            for dr in dirs:
                if k:
                    others.append((k, dr))
        legs = _legs(s["legs"])
        pin = _legs([{"indicators": s["priced_in"]["indicators"]}])[0]
        out[s["id"]] = {"id": s["id"], "name": s["name"], "kind": s["kind"], "panel": False,
                        "legs": legs + [pin], "legs_without": legs, "priced_in": pin,
                        "deciding": "with" if s["priced_in"]["starts_by_1990"] else "without",
                        "main": (TARGETS[main["target"]], main["direction"], int(main["horizon_months"])),
                        "other": others}
    out["S17"] = dict(S17, deciding="with")
    return out


def version_legs(sit, version):
    return sit["legs"] if version == "with" else sit["legs_without"]
