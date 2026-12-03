"""site_rules_from_report: the PC report of job gm_site_export_v3 -> gm/site_data/rules_detail.csv.gz and
gm/site_data/rules_markets.csv (gm/CHANGES.md "Site v3: one block per rule, per-market decisions and the metrics behind
them", item 3). Cloud side; reads only the report's MKT and MK lines. Standard library only.

python3 tools/bbgq/site_rules_from_report.py [REPORT] [OUT_DIR]
  REPORT   default tools/bbgq/results/gm_site_export_v3.txt
  OUT_DIR  default gm/site_data

Refuses (exit 1, nothing written) unless the report has 'PASS SITE EXPORT V3 GATES', 'SITE EXPORT V3 JOB DONE', no
'STOP:' line, the registered MK HEADER (with its timing statement) and MKT HEADER, MK lines with the registered field
count, months ascending inside FIRST..LAST and the last month = LAST, period labels by the registered rule (design <=
2010-12, holdout 2011-01..2026-09, live later), numbers where numbers belong (a field named in the line's flags may hold
a direction +1 / -1 / 0 only), no market twice in one month, every market in the MKT table, and an 'MK SHA | <sha256>'
line that matches the MK lines. Prints counts only.

rules_detail.csv.gz (gzip, mtime 0, deterministic): month, period, market, book, trend, carry, value, econ, s_trend,
s_carry, s_value, s_econ, r1, r3, r12, carry_m, carry_rank, value_m, value_rank, infl, trade, monetary, risk, flags (strings as
printed). rules_markets.csv: market, type, country, sign_inflation, sign_trade, sign_monetary, sign_risk."""
import csv
import gzip
import hashlib
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FIELDS = ("book", "trend", "carry", "value", "econ", "s_trend", "s_carry", "s_value", "s_econ", "r1", "r3", "r12",
          "carry_m", "carry_rank", "value_m", "value_rank", "infl", "trade", "monetary", "risk", "flags")
COLUMNS = ("month", "period", "market") + FIELDS
MKT_COLUMNS = ("market", "type", "country", "sign_inflation", "sign_trade", "sign_monetary", "sign_risk")
THEMES = ("inflation", "trade", "monetary", "risk")
# the job's headers (tools/bbgq/lib/site_export3.py HEADER / MKT_HEADER; equality checked in tests/site_export3_smoke.py)
TIMING = ("timing: positions, scores and inputs on line t = SET / READ at the close of month-end t (decision month t), "
          "traded at the close of the first NYSE day of month t+1 and held during month t+1 (as the v2 POS lines); "
          "positions = position x the engine's volatility estimate (fraction, 4 decimals): book, then each rule's part "
          "of it; s_* = each rule's score as the engine turns it into a position (4 decimals; carry = mean of its rank "
          "and sign forms); r1 r3 r12 = the market's own return over the past 1 / 3 / 12 months (4 decimals); carry_m, "
          "value_m = the carry and value measures (fraction, 6 decimals); carry_rank, value_rank = k/n ascending in "
          "the class among all its markets with a measure (n = highest carry / cheapest; * = a tie in the class); infl trade monetary risk = the economic theme readings the econ score combines (4 decimals); a "
          "reading derived from vendor data prints its direction only (+1 / -1 / 0) and is named in flags")
HEADER = "MK HEADER | %s | month | period | market | %s" % (TIMING, " | ".join(FIELDS))
MKT_HEADER = "MKT HEADER | market | type (eq / bd / fx / cm) | country (econ themes read) | econ signs (inflation, " \
             "trade, monetary, risk)"
FLAG_FIELDS = {"vendor_return": ("r1", "r3", "r12"), "vendor_carry": ("carry_m",), "vendor_value": ("value_m",),
               "vendor_risk": ("risk",)}
HOLDOUT_END = "2026-09"
FIRST, LAST = "1975-01", "2026-09"
INTERIM_NOTE = "# interim: sealed free-data run in the cloud, design months only"
NUM = re.compile(r"^-?\d+\.\d+$")
DIRS = ("+1", "-1", "0")
RANK = re.compile(r"^\d+(\.5)?/\d+\*?$")
MARKET = re.compile(r"^(eq|bd|st|fx|cm)_[a-z0-9_]+$")


class ReportError(RuntimeError):
    pass


def period_of(m):
    if m <= "2010-12":
        return "design"
    if m <= HOLDOUT_END:
        return "holdout"
    return "live"


def parse_mkt(lines):
    """MKT lines -> rows (market, type, country, s_inf, s_trade, s_mon, s_risk)."""
    rows, seen = [], set()
    for x in lines:
        p = x.split(" | ")
        if len(p) != 5 or not MARKET.match(p[1]) or p[2] not in ("eq", "bd", "fx", "cm") or p[1] in seen:
            raise ReportError("a malformed MKT line")
        sg = {}
        if p[4]:
            for z in p[4].split(";"):
                k, _e, v = z.partition("=")
                if k not in THEMES or v not in ("+1", "-1"):
                    raise ReportError("a malformed econ sign in the MKT table")
                sg[k] = v
            if sorted(sg) != sorted(THEMES):
                raise ReportError("the MKT table lacks a theme sign")
        seen.add(p[1])
        rows.append((p[1], p[2], p[3]) + tuple(sg.get(t, "") for t in THEMES))
    return rows


