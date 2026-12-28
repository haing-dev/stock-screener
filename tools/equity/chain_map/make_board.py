#!/usr/bin/env python3
"""Chain map draft -> Whiteboard elements.

Reads the draft spine (docs/research/equity/newsys/chain_map/CHAIN_SPINE_DRAFT_*.json), lays the steps out as
two streams that meet in the data center, and writes one JSON file per board document (board/meta and
elements/<id>) into OUT_DIR, ready for the artifact database of a Whiteboard. It prints counts and layout checks.

A reading aid for a draft: it settles no rule and reads no price, no return and no signal. The names in the
spine are from public knowledge. A board that people have changed is never rebuilt from these files.

Usage: python3 tools/equity/chain_map/make_board.py SPINE.json OUT_DIR
"""
import json
import math
import os
import sys

BW = 248          # block width
G = 24            # gap between neighbours
AG = 64           # gap where an arrow runs between two shapes
P = 24            # padding inside a section
TITLE_OFF = 28    # a section's title stands this far above its box
HEAD_GAP = 52     # a section starts this far under a heading
SMALL = 14
LARGE = 28
LINE = {14: 20, 16: 22, 28: 38, 48: 65}

# layout of each stage: rows of step ids (None = empty cell), gap between columns, gaps between rows
LAYOUT = {
    "A1": {"rows": [["s01", "s02"], ["s03", "s04"]], "colgap": G, "rowgaps": [G]},
    "A2": {"rows": [["s05", "s06"], ["s07", "s08"]], "colgap": G, "rowgaps": [G]},
    "A3": {"rows": [["s09"], ["s10"], ["s11"]], "colgap": G, "rowgaps": [G, G]},
    "A4": {"rows": [["s12", "s13"], ["s15", "s14"]], "colgap": AG, "rowgaps": [AG]},
    "A5": {"rows": [["s16", "s19"], ["s17", "s20"], ["s18", None]], "colgap": G, "rowgaps": [G, G]},
    "A6": {"rows": [["s21", "s22"], ["s24", "s23"]], "colgap": AG, "rowgaps": [AG]},
    "B1": {"rows": [["s25", "s26"], ["s27", "s28"], ["s29", "s30"]], "colgap": AG, "rowgaps": [G, G]},
    "B2": {"rows": [["s31", "s32"], ["s33", "s34"], ["s35", "s36"]], "colgap": AG, "rowgaps": [G, G]},
    "B3": {"rows": [["s37"], ["s38"], ["s39"]], "colgap": G, "rowgaps": [G, G]},
    "B4": {"rows": [["s40"], ["s41"]], "colgap": G, "rowgaps": [G]},
    "B5": {"rows": [["s42"], ["s43"], ["s44"]], "colgap": G, "rowgaps": [AG, AG]},
    "C2": {"rows": [["s46"], ["s47"], ["s48"]], "colgap": G, "rowgaps": [G, G]},
}
# which side an arrow leaves and enters, by (from, to)
SIDES = {
    ("A5", "C1"): ("bottom", "top"), ("A6", "C1"): ("bottom", "top"),
    ("B3", "C1"): ("top", "bottom"), ("B4", "C1"): ("top", "bottom"), ("B5", "C1"): ("top", "bottom"),
    ("s13", "s14"): ("bottom", "top"), ("s22", "s23"): ("bottom", "top"),
    ("s42", "s43"): ("bottom", "top"), ("s43", "s44"): ("bottom", "top"),
}


