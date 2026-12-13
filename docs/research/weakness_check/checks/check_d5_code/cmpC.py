"""one --d5 run (A) vs another code version's --d5 run (B): list every difference after masking run times only; then after also masking the
four expected changes (count 11->12, tool 2.5.0->2.5.1, gm_sources 1.0.0->1.0.1, early_source flag text)."""
import sys, os, re, gzip, json, difflib
a, b = sys.argv[1], sys.argv[2]
T = lambda s: re.sub(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(:\d{2})?Z?", "<T>", s)
def exp(s):
    s = re.sub(r"gm_live-2\.5\.\d-d4", "TOOL", s)
    s = re.sub(r"gm_sources-1\.0\.\d", "SRCV", s)
    s = re.sub(r"(running count of rule changes made after a result: )1[12]", r"\1N", s)
    return s
def flagfree(s, f):
    if f == "health.json":
        j = json.loads(s)
        early = [x for x in j.get("flags", []) if x["id"] == "early_source"]
        for x in early:
            x["text"] = "<EARLY_TEXT>"
        return json.dumps(j, indent=1, sort_keys=True), [x for x in json.loads(s).get("flags", []) if x["id"] == "early_source"]
    # status.md may print the flag text too
    return re.sub(r"Waiting for daily data:[^\n]*", "<EARLY_TEXT>", s), None
fa, fb = sorted(os.listdir(a)), sorted(os.listdir(b))
print("only in A:", sorted(set(fa) - set(fb)), "| only in B:", sorted(set(fb) - set(fa)))
flags = {}
for f in sorted(set(fa) & set(fb)):
    pa, pb = os.path.join(a, f), os.path.join(b, f)
    if os.path.isdir(pa):
        continue
    ra, rb = open(pa, "rb").read(), open(pb, "rb").read()
    if f.endswith(".gz"):
        ra, rb = gzip.decompress(ra), gzip.decompress(rb)
    ta, tb = T(ra.decode("utf-8", "replace")), T(rb.decode("utf-8", "replace"))
    if ta == tb:
        print("  %-20s identical (times masked)" % f); continue
    ndiff = [l for l in difflib.unified_diff(ta.splitlines(), tb.splitlines(), lineterm="", n=0) if l[:3] not in ("---", "+++", "@@ ")]
    ea, eb = exp(ta), exp(tb)
    xa, fla = flagfree(ea, f); xb, flb = flagfree(eb, f)
    if f == "health.json":
        flags["a"], flags["b"] = fla, flb
    if xa == xb:
        print("  %-20s differs only in expected items (%d raw diff lines)" % (f, len(ndiff)))
    else:
        d = [l for l in difflib.unified_diff(xa.splitlines(), xb.splitlines(), lineterm="", n=0) if l[:3] not in ("---", "+++", "@@ ")]
        print("  %-20s UNEXPECTED DIFF (%d lines)" % (f, len(d)))
        for l in d[:10]:
            print("      " + l[:230])
    kinds = set()
    for l in ndiff:
        if "running count" in l: kinds.add("count")
        elif "gm_live-2.5" in l: kinds.add("tool")
        elif "gm_sources-1.0" in l: kinds.add("srcver")
        elif "Waiting for daily data" in l or "<EARLY" in l: kinds.add("flag")
        else: kinds.add("other:" + l[:80])
    print("      raw diff kinds:", sorted(kinds)[:6])
if flags.get("a") is not None:
    for x, y in zip(flags["a"], flags["b"]):
        print("  early_source level %s -> %s" % (x["level"], y["level"]))
        print("    A: ..." + x["text"][x["text"].find("checked.") + 8:][:420])
        print("    B: ..." + y["text"][y["text"].find("checked.") + 8:][:420])
        print("    first part (series, dates) identical:", x["text"][:x["text"].find("checked.")] == y["text"][:y["text"].find("checked.")])
