"""The macro views page's data (MONITOR_PROTOCOL.md part 3, 3.11 step 5; gm_site-6.0.0).

Reads what the monitor track publishes (read only):
  macro/site_data/views/views.json        runner --step site: stances 1975 on + the one replay's results (T08)
  macro/site_data/views/views_live.json   runner --step live: the latest live month (optional)
  macro/site_data/views/views_ledger.csv  copy of branch monitor-record views_ledger.csv by the site workflow
                                          (git-ignored; optional)
and checks every sentence the page states as a claim against the data before the build goes on (as gm_site/paper.py
does for the white paper): the build stops with ViewsError if a claim disagrees.

Claims checked:
- the scores, intervals, labels and clean labels in views.json equal replay.json (whose sha256 views.json records);
- the headline above the scoreboard: "no view shown ... chance" only if no view, at either level, is labelled ahead of
  chance (replay) or held up after it was published;
- the 3.10 sentences equal what macro/views/site.flags_text writes from replay.json;
- the lean sentences (written here) name exactly the items E1 marks overweight / underweight at the stance month;
- the forecast table's stance is E1's at the stance month;
- no page text calls a view a winner or says that a view beats chance, and none of the words the check lists is used.
"""
import csv
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
VDIR = os.path.join(REPO, "macro", "site_data", "views")
VIEWS = os.path.join(VDIR, "views.json")
LIVE = os.path.join(VDIR, "views_live.json")
LEDGER = os.path.join(VDIR, "views_ledger.csv")
NO_VIEW = ("No view has been shown to be right more often than chance once the number of views tried is allowed for.")
FORBIDDEN = ("winner", "winning", "best", "top view", "top row", "beats chance", "beat chance", "proven", "proves",
             "guarantee", "will outperform", "is right more often than chance", "most often right",
             "right most often", "does not work", "nearly passed", "reached the bar")


class ViewsError(ValueError):
    pass


def _items_text(names, items):
    n = [names[i] for i in items]
    if len(n) <= 1:
        return "".join(n)
    return ", ".join(n[:-1]) + " and " + n[-1]


def lean_sentence(v, L, stance, n_views):
    """One sentence on E1 at level L: which items it marks overweight / underweight."""
    items = v["items"][L]
    over = [i for i, s in zip(items, stance) if s > 0]
    under = [i for i, s in zip(items, stance) if s < 0]
    lvl = {"A": "Across asset classes", "B": "Inside US stocks"}[L]
    if not over and not under:
        return "%s the views do not lean either way on any item (%d views with a stance)." % (lvl, n_views)
    parts = []
    if over:
        parts.append("overweight %s" % _items_text(v["item_names"], over))
    if under:
        parts.append("underweight %s" % _items_text(v["item_names"], under))
    return "%s the views on balance lean %s (%d views with a stance)." % (lvl, " and ".join(parts), n_views)


def _now(v, live):
    """(month, {L: stance}, {L: n_views}) of the stance month shown as 'now'."""
    if live and live.get("month", "") > v["months"][-1]:
        return live["month"], {L: live["E1"][L]["stance"] for L in ("A", "B")}, \
            {L: live["E1"][L]["n_views"] for L in ("A", "B")}
    k = len(v["months"]) - 1
    return v["months"][k], {L: v["E1"][L]["stance"][k] for L in ("A", "B")}, \
        {L: v["E1"][L]["n_views"][k] for L in ("A", "B")}


def _close(a, b):
    if a is None or b is None:
        return a is None and b is None
    return abs(float(a) - float(b)) < 1e-12


