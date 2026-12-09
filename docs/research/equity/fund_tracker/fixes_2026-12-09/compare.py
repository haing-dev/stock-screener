"""Before / after of the fund tables. python3 compare.py [book ...]
Needs a folder 'before' beside this script holding the earlier data/<dir>/funds.json files as <dir>.json, and the
crash-triage checkout at ROOT below."""
import json, sys, os
ROOT = "/home/claude/crash-triage/data"
BEFORE = os.path.dirname(os.path.abspath(__file__)) + "/before"
DIRS = {"biotech": "funds", "resources": "funds_resources", "energy": "funds_energy", "financials": "funds_financials",
        "tech": "funds_tech", "special": "funds_special", "generalist": "funds_generalist"}
p = lambda v, d=1: "   –  " if v is None else f"{v * 100:6.{d}f}"
for book in (sys.argv[1:] or DIRS):
    A = json.load(open(f"{BEFORE}/{DIRS[book]}.json")); B = json.load(open(f"{ROOT}/{DIRS[book]}/funds.json"))
    if B.get("pending"):
        print(f"\n=== {book}: PENDING {B['pending']}"); continue
    SB = B["bench_name"]
    fa = {f["name"]: f for f in A.get("funds", [])}; fb = {f["name"]: f for f in B["funds"]}
    oa = {o["name"]: o for o in A.get("others", [])}; ob = {o["name"]: o for o in B.get("others", [])}
    alla = {**oa, **fa}; allb = {**ob, **fb}
    print(f"\n=== {book} vs {SB}: last_q {A.get('last_q')} -> {B['last_q']} | {SB} a5 {p(A['bench'][SB]['a5'])} -> {p(B['bench'][SB]['a5'])} | SPY {p(A['bench']['SPY']['a5'])} -> {p(B['bench']['SPY']['a5'])}")
    print(f"  shown {len(fa)} -> {len(fb)} | with 20 quarters {len(alla)} -> {len(allb)} | consistent {sum(bool(x.get('consistent')) for x in alla.values())} -> {sum(bool(x.get('consistent')) for x in allb.values())} | pass coverage {sum(bool(x.get('ranked')) for x in allb.values())} | unranked-but-consistent {len(B.get('unranked', []))}")
    print(f"  {'#':>2} {'fund':34} {'a5 before':>9} {'a5 now':>7} {'beat':>4} {'cov med':>7} {'cov min':>7} {'fil%':>5} {'lastq b/a':>13} | after-filing: fund  bench  excess (qtr-end same rows excess)  cov")
    for f in B["funds"]:
        a = alla.get(f["name"], {}); af = f.get("after") or {}
        ex = (af["af"] - af["bf"]) if af.get("af") is not None and af.get("bf") is not None else None
        exq = (af["qf"] - B["bench"][SB]["a5"]) if af.get("qf") is not None else None
        was = "" if f["name"] in fa else "  NEW"
        print(f"  {f['rank']:>2} {f['name'][:34]:34} {p(a.get('a5')):>9} {p(f['a5']):>7} {f['beat']:>4} {p(f['coverage'],0):>7} {p(f['cov_min'],0):>7} {p(f.get('cov_fil'),0):>5} {p(fa.get(f['name'], {}).get('lastq')):>6}/{p(f['lastq']):>6} | {p(af.get('af'))} {p(af.get('bf'))} {p(ex)} ({p(exq)}) {p(af.get('cov'),0)}{was}")
    gone = [n for n in fa if n not in fb]
    for n in gone:
        b = allb.get(n)
        why = "not in output" if b is None else ("coverage " + p(b.get("cov_min"), 0).strip() + "%" if not b.get("ranked") else ("no longer consistent" if not b.get("consistent") else "beyond the cut"))
        print(f"   - LEFT: {n[:40]:40} a5 {p(fa[n]['a5'])} -> {p(b['a5']) if b else '   –  '}  ({why})")
    if B.get("unranked"):
        print("  not ranked for coverage (consistent otherwise):", [(u["name"][:28], f"{u['a5']*100:.1f}", f"{u['cov_min']*100:.0f}% {u['cov_minq']}") for u in B["unranked"]])
    mv = sorted(((allb[n]["a5"] - alla[n]["a5"]) * 100, n) for n in allb if n in alla and alla[n].get("a5") is not None and allb[n].get("a5") is not None)
    if mv:
        print("  largest a5 moves (pts/yr):", [(n[:22], round(d, 1)) for d, n in mv[:5]], "...", [(n[:22], round(d, 1)) for d, n in mv[-5:]])
    for h in B.get("honorary", []):
        ha = next((x for x in A.get("honorary", []) if x["name"] == h["name"]), {})
        print(f"   H {h['name'][:34]:34} a5 {p(ha.get('a5'))} -> {p(h.get('a5'))}  cov {p(h.get('coverage'),0)} min {p(h.get('cov_min'),0)}")