def wrap_lines(text, width_px, size, bold=False):
    """Lines a text needs at a width: about half its size for each letter, a little more when bold."""
    per = size * (0.57 if bold else 0.52)
    cpl = max(8, int(width_px // per))
    n = 0
    for para in text.split("\n"):
        words, cur = para.split(), 0
        lines = 1
        for w in words:
            need = len(w) if cur == 0 else cur + 1 + len(w)
            if need <= cpl:
                cur = need
            else:
                lines += 1
                cur = len(w)
        n += lines
    return n


def canon(name):
    return name.split(" (")[0].strip()


PREFIX = ["Chokepoint? "]   # the words every orange block carries; the spine can set them


def step_text(s):
    members = s.get("board_members") or ", ".join(s.get("companies", []))
    parts = ["**%s**" % s["name"], members]
    if s.get("chokepoint"):
        parts.append(PREFIX[0] + s["chokepoint"]["board_note"])
    return "\n".join(p for p in parts if p)


def step_height(s, w=BW):
    inner = w - 30
    members = s.get("board_members") or ", ".join(s.get("companies", []))
    n = wrap_lines(s["name"], inner, SMALL, bold=True)
    if members:
        n += wrap_lines(members, inner, SMALL)
    if s.get("chokepoint"):
        n += wrap_lines(PREFIX[0] + s["chokepoint"]["board_note"], inner, SMALL)
    h = n * LINE[SMALL] + 32
    return int(math.ceil(h / 4.0) * 4)


def main():
    spine_path, out_dir = sys.argv[1], sys.argv[2]
    spine = json.load(open(spine_path, encoding="utf-8"))
    PREFIX[0] = spine.get("board_note_prefix", PREFIX[0])
    steps = {s["id"]: s for s in spine["steps"]}
    stages = {s["id"]: s for s in spine["stages"]}
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        if f.endswith(".json"):
            os.remove(os.path.join(out_dir, f))

    # ---- counts -------------------------------------------------------------------------------------------
    companies = sorted({canon(c) for s in spine["steps"] for c in s.get("companies", [])})
    chokes = [s for s in spine["steps"] if s.get("chokepoint")]
    chokes_a = [s for s in chokes if s["stage"].startswith("A")]
    chokes_b = [s for s in chokes if s["stage"].startswith("B")]
    in_layout = [c for st in LAYOUT.values() for row in st["rows"] for c in row if c]
    assert sorted(in_layout + ["s45"]) == sorted(steps), "every step is placed exactly once"
    for l in spine["links"]:
        for end in (l["from"], l["to"]):
            assert end in steps or end in stages, "link end %s is not a step or a stage" % end

    # ---- size of every stage ------------------------------------------------------------------------------
    geo = {}
    for sid, lay in LAYOUT.items():
        rows = lay["rows"]
        ncols = max(len(r) for r in rows)
        rh = [max(step_height(steps[c]) for c in r if c) for r in rows]
        w = ncols * BW + (ncols - 1) * lay["colgap"] + 2 * P
        h = sum(rh) + sum(lay["rowgaps"]) + 2 * P
        geo[sid] = {"w": w, "h": h, "rh": rh, "ncols": ncols}

    # ---- header -------------------------------------------------------------------------------------------
    title = "AI hardware and power chain: draft map v0.1"
    desc = ("Two streams meet in the data center: the hardware that goes into a rack (top) and the power and "
            "building around it (bottom). %d steps, %d companies. Orange = suspected chokepoint: %d in hardware, "
            "%d in power and building. Drafted %s from general knowledge up to mid-2026; only the chokepoint "
            "notes are sourced. Mark what is wrong or missing."
            % (len(steps), len(companies), len(chokes_a), len(chokes_b), spine.get("date_words", spine["date"])))
    DESC_WRAP = 2860
    desc_lines = wrap_lines(desc, DESC_WRAP, LARGE)
    desc_y = 84
    label_a_y = desc_y + desc_lines * LINE[LARGE] + 44
    a_top = label_a_y + LINE[LARGE] + HEAD_GAP

    # ---- row A --------------------------------------------------------------------------------------------
    pair_h = geo["A1"]["h"] + HEAD_GAP + geo["A2"]["h"]
    a_span = max([pair_h] + [geo[k]["h"] for k in ("A3", "A4", "A5", "A6")])
    a_mid = a_top + a_span / 2.0
    pos = {}
    x = 0
    pos["A1"] = (x, int(a_mid - pair_h / 2.0))
    pos["A2"] = (x, pos["A1"][1] + geo["A1"]["h"] + HEAD_GAP)
    x += geo["A1"]["w"] + AG
    for k, gap in (("A3", AG), ("A4", AG), ("A5", G), ("A6", 0)):
        pos[k] = (x, int(a_mid - geo[k]["h"] / 2.0))
        x += geo[k]["w"] + gap
    a_right = pos["A6"][0] + geo["A6"]["w"]
    a_bottom = a_top + a_span

    # ---- the data center ----------------------------------------------------------------------------------
    dc = {"x": pos["A5"][0], "y": int(a_bottom + 72), "w": a_right - pos["A5"][0], "h": 112}
    dc_cx = dc["x"] + dc["w"] / 2.0
    dc_cy = dc["y"] + dc["h"] / 2.0

    # ---- row B --------------------------------------------------------------------------------------------
    b_top = dc["y"] + dc["h"] + 72 + TITLE_OFF
    b_span = max(geo[k]["h"] for k in ("B1", "B2", "B3", "B4", "B5"))
    b_mid = b_top + b_span / 2.0
    # cooling sits under the middle of the data center; the row is packed leftward from there
    b4x = int(dc_cx - geo["B4"]["w"] / 2.0)
    pos["B4"] = (b4x, int(b_mid - geo["B4"]["h"] / 2.0))
    pos["B3"] = (b4x - G - geo["B3"]["w"], int(b_mid - geo["B3"]["h"] / 2.0))
    pos["B5"] = (b4x + geo["B4"]["w"] + G, int(b_mid - geo["B5"]["h"] / 2.0))
    b2x = pos["B3"][0] - AG - geo["B2"]["w"]
    b1x = b2x - AG - geo["B1"]["w"]
    assert b1x >= 0, "row B fits under row A"
    pos["B2"] = (b2x, int(b_mid - geo["B2"]["h"] / 2.0))
    pos["B1"] = (b1x, int(b_mid - geo["B1"]["h"] / 2.0))
    b_right = pos["B5"][0] + geo["B5"]["w"]
    b_bottom = b_top + b_span
    label_b_y = int(b_top - HEAD_GAP - LINE[LARGE])

    # ---- right column: questions, buyers, rules ------------------------------------------------------------
    rx = max(a_right, b_right) + AG
    pos["C2"] = (rx, int(dc_cy - geo["C2"]["h"] / 2.0))
    q_y0 = a_top - TITLE_OFF
    rules_y = pos["C2"][1] + geo["C2"]["h"] + HEAD_GAP

    # ---- elements, back to front --------------------------------------------------------------------------
    els, order = {}, []
    counter = [0]

    def add(el):
        counter[0] += 1
        eid = "e%d" % counter[0]
        els[eid] = el
        order.append(eid)
        return eid

    ids = {}
    for sid in ("A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2", "B3", "B4", "B5", "C2"):
        px, py = pos[sid]
        ids[sid] = add({"type": "container", "x": px, "y": py, "w": geo[sid]["w"], "h": geo[sid]["h"],
                        "color": "gray", "text": stages[sid]["name"]})
    rects = {}
    for sid, lay in LAYOUT.items():
        px, py = pos[sid]
        y = py + P
        for ri, row in enumerate(lay["rows"]):
            for ci, c in enumerate(row):
                if not c:
                    continue
                bx = px + P + ci * (BW + lay["colgap"])
                s = steps[c]
                el = {"type": "shape", "kind": "rounded", "x": bx, "y": y, "w": BW, "h": geo[sid]["rh"][ri],
                      "color": "orange" if s.get("chokepoint") else "gray", "size": "small",
                      "textAlign": "left", "text": step_text(s)}
                ids[c] = add(el)
                rects[c] = (bx, y, BW, geo[sid]["rh"][ri], sid)
            y += geo[sid]["rh"][ri] + (lay["rowgaps"][ri] if ri < len(lay["rowgaps"]) else 0)
    ids["C1"] = ids["s45"] = add({"type": "shape", "kind": "rounded", "x": dc["x"], "y": dc["y"], "w": dc["w"],
                                  "h": dc["h"], "color": "gray", "size": "large",
                                  "text": "**The data center**\n" + steps["s45"]["board_members"]})

    add({"type": "text", "x": 0, "y": 0, "text": title, "size": "title"})
    add({"type": "text", "x": 0, "y": desc_y, "text": desc, "size": "large", "wrap": DESC_WRAP})
    add({"type": "text", "x": 0, "y": label_a_y, "text": spine["streams"][0]["name"], "size": "large"})
    add({"type": "text", "x": pos["B1"][0], "y": label_b_y, "text": spine["streams"][1]["name"], "size": "large"})
    add({"type": "text", "x": rx, "y": q_y0, "text": "Open questions", "size": "large", "groups": ["g1"]})
    q_bottom = q_y0
    for i, q in enumerate(spine["open_questions"]):
        qy = q_y0 + 60 + i * 100
        add({"type": "text", "x": rx, "y": qy, "wrap": 360, "text": q["q"], "groups": ["g1"]})
        add({"type": "text", "x": rx, "y": qy + 30, "wrap": 360, "text": "", "placeholder": q["placeholder"],
             "groups": ["g1"]})
        q_bottom = qy + 30 + 2 * LINE[16]
    add({"type": "text", "x": rx, "y": rules_y, "text": "Rules that hit many steps", "size": "large"})
    rules_text = "\n".join("- " + r["text"] for r in spine["rules"])
    add({"type": "text", "x": rx, "y": rules_y + 54, "wrap": 360, "text": rules_text})

    n_arrows = 0
    for l in spine["links"]:
        fs, ts = SIDES.get((l["from"], l["to"]), ("right", "left"))
        add({"type": "arrow", "from": ids[l["from"]], "to": ids[l["to"]], "fromSide": fs, "toSide": ts})
        n_arrows += 1

    # ---- checks -------------------------------------------------------------------------------------------
    problems = []
    names = list(rects)
    for i in range(len(names)):
        ax, ay, aw, ah, _ = rects[names[i]]
        for j in range(i + 1, len(names)):
            bx, by, bw, bh, _ = rects[names[j]]
            if ax < bx + bw + G - 1 and bx < ax + aw + G - 1 and ay < by + bh + G - 1 and by < ay + ah + G - 1:
                problems.append("blocks closer than %d: %s %s" % (G, names[i], names[j]))
    for c, (bx, by, bw, bh, sid) in rects.items():
        px, py = pos[sid]
        if not (bx >= px + P and by >= py + P and bx + bw <= px + geo[sid]["w"] - P
                and by + bh <= py + geo[sid]["h"] - P):
            problems.append("block %s is not %d inside its section" % (c, P))
    secs = [(k, pos[k][0], pos[k][1] - TITLE_OFF, geo[k]["w"], geo[k]["h"] + TITLE_OFF) for k in pos]
    secs.append(("C1", dc["x"], dc["y"], dc["w"], dc["h"]))
    for i in range(len(secs)):
        for j in range(i + 1, len(secs)):
            a, b = secs[i], secs[j]
            if a[1] < b[1] + b[3] + G - 1 and b[1] < a[1] + a[3] + G - 1 and a[2] < b[2] + b[4] + G - 1 \
                    and b[2] < a[2] + a[4] + G - 1:
                problems.append("sections closer than %d: %s %s" % (G, a[0], b[0]))
    if q_bottom > pos["C2"][1] - TITLE_OFF - G:
        problems.append("open questions reach the buyers section")
    if label_b_y < a_bottom + G:
        problems.append("the label of row B touches row A")
    for l in spine["links"]:
        if l["level"] != "step":
            continue
        ax, ay, aw, ah, _ = rects[l["from"]]
        bx, by, bw, bh, _ = rects[l["to"]]
        gap = max(bx - (ax + aw), ax - (bx + bw), by - (ay + ah), ay - (by + bh))
        if gap < AG:
            problems.append("arrow %s -> %s has only %d of room" % (l["from"], l["to"], gap))
    width = rx + 360
    height = max(b_bottom, rules_y + 54 + len(spine["rules"]) * LINE[16])

    # ---- write --------------------------------------------------------------------------------------------
    meta = {"v": 1, "title": title, "order": order}
    json.dump(meta, open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for eid, el in els.items():
        json.dump(el, open(os.path.join(out_dir, "%s.json" % eid), "w", encoding="utf-8"), ensure_ascii=False)
    manifest = [{"path": "board/meta", "file": "meta.json"}] + \
               [{"path": "elements/%s" % eid, "file": "%s.json" % eid} for eid in order]
    json.dump(manifest, open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8"), indent=1)

    kinds = {}
    for el in els.values():
        kinds[el["type"]] = kinds.get(el["type"], 0) + 1
    print("steps %d, stages %d, companies %d (unique names), links %d (stage %d, step %d)" % (
        len(steps), len(stages), len(companies), len(spine["links"]),
        sum(1 for l in spine["links"] if l["level"] == "stage"),
        sum(1 for l in spine["links"] if l["level"] == "step")))
    print("suspected chokepoints %d (hardware %d, power and building %d), with a source %d" % (
        len(chokes), len(chokes_a), len(chokes_b), sum(1 for s in chokes if s["chokepoint"].get("source"))))
    print("elements %d %s; arrows %d" % (len(els), json.dumps(kinds, sort_keys=True), n_arrows))
    print("board about %d x %d; description %d characters, %d lines" % (width, height, len(desc), desc_lines))
    print("largest document %d bytes; all documents %d bytes" % (
        max(len(json.dumps(e, ensure_ascii=False).encode("utf-8")) for e in els.values()),
        sum(len(json.dumps(e, ensure_ascii=False).encode("utf-8")) for e in els.values())))
    print("layout problems: %d" % len(problems))
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
