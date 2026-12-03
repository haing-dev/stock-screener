"""site_export2: the DESCRIPTIVE positions export of the A2-final book for the site v2 (gm/CHANGES.md "Site v2: white
paper, macro context, positions export", item 4, registered 2026-12-03 BEFORE this code, commit 3563ad1). Runs on the
user's PC only (the A1 panel exists there), job tools/bbgq/jobs/gm_site_export_v2.py; tested in the cloud on mock panels
only (tests/site_export2_smoke.py). No rule, label, verdict, config or engine change; nothing here prints.

The holdout is SPENT. Export2Unlock is a subclass of site_export.SiteUnlock (so of holdout.Unlock): the registered freeze
record AND the one-time marker with the registered report lines (checked by SiteUnlock's own constructor, imported, not
copied); it never writes or removes a marker. gm/seal.py, holdout.py, site_export.py, repairs.py and every other caller
are unchanged.

Per month t (1975-01..E), from the A2-final book as run at k = 1 (design months: the sealed run diag_a2.as_run; holdout
months: holdout.run unsealed; the same splice as series.csv):
  exposures   class x part: sum over the class's markets of fam_pos_part(t) x vol(t) (gm.book's fam_pos = family
              positions after the book scaler and the caps' common shrink, the quantities of repairs.py R17; econ_* keys
              -> econ), and class totals sum of pos(t) x vol(t) (the book's positions after the caps: the difference
              to the four parts is the caps leftover). pos(t) = the position SET at month-end t (decision month t).
  top six     the six markets with the largest |pos(t) x vol(t)|, signed (ties: market key).
  returns     earned in month t by the positions set at month-end t-1 (k = 1 R_earn): by class sum over the class of
              pos(t-1) x R_earn(t) (classes add to the engine's gross); by part repairs.decompose's contributions; caps =
              gross - parts; costs = gross - net (parts + caps - costs = net).
Classes: eq (eq_*), bd (bd_* and st_*), fx (fx_*), cm (cm_*); any other market (sp_*) must hold no position (gate).
No per-market return or contribution is formed for output.

  Export2Unlock(freeze_path, work, out)  the logged unlock (FreezeMismatch / MarkerMissing / MarkerMismatch)
  run_open(h, cfg, tok)                  holdout.run (k = 1, net, costs x1) with the token
  book_reference()                       the 621 book values of gm/site_data/series.csv (BOOK_REF, sha pinned)
  structure_problems(bk, cfg)            class / part / sp_* / missing-vol gate
  month_frame(bk, dc)                    the per-month quantities of one run (DataFrame, unrounded, + top list)
  splice(fd, fh)                         design rows from the sealed run, holdout rows from the unsealed run
  identity_checks(fr)                    classes = gross, parts + caps - costs = net (per month)
  book_gate(net, ref)                    the spliced net = series.csv's book column
  pos_lines(fr, E) / parse_lines(lines) / lines_sha(lines) / export_equal(fr, parsed)
"""
import hashlib

import numpy as np
import pandas as pd

import holdout as HO
import repairs as RP
import site_export as SE

VERSION = "site_export2-1.0.0"
START = pd.Period("1975-01", "M")
DESIGN_END = pd.Period("2010-12", "M")
E_REG = pd.Period("2026-09", "M")
N_MONTHS, N_DESIGN, N_HOLDOUT = 621, 432, 189       # 1975-01..2026-09
CLASSES = (("eq", ("eq_",)), ("bd", ("bd_", "st_")), ("fx", ("fx_",)), ("cm", ("cm_",)))
OTHER = ("sp_",)                        # must hold nothing in the book
PARTS = ("trend", "carry", "value", "econ")
EXPO = tuple("%s_%s" % (c, p) for c, _pre in CLASSES for p in PARTS)
TOTALS = tuple("%s_net" % c for c, _pre in CLASSES)
TOPS = tuple("top%d" % i for i in range(1, 7))
CCON = tuple("c_%s" % c for c, _pre in CLASSES)
PCON = tuple("p_%s" % p for p in PARTS)
FIELDS = EXPO + TOTALS + TOPS + CCON + PCON + ("caps", "costs")
NUM4 = EXPO + TOTALS
NUM6 = CCON + PCON + ("caps", "costs")
TIMING = ("timing: exposures and top markets on line t = positions SET at the close of month-end t (decision month t), "
          "traded at the close of the first NYSE day of month t+1 and earning month t+1; c_*, p_*, caps, costs on line "
          "t = returns EARNED in month t (k = 1: close of the first NYSE day of month t to close of the first NYSE day "
          "of month t+1) by the positions SET at month-end t-1 (line t-1); exposures = position x the engine's "
          "volatility estimate (fraction, 4 decimals); contributions in fraction of capital (6 decimals); "
          "p_* + caps - costs = net; c_* add to gross")
