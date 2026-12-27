"""Packs on standard input (4.5 items 2-3): task text (words fixed by 4.5 item 3), playbook block (playbook analysts
only: sections 2-4 of the card, verbatim, cut by the rule of 4.5 item 2), data sheet, questions, free questions. Also
the fixed texts of the scenario run (4.9) and of the monthly read's writer and AI check (4.11), registered with the
code (the protocol fixes their rules, not their words)."""
import hashlib

from . import events as E

PINNED_MODEL = "claude-opus-5-5"            # 4.5 items 3 and 9; changes only by a logged code version
SYSTEM_PROMPT = ("You answer forecasting questions about markets. You have no tools. Reply with exactly the JSON "
                 "object the task asks for and nothing else.")
HLABEL = {"4": "4 weeks", "13": "13 weeks", "52": "52 weeks"}
HBACK = {v: k for k, v in HLABEL.items()}

TASK = """=== TASK ===
You are a market forecaster. It is the close of trading on {o} (New York). You have no tools, no internet and no
information except what is written below. Use only what is written below and what you knew before {o}. You may
name scheduled future dates (meetings, releases, expiries) and dates asked for in the free questions.
For each question, give the probability (a number from 0 to 1) that the stated event happens, for each horizon
listed with it. Beside each question are two rates from history: how often the event happened from all past dates
since 1990 or the start of its data ("usual rate"), and how often it happened when the 12-month move pointed the
same way as today ("rate after a move like today's"). You may use them or depart from them.
Reply with exactly one JSON object and no other text:
{{"answers": [{{"id": "<question id>", "h": "<horizon label>", "p": <number>, "why": "<at most 200 characters>"}}],
 "free": [{{"id": "<logged-only question id>", "text": "<at most 600 characters>"}}]}}
One entry in "answers" per question and horizon. "why" may be empty. "free" only if free questions are listed."""

PLAYBOOK_HEAD = """=== PLAYBOOK ===
You follow the playbook below. It was written in November 2026 from recorded interviews ({title}); it is a
summary, not the investors' own words. Use it as your way of reading markets."""


def hlabel(hl):
    return HLABEL.get(hl, hl)


def questions_for(analyst, events, sheet):
    """[(event id, hl)] the analyst answers this cycle, in file order (only horizons asked on the sheet)."""
    asked = {e["id"]: [h["h"] for h in e["horizons"]] for e in sheet["events"]}
    out = []
    for ev in events["events"]:
        if analyst not in ev["answered_by"] or ev["id"] not in asked:
            continue
        out.extend((ev["id"], hl) for hl in asked[ev["id"]])
    return out


def build(analyst, events, sheet, sheet_md):
    """-> (pack text, card sha256 or '', items [(eid, hl)], free [(qid, label, wording)])."""
    o = sheet["header"]["origin"]
    parts = [TASK.format(o=o)]
    card_sha = ""
    free = []
    if analyst != "control":
        k = int(analyst[-1])
        text, card_sha = E.card_text(k)
        parts.append(PLAYBOOK_HEAD.format(title=E.card_title(text)) + "\n" + E.card_cut(text))
        free = E.logged_only_for(events, k)
    parts.append("=== DATA SHEET ===\n" + sheet_md.rstrip("\n"))
    items = questions_for(analyst, events, sheet)
    by = {e["id"]: e for e in sheet["events"]}
    q = ["=== QUESTIONS ==="]
    for eid, hl in items:
        e = by[eid]
        hz = next(h for h in e["horizons"] if h["h"] == hl)
        q.append("%s | %s | %s | %s (about) | usual rate %s | rate after a move like today's %s (today: %s)" % (
            eid, e["sentence"], hlabel(hl), hz["due_about"], hz["usual_rate"], hz["trend_rate"], hz["today"]))
    parts.append("\n".join(q))
    if free:
        parts.append("=== FREE QUESTIONS ===\n" + "\n".join("%s | %s" % (qid, w) for qid, _l, w in free))
    return "\n\n".join(parts) + "\n", card_sha, items, free


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ scenario run (4.9)
SCENARIO_TASK = """=== TASK ===
It is the close of trading on {o} (New York). You have no tools and no information except what is written below.
Below are a data sheet and a table of six forecasters' logged probabilities for this cycle's events. Write 2 or 3
scenarios for the next 52 weeks. Each scenario:
- "name": at most 8 words;
- "story": at most 60 words, plain words;
- "components": 2 to 5 items {{"id": "<event id>", "outcome": "yes" | "no"}}, each an event listed in the table with a
  52-week horizon, and the outcome the scenario requires; no two scenarios may have the same components;
- "p": the probability that every component happens as stated (a number from 0 to 1);
- "priced": 1 to 3 items {{"id": "<tile id>", "sentence": "<one sentence>"}}: tiles of the board's "priced" group on
  the sheet, saying what prices assume against the scenario;
- "wrong_if": what would prove it wrong, at most 40 words;
- "assets": 1 to 3 asset names it would hit (text).
Reply with exactly one JSON object and no other text: {{"scenarios": [ ... ]}}"""


def scenario_pack(sheet, sheet_md, table):
    rows = ["=== FORECASTERS' LOGGED PROBABILITIES (event | horizon | card1 card2 card3 card4 card5 control) ==="]
    for (eid, hl), ps in sorted(table.items()):
        rows.append("%s | %s | %s" % (eid, hlabel(hl), " ".join("-" if ps.get(a) is None else "%.3f" % ps[a]
                                                                 for a in E.ANALYSTS)))
    return "\n\n".join([SCENARIO_TASK.format(o=sheet["header"]["origin"]), "=== DATA SHEET ===\n" + sheet_md.rstrip(),
                        "\n".join(rows)]) + "\n"


# ------------------------------------------------------------------ monthly read (4.11)
READ_WRITER = """=== TASK ===
Write this month's read from the pack below. Nine blocks, in this order, each starting with its heading line exactly
as given here:
{headings}
Write blocks 1 to 8 in plain words, 30 to 150 words each; write block 9 as the single line
"{{{{block9}}}}" (the script fills it). Write EVERY number, date or percent as a token {{{{name}}}} taken from the pack's
"tokens" (never write a digit yourself). Quotes and record lines only by their tokens; never write a quotation mark.
The tokens listed in the pack's "board_tokens" are this run's board as the data sheet shows it (the 12 group scores
and the tiles of classes A and B); they are pack items like any other, to be written only as tokens.
No call: no advice to buy, sell, hold or change anything. No sentence without a pack item behind it. Do not use these
words or any of these forms of them: {banned}. Block 8 must name every scoreboard row the pack marks "behind" by its token and end with exactly:
"{standing}"
Reply with the nine blocks only."""

READ_CHECK = """=== TASK ===
Below are a pack of facts and a text written from it. Check the text. It fails if any sentence is not supported by a
pack item, if it adds a call (advice to buy, sell, hold or change anything), or if it hides a loss or a result marked
"behind" that the pack shows. Reply with exactly one JSON object and no other text:
{"pass": true | false, "failures": ["<short reason>", ...]}"""
