"""The seventeen views, the menu, the baselines and the combinations of MONITOR_PROTOCOL.md part 3 (3.2, 3.4, 3.5,
3.12) as data. No data and no outcome here.

Every sub-rule carries the protocol's sentence (`text`) and every branch the exact fragment of the 3.4 rule cell it was
taken from (`frag`); tests/views_smoke.py parses the 3.4 table out of the .md file and checks that every fragment is in
the cell and that the tilts parsed from the fragments equal the tilts below (items, signs and sizes), and that the
fragments cover every tilt of the cell. An edit of either side is caught.

Sub-rule kinds (evaluated in stance.py; 3.12 item 4: each sentence of a rule is a sub-rule, read when every reading it
needs is available at t, for tails at every month looked back):
  pair       S(x) >= hi -> branch 'high', S(x) <= lo -> 'low' (threshold pair of V05a-V13)
  growth_dir / infl_dir / clock / cycle   the phase dials of V01-V03 (3.3, 3.12 item 5)
  v04_r1..v04_r4, v06, v09_oil, v11, v14_r1, v14_r2   the written rules
  v08a_item, v08b   trend views computed from the items' own total returns
  situation   one situation of part 2 (state 1 on, 0 off, grey unread)
"""
from . import VERSION  # noqa: F401

LEVEL_A = ["US", "DM", "EM", "T10", "T20", "CASH", "HY", "GOLD", "CMD"]
LEVEL_B = ["TECH", "FIN", "ENE", "HLTH", "DISC", "STAP", "IND", "MAT", "UTIL", "RE", "COMM", "SMALL"]
LEVELS = {"A": LEVEL_A, "B": LEVEL_B}
LEVEL_OF = {i: "A" for i in LEVEL_A}
LEVEL_OF.update({i: "B" for i in LEVEL_B})
SECTORS = LEVEL_B[:11]                      # the 11 sector items (V08b ranks these; SMALL no stance)
MIN_MEDIAN = {"A": 5, "B": 6}               # 3.6 / 3.12 item 7: items with a full window needed for M
HORIZONS = (6, 12)

# 3.2 (M4 bullet): scoring series = (file, column) at situations-inputs 8a941ade
SERIES = {"US": ("menu", "us_stocks"), "DM": ("menu", "non_us"), "EM": ("menu", "em"), "T10": ("menu", "tsy_7_10"),
          "T20": ("menu", "tsy_20"), "CASH": ("menu", "tbills"), "GOLD": ("menu", "gold"), "CMD": ("menu", "commod"),
          "HY": ("targets", "hy"), "TECH": ("menu", "XLK"), "FIN": ("menu", "XLF"), "ENE": ("menu", "XLE"),
          "HLTH": ("menu", "XLV"), "DISC": ("menu", "XLY"), "STAP": ("menu", "XLP"), "IND": ("menu", "XLI"),
          "MAT": ("menu", "XLB"), "UTIL": ("menu", "XLU"), "RE": ("menu", "XLRE"), "COMM": ("menu", "XLC"),
          "SMALL": ("menu", "small")}
GOLD_FIRST = "2004-12"                      # 3.2 (b): GOLD missing before GLD's first full month
HY_FIRST = "1985-02"                        # 3.2: HY scored from 1985-02 (2.24 S5)
FUND_KEY = {"T10": "tsy_7_10", "T20": "tsy_20"}   # fund first months (fund_start.json): IEF, TLT