HEADER = "POS HEADER | %s | month | period | %s" % (TIMING, " | ".join(FIELDS))
ID_TOL = 1e-10                          # registered: per-month identities before rounding
REF_TOL = 5e-9                          # half a unit of series.csv's 8th decimal
SERIES_CSV_SHA = "a6c84109de8b16d25ca8d57e9649cdb755e5a8eeb25aab7b0c1ce0b29fa6f571"   # gm/site_data/series.csv (from it)
BOOK_REF_SHA = "5d515bf0790d3eccdde392dd7411582929529b84d81c27299f0fd6a3d54a21f0"     # sha256 of BOOK_REF below


class Export2Locked(RuntimeError):
    """A site-export-v2 data path was called without Export2Unlock, or a marker write was attempted."""


class Export2Unlock(SE.SiteUnlock):
    """The site export v2's unlock: site_export.SiteUnlock's checks (registered freeze record, marker present with the
    registered report lines), its own log line; never writes a marker."""

    def __init__(self, freeze_path, work, out=print):
        super().__init__(freeze_path, work, out=lambda _s: None)     # raises FreezeMismatch / MarkerMissing / Mismatch
        out("SITE EXPORT V2 UNLOCK | %s | freeze sha256 %s = registered | marker %s present (holdout spent) | report "
            "lines sha256 %s = registered (%d lines) | the 2010-12-31 seal is opened for this descriptive positions "
            "export only (gm/seal.py, holdout.py, site_export.py, repairs.py and every other caller unchanged)" % (
                VERSION, self.freeze_sha[:16], self.marker.replace("\\", "/").split("/")[-1], SE.REPORT_LINES_SHA[:16],
                len(self.body)))

    def mark(self, *a, **k):
        raise Export2Locked("the site export v2 never writes a marker")


def _need(tok):
    if not isinstance(tok, Export2Unlock) or tok.freeze_sha != HO.FREEZE_SHA:
        raise Export2Locked("site export v2 data path called without Export2Unlock")


def run_open(h, cfg, tok):
    """holdout.run (k = 1, net, costs x1) with the site export v2 token."""
    _need(tok)
    return HO.run(h, cfg, tok)


# =====================================================================================================================
# the book reference (gm/site_data/series.csv book column, 1975-01..2026-09, as committed from gm_site_export_v1)
# =====================================================================================================================
def book_reference():
    """-> Series of the 621 book values (float, PeriodIndex). Raises ValueError if BOOK_REF is not the pinned text."""
    if hashlib.sha256(BOOK_REF.encode("utf-8")).hexdigest() != BOOK_REF_SHA:
        raise ValueError("BOOK_REF is not the pinned text")
    idx, v = [], []
    for ln in BOOK_REF.split("\n"):
        m, x = ln.split(" ")
        idx.append(pd.Period(m, "M"))
        v.append(float(x) if x else np.nan)
    return pd.Series(v, index=pd.PeriodIndex(idx, freq="M"), name="book")


def book_gate(net, ref):
    """net (spliced engine net) vs ref on ref's months: -> (ok, months, max abs diff, missing-pattern mismatches)."""
    x = net.reindex(ref.index).to_numpy(dtype=float)
    y = ref.to_numpy(dtype=float)
    na, nb = np.isnan(x), np.isnan(y)
    d = np.where(~na & ~nb, np.abs(x - y), 0.0)
    mx = float(d.max()) if d.size else 0.0
    nm = int((na != nb).sum())
    return (mx <= REF_TOL + 1e-12 and nm == 0 and len(ref) > 0), len(ref), mx, nm


# =====================================================================================================================
# per-month quantities
# =====================================================================================================================
def class_of(key):
    for c, pre in CLASSES:
        if key.startswith(pre):
            return c
    return "other" if key.startswith(OTHER) else None


def part_of(fkey):
    p = RP._fam_of(fkey)
    return p if p in PARTS else None


def cols_of(columns, cls):
    return [k for k in columns if class_of(k) == cls]


