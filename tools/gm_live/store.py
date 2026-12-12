"""Data entry D4: an append-only store for the monthly prices of the 78 Yahoo files (gm/CHANGES.md, first entry "data: D4,
an append-only store for the monthly prices of the 78 Yahoo files; month-end prices of the 16 front futures from their
daily files from 2026-10", registered 2026-12-11 as corrected by the referee, REFEREE_D4_PRICE_STORE.md, BEFORE this
code). Paper research only. gm/ is not edited: the store rebuilds the files gm.panel reads, in the fetch folder.

Store (item 2) = a checkout of branch gm-price-store: one file per symbol, named as its Y file (Y_CL_F.csv ...), rows
"month,value,source,added" in month order; manifest.csv = file, kind, rows, last month, sha256 of each file.

python -m tools.gm_live.store seed FROZEN_RAW STORE_DIR [--added TEXT]     item 3 (once, from the frozen inputs)
python -m tools.gm_live.store verify STORE_DIR [--prev PREV_DIR]          manifest + append-only against a copy
python -m tools.gm_live.store rebuild RAW STORE_DIR FRESH_DIR [--today D]  item 4 (prints only; record.py / week.py
                                                                           call it themselves with --store)
python -m tools.gm_live.store append STORE_DIR LIST_CSV                    item 5: add the rows a monthly run listed
python -m tools.gm_live.store push STORE_DIR --expected-head SHA           item 5 push order: the branch head must be the
                                                                           one read at the start; never forced
python -m tools.gm_live.store manifest-sha STORE_DIR
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import pandas as pd  # noqa: E402

VERSION = "gm_store-1.0.1"   # 1.0.1: shortest text gm.panel reads back exactly; 000001.SS warned as an index
INPUT_MANIFEST = os.path.join(REPO, "tools", "gm_risk", "INPUT_MANIFEST_2026-12-10.txt")   # item 1: the 78 files
N_FILES = 78
HIST_END = "2026-09"            # item 4 (a): months up to here come from the store only
NEW_FROM = "2026-10"            # item 4 (b), (c)
MATCH_TOL, MATCH_MIN = 0.005, 0.95   # item 4 (c) (1): D3's match rule, measured against the store
NEAR = 3                        # item 4 (c) (2): the month's last NYSE day or one of the two before it
K_WINDOW = 6                    # item 4 (c) kind B: the store's last six months with a value
K_EPS = 1e-6
SETTLE_DAYS = 2                 # item 5 (3)
SOURCES = ("frozen inputs", "daily close", "monthly bar", "daily close (D3)")
FROZEN, DAILY, BAR, D3 = SOURCES
HEADER = ("month", "value", "source", "added")
MANIFEST = "manifest.csv"
MAN_HEADER = ("file", "kind", "rows", "last_month", "sha256")
README = "README.md"
SUNDAY_NEXT = ("2027-08", "2028-10", "2029-04", "2029-07")   # item 13 / S3
RUNNING_COUNT = 11              # item 15


class StoreError(RuntimeError):
    """The store cannot be read, its manifest does not match its files, or an append-only check failed (item 10)."""


def P_(x):
    return pd.Period(x, "M")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# =====================================================================================================================
# item 1: scope and kinds
# =====================================================================================================================
def fname(sym):
    """The Y file name gm.panel.Y reads for a Yahoo symbol."""
    return "Y_" + re.sub(r"[^A-Za-z0-9]", "_", sym) + ".csv"


def scope(path=INPUT_MANIFEST):
    """[(file name, 'research' or 'raw')] of the 78 Y files of the frozen-input manifest."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            p = line.split()
            if not p:
                continue
            base = p[0].split("/")[-1]
            if base.startswith("Y_") and base.endswith(".csv"):
                out.append((base, "research" if p[0].startswith("research/") else "raw"))
    if len(out) != N_FILES or len({n for n, _w in out}) != N_FILES:
        raise StoreError("the input manifest lists %d Y files, the entry names %d" % (len(out), N_FILES))
    return sorted(out)


def scope_names():
    return [n for n, _w in scope()]


def kind_f_names():
    """Kind F = the 16 front-futures files of gm.panel.COMMOD."""
    from gm import panel as P
    return {fname(fut) for _etf, fut, _s, _w in P.COMMOD.values()}


def kind_of(name, kf=None):
    return "F" if name in (kf if kf is not None else kind_f_names()) else "B"


INDEX_NO_CARET = frozenset(("Y_000001_SS.csv",))     # Shanghai Composite (000001.SS): an index without '^'


def sym_class(name):
    """'currency' (=X), 'index' (^, or an index symbol without '^') or 'fund' from the file name (gm.panel's sanitising
    maps '=X' to '_X', '^' to '_')."""
    if name.endswith("_X.csv"):
        return "currency"
    if name.startswith("Y__") or name in INDEX_NO_CARET:
        return "index"
    return "fund"


def article(word):
    return ("an " if word[:1] in "aeiou" else "a ") + word


def daily_name(name):
    return "D_" + name[2:]


# =====================================================================================================================
# store files (item 2)
# =====================================================================================================================
SIG_MAX = 15        # first try after repr: 15 significant digits, then 14, 13, ... (pandas' default csv float parser,
                    # gm.panel's reader, is not exact for every repr text: on 200,000 values 25% of 16-17 digit texts read
                    # back differently; shorter texts are not guaranteed either, so every text is read back and checked)


