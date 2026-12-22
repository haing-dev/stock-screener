"""Scenario box (4.9): one Opus run per cycle after the six analysts; script checks; comparators; resolution."""
import re

from .sheet import r6

CLIP = (0.02, 0.98)


def words(t):
    return len(re.findall(r"\S+", t or ""))


def check(reply, sheet, items52):
    """-> (scenarios list, None) or (None, reason). items52 = set of event ids asked at 52 weeks this cycle."""
    if not isinstance(reply, dict) or not isinstance(reply.get("scenarios"), list):
        return None, "no scenarios list"
    sc = reply["scenarios"]
    if not 2 <= len(sc) <= 3:
        return None, "not 2 or 3 scenarios"
    priced = {t["id"] for t in (sheet.get("board") or {}).get("tiles", []) if t["group"] == "priced"}
    seen = set()
    out = []
    for s in sc:
        if not isinstance(s, dict):
            return None, "scenario not an object"
        name, story, wrong = s.get("name", ""), s.get("story", ""), s.get("wrong_if", "")
        if not name or words(name) > 8 or words(story) > 60 or words(wrong) > 40 or not story:
            return None, "word limits"
        comps = s.get("components")
        if not isinstance(comps, list) or not 2 <= len(comps) <= 5:
            return None, "2 to 5 components"
        cs = []
        for c in comps:
            if not isinstance(c, dict) or c.get("id") not in items52 or c.get("outcome") not in ("yes", "no"):
                return None, "component not a 52-week event of this cycle"
            cs.append((c["id"], c["outcome"]))
        if len({c[0] for c in cs}) != len(cs):
            return None, "an event twice in one scenario"
        key = tuple(sorted(cs))
        if key in seen:
            return None, "two scenarios with the same components"
        seen.add(key)
        p = s.get("p")
        if not isinstance(p, (int, float)) or isinstance(p, bool) or not 0 <= p <= 1:
            return None, "p not a number in [0, 1]"
        pr = s.get("priced")
        if not isinstance(pr, list) or not 1 <= len(pr) <= 3 or any(not isinstance(x, dict) or x.get("id") not in priced
                                                                     for x in pr):
            return None, "priced ids not class A/B tiles of the priced group on the sheet"
        assets = s.get("assets")
        if not isinstance(assets, list) or not 1 <= len(assets) <= 3:
            return None, "1 to 3 assets"
        out.append({"name": name, "story": story, "components": sorted(cs), "p": min(CLIP[1], max(CLIP[0], float(p))),
                    "priced": pr, "wrong_if": wrong, "assets": assets})
    return out, None


def comparators(s, usual, control, joint):
    """usual product (u for yes, 1-u for no), control product, as-of joint share. usual/control: {eid: p at 52w}."""
    up, cp = 1.0, 1.0
    for eid, oc in s["components"]:
        u, c = usual.get(eid), control.get(eid)
        up = None if (up is None or u is None) else up * (u if oc == "yes" else 1 - u)
        cp = None if (cp is None or c is None) else cp * (c if oc == "yes" else 1 - c)
    return r6(up), r6(cp), r6(joint)


def resolve(components, outcomes):
    """outcomes: {eid: (status, y)} at 52 weeks of this cycle. -> (status, outcome or None, reason)."""
    ys = []
    for eid, oc in components:
        st = outcomes.get(eid)
        if st is None:
            return "open", None, ""
        if st[0] != "resolved":
            return "not scorable", None, "component %s %s" % (eid, st[0])
        ys.append(int(st[1]) == (1 if oc == "yes" else 0))
    return "resolved", int(all(ys)), ""


def parse_components(text):
    return [tuple(x.split(":")) for x in text.split(";") if x]
