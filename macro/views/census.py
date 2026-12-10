"""Regime census of the views (MONITOR_PROTOCOL.md 3.11 step 3, M13). NO OUTCOME: only dials, sub-rule states,
stances, and the PRESENCE of returns (a call = a non-zero stance on an item that has a return in every month of the
window, in a start month where the level has enough such items for a median). No return value, no right / wrong, no
median value is read here: `eligible()` looks only at which cells are present."""
import numpy as np
import pandas as pd

from . import registry as VR

DECADES = [("1975-79", "1975-01", "1979-12"), ("1980s", "1980-01", "1989-12"), ("1990s", "1990-01", "1999-12"),
           ("2000s", "2000-01", "2009-12"), ("2010s", "2010-01", "2019-12"), ("2020s", "2020-01", "2029-12")]


def eligible(returns, L, h, months):
    """Presence only: True where item i has a return in each month t+1..t+h AND at least MIN_MEDIAN items of the level do.
    -> bool array (len(months) x items)."""
    items = VR.LEVELS[L]
    have = returns[items].notna().values
    pos = {p: k for k, p in enumerate(returns.index)}
    out = np.zeros((len(months), len(items)), bool)
    for j, t in enumerate(months):
        k = pos.get(t)
        if k is None or k + h >= len(returns.index):
            continue
        full = have[k + 1:k + h + 1].all(axis=0)
        if full.sum() >= VR.MIN_MEDIAN[L]:
            out[j] = full
    return out


def half_masks(months, h):
    o = np.asarray([p.ordinal for p in months])
    return {"first half": o + h <= pd.Period(VR.FIRST_HALF_END, "M").ordinal,
            "second half": o >= pd.Period(VR.SECOND_START, "M").ordinal, "all": np.ones(len(months), bool)}


def calls_spells(stance, has, el, mask):
    """Calls, start months with a call, spells (runs of consecutive start months with the same non-zero stance on the
    same item and a call), from stances and presence only."""
    st = np.where(has[:, None], stance, 0)
    call = (st != 0) & el & mask[:, None]
    nsp = 0
    for j in range(st.shape[1]):
        prev = None
        for t in range(st.shape[0]):
            v = st[t, j] if call[t, j] else None
            if v is not None and v != prev:
                nsp += 1
            prev = v
    return int(call.sum()), int(call.any(axis=1).sum()), nsp


def e2_first(months, res, returns):
    """3.5 M3 / M13: first month in which E2 CAN differ from E1, from call counts only: the first t at which at least
    three views have >= 60 start months (from 1975-01) with a 12-month call whose window ended by t."""
    out = {}
    for L in ("A", "B"):
        el = eligible(returns, L, 12, months)
        cm = {}
        for v in VR.VIEW_IDS:
            if L not in res[v]["levels"]:
                continue
            x = res[v]["levels"][L]
            st = np.where(x["has"][:, None], x["stance"], 0)
            cm[v] = np.cumsum(((st != 0) & el).any(axis=1).astype(int))
        first, ready = None, {}
        for k in range(len(months)):
            n = 0
            for v, c in cm.items():
                ok = k - 12 >= 0 and c[k - 12] >= VR.E2_MIN_MONTHS
                if ok:
                    n += 1
                    ready.setdefault(v, str(months[k]))
            if n >= VR.E2_MIN_VIEWS and first is None:
                first = str(months[k])
        out[L] = {"first_month_e2_can_differ": first, "first_month_view_has_weight_possible": ready}
    return out


