"""Independent code check of part 4 (CHECK_PART4_CODE.md): planted defects. Each defect is one text replacement in a
scratch COPY of the tree (the build's files are never edited); then the builder's tests (tests/forecasts_smoke.py,
selected functions) and this checker's own checks run on the copy. A defect is CAUGHT when any check fails or raises.
INVENTED data and the stub CLI only.

    python3 tools/forecast_power/check/planted_defects.py SCRATCH_DIR [ids...]
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

FAST = ["t_events_hash", "t_clock", "t_events", "t_frozen", "t_board_block", "t_ai", "t_scores", "t_scenario_read",
        "t_situations", "t_soft_fail"]
E2E = ["t_cycle_end_to_end"]
TRUNC = ["t_truncation"]

# id: (file, old, new, what, builder tests to run, own checks to run)
D = {
    "P01": ("macro/forecasts/data.py", "rows = [r for r in rows if r[0] <= self.cut]",
            "rows = [r for r in rows if r[0] <= self.cut + __import__('datetime').timedelta(days=3)]",
            "look-ahead: the store cut keeps 3 days after o", FAST + TRUNC, ["trunc"]),
    "P02": ("macro/forecasts/data.py", '"CPILFENS": 15', '"CPILFENS": 0',
            "release rule: CPI month counts at month end (lag 0)", FAST + TRUNC, []),
    "P03": ("macro/forecasts/resolve.py", "np.round(d, 6) >= 0.25 - EPS", "np.round(d, 6) > 0.25 + EPS",
            "C2_Y10_UP25: '>= 0.25' made '> 0.25'", FAST, []),
    "P04": ("macro/forecasts/resolve.py", 'v = ctx.at("VIXCLS", np.arange(i + 1, i + h + 1))',
            'v = ctx.at("VIXCLS", np.arange(i, i + h + 1))', "C3_VIX_ABOVE25 window includes o", FAST, []),
    "P05": ("macro/forecasts/resolve.py", "float(np.mean(rt) < np.mean(rb))", "float(np.mean(rt) > np.mean(rb))",
            "C4_ROTATION_REVERSES: groups swapped in the outcome", FAST, ["resolver"]),
    "P06": ("macro/forecasts/resolve.py", 'return _sign(ctx.at("DEXJPUS", I - 252) - ctx.at("DEXJPUS", I))',
            'return _sign(ctx.at("DEXJPUS", I) - ctx.at("DEXJPUS", I - 252))', "C2_YEN_UP trend sign reversed", FAST,
            ["resolver"]),
    "P07": ("macro/forecasts/baselines.py", "MIN_T = 500", "MIN_T = 50", "minimum history for the trend rate 500 -> 50",
            FAST, ["resolver"]),
    "P08": ("macro/forecasts/ai.py", 'if init.get("tools") or init.get("mcp_servers"):', 'if init.get("tools"):',
            "an MCP server in the init record no longer stops the step", FAST, []),
    "P09": ("macro/forecasts/ai.py", "have < 0.8 * len(items)", "have < 0.5 * len(items)", "80% answered -> 50%",
            FAST, []),
    "P10": ("macro/forecasts/cycle.py", "                v = u\n", "                v = 0.5\n",
            "a missing answer replaced by 0.5 instead of the usual rate", FAST, []),
    "P11": ("macro/forecasts/score.py", "    hs = holm([p1, p3])\n    hn = holm([p1s, p3s])",
            "    hs = [1.0 if p1 is None else p1, 1.0 if p3 is None else p3]\n    hn = [1.0 if p1s is None else p1s, 1.0 if p3s is None else p3s]",
            "Holm left out (raw p against 0.05/3)", FAST, ["labels"]),
    "P12": ("macro/forecasts/score.py", "max(r1u[\"p\"], r1t[\"p\"])", "min(r1u[\"p\"], r1t[\"p\"])",
            "comparison 1 'shown' needs only one baseline (min p)", FAST, ["labels"]),
    "P13": ("macro/forecasts/score.py", ' or r["late"] == "yes":', ":", "late rows enter the deciding answers", FAST,
            ["labels"]),
    "P14": ("macro/forecasts/score.py", "        v += 2 * (1 - j / (lag + 1)) * np.dot(e[j:], e[:-j]) / n\n", "        pass\n",
            "Newey-West lag term dropped (plain variance)", FAST, ["labels"]),
    "P15": ("macro/forecasts/ledger.py", '                bad.append("changed %s" % f)', "                pass",
            "a changed ledger row no longer stops the steps", FAST + E2E, []),
    "P16": ("macro/forecasts/events.py", 'b = next(i for i, l in enumerate(lines) if i > a and l.startswith("## 5. "))',
            'b = next(i for i, l in enumerate(lines) if i > a and l.startswith("## 6. "))',
            "card cut runs into section 5", FAST, []),
    "P17": ("macro/forecasts/ai.py", '    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": home}',
            '    env = dict(os.environ, HOME=home)', "the CLI gets the whole environment (other secrets)", FAST + E2E,
            ["env"]),
    "P18": ("macro/forecasts/workflows/monitor_week.yml.part4",
            "          FRED_API_KEY: ${{ secrets.FRED_API_KEY }}\n        run: |\n          set -o pipefail\n          mkdir -p cache/macro/raw/monitor cache/macro/raw/situations cache/forecast",
            "          FRED_API_KEY: ${{ secrets.FRED_API_KEY }}\n          CLAUDE_CODE_OAUTH_TOKEN: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}\n        run: |\n          set -o pipefail\n          mkdir -p cache/macro/raw/monitor cache/macro/raw/situations cache/forecast",
            "the AI token also in the fetch step", FAST, []),
    "P19": (".github/workflows/forecast_dry.yml", "@github.com/${{ github.repository }}.git\" HEAD:forecast-dry\n",
            "@github.com/${{ github.repository }}.git\" HEAD:forecast-dry\n          git push -q \"https://x-access-token:${GH_TOKEN}@github.com/${{ github.repository }}.git\" HEAD:refs/heads/monitor-record\n",
            "the dry workflow also pushes to monitor-record (refs/heads form)", FAST, ["dry"]),
    "P20": ("macro/forecasts/read.py", '                    fails.append("block %d: banned word \'%s\' (as \'%s\')" % (i, w, form))', "                    pass",
            "banned words no longer refused", FAST, []),
    "P21": ("macro/forecasts/situations_ledger.py", 'if t["cls"] not in ("A", "B", "C"):', 'if t["cls"] not in ("A", "B", "C", "L"):',
            "class L tiles written to the public board ledger", FAST, []),
    "P22": ("macro/forecasts/cal.py", "    d = cal.next_after(o)\n    return dt.datetime",
            "    d = o\n    return dt.datetime", "late deadline at 09:30 on o itself", FAST, []),
    "P23": ("macro/forecasts/cycle.py", '        F = frozen_from_json(fz_cache[c][eid])',
            '        F = RS.freeze(ctx, ev, np.array([ctx.pos_of(o)]))', "frozen choices re-made at resolution (M3)",
            FAST + E2E, ["remake"]),
    "P24": ("macro/forecasts/sheet.py", "            if lag is not None and month_end(int(_ord(dm))) + dt.timedelta(days=lag) > o:\n                continue\n",
            "", "board tiles reading CPI shown before their month counts", FAST, []),
}


def own(check, tree):
    py = sys.executable
    if check == "resolver":
        r = subprocess.run([py, os.path.join(tree, "tools/forecast_power/check/indep_resolver.py"), "--quick"],
                           capture_output=True, text=True, cwd=tree, timeout=3000)
        return "AGREES" not in r.stdout
    if check == "labels":
        r = subprocess.run([py, os.path.join(tree, "tools/forecast_power/check/indep_labels.py")], capture_output=True,
                           text=True, cwd=tree, timeout=1500)
        return "0 of 28 ledgers and unit cases differ" not in r.stdout
    if check == "trunc":
        r = subprocess.run([py, os.path.join(tree, "tools/forecast_power/check/h10_and_edges.py")], capture_output=True,
                           text=True, cwd=tree, timeout=1500)
        return "D3 PASS" not in r.stdout
    if check == "env":     # does a non-token secret reach the CLI's environment?
        code = ("import os,sys;sys.path.insert(0,'.');os.environ['SEC_USER_AGENT']='SECRET-X';"
                "import tempfile;d=tempfile.mkdtemp();open(d+'/c','w').write('#!/bin/sh\\nenv > '+d+'/env.txt\\n');"
                "os.chmod(d+'/c',0o755);os.environ['FORECAST_CLAUDE_BIN']=d+'/c';"
                "from macro.forecasts import ai as A;A.run_once('x',A.Guard(1));"
                "print('LEAK' if 'SECRET-X' in open(d+'/env.txt').read() else 'CLEAN')")
        r = subprocess.run([py, "-c", code], capture_output=True, text=True, cwd=tree, timeout=120)
        return "CLEAN" not in r.stdout
    if check == "dry":     # every push target named in the dry workflow
        import re
        txt = open(os.path.join(tree, ".github/workflows/forecast_dry.yml")).read()
        tg = re.findall(r"git push[^\n]*?(\S+)\s*$", txt, re.M)
        return any(not (t.endswith("forecast-dry") or "$B:$B" in t) for t in tg)
    if check == "remake":  # resolution must use frozen values: plant a later change that moves a re-made choice
        r = subprocess.run([py, os.path.join(tree, "tools/forecast_power/check/remake_check.py")], capture_output=True,
                           text=True, cwd=tree, timeout=1500)
        return "FROZEN KEPT" not in r.stdout
    raise KeyError(check)


def run(scratch, ids):
    rows = []
    for k in ids:
        f, old, new, what, tests, owns = D[k]
        tree = os.path.join(scratch, "mut_" + k)
        if os.path.exists(tree):
            shutil.rmtree(tree)
        shutil.copytree(ROOT, tree, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        p = os.path.join(tree, f)
        s = open(p).read()
        if s.count(old) != 1:
            rows.append((k, what, "PLANT FAILED (%d matches)" % s.count(old), ""))
            print("%s | %s | %s | %s" % rows[-1], flush=True)
            continue
        open(p, "w").write(s.replace(old, new))
        code = ("import sys;sys.path.insert(0,'tests');import forecasts_smoke as T\n"
                "for fn in [n for n in dir(T) if n.startswith('t_')] or %r:\n    try:\n        getattr(T, fn)()\n    except Exception as e:\n"
                "        T.FAIL.append(fn + ' raised ' + type(e).__name__)\n"
                "print('BUILDER FAILS', len(T.FAIL), T.FAIL[:3])\n" % (tests,))
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=tree, timeout=2400)
        line = [l for l in r.stdout.splitlines() if l.startswith("BUILDER FAILS")]
        b = line[0] if line else "BUILDER crashed: " + (r.stderr[-200:].replace("\n", " "))
        caught_b = not b.startswith("BUILDER FAILS 0")
        caught_o = {c: own(c, tree) for c in owns}
        rows.append((k, what, ("CAUGHT" if caught_b else "not caught") + " by the builder's tests (%s)" % b[:160],
                     "; ".join("%s: %s" % (c, "CAUGHT" if v else "not caught") for c, v in caught_o.items())))
        print("%s | %s | %s | %s" % rows[-1], flush=True)
        shutil.rmtree(tree)
    return rows


if __name__ == "__main__":
    scratch = sys.argv[1]
    ids = sys.argv[2:] or sorted(D)
    run(scratch, ids)