def panel_floats(texts):
    """How gm.panel's reader (pandas.read_csv, default float parser) reads each text."""
    if not texts:
        return []
    x = pd.read_csv(io.StringIO("value\n" + "\n".join(texts) + "\n"))["value"].astype(float)   # as gm.panel._csv
    return [float(v) for v in x]


def fmt_values(vals):
    """Texts of values to store: for each value, the shortest text that BOTH gm.panel's reader and Python read back to
    exactly that float -- Python's repr if it qualifies, else the shortest of 15, 14, ..., 1 significant digits that
    does. If none does (seen below 0.01 with many digits), the value itself is rounded to 15, then 14, ... significant
    digits until one is read back exactly: the stored value is then float(text), which callers use (never the
    unrounded number)."""
    vals = [float(v) for v in vals]
    for v in vals:
        if not math.isfinite(v):
            raise StoreError("a stored value must be a finite number")
    out = [repr(v) for v in vals]
    back = panel_floats(out)
    bad = [i for i, (v, b) in enumerate(zip(vals, back)) if b != v]
    for i in bad:
        out[i] = _search(vals[i])
        d = SIG_MAX
        while out[i] is None and d > 0:                    # round the value itself: 15, 14, ... significant digits
            w = float("%.*g" % (d, vals[i]))
            out[i] = repr(w) if panel_floats([repr(w)])[0] == w else _search(w)
            d -= 1
        if out[i] is None:
            raise StoreError("no text reads back exactly to %r in gm.panel's reader" % vals[i])
    return out


def _search(v):
    best = None
    for d in range(SIG_MAX, 0, -1):
        t = "%.*g" % (d, v)
        if float(t) == v and panel_floats([t])[0] == v:
            best = t
    return best


def fmt_value(v):
    """fmt_values for one value."""
    return fmt_values([v])[0]


def _rows_text(rows, header=HEADER):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def read_file(path):
    """-> list of rows [month, value text, source, added]; checks header, month form and order, values, sources."""
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rd = list(csv.reader(f))
    except OSError as e:
        raise StoreError("cannot read %s: %s" % (os.path.basename(path), e))
    if not rd or tuple(rd[0]) != HEADER:
        raise StoreError("%s: the header is not %s" % (os.path.basename(path), ",".join(HEADER)))
    rows, last = [], None
    for r in rd[1:]:
        if len(r) != 4:
            raise StoreError("%s: a row does not have 4 fields" % os.path.basename(path))
        if not re.fullmatch(r"\d{4}-\d{2}", r[0]) or not 1 <= int(r[0][5:]) <= 12:
            raise StoreError("%s: bad month %r" % (os.path.basename(path), r[0]))
        if last is not None and r[0] <= last:
            raise StoreError("%s: months not in strict order at %s" % (os.path.basename(path), r[0]))
        try:
            v = float(r[1])
        except ValueError:
            raise StoreError("%s: bad value in %s" % (os.path.basename(path), r[0]))
        if not math.isfinite(v):
            raise StoreError("%s: value in %s is not finite" % (os.path.basename(path), r[0]))
        if r[2] not in SOURCES:
            raise StoreError("%s: unknown source %r in %s" % (os.path.basename(path), r[2], r[0]))
        rows.append(list(r))
        last = r[0]
    return rows


def write_file(path, rows):
    rows = sorted(rows, key=lambda r: r[0])
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(_rows_text(rows))


def manifest_rows(store_dir, names):
    out = []
    kf = kind_f_names()
    for n in sorted(names):
        p = os.path.join(store_dir, n)
        rows = read_file(p)
        out.append([n, kind_of(n, kf), str(len(rows)), rows[-1][0] if rows else "", sha256_file(p)])
    return out


def write_manifest(store_dir, names):
    with open(os.path.join(store_dir, MANIFEST), "w", encoding="utf-8", newline="") as f:
        f.write(_rows_text(manifest_rows(store_dir, names), MAN_HEADER))


def manifest_sha(store_dir):
    p = os.path.join(store_dir, MANIFEST)
    return sha256_file(p) if os.path.exists(p) else None


def load(store_dir):
    """-> {file name: {month 'YYYY-MM': (float, source, added, value text)}}. Raises StoreError when the store cannot be
    read, the manifest does not list exactly the 78 files, or a file's sha256 / row count / last month differs."""
    mp = os.path.join(store_dir or "", MANIFEST)
    if not store_dir or not os.path.isdir(store_dir) or not os.path.exists(mp):
        raise StoreError("the price store cannot be read (no %s in %s)" % (MANIFEST, store_dir))
    with open(mp, newline="", encoding="utf-8") as f:
        rd = list(csv.reader(f))
    if not rd or tuple(rd[0]) != MAN_HEADER:
        raise StoreError("the store manifest's header is not %s" % ",".join(MAN_HEADER))
    man = {r[0]: r for r in rd[1:] if r}
    want = set(scope_names())
    if set(man) != want:
        raise StoreError("the store manifest lists %d files; missing %s, extra %s" % (
            len(man), sorted(want - set(man))[:5], sorted(set(man) - want)[:5]))
    extra = sorted(f for f in os.listdir(store_dir) if f.startswith("Y_") and f not in want)
    if extra:
        raise StoreError("files in the store that the manifest does not list: %s" % extra[:5])
    out = {}
    kf = kind_f_names()
    for n in sorted(want):
        p = os.path.join(store_dir, n)
        if not os.path.exists(p):
            raise StoreError("store file %s is missing" % n)
        got = sha256_file(p)
        if got != man[n][4]:
            raise StoreError("store file %s: sha256 %s differs from the manifest's %s" % (n, got[:12], man[n][4][:12]))
        rows = read_file(p)
        if str(len(rows)) != man[n][2] or (rows[-1][0] if rows else "") != man[n][3] or man[n][1] != kind_of(n, kf):
            raise StoreError("store file %s: rows / last month / kind differ from the manifest" % n)
        out[n] = {r[0]: (float(r[1]), r[2], r[3], r[1]) for r in rows}
    return out


