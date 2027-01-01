"""LSEG Workspace request files for the "unusual trades" track: the list of takeover bids for listed US companies,
year by year (plan v1, the outcomes side). Built ONLY from forms and fields that returned data in the probe of
2027-01-01 on this PC (`tools/bbgq/jobs/ut_lseg_probe_v1.py`; record `docs/research/unusual_trades/`).

One workbook holds four or five years; a year is one sheet `Deals_<year>` with two blocks (one formula each) and one
sheet `Ids_<year>` with one block:
  A  the deals screen of the year: deal number, day announced, target, target's organisation number, acquiror, value,
     status, attitude, share sought, price offered per share
  B  the same screen, further fields: day effective, day withdrawn, rank day, target's SEDOL, form, target's industry,
     acquiror's public status, share owned after the deal, day last updated
  C  the targets' organisation numbers of block A used as instruments: name, ISIN, CUSIP, ticker, last day listed
     (fills after block A)
The screen: target nation US, public target, deal value of $100m or more, every status (a bid that was withdrawn
moved the price too). The two dates of a year sit in cells of the sheet Params: `tools/bbgq/seal_coverage.py` reads a
bare number inside a first argument as a possible Datastream code, and a date is not an instrument.

No option code and no code of a set-aside market is in these files (condition C1 is run on them before they go out).

usage: python3 docs/data_requests/build_lseg_unusual_deals.py OUT_DIR"""
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = sys.argv[1]
sys.argv = sys.argv[:1]                     # the probe module reads its own OUT from argv on import
import build_lseg_equity_probe as v1  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

TAG = "2027-01-01"
FILES = [(2010, 2013), (2014, 2017), (2018, 2021), (2022, 2026)]
ROWS = 2500                                 # rows a year's block may fill (the probe month held 140 public targets worldwide)

SRC = [
    ("U-01", "https://community.developers.lseg.com/discussion/76568/how-to-return-m-a-deals-for-selected-countries-using-excel-tr-formula",
     "Excel form of the deals screen: SCREEN(U(IN(DEALS)/*UNV:DEALSMNA*/), BETWEEN(TR.MnAAnnDate,..,..)/*dt:Date*/, "
     "TR.MnADealValue(Scale=6)>=1, CURN=USD) with CH=Fd"),
    ("U-11", "repo: tools/bbgq/jobs/ut_lseg_probe_v1.py (run on this PC, 2027-01-01); docs/research/unusual_trades/",
     "on this PC the deals screen returned data for one month; the filters target nation US, public target and "
     "completed worked; these fields returned values: deal number, day announced, target, target's organisation "
     "number, acquiror, value, rank day, status, nations, public status of both sides, share owned after the deal, "
     "form, target's industry, day last updated, value with net debt, day effective, day withdrawn, target's SEDOL, "
     "share sought, attitude, price offered per share; an organisation number used as an instrument returned name, "
     "ISIN, CUSIP, ticker and last day listed"),
]

KEY = "TR.MnASDCDealNumber"
F_A = (KEY + ";TR.MnAAnnDate;TR.MnATarget;TR.MnATargetPermId;TR.MnAAcquiror;TR.MnADealValue(Scale=6);TR.MnAStatus;"
       "TR.MnAAttitude;TR.MnAPctOfSharesSought;TR.MnAOfferPricePerShare")
F_B = (KEY + ";TR.MnAEffectiveDate;TR.MnAWithdrawnDate;TR.MnARankDate;TR.MnATargetSedol;TR.MnAFormType;"
       "TR.MnATargetMacroInd;TR.MnAAcquirorPublicStatus;TR.MnAPctOfSharesOwnedPostMerger;TR.MnADateDealWasLastUpdated")
