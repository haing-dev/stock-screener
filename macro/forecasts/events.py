"""The frozen event list (4.2) and the playbook cards (4.5 item 2): hashes checked before any step runs."""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
EVENTS_PATH = os.path.join(HERE, "events_v1.json")
EVENTS_SHA256 = "44348ca37914ddd1d15a8765914902f1db443f652eff97d57509a35c1582816c"   # 4.2

CARD_DIR = os.path.join(REPO, "docs", "research", "fable")
CARDS = {   # 4.5 item 2: file and full sha256 (prefix/suffix as written in 4.5; full values from the cards' git history)
    1: ("CARD_1.4_policy_liquidity.md", "6006f90130b5dfecd44fc9c0fd82033ba4fbbef06f940f0ec7872ade430b09ac"),
    2: ("CARD_1.4_regime_debt_cycle.md", "d854d13590fc7630abe5a4c1621ca8542110884da69ffe1e9bbb52d0800ea8bb"),
    3: ("CARD_1.4_relative_value_risk.md", "98c26278753380a2d266dd3f9cf4d280fd01f9cd70c7011de6aa5988156a10ab"),
    4: ("CARD_1.4_flows_volatility.md", "14af352b0a4382223fd7343ebfe19faefde1c5386729a2f3f1981e6ac3f2dd66"),
    5: ("CARD_1.4_commodity_balances.md", "a886c6288a82aca57013bdb70daa9fd03a3f652ee75c5b296f67c19b40bb6362"),
}
ANALYSTS = ["card1", "card2", "card3", "card4", "card5", "control"]
DECIDING_H = ("4", "to X", "X to X+5")          # 4.8 item 3: the deciding (4-week) windows
H_DAYS = {"4": 20, "13": 63, "52": 252}         # 4.3 item 1


class EventsDiffer(RuntimeError):
    """4.15: the events file's sha256 differs from 4.2: every step stops."""


class CardDiffers(RuntimeError):
    pass


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    with open(p, "rb") as f:
        return sha256_bytes(f.read())


def load(path=EVENTS_PATH, want=EVENTS_SHA256):
    """-> (events dict, sha256). Raises EventsDiffer when the file's sha256 is not the registered one."""
    with open(path, "rb") as f:
        b = f.read()
    h = sha256_bytes(b)
    if h != want:
        raise EventsDiffer("EVENTS DIFFER: %s has sha256 %s, registered %s" % (path, h, want))
    d = json.loads(b.decode("utf-8"))
    return d, h


VOID_PATH = os.path.join(HERE, "void.json")


def void_spec(path=VOID_PATH):
    """macro/forecasts/void.json -> (set of void event ids, set of refused series names)."""
    if not os.path.exists(path):
        return set(), set()
    d = json.load(open(path))
    return set(d.get("void", [])), set(d.get("refused_series", []))


def effective(events, path=VOID_PATH):
    """The events a cycle works with (4.20 item 5): voided events removed, refused series removed from the series
    list. The file itself and its sha256 are unchanged; this is a view of it."""
    void, refused = void_spec(path)
    out = dict(events)
    out["events"] = [e for e in events["events"] if e["id"] not in void]
    out["series"] = {k: v for k, v in events["series"].items() if k not in refused}
    for e in out["events"]:
        bad = [s for s in e["series"] if s in refused]
        if bad:
            raise ValueError("event %s reads refused series %s but is not void" % (e["id"], bad))
    return out


def hlabel(h):
    """Horizon as stored in the ledger: '4', '13', '52' or the window's own label ('to X', ...)."""
    return str(h)


def items(ev):
    """(event, horizon label) pairs of one event, in file order."""
    return [hlabel(h) for h in ev["horizons"]]


def card_text(k, card_dir=CARD_DIR):
    """Card k's text; CardDiffers if its sha256 is not the registered one."""
    fn, want = CARDS[k]
    p = os.path.join(card_dir, fn)
    with open(p, "rb") as f:
        b = f.read()
    h = sha256_bytes(b)
    if h != want:
        raise CardDiffers("CARD DIFFERS: %s sha256 %s, registered %s" % (fn, h, want))
    return b.decode("utf-8"), h


def card_cut(text):
    """4.5 item 2 (S11): from the first line beginning '## 2. ' to the first line beginning '## 5. ' (excluded)."""
    lines = text.split("\n")
    a = next(i for i, l in enumerate(lines) if l.startswith("## 2. "))
    b = next(i for i, l in enumerate(lines) if i > a and l.startswith("## 5. "))
    return "\n".join(lines[a:b]).rstrip("\n")


def card_title(text):
    """The card's title (its first line without '# ')."""
    return text.split("\n", 1)[0].lstrip("#").strip()


def card_questions(text):
    """Numbered items of section 5 (the analyst layer), as worded in the card: {n: text}."""
    lines = text.split("\n")
    a = next(i for i, l in enumerate(lines) if l.startswith("## 5. "))
    b = next(i for i, l in enumerate(lines) if i > a and l.startswith("## "))
    out = {}
    for l in lines[a + 1:b]:
        m = re.match(r"^(\d+)\.\s+(.*)$", l)
        if m:
            out[int(m.group(1))] = m.group(2).strip()
    return out


def logged_only_for(events, k):
    """The logged-only questions of card k: [(qid, label, card wording)]. qid e.g. 'card1-Q4'."""
    text, _ = card_text(k)
    qs = card_questions(text)
    out = []
    for x in events["logged_only"]:
        m = re.match(r"^card(\d)-Q(\d+)\s*(.*)$", x["question"])
        if m and int(m.group(1)) == k:
            n = int(m.group(2))
            out.append(("card%d-Q%d" % (k, n), x["question"], qs.get(n, "")))
    return out
