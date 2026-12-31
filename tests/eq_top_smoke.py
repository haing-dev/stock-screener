"""Smoke test for tools/equity/wrds/eq_top.py on INVENTED frames (no WRDS data): python3 tests/eq_top_smoke.py

Part 1: the known answer of a small case, computed here independently (plain loops over the invented frames).
Part 2: planted faults (behaviour only): copies of the module with one fault each must fail part 1's checks.
Every filer below is invented (manager numbers 600000+ and invented names); the named investors of eq_rec appear only
under their listed numbers with invented figures.
"""
import io
import os
import sys
import types

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "tools", "equity", "wrds")
sys.path.insert(0, LIB)
import eq_rec  # noqa: E402

SRC = open(os.path.join(LIB, "eq_top.py"), encoding="utf-8").read()

# ---------------------------------------------------------------------------------------------- invented frames
WIN = []                                   # written out by hand, not taken from the module
for y in (2021, 2022, 2023, 2024, 2025):
    for md in ("03-31", "06-30", "09-30", "12-31"):
        d = "%d-%s" % (y, md)
        if "2021-12-31" <= d <= "2025-09-30":
            WIN.append(d)
assert len(WIN) == 16


def year_of(d):
    return int(d[:4]) + 1 if d[5:7] == "12" else int(d[:4])


rng = np.random.default_rng(11)
plain = list(range(600000, 600080))        # 80 ordinary filers that qualify
BROKEN_POS = 600100                        # best returns, one window quarter with 3 CRSP holdings
BROKEN_VAL = 600101                        # best returns, one window quarter with 13F value $90m
BROKEN_GAP = 600102                        # best returns, no row in one window quarter
BROKEN_NA = 600103                         # best returns, mw20 missing in one window quarter
SMALL = 600104                             # best returns, 13F value $490m at 2025-09
PRE = 600105                               # huge return only in 2021-09 (outside the window), weak inside
TIE_A, TIE_B = 600111, 600110              # identical series: 600110 must come first
BOOK = 600107                              # mw20 middling, whole book (mw) excellent
OLD = 600108                               # broken before the window (2019), unbroken inside: in the universe
NAMED_IN, NAMED_BROKEN, NAMED_SMALL, PECONIC = 14460, 11194, 7142, 600109   # 13408 (Terry Smith) left out of the pull
ALL = plain + [BROKEN_POS, BROKEN_VAL, BROKEN_GAP, BROKEN_NA, SMALL, PRE, TIE_A, TIE_B, BOOK, OLD,
               NAMED_IN, NAMED_BROKEN, NAMED_SMALL, PECONIC]

ret20, retall, vall, ncrsp = {}, {}, {}, {}
for m in ALL:
    base = rng.normal(0.02, 0.01)
    for d in eq_rec.QW:
        r = base + rng.normal(0, 0.04)
        ret20[m, d] = r
        retall[m, d] = r - 0.01 + rng.normal(0, 0.01)
        vall[m, d] = 2e9 + 1e6 * (m % 997)
        ncrsp[m, d] = 40
for m in (BROKEN_POS, BROKEN_VAL, BROKEN_GAP, BROKEN_NA, SMALL, NAMED_BROKEN, NAMED_SMALL):
    for d in WIN:
        ret20[m, d] = 0.15
ncrsp[BROKEN_POS, "2023-06-30"] = 3
vall[BROKEN_VAL, "2024-03-31"] = 9e7
vall[SMALL, "2025-09-30"] = 4.9e8
vall[NAMED_SMALL, "2025-09-30"] = 3e8
ncrsp[NAMED_BROKEN, "2022-09-30"] = 2
for d in eq_rec.QW:
    ret20[PRE, d] = 0.0
    ret20[TIE_B, d] = ret20[TIE_A, d]
    retall[TIE_B, d] = retall[TIE_A, d]
ret20[PRE, "2021-09-30"] = 5.0            # one quarter before the window
ret20[PRE, "2025-09-30"] = -0.9           # ... and a bad last quarter inside it
for d in WIN:
    ret20[BOOK, d] = 0.01
    retall[BOOK, d] = 0.12
    ret20[NAMED_IN, d] = 0.10
ncrsp[OLD, "2019-06-30"] = 1
gap = {(BROKEN_GAP, "2022-12-31")}
na20 = {(BROKEN_NA, "2025-03-31")}