assert len(F_A) <= 255 and len(F_B) <= 255          # Excel takes at most 255 characters in one text of a formula
F_C = "TR.CommonName;TR.ISIN;TR.CUSIP;TR.TickerSymbol;TR.RetireDate"
BODY = ', IN(TR.MnATargetNation,""US""), IN(TR.MnATargetPublicStatus,""P""), TR.MnADealValue(Scale=6)>=100, CURN=USD'
PERMID_COL = "D"                            # block A starts in column A; the organisation number is its fourth field


def screen(d1, d2, fields):
    """the deals screen with its two dates taken from the sheet Params"""
    head = "SCREEN(U(IN(DEALS)/*UNV:DEALSMNA*/), BETWEEN(TR.MnAAnnDate,"
    tail = ")/*dt:Date*/%s)" % BODY
    return '=RDP.Data("%s"&%s&","&%s&"%s","%s","CH=Fd")' % (head, d1, d2, tail, fields)


def build(name, title, years):
    v1.P.clear()
    rown = {}
    for k, y in enumerate(years):
        d1, d2 = "Params!$B$%d" % (2 + 2 * k), "Params!$B$%d" % (3 + 2 * k)
        sd, si = "Deals_%d" % y, "Ids_%d" % y
        rown[sd], rown[si] = ROWS + 10, ROWS + 10
        probes = [
            ("%d" % y, sd, "takeover bids for listed US companies announced in %d, $100m or more: number, day, target, "
             "target's organisation number, acquiror, value, status, attitude, share sought, price per share" % y,
             screen(d1, d2, F_A), 12),
            ("%d" % y, sd, "the same bids of %d: day effective, day withdrawn, rank day, SEDOL, form, industry, acquiror's "
             "public status, share owned after, last update" % y, screen(d1, d2, F_B), 12),
            ("%d" % y, si, "the targets of %d by their organisation number: name, ISIN, CUSIP, ticker, last day listed "
             "(fills after the first block of the sheet %s)" % (y, sd),
             "=RDP.Data('%s'!$%s$%d:$%s$%d,\"%s\",\"CH=Fd RH=IN\")" % (sd, PERMID_COL, v1.ROW0 + 1, PERMID_COL, v1.ROW0 + ROWS, F_C), 8),
        ]
        for group, sheet, what, f, width in probes:
            assert len(f) <= 8192 and f.count("(") == f.count(")"), what
            v1.P.append(dict(group="Year " + group, sheet=sheet, what=what, f=f, cite="cited", src="U-01,U-11", pair="", kind="list", w=width))
    v1.OUT, v1.NAME, v1.TITLE, v1.TEST, v1.ROWN = OUT, name, title, [], rown
    v1.END, v1.READ_DATE = TAG, datetime.date.today().isoformat()
    v1.SOURCES = [s for s in v1.SOURCES if s[0] not in {x[0] for x in SRC}] + SRC
    path = v1.main()
    wb = load_workbook(path)
    wb["TestSet"]["A1"] = "This file asks about deals, not about listed companies: no test companies."
    ps = wb.create_sheet("Params")
    ps["A1"] = "Dates of the deals screens (numbers of the form yyyymmdd; the formulas on the deals sheets read them from here)."
    for k, y in enumerate(years):
        ps.cell(2 + 2 * k, 1, "first day asked, sheet Deals_%d" % y)
        ps.cell(2 + 2 * k, 2, y * 10000 + 101)
        ps.cell(3 + 2 * k, 1, "last day asked, sheet Deals_%d" % y)
        ps.cell(3 + 2 * k, 2, y * 10000 + 1231)
    ps.column_dimensions["A"].width = 40
    wb.save(path)
    return path, len(v1.P)


tot = 0
for a, b in FILES:
    p, n = build("LSEG_unusual_deals_%d-%d_v1.xlsx" % (a, b),
                 "LSEG request for the unusual-trades track: takeover bids for listed US companies, %d to %d" % (a, b),
                 list(range(a, b + 1)))
    tot += n
    print("%s | formulas %d" % (os.path.basename(p), n))
print("files %d | formulas %d" % (len(FILES), tot))
