"""site_export: the DESCRIPTIVE export of the frozen books' monthly net returns for the password site (gm/CHANGES.md
"Site export (descriptive, after the spent holdout)", registered 2026-12-01 BEFORE this code). Runs on the user's PC
only (the A1 panel exists there), job tools/bbgq/jobs/gm_site_export_v1.py; tested in the cloud on synthetic panels only.

The one-time holdout ran 2026-11-29 and is SPENT. This module opens the 2010-12-31 seal through ONE path, SiteUnlock, a
subclass of holdout.Unlock that exists only when the freeze record is the registered one AND the holdout's one-time
marker EXISTS with the registered report lines (the opposite of holdout.Unlock, which refuses once the marker exists).
It never writes or removes a marker. gm/seal.py, gm_engine, a1_panel, card_inputs, b2_batch, diag_a2 and holdout.py are
unchanged and stay sealed for every other caller.

  SiteUnlock(freeze_path, work, out)    the logged unlock (FreezeMismatch / MarkerMissing / MarkerMismatch)
  cash(M, tok)                          the panel's US cash rate (gm.panel.build's rf), unsealed
  pods_sealed / pods_open               each pod alone (one-part equal-risk book, k = 1): sealed design / holdout panel
  card_markets(inp, rules)              the markets the four card rules hold (vendor gate)
  assemble(design, holdout, spx, cash, E)   the spliced frame, months 1975-01..E, columns COLS
  series_lines(df) / parse_lines(lines)     'SERIES|yyyy-mm|period|...' lines (8 decimals) and back
  export_equal(df, parsed)              parsed export = source (tolerance 5e-9, same missing pattern)
  holdout_lines(px, res)                the holdout report lines recomputed FROM THE PARSED EXPORT (book, BASE, pods,
                                        cards; every other field of res from the run) -> must equal the report
  design_checks(px, a2_lines, b2_lines, card_index)   A2 BOOK / POD / P4 and B2 card POD lines from the parsed export
  vendor_gate(a1, markets)              no A1 (Bloomberg) extension cell in eq_us_spx or in a card rule's markets
Nothing here prints; the job prints.
"""
import contextlib
import hashlib
import io
import os

import numpy as np
import pandas as pd

import holdout as HO

