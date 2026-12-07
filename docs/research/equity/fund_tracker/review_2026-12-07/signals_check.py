"""Fund tracker review: what the 'Accumulated this quarter' table is made of (public data, read-only).
Run from anywhere: CRASH_TRIAGE=<crash-triage clone> python3 signals_check.py"""
import csv, json, os
CT = os.environ.get("CRASH_TRIAGE", "../crash-triage")
BOOKS = [("biotech", "funds"), ("resources", "funds_resources"), ("energy", "funds_energy"), ("financials", "funds_financials"),
         ("tech", "funds_tech"), ("special", "funds_special"), ("generalist", "funds_generalist")]
T = dict(entries=0, tiny=0, fell=0, small=0, new=0, shown=0)
for book, d in BOOKS:
    j = json.load(open(f"{CT}/data/{d}/funds.json"))
    by = [b for a in j.get("intel", []) for b in a["by"]]
    tiny = sum(1 for b in by if b["w"] < 0.01)
    fell = sum(1 for b in by if b["a"] == "add" and b["dw"] < 0)
    small = sum(1 for b in by if b["a"] == "add" and abs(b["dw"]) < 0.0025)
    new = sum(1 for b in by if b["a"] == "new")
    T["entries"] += len(by); T["tiny"] += tiny; T["fell"] += fell; T["small"] += small; T["new"] += new; T["shown"] += len(j.get("funds", []))
    print("%-10s shown %2d | rows %2d | buyer entries %3d: under 1%% of the fund's book %3d; 'add' while the weight fell %2d; "
          "'add' that moved the weight < 0.25 pt %2d; new %2d | top rows: %s" % (
              book, len(j.get("funds", [])), len(j.get("intel", [])), len(by), tiny, fell, small, new,
              " | ".join("%s x%d (%s)" % (a["t"], a["buyers"], "+".join("%.1f%%" % (100 * b["w"]) for b in a["by"][:5])) for a in j.get("intel", [])[:5])))
print("ALL        shown %d | buyer entries %d: under 1%% of the book %d (%.0f%%); 'add' while the weight fell %d (%.0f%%)" % (
    T["shown"], T["entries"], T["tiny"], 100 * T["tiny"] / T["entries"], T["fell"], 100 * T["fell"] / T["entries"]))
# biotech: how many 'accumulated' names had an IPO or a priced offering inside the 13F quarter (crash-triage data/raises)
J = json.load(open(f"{CT}/data/funds/funds.json")); per = J["period"]
q0 = "%s-%02d-01" % (per[:4], int(per[5:7]) - 2)
uni = priced = ipo = either = 0
for a in J["intel"]:
    key = next((x["key"] for f in J["funds"] + J["honorary"] for x in f["pf"]["rows"] if x["t"] == a["t"] and x["n"] == a["n"]), None)
    if not key or key.startswith(("T:", "C:")):
        continue
    uni += 1
    p = f"{CT}/data/raises/{key}.json"
    rs = json.load(open(p))["raises"] if os.path.exists(p) else []
    pr = any(q0 <= r["filed"] <= per and r.get("type") != "atm" for r in rs)
    px = f"{CT}/data/prices/{key}.csv"
    first = next(csv.DictReader(open(px)))["date"] if os.path.exists(px) else ""
    ip = q0 <= first <= per
    priced += pr; ipo += ip; either += (pr or ip)
print("biotech 'accumulated' (%s): %d names, %d in the biotech universe; priced offering filed in the quarter %d; first traded in "
      "the quarter (IPO) %d; either %d" % (per, len(J["intel"]), uni, priced, ipo, either))
# headline funds whose 13F is one position or not the sector
for book, d, pick in [("financials", "funds_financials", "QVT"), ("tech", "funds_tech", "Peconic"), ("generalist", "funds_generalist", "Tontine"),
                      ("special", "funds_special", "King Street"), ("special", "funds_special", "Cevian"), ("resources", "funds_resources", "Helikon")]:
    j = json.load(open(f"{CT}/data/{d}/funds.json"))
    for f in j["funds"]:
        if pick.lower() in f["name"].lower():
            print("%-10s #%-2s %-38s n %3d | %s" % (book, f["rank"], f["name"][:38], f["pf"]["n"],
                  " ".join("%s %.0f%%" % (r["t"] or r["n"][:12], 100 * r["w"]) for r in f["pf"]["rows"][:6])))
# energy: best 5-year numbers that the '3 of 5 blocks' rule hides
j = json.load(open(f"{CT}/data/funds_energy/funds.json"))
print("energy: XLE %.1f%%/yr, SPY %.1f%%/yr; not shown: %s" % (100 * j["bench"]["XLE"]["a5"], 100 * j["bench"]["SPY"]["a5"],
      "; ".join("%s %.1f%%/yr, ahead in %d of 5" % (r["name"][:24], 100 * r["a5"], r["beat"]) for r in sorted(j["others"], key=lambda r: -r["a5"])[:4])))
