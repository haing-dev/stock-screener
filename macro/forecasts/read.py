"""Monthly read (4.11): a pack of tokens built by script, a writer run (Opus, no tools), a script check, an AI check,
and the script's own sentences as the fallback. The model never writes a number, a quote or a record line: every one
is a token {{name}} from the pack. Stored as reads/YYYY-MM.md and reads/YYYY-MM.json on monitor-record."""
import json
import re

from . import ai as AI, prompts as P
from .score import STANDING

HEADINGS = ["Where the views lean and where they split", "Risk situations that are on",
            "Risk situations close to switching on", "Opportunities", "Moves", "What would change the picture",
            "Scenario box (judgement, scored live, no history)", "Scoreboard so far", "What changed since last month"]
BANNED = ["buy", "sell", "should", "must", "will", "guarantee", "certain", "bullish", "bearish", "hawkish", "dovish",
          "regime", "alpha", "sharpe", "brier", "drawdown", "risk-on", "risk-off", "basis point", "skew", "convexity",
          "tailwind", "headwind"]
# check S7: the forms of each banned word are refused too (whole words, any case)
BANNED_FORMS = {
    "buy": ["buy", "buys", "buying", "bought", "buyer", "buyers"],
    "sell": ["sell", "sells", "selling", "sold", "seller", "sellers", "sell-off", "selloff"],
    "should": ["should", "shouldn't"], "must": ["must", "mustn't"], "will": ["will", "won't", "it'll", "they'll"],
    "guarantee": ["guarantee", "guarantees", "guaranteed", "guaranteeing"],
    "certain": ["certain", "certainly", "certainty", "uncertain"],
    "bullish": ["bullish", "bull"], "bearish": ["bearish", "bear"], "hawkish": ["hawkish", "hawk", "hawks"],
    "dovish": ["dovish", "dove", "doves"], "regime": ["regime", "regimes"], "alpha": ["alpha", "alphas"],
    "sharpe": ["sharpe"], "brier": ["brier"], "drawdown": ["drawdown", "drawdowns"],
    "risk-on": ["risk-on", "risk on"], "risk-off": ["risk-off", "risk off"], "basis point": ["basis point", "basis points"],
    "skew": ["skew", "skews", "skewed", "skewness"], "convexity": ["convexity", "convex"],
    "tailwind": ["tailwind", "tailwinds"], "headwind": ["headwind", "headwinds"]}
# R6 (recheck): the writer is told every form the script refuses, in the order of BANNED, each form once
BANNED_ALL = [x for w in BANNED for x in BANNED_FORMS.get(w, [w])]
TOKEN = re.compile(r"\{\{([A-Za-z0-9_]+)\}\}")
SCRIPT_NOTE = "written by script this month"


def heading(i):
    return "## %d. %s" % (i, HEADINGS[i - 1])


class Pack:
    def __init__(self):
        self.tokens, self.blocks, self.behind, self.block9, self.board = {}, {}, [], [], []

    def tok(self, name, value):
        name = re.sub(r"[^A-Za-z0-9_]", "_", name)
        self.tokens[name] = str(value)
        return "{{%s}}" % name


def _pct(x):
    return "n/a" if x is None else "%.0f%%" % (100 * float(x))