def check(v, repo=REPO):
    """Raise ViewsError on any claim that disagrees with the data."""
    rp = os.path.join(repo, v["replay"]["path"])
    if not os.path.exists(rp):
        raise ViewsError("replay.json not found at %s" % v["replay"]["path"])
    if hashlib.sha256(open(rp, "rb").read()).hexdigest() != v["replay"]["sha256"]:
        raise ViewsError("views.json was built from another replay.json: rerun runner --step site")
    rep = json.load(open(rp))
    for L, rows in v["scoreboard"].items():
        mem = rep["levels"][L]["members"]
        if {r["id"] for r in rows} != set(mem):
            raise ViewsError("scoreboard members at %s differ from the replay" % L)
        for r in rows:
            m = mem[r["id"]]
            for k in ("score_all", "score_first", "score_second", "p_ahead", "p_behind", "placebo_p", "clean_score",
                      "clean_p_holm", "clean_months_12", "clean_faber_score"):
                a, b = r.get(k), m.get(k)
                b = None if (isinstance(b, float) and b != b) else b
                if (k in m) and not _close(a, b):
                    raise ViewsError("%s %s %s: page %r, replay %r" % (L, r["id"], k, a, b))
            for k in ("ci90", "clean_ci90"):
                if list(r.get(k) or []) != list(m.get(k) or []):
                    raise ViewsError("%s %s: %s differs from the replay" % (L, r["id"], k))
            for smp in ("all", "first", "second"):                # calls and hit rates shown on the page
                for h in ("6", "12"):
                    a = (r.get("describe") or {}).get(smp, {}).get(h) or {}
                    b = (m.get("describe_" + smp) or {}).get(h) or {}
                    for k in ("calls", "hit_rate"):
                        bb = b.get(k)
                        bb = None if (isinstance(bb, float) and bb != bb) else bb
                        if not _close(a.get(k), bb):
                            raise ViewsError("%s %s %s %s %s: page %r, replay %r" % (L, r["id"], smp, h, k, a.get(k), bb))
            for k in ("label", "clean_label", "label_words"):
                if r.get(k) != m.get(k):
                    raise ViewsError("%s %s %s: page %r, replay %r" % (L, r["id"], k, r.get(k), m.get(k)))
    labels = [r.get("label") for rows in v["scoreboard"].values() for r in rows]
    clean = [r.get("clean_label") for rows in v["scoreboard"].values() for r in rows]
    if v["headline"]["text"] == NO_VIEW and ("ahead of chance (replay)" in labels or
                                            "held up after it was published" in clean):
        raise ViewsError("headline says no view is shown ahead of chance, but a label says otherwise")
    if v["headline"]["text"] != NO_VIEW and "ahead of chance (replay)" not in labels and \
            "held up after it was published" not in clean:
        raise ViewsError("headline is not the no-view sentence although no view is ahead of chance")
    from macro.views import site as SI
    want = SI.flags_text(rep, v["dark"], bool(rep.get("paper")))
    if want != v["flags"]:
        raise ViewsError("the 3.10 sentences differ from what the replay gives")
    k = len(v["months"]) - 1
    for L, lv in v["forecast"]["levels"].items():
        for j, it in enumerate(v["items"][L]):
            if lv[it]["6"]["stance_now"] != v["E1"][L]["stance"][k][j]:
                raise ViewsError("forecast table stance for %s differs from E1 at %s" % (it, v["months"][k]))
    return True


def _forbidden(texts):
    low = " ".join(t for t in texts if t).lower()
    bad = [w for w in FORBIDDEN if w in low]
    if bad:
        raise ViewsError("page text uses words it must not: %s" % bad)


def read_ledger(path=LEDGER):
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    months = sorted({r["month"] for r in rows})
    out = {"months": months, "rows": len(rows), "members": sorted({r["member"] for r in rows}),
           "appended": {}, "board_hash": {}, "stances": {}}
    for r in rows:
        m = r["month"]
        out["appended"].setdefault(m, r["appended"])
        out["board_hash"].setdefault(m, r["board_hash"])
        out["stances"].setdefault(m, []).append([r["member"], r["level"], r["item"],
                                                  None if r["stance"] == "" else int(r["stance"])])
    return out


def load(path=VIEWS, live_path=LIVE, ledger_path=LEDGER, repo=REPO, strict=True):
    """-> the payload part D.views (or None when views.json is missing)."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        v = json.load(f)
    if v.get("mode") != "stances+scores":
        if strict:
            raise ViewsError("views.json has no replay results (mode %s)" % v.get("mode"))
        return None
    live = None
    if os.path.exists(live_path):
        with open(live_path, encoding="utf-8") as f:
            live = json.load(f)
    if strict:
        check(v, repo)
    month, st, nv = _now(v, live)
    v["live"] = live if (live and live.get("month", "") > v["months"][-1]) else None
    v["ledger"] = read_ledger(ledger_path)
    v["now_month"] = month
    v["lean"] = {L: lean_sentence(v, L, st[L], nv[L]) for L in ("A", "B")}
    for L in ("A", "B"):                     # the lean sentence must name exactly E1's non-zero items
        txt = v["lean"][L]
        for j, it in enumerate(v["items"][L]):
            nm = v["item_names"][it]
            if (st[L][j] != 0) != (nm in txt):
                raise ViewsError("lean sentence %s and E1 disagree on %s" % (L, it))
    _forbidden([v["headline"]["text"]] + v["flags"] + list(v["lean"].values()) +
               [x["text"] for x in v["readings"]["lines"]] +
               [t for d in v["plain"].values() for t in d.values()] + list((v.get("sub_names") or {}).values()) +
               [x.get("source") or "" for x in v["views"]] + [x.get("name") or "" for x in v["views"]] +
               list(v.get("member_names", {}).values()) + list(v.get("situation_names", {}).values()))
    return v