store = {"eq_rec_names": pd.DataFrame(
    [(m, "INVENTED FILER %d LLC" % m, "2025-09-30") for m in ALL if m != PECONIC]
    + [(PECONIC, "PECONIC PARTNERS LLC", "2025-09-30"), (600000, "OLD NAME OF 600000", "2015-06-30")],
    columns=["mgrno", "mgrname", "rdate2"])}
months = [y * 100 + mo for y in range(2010, 2026) for mo in range(1, 13) if y * 100 + mo >= 201012]
store["eq_rec_spy"] = pd.DataFrame({"yyyymm": months, "mthret": [0.01 if mo < 202201 else 0.012 for mo in months]})
for d in eq_rec.QW:
    rows = []
    for m in ALL:
        if (m, d) in gap:
            continue
        rows.append((m, 300, vall[m, d], ncrsp[m, d], vall[m, d] * 0.9, retall[m, d], 1.0,
                     np.nan if (m, d) in na20 else ret20[m, d]))
    store["eq_rec_q_%s" % d[:7].replace("-", "")] = pd.DataFrame(
        rows, columns=["mgrno", "nall", "vall", "ncrsp", "vcrsp", "mw", "cov", "mw20"])


def load(n):
    b = io.StringIO()
    store[n].to_csv(b, index=False)
    b.seek(0)
    return pd.read_csv(b)


# ------------------------------------------------------------------------------------------ expected (by hand)
def expected():
    univ = []
    for m in ALL:
        okq = all((m, d) not in gap and (m, d) not in na20 and ncrsp[m, d] >= 5 and vall[m, d] >= 1e8 for d in WIN)
        if okq and vall[m, "2025-09-30"] >= 5e8:
            c = 1.0
            for d in WIN:
                c *= 1 + ret20[m, d]
            ca = 1.0
            for d in WIN:
                ca *= 1 + retall[m, d]
            yrs = []
            for y in (2022, 2023, 2024, 2025):
                cy = 1.0
                for d in WIN:
                    if year_of(d) == y:
                        cy *= 1 + ret20[m, d]
                yrs.append(cy - 1)
            univ.append((m, c ** 0.25 - 1, ca ** 0.25 - 1, yrs))
    univ.sort(key=lambda r: (-r[1], r[0]))
    return univ


def pct(x):
    return "%.1f" % (100 * x)


def run(src):
    mod = types.ModuleType("eq_top")
    exec(compile(src, "eq_top_variant", "exec"), mod.__dict__)
    lines = []
    try:
        mod.top(load, lambda *a: lines.append(" ".join(map(str, a))))
    except Exception as e:  # noqa: BLE001
        lines.append("EXCEPTION %s" % e)
    return lines


def check(lines):
    """the failed checks (an empty list = all pass)"""
    bad = []
    exp = expected()
    txt = "\n".join(lines)
    if any(l.startswith("EXCEPTION") for l in lines):
        return ["exception: " + [l for l in lines if l.startswith("EXCEPTION")][0]]
    top = [l.split(" | ") for l in lines if l.startswith("TOP | ")]
    if len(top) != 50:
        bad.append("%d TOP lines, not 50" % len(top))
    if "THE UNIVERSE: %d" % len(exp) not in txt:
        bad.append("universe count is not %d" % len(exp))
    if "filers in the pull (any quarter 2010-12 .. 2025-09): %d" % len(ALL) not in txt:
        bad.append("pull count")
    for i, (t, e) in enumerate(zip(top, exp)):
        want = [str(i + 1), str(e[0]), "INVENTED FILER %d LLC" % e[0], "%.0f" % (vall[e[0], "2025-09-30"] / 1e6),
                "40 / 300", pct(e[1]), pct(e[2]), " ".join(pct(v) for v in e[3])]
        if t[1:] != want:
            bad.append("line %d is %s, expected %s" % (i + 1, t[1:], want))
            break
    ids = [int(t[2]) for t in top]
    for m in (BROKEN_POS, BROKEN_VAL, BROKEN_GAP, BROKEN_NA, SMALL, NAMED_SMALL, NAMED_BROKEN):
        if m in ids:
            bad.append("%d must not be listed" % m)
    if ids and ids[0] != NAMED_IN:
        bad.append("first is %s, not %d" % (ids[0], NAMED_IN))
    if TIE_A in ids and TIE_B in ids and ids.index(TIE_B) > ids.index(TIE_A):
        bad.append("tie not broken by the manager number")
    spy4 = pct(1.012 ** 12 - 1)
    if "four-year ann %% %s | calendar years 2022 2023 2024 2025 %% %s" % (spy4, " ".join([spy4] * 4)) not in txt:
        bad.append("SPY line")
    named = {}
    for l in lines:
        if l.startswith("NAMED | "):
            p = l.split(" | ")
            named[p[2]] = p[3]
    pos = [e[0] for e in exp]
    want_named = {"14460": "place %d of %d" % (pos.index(NAMED_IN) + 1, len(exp)),
                  "11194": "not unbroken: 15 of 16 quarters pass the bars",
                  "7142": "below the size bar: 13F value 2025-09 $300m",
                  "13408": "not in the pull",
                  str(PECONIC): "place %d of %d" % (pos.index(PECONIC) + 1, len(exp))}
    for k, v in want_named.items():
        if named.get(k) != v:
            bad.append("named %s: %r, expected %r" % (k, named.get(k), v))
    if "NAMED | Joel Greenblatt | - | fund record only (no 13F filer number listed)" not in txt:
        bad.append("fund-only investor line")
    if not lines or lines[-1] != "ALL DONE":
        bad.append("no ALL DONE")
    return bad


