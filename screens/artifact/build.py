"""Build the files of the private Claude artifact (V04_REGISTRATION A22 item 8) from the site's own page code
(screens/web) and a feed payload opened by the session:  python3 screens/artifact/build.py PAYLOAD.json OUT_DIR ["NOTICE"] [--no-lists]
(NOTICE: one sentence shown on the filings view, for example that its code has not been re-read yet; --no-lists: the
paper lists B and O of the filings block are left out of the page)

The page code holds no data. PAYLOAD.json names companies: it is written only into OUT_DIR, which is never committed.
The site's views (picks, criteria, track record) are reused as they are; the password shell is replaced by shell.js
(plain routes, an overview, the filings view). Each patch must apply exactly, or the build stops.
"""
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(os.path.dirname(HERE), "web")
CUT = "/* ---------------------------------------------------------------- shell */"
SWAPS = [('href="#/${S}/record"', 'href="#${rt("record")}"', 2), ('href="#/${S}/criteria"', 'href="#${rt("criteria")}"', 1)]


def clean(x):
    """NaN and infinities become null (a browser's JSON reader refuses them), as the site's own sealer does."""
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


def build(payload, out, notice=None, lists=True):
    js = open(os.path.join(WEB, "app.js"), encoding="utf-8").read()
    assert js.count(CUT) == 1, "the site's shell marker moved"
    js = js[:js.index(CUT)]
    for old, new, n in SWAPS:
        assert js.count(old) == n, ("route link count changed", old, js.count(old))
        js = js.replace(old, new)
    assert "#/" not in js.split("*/", 1)[1], "a route in the old form is left"
    js += open(os.path.join(HERE, "shell.js"), encoding="utf-8").read()
    css = open(os.path.join(WEB, "style.css"), encoding="utf-8").read() + open(os.path.join(HERE, "extra.css"), encoding="utf-8").read()
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "fonts"))
    for name, text in (("app.js", js), ("style.css", css)):
        open(os.path.join(out, name), "w", encoding="utf-8").write(text)
    shutil.copy(os.path.join(HERE, "index.html"), os.path.join(out, "index.html"))
    for f in sorted(os.listdir(os.path.join(WEB, "fonts"))):
        if f.endswith(".woff2"):
            shutil.copy(os.path.join(WEB, "fonts", f), os.path.join(out, "fonts", f))
    data = clean(json.load(open(payload, encoding="utf-8")))
    assert data.get("order") and data.get("screens"), "not a feed payload"
    if notice:                                   # a line the page shows on the filings view (for example: not yet re-read)
        data["notice"] = {"filings": notice}
    if not lists:                                # the paper lists B and O are left out of the page (not yet corrected)
        for blk in (data.get("filings") or {}).values():
            if isinstance(blk, dict) and isinstance(blk.get("lists"), dict):
                blk["lists"] = {"S": blk["lists"].get("S") or [], "B": [], "O": []}
    with open(os.path.join(out, "payload.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return {k: os.path.getsize(os.path.join(out, k)) for k in ("index.html", "app.js", "style.css", "payload.json")}


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--no-lists"]
    if len(args) not in (2, 3):
        raise SystemExit(__doc__)
    for k, v in build(args[0], args[1], args[2] if len(args) == 3 else None, lists="--no-lists" not in sys.argv).items():
        print("%-13s %9d bytes" % (k, v))
