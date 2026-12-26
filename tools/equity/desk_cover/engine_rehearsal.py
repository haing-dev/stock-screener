#!/usr/bin/env python3
"""Rehearsal of the desk engine on real data, for a day on which no scan can exist. COUNTS ONLY.

NOT A SCAN, and nothing in its output may be read as one. Registration 24.6 lets a signal count only when its
definition was on main before the scan day. Every entry of desks/registry.json is defined on 2026-12-24 or later, so
before the scan day 2026-12-31 the engine (rightly) refuses every earlier day, and it could not be tried on real
data before the first scan. This reading aid sets the definition dates aside IN MEMORY (a copy of the registry; the
file is not touched) and calls the engine's own dry scan (desks.engine_cli.scan_cmd with dry=True), so that every
stage runs once on real inputs. It lives outside desks/: no sealing run imports it, it is given no ledger password,
and it writes nothing but its status.

What it prints: the engine's own counts-only status; the numbers the registered checks (24.21) compared; how many
desk companies have a value for each weighted signal, each figure form and each driver; the sizes of the size
groups; the books' numbers of names and whether their weights keep the cap; how many companies have 0, 1, 2, 3 or
more running purchases by specialists (P1n); seconds per stage. Never a company, a ticker, one company's value, a
score, a weight or a return. On a failure: the exception's class and the file and line inside the repository, never
the error's text.

  python tools/equity/desk_cover/engine_rehearsal.py SCAN_DAY [OUT_DIR]
"""
import copy
import json
import os
import sys
import time
import traceback
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

import desks.engine_cli as E  # noqa: E402

DESK = "hardtech"
SECONDS, CALLS, KEEP = Counter(), Counter(), {}
STAGES = [  # (label, owner, attribute, kept under)
    ("read: the panel file", E.Inputs, "panel", None),
    ("read: return files", E.Returns, "get", None),
    ("read: accounts of the Triage store (inside 'figure forms')", E.Inputs, "facts", None),
    ("compute: figure forms", E.FG, "measures", "forms"),
    ("compute: volatility", E.B, "volatility", None),
    ("read: SEC company-facts files", E.Inputs, "company_facts", None),
    ("read: the feed's output", E.Inputs, "feed", None),
    ("read: the judge's store", E.Inputs, "judge", None),
    ("compute: sector drivers", E.DR, "desk", "drivers"),
    ("compute: the live screens' match scores", E.Inputs, "match", None),
    ("compute: combine", E.C, "combine", None),
    ("compute: the book rule (book, figures book and every random book)", E.B, "rule", None),
    ("compute: the random books", E.B, "random_books", None),
]


def timed(label, fn, keep):
    def inner(*a, **k):
        t = time.time()
        try:
            r = fn(*a, **k)
        finally:
            SECONDS[label] += time.time() - t
            CALLS[label] += 1
        if keep:
            KEEP[keep] = r
        return r
    return inner


def patch():
    for label, owner, name, keep in STAGES:
        setattr(owner, name, timed(label, getattr(owner, name), keep))


def with_value(d, desk):
    return sum(1 for c in desk if (d or {}).get(c) is not None)


def stage_lines():
    out = ["", "## Seconds per stage (calls)"]
    for label, _o, _n, _k in STAGES:
        if CALLS[label]:
            out.append("- %s: %.1f (%d)" % (label, SECONDS[label], CALLS[label]))
        else:
            out.append("- %s: not reached" % label)
    return out


def where(ex):
    """the frames inside the repository, innermost last: file, line, function (never the error's text)"""
    tb = traceback.extract_tb(ex.__traceback__)
    inside = [f for f in tb if os.path.abspath(f.filename).startswith(ROOT + os.sep)]
    frames = inside[-6:] or tb[-1:]
    return " <- ".join("%s:%d %s" % (os.path.relpath(f.filename, ROOT) if f in inside else os.path.basename(f.filename),
                                      f.lineno, f.name) for f in reversed(frames))


def book_lines(lists):
    out = []
    named = [("book", lists.get("book")), ("figures book", lists.get("figures_book"))]
    named += [("plain " + f, (lists.get("plain") or {}).get(f)) for f in E.C.FAMILIES]
    for name, w in named:
        if not w:
            out.append("- %s: none" % name)
            continue
        ws = [float(x) for x in w.values()]
        cap_holds = len(ws) * E.B.CAP >= 1 - 1e-12
        out.append("- %s: names %d; weights add up to 1: %s; every weight within the %.0f%% cap: %s%s; names at the cap: %d; "
                   "different weights: %d" % (
                       name, len(ws), "yes" if abs(sum(ws) - 1.0) < 1e-9 else "NO",
                       100 * E.B.CAP, "yes" if max(ws) <= E.B.CAP + 1e-12 else "NO",
                       "" if cap_holds else " (the cap cannot hold with so few names)",
                       sum(1 for x in ws if x >= E.B.CAP - 1e-12), len({round(x, 10) for x in ws})))
    return out


