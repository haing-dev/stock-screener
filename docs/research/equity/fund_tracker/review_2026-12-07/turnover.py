import os, json, sys, statistics
sys.path.insert(0, os.path.join(os.environ.get("CRASH_TRIAGE", "../crash-triage"), "pipeline"))
import funds as F
J = json.loads(F.OUT.read_text())
if J.get("pending") or not J["funds"]: print(F.BOOK, "no funds"); sys.exit()
out = []
for f in J["funds"]:
    h = F.holdings(f["cik"]); ps = [q for q in sorted(h) if q >= "2021-09-30"]
    gone = []; newv = []
    for a, b in zip(ps, ps[1:]):
        A = {}; B = {}
        for r in h[a]["rows"]: A[r[0][:6]] = A.get(r[0][:6], 0) + r[3]
        for r in h[b]["rows"]: B[r[0][:6]] = B.get(r[0][:6], 0) + r[3]
        ta, tb = sum(A.values()), sum(B.values())
        if ta <= 0 or tb <= 0: continue
        gone.append(sum(v for k, v in A.items() if k not in B) / ta)       # value in names fully exited by the next 13F
        newv.append(sum(v for k, v in B.items() if k not in A) / tb)
    top20 = statistics.median(sum(r[3] for r in F.top20(h[q]["rows"])) / max(1, sum(r[3] for r in h[q]["rows"])) for q in ps)
    out.append((f["rank"], f["name"][:34], statistics.median(gone), statistics.median(newv), top20, f["pf"]["n"]))
print("==", F.BOOK, "| per fund: median share of the book (by value) fully exited by the next 13F | share that is new names | top-20 share of 13F value | holdings")
for r in out: print("   #%-2s %-34s exited %4.0f%%  new %4.0f%%  top20 %4.0f%%  n %d" % (r[0], r[1], 100*r[2], 100*r[3], 100*r[4], r[5]))
print("   book median exited %.0f%% (range %.0f-%.0f%%)" % (100*statistics.median(r[2] for r in out), 100*min(r[2] for r in out), 100*max(r[2] for r in out)))