def verify(store_dir, prev_dir=None):
    """Manifest check, and with prev_dir the append-only check: every row of the earlier copy is still there unchanged
    (month, value text, source, added). -> dict (raises StoreError on failure)."""
    new = load(store_dir)
    out = {"files": len(new), "rows": sum(len(v) for v in new.values()), "manifest_sha256": manifest_sha(store_dir),
           "added_rows": 0}
    if prev_dir:
        old = load(prev_dir)
        for n, rows in old.items():
            for m, r in rows.items():
                if m not in new[n]:
                    raise StoreError("append-only check failed: %s %s disappeared" % (n, m))
                if new[n][m] != r:
                    raise StoreError("append-only check failed: %s %s changed" % (n, m))
        out["added_rows"] = out["rows"] - sum(len(v) for v in old.values())
    return out


def readme_text():
    return ("# Price store (data entry D4)\n\nAppend-only store of the monthly prices of the 78 Yahoo files the Global "
            "Macro Book reads (gm/CHANGES.md, data entry D4). Free public data (Yahoo Finance), kept so that months "
            "already used never change under the record. One file per symbol, rows month,value,source,added in month "
            "order; manifest.csv holds each file's sha256, row count and last month. Never force-pushed; a stored row "
            "is never changed or removed. Paper research only.\n")


# =====================================================================================================================
# item 3: seed
# =====================================================================================================================
def panel_read(raw_dir, name):
    """gm.panel.Y's own read of file `name` in a raw folder (research/ first, then the raw folder)."""
    from gm import panel as P
    p = os.path.join(raw_dir, "research", name)
    return P._csv(p if os.path.exists(p) else os.path.join(raw_dir, name), yahoo=True)


def seed(frozen_raw, store_dir, added):
    """Item 3: every month up to 2026-09 with a value as gm.panel.Y reads the frozen file, source 'frozen inputs'.
    Refuses to write over an existing store. -> {file: rows}."""
    if os.path.exists(os.path.join(store_dir, MANIFEST)):
        raise StoreError("a store already exists in %s (the seed is made once)" % store_dir)
    os.makedirs(store_dir, exist_ok=True)
    end = P_(HIST_END)
    counts = {}
    for n, where in scope():
        src = os.path.join(frozen_raw, "research", n) if where == "research" else os.path.join(frozen_raw, n)
        if not os.path.exists(src):
            raise StoreError("frozen input %s missing" % n)
        s = panel_read(frozen_raw, n)
        s = s[(s.index <= end) & s.notna()]
        texts = fmt_values(list(s.values))
        if any(float(t) != v for t, v in zip(texts, s.values)):
            raise StoreError("%s: a frozen value cannot be written so that it reads back the same" % n)
        rows = [[str(m), t, FROZEN, added] for (m, _v), t in zip(s.items(), texts)]
        write_file(os.path.join(store_dir, n), rows)
        counts[n] = len(rows)
    with open(os.path.join(store_dir, README), "w", encoding="utf-8") as f:
        f.write(readme_text())
    write_manifest(store_dir, counts)
    return counts


def seed_check(frozen_raw, store_dir, work_dir):
    """Seed check 1 (= test T1): through the store alone (no month after 2026-09), gm.panel.Y of each of the 78 files
    equals gm.panel.Y on the frozen file in every month up to 2026-09 (value or gap). -> (n files equal, [differences])."""
    from gm import panel as P
    st = load(store_dir)
    os.makedirs(work_dir, exist_ok=True)
    end = P_(HIST_END)
    bad, ok = [], 0
    for n, _w in scope():
        a = panel_read(frozen_raw, n)
        p = os.path.join(work_dir, n)
        with open(p, "w", encoding="utf-8") as f:
            f.write(rebuilt_text({P_(m): r[3] for m, r in st[n].items()}))
        b = P._csv(p, yahoo=True)
        a, b = a[a.index <= end], b[b.index <= end]
        same = (a.isna() == b.isna()).all() and (a[a.notna()] == b[b.notna()]).all()
        if same:
            ok += 1
        else:
            bad.append(n)
    return ok, bad


# =====================================================================================================================
# item 4: rebuild
# =====================================================================================================================
def rebuilt_text(vals):
    """vals {Period: value text} -> the rebuilt file 'date,value' with dates YYYY-MM-01, in month order."""
    lines = ["date,value"]
    for m in sorted(vals):
        lines.append("%s-01,%s" % (m, vals[m]))
    return "\n".join(lines) + "\n"


def last_nyse_day(days, p):
    from . import record as RC
    return RC.month_complete(days, p)