def structure_problems(bk, cfg):
    """-> list of problems (empty = PASS): a market outside eq/bd/st/fx/cm/sp; an sp_* (or other) market with a non-zero
    position or family position; a family key that is not trend / carry / value / econ*; a non-zero position without
    a volatility estimate; a delay or a scenario limit (the lag is one month)."""
    bad = []
    pos = bk["pos"]
    unk = [k for k in pos.columns if class_of(k) is None]
    if unk:
        bad.append("markets outside the classes: %d" % len(unk))
    oth = [k for k in pos.columns if class_of(k) == "other"]
    if oth and pos[oth].fillna(0).ne(0).any().any():
        bad.append("an sp_* market holds a position")
    for f, v in bk["fam_pos"].items():
        if part_of(f) is None:
            bad.append("family %s is not one of the four parts" % f)
        if oth and v.reindex(columns=oth).fillna(0).ne(0).any().any():
            bad.append("an sp_* market holds a %s position" % part_of(f))
    vol = bk["vol"].reindex(index=pos.index, columns=pos.columns)
    nv = int((pos.fillna(0).ne(0) & vol.isna()).sum().sum())
    if nv:
        bad.append("non-zero positions without a volatility estimate: %d" % nv)
    if cfg.get("delay_months") or cfg.get("scenario_limit") or cfg.get("grid"):
        bad.append("config has a delay, a scenario limit or a grid (not the A2-final book's code path)")
    return bad


def _top(rv_row):
    s = rv_row.dropna()
    s = s[s != 0]
    if s.empty:
        return []
    order = sorted(s.index, key=lambda k: (-abs(float(s[k])), k))[:6]
    return [(k, float(s[k])) for k in order]


def month_frame(bk, dc):
    """bk: an engine run_k1 output (pos, fam_pos, vol, R_earn, gross, net); dc: repairs.decompose of the same run.
    -> (DataFrame on the run's months with the numeric FIELDS + 'gross', 'net'; {month: [(market, value)] top six})."""
    pos = bk["pos"]
    idx = pos.index
    vol = bk["vol"].reindex(index=idx, columns=pos.columns)
    rv = pos * vol
    has = pos.notna().any(axis=1)
    fr = pd.DataFrame(index=idx)
    for c, _pre in CLASSES:
        cols = cols_of(pos.columns, c)
        for p in PARTS:
            x = pd.Series(0.0, index=idx)
            for f, v in bk["fam_pos"].items():
                if part_of(f) == p:
                    x = x + (v.reindex(index=idx, columns=cols) * vol[cols]).sum(axis=1)
            fr["%s_%s" % (c, p)] = x.where(has)
        fr["%s_net" % c] = rv[cols].sum(axis=1).where(has)
    gross, net = bk["gross"].reindex(idx), bk["net"].reindex(idx)
    RE = bk["R_earn"].reindex(index=idx, columns=pos.columns)
    earned = pos.shift(1) * RE                         # lag 1 (no delay; structure_problems gates it)
    for c, _pre in CLASSES:
        fr["c_%s" % c] = earned[cols_of(pos.columns, c)].sum(axis=1).where(gross.notna())
    for p in PARTS:
        fr["p_%s" % p] = dc["contrib"][p].reindex(idx).where(gross.notna())
    fr["caps"] = dc["caps"].reindex(idx)
    fr["costs"] = dc["costs"].reindex(idx)
    fr["gross"], fr["net"] = gross, net
    tops = {t: _top(rv.loc[t]) for t in idx[has.values]}
    return fr, tops


def splice(fd, fh, E):
    """(frame, tops) of the sealed design run and of the unsealed holdout run -> the same on months 1975-01..E: rows
    <= 2010-12 from the design run, 2011-01..E from the holdout run."""
    E = pd.Period(E, "M")
    idx = pd.period_range(START, E, freq="M")
    a, b = fd[0].reindex(idx), fh[0].reindex(idx)
    d = pd.Series(idx <= DESIGN_END, index=idx)
    fr = a.where(d, b, axis=0)
    tops = {t: (fd[1].get(t, []) if t <= DESIGN_END else fh[1].get(t, [])) for t in idx}
    return fr, tops


