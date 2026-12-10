#!/usr/bin/env python3
"""summarize_rev: reads the purchase study's report (job eq_rev_v<n>, statistics only) and writes the tables used in
the write-up: one roster table, and per investor the measured profile beside what the investor says
(docs/research/equity/purchases/said_profile_v1.csv). It computes nothing new: every number is copied from the report.

    python3 tools/equity/purchases/summarize_rev.py REPORT.txt [OUT.md]
"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAID = os.path.join(HERE, "..", "..", "..", "docs", "research", "equity", "purchases", "said_profile_v1.csv")
NAMES = {"ey": "EBIT / enterprise value", "fcfy": "free-cash-flow yield", "ep": "earnings / price",
         "fep": "forward earnings / price", "bp": "book / price", "sp": "sales / enterprise value", "dy": "dividend yield",
         "roe": "return on equity", "roc": "return on capital", "gm": "gross margin", "opm": "operating margin",
         "fcfm": "free-cash-flow margin", "acc": "accruals", "pio": "Piotroski score", "s01": "loss years of ten",
         "s02": "margin swings", "sg": "sales growth 1y", "gr3": "sales growth 3y", "g02": "EPS growth 5y",
         "dgm": "gross margin change", "dopm": "operating margin change", "e04": "expected EPS growth",
         "ltg": "analysts' long-term growth", "lev": "net debt / assets", "b01": "net debt / EBITDA",
         "c04q": "share count 3y", "c01": "capex / sales", "ag": "asset growth", "mom": "12-month momentum",
         "p02": "6-month momentum", "p03": "price against 12-month high", "r36": "3-year return",
         "vol": "volatility", "rev": "estimate revisions", "nown": "13F holders", "n1": "analysts", "size": "size"}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def parse(text):
    """-> (dict investor -> block dict, pooled dict)"""
    lines = text.splitlines()
    blocks, cur, name = {}, None, None
    for ln in lines:
        m = re.match(r"^## (.+?)(?:  \[(.*)\])?$", ln)
        if m and not re.match(r"^## \d+\.", ln):
            name = m.group(1).strip()
            cur = blocks.setdefault(name, dict(note=m.group(2) or "", lines=[]))
            continue
        m2 = re.match(r"^## (\d+)\. (Roster pooled|Control pooled)", ln)
        if m2:
            name = m2.group(2)
            cur = blocks.setdefault(name, dict(note="", lines=[]))
            continue
        if re.match(r"^## \d+\.", ln):
            cur = None
            continue
        if cur is not None:
            cur["lines"].append(ln)
    out = {}
    for name, b in blocks.items():
        d = dict(note=b["note"], t2={}, t3={}, t5={}, lookalike={})
        setname = None
        section = None
        for ln in b["lines"]:
            if ln.startswith("T1 "):
                d["t1"] = ln[3:].strip()
                m = re.search(r"(\d+) q (\d+)-(\d+) \| hold\s+(\d+) \| top5\s+(\d+)% \| NEW\s+(\d+)\s+NEW1\s+(\d+)\s+CONV\s+(\d+)", ln)
                if m:
                    d["quarters"], d["first"], d["last"], d["hold"], d["top5"] = [int(x) for x in m.groups()[:5]]
                    d["n_new"], d["n_new1"], d["n_conv"] = [int(x) for x in m.groups()[5:]]
                m = re.search(r"13F value matched (\S+)% \| first weight (\S+)% \| held (\S+) q \| open (\S+)%", ln)
                if m:
                    d["matched"], d["first_w"], d["held_q"], d["open"] = [num(x) for x in m.groups()]
                m = re.search(r"with measures\s+(\S+)% \| in set at q\s+(\S+)% \| R3\s+(\S+)%", ln)
                if m:
                    d["with_m"], d["in_set"], d["r3"] = [num(x) for x in m.groups()]
            m = re.match(r"^profile set: (.+?) \((\d+) purchases, (\d+) with measures", ln)
            if m:
                d["pset"], d["n_prof"], d["n_prof_m"] = m.group(1), int(m.group(2)), int(m.group(3))
            if ln.startswith("sectors of the purchases:"):
                d["sectors"] = ln.split(":", 1)[1].strip()
            if ln.startswith("T2 "):
                section = "t2"
            elif ln.startswith("T3 "):
                section = "t3"
            elif ln.startswith("T4 "):
                section = "t4"
            elif ln.startswith("T5 ") or ln.startswith("pooled") and "style and selection" in ln:
                section = "t5"
            m = re.match(r"^(\w+)\s+(\w+)\s+\|\s+(\d+) \|\s+(\S+)\s+(\S+) \|\s+(\S+)\s+(\S+)\s+(\S+) \|\s+(\S+)\s+(\S+)\s+(\S+) \|\s+(\S+) \|\s+(\S+)$", ln)
            if m and section == "t2":
                k = m.group(1)
                v = [num(x) for x in m.groups()[2:]]
                d["t2"][k] = dict(n=int(v[0]), buys=v[1], peers=v[2], gap=v[3], fit=v[4], chk=v[5], wd=v[6], wd_fit=v[7],
                                  wd_chk=v[8], wd36=v[9], univ=v[10])
            m = re.match(r"^(NEW1|NEW|CONV): (\d+) purchases", ln)
            if m:
                setname = m.group(1)
            if ln.startswith("profile set by purchase years"):
                setname = "PROFILE"
            m = re.match(r"^\s+(.+?)\s+(\d+)\s+(-|[\d.]+)\s+(-|[+-][\d.]+)\s+(-|[+-][\d.]+)\s+(-|[\d.]+)\s+(-|[\d.]+)\s+(-|[\d.]+)\s+(-|[\d.]+)\s+(-|[\d.]+)\s+\[(\S+), (\S+)\]$", ln)
            if m and section == "t3" and setname:
                g = m.groups()
                d["t3"][(setname, g[0].strip())] = dict(n=int(g[1]), beat=num(g[2]), mean=num(g[3]), med=num(g[4]),
                                                        win=num(g[5]), lose=num(g[6]), x2=num(g[7]), half=num(g[8]),
                                                        p=num(g[9]), lo=num(g[10]), hi=num(g[11]))
            m = re.search(r"HEADLINE \(spec 8\.2\): mean 12-month excess of the profile set from the quarter-end (\S+) pts, p (\S+) .*interval \[(\S+), (\S+)\]", ln)
            if m:
                d["head"] = dict(mean=num(m.group(1)), p=num(m.group(2)), lo=num(m.group(3)), hi=num(m.group(4)))
            if ln.startswith("not checkable"):
                d["checkable"] = False
            m = re.match(r"^(pooled )?([PW]) weights[^:]*: (.*)$", ln)
            if m:
                d["lookalike"].setdefault(m.group(2), {})["weights"] = m.group(3).strip()
                d.setdefault("checkable", "all years" not in ln)
            if ln.startswith("D (worked minus did not"):
                d["D"] = ln.split(":", 1)[1].strip()
            m = re.match(r"^(?:pooled )?([PW]) score:", ln)
            if m:
                cur_s = m.group(1)
                d["lookalike"].setdefault(cur_s, {})["scored"] = True
                d["_cur"] = cur_s
            m = re.search(r"recall, (fit purchases \(in sample\)|check purchases)\s+n (\d+): look-alikes (\S+)%, base (\S+)%, lift (\S+) \[(\S+), (\S+)\]", ln)
            if m and d.get("_cur"):
                key = "fit" if m.group(1).startswith("fit") else "chk"
                d["lookalike"][d["_cur"]]["recall_" + key] = dict(n=int(m.group(2)), recall=num(m.group(3)), base=num(m.group(4)),
                                                                  lift=num(m.group(5)), lo=num(m.group(6)), hi=num(m.group(7)))
            m = re.search(r"look-alike stocks in his sectors,\s+(\d+) months: dates (\d+), stocks per date (\d+), mean excess (\S+) pts \(NW t (\S+)\), dates above zero (\S+)%, beat share (\S+)%", ln)
            if m and d.get("_cur"):
                d["lookalike"][d["_cur"]]["o" + m.group(1)] = dict(dates=int(m.group(2)), stocks=int(m.group(3)), mean=num(m.group(4)),
                                                                  t=num(m.group(5)), pos=num(m.group(6)), beat=num(m.group(7)))
            m = re.search(r"paper candidate by the registered rule.*: W (yes|no); P (yes|no) -> (\w+)", ln)
            if m:
                d["candidate"] = m.group(3)
            m = re.match(r"^\s+(all years, profile from all purchases \(in sample\)|check years, profile from the fit years)\s+n\s+(\d+): purchases (\S+) pts = same-profile stocks (\S+) \(style\) \+ difference (\S+) \[(\S+), (\S+)\]", ln)
            if m:
                key = "all" if m.group(1).startswith("all") else "chk"
                d["t5"][key] = dict(n=int(m.group(2)), x=num(m.group(3)), style=num(m.group(4)), sel=num(m.group(5)),
                                    lo=num(m.group(6)), hi=num(m.group(7)))
        d.pop("_cur", None)
        out[name] = d
    return out


def f(x, d=1, sign=True):
    if x is None:
        return "-"
    return (("%+." if sign else "%.") + str(d) + "f") % x


def said_table():
    S = {}
    if os.path.exists(SAID):
        for r in csv.DictReader(open(SAID)):
            S.setdefault(r["investor"], []).append(r)
    return S


def write(R, path=None):
    S = said_table()
    L = []
    pools = [k for k in R if k in ("Roster pooled", "Control pooled")]
    inv = [k for k in R if k not in pools]
    L.append("## 1. Per investor: how the purchases did against matched stocks")
    L.append("")
    L.append("| Investor | Set | Purchases | Next 12m vs peers (pts) | 90% range | Ahead of middle peer | From the filing | 36m | While held | Same-profile stocks (style) | Left for his picking (selection) | Checked on later years |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")

    def row(k):
        d = R[k]
        h = d.get("head")
        t3 = d.get("t3", {})
        a = t3.get(("PROFILE", "all years, 12 months"))
        s36 = t3.get(("PROFILE", "all years, 36 months"))
        pset = d.get("pset", "-")
        base = pset if pset in ("NEW1", "NEW", "CONV") else "NEW1"
        ff = t3.get((base, "12 months from the filing"))
        hh = t3.get((base, "while held"))
        t5 = d.get("t5", {}).get("all")
        t5c = d.get("t5", {}).get("chk")
        if not h:
            return "| %s | %s | %s | too few | | | | | | | | |" % (k, pset, d.get("n_prof", "-"))
        return "| %s | %s | %d | %s (p %s) | %s to %s | %s%% | %s | %s | %s | %s | %s [%s, %s] | %s |" % (
            k, pset, a["n"] if a else d.get("n_prof", 0), f(h["mean"]), ("%.4f" % h["p"]) if h["p"] is not None else "-",
            f(h["lo"]), f(h["hi"]), f(a["beat"], 0, False) if a else "-", f(ff["mean"]) if ff else "-",
            f(s36["mean"]) if s36 else "-", f(hh["mean"]) if hh else "-", f(t5["style"]) if t5 else "-",
            f(t5["sel"]) if t5 else "-", f(t5["lo"]) if t5 else "-", f(t5["hi"]) if t5 else "-",
            ("style %s, selection %s [%s, %s]" % (f(t5c["style"]), f(t5c["sel"]), f(t5c["lo"]), f(t5c["hi"]))) if t5c else "-")
    for k in sorted(inv, key=lambda k: -(R[k].get("head") or {}).get("mean", -999) if R[k].get("head") else 999):
        L.append(row(k))
    for k in pools:
        L.append(row(k))
    L.append("")
    L.append("## 2. Look-alike scores (fitted on purchases to 2016-12, checked on purchases from 2018-03)")
    L.append("")
    L.append("| Investor | Score | Weights | Finds later purchases (lift) | 90% range | Look-alikes, next 12m vs peers | t | Dates above zero | 36m | Paper candidate |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for k in inv + pools:
        d = R[k]
        for sc in ("P", "W"):
            la = d.get("lookalike", {}).get(sc)
            if not la or not la.get("scored"):
                continue
            rc, o12, o36 = la.get("recall_chk"), la.get("o12"), la.get("o36")
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                k, sc, la.get("weights", "")[:160], f(rc["lift"], 2, False) if rc else "-",
                ("%s to %s" % (f(rc["lo"], 2, False), f(rc["hi"], 2, False))) if rc else "-", f(o12["mean"]) if o12 else "-",
                f(o12["t"], 1, False) if o12 else "-", (f(o12["pos"], 0, False) + "%") if o12 else "-",
                f(o36["mean"]) if o36 else "-", d.get("candidate", "-") if sc == "P" else ""))
    L.append("")
    L.append("## 3. Per investor: what he buys, beside what he says")
    for k in inv:
        d = R[k]
        L.append("")
        L.append("### %s%s" % (k, (" (%s)" % d["note"]) if d.get("note") else ""))
        if "t1" not in d or not d.get("quarters"):
            L.append("No 13F holding matched.")
            continue
        L.append("Files %d quarters (%s to %s), median %d holdings, top five %d%% of the book. Purchases: %d new (%d of 1%%+), %d "
                 "conviction. Of the new positions %s%% have measures; %s%% of 13F value is matched; a new position starts at %s%% "
                 "and is held %s quarters (median, sold positions); %s%% still held." % (
                     d["quarters"], d["first"], d["last"], d["hold"], d["top5"], d["n_new"], d["n_new1"], d["n_conv"],
                     f(d.get("with_m"), 0, False), f(d.get("matched"), 0, False), f(d.get("first_w"), 1, False),
                     f(d.get("held_q"), 0, False), f(d.get("open"), 0, False)))
        if d.get("sectors"):
            L.append("Sectors: %s." % d["sectors"])
        t2 = d.get("t2", {})
        sig = sorted([k2 for k2, v in t2.items() if v["gap"] is not None and abs(v["gap"]) >= 0.10 and k2 != "size"],
                     key=lambda k2: -abs(t2[k2]["gap"]))
        if sig:
            L.append("")
            L.append("Stands out against same-size sector peers (gap in place, 0.50 would be top against bottom): " + "; ".join(
                "%s %s%s" % (NAMES.get(k2, k2), f(t2[k2]["gap"], 2), "" if (t2[k2]["fit"] is None or t2[k2]["chk"] is None) else (
                    " (early %s, late %s)" % (f(t2[k2]["fit"], 2), f(t2[k2]["chk"], 2)))) for k2 in sig[:12]) + ".")
        elif t2:
            L.append("")
            L.append("No measure stands out by 0.10 against same-size sector peers.")
        if "size" in t2 and t2["size"]["buys"] is not None:
            L.append("Size: median place %.2f inside the sector (0.50 = middle of the 3,000 largest)." % t2["size"]["buys"])
        wd = sorted([k2 for k2, v in t2.items() if v["wd"] is not None and v["wd_fit"] is not None and v["wd_chk"] is not None
                     and abs(v["wd"]) >= 0.08 and v["wd_fit"] * v["wd_chk"] > 0], key=lambda k2: -abs(t2[k2]["wd"]))
        if wd:
            L.append("Purchases that worked differ from those that did not, the same way early and late: " + "; ".join(
                "%s %s (any stock %s)" % (NAMES.get(k2, k2), f(t2[k2]["wd"], 2), f(t2[k2]["univ"], 2)) for k2 in wd[:8]) + ".")
        if k in S and t2:
            L.append("")
            L.append("| He says | Measure | His purchases (gap) | Agrees |")
            L.append("|---|---|---|---|")
            for r in S[k]:
                v = t2.get(r["measure"])
                g = v["gap"] if v else None
                if r["measure"] == "size" and v and v["buys"] is not None:
                    g = v["buys"] - 0.5
                ok = "-" if g is None else ("yes" if (g > 0.05 and r["said"] == "+") or (g < -0.05 and r["said"] == "-") else (
                    "no" if (g < -0.05 and r["said"] == "+") or (g > 0.05 and r["said"] == "-") else "flat"))
                L.append("| %s %s | %s | %s | %s |" % ("high" if r["said"] == "+" else "low", NAMES.get(r["measure"], r["measure"]),
                                                       r["source"], f(g, 2) if g is not None else "too few", ok))
        la = d.get("lookalike", {})
        if d.get("checkable") is False:
            L.append("")
            L.append("Too few purchases before 2017 or after 2018 for a check of a look-alike score.")
        if d.get("D"):
            L.append("Winners against losers in the fit years: %s." % d["D"])
    txt = "\n".join(L) + "\n"
    if path:
        open(path, "w").write(txt)
    return txt


if __name__ == "__main__":
    R = parse(open(sys.argv[1], encoding="utf-8", errors="replace").read().replace("\r\n", "\n"))
    t = write(R, sys.argv[2] if len(sys.argv) > 2 else None)
    if len(sys.argv) <= 2:
        sys.stdout.write(t)