def board_tokens(pk, board):
    """4.20 item 9 (R5) / 4.11 item 2: the board as the data sheet shows it (sheet.board_block: tiles of class A or B,
    the 12 group scores), every figure a token; no other board figure. Tokens:
      board_asof                 the date the board was read for this run
      board_group_<group>        group score 0-100 as on the sheet ('n/a' where the sheet has none)
      board_tile_<id>            the tile's line as on the sheet (name, what, value and unit, score, fifth, data month,
                                 age, group)
      board_tile_<id>_value / _score / _fifth / _month   its parts
    A missing board (no raw store, or the board could not be computed) gives one token, board_note. -> list of names."""
    t = pk.tok
    names = []
    if not board:
        t("board_note", "the board could not be read in this run")
        return ["board_note"]
    if board.get("asof") is not None:
        t("board_asof", board["asof"])
        names.append("board_asof")
    for g, v in sorted((board.get("group_scores") or {}).items()):
        n = "board_group_%s" % g
        t(n, "n/a" if v is None else v)
        names.append(re.sub(r"[^A-Za-z0-9_]", "_", n))
    for x in board.get("tiles") or []:
        if x.get("cls") not in ("A", "B"):              # classes A-B only (the sheet's rule); C and L never enter
            continue
        k = "board_tile_%s" % x["id"]
        val = "%s %s" % (x.get("value"), x.get("unit", "")) if x.get("unit") else "%s" % (x.get("value"),)
        line = "%s | %s | value %s | score %s (fifth %s) | data month %s, age %s | group %s" % (
            x.get("name"), x.get("what"), val, x.get("score"), x.get("fifth"), x.get("data_month"), x.get("age"),
            x.get("group"))
        for suf, v in (("", line), ("_value", val), ("_score", x.get("score")), ("_fifth", x.get("fifth")),
                       ("_month", x.get("data_month"))):
            t(k + suf, v)
            names.append(re.sub(r"[^A-Za-z0-9_]", "_", k + suf))
    return names


def build_pack(f):
    """f = facts (dict, see collect()). -> Pack. Every number in a block is a token."""
    pk = Pack()
    t = pk.tok
    pk.board = board_tokens(pk, f.get("board"))       # 4.20 item 9 (R5): tokens only; no block of its own (4.11 item 3)
    # 1 views
    v = f.get("views") or {}
    lean = v.get("lean") or []
    split = v.get("split") or []
    s1 = ["The views were last read for %s." % t("views_month", v.get("month", "n/a"))]
    s1 += ["Taken together they lean %s on %s." % (x["dir"], t("lean_%d" % k, x["item"])) for k, x in enumerate(lean[:4], 1)]
    s1 += ["They split on %s." % ", ".join(t("split_%d" % k, x) for k, x in enumerate(split[:4], 1))] if split else \
        ["They do not split on any item."]
    pk.blocks[1] = " ".join(s1)
    # 2-4 situations
    sits = f.get("situations") or []
    for b, kind, which in ((2, "risk", "on"), (3, "risk", "close"), (4, "opportunity", "on_or_close")):
        rows = [s for s in sits if s["kind"] == kind and (s["state"] == which or
                                                          (which == "on_or_close" and s["state"] in ("on", "close")))]
        if not rows:
            pk.blocks[b] = {2: "No risk situation is on this month.", 3: "No risk situation is close to switching on.",
                            4: "No opportunity situation is on or close to switching on."}[b]
            continue
        parts = []
        for s in rows:
            sid = s["id"]
            q = [t("quote_%s_%d" % (sid, k), '"%s"' % x) for k, x in enumerate(s.get("quotes", [])[:2], 1)]
            rec = t("record_%s" % sid, s.get("record", "no record line"))
            beh = t("behaving_%s" % sid, s.get("behaving") or "not read")
            parts.append("%s (%s) is %s. %s Its record: %s. Behaving: %s." % (
                t("name_%s" % sid, s["name"]), t("id_%s" % sid, sid), "on" if s["state"] == "on" else "close to switching on", " ".join(q), rec, beh))
        pk.blocks[b] = " ".join(parts)
    # 5 moves
    pk.tokens["baseline_mix"] = "60/40"
    pk.blocks[5] = "No move is active; the monitor portfolio is the %s baseline." % "{{baseline_mix}}"
    # 6 what would change
    ch = f.get("changes_pending") or []
    s6 = []
    for k, x in enumerate(ch, 1):                    # every number by token (check S6: no bare digits)
        if x.get("change") == "on":
            s6.append("%s would switch on if every leg reached %s (%s)." % (
                t("near_name_%d" % k, x["name"]), t("near_thr_%d" % k, x["threshold"]), t("near_%d" % k, x["detail"])))
        elif x.get("change") == "off":
            s6.append("%s would switch off if a leg fell below %s (%s)." % (
                t("near_name_%d" % k, x["name"]), t("near_thr_%d" % k, x["threshold"]), t("near_%d" % k, x["detail"])))
        else:
            s6.append("%s: %s." % (t("near_what_%d" % k, x.get("what", "")), t("near_%d" % k, x.get("detail", ""))))
    for k, x in enumerate(f.get("views_near") or [], 1):  # 4.11 item 3 (6): views nearest to changing E1's lean
        s6.append("The views' joint lean on %s (now %s) would change if %s of %s views with a stance moved one step." % (
            t("vnear_item_%d" % k, x["item"]), t("vnear_now_%d" % k, x["now"]), t("vnear_k_%d" % k, x["k"]),
            t("vnear_n_%d" % k, x["n"])))
    pk.blocks[6] = " ".join(s6) or "No situation leg and no view is close to a change this month."
    # 7 scenarios
    sc = f.get("scenarios") or []
    fcm = f.get("forecast_means") or {}               # check S6: the newest cycle's logged means of the six analysts
    fc_line = ""
    if fcm.get("cycle"):
        for a, rows in sorted((fcm.get("means") or {}).items()):
            for eid, hl, p in rows:
                t("fc_%s_%s_%s" % (a, eid, hl.replace(" ", "_")), _pct(p))
        fc_line = " The newest forecast cycle, %s with origin %s, logged %s answers from %s analysts." % (
            t("fc_cycle", fcm["cycle"]), t("fc_origin", fcm.get("origin", "n/a")), t("fc_n", fcm.get("n", 0)),
            t("fc_analysts", len(fcm.get("means") or {})))
    pk.blocks[7] = ("Judgement, scored live, no history." + fc_line + " " + " ".join(
        "Scenario %s: %s, with a stated chance of %s." % (t("sc_n_%d" % k, k), t("sc_name_%d" % k, s["name"]),
                                                          t("sc_p_%d" % k, _pct(s["p"])))
        for k, s in enumerate(sc, 1))) if sc else ("Judgement, scored live, no history." + fc_line +
                                                   " No scenario was logged this cycle.")
    # 8 scoreboard
    rows = f.get("scoreboard") or []
    parts = []
    for k, r in enumerate(rows, 1):
        nm = t("score_%d" % k, "%s: %s" % (r["what"], r["line"]))
        if r.get("behind"):
            pk.behind.append("score_%d" % k)
        parts.append("%s." % nm)
    pk.blocks[8] = " ".join(parts + [STANDING])
    # 9 changes
    pk.block9 = f.get("changed") or ["Nothing changed since the last read that the script tracks."]
    pk.tokens["block9"] = "\n".join("- " + x for x in pk.block9)
    return pk


