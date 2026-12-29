"""Build the files of the private Claude artifact (V04_REGISTRATION A22 item 8) from the site's own page code
(screens/web) and a feed payload opened by the session:  python3 screens/artifact/build.py PAYLOAD.json OUT_DIR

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


def build(payload, out):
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
    with open(os.path.join(out, "payload.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return {k: os.path.getsize(os.path.join(out, k)) for k in ("index.html", "app.js", "style.css", "payload.json")}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    for k, v in build(sys.argv[1], sys.argv[2]).items():
        print("%-13s %9d bytes" % (k, v))
