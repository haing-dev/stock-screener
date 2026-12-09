"""Run build() for a book with overridden constants, writing to a temp file. python3 variant.py book KEY=VAL ..."""
import os, sys, json, tempfile, pathlib, io, contextlib
book = sys.argv[1]
os.environ["FUNDS_BOOK"] = book
sys.path.insert(0, ".")
import funds as F
for kv in sys.argv[2:]:
    k, v = kv.split("=")
    setattr(F, k, type(getattr(F, k))(v))
tmp = pathlib.Path(tempfile.mkdtemp())
F.OUT = tmp / "funds.json"
st = F.state()
F.STATE = tmp / "state.json"
F.STATE.write_text(json.dumps(st))
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    F.build()
j = json.loads(F.OUT.read_text())
rows = {f["name"]: f for f in j["funds"]}
oth = {o["name"]: o for o in j["others"]}
allr = {**oth, **rows}
unr = [(u["name"][:20], round(u["a5"] * 100, 1), "%.0f%%" % (u["cov_min"] * 100)) for u in j["unranked"]]
print("%-11s %-14s 20q %3d | pass coverage %3d | consistent %3d | shown %2d | unranked-but-consistent: %s" % (
    book, " ".join(sys.argv[2:]), len(allr), sum(bool(x.get("ranked")) for x in allr.values()),
    sum(bool(x.get("consistent")) for x in allr.values()), len(rows), unr))
print("            shown:", [(f["name"][:16], round(f["a5"] * 100, 1)) for f in j["funds"]])