def script_text(pk):
    out = []
    for i in range(1, 10):
        out.append(heading(i))
        out.append(pk.blocks[i] if i <= 8 else "{{block9}}")
        out.append("")
    return "\n".join(out)


def _blocks(text):
    """-> list of (heading line, body) in order, or None if the headings are not the nine in order."""
    parts = re.split(r"^(## \d\. .*)$", text.strip(), flags=re.M)
    if parts and not parts[0].strip():
        parts = parts[1:]
    if len(parts) != 18:
        return None
    out = [(parts[k].strip(), parts[k + 1].strip()) for k in range(0, 18, 2)]
    if [h for h, _b in out] != [heading(i) for i in range(1, 10)]:
        return None
    return out


def check_text(text, pk, writer=True):
    """4.11 item 5. -> list of failures (empty = pass). writer=False skips the word limits (script fallback)."""
    fails = []
    bl = _blocks(text)
    if bl is None:
        return ["the nine blocks with the fixed headings, in order, are not there"]
    for i, (_h, body) in enumerate(bl, 1):
        names = TOKEN.findall(body)
        for n in names:
            if n not in pk.tokens:
                fails.append("block %d: token %s is not in the pack" % (i, n))
        bare = TOKEN.sub(" ", body)
        if re.search(r"\d", bare):
            fails.append("block %d: a digit outside a token" % i)
        if re.search(r"[\"\u201c\u201d]", bare):
            fails.append("block %d: a quotation mark outside a quote token" % i)
        low = bare.lower().replace("\u2019", "'")
        for w in BANNED:
            for form in BANNED_FORMS.get(w, [w]):
                if re.search(r"(?<![a-z'-])%s(?![a-z'-])" % re.escape(form), low):
                    fails.append("block %d: banned word '%s' (as '%s')" % (i, w, form))
                    break
        if i <= 8 and writer:
            n = len(re.findall(r"\S+", body))
            if not 30 <= n <= 150:
                fails.append("block %d: %d words (30-150)" % (i, n))
        if i == 9 and body.strip() != "{{block9}}":
            fails.append("block 9 must be the script's lines")
    b8 = bl[7][1]
    for n in pk.behind:
        if "{{%s}}" % n not in b8:
            fails.append("block 8: row marked behind (%s) missing" % n)
    if not b8.strip().endswith(STANDING):
        fails.append("block 8 does not end with the standing sentence")
    return fails


