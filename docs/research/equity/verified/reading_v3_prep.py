"""version 3 (A22): library files of the three added investors -> reader parts (private work area; counts only)"""
import json, os, re
SRC = "/mnt/user-data/uploads/Transcripts/Processed Transcripts/General Transcripts"
V3 = "/home/claude/said_work/v3"
LIB = [  # fragment of the library file name -> (part, investor, date override or None)
    ("David Einhorn - Full Q&A - Oxford Union", "EIN", "David Einhorn", None),
    ("pitches Solvay SA at Sohn 2024", "EIN", "David Einhorn", None),
    ("Sohn 2022 - An Investment Idea from David Einhorn", "EIN", "David Einhorn", None),
    ("(TIP548)", "BLO", "Chris Bloomstran", None), ("(RWH032)", "BLO", "Chris Bloomstran", None),
    ("(TIP625)", "BLO", "Chris Bloomstran", None), ("(TIP717)", "BLO", "Chris Bloomstran", None),
    ("(TIP810)", "BLO", "Chris Bloomstran", None), ("(RWH057)", "BLO", "Chris Bloomstran", None),
    ("Lecture 1 2005", "GRB", "Joel Greenblatt", "2005-12-31"), ("Lecture 2 2005", "GRB", "Joel Greenblatt", "2005-12-31"),
    ("Lecture 3 2005", "GRB", "Joel Greenblatt", "2005-12-31"), ("Lecture 4 2005", "GRB", "Joel Greenblatt", "2005-12-31"),
    ("Lecture 5 2005", "GRB", "Joel Greenblatt", "2005-12-31"),
    ("Legendary Investor and Author", "GRB", "Joel Greenblatt", None),
    ("(RWH037)", "GRB", "Joel Greenblatt", None), ("(RWH021)", "GRB", "Joel Greenblatt", None),
]
files = [f for f in os.listdir(SRC) if f.endswith(".txt")]
parts = {}
for frag, part, inv, date in LIB:
    hit = [f for f in files if frag in f]
    assert len(hit) == 1, (frag, len(hit))
    txt = open(os.path.join(SRC, hit[0]), encoding="utf-8", errors="replace").read()
    m = re.search(r"(?m)^upload date:\s*(\d{4}-\d{2}-\d{2})", txt[:1500])
    d = date or (m.group(1) if m else None)
    assert d, hit[0]
    txt = re.sub(r"(?m)^\[L\d+\]\s?", "", txt)                 # line anchors of the library copy (as in version 2)
    title = re.sub(r"[\\/:*?\"<>|]", " ", hit[0][:-4]).strip()
    name = "%s - %s - %s.md" % (inv, title, d)
    dd = os.path.join(V3, part, "docs"); os.makedirs(dd, exist_ok=True)
    open(os.path.join(dd, name), "w", encoding="utf-8").write(txt)
    os.makedirs(os.path.join(V3, part, "out"), exist_ok=True)
    parts.setdefault(part, {"investor": inv, "files": []})["files"].append(
        {"name": name, "bytes": len(txt.encode()), "words": len(txt.split()), "date": d, "panel": "RWH0" in frag and frag != "(RWH032)"})
json.dump(parts, open(os.path.join(V3, "parts.json"), "w"), indent=1, ensure_ascii=False)
for k, p in parts.items():
    f = p["files"]
    print("%-4s %-18s files %d  words %6d  dates %s .. %s  panels %d" % (k, p["investor"], len(f), sum(x["words"] for x in f),
          min(x["date"] for x in f), max(x["date"] for x in f), sum(1 for x in f if x["panel"])))