def identity_checks(fr):
    """-> {'class': (months, max |sum c_* - gross|), 'parts': (months, max |p_* + caps - costs - net|),
    'missing': months where gross / net and the contributions disagree on being present}."""
    g = fr["gross"]
    m = g.notna()
    cs = fr[list(CCON)].sum(axis=1)
    ps = fr[list(PCON)].sum(axis=1) + fr["caps"] - fr["costs"]
    d1 = (cs - g)[m].abs()
    d2 = (ps - fr["net"])[m].abs()
    pres = fr[list(NUM6)].notna().all(axis=1)
    miss = int((pres != m).sum()) + int((fr["net"].notna() != m).sum())
    return {"class": (int(m.sum()), float(d1.max()) if len(d1) else 0.0),
            "parts": (int(m.sum()), float(d2.max()) if len(d2) else 0.0), "missing": miss}


def identities_ok(ic):
    return ic["class"][0] > 0 and ic["class"][1] <= ID_TOL and ic["parts"][1] <= ID_TOL and ic["missing"] == 0


# =====================================================================================================================
# lines
# =====================================================================================================================
def _f(v, nd):
    if v is None or v != v:
        return ""
    s = "%.*f" % (nd, v)
    return s[1:] if s.startswith("-") and float(s) == 0 else s


def period_of(p, E):
    return SE.period_of(p, E)


def pos_lines(fr, tops, E):
    out = []
    for t, row in fr.iterrows():
        tp = tops.get(t, [])
        vals = [_f(row[k], 4) for k in NUM4] + \
            [("%s:%s" % (k, ("%+.4f" % v).replace("-0.0000", "+0.0000"))) for k, v in tp] + [""] * (6 - len(tp)) + \
            [_f(row[k], 6) for k in NUM6]
        out.append("POS | %s | %s | %s" % (t, period_of(t, E), " | ".join(vals)))
    return out


def lines_sha(lines):
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def parse_lines(lines):
    """'POS | ...' lines -> (DataFrame of the numeric fields, {month: [(market, value)]}, period labels)."""
    rows, idx, per, tops = [], [], [], {}
    for x in lines:
        if not x.startswith("POS | "):
            continue
        p = x.split(" | ")
        if len(p) != 3 + len(FIELDS):
            raise ValueError("POS line with %d fields" % len(p))
        t = pd.Period(p[1], "M")
        idx.append(t)
        per.append(p[2])
        v = dict(zip(FIELDS, p[3:]))
        rows.append([float(v[k]) if v[k] != "" else np.nan for k in NUM4 + NUM6])
        tops[t] = [(z.split(":")[0], float(z.split(":")[1])) for z in (v[k] for k in TOPS) if z != ""]
    df = pd.DataFrame(rows, index=pd.PeriodIndex(idx, freq="M"), columns=list(NUM4 + NUM6))
    return df, tops, per


def export_equal(fr, tops, px, ptops):
    """Parsed lines vs the source: 4-decimal fields within 5e-5, 6-decimal within 5e-7, same missing pattern, same top
    markets in the same order with values within 5e-5. -> (ok, cells, max abs diff 4-dec, max abs diff 6-dec, mismatches)."""
    if list(fr.index) != list(px.index):
        return False, 0, float("inf"), float("inf"), -1
    out = []
    nm = 0
    for cols, tol in ((NUM4, 5e-5), (NUM6, 5e-7)):
        x, y = fr[list(cols)].to_numpy(dtype=float), px[list(cols)].to_numpy(dtype=float)
        na, nb = np.isnan(x), np.isnan(y)
        d = np.where(~na & ~nb, np.abs(x - y), 0.0)
        out.append(float(d.max()) if d.size else 0.0)
        nm += int((na != nb).sum()) + int((d > tol + 1e-12).sum())
    for t in fr.index:
        a, b = tops.get(t, []), ptops.get(t, [])
        if [k for k, _v in a] != [k for k, _v in b] or any(abs(u - w) > 5e-5 + 1e-12 for (_k, u), (_j, w) in zip(a, b)):
            nm += 1
    cells = int(fr[list(NUM4 + NUM6)].notna().sum().sum())
    return nm == 0, cells, out[0], out[1], nm


