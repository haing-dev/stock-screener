#!/usr/bin/env python3
"""How many desk companies get a full judgment pack at a scan day, and why the others do not. COUNTS ONLY.

Reading aid outside desks/: no round, no call of a model, nothing put into the judge's store. It calls the registered
pack builder (desks/packs.py build) in memory for every desk company of the panel's file of SCAN_DAY and counts. It
reads the SEC's public files only. It prints no company, no ticker and no text of a pack.

Why it matters (registration 22.15): a judgment signal counts at a scan only when, in each half of the desk by market
value, at least half of the companies have a value, and a company without a full pack has none (J7 apart).

  python tools/equity/desk_cover/pack_cover.py SCAN_DAY [OUT_DIR]
"""
import os
import sys
import time
import traceback
from collections import Counter
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

import desks.judge as J  # noqa: E402
import desks.packs as PK  # noqa: E402
from desks.secfacts import SecFacts  # noqa: E402


def quart(v):
    v = sorted(v)
    if not v:
        return "none"
    q = lambda p: v[min(len(v) - 1, int(round(p * (len(v) - 1))))]                    # noqa: E731
    return "min %d, quartiles %d / %d / %d, max %d" % (v[0], q(0.25), q(0.5), q(0.75), v[-1])


def where(ex):
    tb = traceback.extract_tb(ex.__traceback__)
    inside = [f for f in tb if os.path.abspath(f.filename).startswith(ROOT + os.sep)]
    f = (inside or tb)[-1]
    return "%s:%d %s" % (os.path.relpath(f.filename, ROOT) if inside else os.path.basename(f.filename), f.lineno, f.name)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    scan = argv[1]
    out_dir = argv[2] if len(argv) > 2 else None
    cache = os.environ.get("DESK_PACK_COVER_CACHE") or os.path.join(ROOT, "cache", "desk_judge")
    L = ["# Judgment packs at %s: how many desk companies get a full pack (counts only; no round, no model call)" % scan,
         "pack builder %s, sha256 %s" % (PK.VERSION, PK.code_sha()[:16]), ""]
    rc = 0
    try:
        if not J.is_month_end(scan):
            raise SystemExit("not a month-end scan day of the panel")
        rows = J.desk_rows(scan)
        sf = SecFacts(cache, min_fetched=(date.fromisoformat(scan) + timedelta(days=1)).isoformat())
        big, small = PK.halves(rows)
        half_of = {c: "larger half" for c in big}
        half_of.update({c: "smaller half" for c in small})
        n = len(rows)
        full, reasons, errors = set(), Counter(), Counter()
        grp_all, grp_full = Counter(), Counter()
        words_full, bus_short = [], Counter()
        flags, asked = Counter(), Counter()
        secs = []
        t0 = time.time()
        for r in rows:
            c = r["cik"]
            grp_all[r.get("grp") or "none"] += 1
            t = time.time()
            try:
                p = PK.build(r, scan, sf)
            except Exception as ex:  # noqa: BLE001 - counted by class and place, never by its text
                errors["%s at %s" % (type(ex).__name__, where(ex))] += 1
                continue
            finally:
                secs.append(time.time() - t)
            info = p["info"]
            if p["sha"]["full"]:
                full.add(c)
                grp_full[r.get("grp") or "none"] += 1
                words_full.append(len(p["texts"]["full"].split()))
                w = info.get("words") or {}
                for k in ("comp", "risk", "mda", "mda_q"):
                    flags[k] += bool(w.get(k))
                flags["tenq"] += info.get("tenq") is not None
                asked["accel"] += bool(info.get("accel"))
                asked["margin"] += bool(info.get("margin"))
            else:
                why = info.get("reason") or "no reason given"
                reasons[why] += 1
                if why.startswith("business section"):
                    b = (info.get("words") or {}).get("business_found") or 0
                    bus_short["no words found" if b == 0 else "1 to 199 words" if b < 200 else "200 to 799 words"] += 1
        L.append("desk companies: %d; full pack: %d (%.0f%%); name only: %d; not built (an error): %d" % (
            n, len(full), 100.0 * len(full) / max(n, 1), sum(reasons.values()), sum(errors.values())))
        for why, k in sorted(reasons.items()):
            L.append("- name only, %s: %d" % (why, k))
        if bus_short:
            L.append("  business section under 800 words, by words found: " + ", ".join(
                "%s %d" % kv for kv in sorted(bus_short.items())))
        for why, k in sorted(errors.items()):
            L.append("- ERROR %s: %d" % (why, k))
        L += ["", "## By half of the desk (22.15: each half needs a value for at least half of its companies)"]
        for name, h in (("larger half", big), ("smaller half", small)):
            k = sum(1 for c in h if c in full)
            L.append("- %s: %d companies, full pack %d (%.0f%%)" % (name, len(h), k, 100.0 * k / max(len(h), 1)))
        L += ["", "## By industry group (full pack / companies)",
              "- " + ", ".join("%s %d/%d" % (g, grp_full[g], grp_all[g]) for g in sorted(grp_all))]
        nf = max(len(full), 1)
        L += ["", "## The full packs",
              "- words per full pack: %s" % quart(words_full),
              "- parts present (of %d): competition excerpt %d, risk factors %d, management's discussion (10-K) %d, "
              "a 10-Q after the 10-K %d, management's discussion (10-Q) %d" % (
                  len(full), flags["comp"], flags["risk"], flags["mda"], flags["tenq"], flags["mda_q"]),
              "- business chances asked (of %d): sales %d (%.0f%%), margin %d (%.0f%%)" % (
                  len(full), asked["accel"], 100.0 * asked["accel"] / nf, asked["margin"], 100.0 * asked["margin"] / nf),
              "", "## Time", "- %.0f seconds in all; per company: %s (rounded down)" % (
                  time.time() - t0, quart([int(s) for s in secs]))]
    except SystemExit as ex:
        rc = 1
        L.append("STOPPED: %s" % ex)
    except Exception as ex:  # noqa: BLE001
        rc = 1
        L.append("ERROR %s at %s" % (type(ex).__name__, where(ex)))
    text = "\n".join(L) + "\n"
    print(text)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "status.md"), "w") as f:
            f.write(text)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