def fill(text, pk):
    return TOKEN.sub(lambda m: pk.tokens.get(m.group(1), m.group(0)), text)


def pack_json(pk):
    return {"tokens": pk.tokens, "script_blocks": pk.blocks, "behind": pk.behind, "block9": pk.block9,
            "board_tokens": pk.board}


def writer_prompt(pk):
    """The writer's prompt: the fixed text of prompts.READ_WRITER with the headings, every refused word form (R6) and
    the standing sentence, then the pack."""
    pj = json.dumps(pack_json(pk), sort_keys=True, ensure_ascii=False)
    return P.READ_WRITER.format(headings="\n".join(heading(i) for i in range(1, 10)), banned=", ".join(BANNED_ALL),
                                standing=STANDING) + "\n\n=== PACK ===\n" + pj + "\n"


def run(pk, guard_cap=AI.CAP_READ, run_fn=None):
    """Writer (+ one re-run), script check, AI check (+ one re-run), fallback. -> dict(text_shown, source, record)."""
    run_fn = run_fn or AI.run_once
    guard = AI.Guard(guard_cap)
    rec = {"writer": [], "script_check": None, "ai_check": [], "model_id": None}
    pj = json.dumps(pack_json(pk), sort_keys=True, ensure_ascii=False)
    wprompt = writer_prompt(pk)
    text = None
    for _ in range(2):
        try:
            raw = run_fn(wprompt, guard)
        except AI.CapReached:
            break
        rec["writer"].append(AI.subset(raw))
        try:
            ok, why, res = AI.check_run(raw)
        except (AI.ToolsPresent, AI.ModelChanged) as e:
            rec["stopped"] = str(e)
            break
        if ok:
            text = (res.get("result") or "").strip()
            rec["model_id"] = AI.main_model(res)
            break
    fallback = script_text(pk)
    rec["fallback_check"] = check_text(fallback, pk, writer=False)   # R5: the fallback passes with the board tokens in
    if text is None:
        return {"text_shown": fill(fallback, pk) + "\n" + SCRIPT_NOTE + "\n", "source": "script (writer failed)",
                "record": rec}
    fails = check_text(text, pk)
    rec["script_check"] = fails
    if fails:
        return {"text_shown": fill(fallback, pk) + "\n" + SCRIPT_NOTE + "\n", "source": "script (script check failed)",
                "record": rec}
    cprompt = P.READ_CHECK + "\n\n=== PACK ===\n" + pj + "\n\n=== TEXT ===\n" + fill(text, pk) + "\n"
    verdict = None
    for _ in range(2):
        try:
            raw = run_fn(cprompt, guard)
        except AI.CapReached:
            break
        rec["ai_check"].append(AI.subset(raw))
        try:
            ok, why, res = AI.check_run(raw)
        except (AI.ToolsPresent, AI.ModelChanged) as e:
            rec["stopped"] = str(e)
            break
        if ok:
            verdict = AI.parse_json_reply(res.get("result"))
            if isinstance(verdict, dict) and isinstance(verdict.get("pass"), bool):
                break
            verdict = None
    rec["ai_verdict"] = verdict
    if not verdict or verdict.get("pass") is not True:
        return {"text_shown": fill(fallback, pk) + "\n" + SCRIPT_NOTE + "\n", "source": "script (AI check failed or "
                "could not run)", "record": rec}
    return {"text_shown": fill(text, pk) + "\n", "source": "writer", "record": rec, "writer_text": text}