VERSION = "site_export-1.0.0"
REPORT_LINES_SHA = "4f6e71dc86d6ceb045ce07f2677b20c91e40d983f9f2e01988e3d2cf0e57a612"   # gm_holdout_v1 report lines
REPORT_LINES_N = 101
E_REG = pd.Period("2026-09", "M")
START = pd.Period("1975-01", "M")
DESIGN_END = pd.Period("2010-12", "M")
COLS = ("book", "base", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5", "spx", "cash")
CARD_COL = {"card 2 R1": "c2r1", "card 3 R2": "c3r2", "card 4 R1": "c4r1", "card 4 R5": "c4r5"}
PODS = HO.PODS
TOL = 5e-9                 # half a unit of the 8th decimal (+1e-12 float representation in export_equal)
FMT = "%.8f"
HEADER = "SERIES HEADER|month|period|" + "|".join(COLS)


class SiteLocked(RuntimeError):
    """A site-export data path was called without SiteUnlock, or a marker write was attempted."""


class MarkerMissing(RuntimeError):
    pass


class MarkerMismatch(RuntimeError):
    pass


def _quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


def read_marker(path):
    """-> (header line, body lines) of the holdout's marker file."""
    with open(path, encoding="utf-8") as f:
        L = f.read().splitlines()
    return (L[0] if L else ""), L[1:]


def report_block(path):
    """The holdout report file's result lines: from '--- HOLDOUT RUN' through the 'TRIAL ROW' line."""
    with open(path, encoding="utf-8", errors="replace") as f:
        L = f.read().splitlines()
    i = [k for k, x in enumerate(L) if x.startswith("--- HOLDOUT RUN")]
    j = [k for k, x in enumerate(L) if x.startswith("TRIAL ROW")]
    if len(i) != 1 or len(j) != 1 or j[0] < i[0]:
        return []
    return L[i[0]:j[0] + 1]


class SiteUnlock(HO.Unlock):
    """The site export's unlock (entry item 3). Requires the registered freeze record AND the holdout's marker with the
    registered report lines; never writes a marker. A subclass of holdout.Unlock, so holdout.build / run /
    card_inputs_open / card_view accept it; holdout.Unlock itself still refuses once the marker exists."""

    def __init__(self, freeze_path, work, out=print):            # noqa: super().__init__ is NOT called (it refuses)
        import json
        if not os.path.exists(freeze_path):
            raise HO.FreezeMismatch("freeze record not found")
        got = HO.file_sha(freeze_path)
        if got != HO.FREEZE_SHA:
            raise HO.FreezeMismatch("freeze record sha256 %s is not the registered %s" % (got[:16], HO.FREEZE_SHA[:16]))
        mp = HO.marker_path(work)
        if not os.path.exists(mp):
            raise MarkerMissing("the holdout has not been run (no marker %s): nothing to export" % os.path.basename(mp))
        head, body = read_marker(mp)
        if ("report lines sha256 %s" % REPORT_LINES_SHA) not in head or HO.lines_sha(body) != REPORT_LINES_SHA or \
                len(body) != REPORT_LINES_N:
            raise MarkerMismatch("the marker does not hold the registered holdout report lines")
        with open(freeze_path, encoding="utf-8") as f:
            self.freeze = json.load(f)
        self.freeze_sha = got
        self.work = work
        self.marker = mp
        self.marked = True
        self.body = body
        out("SITE EXPORT UNLOCK | %s | freeze sha256 %s = registered | marker %s present (holdout spent) | report lines "
            "sha256 %s = registered (%d lines) | the 2010-12-31 seal is opened for this descriptive export only "
            "(gm/seal.py, holdout.py and every other caller unchanged)" % (
                VERSION, got[:16], os.path.basename(mp), REPORT_LINES_SHA[:16], len(body)))

    def mark(self, *a, **k):
        raise SiteLocked("the site export never writes a marker")


def _need(tok):
    if not isinstance(tok, SiteUnlock) or tok.freeze_sha != HO.FREEZE_SHA:
        raise SiteLocked("site export data path called without SiteUnlock")


# =====================================================================================================================
# series
# =====================================================================================================================
def cash(M, tok):
    """The US cash rate of the panel (gm.panel.build's 4th value: Ken French RF, then FRED TB3MS / 1200), unsealed."""
    _need(tok)
    out = _quiet(M["P"].build)
    rf = out[3]
    rf = pd.Series(rf, dtype=float)
    rf.index = pd.PeriodIndex(rf.index, freq="M")
    return rf


def pods_sealed(R, D, S, days, cfg):
    import diag_a2 as DG
    return {p: DG.pod_book(R, D, S, days, cfg, [(p, "*", "*")])["net"] for p in PODS}


def pods_open(h, cfg, tok):
    _need(tok)
    return {p: HO.run(h, cfg, tok, parts={"alone": [(p, "*", "*")]})["net"] for p in PODS}


def card_markets(inp, rules):
    """{rule: set of markets with a non-zero position} for the four cards (card 4 R1 trades the S&P 500 daily)."""
    import b2_batch as B2
    out = {}
    for n in HO.CARDS:
        if n == "card 4 R1":
            out[n] = {"eq_us_spx"}
            continue
        r = _quiet(B2.rule_run, rules[n], inp)
        pos = r["pos"]
        out[n] = {c for c in pos.columns if pos[c].fillna(0).ne(0).any()}
    return out


def vendor_gate(a1, markets):
    """-> list of problems: eq_us_spx with an A1 extension cell; a card market with an A1 extension cell."""
    ext = {m for (_k, m) in a1["added"]}
    bad = []
    if "eq_us_spx" in ext:
        bad.append("eq_us_spx has an A1 extension cell")
    for n, ms in markets.items():
        hit = sorted(ms & ext)
        if hit:
            bad.append("%s holds a market with an A1 extension cell (%d)" % (n, len(hit)))
    return bad


def period_of(p, E):
    p = pd.Period(p, "M")
    if p <= DESIGN_END:
        return "design"
    if p <= pd.Period(E, "M"):
        return "holdout"
    return "live"


def _m(x):
    x = pd.Series(x, dtype=float) if not isinstance(x, pd.Series) else x.astype(float)
    if not isinstance(x.index, pd.PeriodIndex):
        x.index = pd.PeriodIndex(x.index, freq="M")
    return x[~x.index.duplicated(keep="last")]


def assemble(design, holdout, spx, cash_, E):
    """design / holdout: {column: monthly series} (sealed design runs / unsealed holdout runs). Design rows take the
    design series (<= 2010-12), holdout rows the holdout series (2011-01..E); spx and cash are one series each.
    -> DataFrame indexed by month 1975-01..E with the columns COLS."""
    E = pd.Period(E, "M")
    idx = pd.period_range(START, E, freq="M")
    df = pd.DataFrame(index=idx, columns=list(COLS), dtype=float)
    dmask = idx <= DESIGN_END
    for c in COLS:
        if c in ("spx", "cash"):
            src = _m(spx if c == "spx" else cash_)
            df[c] = src.reindex(idx).values
            continue
        a = _m(design[c]).reindex(idx)
        b = _m(holdout[c]).reindex(idx)
        df[c] = np.where(dmask, a.values, b.values)
    return df


def series_lines(df, E):
    out = []
    for p, row in df.iterrows():
        vals = ["" if (v is None or v != v) else (FMT % v) for v in row.values]
        out.append("SERIES|%s|%s|%s" % (p, period_of(p, E), "|".join(vals)))
    return out


def lines_sha(lines):
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def parse_lines(lines):
    """'SERIES|...' lines -> (DataFrame of floats indexed by month, list of period labels)."""
    rows, idx, per = [], [], []
    for x in lines:
        if not x.startswith("SERIES|"):
            continue
        p = x.split("|")
        if len(p) != 3 + len(COLS):
            raise ValueError("SERIES line with %d fields" % len(p))
        idx.append(pd.Period(p[1], "M"))
        per.append(p[2])
        rows.append([float(v) if v != "" else np.nan for v in p[3:]])
    return pd.DataFrame(rows, index=pd.PeriodIndex(idx, freq="M"), columns=list(COLS)), per


def export_equal(df, px):
    """-> (ok, cells, max abs diff, missing-pattern mismatches) of the parsed export px against the source df."""
    if list(df.index) != list(px.index) or list(df.columns) != list(px.columns):
        return False, 0, float("inf"), -1
    x, y = df.to_numpy(dtype=float), px.to_numpy(dtype=float)
    na, nb = np.isnan(x), np.isnan(y)
    d = np.where(~na & ~nb, np.abs(x - y), 0.0)
    mx = float(d.max()) if d.size else 0.0
    nm = int((na != nb).sum())
    return (mx <= TOL + 1e-12 and nm == 0), int((~na).sum()), mx, nm


# =====================================================================================================================
# gates from the parsed export
# =====================================================================================================================
def holdout_lines(px, res):
    """The holdout report lines (holdout.report + TRIAL ROW) with every book / BASE / pod / card field recomputed from
    the PARSED export px; every other field (D5, P4, flags, expected Sharpe, the other book variants, held months)
    from the run's res. Equal to the report file only if the export carries the holdout's series."""
    import json
    from gm import config as CF
    E = res["window"]["E"]
    a, b = "2011-01", str(E)
    W = lambda x: HO.cut(x, a, b)  # noqa: E731
    spx = px["spx"]
    r = dict(res)
    r["crit"] = HO.criteria(W(px["book"]), spx)
    r["base_crit"] = HO.criteria(W(px["base"]), spx)
    r["variants"] = [(lab, (r["base_crit"] if lab == "BASE gm-1.2.4 k = 1" else c)) for lab, c in res["variants"]]
    r["book_eras"] = HO.eras_of(W(px["book"]), E)
    r["pods"] = {}
    for p in PODS:
        x = W(px[p]).dropna()
        r["pods"][p] = {"all": HO.stat_block(x), "eras": HO.eras_of(x, E)}
    r["cards"] = {}
    for n in HO.CARDS:
        x = W(px[CARD_COL[n]]).dropna()
        r["cards"][n] = {"all": HO.stat_block(x), "eras": HO.eras_of(x, E), "held": res["cards"][n]["held"]}
    L = HO.report(r)
    L.append("TRIAL ROW " + json.dumps(HO.trial_row(r, CF.ENGINE_VERSION), sort_keys=True))
    return L


def first_diff(a, b):
    """-> index of the first differing line (or the shorter length), None when equal."""
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return None if len(a) == len(b) else min(len(a), len(b))


def design_checks(px, a2_lines, b2_lines, card_index):
    """Design-month statistics from the parsed export against the A2 and B2 report lines. card_index: {rule: the
    sealed B2 net's month index}. -> list of (label, ok)."""
    import a2_batch as A2
    import b2_batch as B2
    have_a2 = set(x.strip() for x in a2_lines)
    D = px.loc[px.index <= DESIGN_END]
    out = []
    for era, a, b in A2.ERAS:
        s = A2.bstats(D["book"], a, b)
        ln = ("BOOK | incumbent | k1 | costs x1 | %s | %d | %.3f | %.2f | %.2f | %.1f | %.2f | %.2f" % (
            era, s["n"], s["sr"], s["mean"] * 100, s["vol"] * 100, s["maxdd"] * 100, s["skew"], s["lo"])) if s else ""
        out.append(("A2 BOOK incumbent k1 costs x1 %s" % era, ln in have_a2))
    for p in ("trend", "econ", "carry", "value"):
        ln = "POD | incumbent | %s | %s" % (p, " | ".join(A2.fmt_sr(D[p], a, b) for _e, a, b in A2.ERAS))
        out.append(("A2 POD incumbent %s" % p, ln in have_a2))
    w = A2.p4(D["book"], D["spx"])
    ln = "P4 | incumbent | book %s | specific %s" % (A2.fmt_sr(D["book"], A2.P4_FROM, A2.WIN[1]),
                                                     A2.fmt_sr(w, A2.P4_FROM, A2.WIN[1]))
    out.append(("A2 P4 incumbent", ln in have_a2))
    for n in HO.CARDS:
        ref = [x.strip() for x in b2_lines if x.startswith("POD | %s |" % n)]
        x = D[CARD_COL[n]].reindex(pd.PeriodIndex(card_index[n], freq="M"))
        got = []
        _quiet(B2._stat_line, "POD | %s" % n, x, got.append)
        ok = len(ref) == 1 and len(got) == 1 and "| months" in got[0] and \
            ref[0][ref[0].index("| months"):] == got[0][got[0].index("| months"):]
        out.append(("B2 POD %s" % n, ok))
    return out
