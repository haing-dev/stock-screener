import sys, os, re, gzip, json, difflib
a, b = sys.argv[1], sys.argv[2]
mask = lambda s: re.sub(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(:\d{2})?Z?", "<T>", s)
fa = sorted(os.listdir(a)); fb = sorted(os.listdir(b))
print("files only in A:", sorted(set(fa) - set(fb)), "only in B:", sorted(set(fb) - set(fa)))
for f in sorted(set(fa) & set(fb)):
    pa, pb = os.path.join(a, f), os.path.join(b, f)
    if os.path.isdir(pa):
        continue
    ra, rb = open(pa, "rb").read(), open(pb, "rb").read()
    if f.endswith(".gz"):
        ra, rb = gzip.decompress(ra), gzip.decompress(rb)
    if ra == rb:
        print("  %-22s identical" % f); continue
    ta, tb = mask(ra.decode("utf-8", "replace")), mask(rb.decode("utf-8", "replace"))
    if ta == tb:
        print("  %-22s identical after masking times" % f); continue
    d = [l for l in difflib.unified_diff(ta.splitlines(), tb.splitlines(), lineterm="", n=0) if not l.startswith(("---", "+++", "@@"))]
    print("  %-22s DIFFERS (%d diff lines)" % (f, len(d)))
    for l in d[:int(os.environ.get("NL", "8"))]:
        print("      " + l[:220])
