"""Recheck of part 4 (CHECK_PART4_CODE.md): the two workflow files after forecasts-1.1.0 (check M3, S1, S10).
For every step: which secrets / tokens it holds (step env, job env, and anything written to $GITHUB_ENV before it), what
it pushes, and whether a token reaches $GITHUB_ENV or a step holding CLAUDE_CODE_OAUTH_TOKEN. Then the draft's job
'monitor' against the live file. Reads the YAML only; runs nothing.

    python3 tools/forecast_power/check/workflow_check.py
"""
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TOK = re.compile(r"secrets\.|github\.token")


def steps_report(path, job):
    y = yaml.safe_load(open(os.path.join(ROOT, path)))
    j = y["jobs"][job]
    jenv = {k: v for k, v in (j.get("env") or {}).items() if TOK.search(str(v))}
    exported, bad, pushes = {}, [], []
    print("== %s job %s (job-level token env: %s; checkout persist-credentials: %s)" % (
        path, job, sorted(jenv), [s.get("with", {}).get("persist-credentials") for s in j["steps"]
                                  if "checkout" in str(s.get("uses", ""))]))
    for s in j["steps"]:
        nm = s.get("name") or s.get("uses")
        env = {k: v for k, v in (s.get("env") or {}).items() if TOK.search(str(v))}
        held = set(env) | set(jenv) | set(exported)
        run = s.get("run", "") or ""
        for line in run.split("\n"):
            m = re.search(r'echo "([A-Z_]+)=(.*)" >> "?\$GITHUB_ENV', line)
            if m and (re.search(r"TOKEN|x-access-token|secrets", m.group(2))):
                exported[m.group(1)] = m.group(2)
                bad.append("%s writes a token into $GITHUB_ENV (%s)" % (nm, m.group(1)))
        tg = re.findall(r"git push[^\n]*?(\S+)\s*$", run, re.M)
        for t in tg:
            pushes.append((nm, t))
        if "gh workflow run" in run:
            pushes.append((nm, "gh workflow run " + run.split("gh workflow run", 1)[1].split()[0]))
        if "CLAUDE_CODE_OAUTH_TOKEN" in held and ("GH_TOKEN" in held or any("TOKEN" in k for k in held - {"CLAUDE_CODE_OAUTH_TOKEN"})):
            bad.append("%s holds the OAuth token AND %s" % (nm, sorted(held - {"CLAUDE_CODE_OAUTH_TOKEN"})))
        print("  %-75s holds %s" % (nm[:75], sorted(held) or "-"))
    print("  push targets:")
    for nm, t in pushes:
        print("    %-60s -> %s" % (nm[:60], t))
    return bad, pushes


def main():
    bad1, p1 = steps_report("macro/forecasts/workflows/monitor_week.yml.part4", "forecasts")
    bad2, p2 = steps_report(".github/workflows/forecast_dry.yml", "forecasts_dry")
    dry_targets = [t for _n, t in p2]
    dry_ok = all(t.endswith("HEAD:forecast-dry") or t == '"$B:$B"' for t in dry_targets)
    txt = open(os.path.join(ROOT, ".github/workflows/forecast_dry.yml")).read()
    code = "\n".join(l for l in txt.split("\n") if not l.lstrip().startswith("#"))
    dry_ok &= "B=forecast-dry-status" in code and not re.search(r"\bgh (workflow|api|pr|release)\b", code) \
        and code.count("git push") == 2
    live = yaml.safe_load(open(os.path.join(ROOT, ".github/workflows/monitor_week.yml")))
    draft = yaml.safe_load(open(os.path.join(ROOT, "macro/forecasts/workflows/monitor_week.yml.part4")))
    lm, dm = live["jobs"]["monitor"], draft["jobs"]["monitor"]
    extra_keys = sorted(set(dm) - set(lm))
    ls = [s.get("name") for s in lm["steps"]]
    ds = [s.get("name") for s in dm["steps"]]
    added = [n for n in ds if n not in ls]
    changed = []
    for s in dm["steps"]:
        if s.get("name") in ls and s.get("name") is not None:
            l = lm["steps"][ls.index(s.get("name"))]
            if s != l:
                d = {k for k in set(s) | set(l) if s.get(k) != l.get(k)}
                changed.append((s.get("name"), sorted(d)))
    other = {k: (live[k] == draft[k]) for k in set(live) | set(draft) if k not in ("jobs", True, "on")}
    print("== draft vs live: monitor job keys added %s; steps added %s; steps changed %s; top-level equal %s; "
          "triggers: live %s draft %s; jobs %s" % (extra_keys, added, changed, other, sorted((live.get(True) or live.get("on"))),
                                                    sorted((draft.get(True) or draft.get("on"))), sorted(draft["jobs"])))
    for s in dm["steps"]:
        if s.get("name") in [c[0] for c in changed]:
            l = lm["steps"][ls.index(s.get("name"))]
            if s.get("run") != l.get("run"):
                a, b = l.get("run", "").split("\n"), s.get("run", "").split("\n")
                print("   run lines added in '%s': %s" % (s.get("name"), [x for x in b if x not in a]))
    print("FINDINGS: %s" % (bad1 + bad2 or "none"))
    print("DRY PUSH TARGETS ONLY forecast-dry / forecast-dry-status: %s" % dry_ok)


if __name__ == "__main__":
    sys.exit(main())
