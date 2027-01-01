"""LSEG Workspace probe for the "unusual trades" track (plan v1 of 2026-12-31, step 0): two small workbooks that ask
what LSEG can give on this PC. Nothing here is a data pull: every block is one test formula, most over one month
(September 2021, the month of a known insider case) or a handful of companies.

  A  deals       the M&A deals screen: does the cited form return data, which filters work (target nation, public
                 target, status), which fields exist (dates incl. a rumour date, identifiers of the target)
  B  stocks      on the stock itself (equity codes and US ISINs only): at-the-money implied volatility fields, option
                 statistics, short-interest history by single code, insider transactions of companies that were bought

NOT in these files: LSEG's own codes for single-stock options (the implied-volatility instrument of a stock, an
option contract). `tools/bbgq/seal_coverage.py` lets an equity code or a US ISIN through and nothing else, so a file
that names an option code is not given out until that check knows such codes (a registered change, with its own
re-read). The dates of the deals screen sit in cells of the sheet Params: the check reads a bare number inside a
first argument as a possible Datastream code, and a date is not an instrument. The sources of this file carry ids
with a hyphen (U-01 ...) for the same reason: a bare letter-and-number id reads as a code.

"cited" = the field name or the form appears in a source (sheet Sources); it does not mean it works on this licence.
"guess" = not found in a source; an error in that block is the answer.

usage: python3 docs/data_requests/build_lseg_unusual_probe.py OUT_DIR"""
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = sys.argv[1]
sys.argv = sys.argv[:1]                     # the probe module reads its own OUT from argv on import
import build_lseg_equity_probe as v1  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

TAG = "2026-12-31"
D1, D2 = 20210901, 20210930                 # the month of the deals probe
W1, W2 = 20210913, 20210917                 # one week, for the form without a value floor
PARAMS = [("first day of the month asked", D1), ("last day of the month asked", D2),
          ("first day of the week asked", W1), ("last day of the week asked", W2)]
P_D1, P_D2, P_W1, P_W2 = ("Params!$B$%d" % r for r in (2, 3, 4, 5))

