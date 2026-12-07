"""LSEG workbooks for the market monitor (MONITOR_PROTOCOL.md part 1, class L; plan v1.1 sections 5.6 and 9).
Empty formula templates only: the user opens each file in Excel with Workspace signed in, waits until the Check sheet's
B4 stops changing, saves (Ctrl+S). Values never leave her PC: the PC job tools/bbgq/jobs/mon_lseg_v1.py turns them into
real-time fifths (1-5) and on/off flags, prints only counts and dates, and seals the fifths with the site password that
the user saved once in site_key.txt in the same folder (monitor-1.0.1, check M5).

USER RULE 2026-11-26: chopped small (at most ~360 monthly or ~60 daily series per file), one small block per formula
(here: one code and one field per formula), one sheet per market, no stray sheets.
Layout = docs/data_requests/lseg_pull_helpers.py (read by tools/lseg/lsegdata.read_workbook): Check sheet, then blocks
with the id in row 2, the label in row 3 ("[indicator:role] what"), the formula text in row 4 and the formula in row 6.
Field names marked "guess" are unproven; an error text in a block is a useful answer (the job reports which work).

Files: MON1_spx_options (implied volatility, skew, put/call and open interest probes), MON2_forward_eps (S&P 500 and
sector 12-month forward earnings, prices, US 10-year yield, CPI), MON3_rate_futures (Eurodollar 1981-2023, SOFR 2018-),
MONW_weekly (daily, last 3 months, the same items; refreshed every week).
usage: python3 docs/data_requests/build_lseg_monitor.py [out dir] [--choices CHOICES.csv]
  CHOICES.csv (written later from the job report: indicator,role,formula) replaces the guesses in MONW by the formula
  that worked.
"""
import csv
import datetime as dt
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter as L

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lseg_monitor_2026-12-06")
END = "2026-12-04"
# monitor-1.0.1 (check S10): the weekly HistoricalPricing blocks start 90 days before the build day and end far ahead
WEEK_START = (dt.date.today() - dt.timedelta(days=90)).strftime("%d-%b-%Y")
ROW0, ROWN, W = 6, 12000, 4
MAX = {"M": 360, "D": 60}
DSOPT = ("RowHeader=true;TimeSeriesList=true;ColHeader=true;DispSeriesDescription=false;YearlyTSFormat=false;"
         "QuarterlyTSFormat=false")


def ds(code, dt="", start="1984-12-31", end="-0D", frq="M"):
    return '=DSGRID("%s","%s","%s","%s","%s","%s","")' % (code, dt, start, end, frq, DSOPT)


def rd(ric, field, start="1996-01-01", end=END, frq="M"):
    return '=RDP.Data("%s","%s.date;%s","SDate=%s EDate=%s Frq=%s CH=Fd RH=IN")' % (ric, field, field, start, end, frq)


def hp(ric, start="01-Jan-2018", end="04-Dec-2026", interval="P1M"):
    return ('=RDP.HistoricalPricing("%s","CLOSE","START:%s END:%s INTERVAL:%s SOURCE:RFV",,'
            '"SORT:ASC TSREPEAT:NO CH:Fd RH:Timestamp")' % (ric, start, end, interval))


# (sheet, indicator:role, what, formula-maker(per)) ; per = "M" history, "D" weekly file
IV = [("30DAY", "1m"), ("360DAY", "12m")]
ITEMS = []
for days, tag in IV:
    for k, fld in enumerate(("TR.%sAtTheMoneyImpliedVolatilityIndexForCallOptions" % days.title(),
                             "TR.%sATMIVCALL" % days, "TR.%sATMIVPUT" % days)):
        ITEMS.append(("SPX_IV", "spx_iv_%s" % tag if tag == "1m" else "spx_iv_slope", "iv%s" % tag,
                      "S&P 500 %s at-the-money implied volatility (guess %d)" % (tag, k + 1),
                      lambda per, fld=fld: rd(".SPX", fld, frq=per) if per == "M" else rd(".SPX", fld, "-90", "0", "D")))
for k, (fp, fc) in enumerate((("TR.30DAYPUT25DELTAIV", "TR.30DAYCALL25DELTAIV"),
                              ("TR.25DeltaPutImpliedVolatility30Day", "TR.25DeltaCallImpliedVolatility30Day"))):
    ITEMS.append(("SPX_SKEW", "spx_skew_25d", "put25", "S&P 500 1-month 25-delta put implied volatility (guess %d)" % (k + 1),
                  lambda per, f=fp: rd(".SPX", f, frq=per) if per == "M" else rd(".SPX", f, "-90", "0", "D")))
    ITEMS.append(("SPX_SKEW", "spx_skew_25d", "call25", "S&P 500 1-month 25-delta call implied volatility (guess %d)" % (k + 1),
                  lambda per, f=fc: rd(".SPX", f, frq=per) if per == "M" else rd(".SPX", f, "-90", "0", "D")))
