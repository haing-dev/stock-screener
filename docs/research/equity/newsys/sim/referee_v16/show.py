import sys
for f in sys.argv[1:]:
    try:
        s = open(f).read()
    except Exception:
        continue
    if not s.strip():
        print(f, "(not finished)"); continue
    L = [l for l in s.split("\n") if l.strip()]
    print(L[0]); print(L[1])
    for l in L[3:6]:
        print(l)
    print(L[7]); print(L[8])       # zero minus group mean (+ by month)
    print(L[11]); print(L[12])     # group mean minus true return (+ by month)
    print()
