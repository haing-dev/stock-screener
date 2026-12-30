"""Says-and-does screens whose criteria use forms that screens/ver.py does not hold (reading round 3, A22, 2026-12-30).

Why a module of its own: the desk system pins screens/ver.py as it is (SYSTEM_REGISTRATION_v1 20.1 and 20.9: engine
ver-live-1.1.0 with exactly its eighteen forms; desks/figures.py check_engine and the sha256 under "uses" in
desks/registry.json). So ver.py is not changed, and the three forms that the screens of Chris Bloomstran (v_blo) and
Joel Greenblatt (v_grb) need live here, as VERIFIED_CRITERIA_SPEC_v1.md section 10a registered them on 2026-12-23:

  | roe | net income / average common equity | net income of the last 12 months / shareholders' equity at the latest
    balance sheet; missing when equity is not positive |
  | lev | net debt / assets | net debt (as in `ey`) / total assets at the latest balance sheet |
  | sp  | sales / enterprise value | sales of the last 12 months / (market value + net debt); missing when that sum is
    not positive |

Total assets is the concept "assets" of qs.extract, read as filed at the latest balance sheet like ver's other
balance-sheet figures. A missing figure fails a criterion (section 7): roe is missing without net income or without a
positive equity; lev without net debt or without positive total assets; sp without sales or net debt, or when market
value plus net debt is not positive. Net cash gives a negative lev; sales of zero give an sp of 0, negative sales a
negative sp.

How it reuses ver (never a copy of its code): every figure of ver comes from ver.account_measures and ver.value_of
(called); the fixed screen rule is ver.Screen's own code. The methods of ver.Screen that look up a measure (__init__,
measures, screen, cells, sentences) and ver.fmt and ver.load are taken as the SAME code objects and run here with a
namespace in which MEAS, fmt, value_of, account_measures, ENGINE, Screen, SPEC_FILE and SKIPPED are this module's and
every other name (MIN_SECTOR, PORTFOLIO_N, spec_hash, the sector map, ...) is looked up in ver at the time of the call.
So the places inside sectors, the pass rule, the match score, the first 20 and spec_hash under the rule name
ver-live-1.0.0 are one piece of code for every says-and-does screen; tests/screens_smoke.py checks that the code
objects are ver's and that a screen of ver's forms gives the same list, cells and hash through both classes.
"""
import os
import types

from . import ver

ENGINE = "verx-live-1.0.0"            # the forms of ver-live-1.1.0 (called from ver) plus roe, lev and sp
SPEC_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "verified_x.json")
SKIPPED = []                          # specs of this file that could not be loaded in this run (shown in the status)
NEW = {
    "roe": ("Return on equity", "pc", "net profit against shareholders' equity"),
    "lev": ("Net debt", "pc", "net debt against total assets"),
    "sp": ("Sales to value", "x", "sales against the whole value of the company"),
}
MEAS = dict(ver.MEAS, **NEW)
ACCOUNT_KEYS = ver.ACCOUNT_KEYS + ("assets", "roe", "lev")


def account_measures(cd, asof):
    """ver's accounts side, plus total assets, roe and lev (None = missing)"""
    m = ver.account_measures(cd, asof)              # a fresh copy each call
    m.update({k: None for k in ACCOUNT_KEYS if k not in ver.ACCOUNT_KEYS})     # the keys this module adds
    if m["fy"] is None or m["stale"]:               # as ver: no accounts in use, nothing measured
        return m
    at = cd.latest_bs_date()
    if at:
        m["assets"] = ver._bs(cd, "assets", at)
        if m["ni_t"] is not None and m["equity"] is not None and m["equity"] > 0:
            m["roe"] = m["ni_t"] / m["equity"]
        if m["nd"] is not None and m["assets"] is not None and m["assets"] > 0:
            m["lev"] = m["nd"] / m["assets"]
    return m


def value_of(code, r):
    """sp against today's market value; every other measure as ver gives it (roe and lev are accounts figures)"""
    if code == "sp":
        m, mc = r["m"], r.get("mc")
        if m.get("rev_t") is None or m.get("nd") is None or not mc or mc + m["nd"] <= 0:
            return None
        return m["rev_t"] / (mc + m["nd"])
    return ver.value_of(code, r)


class _Names(dict):
    """this module's names first, then ver's, looked up at the time of the call"""

    def __missing__(self, k):
        return vars(ver)[k]


_NS = _Names(__builtins__=vars(ver)["__builtins__"], __name__=__name__)


def _same_code(f):
    """ver's function f, the same code object, run with the names of _NS"""
    return types.FunctionType(f.__code__, _NS, f.__name__, f.__defaults__, f.__closure__)


fmt = _same_code(ver.fmt)


class Screen(ver.Screen):
    """ver.Screen with this module's table of measures (the same code; see the module text)"""
    __init__ = _same_code(ver.Screen.__init__)
    measures = _same_code(ver.Screen.measures)
    screen = _same_code(ver.Screen.screen)
    cells = _same_code(ver.Screen.cells)
    sentences = _same_code(ver.Screen.sentences)


load = _same_code(ver.load)
_NS.update(MEAS=MEAS, fmt=fmt, value_of=value_of, account_measures=account_measures, ENGINE=ENGINE, Screen=Screen,
           SPEC_FILE=SPEC_FILE, SKIPPED=SKIPPED)
