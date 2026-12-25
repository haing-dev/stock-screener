import re, glob, sys
order = ["none_m2_up", "none_m8_up", "none_m8_down", "book_m1_up", "book_m1_mixed", "book_m2_up", "book_m2_down",
         "book_m8_up", "book_m8_down", "book_m8_mixed", "book_m8_up_month", "book_m8_down_month",
         "p_m2_up", "p_m8_up", "p_m8_down", "fig_m8_up"]
num = r"([+-]?\d+\.\d+)"
for c in order:
    try:
        s = open("outm_%s.txt" % c).read()
    except Exception:
        continue
    if not s.strip():
        print(c, "(not finished)"); continue
    L = [l for l in s.split("\n") if l.strip()]
    w = re.findall(num + "%", L[1])
    rows = {}
    for l in L[3:6]:
        name = l.split("|")[0].strip()
        f = l.split("|")
        rows[name] = dict(a=re.findall(num, f[1])[0], e=re.findall(num, f[2])[0], d=re.findall(num, f[3])[0],
                          place=re.findall(num, f[4])[0], tail10=[x for x in re.findall(num, f[5])],
                          tailany=[x for x in re.findall(num, f[6])], t=re.findall(num, f[7])[0],
                          tany=re.findall(num, f[8]), lab=re.findall(num, f[9]))
    zg = L[7].split("|"); zgm = L[8]
    gt = L[11].split("|")
    dp = re.findall(num, zg[1]); dt = re.findall(num, zg[2]); da = re.findall(num, zg[3]); dd = re.findall(num, zg[4]); lab = re.findall(num, zg[5])
    bm = re.findall(num, zgm)
    gp = re.findall(num, gt[1])
    print("%-20s w book/fig/rand %s/%s/%s | Z-G place %s (se %s) max %s | t %s (se %s) | a %s%%/yr | d %s%%/yr | strong label differs %s%% | by month a up %s down %s ; d up %s down %s" % (
        c, w[0], w[1], w[2], dp[0], dp[1], dp[2], dt[0], dt[1], da[0], dd[0], lab[1], bm[0], bm[1], bm[2], bm[3]))
    for nm in ("zero", "group mean", "true return"):
        r = rows[nm]
        print("    %-11s place %s | >=.95/<=.05 at 10: %s/%s | any: %s/%s | t %s | t>=2/<=-2 any %s/%s | AHEAD/BEHIND any %s/%s | a %s d %s" % (
            nm, r["place"], r["tail10"][0], r["tail10"][1], r["tailany"][0], r["tailany"][1], r["t"], r["tany"][0], r["tany"][1], r["lab"][0], r["lab"][1], r["a"], r["d"]))
    print("    G-T place %s (se %s) max %s" % (gp[0], gp[1], gp[2]))