# ------------------------------------------------------------------------------------------------------- part 1
lines = run(SRC)
fails = check(lines)
exp = expected()
assert len(exp) > 50 and OLD in [e[0] for e in exp] and PRE in [e[0] for e in exp]
for l in lines[:8]:
    print(l)
print("...")
print("universe %d, TOP lines %d" % (len(exp), sum(l.startswith("TOP | ") for l in lines)))
assert not fails, fails
print("PART 1 OK: the known answer")

# ------------------------------------------------------------------------------------------------------- part 2
FAULTS = [
    ("window one quarter early", 'r20 = [float(piv["mw20"].at[m, x]) for x in WIN]',
     'r20 = [float(piv["mw20"].at[m, x]) for x in eq_rec.QW[-17:-1]]'),
    ("window one quarter early (bars too)", '"2021-12-31" <= q <= "2025-09-30"]', '"2021-09-30" <= q <= "2025-06-30"]'),
    ("a broken record let in", "full = nok.index[nok == NQ]", "full = nok.index[nok >= NQ - 1]"),
    ("the CRSP-holdings bar dropped", "(piv[\"ncrsp\"][WIN] >= eq_rec.MIN_POS) & ", ""),
    ("mw20 missing not a break", " & piv[\"mw20\"][WIN].notna())", ")"),
    ("the size bar ignored", "val_last[m] >= SIZE_BAR", "val_last[m] >= 0"),
    ("the size bar on 2025-06", 'val_last = piv["vall"][LAST]', 'val_last = piv["vall"]["2025-06-30"]'),
    ("the whole book in place of the 20 largest", 'r20 = [float(piv["mw20"]', 'r20 = [float(piv["mw"]'),
    ("a wrong annualisation", "f20 = eq_rec._ann(eq_rec._chain(r20), NQ)", "f20 = eq_rec._chain(r20) / 4"),
    ("annualised over 20 quarters", "f20 = eq_rec._ann(eq_rec._chain(r20), NQ)", "f20 = eq_rec._ann(eq_rec._chain(r20), 20)"),
    ("49 lines", "rows[:TOP_N]", "rows[:TOP_N - 1]"),
    ("51 lines", "rows[:TOP_N]", "rows[:TOP_N + 1]"),
    ("ties the other way", "rows.sort(key=lambda r: (-r[1], r[0]))", "rows.sort(key=lambda r: (-r[1], -r[0]))"),
    ("ranked lowest first", "rows.sort(key=lambda r: (-r[1], r[0]))", "rows.sort(key=lambda r: (r[1], r[0]))"),
]
caught = missed = 0
for name, a, b in FAULTS:
    if SRC.count(a) != 1:
        raise SystemExit("planted fault %r: anchor found %d times" % (name, SRC.count(a)))
    f = check(run(SRC.replace(a, b)))
    if f:
        caught += 1
        print("caught  %-42s %s" % (name, f[0][:90]))
    else:
        missed += 1
        print("MISSED  %s" % name)
print("PART 2: planted faults %d, caught %d, missed %d" % (len(FAULTS), caught, missed))
assert missed == 0
print("\nEQ_TOP SMOKE OK")