SCORE_START = "1975-01"                     # 3.6: start months from 1975-01
FIRST_HALF_END = "2010-12"                  # windows ending by 2010-12
SECOND_START = "2011-01"
SEED = 20261101                             # 3.7
DRAWS = 10000
BLOCKS = (24, 60)                           # 3.7 (S2): the larger p decides
PLACEBO_N = 1000
MIN_CALL_MONTHS = 60                        # M6
MIN_SPELLS = 3
MIN_CLEAN_MONTHS = 120
E_CUT = 0.2                                 # 3.5: E1 / E2 +1 if m >= 0.2, -1 if m <= -0.2
E2_MIN_MONTHS = 60
E2_MIN_VIEWS = 3
B1_MIN = 60
B1_UP, B1_DOWN = 0.55, 0.45
B2_MIN = 120
B2_PENALTY = 10.0
B2_BAR = 0.25
B2_GROUPS = ["growth", "inflation", "rates", "credit", "stress", "internals", "valuation", "fuel"]
PAPER_BASE = {"US": 0.60, "T10": 0.40}      # 3.8: 60/40 baseline of 2.13
PAPER_TILT = 0.10                           # 10 points x m_i
REPLAY_NOTE = "the replay is slightly better informed than a live reader"      # 1.9 note on every replay score
HINDSIGHT = "written in 2026 with the history known"

# 3.12 item 12
PINS = {"board_history": ("macro/site_data/monitor/board_history.json",
                          "4f6fe7ca4b832062124fddc072787252c272f9890cf7ec2c1d8dbea191732ac3"),
        "states_deciding": ("docs/research/monitor/results_2026-12/states_deciding.csv",
                            "ac87b42e1563f6bfdc8354a7077341a6de33aacde03ea70edfdbc6600a617cce"),
        "monitor_data": "d28d93aea44d73685c8666545bf33eb41d7e4653",
        "macro_data": "264d0a2cc2f74d02264b30a52d5e8f0950db9cca",
        "situations_inputs": "8a941ade55b484788f8f9f555653237fdca6f97c"}
BOARD_VERSION = "monitor-1.0.1"


def T(**kw):
    """Tilts in text order: T(US=1, T10=-1)."""
    return dict(kw)


def br(frag, tilts):
    return {"frag": frag, "tilts": tilts}


def sr(sid, kind, text, branches, reads, tail=0, **args):
    return {"id": sid, "kind": kind, "text": text, "branches": branches, "reads": list(reads), "tail": tail,
            "args": args}


STK = ("US", "DM", "EM")


def _t(items, v):
    return {i: v for i in items}


def _m(*ds):
    out = {}
    for d in ds:
        out.update(d)
    return out


V04_TAIL = ("R1, R2 and R3 are on at t when their condition held at t or at any of the 12 month-ends before (card 1 "
            "section 4: until 12 months after the last such month).")

