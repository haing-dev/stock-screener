import sys, os, csv, json, gzip
a, b = sys.argv[1], sys.argv[2]
ra = list(csv.reader(open(os.path.join(a, "returns.csv")))); rb = list(csv.reader(open(os.path.join(b, "returns.csv"))))
print("returns rows", len(ra), len(rb), "| month/period/line/value identical:", [r[:4] for r in ra] == [r[:4] for r in rb],
      "| status changed rows:", sum(1 for x, y in zip(ra, rb) if x[4] != y[4]), "| official->held:", sum(1 for x, y in zip(ra, rb) if x[4] == "official" and y[4] != "official"), "| held->official:", sum(1 for x, y in zip(ra, rb) if x[4] != "official" and y[4] == "official"))
# reasons: old reason must be a prefix-part of the new one
bad = [(x[:3], x[5], y[5]) for x, y in zip(ra, rb) if x[5] != y[5] and x[5] and x[5] not in y[5]]
print("old reason not contained in new:", bad[:3])
la = gzip.decompress(open(os.path.join(a, "ledger.csv.gz"), "rb").read()) if os.path.exists(os.path.join(a, "ledger.csv.gz")) else None
lb = gzip.decompress(open(os.path.join(b, "ledger.csv.gz"), "rb").read()) if os.path.exists(os.path.join(b, "ledger.csv.gz")) else None
print("ledger identical:", la == lb)
for f in ("lines.json", "latest.json"):
    pa, pb = os.path.join(a, f), os.path.join(b, f)
    if os.path.exists(pa):
        ja, jb = json.load(open(pa)), json.load(open(pb))
        for j in (ja, jb):
            j.pop("tool", None); j.pop("run_utc", None)
        print(f, "identical except tool/run_utc:", ja == jb)
ha, hb = json.load(open(os.path.join(a, "health.json"))), json.load(open(os.path.join(b, "health.json")))
ida = [f["id"] for f in ha["flags"]]; idb = [f["id"] for f in hb["flags"]]
print("health flags off:", ida, "on:", idb)
print("health non-flag keys equal (tool/run_utc masked):", {k: v for k, v in ha.items() if k not in ("flags", "tool", "run_utc")} == {k: v for k, v in hb.items() if k not in ("flags", "tool", "run_utc")})
print("flags other than D5 equal:", [f for f in ha["flags"]] == [f for f in hb["flags"] if f["id"] not in ("early_source", "dead_source")])
for p in ("d4_append.csv", "d4_would_store.csv"):
    pa, pb = os.path.join(a, p), os.path.join(b, p)
    if os.path.exists(pa) or os.path.exists(pb):
        print(p, "identical:", os.path.exists(pa) and os.path.exists(pb) and open(pa).read() == open(pb).read())