def parse_mk(lines, markets):
    """MK lines -> rows [month, period, market, *FIELDS] (strings). Raises ReportError."""
    rows, prev, seen = [], None, set()
    for x in lines:
        p = x.split(" | ")
        if len(p) != 4 + len(FIELDS):
            raise ReportError("an MK line has %d fields" % len(p))
        m, per, k = p[1], p[2], p[3]
        if not re.match(r"^\d{4}-\d{2}$", m) or m < FIRST or m > LAST:
            raise ReportError("month %s outside %s..%s" % (m, FIRST, LAST))
        if prev is not None and m < prev:
            raise ReportError("months not ascending at %s" % m)
        if per != period_of(m):
            raise ReportError("period label of %s is %s" % (m, per))
        if k not in markets:
            raise ReportError("market %s is not in the MKT table" % k)
        if (m, k) in seen:
            raise ReportError("market %s twice in %s" % (k, m))
        seen.add((m, k))
        v = dict(zip(FIELDS, p[4:]))
        fl = [z for z in v["flags"].split("+") if z] if v["flags"] else []
        if any(z not in FLAG_FIELDS for z in fl):
            raise ReportError("unknown flag in %s %s" % (m, k))
        dirs_ok = {f for z in fl for f in FLAG_FIELDS[z]}
        for f in FIELDS:
            s = v[f]
            if f == "flags" or s == "":
                continue
            if f in ("carry_rank", "value_rank"):
                if not RANK.match(s):
                    raise ReportError("%s of %s %s is not k/n" % (f, m, k))
            elif NUM.match(s):
                continue
            elif not (f in dirs_ok and s in DIRS):
                raise ReportError("field %s of %s %s is not a number" % (f, m, k))
        rows.append([m, per, k] + [v[f] for f in FIELDS])
        prev = m
    if not rows:
        raise ReportError("no MK line")
    if rows[-1][0] != LAST:
        raise ReportError("the last month is %s, not %s" % (rows[-1][0], LAST))
    return rows


def parse(text):
    """-> (mk rows, mkt rows). Raises ReportError."""
    L = [x.rstrip("\r") for x in text.splitlines()]
    if any(x.startswith("STOP:") for x in L):
        raise ReportError("the report has a STOP line")
    if not any(x.startswith("PASS SITE EXPORT V3 GATES") for x in L):
        raise ReportError("missing line: gates line")
    for need, lab in (("SITE EXPORT V3 JOB DONE", "done line"), (HEADER, "MK HEADER (registered form)"),
                      (MKT_HEADER, "MKT HEADER")):
        if need not in L:
            raise ReportError("missing line: %s" % lab)
    ml = [x for x in L if x.startswith("MK | ")]
    shas = [x for x in L if x.startswith("MK SHA | ")]
    if len(shas) != 1:
        raise ReportError("no single MK SHA line")
    if hashlib.sha256("\n".join(ml).encode("utf-8")).hexdigest() != shas[0][len("MK SHA | "):].strip():
        raise ReportError("MK SHA does not match the MK lines")
    mkt = parse_mkt([x for x in L if x.startswith("MKT | ")])
    return parse_mk(ml, {r[0] for r in mkt}), mkt


def write(rows, mkt, out_dir, comment=None):
    """Writes rules_detail.csv.gz (deterministic gzip: mtime 0, no file name) and rules_markets.csv."""
    os.makedirs(out_dir, exist_ok=True)
    buf = io.StringIO()
    if comment:
        buf.write(comment + "\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    w.writerows(rows)
    with open(os.path.join(out_dir, "rules_detail.csv.gz"), "wb") as f:
        with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0, compresslevel=9) as g:
            g.write(buf.getvalue().encode("utf-8"))
    with open(os.path.join(out_dir, "rules_markets.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(MKT_COLUMNS)
        w.writerows(mkt)


def main(argv):
    rep = argv[1] if len(argv) > 1 else os.path.join(HERE, "results", "gm_site_export_v3.txt")
    out = argv[2] if len(argv) > 2 else os.path.join(REPO, "gm", "site_data")
    try:
        rows, mkt = parse(open(rep, encoding="utf-8", errors="replace").read())
    except (OSError, ReportError, ValueError) as e:
        print("REFUSED: %s (nothing written)" % e)
        return 1
    write(rows, mkt, out)
    per = [r[1] for r in rows]
    print("written rules_detail.csv.gz and rules_markets.csv in %s | rows %d | months %d (%s..%s) | markets %d | design "
          "%d | holdout %d | live %d" % (out, len(rows), len({r[0] for r in rows}), rows[0][0], rows[-1][0], len(mkt),
                                         per.count("design"), per.count("holdout"), per.count("live")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
