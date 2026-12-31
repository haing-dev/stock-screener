"""Smoke test for tools/equity/wrds/eq_top.py on INVENTED frames (no WRDS data): python3 tests/eq_top_smoke.py

Part 1: the known answer, computed here independently (plain loops over the invented frames), on a large run
(universe over 50) and a small run (universe under 50).
Part 2: planted faults (behaviour only): copies of the module with one fault each must fail part 1's checks. A
planted fault whose anchor text is not found exactly once is an ERROR OF THE TEST, never counted as caught.
Every filer below is invented (manager numbers 600000+ and invented names); the named investors of eq_rec appear only
under their listed numbers with invented figures.
1.1 (2026-12-31, after the independent re-read): bars at exact equality, the -100% chain, the unbroken count, the
"lines printed" line on a small universe, a SPY series that differs by month and year, mw missing with mw20
present, mixed-case names for a listed pattern, anchor errors kept apart from caught faults.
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
BOOK = 600107                              # mw20 middling, whole book (mw) excellent
OLD = 600108                               # broken before the window (2019), unbroken inside: in the universe
PECONIC = 600109                           # name in mixed case: found by the pattern "PECONIC PARTNERS"
TIE_A, TIE_B = 600111, 600110              # identical series: 600110 must come first
AT_SIZE, UNDER_SIZE = 600120, 600121       # 13F value at 2025-09 exactly $500m (in) / $497m (out)
AT_POS, UNDER_POS = 600122, 600123         # one window quarter with exactly 5 (in) / 4 (out) CRSP holdings
AT_VAL, UNDER_VAL = 600124, 600125         # one window quarter with exactly $100m (in) / $99,999,999 (out)
RUIN = 600126                              # passes every bar, one quarter of mw20 = -100%: not ranked
MW_NA = 16080                              # listed investor number: mw missing, mw20 present in one quarter
NAMED_IN, NAMED_BROKEN, NAMED_SMALL = 14460, 11194, 7142   # 13408 (Terry Smith) left out of the pull
SPECIAL = [BROKEN_POS, BROKEN_VAL, BROKEN_GAP, BROKEN_NA, SMALL, PRE, TIE_A, TIE_B, BOOK, OLD, AT_SIZE, UNDER_SIZE,
           AT_POS, UNDER_POS, AT_VAL, UNDER_VAL, RUIN, MW_NA, NAMED_IN, NAMED_BROKEN, NAMED_SMALL, PECONIC]
ALL = plain + SPECIAL

ret20, retall, vall, ncrsp = {}, {}, {}, {}
for m in ALL:
    base = rng.normal(0.02, 0.01)
    for d in eq_rec.QW:
        r = base + rng.normal(0, 0.04)
        ret20[m, d] = r
        retall[m, d] = r - 0.01 + rng.normal(0, 0.01)
        vall[m, d] = 2e9 + 1e6 * (m % 997)
        ncrsp[m, d] = 40
for m in (BROKEN_POS, BROKEN_VAL, BROKEN_GAP, BROKEN_NA, SMALL, NAMED_BROKEN, NAMED_SMALL, UNDER_SIZE, UNDER_POS,
          UNDER_VAL, MW_NA):
    for d in WIN:
        ret20[m, d] = 0.15
ncrsp[BROKEN_POS, "2023-06-30"] = 3
vall[BROKEN_VAL, "2024-03-31"] = 9e7
vall[SMALL, "2025-09-30"] = 4.9e8
vall[NAMED_SMALL, "2025-09-30"] = 3e8
ncrsp[NAMED_BROKEN, "2022-09-30"] = 2
vall[AT_SIZE, "2025-09-30"] = 5e8
vall[UNDER_SIZE, "2025-09-30"] = 4.97e8
ncrsp[AT_POS, "2023-03-31"] = 5
ncrsp[UNDER_POS, "2023-03-31"] = 4
vall[AT_VAL, "2024-06-30"] = 1e8
vall[UNDER_VAL, "2024-06-30"] = 99999999.0
ret20[RUIN, "2023-09-30"] = -1.0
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
naall = {(MW_NA, "2024-09-30")}

MONTHS = [y * 100 + mo for y in range(2010, 2026) for mo in range(1, 13) if y * 100 + mo >= 201012]
SPY = {ym: 0.004 + 0.0015 * (ym % 100 % 5) + 0.002 * (ym // 100 - 2010) - (0.03 if ym == 202206 else 0.0)
       for ym in MONTHS}


def build_store(filers):
    st = {"eq_rec_names": pd.DataFrame(
        [(m, "INVENTED FILER %d LLC" % m, "2025-09-30") for m in filers if m != PECONIC]
        + [(PECONIC, "Peconic Partners LLC", "2025-09-30"), (600000, "OLD NAME OF 600000", "2015-06-30")],
        columns=["mgrno", "mgrname", "rdate2"])}
    st["eq_rec_spy"] = pd.DataFrame({"yyyymm": MONTHS, "mthret": [SPY[m] for m in MONTHS]})
    for d in eq_rec.QW:
        rows = []
        for m in filers:
            if (m, d) in gap:
                continue
            rows.append((m, 300, vall[m, d], ncrsp[m, d], vall[m, d] * 0.9,
                         np.nan if (m, d) in naall else retall[m, d], 1.0,
                         np.nan if (m, d) in na20 else ret20[m, d]))
        st["eq_rec_q_%s" % d[:7].replace("-", "")] = pd.DataFrame(
            rows, columns=["mgrno", "nall", "vall", "ncrsp", "vcrsp", "mw", "cov", "mw20"])
    return st


def loader(st):
    def load(n):
        b = io.StringIO()
        st[n].to_csv(b, index=False)
        b.seek(0)
        return pd.read_csv(b)
    return load


# ------------------------------------------------------------------------------------------ expected (by hand)
def qok(m, d):
    return ((m, d) not in gap and (m, d) not in na20 and (m, d) not in naall and ncrsp[m, d] >= 5
            and vall[m, d] >= 1e8)


def expected(filers):
    """(number unbroken, universe incl. not-rankable, ranked rows, left-out count)"""
    unbroken = [m for m in filers if all(qok(m, d) for d in WIN)]
    univ = [m for m in unbroken if vall[m, "2025-09-30"] >= 5e8]
    ranked, lost = [], 0
    for m in univ:
        c = ca = 1.0
        for d in WIN:
            c *= 1 + ret20[m, d]
            ca *= 1 + retall[m, d]
        if c <= 0:
            lost += 1
            continue
        yrs = []
        for y in (2022, 2023, 2024, 2025):
            cy = 1.0
            for d in WIN:
                if year_of(d) == y:
                    cy *= 1 + ret20[m, d]
            yrs.append(cy - 1)
        ranked.append((m, c ** 0.25 - 1, ca ** 0.25 - 1, yrs))
    ranked.sort(key=lambda r: (-r[1], r[0]))
    return len(unbroken), univ, ranked, lost


def pct(x):
    return "%.1f" % (100 * x)


def spy_expected():
    years = []
    for y in (2022, 2023, 2024, 2025):
        c = 1.0
        for mo in range(1, 13):
            c *= 1 + SPY[y * 100 + mo]
        years.append(c - 1)
    c4 = 1.0
    for y in years:
        c4 *= 1 + y
    return c4 ** 0.25 - 1, years


def run(src, st):
    mod = types.ModuleType("eq_top")
    exec(compile(src, "eq_top_variant", "exec"), mod.__dict__)
    lines = []
    try:
        mod.top(loader(st), lambda *a: lines.append(" ".join(map(str, a))))
    except Exception as e:  # noqa: BLE001
        lines.append("EXCEPTION %s" % e)
    return lines


def check(lines, filers):
    """(the failed checks, the number of checks made)"""
    bad, n = [], [0]

    def chk(cond, msg):
        n[0] += 1
        if not cond:
            bad.append(msg)

    if any(l.startswith("EXCEPTION") for l in lines):
        return ["exception: " + [l for l in lines if l.startswith("EXCEPTION")][0]], 1
    nunb, univ, ranked, lost = expected(filers)
    txt = "\n".join(lines)
    top = [l.split(" | ") for l in lines if l.startswith("TOP | ")]
    nlines = min(50, len(ranked))
    chk(len(top) == nlines, "%d TOP lines, not %d" % (len(top), nlines))
    chk("filers in the pull (any quarter 2010-12 .. 2025-09): %d" % len(filers) in txt, "pull count")
    chk("mw and mw20 present): %d\n" % nunb in txt, "unbroken count is not %d" % nunb)
    chk("THE UNIVERSE: %d" % len(univ) in txt, "universe count is not %d" % len(univ))
    chk("lines printed: %d of %d in the universe" % (nlines, len(ranked)) in txt,
        "lines printed is not %d of %d" % (nlines, len(ranked)))
    lo = [l for l in lines if l.startswith("left out of the ranking")]
    if lost:
        chk(lo == ["left out of the ranking: %d filers whose chained mw20 is -100%% or worse (no annualised figure)"
                   % lost], "left-out line %r" % lo)
    else:
        chk(not lo, "a left-out line without such a filer")
    for i, (t, e) in enumerate(zip(top, ranked)):
        want = [str(i + 1), str(e[0]), "INVENTED FILER %d LLC" % e[0] if e[0] != PECONIC else "Peconic Partners LLC",
                "%.0f" % (vall[e[0], "2025-09-30"] / 1e6), "40 / 300", pct(e[1]), pct(e[2]),
                " ".join(pct(v) for v in e[3])]
        chk(t[1:] == want, "line %d is %s, expected %s" % (i + 1, t[1:], want))
    ids = [int(t[2]) for t in top if t[2].isdigit()]
    for m in (BROKEN_POS, BROKEN_VAL, BROKEN_GAP, BROKEN_NA, SMALL, NAMED_SMALL, NAMED_BROKEN, UNDER_SIZE, UNDER_POS,
              UNDER_VAL, RUIN, MW_NA):
        chk(m not in ids, "%d must not be listed" % m)
    chk(bool(ids) and ids[0] == NAMED_IN, "first is %s, not %d" % (ids[:1], NAMED_IN))
    if TIE_A in ids and TIE_B in ids:
        chk(ids.index(TIE_B) < ids.index(TIE_A), "tie not broken by the manager number")
    s4, sy = spy_expected()
    chk("SPY (S&P 500 fund, total return) | four-year ann %% %s | calendar years 2022 2023 2024 2025 %% %s"
        % (pct(s4), " ".join(pct(v) for v in sy)) in txt, "SPY line")
    named = {}
    for l in lines:
        if l.startswith("NAMED | "):
            p = l.split(" | ")
            named[(p[1], p[2])] = p[3]
    pos = [e[0] for e in ranked]
    want_named = {("Dev Kantesaria", "14460"): "place %d of %d" % (pos.index(NAMED_IN) + 1, len(ranked)),
                  ("Chris Hohn", "11194"): "not unbroken: 15 of 16 quarters pass the bars",
                  ("Val Zlatev", "7142"): "below the size bar: 13F value 2025-09 $300m",
                  ("Glenn Greenberg", "16080"): "not unbroken: 15 of 16 quarters pass the bars",
                  ("Terry Smith (removed, reference)", "13408"): "not in the pull",
                  ("William Harnisch", str(PECONIC)): "place %d of %d" % (pos.index(PECONIC) + 1, len(ranked)),
                  ("Joel Greenblatt", "-"): "fund record only (no 13F filer number listed)"}
    for k, v in want_named.items():
        chk(named.get(k) == v, "named %s: %r, expected %r" % (k, named.get(k), v))
    chk(bool(lines) and lines[-1] == "ALL DONE", "no ALL DONE")
    return bad, n[0]


# ------------------------------------------------------------------------------------------------------- part 1
STORE_BIG = build_store(ALL)
SMALL_SET = plain[:10] + SPECIAL
STORE_SMALL = build_store(SMALL_SET)
nb, ub, rb, lb = expected(ALL)
ns, us, rs, ls = expected(SMALL_SET)
assert len(rb) > 50 and len(rs) < 50 and lb == 1 and ls == 1
assert all(m in ub for m in (AT_SIZE, AT_POS, AT_VAL, OLD, PRE, RUIN)), "an at-bar filer is not in the universe"
assert all(m not in ub for m in (UNDER_SIZE, UNDER_POS, UNDER_VAL, MW_NA)), "an under-bar filer is in the universe"
lines = run(SRC, STORE_BIG)
for l in lines[:8]:
    print(l)
print("...")
total = 0
for label, st, fl in (("large", STORE_BIG, ALL), ("small", STORE_SMALL, SMALL_SET)):
    fails, n = check(run(SRC, st), fl)
    total += n
    assert not fails, (label, fails)
    print("PART 1 %s run: %d checks passed" % (label, n))
print("PART 1 OK: the known answer, %d checks" % total)


def check_both(src):
    f = []
    for st, fl in ((STORE_BIG, ALL), (STORE_SMALL, SMALL_SET)):
        f += check(run(src, st), fl)[0]
    return f


# ------------------------------------------------------------------------------------------------------- part 2
FAULTS = [
    ("window one quarter early", 'r20 = [float(piv["mw20"].at[m, x]) for x in WIN]',
     'r20 = [float(piv["mw20"].at[m, x]) for x in eq_rec.QW[-17:-1]]'),
    ("window one quarter early (bars too)", '"2021-12-31" <= q <= "2025-09-30"]', '"2021-09-30" <= q <= "2025-06-30"]'),
    ("a broken record let in", "full = nok.index[nok == NQ]", "full = nok.index[nok >= NQ - 1]"),
    ("the CRSP-holdings bar dropped", "(piv[\"ncrsp\"][WIN] >= eq_rec.MIN_POS) & ", ""),
    ("mw20 missing not a break", " & piv[\"mw20\"][WIN].notna())", ")"),
    ("mw missing not a break", 'piv["mw"][WIN].notna() & ', ""),
    ("the size bar ignored", "val_last[m] >= SIZE_BAR", "val_last[m] >= 0"),
    ("the size bar strict", "val_last[m] >= SIZE_BAR", "val_last[m] > SIZE_BAR"),
    ("the size bar at $495m", "SIZE_BAR = 5e8", "SIZE_BAR = 4.95e8"),
    ("the CRSP-holdings bar strict", '[WIN] >= eq_rec.MIN_POS', '[WIN] > eq_rec.MIN_POS'),
    ("the $100m bar strict", '[WIN] >= eq_rec.MIN_VAL', '[WIN] > eq_rec.MIN_VAL'),
    ("the size bar on 2025-06", 'val_last = piv["vall"][LAST]', 'val_last = piv["vall"]["2025-06-30"]'),
    ("the whole book in place of the 20 largest", 'r20 = [float(piv["mw20"]', 'r20 = [float(piv["mw"]'),
    ("a wrong annualisation", "f20 = eq_rec._ann(eq_rec._chain(r20), NQ)", "f20 = eq_rec._chain(r20) / 4"),
    ("annualised over 20 quarters", "f20 = eq_rec._ann(eq_rec._chain(r20), NQ)", "f20 = eq_rec._ann(eq_rec._chain(r20), 20)"),
    ("49 lines", "rows[:TOP_N]", "rows[:TOP_N - 1]"),
    ("51 lines", "rows[:TOP_N]", "rows[:TOP_N + 1]"),
    ("ties the other way", "rows.sort(key=lambda r: (-r[1], r[0]))", "rows.sort(key=lambda r: (-r[1], -r[0]))"),
    ("ranked lowest first", "rows.sort(key=lambda r: (-r[1], r[0]))", "rows.sort(key=lambda r: (r[1], r[0]))"),
    ("the -100% filter removed", "    rows = [r for r in rows if np.isfinite(r[1])]\n", "    rows = rows\n"),
    ("the left-out line removed", "    if lost:\n", "    if False:\n"),
    ("the unbroken count wrong", "eq_rec.MIN_VAL / 1e6, len(full)))", 'eq_rec.MIN_VAL / 1e6, len(piv["mw"])))'),
    ("lines printed always 50", "min(TOP_N, len(rows))", "TOP_N"),
    ("SPY years = four-year figure",
     "    spy_y = [eq_rec._chain([spy[x] for x in WIN if eq_rec._year_of(x) == y]) for y in YEARS]\n",
     "    spy_y = [spy4] * 4\n"),
    ("SPY window one quarter short", "spy4 = eq_rec._ann(eq_rec._chain([spy[x] for x in WIN]), NQ)",
     "spy4 = eq_rec._ann(eq_rec._chain([spy[x] for x in WIN[1:]]), NQ)"),
    ("name patterns matched case-sensitively", ".astype(str).str.upper().str.contains", ".astype(str).str.contains"),
]
caught, missed, anchor_errors = 0, [], []
for name, a, b in FAULTS:
    k = SRC.count(a)
    if k != 1:
        anchor_errors.append("planted fault %r: anchor found %d times" % (name, k))
        print("ANCHOR ERROR  %s (anchor found %d times)" % (name, k))
        continue
    f = check_both(SRC.replace(a, b))
    if f:
        caught += 1
        print("caught  %-42s %s" % (name, f[0][:90]))
    else:
        missed.append(name)
        print("MISSED  %s" % name)
print("PART 2: planted faults %d, caught %d, missed %d, anchor errors %d"
      % (len(FAULTS), caught, len(missed), len(anchor_errors)))
if anchor_errors:
    raise SystemExit("TEST ERROR (not a caught fault): " + "; ".join(anchor_errors))
assert not missed, missed
print("\nEQ_TOP SMOKE OK")