# 621 lines "yyyy-mm value" = gm/site_data/series.csv columns month, book (sha256 of the csv: SERIES_CSV_SHA)
BOOK_REF = """1975-01 0.00404223
1975-02 0.01894829
1975-03 -0.03233697
1975-04 0.01874107
1975-05 0.01738025
1975-06 0.00537887
1975-07 -0.01188119
1975-08 0.02439007
1975-09 0.00151529
1975-10 -0.02084715
1975-11 0.01060505
1975-12 0.02653136
1976-01 0.06667274
1976-02 0.01956045
1976-03 -0.00243590
1976-04 0.01358512
1976-05 0.00003808
1976-06 0.02116436
1976-07 -0.00818308
1976-08 0.02453837
1976-09 0.00393095
1976-10 0.01634117
1976-11 0.00235971
1976-12 0.00322096
1977-01 0.00806843
1977-02 0.02885172
1977-03 0.02352286
1977-04 0.04322018
1977-05 0.01416560
1977-06 0.02641964
1977-07 0.03696903
1977-08 0.02261929
1977-09 0.00469363
1977-10 0.03136081
1977-11 0.00062445
1977-12 0.00974760
1978-01 0.01902368
1978-02 0.01804091
1978-03 0.00356404
1978-04 -0.00510473
1978-05 0.01029204
1978-06 -0.02109868
1978-07 -0.01515398
1978-08 0.02563767
1978-09 0.02942142
1978-10 -0.01397356
1978-11 -0.00179409
1978-12 0.00883537
1979-01 -0.00290019
1979-02 0.01920571
1979-03 0.03982703
1979-04 0.03449670
1979-05 -0.03425621
1979-06 -0.00906855
1979-07 0.01960369
1979-08 0.07118262
1979-09 0.03112152
1979-10 0.11279450
1979-11 -0.02619417
1979-12 0.01360455
1980-01 0.09155493
1980-02 0.09732693
1980-03 -0.01496824
1980-04 -0.09500230
1980-05 -0.00121373
1980-06 -0.00586307
1980-07 -0.00047524
1980-08 0.00835924
1980-09 0.01159952
1980-10 0.01224610
1980-11 0.00849065
1980-12 -0.02151456
1981-01 0.04812164
1981-02 0.05160353
1981-03 -0.01848301
1981-04 0.03048991
1981-05 0.02200373
1981-06 0.06307242
1981-07 0.04997903
1981-08 0.00894452
1981-09 0.01928836
1981-10 -0.00634210
1981-11 0.00551434
1981-12 0.00809145
1982-01 0.02206683
1982-02 0.02128398
1982-03 0.03287513
1982-04 -0.01805196
1982-05 0.00689182
1982-06 0.02421155
1982-07 0.00545610
1982-08 0.01738759
1982-09 0.03426488
1982-10 0.03040071
1982-11 -0.01036574
1982-12 0.02123068
1983-01 -0.01031671
1983-02 0.00105794
1983-03 -0.01414195
1983-04 0.02239798
1983-05 -0.01969228
1983-06 0.01055387
1983-07 0.00039027
1983-08 0.02875042
1983-09 -0.00096619
1983-10 -0.04297782
1983-11 0.00023375
1983-12 -0.00033465
1984-01 0.02809168
1984-02 -0.04643444
1984-03 0.02061398
1984-04 -0.00993947
1984-05 -0.00439702
1984-06 0.01357678
1984-07 0.01526532
1984-08 -0.06141731
1984-09 0.03296425
1984-10 0.03783153
1984-11 0.03261461
1984-12 0.03461213
1985-01 0.02009930
1985-02 0.01138015
1985-03 -0.06122130
1985-04 0.00810159
1985-05 0.06371344
1985-06 0.01181843
1985-07 0.00934925
1985-08 0.01277268
1985-09 -0.01081492
1985-10 0.03733250
1985-11 0.03595848
1985-12 0.02956526
1986-01 -0.00489965
1986-02 0.08361079
1986-03 0.07610284
1986-04 -0.00139336
1986-05 -0.05131686
1986-06 0.01281154
1986-07 -0.00980546
1986-08 0.00893849
1986-09 -0.02664437
1986-10 0.00754603
1986-11 0.00610667
1986-12 0.01346403
1987-01 0.05378474
1987-02 0.04211588
1987-03 0.01190663
1987-04 0.03113735
1987-05 0.02073705
1987-06 0.01618499
1987-07 0.03672183
1987-08 -0.01921560
1987-09 0.04266912
1987-10 -0.19021827
1987-11 0.01939730
1987-12 -0.01016769
1988-01 -0.00341713
1988-02 0.00036599
1988-03 -0.00025314
1988-04 0.00448188
1988-05 0.01946816
1988-06 0.03164615
1988-07 -0.01287359
1988-08 0.00291043
1988-09 0.01346042
1988-10 -0.00098064
1988-11 0.00629208
1988-12 0.00594454
1989-01 0.02011085
1989-02 -0.00025011
1989-03 0.01625317
1989-04 0.01116722
1989-05 0.01252186
1989-06 0.00550428
1989-07 -0.00491018
1989-08 0.00150115
1989-09 0.00478985
1989-10 0.01301561
1989-11 0.01229174
1989-12 0.02411353
1990-01 0.00642382
1990-02 0.01240476
1990-03 0.03610066
1990-04 0.01945966
1990-05 -0.01590383
1990-06 0.04308999
1990-07 0.00953951
1990-08 0.00596341
1990-09 0.07061180
1990-10 -0.01550091
1990-11 -0.01461537
1990-12 0.02181855
1991-01 0.02812074
1991-02 -0.03414340
1991-03 0.00302859
1991-04 0.02039907
1991-05 -0.00678849
1991-06 0.01640230
1991-07 -0.02550163
1991-08 0.02178120
1991-09 0.04691029
1991-10 0.02687918
1991-11 -0.00193376
1991-12 0.06514866
1992-01 -0.02242500
1992-02 0.00417036
1992-03 -0.00733275
1992-04 0.01695536
1992-05 0.01691973
1992-06 0.04351934
1992-07 0.05923143
1992-08 0.04552825
1992-09 0.00527252
1992-10 -0.02459913
1992-11 0.02037129
1992-12 0.01573593
1993-01 0.01639860
1993-02 0.02733558
1993-03 -0.03438277
1993-04 0.01785435
1993-05 0.00598847
1993-06 0.00098620
1993-07 0.00737249
1993-08 0.04618337
1993-09 0.01414050
1993-10 0.02982254
1993-11 0.00956962
1993-12 0.05961027
1994-01 0.00915627
1994-02 -0.04527887
1994-03 -0.02470265
1994-04 0.01337254
1994-05 0.01395626
1994-06 0.00330533
1994-07 0.02231524
1994-08 0.02110837
1994-09 0.01037583
1994-10 0.01961684
1994-11 0.01436963
1994-12 0.02215594
1995-01 0.01433273
1995-02 -0.02362049
1995-03 0.03452739
1995-04 0.04083778
1995-05 0.05672408
1995-06 -0.00241981
1995-07 0.02626461
1995-08 0.02896203
1995-09 0.03585555
1995-10 0.03826147
1995-11 0.00425065
1995-12 0.03269414
1996-01 0.01743289
1996-02 -0.03784832
1996-03 0.08393080
1996-04 0.06347015
1996-05 -0.00515608
1996-06 0.01185751
1996-07 -0.04719409
1996-08 0.01536628
1996-09 0.06186703
1996-10 0.01995743
1996-11 0.09576937
1996-12 -0.01483228
1997-01 0.04848481
1997-02 0.01730008
1997-03 -0.00101515
1997-04 0.01691762
1997-05 0.00188508
1997-06 0.02981776
1997-07 0.08280767
1997-08 -0.01973065
1997-09 0.03005224
1997-10 0.00747978
1997-11 0.04997593
1997-12 0.06240839
1998-01 0.02013112
1998-02 0.02075597
1998-03 0.06017288
1998-04 -0.00554723
1998-05 0.04205105
1998-06 0.04929941
1998-07 0.03747674
1998-08 0.08439898
1998-09 0.02064378
1998-10 -0.01584409
1998-11 0.04210710
1998-12 0.00552023
1999-01 -0.09593662
1999-02 -0.01554927
1999-03 -0.04221655
1999-04 0.01357181
1999-05 -0.01232232
1999-06 -0.00107653
1999-07 -0.00886738
1999-08 0.00385995
1999-09 -0.00697564
1999-10 -0.01265652
1999-11 0.00945967
1999-12 0.02737363
2000-01 0.01986556
2000-02 0.00291533
2000-03 -0.01268895
2000-04 -0.00201506
2000-05 0.01418597
2000-06 0.01219647
2000-07 -0.00265085
2000-08 0.01051533
2000-09 0.00140750
2000-10 -0.00053655
2000-11 0.02544233
2000-12 0.00674049
2001-01 -0.01331995
2001-02 0.01750083
2001-03 0.01561742
2001-04 -0.03936847
2001-05 0.00334058
2001-06 0.00788254
2001-07 0.00816775
2001-08 0.02174101
2001-09 0.06307965
2001-10 0.01361658
2001-11 -0.03411698
2001-12 -0.01622698
2002-01 0.00868560
2002-02 -0.00639769
2002-03 -0.03019660
2002-04 0.01026273
2002-05 0.06399739
2002-06 0.05299029
2002-07 0.04485080
2002-08 0.04234794
2002-09 0.01895872
2002-10 -0.01165659
2002-11 0.01240129
2002-12 0.05893243
2003-01 0.05311290
2003-02 0.04966946
2003-03 -0.00283047
2003-04 0.03910922
2003-05 0.02373939
2003-06 0.00133785
2003-07 -0.02150324
2003-08 0.03758892
2003-09 0.02415892
2003-10 0.04217797
2003-11 0.02472280
2003-12 0.03627242
2004-01 0.01662910
2004-02 0.04114169
2004-03 -0.01957204
2004-04 -0.05606985
2004-05 -0.01007853
2004-06 -0.00163023
2004-07 0.00030006
2004-08 0.00947322
2004-09 0.01628729
2004-10 0.02155776
2004-11 0.07718944
2004-12 0.01136511
2005-01 0.00717773
2005-02 -0.00045293
2005-03 -0.01045118
2005-04 0.00180202
2005-05 0.00614171
2005-06 0.03054417
2005-07 -0.00184677
2005-08 -0.01280997
2005-09 0.05360997
2005-10 -0.02757348
2005-11 0.03052463
2005-12 -0.00282161
2006-01 0.02508247
2006-02 0.01882813
2006-03 0.00729003
2006-04 0.02504747
2006-05 -0.03123617
2006-06 0.00412330
2006-07 -0.02437410
2006-08 0.00857979
2006-09 0.03006754
2006-10 0.02761591
2006-11 0.00126082
2006-12 0.01294913
2007-01 0.01080819
2007-02 -0.03875669
2007-03 0.04345339
2007-04 0.02693086
2007-05 0.02952115
2007-06 0.01754121
2007-07 -0.02378914
2007-08 -0.01403237
2007-09 0.05034981
2007-10 0.05297851
2007-11 -0.00217243
2007-12 0.02465555
2008-01 0.02165533
2008-02 0.11118977
2008-03 -0.06157550
2008-04 -0.02168223
2008-05 0.04518936
2008-06 0.00506052
2008-07 0.01321034
2008-08 -0.02931127
2008-09 0.03179832
2008-10 0.12874117
2008-11 0.10417274
2008-12 0.00526340
2009-01 -0.00187799
2009-02 0.01947724
2009-03 -0.01034063
2009-04 -0.00806300
2009-05 -0.02407012
2009-06 0.00186304
2009-07 0.00330746
2009-08 0.02804400
2009-09 0.02163787
2009-10 -0.01048010
2009-11 0.03187281
2009-12 -0.02873509
2010-01 -0.03871538
2010-02 0.00625379
2010-03 0.02446501
2010-04 -0.00019212
2010-05 -0.04061220
2010-06 0.00835783
2010-07 0.01459561
2010-08 0.01402483
2010-09 0.02224745
2010-10 0.03126657
2010-11 -0.01358569
2010-12 0.02068960
2011-01 0.02173590
2011-02 0.01850268
2011-03 0.01356952
2011-04 0.03303825
2011-05 -0.00731611
2011-06 -0.00800848
2011-07 0.01354342
2011-08 0.03515731
2011-09 -0.00917851
2011-10 -0.02516247
2011-11 -0.00140544
2011-12 0.01930971
2012-01 0.01884711
2012-02 0.00492351
2012-03 -0.01288477
2012-04 0.00169939
2012-05 0.03466142
2012-06 -0.04770983
2012-07 0.01103528
2012-08 -0.00885387
2012-09 0.01448129
2012-10 -0.00514997
2012-11 0.01308874
2012-12 0.02024154
2013-01 0.01883103
2013-02 -0.02195564
2013-03 -0.00514700
2013-04 0.02525774
2013-05 -0.02939750
2013-06 0.00861653
2013-07 0.00687412
2013-08 -0.00293046
2013-09 -0.01379676
2013-10 0.00906598
2013-11 -0.00086385
2013-12 0.00253330
2014-01 -0.01707853
2014-02 -0.00983947
2014-03 0.00085344
2014-04 0.00735796
2014-05 -0.00270445
2014-06 0.00277849
2014-07 -0.01402078
2014-08 0.01769851
2014-09 -0.02013823
2014-10 0.00444975
2014-11 0.02965325
2014-12 0.07083527
2015-01 0.08650438
2015-02 -0.02871941
2015-03 0.02132147
2015-04 -0.02970070
2015-05 -0.00685143
2015-06 -0.03674136
2015-07 0.01588060
2015-08 -0.01622778
2015-09 0.01168862
2015-10 -0.04494764
2015-11 0.02888828
2015-12 0.00216493
2016-01 0.01834364
2016-02 0.00849750
2016-03 -0.02930748
2016-04 0.00458007
2016-05 -0.01470097
2016-06 0.01994957
2016-07 0.00615611
2016-08 -0.00456183
2016-09 0.00969847
2016-10 -0.01095042
2016-11 -0.02228180
2016-12 0.02234233
2017-01 0.00038216
2017-02 0.00653295
2017-03 -0.00512402
2017-04 0.00071080
2017-05 0.01349622
2017-06 -0.00244922
2017-07 0.00435099
2017-08 0.00645412
2017-09 -0.01432811
2017-10 -0.00203122
2017-11 -0.00580730
2017-12 0.00711439
2018-01 0.01942343
2018-02 -0.03332929
2018-03 -0.00094273
2018-04 -0.00426177
2018-05 -0.00417443
2018-06 0.01298385
2018-07 0.00228016
2018-08 0.00125914
2018-09 -0.00422629
2018-10 -0.00861781
2018-11 0.00273149
2018-12 0.01997819
2019-01 -0.03534460
2019-02 0.00012480
2019-03 0.01212921
2019-04 0.01799407
2019-05 -0.00788260
2019-06 -0.01223932
2019-07 0.01568373
2019-08 0.01756333
2019-09 -0.01887356
2019-10 -0.00882390
2019-11 0.00092330
2019-12 0.02141172
2020-01 -0.02549288
2020-02 -0.00867054
2020-03 0.06047038
2020-04 -0.03058142
2020-05 -0.02347521
2020-06 -0.00787031
2020-07 0.00668535
2020-08 0.00192222
2020-09 -0.00687496
2020-10 -0.00054136
2020-11 -0.00873139
2020-12 0.02416875
2021-01 -0.00245275
2021-02 0.01351310
2021-03 0.00283804
2021-04 0.00433612
2021-05 0.01368679
2021-06 -0.00593483
2021-07 -0.00631432
2021-08 0.00147469
2021-09 0.01521325
2021-10 0.01061290
2021-11 -0.02517648
2021-12 0.00950385
2022-01 0.02317184
2022-02 0.02109186
2022-03 0.04278644
2022-04 0.04860548
2022-05 -0.00207256
2022-06 0.01652346
2022-07 -0.05076682
2022-08 0.01284186
2022-09 0.03937344
2022-10 0.00041924
2022-11 -0.05964328
2022-12 0.01029216
2023-01 -0.02691219
2023-02 0.00644379
2023-03 -0.02920670
2023-04 0.00882324
2023-05 0.00212071
2023-06 0.00397371
2023-07 0.00425341
2023-08 -0.01379483
2023-09 0.02251291
2023-10 -0.01377275
2023-11 -0.04765458
2023-12 0.00245028
2024-01 -0.00822014
2024-02 0.03114529
2024-03 0.00818849
2024-04 0.01301023
2024-05 -0.02731151
2024-06 -0.00436385
2024-07 -0.01112535
2024-08 -0.00156580
2024-09 0.00490660
2024-10 -0.02289244
2024-11 -0.00307135
2024-12 0.01161180
2025-01 0.00072686
2025-02 -0.00418896
2025-03 -0.00562287
2025-04 -0.01930170
2025-05 -0.00082288
2025-06 0.01457725
2025-07 0.00377207
2025-08 0.01730857
2025-09 0.05565386
2025-10 0.02025772
2025-11 0.01179647
2025-12 0.02979858
2026-01 0.00770689
2026-02 0.02275675
2026-03 -0.02991287
2026-04 0.02432642
2026-05 0.00072981
2026-06 -0.00954189
2026-07 -0.01923490
2026-08 0.03766822
2026-09 0.00034501"""