SRC = [
    ("U-01", "https://community.developers.lseg.com/discussion/76568/how-to-return-m-a-deals-for-selected-countries-using-excel-tr-formula",
     "Excel form of the deals screen: SCREEN(U(IN(DEALS)/*UNV:DEALSMNA*/), BETWEEN(TR.MnAAnnDate,..,..)/*dt:Date*/, "
     "TR.MnADealValue(Scale=6)>=1, CURN=USD) with TR.MnASDCDealNumber, TR.MnAAnnDate, TR.MnADealValue(Scale=6) and CH=Fd; "
     "a nation filter of the form IN(TR.MnANationHQ(DealPartRole=A),..)"),
    ("U-02", "https://community.developers.refinitiv.com/discussion/comment/31338",
     "plain form SCREEN(U(IN(DEALS)),BETWEEN(TR.MnAAnnDate,..,..)) with TR.MnAAnnDate, TR.MnATarget, TR.MnATargetPermId, "
     "TR.MnAAcquiror, TR.MnAAcquirorPermId"),
    ("U-03", "https://community.developers.lseg.com/discussion/comment/88561",
     "deal fields used as columns: TR.MnADealValue, TR.MnAAcquirorPublicStatus, TR.MnATargetPublicStatus, TR.MnAStatus, "
     "TR.MnAPctOfSharesOwnedPostMerger, TR.MnAFormType; filter IN(TR.MnAStatus,C)"),
    ("U-04", "https://community.developers.refinitiv.com/discussion/comment/110144",
     "deal fields TR.MnARankDate, TR.MnARankValueIncNetDebt, TR.MnATargetPermId, TR.MnAAcquirorNation; the target's "
     "organisation number as the key of a screen"),
    ("U-05", "https://community.developers.lseg.com/discussion/91942/get-data-screener-ticker-symbol-translation",
     "ticker and RIC fields may not be available in the deals screen (LSEG's answer): the identifier fields here are guesses"),
    ("U-06", "https://community.developers.lseg.com/discussion/105891/deals-in-data-item-browser",
     "TR.RIC and TR.TickerSymbol asked in a deals screen next to the deal fields; TR.MnATargetNation, TR.MnATargetMacroInd"),
    ("U-07", "https://community.developers.refinitiv.com/discussion/comment/92570", "field TR.MnADateDealWasLastUpdated"),
    ("U-08", "https://community.developers.lseg.com/discussion/86246/how-to-get-a-time-series-of-implied-volatility-for-1-month-option-for-aapl-fb-for-last-3-years-u",
     "field names TR.30DAYATTHEMONEYIMPLIEDVOLATILITYINDEXFORCALLOPTIONS / ...FORPUTOPTIONS with .Date and SDate, EDate, "
     "Frq=D, cited for LSEG's implied-volatility instrument of a stock; here tried on the stock itself (a guess)"),
    ("U-09", "https://community.developers.lseg.com/discussion/44165/option-volume-traded-and-open-interest-for-a-stock",
     "LSEG's answer: call and put volume of all options of a stock is not available as a history; volume and open "
     "interest exist per option contract, expired ones included"),
    ("U-10", "repo: tools/bbgq/results/lseg_eq_probe_v1.txt, lseg_eq_probe_v2.txt; docs/research/equity/LSEG_equity_probe2_2026-11-20.md",
     "on this PC: Datastream SHORTINT returned a monthly history for one company asked alone and failed for a list of "
     "codes; insider transactions returned for live companies (one formula, 2010 onward); dead companies answer by ISIN"),
    ("S46", "repo: docs/research/equity/LSEG_equity_probe2_2026-11-20.md",
     "field names confirmed on this PC: TR.CommonName, TR.TickerSymbol, TR.ExchangeName over a list of instruments"),
]

INS = "TR.TransactionDate;TR.InsiderFullName;TR.InsiderRole;TR.AdjSharesTraded;TR.TransactionType;TR.TransactionPrice"
IV30 = ("TR.30DAYATTHEMONEYIMPLIEDVOLATILITYINDEXFORCALLOPTIONS.Date;TR.30DAYATTHEMONEYIMPLIEDVOLATILITYINDEXFORCALLOPTIONS;"
        "TR.30DAYATTHEMONEYIMPLIEDVOLATILITYINDEXFORPUTOPTIONS")
IV6090 = ("TR.60DAYATTHEMONEYIMPLIEDVOLATILITYINDEXFORCALLOPTIONS.Date;TR.60DAYATTHEMONEYIMPLIEDVOLATILITYINDEXFORCALLOPTIONS;"
          "TR.90DAYATTHEMONEYIMPLIEDVOLATILITYINDEXFORCALLOPTIONS")
IV_P = "SDate=2021-08-02 EDate=2021-09-30 Frq=D CH=Fd RH=IN"

# test companies of file B: identifiers from the user's own LSEG company list (LSEG\02_size\companies_v1.csv)
TEST_B = [("Apple", "AAPL.O", "US0378331005", "", "live"),
          ("JPMorgan Chase", "JPM.N", "US46625H1005", "", "live"),
          ("Coca-Cola", "KO.N", "US1912161007", "", "live"),
          ("GreenSky (bought 2022; deal announced 2021-09-15)", "US39572G1004", "US39572G1004", "", "bought"),
          ("Twitter (bought 2022)", "US90184L1026", "US90184L1026", "", "bought"),
          ("Activision Blizzard (bought 2023)", "US00507V1098", "US00507V1098", "", "bought"),
          ("Splunk (bought 2024)", "US8486371045", "US8486371045", "", "bought"),
          ("Seagen (bought 2023)", "US81181C1045", "US81181C1045", "", "bought"),
          ("Pioneer Natural Resources (bought 2024)", "US7237871071", "US7237871071", "", "bought"),
          ("Hess (bought 2025)", "US42809H1077", "US42809H1077", "", "bought"),
          ("Catalent (bought 2024)", "US1488061029", "US1488061029", "", "bought"),
          ("Ansys (bought 2025)", "US03662Q1058", "US03662Q1058", "", "bought"),
          ("Juniper Networks (bought 2025)", "US48203R1041", "US48203R1041", "", "bought")]