for fld, what in (("TR.PutCallRatio", "put/call volume ratio"), ("TR.OptionOpenInterestPut", "put open interest"),
                  ("TR.OptionOpenInterestCall", "call open interest")):
    ITEMS.append(("SPX_PCR", "probe", fld.lower().replace(".", "_"), "S&P 500 options %s (guess; probe only, no indicator)" % what,
                  lambda per, f=fld: rd(".SPX", f, frq=per) if per == "M" else rd(".SPX", f, "-90", "0", "D")))
# forward earnings, prices, yield, CPI (Datastream)
ITEMS += [
    ("SP500", "fwd_erp", "spx_fe", "S&P 500 12-month forward EPS, I/B/E/S (@:USSP500 A12FE; worked in L8)",
     lambda per: ds("@:USSP500", "A12FE", frq=per) if per == "M" else ds("@:USSP500", "A12FE", "-3M", frq="D")),
    ("SP500", "fwd_erp", "spx_px", "S&P 500 price index (S&PCOMP)",
     lambda per: ds("S&PCOMP", "PI", frq=per) if per == "M" else ds("S&PCOMP", "PI", "-3M", frq="D")),
    ("US_RATES", "fwd_erp", "us10y", "US 10-year benchmark yield (TRUS10T RY)",
     lambda per: ds("TRUS10T", "RY", frq=per) if per == "M" else ds("TRUS10T", "RY", "-3M", frq="D")),
    ("US_RATES", "fwd_erp", "uscpi", "US consumer prices (USCONPRCF)",
     lambda per: ds("USCONPRCF", "", frq="M") if per == "M" else ds("USCONPRCF", "", "-6M", frq="M")),
]
SECT = [("IT", "Information technology"), ("EN", "Energy"), ("MA", "Materials"), ("IN", "Industrials"),
        ("CD", "Consumer discretionary"), ("CS", "Consumer staples"), ("HC", "Health care"), ("FN", "Financials"),
        ("CM", "Communication services"), ("UT", "Utilities"), ("RE", "Real estate")]
for code, name in SECT:
    role = "it_fe" if code == "IT" else "sector_fe"
    ind = "tech_fwd_pe" if code == "IT" else "probe"
    ITEMS.append(("SECTORS", ind, role, "S&P 500 %s 12-month forward EPS (@:USSP5%s A12FE, guess)" % (name.lower(), code),
                  lambda per, c=code: ds("@:USSP5" + c, "A12FE", frq=per) if per == "M" else
                  ds("@:USSP5" + c, "A12FE", "-3M", frq="D")))
for k, c in enumerate(("S&P5IT", "S&P5INFT")):
    ITEMS.append(("SECTORS", "tech_fwd_pe", "it_px", "S&P 500 information technology price index (%s, guess %d)" % (c, k + 1),
                  lambda per, c=c: ds(c, "PI", frq=per) if per == "M" else ds(c, "PI", "-3M", frq="D")))
# rate futures: Eurodollar (Datastream continuous, worked in L10) and SOFR
for root, near, far, st in (("ED", "<EDc1>", "<EDc5>", "1981-12-31"), ("SOFR", "<SRAc1>", "<SRAc5>", "2018-05-31")):
    for role, code in (("near", near), ("far", far)):
        ITEMS.append((root, "rate_path_fut", "%s_%s" % (root.lower(), role),
                      "%s futures, %s contract (%s)" % (root, "nearest" if role == "near" else "fifth", code),
                      lambda per, c=code, st=st: ds(c, "", st, frq=per) if per == "M" else ds(c, "", "-3M", frq="D")))
for role, ric in (("sofr_near", "SRAc1"), ("sofr_far", "SRAc5")):
    ITEMS.append(("SOFR", "rate_path_fut", role, "SOFR futures %s via historical pricing (%s)" % (role.split("_")[1], ric),
                  lambda per, r=ric: hp(r) if per == "M" else hp(r, WEEK_START, "31-Dec-2030", "P1D")))

FILES = {"MON1_spx_options": ("SPX_IV", "SPX_SKEW", "SPX_PCR"), "MON2_forward_eps": ("SP500", "US_RATES", "SECTORS"),
         "MON3_rate_futures": ("ED", "SOFR")}


