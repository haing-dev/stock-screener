"""Market monitor, LSEG part (MONITOR_PROTOCOL.md part 1, class L): saved MON*.xlsx workbooks (built by
docs/data_requests/build_lseg_monitor.py, refreshed by the user) -> six licensed indicators -> real-time fifths (1-5) and
on/off flags with the registered rank rule (1.4). Runs ON THE PC only (tools/bbgq/jobs/mon_lseg_v1.py); reads the
workbooks with lsegdata.read_workbook (tools/lseg/lsegdata.py, deployed in local\\lib). Never a value leaves the PC
(licence: docs/research/lseg/LICENCE_STATEMENT.md). Since 1.1.0 (monitor-1.0.1, check M5) the fifths and flags do not
leave it in readable form either: the report prints counts, dates and formula texts, and the fifths only as a sealed
file (tools/bbgq/lib/mon_seal.py: AES-256-GCM, key from the site password that the user saves once in site_key.txt in
the monitor folder). Without that file no fifths are written at all. The sealed bytes are printed as ENC lines (base64,
safe to commit) and also saved as lseg_buckets.enc in the folder.
The gm/ 2011 seal does not apply here: the monitor is a separate research line (plan v1.1 section 2).
"""
import bisect
import glob
import os
import re

import numpy as np
import pandas as pd

VERSION = "mon_lseg-1.1.0"
KEY_FILE = "site_key.txt"         # the site password, saved once by the user (never printed)
ENC_FILE = "lseg_buckets.enc"
ENC_CHUNK = 1000
MIN_READINGS = 120            # = macro/monitor/registry.py MIN_READINGS
FLAG_AT = 80
LABEL = re.compile(r"^\[([a-z0-9_]+):([a-z0-9_]+)\]")
# registered direction: +1 higher = more pressure, -1 lower = more pressure ("Priced in": little risk priced)
DIRS = {"spx_iv_1m": -1, "spx_iv_slope": -1, "spx_skew_25d": -1, "fwd_erp": -1, "rate_path_fut": -1, "tech_fwd_pe": 1}
SOFR_FROM = pd.Period("2019-01", "M")


def rank(vals, d, min_n=MIN_READINGS):
    """Percentile (0-100, ties half) among own readings so far incl. itself after the direction; None before min_n.
    Same rule as macro/monitor/board.rank_series (window 'all')."""
    out, srt = [], []
    for v in vals:
        if v is None or (isinstance(v, float) and np.isnan(v)):
            out.append(None)
            continue
        x = v * d
        bisect.insort(srt, x)
        n = len(srt)
        if n < min_n:
            out.append(None)
            continue
        lo, hi = bisect.bisect_left(srt, x), bisect.bisect_right(srt, x)
        out.append(100.0 * (lo + 0.5 * (hi - lo)) / n)
    return out