VIEWS = [
    {"id": "V01", "name": "Growth and inflation boxes (Bridgewater)", "date": "2012-01", "levels": ["A"],
     "source": "Bridgewater, \"The All Weather Story\", 2012-01 (boxes); timing rule and minus tilts written here",
     "subrules": [
         sr("V01.growth", "growth_dir", "growth improving: US DM EM HY CMD +1, T10 T20 -1; deteriorating: US DM EM HY "
            "CMD -1, T10 T20 +1.",
            {"improving": br("growth improving: US DM EM HY CMD +1, T10 T20 -1",
                             _m(_t(["US", "DM", "EM", "HY", "CMD"], 1), _t(["T10", "T20"], -1))),
             "deteriorating": br("deteriorating: US DM EM HY CMD -1, T10 T20 +1",
                                 _m(_t(["US", "DM", "EM", "HY", "CMD"], -1), _t(["T10", "T20"], 1)))},
            ["growth members (A, B scores) at t and t-6"]),
         sr("V01.inflation", "infl_dir", "Inflation rising: CMD +1, US DM EM T10 T20 -1; falling: US DM EM T10 T20 "
            "+1, CMD -1",
            {"rising": br("Inflation rising: CMD +1, US DM EM T10 T20 -1",
                          _m(_t(["CMD"], 1), _t(["US", "DM", "EM", "T10", "T20"], -1))),
             "falling": br("falling: US DM EM T10 T20 +1, CMD -1",
                           _m(_t(["US", "DM", "EM", "T10", "T20"], 1), _t(["CMD"], -1)))},
            ["val(cpi_speed)"])]},
    {"id": "V02", "name": "Investment clock (Merrill Lynch)", "date": "2004-11", "levels": ["A", "B"],
     "source": "Greetham and Hartnett, \"The Investment Clock\", Merrill Lynch, 2004-11 (Table 4 and text; Table 6)",
     "subrules": [
         sr("V02.phase", "clock", "phase = growth direction x inflation direction.",
            {"reflation": br("Reflation (deteriorating, falling): T10 T20 +2, US DM EM +1, CASH -1, CMD -2; STAP FIN "
                             "DISC HLTH +1, ENE COMM UTIL TECH IND -1",
                             _m(_t(["T10", "T20"], 2), _t(STK, 1), _t(["CASH"], -1), _t(["CMD"], -2),
                                _t(["STAP", "FIN", "DISC", "HLTH"], 1), _t(["ENE", "COMM", "UTIL", "TECH", "IND"], -1))),
             "recovery": br("Recovery (improving, falling): US DM EM +2, T10 T20 +1, HY +1, CASH -1, CMD -2; DISC COMM "
                            "TECH +1, HLTH ENE STAP UTIL MAT -1",
                            _m(_t(STK, 2), _t(["T10", "T20"], 1), _t(["HY"], 1), _t(["CASH"], -1), _t(["CMD"], -2),
                               _t(["DISC", "COMM", "TECH"], 1), _t(["HLTH", "ENE", "STAP", "UTIL", "MAT"], -1))),
             "overheat": br("Overheat (improving, rising): CMD +2, US DM EM +1, HY +1, CASH -1, T10 T20 -2; TECH IND "
                            "ENE HLTH +1, DISC MAT UTIL -1",
                            _m(_t(["CMD"], 2), _t(STK, 1), _t(["HY"], 1), _t(["CASH"], -1), _t(["T10", "T20"], -2),
                               _t(["TECH", "IND", "ENE", "HLTH"], 1), _t(["DISC", "MAT", "UTIL"], -1))),
             "stagflation": br("Stagflation (deteriorating, rising): CASH +2, CMD +1, T10 T20 -1, US DM EM -2; ENE "
                               "HLTH UTIL STAP IND MAT +1, TECH DISC -1",
                               _m(_t(["CASH"], 2), _t(["CMD"], 1), _t(["T10", "T20"], -1), _t(STK, -2),
                                  _t(["ENE", "HLTH", "UTIL", "STAP", "IND", "MAT"], 1), _t(["TECH", "DISC"], -1)))},
            ["growth direction", "inflation direction"])]},
    {"id": "V03", "name": "Business cycle phases (Fidelity)", "date": "2017-01", "levels": ["A", "B"],
     "source": "Fidelity Leadership Series, \"The Business Cycle Approach to Equity Sector Investing\", 2017-01 edition; "
               "asset classes from the 2014-09 companion (directions only)",
     "subrules": [
         sr("V03.phase", "cycle", "phase = growth level x growth direction.",
            {"early": br("Early (weak, improving): US DM EM +2, HY +1, T10 T20 -1, CASH -2; DISC FIN IND TECH RE +1, "
                         "ENE COMM UTIL -1",
                         _m(_t(STK, 2), _t(["HY"], 1), _t(["T10", "T20"], -1), _t(["CASH"], -2),
                            _t(["DISC", "FIN", "IND", "TECH", "RE"], 1), _t(["ENE", "COMM", "UTIL"], -1))),
             "mid": br("Mid (strong, improving): US DM EM +1, HY +1, CASH -1; TECH +1, MAT UTIL -1",
                       _m(_t(STK, 1), _t(["HY"], 1), _t(["CASH"], -1), _t(["TECH"], 1), _t(["MAT", "UTIL"], -1))),
             "late": br("Late (strong, deteriorating): no level-A tilt; ENE MAT STAP HLTH UTIL +1, DISC TECH -1",
                        _m(_t(["ENE", "MAT", "STAP", "HLTH", "UTIL"], 1), _t(["DISC", "TECH"], -1))),
             "recession": br("Recession (weak, deteriorating): T10 T20 +2, CASH +1, US DM EM -2, HY -2; STAP UTIL "
                             "COMM HLTH +1, IND TECH RE FIN MAT -1",
                             _m(_t(["T10", "T20"], 2), _t(["CASH"], 1), _t(STK, -2), _t(["HY"], -2),
                                _t(["STAP", "UTIL", "COMM", "HLTH"], 1), _t(["IND", "TECH", "RE", "FIN", "MAT"], -1)))},
            ["growth level", "growth direction"])]},
    {"id": "V04", "name": "Policy and liquidity (Druckenmiller, Bessent)", "date": None, "levels": ["A"],
     "source": "card 1 rules R1-R4 (CARD_1.4_policy_liquidity.md), one version each, stand-ins; none",
     "subrules": [
         sr("V04.R1", "v04_r1", "R1 squeeze: val(oil_12m) > 0, val(dollar_12m) > 0 and FF above FF 12 months earlier: "
            "T10 T20 +1. " + V04_TAIL,
            {"on": br("R1 squeeze: val(oil_12m) > 0, val(dollar_12m) > 0 and FF above FF 12 months earlier: T10 T20 +1",
                      _t(["T10", "T20"], 1))},
            ["val(oil_12m)", "val(dollar_12m)", "FF(t)", "FF(t-12)"], tail=12),
         sr("V04.R2", "v04_r2", "R2 tightening into warnings: FF at least 0.25 above FF 12 months earlier and at least "
            "two of the warnings that can be read (val(curve) < 0; val(baa_speed) > 0; val(m2) below val(m2) 24 months "
            "earlier); with only two readable, both: T10 T20 +1. " + V04_TAIL,
            {"on": br("R2 tightening into warnings: FF at least 0.25 above FF 12 months earlier and at least two of the "
                      "warnings that can be read (val(curve) < 0; val(baa_speed) > 0; val(m2) below val(m2) 24 months "
                      "earlier); with only two readable, both: T10 T20 +1", _t(["T10", "T20"], 1))},
            ["FF(t)", "FF(t-12)", "val(curve)", "val(baa_speed)", "val(m2) at t and t-24"], tail=12),
         sr("V04.R3", "v04_r3", "R3 easing into strength: FF at least 0.25 below FF 3 months earlier, S(baa) < 50 and "
            "val(trend) > 0: US +1, T10 T20 -1. " + V04_TAIL,
            {"on": br("R3 easing into strength: FF at least 0.25 below FF 3 months earlier, S(baa) < 50 and val(trend) > "
                      "0: US +1, T10 T20 -1", _m(_t(["US"], 1), _t(["T10", "T20"], -1)))},
            ["FF(t)", "FF(t-3)", "S(baa)", "val(trend)"], tail=12),
         sr("V04.R4", "v04_r4", "R4 behind on inflation: val(core_cpi) > 5.0 and FF < val(core_cpi): T10 T20 -1, US -1, "
            "CMD +1 (no tail)",
            {"on": br("R4 behind on inflation: val(core_cpi) > 5.0 and FF < val(core_cpi): T10 T20 -1, US -1, CMD +1",
                      _m(_t(["T10", "T20"], -1), _t(["US"], -1), _t(["CMD"], 1)))},
            ["val(core_cpi)", "FF(t)"])]},
    {"id": "V05a", "name": "Credit cycle, against the crowd (Marks)", "date": "2018-10", "levels": ["A"],
     "source": "Marks, \"Mastering the Market Cycle\", 2018-10 (direction only; thirds and sizes written here)",
     "subrules": [
         sr("V05a.baa", "pair", "S(baa) >= 67 (spreads wide): HY +2, US +1. S(baa) <= 33 (tight): HY -2, US -1",
            {"high": br("S(baa) >= 67 (spreads wide): HY +2, US +1", T(HY=2, US=1)),
             "low": br("S(baa) <= 33 (tight): HY -2, US -1", T(HY=-2, US=-1))},
            ["S(baa)"], x="baa", hi=67, lo=33)]},
    {"id": "V05b", "name": "Credit cycle, with the direction", "date": None, "levels": ["A", "B"],
     "source": "written here; idea from Gilchrist and Zakrajsek (AER 2012-06), whose measure is not used; none",
     "subrules": [
         sr("V05b.baa_speed", "pair", "S(baa_speed) >= 67 (widening fast): HY US -1, T10 T20 +1; SMALL FIN DISC IND -1, "
            "STAP UTIL HLTH +1. S(baa_speed) <= 33 (narrowing fast): HY US +1, T10 T20 -1; SMALL FIN DISC IND +1, STAP "
            "UTIL HLTH -1",
            {"high": br("S(baa_speed) >= 67 (widening fast): HY US -1, T10 T20 +1; SMALL FIN DISC IND -1, STAP UTIL HLTH "
                        "+1", _m(_t(["HY", "US"], -1), _t(["T10", "T20"], 1), _t(["SMALL", "FIN", "DISC", "IND"], -1),
                                 _t(["STAP", "UTIL", "HLTH"], 1))),
             "low": br("S(baa_speed) <= 33 (narrowing fast): HY US +1, T10 T20 -1; SMALL FIN DISC IND +1, STAP UTIL HLTH "
                       "-1", _m(_t(["HY", "US"], 1), _t(["T10", "T20"], -1), _t(["SMALL", "FIN", "DISC", "IND"], 1),
                                _t(["STAP", "UTIL", "HLTH"], -1)))},
            ["S(baa_speed)"], x="baa_speed", hi=67, lo=33)]},
    {"id": "V06", "name": "Yield curve", "date": None, "levels": ["A", "B"],
     "source": "written here; signal from Estrella and Mishkin (FRBNY Current Issues 2(7), 1996-06); none",
     "subrules": [
         sr("V06.curve", "v06", "val(curve) < 0 at t or at any of the 11 month-ends t-1..t-11: T10 T20 CASH +1, US HY "
            "-1; STAP UTIL HLTH +1, SMALL FIN DISC IND -1. Else, if S(curve) <= 33 (steepest third): US HY +1, CASH -1; "
            "SMALL FIN DISC IND +1",
            {"inverted": br("val(curve) < 0 at t or at any of the 11 month-ends t-1..t-11: T10 T20 CASH +1, US HY -1; "
                            "STAP UTIL HLTH +1, SMALL FIN DISC IND -1",
                            _m(_t(["T10", "T20", "CASH"], 1), _t(["US", "HY"], -1), _t(["STAP", "UTIL", "HLTH"], 1),
                               _t(["SMALL", "FIN", "DISC", "IND"], -1))),
             "steep": br("Else, if S(curve) <= 33 (steepest third): US HY +1, CASH -1; SMALL FIN DISC IND +1",
                         _m(_t(["US", "HY"], 1), _t(["CASH"], -1), _t(["SMALL", "FIN", "DISC", "IND"], 1)))},
            ["val(curve) at t..t-11", "S(curve)"], lookback=11)]},
    {"id": "V07", "name": "Valuation (Campbell and Shiller)", "date": "1998-01", "levels": ["A"],
     "source": "Campbell and Shiller, Journal of Portfolio Management 24(2), Winter 1998 (1998-01); their horizon is "
               "ten years, ours 6-12 months",
     "subrules": [
         sr("V07.cape", "pair", "S(cape) >= 80: US -1; S(cape) <= 20: US +1",
            {"high": br("S(cape) >= 80: US -1", T(US=-1)), "low": br("S(cape) <= 20: US +1", T(US=1))},
            ["S(cape)"], x="cape", hi=80, lo=20)]},
    {"id": "V08a", "name": "Trend, asset classes", "date": "2007-03", "levels": ["A"],
     "source": "Faber, \"A Quantitative Approach to Tactical Asset Allocation\", Journal of Wealth Management, 2007-03 "
               "(his items US, DM, T10, CMD and REITs); applied here also to EM, T20, HY, GOLD; CASH line written here",
     "faber_items": ["US", "DM", "T10", "CMD"],
     "subrules": [sr("V08a.%s" % i, "v08a_item",
                     "each item but CASH: total-return level at t above the average of its levels at the 10 month-ends "
                     "t-9..t (t included; all 10 needed): +1, else -1",
                     {"above": br("each item but CASH: total-return level at t above the average of its levels at the "
                                  "10 month-ends t-9..t (t included; all 10 needed): +1, else -1", {i: 1}),
                      "below": br("each item but CASH: total-return level at t above the average of its levels at the "
                                  "10 month-ends t-9..t (t included; all 10 needed): +1, else -1", {i: -1})},
                     ["%s total-return level t-9..t" % i], item=i, n=10)
                  for i in LEVEL_A if i != "CASH"],
     "cash_text": "CASH +1 when more than half of the other items with a V08a stance at t are -1, else 0"},
    {"id": "V08b", "name": "Trend, sectors", "date": "1999-08", "levels": ["B"],
     "source": "Moskowitz and Grinblatt, Journal of Finance, 1999-08 (20 industries ranked on 6-month returns, top and "
               "bottom three)",
     "subrules": [sr("V08b.rank", "v08b",
                     "among the 11 sector items with a 6-month total return to t (at least 8 needed): the 3 highest +1, "
                     "the 3 lowest -1; a tie at the cut goes to the item earlier in the menu order of 3.2; SMALL no "
                     "stance",
                     {"ranked": br("among the 11 sector items with a 6-month total return to t (at least 8 needed): the "
                                   "3 highest +1, the 3 lowest -1", _t(SECTORS, 0))},
                     ["6-month total return of the 11 sectors"], months=6, min_items=8, top=3, bottom=3)]},
    {"id": "V09", "name": "Oil and copper", "date": None, "levels": ["A", "B"],
     "source": "written here, from card 5's causal model (chain 3); none",
     "subrules": [
         sr("V09.oil", "v09_oil", "val(oil_curve) > 0 and val(oil_12m) > 0: CMD +1; ENE +2, DISC -1. val(oil_curve) < 0 "
            "and val(oil_12m) < 0: CMD -1; ENE -2, DISC +1.",
            {"tight": br("val(oil_curve) > 0 and val(oil_12m) > 0: CMD +1; ENE +2, DISC -1", T(CMD=1, ENE=2, DISC=-1)),
             "loose": br("val(oil_curve) < 0 and val(oil_12m) < 0: CMD -1; ENE -2, DISC +1", T(CMD=-1, ENE=-2, DISC=1))},
            ["val(oil_curve)", "val(oil_12m)"]),
         sr("V09.copper", "pair", "S(copper_12m) <= 33 (copper strong): EM +1; MAT IND +1. S(copper_12m) >= 67: EM -1; "
            "MAT IND -1",
            {"low": br("S(copper_12m) <= 33 (copper strong): EM +1; MAT IND +1", T(EM=1, MAT=1, IND=1)),
             "high": br("S(copper_12m) >= 67: EM -1; MAT IND -1", T(EM=-1, MAT=-1, IND=-1))},
            ["S(copper_12m)"], x="copper_12m", hi=67, lo=33)]},
    {"id": "V10", "name": "Dollar cycle", "date": None, "levels": ["A", "B"], "source": "written here (no source table); none",
     "subrules": [
         sr("V10.dollar", "pair", "S(dollar_12m) >= 67: US +1, DM EM CMD GOLD -1; MAT ENE -1. S(dollar_12m) <= 33: the "
            "reverse",
            {"high": br("S(dollar_12m) >= 67: US +1, DM EM CMD GOLD -1; MAT ENE -1",
                        _m(_t(["US"], 1), _t(["DM", "EM", "CMD", "GOLD"], -1), _t(["MAT", "ENE"], -1))),
             "low": br("S(dollar_12m) <= 33: the reverse",
                       _m(_t(["US"], -1), _t(["DM", "EM", "CMD", "GOLD"], 1), _t(["MAT", "ENE"], 1)))},
            ["S(dollar_12m)"], x="dollar_12m", hi=67, lo=33)]},
    {"id": "V11", "name": "Money and the Fed", "date": None, "levels": ["A", "B"],
     "source": "written here from card 1's chain C5, which card 1 marks ASSERTED and calls its weakest link; none",
     "subrules": [
         sr("V11.money", "v11", "S(m2) <= 33 (money growing fast) and val(fed_gate) < 1.0: US EM HY GOLD +1; SMALL +1. "
            "S(m2) >= 67 and val(fed_gate) >= 1.0: US EM HY -1, CASH +1; SMALL -1",
            {"easy": br("S(m2) <= 33 (money growing fast) and val(fed_gate) < 1.0: US EM HY GOLD +1; SMALL +1",
                        _m(_t(["US", "EM", "HY", "GOLD"], 1), _t(["SMALL"], 1))),
             "tight": br("S(m2) >= 67 and val(fed_gate) >= 1.0: US EM HY -1, CASH +1; SMALL -1",
                         _m(_t(["US", "EM", "HY"], -1), _t(["CASH"], 1), _t(["SMALL"], -1)))},
            ["S(m2)", "val(fed_gate)"])]},
    {"id": "V12", "name": "Sentiment, against the crowd", "date": "2000-03", "levels": ["A"],
     "source": "Fisher and Statman, Financial Analysts Journal 56(2), 2000-03; AAII as the individual-investor survey "
               "(the build's check confirms); CASH written here",
     "subrules": [
         sr("V12.aaii", "pair", "S(aaii) >= 67: US -1, CASH +1. S(aaii) <= 33: US +1, CASH -1",
            {"high": br("S(aaii) >= 67: US -1, CASH +1", T(US=-1, CASH=1)),
             "low": br("S(aaii) <= 33: US +1, CASH -1", T(US=1, CASH=-1))},
            ["S(aaii)"], x="aaii", hi=67, lo=33)]},
    {"id": "V13", "name": "Yields and spreads", "date": None, "levels": ["A"],
     "source": "written here (the earnings-yield gap, the real yield and the Baa spread are not in Campbell and "
               "Shiller); none",
     "subrules": [
         sr("V13.ey_gap", "pair", "S(ey_gap) >= 67 (stocks dear against bonds): US -1, T10 +1; S(ey_gap) <= 33: US +1, "
            "T10 -1.",
            {"high": br("S(ey_gap) >= 67 (stocks dear against bonds): US -1, T10 +1", T(US=-1, T10=1)),
             "low": br("S(ey_gap) <= 33: US +1, T10 -1", T(US=1, T10=-1))},
            ["S(ey_gap)"], x="ey_gap", hi=67, lo=33),
         sr("V13.realyield", "pair", "S(realyield) >= 67: T10 T20 +1; S(realyield) <= 33: T10 T20 -1, GOLD +1.",
            {"high": br("S(realyield) >= 67: T10 T20 +1", T(T10=1, T20=1)),
             "low": br("S(realyield) <= 33: T10 T20 -1, GOLD +1", T(T10=-1, T20=-1, GOLD=1))},
            ["S(realyield)"], x="realyield", hi=67, lo=33),
         sr("V13.baa", "pair", "S(baa) >= 67: HY +1; S(baa) <= 33: HY -1",
            {"high": br("S(baa) >= 67: HY +1", T(HY=1)), "low": br("S(baa) <= 33: HY -1", T(HY=-1))},
            ["S(baa)"], x="baa", hi=67, lo=33)]},
    {"id": "V14", "name": "Debt cycle rules (Bridgewater card)", "date": None, "levels": ["A"],
     "source": "card 2 rules R1-R2 (CARD_1.4_regime_debt_cycle.md), stand-ins; none",
     "subrules": [
         sr("V14.R1", "v14_r1", "R1 not paid to hold: val(realyield) < 0: T10 T20 -1.",
            {"on": br("R1 not paid to hold: val(realyield) < 0: T10 T20 -1", T(T10=-1, T20=-1))}, ["val(realyield)"]),
         sr("V14.R2", "v14_r2", "R2 rates-only repricing: on at t when, at t or at any of the 12 month-ends before, "
            "val(y10_12m) >= 1.5 and the S&P 500's 12-month price change in % (board spx level) >= -10 x val(y10_12m): "
            "US -1",
            {"on": br("R2 rates-only repricing: on at t when, at t or at any of the 12 month-ends before, val(y10_12m) >= "
                      "1.5 and the S&P 500's 12-month price change in % (board spx level) >= -10 x val(y10_12m): US -1",
                      T(US=-1))},
            ["val(y10_12m)", "spx(t)", "spx(t-12)"], tail=12)]},
]