def write(name, title, items, per):
    wb = Workbook()
    ck = wb.active
    ck.title = "Check"
    B = Font(bold=True)
    sheets, pos, rows = {}, {}, []
    if len(items) > MAX[per]:
        raise ValueError("%s: %d series > %d" % (name, len(items), MAX[per]))
    for k, (sh, ind, role, what, f) in enumerate(items, 1):
        if sh not in sheets:
            sheets[sh], pos[sh] = wb.create_sheet(sh), 0
        ws, c = sheets[sh], 1 + pos[sh] * W
        pos[sh] += 1
        pid = "%s-%03d" % (name.split("_")[0], k)
        ftxt = f(per)
        ws.cell(2, c, pid).font = B
        ws.cell(3, c, "[%s:%s] %s" % (ind, role, what))
        ws.cell(4, c, "formula: " + ftxt[1:])
        ws.cell(ROW0, c, ftxt)
        rows.append((pid, sh, "[%s:%s] %s" % (ind, role, what), ftxt[1:], "'%s'!%s%d" % (sh, L(c), ROW0),
                     "'%s'!%s%d:%s%d" % (sh, L(c), ROW0, L(c + W - 2), ROWN)))
    ck["A1"] = title
    ck["A1"].font = Font(bold=True, size=14)
    ck["A2"] = ("1. Open in Excel with Workspace signed in.   2. Wait until the number in B4 has not changed for one minute.   "
                "3. Press Ctrl+S (keep the file name). Errors in some blocks are expected (guessed field names).")
    r1, rn = 8, 7 + len(rows)
    ck["A4"] = "blocks with data"
    ck["A4"].font = B
    ck["B4"] = '=COUNTIF(F%d:F%d,">0")&" of %d"' % (r1, rn, len(rows))
    ck["B4"].font = Font(bold=True, size=13)
    for j, h in enumerate(("id", "sheet", "what", "formula", "status", "numbers found"), 1):
        ck.cell(7, j, h).font = B
    for k, (pid, sh, lab, ftxt, cell, rng) in enumerate(rows):
        r = r1 + k
        for j, v in enumerate((pid, sh, lab, ftxt), 1):
            ck.cell(r, j, v)
        ck.cell(r, 5, '=IF(ISERROR(%s),"Excel error (add-in not loaded?)",IF(F%d>0,"data","text: "&LEFT(%s&"",70)))'
                % (cell, r, cell))
        ck.cell(r, 6, '=SUMPRODUCT(--ISNUMBER(%s))' % rng)
    for col, w in zip("ABCDEF", (10, 14, 60, 70, 50, 14)):
        ck.column_dimensions[col].width = w
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".xlsx")
    wb.save(p)
    print("%-26s %3d formulas (%s) | %s" % (name + ".xlsx", len(rows), "monthly" if per == "M" else "daily",
                                           ", ".join("%s %d" % kv for kv in pos.items())))
    return p


def choices(path):
    """indicator,role,formula -> {(indicator, role): formula} (the formula that worked, written from the job report)."""
    out = {}
    if path and os.path.exists(path):
        for r in csv.DictReader(open(path, newline="")):
            out[(r["indicator"], r["role"])] = r["formula"]
    return out


def main(argv):
    global OUT
    cpath = argv[argv.index("--choices") + 1] if "--choices" in argv else None
    ch = choices(cpath)
    args = [a for a in argv if not a.startswith("--") and a != cpath]
    if args:
        OUT = args[0]
    made = []
    for name, sheets in FILES.items():
        made.append(write(name, "Market monitor LSEG history file %s (monthly)" % name.split("_")[0],
                          [it for it in ITEMS if it[0] in sheets], "M"))
    weekly = [it for it in ITEMS if it[1] != "probe"]
    if ch:
        # check S10: keep, per role, the weekly (daily) form of the history formula that worked, so history and weekly
        # read the same field; a chosen text that matches no item is used as written
        seen, weekly2 = set(), []
        for sh, ind, role, what, f in weekly:
            want = ch.get((ind, role))
            if want is None:
                weekly2.append((sh, ind, role, what, f))
            elif (ind, role) not in seen and f("M").lstrip("=") == want.lstrip("="):
                seen.add((ind, role))
                weekly2.append((sh, ind, role, what + " (chosen)", f))
        for (ind, role), t in ch.items():
            if (ind, role) not in seen and ind != "probe" and any(it[1] == ind and it[2] == role for it in weekly):
                sh = next(it[0] for it in weekly if it[1] == ind and it[2] == role)
                weekly2.append((sh, ind, role, "chosen formula as written", lambda per, t=t: "=" + t.lstrip("=")))
        weekly = weekly2
    made.append(write("MONW_weekly", "Market monitor LSEG weekly file (daily, last 3 months; refresh every week)",
                      weekly, "D"))
    with open(os.path.join(OUT, "README.txt"), "w") as f:
        f.write("Market monitor LSEG files (empty formula templates, built by docs/data_requests/build_lseg_monitor.py).\n"
                "Copy to G:\\My Drive\\Screener project\\LSEG\\11_monitor on the PC. Refresh MON1-MON3 once (history), and\n"
                "MONW_weekly every week before the Saturday run: open with Workspace signed in, wait until Check!B4 stops\n"
                "changing, Ctrl+S. Then the job mon_lseg_v1 (tools/bbgq/jobs) turns them into fifths 1-5 and flags only,\n"
                "and seals them with the site password: save that password ONCE in site_key.txt in the same folder (one\n"
                "line, nothing else); without that file the job writes no fifths. Never paste the password into a chat.\n"
                "Nothing in these files may be committed or pasted anywhere (licence: values stay on the PC).\n")
    return made


if __name__ == "__main__":
    main(sys.argv[1:])
