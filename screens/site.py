"""Build the static site: screens/web (page code) + data/data.bin (gzip + AES-256-GCM, key from the password by
PBKDF2-SHA256, the scheme of the triage site; the browser decrypts) -> screens_site/.

The workflow .github/workflows/screens.yml force-pushes screens_site/ to branch 'screens-site' and deploys it as the
Cloudflare Worker "investor-screens" (static assets). Nothing readable is published without the password.
"""
import base64
import json
import os
import shutil
import time

from qs.config import ROOT
from qs.portal import Sealer

WEB = os.path.join(ROOT, "screens", "web")
SITE = os.path.join(ROOT, "screens_site")
SALT = os.path.join(ROOT, "screens", "data", "site_salt.json")
WRANGLER = {"name": "investor-screens", "compatibility_date": "2026-10-01",
            "assets": {"directory": "./", "not_found_handling": "single-page-application"}}
HEADERS = """/*
  X-Robots-Tag: noindex, nofollow
  Referrer-Policy: no-referrer
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
/
  Cache-Control: no-cache
/index.html
  Cache-Control: no-cache
/data/*
  Cache-Control: no-cache
"""


def build(data, password, log=print, allow_plain=False, out_dir=None, salt_path=SALT):
    out_dir = out_dir or SITE
    if not password and not allow_plain:
        raise SystemExit("No site password (SCREENER_PASSWORD or PORTAL_PASSWORD): refusing to publish unencrypted data.")
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    shutil.copytree(WEB, out_dir)
    os.makedirs(os.path.join(out_dir, "data"), exist_ok=True)
    sealer = Sealer(password, salt_path)
    with open(os.path.join(out_dir, "data", "data.bin"), "wb") as f:
        f.write(sealer.seal(data))
    info = dict(sealer.info, check=base64.b64encode(sealer.seal({"ok": True})).decode())
    with open(os.path.join(out_dir, "data", "keyinfo.json"), "w", encoding="utf-8") as f:
        json.dump(info, f)
    v = time.strftime("%Y%m%d%H%M", time.gmtime())          # new file names each build: browsers never keep old code
    idx = os.path.join(out_dir, "index.html")
    with open(idx, encoding="utf-8") as f:
        html = f.read()
    with open(idx, "w", encoding="utf-8") as f:
        f.write(html.replace('href="style.css"', f'href="style.css?v={v}"').replace('src="app.js"', f'src="app.js?v={v}"'))
    with open(os.path.join(out_dir, "wrangler.jsonc"), "w", encoding="utf-8") as f:
        f.write("// Cloudflare Worker (static assets) - the investor screens site, published by .github/workflows/screens.yml\n")
        json.dump(WRANGLER, f, indent=2)
    with open(os.path.join(out_dir, ".assetsignore"), "w", encoding="utf-8") as f:
        f.write("wrangler.jsonc\n.assetsignore\n.git\n.wrangler\n")
    with open(os.path.join(out_dir, "_headers"), "w", encoding="utf-8") as f:
        f.write(HEADERS)
    with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nDisallow: /\n")
    for key in data.get("order") or []:
        live = (data["screens"].get(key) or {}).get("live")
        if live:
            log("Site [%s]: %s picks of %s eligible" % (key, live.get("n_pass"), live.get("n_eligible")))
    log("Site -> %s%s" % (out_dir, " (UNENCRYPTED preview)" if not password else ""))
    return out_dir