# V15: one sub-rule per situation (2.13 combined column; state 1 adds its move, 0 or grey nothing)
_SIT = [("S01", "S01: US -1, CASH +1; SMALL TECH -1", T(US=-1, CASH=1, SMALL=-1, TECH=-1)),
        ("S02", "S02: US -1, T10 +1", T(US=-1, T10=1)),
        ("S03", "S03: T20 -1, US -1, CASH +1", T(T20=-1, US=-1, CASH=1)),
        ("S04", "S04: no level-A tilt; ENE +1, DISC IND -1", T(ENE=1, DISC=-1, IND=-1)),
        ("S05", "S05: T10 T20 -1, CASH +1, CMD +1", T(T10=-1, T20=-1, CASH=1, CMD=1)),
        ("S06", "S06: US -1, T10 +1; SMALL -1", T(US=-1, T10=1, SMALL=-1)),
        ("S07", "S07, S08: US -1, CASH +1; TECH -1", T(US=-1, CASH=1, TECH=-1)),
        ("S08", "S07, S08: US -1, CASH +1; TECH -1", T(US=-1, CASH=1, TECH=-1)),
        ("S09", "S09: EM DM CMD -1, CASH +1", T(EM=-1, DM=-1, CMD=-1, CASH=1)),
        ("S10", "S10, S11: US -1, CASH +1", T(US=-1, CASH=1)),
        ("S11", "S10, S11: US -1, CASH +1", T(US=-1, CASH=1)),
        ("S12", "S12: US +1, CASH -1", T(US=1, CASH=-1)),
        ("S13", "S13: T20 +1, CASH -1", T(T20=1, CASH=-1)),
        ("S14", "S14: US -1, CMD +1; ENE +1", T(US=-1, CMD=1, ENE=1))]
