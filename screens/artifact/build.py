"""Build the files of the private Claude artifact (V04_REGISTRATION A22 item 8) from a feed payload opened by the session:

    python3 screens/artifact/build.py PAYLOAD.json OUT_DIR ["NOTICE"] [--holders-notice "TEXT"] [--no-lists] [--funds FILE]

--funds FILE: the private ranking of the top funds (never committed: it holds figures by filer), as JSON
{"window": ..., "by": ..., "measure": ..., "notice": ..., "notice_label": ..., "funds": [{"key", "rank", "r4"}],
"out": {"key": "reason"}}. Every investor of the feed's holders block must be in "funds" or in "out"; the page shows
the funds in that order (the best first) and ranks the rows by who holds them; an investor in "out" (a quantitative
fund, private equity, a systematic macro fund: the owner's rule of 2026-12-30) gets no column. A "notice" shows as a
red mark with the label "notice_label".

NOTICE: one sentence for the filings tab, --holders-notice: one for the held-by tables (for example that their code
has not been re-read yet). A table whose block carries a notice shows the red mark "Not Confirmed"; the sentence is
its tooltip and a line of the tab's Notes. --no-lists: the paper lists B and O of the filings block are left out.

The source is in four parts, as the owner's dashboard house rules ask (private project doc
`claude/dashboard_house_rules_2026-12-30.md`):
  the page    index.html + style.css
  the data    PAYLOAD.json, the feed's own figures with its version (written only into OUT_DIR, never committed)
  the engine  engine.js, pure functions: formats and every figure the page derives
  the app     app.js, views and wiring
OUT_DIR gets index.html, style.css, app.js (engine + app), payload.json and the fonts. Since 2026-12-30 the page code
is the artifact's own: the site's views (screens/web) are no longer reused. Check a build with
`node screens/artifact/check.js OUT_DIR` (engine against the feed's own lines, then every tab on a stand-in page).
"""
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "web", "fonts")


def clean(x):
    """NaN and infinities become null (a browser's JSON reader refuses them), as the site's own sealer does."""
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


def build(payload, out, notice=None, lists=True, holders_notice=None, funds=None):
    rd = lambda n: open(os.path.join(HERE, n), encoding="utf-8").read()
    js = rd("engine.js") + "\n" + rd("app.js")
    assert js.count('"use strict"') == 1, "one strict marker, at the top of the engine"
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "fonts"))
    for name, text in (("app.js", js), ("style.css", rd("style.css")), ("index.html", rd("index.html"))):
        open(os.path.join(out, name), "w", encoding="utf-8").write(text)
    for f in sorted(os.listdir(FONTS)):
        if f.endswith(".woff2"):
            shutil.copy(os.path.join(FONTS, f), os.path.join(out, "fonts", f))
    data = clean(json.load(open(payload, encoding="utf-8")))
    assert data.get("order") and data.get("screens"), "not a feed payload"
    note = {k: v for k, v in (("filings", notice), ("holders", holders_notice)) if v}
    if note:                                     # blocks not yet confirmed: the page marks their tables in red
        data["notice"] = note
    if not lists:                                # the paper lists B and O are left out of the page (not yet corrected)
        for blk in (data.get("filings") or {}).values():
            if isinstance(blk, dict) and isinstance(blk.get("lists"), dict):
                blk["lists"] = {"S": blk["lists"].get("S") or [], "B": [], "O": []}
    if funds:                                    # the funds' order by performance, from the private ranking
        P = json.load(open(funds, encoding="utf-8"))
        left = P.get("out") or {}
        by = {r["key"]: r for r in P["funds"] if r["key"] not in left}
        inv = (data.get("holders") or {}).get("investors") or []
        miss = [v.get("key") for v in inv if v.get("key") not in by and v.get("key") not in left]
        assert inv and not miss, "the ranking lacks these investors of the feed: %s" % miss
        kept = [v for v in inv if v["key"] not in left]
        assert sorted(by[v["key"]]["rank"] for v in kept) == list(range(1, len(kept) + 1)), "ranks must run 1..n over the investors kept"
        for v in inv:
            if v["key"] in left:
                v["out"] = left[v["key"]]
            else:
                v["perf"] = {"rank": by[v["key"]]["rank"], "r4": by[v["key"]].get("r4")}
        data["holders"]["perf"] = {k: P.get(k) for k in ("window", "by", "measure", "notice", "notice_label") if P.get(k)}
    with open(os.path.join(out, "payload.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return {k: os.path.getsize(os.path.join(out, k)) for k in ("index.html", "app.js", "style.css", "payload.json")}


if __name__ == "__main__":
    args, hn, lists, funds, i = [], None, True, None, 1
    while i < len(sys.argv):
        a = sys.argv[i]
        if a == "--no-lists":
            lists = False
        elif a == "--holders-notice":
            i += 1
            hn = sys.argv[i]
        elif a == "--funds":
            i += 1
            funds = sys.argv[i]
        else:
            args.append(a)
        i += 1
    if len(args) not in (2, 3):
        raise SystemExit(__doc__)
    for k, v in build(args[0], args[1], args[2] if len(args) == 3 else None, lists=lists, holders_notice=hn, funds=funds).items():
        print("%-13s %9d bytes" % (k, v))
