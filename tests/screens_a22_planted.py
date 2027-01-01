"""Planted faults for the A22 screens (screens/verx.py: forms roe, lev, sp; screens v_blo, v_grb; v_dav of reading
round 4, A23) and for the edges of the old engine: each fault is put into a fresh copy of the repository and
tests/screens_smoke.py must fail on it.
A fault in a pinned code file gets its pins re-hashed first (PIN_CODE; for screens/ver.py also the "uses" entries of
desks/registry.json, in the copy only), so that only the behavioural checks can catch it. A fault in a table is written
through make_spec.py / make_text.py --write, so that the data files match their tables. A fault whose pattern is not
found exactly once counts as a failure of this run.

  python3 tests/screens_a22_planted.py      (a few minutes; exit 1 if any fault is missed or misplaced)
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V, X, R = "screens/ver.py", "screens/verx.py", "screens/run.py"
MS, MT = "tools/equity/verified/make_spec.py", "tools/equity/verified/make_text.py"
F = [
    # the new forms (screens/verx.py)
    (X, 'm["equity"] is not None and m["equity"] > 0', 'm["equity"] is not None and m["equity"] != 0', "roe: negative equity allowed"),
    (X, 'm["roe"] = m["ni_t"] / m["equity"]', 'm["roe"] = m["ni_t"] / m["assets"]', "roe: assets as denominator"),
    (X, 'm["assets"] is not None and m["assets"] > 0', 'm["assets"] is not None and abs(m["assets"]) > 0', "lev: negative assets allowed"),
    (X, 'm["lev"] = m["nd"] / m["assets"]', 'm["lev"] = m["nd"] / m["equity"]', "lev: equity as denominator"),
    (X, 'not mc or mc + m["nd"] <= 0', 'not mc or mc - m["nd"] <= 0', "sp: wrong sign in the positivity check"),
    (X, 'return m["rev_t"] / (mc + m["nd"])', 'return m["op_t"] / (mc + m["nd"])', "sp: operating income instead of sales"),
    (X, 'return m["rev_t"] / (mc + m["nd"])', 'return m["rev_t"] / mc', "sp: market value only"),
    (X, 'm["assets"] = ver._bs(cd, "assets", at)', 'm["assets"] = ver._bs(cd, "assets_current", at)', "assets: current assets read"),
    (X, 'if m["ni_t"] is not None and m["equity"]', 'if m["equity"]', "roe: missing net income read as zero",
     ('m["roe"] = m["ni_t"] /', 'm["roe"] = (m["ni_t"] or 0) /')),
    (X, 'm["assets"] = ver._bs(cd, "assets", at)', 'm["assets"] = ver._bs(cd, "assets", at) or m["equity"]', "assets: equity as fall-back"),
    (X, 'if m.get("rev_t") is None or', 'if not m.get("rev_t") or', "sp: zero sales read as missing"),
    (X, 'if m.get("rev_t") is None or', 'if m.get("rev_t") is None or m["rev_t"] < 0 or', "sp: negative sales read as missing"),
    (X, '"lev": ("Net debt", "pc",', '"lev": ("Net debt", "x",', "lev shown as a multiple"),
    (X, '"sp": ("Sales to value", "x",', '"sp": ("Sales to value", "pc",', "sp shown in per cent"),
    (X, '"sales against the whole value of the company"', '"sales against the market value"', "sp sentence changed"),
    (X, 'ENGINE = "verx-live-1.0.0"', 'ENGINE = "ver-live-1.1.0"', "engine name of verx not its own"),
    (X, '    cells = _same_code(ver.Screen.cells)\n', '', "cells not run with verx's measures"),
    (X, 'SPEC_FILE=SPEC_FILE, SKIPPED=SKIPPED)', 'SPEC_FILE=SPEC_FILE, SKIPPED=SKIPPED, MIN_SECTOR=ver.MIN_SECTOR)', "ver's constants copied, not looked up"),
    (X, 'if m["fy"] is None or m["stale"]:', 'if m["fy"] is None:', "stale accounts measured"),
    # round 2 of the corrections
    (X, 'if m["ni_t"] is not None and m["equity"] is not None and m["equity"] > 0:',
     'if m["ni_t"] is not None and m["equity"] is not None and m["equity"] > 0 and m["ni_t"] > -m["equity"]:', "roe: a loss larger than equity read as missing"),
    (X, 'm["assets"] = ver._bs(cd, "assets", at)',
     'm["assets"] = ver._bs(cd, "assets", at) or (cd.latest_instant("assets").val if cd.latest_instant("assets") else None)',
     "assets: an older balance sheet used"),
    (X, 'SKIPPED = []                          #', 'SKIPPED = ver.SKIPPED                 #', "one shared list of skipped specs"),
    (X, '"roe": ("Return on equity", "pc", "net profit against shareholders\' equity"),',
     '"roe": ("Return on equity", "pc", "net profit against equity"),', "roe sentence changed"),
    (V, '"ep": ("Profit yield", "pc", "net profit against market value"),', '"ep": ("Profit yield", "pc", "net profit against price"),',
     "an old measure's sentence changed (ver)"),
    # the old engine (screens/ver.py, screens/run.py): tests only, no code change
    (V, '< MIN_SECTOR:', '<= MIN_SECTOR:', "sector floor off by one"),
    (V, 'key=lambda r: (-r["q"], str(r["cik"])))', 'key=lambda r: (-r["q"], len(str(r["cik"])), str(r["cik"])))', "order of ties (numeric, not as text)"),
    (V, 'LIVE_FROM = "2026-12-24"', 'LIVE_FROM = "2026-09-24"', "LIVE_FROM moved"),
    (V, 'if m.get("op_t") is None or m.get("nd") is None or not mc or mc + m["nd"] <= 0:',
     'if m.get("op_t") is None or m.get("nd") is None or not mc or mc + m["nd"] < 0 or mc + m["nd"] == 1e-300:', "ey: a sum of zero not missing"),
    (V, '"%s (%d)" % (fmt(c, v), round(100 * p))', '"%s (%d)" % (fmt(c, v), int(100 * p))', "cell: place truncated"),
    (V, 'fmt(c, v), round(100 * p), sec, "high"', 'fmt(c, v), round(100 * (1 - p)), sec, "high"', "sentence: place inverted"),
    (R, 'or live_from[:8] + "24"', 'or live_from[:8] + "23"', "record cut-off day"),
    (R, '1 for c in el if all(c.get(k) is not None', '1 for c in el if any(c.get(k) is not None', "status: any figure counted as every"),
    (R, 'for x in ver.SKIPPED + verx.SKIPPED]', 'for x in ver.SKIPPED]', "status: verx's skipped specs not shown"),
    (R, 'SCREENS = [kan] + ver.load() + verx.load()', 'SCREENS = [kan] + ver.load()', "new screens not run"),
    # the tables
    (MS, '("roe", "+", "A"), ("roc", "+", "A")', '("roe", "+", "B"), ("roc", "+", "A")', "v_grb: class of roe A->B (not in the hash)"),
    (MS, '[("ep", "+", "B"), ("bp", "+", "B"), ("sp", "+", "B")', '[("ep", "+", "B"), ("sp", "+", "B"), ("bp", "+", "B")', "v_blo: order of two criteria"),
    (MS, '("v_grb", 1, V3,', '("v_grb", 1, V2,', "v_grb: wrong freeze date (not in the hash)"),
    (MS, '("v_grb", 1, V3, "Joel Greenblatt", "Gotham", LIVE,', '("v_grb", 1, V3, "Joel Greenblatt", "Gotham", False,', "v_grb: not live"),
    (MS, '("lev", "-", "B"), ("c04q", "-", "B")],\n     None, None),', '("lev", "-", "B"), ("c04q", "-", "B")],\n     "HOH", None),', "v_blo: a sector rule added"),
    (MT, 'on book value and on sales, earn well', 'on book value and on sales, earn very well', "v_blo one_line word changed"),
    (MT, '"Net debt against total assets is below the middle of its "', '"Net debt against total assets is above the middle of its "', "lev rule text side wrong"),
    (MT, '"roc": "He pays more for a business', '"roc": "He pays much more for a business', "v_grb why line changed"),
    (MT, '    spec["screens"] += json.load(open(SPEC_X, encoding="utf-8"))["screens"]', '    pass', "page texts of verx's screens dropped"),
    # reading round 4 (A23 item 2): the screen v_dav
    (MS, '("c04q", "-", "B"), ("p03", "-", "B")],\n     None, None),', '("c04q", "-", "B"), ("p03", "+", "B")],\n     None, None),',
     "v_dav: wrong side of p03"),
    (MS, '("roe", "+", "B"), ("gr3", "+", "B"), ("c04q", "-", "B")', '("roe", "-", "B"), ("gr3", "+", "B"), ("c04q", "-", "B")',
     "v_dav: wrong side of roe"),
    (MS, '("roe", "+", "B"), ("gr3", "+", "B"), ("c04q", "-", "B")', '("roe", "+", "B"), ("c04q", "-", "B")', "v_dav: gr3 dropped"),
    (MS, '    ("v_dav", 1, V5, "Chris Davis", "Davis Advisors", LIVE,\n     [("ep", "+", "B"), ("roe", "+", "B"), ("gr3", "+", "B"), ("c04q", "-", "B"), ("p03", "-", "B")],\n     None, None),\n', '', "v_dav: served by ver, not verx",
     ('    ("v_pil", 3, V4,', '    ("v_dav", 1, V5, "Chris Davis", "Davis Advisors", LIVE,\n     [("ep", "+", "B"), ("roe", "+", "B"), ("gr3", "+", "B"), ("c04q", "-", "B"), ("p03", "-", "B")],\n     None, None),\n' + '    ("v_pil", 3, V4,')),
    (MS, '("v_dav", 1, V5,', '("v_dav", 1, V4,', "v_dav: wrong freeze date (not in the hash)"),
    (MS, '"Chris Davis", "Davis Advisors", LIVE,', '"Chris Davis", "Davis Advisors", False,', "v_dav: not live"),
    (MS, '("ep", "+", "B"), ("roe", "+", "B"), ("gr3"', '("ep", "+", "B"), ("roe", "+", "A"), ("gr3"', "v_dav: class of roe B->A (not in the hash)"),
    (MT, '"gr3": "He says profitable growth is worth more."', '"gr3": "He says growth is worth more."', "v_dav why line changed"),
    (R, 'SCREENS = [kan] + ver.load() + verx.load()', 'SCREENS = [kan] + ver.load() + verx.load()[:2]', "v_dav not run"),
    # the two defects the independent check of 2027-01-01 found that no test caught (the checks are in the smoke test now)
    ("screens/artifact/engine.js", 'v_dav: "Growth On Sale"', 'v_dva: "Growth On Sale"', "v_dav: short name under a misspelt key"),
    ("screens/data/filers.json", '"screens": [\n        "v_dav"\n      ]', '"screens": []', "v_dav: on another investor's entry in filers.json",
     ('"investor": "Glenn Greenberg",\n      "screens": []', '"investor": "Glenn Greenberg",\n      "screens": ["v_dav"]')),
]
caught = missed = bad = 0
for i, f in enumerate(F):
    fn, a, b, what = f[:4]
    W = os.path.join(tempfile.mkdtemp(), "repo")
    shutil.copytree(SRC, W, ignore=shutil.ignore_patterns(".git", "cache", "__pycache__"))
    p = os.path.join(W, fn)
    t = open(p).read()
    if t.count(a) != 1 or (len(f) > 4 and t.replace(a, b).count(f[4][0]) != 1):
        bad += 1
        print("%2d PATTERN  %-45s pattern not found exactly once" % (i + 1, what))
        shutil.rmtree(os.path.dirname(W), ignore_errors=True)
        continue
    t = t.replace(a, b)
    if len(f) > 4:
        t = t.replace(*f[4])
    old = hashlib.sha256(open(p, "rb").read()).hexdigest()
    open(p, "w").write(t)
    new = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if fn in (V, X):                       # re-hash the pins, so that only behaviour can catch the fault
        sm = os.path.join(W, "tests/screens_smoke.py")
        s = open(sm).read()
        s2 = re.sub(r'"%s": "[0-9a-f]{64}"' % re.escape(fn), '"%s": "%s"' % (fn, new), s)
        assert s2 != s
        open(sm, "w").write(s2)
        if fn == V:
            rg = os.path.join(W, "desks/registry.json")
            txt = open(rg).read()
            open(rg, "w").write(txt.replace(old, new))
    elif fn in (MS, MT):
        for tool in (MS, MT):
            subprocess.run([sys.executable, os.path.join(W, tool), "--write"], capture_output=True, cwd=W)
    r = subprocess.run([sys.executable, "tests/screens_smoke.py"], capture_output=True, text=True, cwd=W)
    ok = r.returncode != 0
    caught += ok
    missed += not ok
    last = (r.stderr.strip().splitlines() or ["?"])[-1][:100]
    print("%2d %-8s %-45s %s" % (i + 1, "CAUGHT" if ok else "MISSED", what, last if ok else ""), flush=True)
    shutil.rmtree(os.path.dirname(W), ignore_errors=True)
print("planted %d: caught %d, missed %d, pattern not found %d" % (len(F), caught, missed, bad))
sys.exit(1 if (missed or bad) else 0)