VIEWS.append({"id": "V15", "name": "The situations of part 2", "date": None, "levels": ["A", "B"],
              "source": "part 2 (2.2, 2.13 combined column), registered 2026-12-07; states from "
                        "results_2026-12/states_deciding.csv; none",
              "note": "S17: no stance at this menu (no sub-rule). S12 is unconditional here; in part 2 it only restores "
                      "stock weight.",
              "subrules": [sr("V15.%s" % s, "situation", "every situation with state 1 adds its move; state 0 or grey "
                              "('') adds nothing. " + f, {"on": br(f, t)}, ["state of %s" % s], sit=s)
                           for s, f, t in _SIT]})

VIEW_IDS = [v["id"] for v in VIEWS]
BY_ID = {v["id"]: v for v in VIEWS}
DATED = {v["id"]: v["date"] for v in VIEWS if v["date"]}

# 3.5 S8: shared readings counted once per view that uses them (printed in the census)
SHARED = {"Baa spread S(baa)": ["V04 (R3)", "V05a", "V13"], "Fed funds FF / fed_gate": ["V04", "V11"],
          "real yield": ["V13", "V14"], "dollar_12m": ["V04 (R1)", "V10"]}


def subrule_levels(s):
    """Levels at which a sub-rule has tilts (in any branch). V08b's ranking tilts the 11 sectors (level B)."""
    lv = set()
    for b in s["branches"].values():
        for i in b["tilts"]:
            lv.add(LEVEL_OF[i])
    return lv


def render(view_id):
    """The registry's tilts per sub-rule and branch: {(subrule, branch): {item: tilt}} (for the protocol test)."""
    v = BY_ID[view_id]
    return {(s["id"], b): dict(x["tilts"]) for s in v["subrules"] for b, x in s["branches"].items()}