def daily_close_ok(daily, days, m):
    """Item 4 (c) (2): the month's last daily close, when it is dated on the month's last NYSE day (the ^GSPC dates) or
    one of the two NYSE days before it. -> (value or None, date or None, reason)."""
    lastd = last_nyse_day(days, m)
    if lastd is None:
        return None, None, "month not complete in the trading days"
    inside = daily.index[daily.index.to_period("M") == m]
    if not len(inside):
        return None, None, "no daily close in the month"
    near = pd.DatetimeIndex(days).normalize()
    near = near[(near.to_period("M") == m) & (near <= lastd)][-NEAR:]
    d = inside.max()
    if d not in near:
        return None, d, "last daily close %s is not on one of the month's last three trading days" % d.date()
    return float(daily.loc[d]), d, ""


def compose(name, kind, srows, fresh, daily, days):
    """One file. srows {'YYYY-MM': (value, source, added, text)}; fresh = gm.panel's read of the fresh Y file (Series by
    Period) or None; daily = daily closes (Series by Timestamp, gm.daily's reader) or None; days = the ^GSPC dates.
    -> dict: vals {Period: text} (the rebuilt file), new {Period: (value, source, text)} (months from 2026-10 the store
    does not hold, with their value), info."""
    first_new, hist_end = P_(NEW_FROM), P_(HIST_END)
    vals = {P_(m): r[3] for m, r in srows.items()}
    held = {P_(m) for m in srows}
    new, info = {}, {"kind": kind, "named": [], "bar_daily": [], "daily_for_missing_bar": []}
    fr = fresh[fresh.notna()] if fresh is not None else None
    if fr is not None and not len(fr):
        fr = None
    if kind == "F":
        dl = None
        if daily is not None and len(daily.dropna()):
            dl = daily.dropna()
            dl.index = pd.DatetimeIndex(dl.index).normalize()
            dl = dl[~dl.index.duplicated(keep="last")].sort_index()
        n_both, rate = 0, float("nan")
        mlast = None
        if dl is not None:
            mlast = dl.groupby(dl.index.to_period("M")).last()
            st = pd.Series({P_(m): r[0] for m, r in srows.items() if P_(m) <= hist_end}, dtype=float)
            both = st.index.intersection(mlast.index)
            n_both = len(both)
            if n_both:
                rate = float(((mlast.loc[both] - st.loc[both]).abs() <= MATCH_TOL * st.loc[both].abs()).mean())
        ok = n_both > 0 and rate >= MATCH_MIN
        info.update(n_both=n_both, rate=rate, daily_ok=ok, daily_file=dl is not None,
                    daily_last=dl.index.max() if dl is not None and len(dl) else None)   # read by D5 item 8 only
        if dl is None:
            info["named"].append("no daily file")
        elif not ok:
            info["named"].append("daily file matches the store in %s of %d months (needs 95%%): monthly bar used" % (
                "%.1f%%" % (100 * rate) if rate == rate else "n/a", n_both))
        months = set()
        if mlast is not None:
            months |= {m for m in mlast.index if m >= first_new}
        if fr is not None:
            months |= {m for m in fr.index if m >= first_new}
        for m in sorted(months - held):
            bar = float(fr[m]) if fr is not None and m in fr.index else None
            dv, why = None, ""
            if ok and m in mlast.index:
                dv, _d, why = daily_close_ok(dl, days, m)
            if dv is not None:
                t = fmt_value(dv)
                dv = float(t)
                new[m] = (dv, DAILY, t)
                if bar is not None and abs(dv - bar) > MATCH_TOL * abs(bar):
                    info["bar_daily"].append((str(m), dv, bar))
                if bar is None:
                    info["daily_for_missing_bar"].append(str(m))
            elif bar is not None:
                t = fmt_value(bar)
                new[m] = (float(t), BAR, t)
        if fr is None and dl is None:
            info["named"].append("fresh monthly file and daily file both missing: store months only")
        elif fr is None:
            info["named"].append("fresh monthly file missing or empty: daily closes only")
    else:
        info.update(k=None, anchor=None, k_range=None, warn=False)
        if fr is None:
            info["named"].append("fresh file missing or unreadable: store months only")
        else:
            last6 = sorted(held)[-K_WINDOW:]
            common = [m for m in last6 if m in fr.index]
            if not common:
                info["named"].append("no month of the store's last six is in the fresh file: no fresh month this run")
            else:
                a = max(common)
                k = srows[str(a)][0] / float(fr[a])
                ratios = [srows[str(m)][0] / float(fr[m]) for m in common]
                info.update(k=k, anchor=str(a), k_range=(min(ratios), max(ratios)),
                            warn=sym_class(name) in ("currency", "index") and abs(k - 1) > K_EPS)
                for m in sorted(x for x in fr.index if x >= first_new and x not in held):
                    t = fmt_value(float(fr[m]) * k)
                    new[m] = (float(t), BAR, t)
    for m, (v, s, t) in new.items():
        vals[m] = t
    info["new_months"] = [str(m) for m in sorted(new)]
    return {"vals": vals, "new": new, "info": info}


def _fresh_diff(srows, fresh):
    """Item 7: months up to 2026-09 the fresh download reads differently from the store -> (value where the store has
    none, none where the store has one, more than 0.5% away)."""
    end = P_(HIST_END)
    st = {P_(m): r[0] for m, r in srows.items() if P_(m) <= end}
    fr = {} if fresh is None else {m: float(v) for m, v in fresh.items() if m <= end and v == v}
    a = sum(1 for m in fr if m not in st)
    b = sum(1 for m in st if m not in fr)
    c = sum(1 for m in st if m in fr and abs(fr[m] - st[m]) > MATCH_TOL * abs(st[m]))
    return a, b, c