GSKY = "US39572G1004"
TS_ALL = "TestSet!$B$4:$B$%d" % (3 + len(TEST_B))
TS_BOUGHT = "TestSet!$B$7:$B$%d" % (3 + len(TEST_B))


def screen(body, fields, params="CH=Fd", fn="RDP.Data", d1=P_D1, d2=P_D2, unv=True):
    """the deals screen with its two dates taken from the sheet Params; `body` = further conditions, each starting ', '"""
    head = "SCREEN(U(IN(DEALS)%s), BETWEEN(TR.MnAAnnDate," % ("/*UNV:DEALSMNA*/" if unv else "")
    tail = ")%s%s)" % ("/*dt:Date*/" if unv else "", body)
    return '=%s("%s"&%s&","&%s&"%s","%s","%s")' % (fn, head, d1, d2, tail, fields, params)


VAL = ", TR.MnADealValue(Scale=6)>=100, CURN=USD"
KEY = "TR.MnASDCDealNumber"
BASE_F = KEY + ";TR.MnAAnnDate;TR.MnATarget;TR.MnATargetPermId;TR.MnAAcquiror;TR.MnADealValue(Scale=6)"


def build(name, title, test, probes, rown):
    v1.P.clear()
    v1.OUT, v1.NAME, v1.TITLE, v1.TEST, v1.ROWN = OUT, name, title, test, rown
    v1.END, v1.READ_DATE = TAG, datetime.date.today().isoformat()
    v1.SOURCES = [s for s in v1.SOURCES if s[0] not in {x[0] for x in SRC}] + SRC
    for group, sheet, what, f, cite, src, width in probes:
        v1.P.append(dict(group=group, sheet=sheet, what=what, f=f, cite=cite, src=src, pair="", kind="list", w=width))
    return v1.main()


# ------------------------------------------------------------------ file A: deals
A = []
S = "Deals_screen"
A.append(("1 Screen", S, "deals of September 2021 worth $100m or more: the Excel form of the screen (number, date, target, "
          "target's organisation number, acquiror, value)", screen(VAL, BASE_F), "cited", "U-01,U-02,U-04", 9))
A.append(("1 Screen", S, "same screen through the old TR function", screen(VAL, BASE_F, fn="TR"), "cited", "U-01", 9))
A.append(("1 Screen", S, "all deals announced in the week of 13 to 17 September 2021, plain form without a value floor",
          screen("", "TR.MnAAnnDate;TR.MnATarget;TR.MnATargetPermId;TR.MnAAcquiror;TR.MnAAcquirorPermId", d1=P_W1, d2=P_W2, unv=False),
          "cited", "U-02", 8))
S = "Deals_filters"
for what, cond, cite, src in (
        ("target's head office in the US (role T in the cited nation filter)", ', IN(TR.MnANationHQ(DealPartRole=T),""US"")', "guess", "U-01"),
        ("target nation US (field cited as a column)", ', IN(TR.MnATargetNation,""US"")', "guess", "U-06"),
        ("public target (field cited as a column; code P is a guess)", ', IN(TR.MnATargetPublicStatus,""P"")', "guess", "U-03"),
        ("public status P without a role", ', IN(TR.MnAPubStatus,""P"")', "guess", "U-03"),
        ("public status P of the target by role", ', IN(TR.MnAPubStatus(DealPartRole=T),""P"")', "guess", "U-01,U-03"),
        ("completed deals only", ', IN(TR.MnAStatus,""C"")', "cited", "U-03")):
    A.append(("2 Filters", S, "September 2021, $100m or more, AND " + what, screen(cond + VAL, BASE_F), cite, src, 9))