def fifth(p):
    return None if p is None else min(5, 1 + int(p // 20))


def read_dir(folder, LD):
    """-> (entries, files): every block of every MON*.xlsx, cleaned (lsegdata.clean_entry), with ind and role from its
    label. Several files for one MON number: the newest is used."""
    files = {}
    for p in sorted(glob.glob(os.path.join(folder, "MON*.xlsx"))):
        if os.path.basename(p).startswith("~$"):
            continue
        key = os.path.basename(p).split("_")[0]
        if key not in files or os.path.getmtime(p) > os.path.getmtime(files[key]):
            files[key] = p
    ents, info = [], []
    for key in sorted(files):
        res = LD.read_workbook(files[key], key)
        ftext = formula_texts(files[key])
        n_ok = 0
        for e in res["entries"]:
            e["fn_text"] = ftext.get(e.get("block"), "")
            m = LABEL.match(e.get("label", ""))
            e["ind"], e["role"] = (m.group(1), m.group(2)) if m else ("?", "?")
            if e["status"] == "ok":
                LD.clean_entry(e, res["pull_date"])
                n_ok += 1
            ents.append(e)
        info.append({"key": key, "file": os.path.basename(files[key]), "saved": str(res["pull_date"]),
                     "blocks": len(res["entries"]), "ok": n_ok, "weekly": key == "MONW"})
    return ents, info


def formula_texts(path):
    """Block id (row 2) -> formula text (row 4, 'formula: ...') of a pull workbook; formula texts are not values."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = {}
    for ws in wb.worksheets:
        if ws.title == "Check":
            continue
        rows = [list(r) for r in ws.iter_rows(min_row=2, max_row=4, values_only=True)]
        if len(rows) < 3:
            continue
        for c, v in enumerate(rows[0]):
            if isinstance(v, str) and re.match(r"^MON[0-9W]+-\d+$", v.strip()):
                t = rows[2][c] if c < len(rows[2]) else ""
                out[v.strip()] = re.sub(r"^\s*formula:\s*", "", t or "")
    wb.close()
    return out


def role_series(ents, weekly):
    """-> {role: (Series by Period(M) or by Timestamp for weekly, entry)} using the first ok block per role."""
    out = {}
    for e in ents:
        if (e["file"] == "MONW") != weekly or e["status"] != "ok" or e["role"] in out:
            continue
        if weekly:
            s = pd.Series(e["val"], index=pd.to_datetime(e["obs"]))
        else:
            s = pd.Series(e["val"], index=pd.PeriodIndex([pd.Period(k, "M") for k in e["key"]], freq="M"))
            s = s[~s.index.duplicated(keep="last")]
        out[e["role"]] = (s.sort_index(), e)
    return out


def monthly_roles(ents, asof=None):
    """History roles, extended by the weekly file: for each month after the history's last month, the weekly file's
    last daily value of that month on or before its save day."""
    hist = role_series(ents, weekly=False)
    week = role_series(ents, weekly=True)
    out = {}
    for role in set(hist) | set(week):
        h = hist[role][0] if role in hist else pd.Series(dtype=float)
        if role in week:
            w = week[role][0]
            if asof is not None:
                w = w[w.index <= pd.Timestamp(asof)]
            wm = pd.Series(w.values, index=w.index.to_period("M")).groupby(level=0).last()
            last = h.index.max() if len(h) else None
            add = wm[wm.index > last] if last is not None else wm
            h = pd.concat([h, add]).sort_index()
        out[role] = h
    return out


def indicators(roles):
    """Registered definitions (MONITOR_PROTOCOL.md 1.7, class L) -> {indicator: monthly Series}."""
    g = lambda r: roles.get(r, pd.Series(dtype=float))  # noqa: E731
    out = {}
    out["spx_iv_1m"] = g("iv1m")
    out["spx_iv_slope"] = (g("iv1m") - g("iv12m")).dropna()
    out["spx_skew_25d"] = (g("put25") - g("call25")).dropna()
    cpi = g("uscpi")
    cpi_l = cpi.copy()
    cpi_l.index = cpi_l.index + 1                                    # CPI of month m known at the end of m + 1
    cpi_y = (cpi_l / cpi_l.shift(12) - 1) * 100 if len(cpi_l) else cpi_l
    if len(cpi_y):
        cpi_y = cpi_y.reindex(pd.period_range(cpi_y.index.min(), cpi_y.index.max(), freq="M")).ffill(limit=2)
    out["fwd_erp"] = (g("spx_fe") / g("spx_px") * 100 - (g("us10y") - cpi_y)).dropna()
    out["tech_fwd_pe"] = ((g("it_px") / g("it_fe")) / (g("spx_px") / g("spx_fe"))).dropna()
    ed = (g("ed_near") - g("ed_far")).dropna()
    so = (g("sofr_near") - g("sofr_far")).dropna()
    rp = pd.concat([ed[ed.index < SOFR_FROM], so[so.index >= SOFR_FROM]]) if len(so) else ed
    out["rate_path_fut"] = rp.sort_index()
    return {k: v[~v.index.duplicated(keep="last")].sort_index() for k, v in out.items()}


def buckets(ind):
    """-> {indicator: list of (month str, fifth or None, flag 0/1)} on each indicator's own monthly index."""
    out = {}
    for k, s in ind.items():
        if not len(s):
            out[k] = []
            continue
        full = s.reindex(pd.period_range(s.index.min(), s.index.max(), freq="M"))
        r = rank([None if pd.isna(x) else float(x) for x in full.values], DIRS[k])
        out[k] = [(str(m), fifth(p), int(p is not None and p >= FLAG_AT)) for m, p in zip(full.index, r)
                  if not pd.isna(full[m])]
    return out


def sealed_payload(bk, made):
    """The sealed content: {indicator: [[month, fifth or None, flag], ...]} (fifths and flags only)."""
    return {"version": VERSION, "made": made, "buckets": {k: [[m, f, fl] for m, f, fl in bk.get(k, [])] for k in DIRS}}


def report(folder, LD, asof=None, key_path=None):
    """-> list of report lines: metadata (files, blocks, formula texts, counts, dates) and, when the site key file
    exists, the sealed fifths as ENC lines (ciphertext only). Never a value, a fifth or the password in readable form."""
    import base64
    import datetime as _dt
    import hashlib
    import mon_seal as MS
    ents, info = read_dir(folder, LD)
    lines = ["VERSION %s | folder %s" % (VERSION, folder)]
    for f in info:
        lines.append("FILE %s | %s | saved %s | blocks %d | ok %d" % (f["key"], f["file"], f["saved"], f["blocks"], f["ok"]))
    for e in ents:
        k = e.get("key") or []
        lines.append("BLOCK %s %s:%s %s | %s | %s | %d" % (e["block"], e["ind"], e["role"], e["status"],
                                                           str(k[0])[:10] if k else "-", str(k[-1])[:10] if k else "-",
                                                           len(k)))
    used = set()
    for e in ents:
        if e["status"] == "ok" and (e["role"], e["file"] == "MONW") not in used and e["ind"] != "probe":
            used.add((e["role"], e["file"] == "MONW"))
            if e["file"] != "MONW":
                lines.append("CHOICE %s,%s,%s" % (e["ind"], e["role"], e.get("fn_text", "")))
    roles = monthly_roles(ents, asof)
    ind = indicators(roles)
    bk = buckets(ind)
    for k in DIRS:
        b = bk.get(k, [])
        scored = [m for m, f, _ in b if f is not None]
        lines.append("IND %s | months %d | first %s | last %s | scored from %s" % (
            k, len(b), b[0][0] if b else "-", b[-1][0] if b else "-", scored[0] if scored else "-"))
    kp = key_path or os.path.join(folder, KEY_FILE)
    pw = MS.read_key(kp)
    if not pw:
        lines.append("SITE KEY MISSING | %s | no fifths written (save the site password in that file, one line)" % kp)
        return lines
    blob = MS.seal(sealed_payload(bk, _dt.date.today().isoformat()), pw)
    pw = None
    with open(os.path.join(folder, ENC_FILE), "wb") as f:
        f.write(blob)
    txt = base64.b64encode(blob).decode()
    parts = [txt[i:i + ENC_CHUNK] for i in range(0, len(txt), ENC_CHUNK)]
    lines.append("SEALED %s | bytes %d | sha256 %s | indicators %d | rows %d | parts %d" % (
        ENC_FILE, len(blob), hashlib.sha256(blob).hexdigest(), sum(1 for k in DIRS if bk.get(k)),
        sum(len(bk.get(k, [])) for k in DIRS), len(parts)))
    for i, c in enumerate(parts, 1):
        lines.append("ENC %d/%d %s" % (i, len(parts), c))
    return lines
