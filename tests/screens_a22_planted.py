"""Planted faults for the A22 build (ver-live-1.2.0: forms roe, lev, sp; screens v_blo, v_grb): each fault is put into a
fresh copy of the repository and tests/screens_smoke.py must fail on it. A fault in screens/ver.py gets its PIN_CODE pin
re-hashed first, so that only the behavioural checks can catch it; a fault in a table is written through
make_spec.py / make_text.py --write, so that the data files match their tables.

  python3 tests/screens_a22_planted.py      (about a minute; exit 1 if any fault is missed)
"""
import hashlib, os, re, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(tempfile.mkdtemp(), "repo")
V, MS, MT = "screens/ver.py", "tools/equity/verified/make_spec.py", "tools/equity/verified/make_text.py"
F = [
 (V, 'm["equity"] is not None and m["equity"] > 0', 'm["equity"] is not None and m["equity"] != 0', "roe: negative equity allowed"),
 (V, 'm["roe"] = ni_t / m["equity"]', 'm["roe"] = ni_t / m["assets"]', "roe: assets as denominator"),
 (V, 'm["assets"] is not None and m["assets"] > 0', 'm["assets"] is not None and abs(m["assets"]) > 0', "lev: negative assets allowed"),
 (V, 'm["lev"] = m["nd"] / m["assets"]', 'm["lev"] = (m["nd"] + (cash or 0)) / m["assets"]', "lev: gross debt instead of net"),
 (V, 'not mc or mc + m["nd"] <= 0:\n            return None\n        return m["rev_t"]', 'not mc or mc - m["nd"] <= 0:\n            return None\n        return m["rev_t"]', "sp: wrong sign in the positivity check"),
 (V, 'return m["rev_t"] / (mc + m["nd"])', 'return m["op_t"] / (mc + m["nd"])', "sp: operating income instead of sales"),
 (V, 'return m["rev_t"] / (mc + m["nd"])', 'return m["rev_t"] / mc', "sp: market value only"),
 (V, 'm["assets"] = g("assets")', 'm["assets"] = g("assets_current")', "assets: current assets read"),
 (V, 'return m["op_t"] / (mc + m["nd"])\n    if code == "sp"', 'return m["op_t"] / (mc + max(m["nd"], 0))\n    if code == "sp"', "existing ey changed"),
 (V, 'ENGINE = "ver-live-1.2.0"', 'ENGINE = "ver-live-1.1.0"', "engine version not raised"),
 (V, 'if ni_t is not None and m["equity"] is not None', 'if m["equity"] is not None', "roe: missing net income read as zero", ('m["roe"] = ni_t /', 'm["roe"] = (ni_t or 0) /')),
 (V, 'm["assets"] = g("assets")', 'm["assets"] = g("assets") or g("equity")', "assets: equity as fall-back"),
 (V, 'm["opm"] = op_t / rev_t', 'm["opm"] = op_t / (rev_t + 1)', "existing opm changed"),
 (MS, '("roe", "+", "A"), ("roc", "+", "A")', '("roe", "+", "B"), ("roc", "+", "A")', "v_grb: class of roe A->B (not in the hash)"),
 (MS, '[("ep", "+", "B"), ("bp", "+", "B"), ("sp", "+", "B")', '[("ep", "+", "B"), ("sp", "+", "B"), ("bp", "+", "B")', "v_blo: order of two criteria"),
 (MS, '("v_grb", 1, V3,', '("v_grb", 1, V2,', "v_grb: wrong freeze date (not in the hash)"),
 (MS, '("v_grb", 1, V3, "Joel Greenblatt", "Gotham", LIVE,', '("v_grb", 1, V3, "Joel Greenblatt", "Gotham", False,', "v_grb: not live"),
 (MS, '("lev", "-", "B"), ("c04q", "-", "B")],\n     None, None),', '("lev", "-", "B"), ("c04q", "-", "B")],\n     "HOH", None),', "v_blo: a sector rule added"),
 (MT, 'on book value and on sales, earn well', 'on book value and on sales, earn very well', "v_blo one_line word changed"),
 (MT, '"Net debt against total assets is below the middle of its "', '"Net debt against total assets is above the middle of its "', "lev rule text side wrong"),
 (MT, '"roc": "He pays more for a business', '"roc": "He pays much more for a business', "v_grb why line changed"),
]
caught = missed = 0
for i, f in enumerate(F):
    fn, a, b, what = f[:4]
    shutil.rmtree(W, ignore_errors=True)
    shutil.copytree(SRC, W, ignore=shutil.ignore_patterns(".git", "cache", "__pycache__"))
    p = os.path.join(W, fn)
    t = open(p).read()
    assert t.count(a) == 1, (i, what)
    t = t.replace(a, b)
    if len(f) > 4:
        assert t.count(f[4][0]) == 1
        t = t.replace(*f[4])
    open(p, "w").write(t)
    if fn == V:
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        sm = os.path.join(W, "tests/screens_smoke.py")
        s = open(sm).read()
        s2 = re.sub(r'"screens/ver.py": "[0-9a-f]{64}"', '"screens/ver.py": "%s"' % h, s)
        assert s2 != s
        open(sm, "w").write(s2)
    else:
        for tool in (MS, MT):
            subprocess.run([sys.executable, os.path.join(W, tool), "--write"], capture_output=True, cwd=W)
    r = subprocess.run([sys.executable, "tests/screens_smoke.py"], capture_output=True, text=True, cwd=W)
    ok = r.returncode != 0
    caught += ok
    missed += not ok
    last = (r.stderr.strip().splitlines() or ["?"])[-1][:110]
    print("%2d %-8s %-45s %s" % (i + 1, "CAUGHT" if ok else "MISSED", what, last if ok else ""))
print("planted %d: caught %d, missed %d" % (len(F), caught, missed))
shutil.rmtree(os.path.dirname(W), ignore_errors=True)
sys.exit(1 if missed else 0)