def rebuild(raw_dir, store_dir, fresh_dir, days, store=None):
    """Item 4 on a fetch folder: moves the fresh copies of the 78 files out of raw_dir into fresh_dir (sha256 kept), then
    writes each rebuilt file over every copy of its name (research/ and the raw folder; research/ when there was none)
    and reads it back through gm.panel's own reader (must equal what was meant to be written). -> dict."""
    from gm import panel as P
    from gm import daily as DL
    raw_dir, fresh_dir = os.path.abspath(raw_dir), os.path.abspath(fresh_dir)
    if fresh_dir == raw_dir or fresh_dir.startswith(raw_dir + os.sep):
        raise StoreError("the folder for the fresh files must be outside the raw folder")
    st = store if store is not None else load(store_dir)
    kf = kind_f_names()
    days = pd.DatetimeIndex(days).normalize()
    os.makedirs(os.path.join(fresh_dir, "research"), exist_ok=True)
    out = {"files": {}, "fresh_sha": {}, "rebuilt_sha": {}, "other_y": [], "daily_sha": {}}
    for n, _w in scope():
        locs = []
        for rel in (os.path.join("research", n), n):
            p = os.path.join(raw_dir, rel)
            if os.path.exists(p):
                dst = os.path.join(fresh_dir, rel)
                if os.path.exists(dst):
                    raise StoreError("%s already exists in the fresh folder" % rel)
                shutil.move(p, dst)
                out["fresh_sha"][rel] = sha256_file(dst)
                locs.append(rel)
        fresh, unread = None, False
        if locs:
            try:
                fresh = P._csv(os.path.join(fresh_dir, locs[0]), yahoo=True)
            except Exception:                                   # noqa: BLE001
                fresh, unread = None, True
        kind = kind_of(n, kf)
        daily = None
        if kind == "F":
            dp = os.path.join(raw_dir, "research", daily_name(n))
            if os.path.exists(dp):
                daily = DL._daily_csv(dp)
        c = compose(n, kind, st[n], fresh, daily, days)
        if unread:
            c["info"]["named"].insert(0, "fresh file unreadable")
        c["info"]["fresh_diff"] = _fresh_diff(st[n], fresh)
        c["info"]["fresh_locs"] = locs
        txt = rebuilt_text(c["vals"])
        targets = locs or [os.path.join("research", n)]
        for rel in targets:
            p = os.path.join(raw_dir, rel)
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(txt)
            back = P._csv(p, yahoo=True)
            want = pd.Series({m: float(t) for m, t in c["vals"].items()}, dtype=float).reindex(back.index)
            if not ((back.isna() == want.isna()).all() and (back[back.notna()] == want[want.notna()]).all()):
                raise StoreError("rebuilt file %s does not read back to the stored months and values" % rel)
            out["rebuilt_sha"][rel] = sha256_file(p)
        c["targets"] = targets
        out["files"][n] = c
    names = set(scope_names())
    for rel_dir in ("research", ""):
        d = os.path.join(raw_dir, rel_dir)
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.startswith("Y_") and f.endswith(".csv") and f not in names:
                    out["other_y"].append(os.path.join(rel_dir, f) if rel_dir else f)
                if f.startswith("D_") and f.endswith(".csv"):
                    rel = os.path.join(rel_dir, f) if rel_dir else f
                    out["daily_sha"][rel] = sha256_file(os.path.join(d, f))
    return out


# =====================================================================================================================
# item 5: settled months, the append plan, the invariant
# =====================================================================================================================
def settled(m, days, today):
    """Item 5: month m is settled when (1) record.month_complete gives its last NYSE day, (2) the ^GSPC dates include the
    first NYSE day after it and (3) the run's UTC date is at least two calendar days after it. -> (bool, reason)."""
    m = P_(m)
    days = pd.DatetimeIndex(days).normalize()
    lastd = last_nyse_day(days, m)
    if lastd is None:
        return False, "month not complete in the trading days"
    if not (days > lastd).any():
        return False, "the first trading day after %s is not in the data yet" % lastd.date()
    if pd.Timestamp(today).normalize() < lastd + pd.Timedelta(days=SETTLE_DAYS):
        return False, "fewer than two calendar days since its last trading day %s" % lastd.date()
    return True, ""


def decide(decision_month, R, days, pos, today_cur, run_date):
    """Item 5: the decision month is never an unsettled month. decision_month = live.decision_month. -> (decision month
    or None, the too-fresh month it stepped back from or None)."""
    dm = decision_month(R, days, pos, today_cur)
    fresh = None
    while dm is not None and not settled(dm, days, run_date)[0]:
        fresh = fresh or dm
        dm = decision_month(R, days, pos, dm.to_timestamp())
    return dm, fresh


def fills_by_name(fills):
    """D3 fills {symbol: Series} -> {file name: {Period: value}}."""
    out = {}
    for sym, s in (fills or {}).items():
        out.setdefault(fname(sym), {}).update({P_(m): float(v) for m, v in s.items() if v == v})
    return out