S = "Deals_fields"
A.append(("3 Fields", S, "fields cited as columns: rank date, status, nations, public status of both sides",
          screen(VAL, KEY + ";TR.MnARankDate;TR.MnAStatus;TR.MnATargetNation;TR.MnAAcquirorNation;TR.MnATargetPublicStatus;"
                 "TR.MnAAcquirorPublicStatus"), "cited", "U-03,U-04,U-06", 10))
A.append(("3 Fields", S, "fields cited as columns: share owned after the deal, form, target's industry, last update, value with net debt",
          screen(VAL, KEY + ";TR.MnAPctOfSharesOwnedPostMerger;TR.MnAFormType;TR.MnATargetMacroInd;TR.MnADateDealWasLastUpdated;"
                 "TR.MnARankValueIncNetDebt(Scale=6)"), "cited", "U-03,U-04,U-06,U-07", 9))
A.append(("3 Fields", S, "instrument fields in a deals screen (RIC, ticker)", screen(VAL, KEY + ";TR.RIC;TR.TickerSymbol"), "cited", "U-06", 6))
for fld in ("TR.MnARumorDate", "TR.MnADateRumored", "TR.MnADateOfRumor", "TR.MnAIsRumor", "TR.MnARumoredDeal",
            "TR.MnAEffectiveDate", "TR.MnADateEffective", "TR.MnAWithdrawnDate", "TR.MnADateWithdrawn",
            "TR.MnATargetTicker", "TR.MnATargetTickerSymbol", "TR.MnATargetCusip", "TR.MnATargetSedol", "TR.MnATargetRIC",
            "TR.MnATargetISIN", "TR.MnAPctOfSharesSought", "TR.MnAAttitude", "TR.MnAOfferPricePerShare"):
    A.append(("3 Fields", S, "field name guess %s (with the deal number)" % fld, screen(VAL, KEY + ";" + fld), "guess", "U-05", 5))
A.append(("4 Identifiers", "Deals_ids", "the targets' organisation numbers of the first block used as instruments: name, ISIN, CUSIP, "
          "ticker, last day listed (works only after the first block has filled)",
          '=RDP.Data(\'Deals_screen\'!$D$7:$D$406,"TR.CommonName;TR.ISIN;TR.CUSIP;TR.TickerSymbol;TR.RetireDate","CH=Fd RH=IN")',
          "guess", "U-04", 9))

# ------------------------------------------------------------------ file B: stocks
B = []
S = "Vol_on_stock"
B.append(("1 Volatility", S, "Apple: 30-day at-the-money implied volatility of calls and puts, daily, August to September 2021 "
          "(fields cited for LSEG's volatility instrument, tried on the stock)", v1.rd("AAPL.O", IV30, IV_P), "guess", "U-08", 7))
B.append(("1 Volatility", S, "GreenSky (by ISIN): the same fields over the weeks before its deal", v1.rd(GSKY, IV30, IV_P), "guess", "U-08", 7))
B.append(("1 Volatility", S, "whole test set in one formula, the same fields, September 2021",
          v1.rd(TS_ALL, IV30, "SDate=2021-09-01 EDate=2021-09-30 Frq=D CH=Fd RH=IN"), "guess", "U-08", 7))
B.append(("1 Volatility", S, "Apple: 60-day and 90-day fields", v1.rd("AAPL.O", IV6090, IV_P), "guess", "U-08", 7))
B.append(("1 Volatility", S, "Apple: option statistics of the stock today (put/call ratio, open interest of calls and of puts)",
          v1.rd("AAPL.O", "TR.PutCallRatio;TR.OptionOpenInterestCall;TR.OptionOpenInterestPut"), "guess", "U-09", 6))