def report(scan, sealed, lines, reg):
    comp = sealed["companies"]
    desk = sorted(comp)
    n = len(desk)
    cannot = lines["cannot_be_computed"]
    L = [""] + E.status_lines(scan, lines)
    L += ["", "## The registered checks (24.21): the numbers compared"]
    for k, v in sorted(lines["checks"].items()):
        L.append("- (%s) %s" % (k, json.dumps(v, sort_keys=True)))
    L += ["", "## Weighted signals: desk companies with a value (of %d)" % n]
    for e in reg["entries"]:
        if e["status"] != "weighted":
            continue
        sid = e["id"]
        vals = [comp[c]["signals"][sid][0] for c in desk]
        xs = [comp[c]["signals"][sid][1] for c in desk]
        L.append("- %s (family %s, kind %s): with a value %d, different values %d, placed on the desk: %s%s" % (
            sid, e["family"], e["kind"], sum(v is not None for v in vals), len({v for v in vals if v is not None}),
            "yes" if any(x is not None for x in xs) else "no",
            ("; CANNOT: " + cannot[sid]) if sid in cannot else ""))
    by = Counter()
    for e in reg["entries"]:
        if e["status"] == "weighted":
            continue
        sid = e["id"]
        if sid in cannot:
            state = "cannot be computed"
        elif any(comp[c]["signals"][sid][0] is not None for c in desk):
            state = "computed"
        else:
            state = "no value for any company"
        by[(e["family"], state)] += 1
    L += ["", "## Recorded signals (weight zero), by family"]
    L += ["- %s: %s %d" % (f, s, k) for (f, s), k in sorted(by.items())]
    forms = (KEEP.get("forms") or ({}, 0))[0]
    L += ["", "## Figure forms (section 20): desk companies with a value (of %d)" % n]
    for cid, fl in E.FG.COMPOSITES.items():
        L.append("- %s (a company needs %d of its %d forms): %s" % (
            cid, E.FG.AT_LEAST[cid], len(fl), ", ".join("%s %d" % (f, with_value(forms.get(f), desk)) for f, _s in fl)))
    dv = KEEP.get("drivers")
    if dv:
        L += ["", "## Sector drivers (section 21): desk companies with a value (of %d)" % n,
              "- " + ", ".join("%s %d" % (k, with_value(v, desk)) for k, v in sorted(dv[0].items()))]
    g = Counter(comp[c]["group"] for c in desk)
    sizes = Counter(g.values())
    L += ["", "## Size groups (17.1)",
          "- %d groups: %s" % (len(g), ", ".join("%d groups of %d" % (k, s) for s, k in sorted(sizes.items(), reverse=True)))]
    L += ["", "## The lists (section 7, 17.4): N = %s" % sealed["lists"].get("N")] + book_lines(sealed["lists"])
    if "P1n" not in cannot:
        h = Counter(min(int(comp[c]["signals"]["P1n"][0] or 0), 3) for c in desk)
        L += ["", "## Running purchases by specialists in their home sector (P1n): number of desk companies",
              "- none %d, one %d, two %d, three or more %d" % (h[0], h[1], h[2], h[3])]
    vol_own = sum(1 for c in desk if comp[c]["vol"] and comp[c]["vol"][1] >= E.B.VOL_MIN)
    L += ["", "## Volatility", "- companies with a volatility of their own (%d months or more): %d of %d" % (E.B.VOL_MIN, vol_own, n)]
    return L


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    scan = argv[1]
    out_dir = argv[2] if len(argv) > 2 else None
    L = ["# REHEARSAL, NOT A SCAN (%s)" % E.VERSION,
         "THE DEFINITION DATES OF REGISTRATION 24.6 ARE SET ASIDE IN MEMORY, FOR A DAY ON WHICH NO SCAN CAN EXIST. "
         "NOTHING HERE MAY BE READ AS A SCAN. Nothing is written to a ledger. Counts only.", ""]
    rc = 0
    try:
        reg = E.load_registry()
        L.append("registered code that differs from the files on disk: %d" % len(E.registry_mismatch(reg)))
        reh = copy.deepcopy(reg)
        late = sum(1 for e in reh["entries"] if e.get("defined", "9999") >= scan)
        for e in reh["entries"]:
            e["defined"] = "0000-00-00"
        L.append("scan day %s; registry entries %d, defined on or after the scan day and set aside here: %d" % (
            scan, len(reh["entries"]), late))
        patch()
        root = os.environ.get("DESK_LEDGER_DIR") or ""
        ledger = E.LG.Ledger(root, DESK, "") if root and os.path.isdir(root) else None
        L.append("ledger read for the last scan's count: %s" % ("yes" if ledger is not None else "none on this machine"))
        t0 = time.time()
        try:
            sealed, lines = E.scan_cmd(DESK, scan, E.Inputs(), ledger, reh, dry=True)
            L.append("the dry scan ran to its end in %.1f seconds" % (time.time() - t0))
            L += report(scan, sealed, lines, reh)
        except E.CheckFailed as ex:
            rc = 1
            L.append("A REGISTERED CHECK FAILED (%s): %s" % (ex.check, json.dumps(ex.counts, sort_keys=True)))
        except (E.Refused, E.LookAhead, E.LG.LedgerError, E.C.NoScan) as ex:
            rc = 1
            L.append("REFUSED (%s): %s" % (type(ex).__name__, ex))
        L += stage_lines()
    except Exception as ex:  # noqa: BLE001 - the public status gets the class and the place only
        rc = 1
        L.append("ERROR %s at %s" % (type(ex).__name__, where(ex)))
        L += stage_lines()
    text = "\n".join(L) + "\n"
    print(text)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "status.md"), "w") as f:
            f.write(text)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