def latest_settled(days, today):
    days = pd.DatetimeIndex(days).normalize()
    if not len(days):
        return None
    m, best = P_(NEW_FROM), None
    while m <= days.max().to_period("M"):
        if settled(m, days, today)[0]:
            best = m
        m += 1
    return best


def append_plan(store, rb, fills, days, today, added, d5=False, waiting=None):
    """Item 5: every settled month from 2026-10 that the store does not hold, with its value from 4 (c) and its source;
    a value D3 filled into a settled month with source 'daily close (D3)'. -> (rows [file, month, value text, source,
    added], open {file: [settled months from 2026-10 still without a value]}).
    d5 (data entry D5 item 8, only with --d5): a kind F month whose value comes from its daily file (source 'daily
    close' or 'daily close (D3)') is appended only when that daily file holds a date on or after the first NYSE day of
    the next month; otherwise it is left out and named in `waiting` {file: [months]} (used in the run, not stored)."""
    fb = fills_by_name(fills)
    kf = kind_f_names() if d5 else set()
    rows, opened = [], {}
    last = latest_settled(days, today)
    for n in sorted(rb["files"]):
        c = rb["files"][n]
        held = set(store[n])
        cand = {m: (t, s) for m, (v, s, t) in c["new"].items()}
        for m, v in fb.get(n, {}).items():
            if m not in cand and str(m) not in held:
                cand[m] = (fmt_value(v), D3)          # a D3 fill comes from a daily file (6 decimals): text = value
        for m in sorted(cand):
            if str(m) in held or not settled(m, days, today)[0]:
                continue
            if d5 and n in kf and cand[m][1] in (DAILY, D3):
                f1 = _first_day(days, m + 1)
                dlast = c["info"].get("daily_last")
                if f1 is None or dlast is None or pd.Timestamp(dlast).normalize() < f1:
                    if waiting is not None:
                        waiting.setdefault(n, []).append(str(m))
                    continue
            rows.append([n, str(m), cand[m][0], cand[m][1], added])
        if last is not None:
            m = P_(NEW_FROM)
            while m <= last:
                if str(m) not in held and m not in cand and settled(m, days, today)[0]:
                    opened.setdefault(n, []).append(str(m))
                m += 1
    return rows, opened


def after_append(store, rows):
    """The store as it will be after the rows are appended (in memory). Refuses a row for a month already held."""
    new = {n: dict(v) for n, v in store.items()}
    for n, m, t, s, a in rows:
        if n not in new:
            raise StoreError("append: %s is not one of the 78 files" % n)
        if m in new[n]:
            raise StoreError("append: %s %s is already stored (a stored value is never changed)" % (n, m))
        if s not in SOURCES[1:]:
            raise StoreError("append: source %r is not allowed for an appended month" % s)
        new[n][m] = (float(t), s, a, t)
    return new


def used_values(rb, fills):
    """{file: {Period: value}} of every month from 2026-10 the run used (rebuilt files + D3 fills)."""
    out = {}
    for n, c in rb["files"].items():
        u = {m: float(t) for m, t in c["vals"].items() if m >= P_(NEW_FROM)}
        out[n] = u
    for n, d in fills_by_name(fills).items():
        if n in out:
            for m, v in d.items():
                out[n].setdefault(m, v)
    return out


def _first_day(days, m):
    days = pd.DatetimeIndex(days).normalize()
    inside = days[days.to_period("M") == P_(m)]
    return inside.min() if len(inside) else None


def invariant(store_after, used, official_months, days, today, skip=None):
    """Item 5 INVARIANT: every price of a settled month behind a row recorded 'official' in this run is in the store. A
    row of earning month t rests on the prices of t - 1 and t; checked for all 78 files. -> list of violations.
    skip (data entry D5 item 8, only with --d5): (file, month) pairs left out of the store on purpose (their daily
    source is early, so D5 holds every line that held the market)."""
    if not official_months:
        return []
    top = max(P_(m) for m in official_months)
    bad = []
    for n, u in used.items():
        for m, v in u.items():
            if m < P_(NEW_FROM) or m > top or not settled(m, days, today)[0]:
                continue
            if skip and (n, str(m)) in skip:
                continue
            r = store_after.get(n, {}).get(str(m))
            if r is None or r[0] != v:
                bad.append("%s %s" % (n, m))
    return bad