S = "Short_interest"
B.append(("2 Short interest", S, "Apple asked alone by its Workspace code, monthly from 2009-12",
          v1.ds("<AAPL.O>", "SHORTINT", "2009-12-31"), "cited", "U-10,S42", 5))
B.append(("2 Short interest", S, "Apple asked alone, daily through 2021 (shows on which days the figure changes)",
          v1.ds("<AAPL.O>", "SHORTINT", "2020-12-31", frq="D"), "cited", "U-10,S42", 5))
B.append(("2 Short interest", S, "Coca-Cola asked alone, monthly from 2009-12", v1.ds("<KO.N>", "SHORTINT", "2009-12-31"), "cited", "U-10,S42", 5))
B.append(("2 Short interest", S, "JPMorgan Chase asked alone, monthly from 2009-12", v1.ds("<JPM.N>", "SHORTINT", "2009-12-31"), "cited", "U-10,S42", 5))
B.append(("2 Short interest", S, "a company that was bought, by ISIN: GreenSky, monthly from 2017-12",
          v1.ds(GSKY, "SHORTINT", "2017-12-31"), "guess", "U-10", 5))
B.append(("2 Short interest", S, "Workspace field with one past date (Apple, 2021-09-15)",
          v1.rd("AAPL.O", "TR.ShortInterest.date;TR.ShortInterest;TR.ShortInterestPctFloat", "SDate=2021-09-15 CH=Fd RH=IN"), "guess", "S34", 6))
S = "Insiders"
B.append(("3 Insiders", S, "a company that was bought, by ISIN: GreenSky, insider transactions, full history",
          v1.rd(GSKY, INS, "SDate=0D EDate=-30AY CH=Fd RH=IN"), "cited", "S33,U-10", 9))
B.append(("3 Insiders", S, "the ten companies that were bought, in one formula, 2019 to 2025",
          v1.rd(TS_BOUGHT, INS, "SDate=2019-01-01 EDate=2025-12-31 CH=Fd RH=IN"), "cited", "S33,U-10", 9))
B.append(("4 Identity", "Identity", "name, ticker, exchange and last day listed of the test set",
          v1.rd(TS_ALL, "TR.CommonName;TR.TickerSymbol;TR.ExchangeName;TR.RetireDate"), "cited", "S16,S46", 7))


def finish(path, test_note, params):
    wb = load_workbook(path)
    ts = wb["TestSet"]
    ts["A1"] = test_note
    for j, h in enumerate(("company", "Workspace instrument", "ISIN", "", "kind"), 1):
        ts.cell(3, j, h)
    if params:
        ps = wb.create_sheet("Params")
        ps["A1"] = "Dates of the deals screen (numbers of the form yyyymmdd; the formulas on the deals sheets read them from here)."
        for r, (lab, val) in enumerate(PARAMS, 2):
            ps.cell(r, 1, lab)
            ps.cell(r, 2, val)
        ps.column_dimensions["A"].width = 34
    wb.save(path)


for p in A + B:
    assert len(p[3]) <= 8192 and p[3].count("(") == p[3].count(")"), p[2]
pa = build("LSEG_unusual_probe_A_deals_v1.xlsx", "LSEG probe A for the unusual-trades track: the M&A deals screen (September 2021)",
           [], A, {"Deals_screen": 6000, "Deals_filters": 3000, "Deals_fields": 3000, "Deals_ids": 1000})
finish(pa, "This file asks about deals, not about listed companies: no test companies.", True)
pb = build("LSEG_unusual_probe_B_stocks_v1.xlsx", "LSEG probe B for the unusual-trades track: volatility, short interest and insiders by stock",
           TEST_B, B, {"Vol_on_stock": 3000, "Short_interest": 3000, "Insiders": 20000, "Identity": 200})
finish(pb, "Test companies (formulas on the data sheets refer to B4:B%d). Companies that were bought are given by ISIN." % (3 + len(TEST_B)), False)
print("A formulas %d | B formulas %d" % (len(A), len(B)))
