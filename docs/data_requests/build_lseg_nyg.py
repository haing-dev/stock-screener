"""LSEG request file for the screen `nyg` ("Large and Discounted", recipe nygren_v1 on LSEG estimates):
V04_REGISTRATION A23 item 3. One small workbook for one quarter-end: for each company of the list, the mean EPS
estimate of the first and of the second fiscal year, the long-term growth mean and the end of the first fiscal year,
as of the quarter-end. The values stay on the user's PC (licence statement of 2026-11-25); only the workbook's
formulas are written here.

The company list is PRIVATE and is not in the repository: a CSV with the columns cik, ticker, name, id, kind (ISIN
from the user's own LSEG company list, or "RIC guess" = ticker + exchange code, two rows a company), made by the
lead from the sealed feed (the largest companies by sales, profit and equity at the last scan, with a margin around
the recipe's 250) and the company list on the PC.

Three blocks a chunk of at most 125 instruments (one formula a block):
  Dated     the four fields dated by SDate = the quarter-end (single-date form: a guess, the block tells)
  Months    the same fields at the three month-ends up to the quarter-end (the monthly form that worked on this PC on
     2026-11-20/22: LSEG_equity_probe2_2026-11-20.md, LSEG_measures_check_2026-11-22.md); the reader takes the row
     of the quarter-end
  Identity  ticker, name and exchange of each instrument today: the reader uses a company's values only when the ticker
     that comes back is the one asked for
usage: python3 docs/data_requests/build_lseg_nyg.py COMPANIES.csv OUT_DIR QUARTER_END(YYYY-MM-DD)"""
import csv
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
COMP, OUT, QE = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = sys.argv[:1]                     # the probe module reads its own OUT from argv on import
import build_lseg_equity_probe as v1  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

CHUNK = 125
qe = datetime.date.fromisoformat(QE)
assert (qe + datetime.timedelta(days=1)).day == 1 and qe.month in (3, 6, 9, 12), "QUARTER_END must be a quarter-end"


def month_end_before(d, k):
    """the month-end k months before month-end d"""
    y, m = d.year, d.month - k
    while m <= 0:
        y, m = y - 1, m + 12
    nxt = datetime.date(y + (m == 12), 1 if m == 12 else m + 1, 1)
    return nxt - datetime.timedelta(days=1)


FOUR = "TR.EPSMean(Period=FY1);TR.EPSMean(Period=FY1).periodenddate;TR.EPSMean(Period=FY2);TR.LTGMean"
D_F, D_P = FOUR, "SDate=%s CH=Fd RH=IN" % QE
M_F, M_P = "TR.EPSMean(Period=FY1).date;" + FOUR, "SDate=%s EDate=%s Frq=M CH=Fd RH=IN" % (month_end_before(qe, 2), QE)
I_F, I_P = "TR.TickerSymbol;TR.CommonName;TR.ExchangeName", "CH=Fd RH=IN"
for s in (D_F, D_P, M_F, M_P, I_F, I_P):
    assert len(s) <= 255, s

comp = list(csv.DictReader(open(COMP, encoding="utf-8-sig")))
assert comp and all(r["id"] and r["kind"] in ("ISIN", "RIC guess") for r in comp), "every row needs an id and a kind"
assert len({r["id"] for r in comp}) == len(comp), "an identifier is listed twice"
comp.sort(key=lambda r: (r["kind"] != "ISIN", r["name"].upper(), r["id"]))
n_isin = sum(r["kind"] == "ISIN" for r in comp)
chunks = [(i, min(i + CHUNK, n_isin)) for i in range(0, n_isin, CHUNK)] + \
         [(i, min(i + CHUNK, len(comp))) for i in range(n_isin, len(comp), CHUNK)]

v1.P.clear()
v1.OUT, v1.END, v1.READ_DATE = OUT, QE, datetime.date.today().isoformat()
v1.NAME = "LSEG_large_and_discounted_%s_v1.xlsx" % QE
v1.TITLE = "LSEG estimates for the screen Large and Discounted, quarter-end %s" % QE
v1.TEST = [(r["name"], r["id"], r["ticker"], r["cik"], r["kind"]) for r in comp]
v1.SOURCES = [s for s in v1.SOURCES if s[0] != "S46"] + [
    ("S46", "repo: docs/research/equity/LSEG_equity_probe2_2026-11-20.md, LSEG_measures_check_2026-11-22.md",
     "field names confirmed on this PC: TR.EPSMean with Period=FY1 / FY2, TR.LTGMean, .date, .periodenddate, monthly "
     "blocks over a list of instruments; TR.CommonName, TR.ExchangeName"),
    ("S47", "repo: docs/research/equity/V04_REGISTRATION.md addendum A23 item 3",
     "what this file is for: four fields for the largest companies at one quarter-end; the values stay on this PC")]
sheets = {}
for j, (lo, hi) in enumerate(chunks, 1):
    rng = "TestSet!$B$%d:$B$%d" % (4 + lo, 3 + hi)
    kind = "ISIN" if lo < n_isin else "exchange-code guesses"
    for pref, what, f, prm, cite in (
            ("Dated", "EPS mean FY1, end of FY1, EPS mean FY2, long-term growth mean, dated %s" % QE, D_F, D_P, "guess"),
            ("Months", "the same fields at the three month-ends to %s" % QE, M_F, M_P, "cited"),
            ("Identity", "ticker, name, exchange today (identity check)", I_F, I_P, "guess")):
        sh = "%s_%d" % (pref, j)             # a short sheet name such as D1 reads as a market code to seal_coverage
        sheets[sh] = 3000
        v1.P.append(dict(group=pref, sheet=sh, what="rows %d-%d (%s): %s" % (lo + 1, hi, kind, what),
                         f=v1.rd(rng, f, prm), cite=cite, src="S46", pair="", kind="series", w=None))
v1.ROWN = sheets
path = v1.main()

wb = load_workbook(path)                    # the probe's sheet of instruments, with this file's own headings
ts = wb["TestSet"]
ts["A1"] = ("Companies of this request (formulas on the data sheets refer to B4:B%d). ISIN rows first, then the "
            "companies asked by exchange code: two rows each, one of the two is expected to stay empty." % (3 + len(comp)))
for j, h in enumerate(("company (SEC name)", "Workspace instrument", "ticker asked for", "SEC company number (CIK)", "kind of instrument"), 1):
    ts.cell(3, j, h)
wb.save(path)
print("companies %d (ISIN rows %d, exchange-code rows %d), chunks %d, formulas %d, values asked about %d" % (
    len({r["cik"] for r in comp}), n_isin, len(comp) - n_isin, len(chunks), len(v1.P), len(comp) * (4 + 3 * 5 + 3)))