def write_list(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(_rows_text(rows, ("file",) + HEADER))


def read_list(path):
    with open(path, newline="", encoding="utf-8") as f:
        rd = list(csv.reader(f))
    if not rd or tuple(rd[0]) != ("file",) + HEADER:
        raise StoreError("the append list's header is not file,%s" % ",".join(HEADER))
    return [list(r) for r in rd[1:] if r]


def apply_append(store_dir, rows):
    """Adds the rows to the store files (month order), rewrites the manifest, checks append-only against the state
    before. -> verify() dict."""
    before = load(store_dir)
    new = after_append(before, rows)
    touched = sorted({r[0] for r in rows})
    for n in touched:
        write_file(os.path.join(store_dir, n), [[m, r[3], r[1], r[2]] for m, r in sorted(new[n].items())])
    write_manifest(store_dir, new)
    got = load(store_dir)
    for n, rr in before.items():
        for m, r in rr.items():
            if got[n].get(m) != r:
                raise StoreError("append-only check failed after writing: %s %s" % (n, m))
    if sum(len(v) for v in got.values()) != sum(len(v) for v in before.values()) + len(rows):
        raise StoreError("append: row count after writing is not the count before plus the rows added")
    return verify(store_dir)


# =====================================================================================================================
# push (item 5 push order)
# =====================================================================================================================
def _git(store_dir, *a, check=True):
    r = subprocess.run(["git", "-C", store_dir] + list(a), capture_output=True, text=True)
    if check and r.returncode != 0:
        raise StoreError("git %s failed: %s" % (" ".join(a[:2]), (r.stderr or r.stdout).strip()[:200]))
    return r


def push(store_dir, expected_head, branch="gm-price-store", remote="origin", message="price store", tries=3):
    """Commit and push the store (never forced) only when the remote branch head is still `expected_head` (the head read
    at the start of the run). -> (ok, text, commit now at the branch head)."""
    r = _git(store_dir, "ls-remote", remote, "refs/heads/" + branch, check=False)
    head = r.stdout.split()[0] if r.returncode == 0 and r.stdout.strip() else None
    if head != expected_head:
        return False, "the store branch head is %s, not the one read at the start (%s): nothing pushed" % (
            (head or "unreadable")[:12], (expected_head or "none")[:12]), head
    _git(store_dir, "add", "-A")
    if _git(store_dir, "diff", "--cached", "--quiet", check=False).returncode == 0:
        return True, "store unchanged: nothing to push", head
    _git(store_dir, "-c", "user.name=gm-live-bot", "-c", "user.email=gm-live-bot@users.noreply.github.com",
         "commit", "-q", "-m", message)
    local = _git(store_dir, "rev-parse", "HEAD").stdout.strip()
    for _i in range(tries):
        if _git(store_dir, "push", "-q", remote, "HEAD:refs/heads/" + branch, check=False).returncode == 0:
            break
    r = _git(store_dir, "ls-remote", remote, "refs/heads/" + branch, check=False)
    now = r.stdout.split()[0] if r.returncode == 0 and r.stdout.strip() else None
    if now != local:
        return False, "push of the store failed (branch head %s, local %s)" % ((now or "unreadable")[:12], local[:12]), now
    return True, "store pushed: %s" % local, local


def head_of(store_dir):
    r = subprocess.run(["git", "-C", store_dir, "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "not a git checkout"


# =====================================================================================================================
# item 7 and item 12: what a run prints
# =====================================================================================================================
def report_lines(rb, plan, opened, store_commit, man_sha, d5_waiting=None, running_count=RUNNING_COUNT):
    """Item 12 and the per-symbol parts of item 7 and of the first run's list (referee section 6)."""
    L = ["## Price store (data entry D4, %s)" % VERSION,
         "store commit read: %s | manifest sha256 %s" % (store_commit, man_sha),
         "months up to %s from the store only; later months: kind F (16 front futures) from the daily file's last close "
         "of the month, else the monthly bar; kind B (62) from the monthly bar x k" % HIST_END]
    by = {}
    for r in plan:
        by.setdefault(r[0], []).append(r)
    L.append("values to store this run (settled months the store does not hold): %d" % len(plan))
    for n in sorted(by):
        c = rb["files"][n]["info"]
        k = c.get("k")
        L.append("  %s: %s%s" % (n, ", ".join("%s %s (%s)" % (r[1], r[2], r[3]) for r in by[n]),
                                 (" | k %.8f" % k) if k is not None and abs(k - 1) > K_EPS else ""))
    L.append("k (kind B, where |k - 1| > %g; range of store / fresh over the common months of the six-month window):" %
             K_EPS)
    nk = 0
    for n in sorted(rb["files"]):
        c = rb["files"][n]["info"]
        if c["kind"] == "B" and c.get("k") is not None and abs(c["k"] - 1) > K_EPS:
            nk += 1
            L.append("  %s k %.8f at %s, range %.8f..%.8f%s" % (n, c["k"], c["anchor"], c["k_range"][0],
                                                                c["k_range"][1],
                                                                " | WARNING: %s is not adjusted, k should be 1" %
                                                                article(sym_class(n)) if c["warn"] else ""))
    if not nk:
        L.append("  none")
    L.append("kind F daily files (match with the store up to %s, needs 95%% within 0.5%%):" % HIST_END)
    for n in sorted(rb["files"]):
        c = rb["files"][n]["info"]
        if c["kind"] == "F":
            L.append("  %s %s over %d months -> %s | new months %s%s%s" % (
                n, "%.1f%%" % (100 * c["rate"]) if c["rate"] == c["rate"] else "n/a", c["n_both"],
                "daily close used" if c["daily_ok"] else "monthly bar used", ",".join(c["new_months"]) or "none",
                ("; daily close where the bar is missing: " + ",".join(c["daily_for_missing_bar"]))
                if c["daily_for_missing_bar"] else "",
                ("; daily close and bar differ by more than 0.5%: " + ", ".join(
                    "%s %.6g vs %.6g" % x for x in c["bar_daily"])) if c["bar_daily"] else ""))
    named = [(n, rb["files"][n]["info"]["named"]) for n in sorted(rb["files"]) if rb["files"][n]["info"]["named"]]
    L.append("files named (no fresh month, missing or unreadable fresh file): %s" % (
        "; ".join("%s: %s" % (n, ", ".join(x)) for n, x in named) or "none"))
    L.append("settled months still without a value (open; stored by the first later run that has one): %s" % (
        "; ".join("%s %s" % (n, ",".join(v)) for n, v in sorted(opened.items())) or "none"))
    if d5_waiting is not None:
        L.append("kind F months used in this run but not stored until their daily file reaches the next month's first "
                 "trading day (open; data entry D5 item 8): %s" % ("; ".join("%s %s" % (n, ",".join(v)) for n, v in
                                                                             sorted(d5_waiting.items())) or "none"))
    L.append("fresh download against the store, months up to %s (value where the store has none / none where the store "
             "has one / more than 0.5%% away):" % HIST_END)
    diff = [(n, rb["files"][n]["info"]["fresh_diff"]) for n in sorted(rb["files"])]
    L += ["  %s %d / %d / %d" % (n, a, b, c) for n, (a, b, c) in diff if a or b or c] or ["  none"]
    L.append("Y files not among the 78, read as fetched (%d): %s" % (len(rb["other_y"]), ", ".join(rb["other_y"])
                                                                     or "none"))
    L.append("sha256 of the fresh Y files (moved out of the raw folder):")
    L += ["  %s %s" % (k, v) for k, v in sorted(rb["fresh_sha"].items())]
    L.append("sha256 of the daily D files (read as fetched):")
    L += ["  %s %s" % (k, v) for k, v in sorted(rb["daily_sha"].items())]
    L.append("sha256 of the rebuilt files:")
    L += ["  %s %s" % (k, v) for k, v in sorted(rb["rebuilt_sha"].items())]
    L.append("next months that start on a Sunday (a missing monthly futures bar is expected there): %s" %
             ", ".join(SUNDAY_NEXT))
    L.append("running count of rule changes made after a result: %d" % running_count)   # D5 item 13: 12 with --d5
    return L


# =====================================================================================================================
# command line
# =====================================================================================================================
def _days_from(raw_dir):
    from gm import daily as DL
    s = DL._daily_csv(os.path.join(raw_dir, "research", "D__GSPC.csv"))
    d = pd.DatetimeIndex(s.dropna().index).normalize().unique().sort_values()
    return d[d.dayofweek < 5]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m tools.gm_live.store")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("seed")
    a.add_argument("frozen_raw")
    a.add_argument("store")
    a.add_argument("--added", default=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d") + " seed")
    a = sub.add_parser("verify")
    a.add_argument("store")
    a.add_argument("--prev", default=None)
    a = sub.add_parser("rebuild")
    a.add_argument("raw")
    a.add_argument("store")
    a.add_argument("fresh")
    a.add_argument("--today", default=None)
    a = sub.add_parser("append")
    a.add_argument("store")
    a.add_argument("list")
    a = sub.add_parser("push")
    a.add_argument("store")
    a.add_argument("--expected-head", required=True)
    a.add_argument("--branch", default="gm-price-store")
    a.add_argument("--remote", default="origin")
    a.add_argument("--message", default="price store (data entry D4)")
    a = sub.add_parser("manifest-sha")
    a.add_argument("store")
    x = ap.parse_args(argv)
    try:
        if x.cmd == "seed":
            c = seed(x.frozen_raw, x.store, x.added)
            import tempfile
            ok, bad = seed_check(x.frozen_raw, x.store, tempfile.mkdtemp(prefix="d4_seed_check_"))
            print("%s seed: %d files, %d rows; seed check 1 (gm.panel.Y through the store = on the frozen file, every "
                  "month up to %s): %d of %d equal%s | manifest sha256 %s" % (
                      VERSION, len(c), sum(c.values()), HIST_END, ok, len(c), (" DIFFER: %s" % bad) if bad else "",
                      manifest_sha(x.store)))
            return 0 if not bad else 1
        if x.cmd == "verify":
            v = verify(x.store, x.prev)
            print("%s verify: %d files, %d rows, manifest sha256 %s%s: OK" % (
                VERSION, v["files"], v["rows"], v["manifest_sha256"],
                (", %d rows added since the earlier copy, none changed or removed" % v["added_rows"]) if x.prev else ""))
            return 0
        if x.cmd == "rebuild":
            today = pd.Timestamp(x.today) if x.today else pd.Timestamp(dt.datetime.now(dt.timezone.utc).date())
            days = _days_from(x.raw)
            st = load(x.store)
            rb = rebuild(x.raw, x.store, x.fresh, days, st)
            plan, opened = append_plan(st, rb, {}, days, today, "%s rebuild" % today.date())
            print("\n".join(report_lines(rb, plan, opened, head_of(x.store), manifest_sha(x.store))))
            return 0
        if x.cmd == "append":
            rows = read_list(x.list)
            if not rows:
                print("%s append: no row to add; store unchanged" % VERSION)
                return 0
            v = apply_append(x.store, rows)
            print("%s append: %d rows added; %d files, %d rows; manifest sha256 %s" % (
                VERSION, len(rows), v["files"], v["rows"], v["manifest_sha256"]))
            return 0
        if x.cmd == "push":
            ok, txt, head = push(x.store, x.expected_head, x.branch, x.remote, x.message)
            print("%s push: %s" % (VERSION, txt))
            print("store commit written: %s" % (head if ok else "none"))
            return 0 if ok else 1
        if x.cmd == "manifest-sha":
            print(manifest_sha(x.store))
            return 0
    except StoreError as e:
        print("ERROR (price store): %s" % e)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