def build(months, res, dials, e1, series, readings_meta, alt_first=None):
    """-> (markdown text, list of csv rows)."""
    rows = []
    add = lambda **kw: rows.append(kw)
    dec_masks = {d: (months >= pd.Period(a, "M")) & (months <= pd.Period(b, "M")) for d, a, b in DECADES}
    L_ = ["# Regime census of the views (monitor-2.0.0; MONITOR_PROTOCOL.md 3.11 step 3)", "",
          "NO OUTCOME: dials, sub-rule states, stances and the presence of returns only. Months %s..%s (%d). Board %s; "
          "months before 1975 from the runner's full grid (%s)." % (
              months[0], months[-1], len(months), readings_meta.get("board_version"), readings_meta.get("pre1975")), ""]
    # ---------------------------------------------------------------- first month, shares
    L_ += ["## 1. Stance coverage per view and level", "",
           "| view | level | first month with a stance | last month with a stance | share of months with a stance | %s |" %
           " | ".join(d for d, _, _ in DECADES), "|---|---|---|---|---|%s" % ("---|" * len(DECADES))]
    for v in VR.VIEW_IDS:
        for L, x in res[v]["levels"].items():
            h = x["has"]
            f = str(months[h.argmax()]) if h.any() else "never"
            la = str(months[len(h) - 1 - h[::-1].argmax()]) if h.any() else "never"
            sh = [("%.2f" % h[m].mean()) if m.any() else "" for m in dec_masks.values()]
            L_.append("| %s | %s | %s | %s | %.3f | %s |" % (v, L, f, la, h.mean(), " | ".join(sh)))
            add(view=v, level=L, subrule="", decade="all", metric="first_month_with_stance", value=f)
            add(view=v, level=L, subrule="", decade="all", metric="last_month_with_stance", value=la)
            add(view=v, level=L, subrule="", decade="all", metric="share_with_stance", value="%.4f" % h.mean())
            for (d, _, _), m in zip(DECADES, dec_masks.values()):
                if m.any():
                    add(view=v, level=L, subrule="", decade=d, metric="share_with_stance", value="%.4f" % h[m].mean())
    for L in ("A", "B"):
        h = e1[L]["has"]
        L_.append("| E1 | %s | %s | %s | %.3f | %s |" % (L, months[h.argmax()] if h.any() else "never",
                                                         months[len(h) - 1 - h[::-1].argmax()] if h.any() else "never",
                                                         h.mean(), " | ".join("%.2f" % h[m].mean() for m in dec_masks.values())))
        add(view="E1", level=L, subrule="", decade="all", metric="share_with_stance", value="%.4f" % h.mean())
    if alt_first:
        L_ += ["", "Alternative reading for the checker (no board reading before 1975-01; BUILD_NOTE item 1): first month "
               "with a stance and months in 1975-1976 whose stance differs from the main reading:", "",
               "| view | level | first month (main) | first month (no pre-1975 readings) | months differing 1975-01..1976-12 |",
               "|---|---|---|---|---|"]
        for (v, L), (fm, fa, nd) in sorted(alt_first.items()):
            L_.append("| %s | %s | %s | %s | %d |" % (v, L, fm, fa, nd))
            add(view=v, level=L, subrule="", decade="all", metric="first_month_with_stance_no_pre1975", value=fa)
    # ---------------------------------------------------------------- sub-rules by decade
    L_ += ["", "## 2. Sub-rules: share of months read and on, by decade (unread months in brackets)", "",
           "| sub-rule | %s | all |" % " | ".join(d for d, _, _ in DECADES), "|---|%s---|" % ("---|" * len(DECADES))]
    for v in VR.VIEW_IDS:
        for sid, path in res[v]["subrules"].items():
            arr = np.asarray(["" if x is None else x for x in path], dtype=object)
            rd = arr != ""
            on = rd & (arr != "off")
            cells = []
            for (d, _, _), m in zip(DECADES, dec_masks.values()):
                if not m.any():
                    cells.append("")
                    continue
                cells.append("read %.2f, on %.2f (%d)" % (rd[m].mean(), on[m].mean(), int((~rd[m]).sum())))
                add(view=v, level="", subrule=sid, decade=d, metric="share_read", value="%.4f" % rd[m].mean())
                add(view=v, level="", subrule=sid, decade=d, metric="share_on", value="%.4f" % on[m].mean())
                add(view=v, level="", subrule=sid, decade=d, metric="unread_months", value=str(int((~rd[m]).sum())))
            L_.append("| %s | %s | read %.2f, on %.2f (%d) |" % (sid, " | ".join(cells), rd.mean(), on.mean(),
                                                                    int((~rd).sum())))
            add(view=v, level="", subrule=sid, decade="all", metric="share_read", value="%.4f" % rd.mean())
            add(view=v, level="", subrule=sid, decade="all", metric="share_on", value="%.4f" % on.mean())
            add(view=v, level="", subrule=sid, decade="all", metric="unread_months", value=str(int((~rd).sum())))
            if rd.any():
                lr = str(months[len(rd) - 1 - rd[::-1].argmax()])
                if lr != str(months[-1]):
                    add(view=v, level="", subrule=sid, decade="all", metric="last_month_read", value=lr)
    # ---------------------------------------------------------------- phases and branches
    L_ += ["", "## 3. Phase and branch shares (share of all months; V01-V03 phases first)", "",
           "| sub-rule | branch | %s | all |" % " | ".join(d for d, _, _ in DECADES), "|---|---|%s---|" % ("---|" * len(DECADES))]
    for v in VR.VIEW_IDS:
        for s in VR.BY_ID[v]["subrules"]:
            if s["kind"] in ("v08a_item", "v08b"):
                continue
            arr = np.asarray(["" if x is None else x for x in res[v]["subrules"][s["id"]]], dtype=object)
            for bname in list(s["branches"]) + ["off", ""]:
                hit = arr == bname
                lab = bname or "unread"
                if s["kind"] not in ("growth_dir", "infl_dir", "clock", "cycle") and bname == "":
                    continue
                cells = ["%.2f" % hit[m].mean() if m.any() else "" for m in dec_masks.values()]
                L_.append("| %s | %s | %s | %.3f |" % (s["id"], lab, " | ".join(cells), hit.mean()))
                for (d, _, _), m in zip(DECADES, dec_masks.values()):
                    if m.any():
                        add(view=v, level="", subrule=s["id"], decade=d, metric="share_branch_" + lab,
                            value="%.4f" % hit[m].mean())
                add(view=v, level="", subrule=s["id"], decade="all", metric="share_branch_" + lab,
                    value="%.4f" % hit.mean())
    # ---------------------------------------------------------------- calls and spells
    L_ += ["", "## 4. Calls and spells per half and horizon (from stances and the presence of returns only)", "",
           "A call = a non-zero stance on an item with a return in every month of the window, in a start month whose level "
           "has at least %d (A) / %d (B) such items. Halves: first = windows ending by %s; second = start months from %s. "
           "M6 needs, in each half and at each horizon, >= %d start months with a call and >= %d spells." % (
               VR.MIN_MEDIAN["A"], VR.MIN_MEDIAN["B"], VR.FIRST_HALF_END, VR.SECOND_START, VR.MIN_CALL_MONTHS,
               VR.MIN_SPELLS), "",
           "| member | level | h | calls (1st half) | call months | spells | calls (2nd half) | call months | spells | "
           "eligible windows (start months with a median) 1st / 2nd | meets M6 counts at this h |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    el_cache = {(L, h): eligible(series.returns, L, h, months) for L in ("A", "B") for h in VR.HORIZONS}
    members = [(v, L, res[v]["levels"][L]["stance"], res[v]["levels"][L]["has"]) for v in VR.VIEW_IDS
               for L in res[v]["levels"]] + [("E1", L, e1[L]["stance"], e1[L]["has"]) for L in ("A", "B")]
    for v, L, st, has in members:
        for h in VR.HORIZONS:
            el = el_cache[(L, h)]
            hm = half_masks(months, h)
            c1 = calls_spells(st, has, el, hm["first half"])
            c2 = calls_spells(st, has, el, hm["second half"])
            ew = (int((el.any(axis=1) & hm["first half"]).sum()), int((el.any(axis=1) & hm["second half"]).sum()))
            ok = all(c[1] >= VR.MIN_CALL_MONTHS and c[2] >= VR.MIN_SPELLS for c in (c1, c2))
            L_.append("| %s | %s | %d | %d | %d | %d | %d | %d | %d | %d / %d | %s |" % (
                v, L, h, c1[0], c1[1], c1[2], c2[0], c2[1], c2[2], ew[0], ew[1], "yes" if ok else "no"))
            for half, c in (("first half", c1), ("second half", c2)):
                add(view=v, level=L, subrule="", decade=half, metric="calls_h%d" % h, value=str(c[0]))
                add(view=v, level=L, subrule="", decade=half, metric="call_months_h%d" % h, value=str(c[1]))
                add(view=v, level=L, subrule="", decade=half, metric="spells_h%d" % h, value=str(c[2]))
            add(view=v, level=L, subrule="", decade="all", metric="meets_M6_counts_h%d" % h, value="yes" if ok else "no")
    # ---------------------------------------------------------------- E2
    e2 = e2_first(months, res, series.returns)
    L_ += ["", "## 5. First month in which E2 can differ from E1 (call counts only)", ""]
    for L in ("A", "B"):
        L_.append("- Level %s: %s (needs >= %d views with >= %d start months with a 12-month call whose window ended by t)."
                  % (L, e2[L]["first_month_e2_can_differ"] or "never", VR.E2_MIN_VIEWS, VR.E2_MIN_MONTHS))
        L_.append("  First month each view could carry a weight: %s" % ", ".join(
            "%s %s" % (k, x) for k, x in sorted(e2[L]["first_month_view_has_weight_possible"].items())))
        add(view="E2", level=L, subrule="", decade="all", metric="first_month_can_differ",
            value=e2[L]["first_month_e2_can_differ"] or "never")
    # ---------------------------------------------------------------- series
    L_ += ["", "## 6. Scored series: first and last month with a return (presence only)", "",
           "| item | first | last | months | missing inside |", "|---|---|---|---|---|"]
    for r in series.availability():
        L_.append("| %s | %s | %s | %d | %d |" % (r["item"], r["first"], r["last"], r["months"], r["gaps"]))
        add(view="", level=VR.LEVEL_OF[r["item"]], subrule=r["item"], decade="all", metric="series_first", value=r["first"])
    L_ += ["", "## 7. Splice table (both versions; availability and dates only)", "", series.splice_table(), ""]
    L_ += ["- " + n for n in series.notes]
    # ---------------------------------------------------------------- overlaps and dark views
    L_ += ["", "## 8. Shared readings in E1 (3.5 S8: counted once per view that uses them; equal weight kept)", ""]
    for k, vs in VR.SHARED.items():
        L_.append("- %s: %s" % (k, ", ".join(vs)))
    L_ += ["", "## 9. Sub-rules unread at the end of the board (a source stopped; dark live)", ""]
    for v in VR.VIEW_IDS:
        for sid, path in res[v]["subrules"].items():
            rd = np.asarray([x is not None for x in path])
            if rd.any() and not rd[-1]:
                L_.append("- %s: last read %s" % (sid, months[len(rd) - 1 - rd[::-1].argmax()]))
        for L, x in res[v]["levels"].items():
            if x["has"].any() and not x["has"][-1]:
                L_.append("- %s level %s: no stance: source stopped since %s" % (
                    v, L, months[len(x["has"]) - x["has"][::-1].argmax()]))
    # ---------------------------------------------------------------- dials
    L_ += ["", "## 10. Dials by decade (share of months)", "", "| dial | value | %s | all |" % " | ".join(
        d for d, _, _ in DECADES), "|---|---|%s---|" % ("---|" * len(DECADES))]
    for k, vals in (("growth level", ("strong", "weak", None)), ("growth direction", ("improving", "deteriorating", None)),
                    ("inflation direction", ("rising", "falling", None))):
        key = {"growth level": "growth_level", "growth direction": "growth_dir", "inflation direction": "infl_dir"}[k]
        arr = np.asarray(["" if x is None else x for x in dials[key]], dtype=object)
        for val in vals:
            hit = arr == (val or "")
            L_.append("| %s | %s | %s | %.3f |" % (k, val or "unread", " | ".join(
                "%.2f" % hit[m].mean() if m.any() else "" for m in dec_masks.values()), hit.mean()))
            add(view="dials", level="", subrule=key, decade="all", metric="share_" + (val or "unread"),
                value="%.4f" % hit.mean())
    return "\n".join(L_) + "\n", rows, e2
