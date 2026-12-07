"""Market monitor board: the 85 registered indicators in 12 groups (docs/research/monitor/MONITOR_PROTOCOL.md part 1,
registered 2026-12-06 before this code). Declarations only; the calculations are in macro/monitor/board.py (CALC), one per id.
Change = new VERSION + macro/CHANGES.md entry first. Macro Compass (macro/registry.py 5.0.2) is a separate, frozen module.
"""
VERSION = "monitor-1.0.1"
GRID_START = "1950-01"          # first month of the monthly grid
SHOW_FROM = "1975-01"           # first month of the time machine
MIN_READINGS = 120              # 10 years of the indicator's own readings before a score
LAST_WINDOW = 240               # window "two": also ranked among the last 20 years of readings
STALE_EXTRA = 2                 # a tile is stale when its data date is older than its delay plus 2 months
GROUPS = [
    ("growth", "Economy", "Is the economy slowing?"),
    ("inflation", "Inflation", "Are prices speeding up?"),
    ("rates", "Rates and the Fed", "Is money getting tighter?"),
    ("credit", "Credit", "Is borrowing getting harder?"),
    ("stress", "Market stress", "Are markets in risk-off mode?"),
    ("internals", "Market health", "Are most industries joining in?"),
    ("valuation", "Valuation", "Are stocks priced for perfection?"),
    ("fuel", "Fuel", "Are energy costs biting?"),
    ("tech", "Tech", "Is the tech trade stretched or cracking?"),
    ("global", "Global and the dollar", "Is the rest of the world pulling back?"),
    ("priced", "Priced in", "How much good news do prices already assume?"),
    ("flows", "Positioning and flows", "Who is crowded in, and who could be forced out?"),
]

I = []


def ind(id, group, name, what, dir, cls, start, src, delay, window="all", ref=None, unit="", note=""):
    I.append(dict(id=id, group=group, name=name, what=what, dir=dir, cls=cls, start=start, src=src, delay=delay,
                  window=window, ref=ref, unit=unit, note=note))


# ---------------------------------------------------------------- economy
ind("sahm", "growth", "Unemployment rise off its low (Sahm rule)",
    "Unemployment rate, 3-month average, minus its lowest 3-month average of the previous 12 months", +1, "B", "1960-03",
    "ALFRED first release of UNRATE", "1 month", ref=0.5, unit="pts")
ind("payrolls", "growth", "Payroll jobs, 6-month change",
    "Payroll jobs now against 6 months earlier, % at an annual rate", -1, "B", "1955-05",
    "ALFRED first release of PAYEMS", "1 month", unit="%")
ind("indpro", "growth", "Industrial production vs a year ago",
    "Industrial production against 12 months earlier, %; across a change of index base the base-change month is left out "
    "and the other 11 monthly changes are scaled to 12 months", -1, "B", "1927-01",
    "ALFRED first release of INDPRO (latest INDPRO only to find base changes)", "1 month", unit="%")
ind("housing", "growth", "Housing starts, 6-month change",
    "Housing starts, average of the last 3 months against the 3 months ending 6 months earlier, %", -1, "B", "1960-07",
    "ALFRED first release of HOUST", "1 month", unit="%")
ind("claims", "growth", "First-time jobless claims vs a year ago",
    "Initial jobless claims (not seasonally adjusted), last 4 weeks against the same 4 weeks a year earlier, %", +1, "A",
    "1967-01", "FRED ICNSA (new fetch)", "5 days after the week ends", unit="%")
ind("curve", "growth", "Yield curve (10-year minus 3-month)",
    "10-year Treasury yield minus the 3-month Treasury bill rate (monthly averages)", -1, "A", "1953-04",
    "FRED GS10, TB3MS", "none", ref=0.0, unit="pts")
ind("gdp", "growth", "Real GDP growth as first published",
    "Real GDP growth in the latest quarter at an annual rate, as first published", -1, "B",
    "1965-11 (RTDSM) / ALFRED vintages of A191RL1Q225SBEA",
    "Philadelphia Fed real-time data set ROUTPUT vintages, growth inside one vintage (new fetch); where RTDSM has no "
    "vintage, the ALFRED first release of A191RL1Q225SBEA (BEA's published % change at an annual rate; new fetch) (1.0.1)",
    "2 months after the quarter", unit="%")
# ---------------------------------------------------------------- inflation
ind("cpi", "inflation", "Consumer prices vs a year ago",
    "Consumer price index, all items, not seasonally adjusted (never revised), against 12 months earlier, %", +1, "A",
    "1913-01", "FRED CPIAUCNS", "1 month", unit="%")
ind("core_cpi", "inflation", "Core consumer prices vs a year ago",
    "Consumer prices excluding food and energy, not seasonally adjusted (never revised), against 12 months earlier, %", +1,
    "A", "1957-01", "FRED CPILFENS (new fetch)", "1 month", ref=2.0, unit="%")
ind("cpi_speed", "inflation", "Is inflation speeding up",
    "Consumer-price inflation over the past year minus the same measure 6 months earlier, points", +1, "A", "1913-01",
    "FRED CPIAUCNS", "1 month", unit="pts")
ind("expect", "inflation", "Households' expected inflation",
    "University of Michigan survey: expected inflation over the next 12 months, %", +1, "A", "1978-01", "FRED MICH",
    "none (final reading at month-end)", unit="%")
ind("stockbond", "inflation", "Stocks and bonds moving together",
    "Correlation of monthly S&P 500 and 10-year Treasury returns over the last 12 months", +1, "A", "1953-04",
    "market returns (French market before SPY), GS10", "none", ref=0.0)
# ---------------------------------------------------------------- rates and the Fed
ind("fed_gate", "rates", "Fed funds above its 2-year low",
    "Fed funds rate minus its lowest monthly level of the previous 24 months, points", +1, "A", "1954-07", "FRED FEDFUNDS",
    "none", ref=1.0, unit="pts")
ind("y10_12m", "rates", "10-year yield, 12-month change", "10-year Treasury yield, change over 12 months, points", +1, "A",
    "1953-04", "FRED GS10", "none", unit="pts")
ind("y10_speed", "rates", "10-year yield, 3-month change", "10-year Treasury yield, change over 3 months, points", +1, "A",
    "1953-04", "FRED GS10", "none", unit="pts")
ind("realyield", "rates", "Real 10-year yield",
    "10-year Treasury yield minus consumer-price inflation over the past year (CPI not seasonally adjusted), points", +1, "A",
    "1953-04", "FRED GS10, CPIAUCNS", "1 month (CPI)", unit="pts")
ind("y10_ngdp", "rates", "10-year yield against growth in money terms",
    "10-year Treasury yield minus nominal GDP against 4 quarters earlier as known at the time, points", +1, "B",
    "1965-11 (RTDSM)",
    "GS10; Philadelphia Fed RTDSM NOUTPUT vintages, growth inside one vintage (new fetch); missing where RTDSM has no "
    "vintage (1.0.1)",
    "2 months after the quarter", ref=0.0, unit="pts")
ind("bondvol", "rates", "Swings in the 10-year yield",
    "Standard deviation of daily changes in the 10-year Treasury yield over the last 63 trading days, annualised, points",
    +1, "A", "1962-01", "FRED DGS10 (daily)", "none", unit="pts")
ind("m2", "rates", "Money supply growth", "M2 money supply against 12 months earlier, %, as known at the time", -1, "B",
    "1980-01", "ALFRED first release of M2SL", "1 month", unit="%")
# ---------------------------------------------------------------- credit
ind("baa", "credit", "Corporate bond spread (Baa minus 10-year)",
    "Moody's Baa corporate bond yield minus the 10-year Treasury yield (monthly averages), points", +1, "A", "1953-04",
    "FRED BAA10YM", "none", unit="pts")
ind("baa_speed", "credit", "Corporate bond spread, 6-month change", "Change in the Baa spread over 6 months, points", +1,
    "A", "1953-04", "FRED BAA10YM", "none", unit="pts")
ind("quality", "credit", "Lowest against highest grade (Baa minus Aaa)",
    "Moody's Baa yield minus Moody's Aaa yield, points", +1, "A", "1953-04", "FRED BAA10YM, AAA10YM", "none", unit="pts")
ind("hy_vs_tsy", "credit", "Junk bonds against Treasuries, 3 months",
    "Return of the high-yield bond fund HYG minus the 7-10 year Treasury fund IEF over 3 months, points", -1, "A", "2007-04",
    "Yahoo HYG, IEF", "none", unit="pts")
ind("banks", "credit", "Bank stocks against the market, 6 months",
    "Bank stocks (KBE; Fama-French banks before it trades) minus the market, 6-month return, points", -1, "A", "1926-07",
    "Yahoo KBE, French 49 industries, SPY / French market", "none", unit="pts")
ind("lending", "credit", "Banks tightening business-loan standards",
    "Net share of banks tightening standards on business loans to large and mid-size firms (Fed senior loan officer survey), %",
    +1, "A", "1990-04", "FRED DRTSCILM", "2 months after the survey quarter's first month", ref=0.0, unit="%")
ind("ebp", "credit", "Excess bond premium (Fed model)",
    "The part of corporate bond spreads not explained by expected default (Gilchrist-Zakrajsek, Federal Reserve)", +1, "C",
    "1973-01", "Federal Reserve EBP file", "1 month", unit="pts", note="model estimate, revised: shown only")
# ---------------------------------------------------------------- market stress
ind("vol", "stress", "Stock market swings",
    "Standard deviation of the last 6 monthly S&P 500 returns, annualised, %", +1, "A", "1926-07",
    "market returns (French market before SPY)", "none", unit="%")
ind("trend", "stress", "S&P 500 against its 10-month average", "S&P 500 total return level against its 10-month average, %",
    -1, "A", "1926-07", "market returns (French market before SPY)", "none", ref=0.0, unit="%")
ind("drawdown", "stress", "S&P 500 below its 12-month high",
    "S&P 500 total return level against its highest month-end of the last 12 months, %", -1, "A", "1926-07",
    "market returns (French market before SPY)", "none", unit="%")
ind("dollar_break", "stress", "Dollar breaking out",
    "Dollar index against its highest level of the previous 12 months, %", +1, "A", "1973-01",
    "Yahoo DXY; Fed trade-weighted dollar before", "none", unit="%")
ind("small_large", "stress", "Small against large stocks, 6 months",
    "Small minus large US stocks, 6-month return (Fama-French size factor; IWM minus SPY in months French has not published), points",
    -1, "A", "1926-07", "French factors, Yahoo IWM, SPY", "none", unit="pts")
# ---------------------------------------------------------------- market health
ind("cyc_def", "internals", "Cyclical against defensive stocks",
    "Cyclical industries (home builders, banks, transports, retail, metals) minus defensive (utilities, staples, health care), 6-month return, points",
    -1, "A", "1926-07", "industry ETFs, French industries before", "none", unit="pts")
ind("staples_disc", "internals", "Staples against discretionary stocks",
    "Consumer staples minus consumer discretionary, 6-month return, points", +1, "A", "1926-07",
    "XLP, XLY, French industries before", "none", unit="pts")
ind("breadth", "internals", "Industries in an uptrend",
    "Share of the 20 industries above their 10-month average, %", -1, "A", "1926-07", "industry ETFs, French industries before",
    "none", unit="%")
ind("breakdowns", "internals", "Industries in a bear market",
    "Share of the 20 industries 20% or more below their 12-month high, %", +1, "A", "1926-07",
    "industry ETFs, French industries before", "none", unit="%")
ind("homebuilders", "internals", "Home builders against the market, below their 2-year peak",
    "Home builders' return relative to the market against its best level of the last 24 months, %", -1, "A", "1926-07",
    "ITB, French construction industries before", "none", unit="%")
# ---------------------------------------------------------------- valuation
ind("cape", "valuation", "Price against 10 years of earnings (CAPE)",
    "S&P 500 price over the 10-year average of earnings after inflation, earnings counted 6 months after their month",
    +1, "A", "1881-01", "Shiller ie_data (P, E, CPI); S&P 500 month-end close; multpl earnings after Shiller's last month (new fetch)",
    "earnings 6 months", window="two", note="published earnings used only after 6 months, when final")
ind("ey_gap", "valuation", "Earnings yield against the 10-year yield",
    "Last 12 months' earnings (counted 6 months late) over the S&P 500 price, minus the 10-year Treasury yield, points", -1,
    "A", "1953-04", "Shiller / multpl earnings, S&P 500, GS10", "earnings 6 months", unit="pts")
ind("mcap_gdp", "valuation", "Stock market value against the economy",
    "Market value of US corporate equity against GDP (Fed financial accounts), as first published, % (units: 1.3 item 4b)",
    +1, "B", "2013-04", "ALFRED first release of NCBEILQ027S and GDP", "3 months after the quarter", window="two", unit="%")
ind("rally", "valuation", "Speed of the rally",
    "6-month S&P 500 return divided by its swings (standard deviation of the 6 monthly returns times the square root of 6)",
    +1, "A", "1926-07", "market returns", "none")
ind("leadership", "valuation", "Narrow leadership",
    "S&P 500 12-month return minus that of the median of the 20 industries, points", +1, "A", "1926-07",
    "market and industry returns", "none", unit="pts")
# ---------------------------------------------------------------- fuel
ind("oil_12m", "fuel", "Oil vs a year ago", "WTI crude oil (monthly average spot price) against 12 months earlier, %", +1, "A",
    "1946-01", "FRED WTISPLC", "1 month", unit="%")
ind("oil_6m", "fuel", "Oil, 6-month change", "WTI crude oil against 6 months earlier, %", +1, "A", "1946-01", "FRED WTISPLC",
    "1 month", unit="%")
ind("oil_real", "fuel", "Oil price after inflation",
    "WTI crude oil divided by consumer prices (CPI not seasonally adjusted), index", +1, "A", "1946-01",
    "FRED WTISPLC, CPIAUCNS", "1 month", window="two")
ind("energy_rel", "fuel", "Energy stocks against the market, 6 months",
    "Energy stocks (XLE; French oil industry before) minus the market, 6-month return, points", +1, "A", "1926-07",
    "Yahoo XLE, French industries", "none", unit="pts")
ind("oil_curve", "fuel", "Nearest oil contract against the next",
    "WTI futures: nearest contract against the second, % (above zero: supply is tight now)", +1, "A", "1983-04",
    "EIA NYMEX contracts 1 and 2", "none", ref=0.0, unit="%")
ind("fuel_share", "fuel", "Energy's share of consumer spending",
    "Spending on energy goods and services as a share of all consumer spending, %", +1, "C", "1959-01",
    "FRED DNRGRC1M027SBEA, PCE (new fetch)", "1 month", window="two", unit="%", note="revised national accounts: shown only")
# ---------------------------------------------------------------- tech
ind("tech_lead", "tech", "Tech against the market, 12 months",
    "Tech stocks (XLK; average of French chips, computers and software before) minus the market, 12-month return, points",
    +1, "A", "1926-07", "Yahoo XLK, French industries", "none", unit="pts")
ind("tech_break", "tech", "Tech below its best relative level",
    "Tech stocks' return relative to the market against its best level of the last 24 months, %", -1, "A", "1926-07",
    "Yahoo XLK, French industries", "none", unit="%")
ind("tech_breadth", "tech", "Tech industries in an uptrend",
    "Share of tech industries (chips, computers, software, lab equipment, telecom) above their 10-month average, %", -1, "A",
    "1926-07", "French industries; SMH, IGV, VOX where French has not published", "none", unit="%")
ind("chips_break", "tech", "Chip stocks below their 12-month high",
    "Chip stocks (SMH; French chips industry before) against their highest month-end of the last 12 months, %", -1, "A",
    "1926-07", "Yahoo SMH, French industries", "none", unit="%")
ind("tech_capex", "tech", "Big tech's capital spending",
    "Capital spending of Apple, Microsoft, Alphabet, Amazon, Meta, Nvidia and Oracle, last 4 quarters against the 4 before, %, as first filed",
    +1, "B", "2009-01", "SEC company facts (new fetch; XBRL PaymentsToAcquirePropertyPlantAndEquipment)", "from the filing date",
    unit="%")
ind("tech_debt", "tech", "Big tech's borrowing",
    "Long-term debt of the same seven companies against a year earlier, %, as first filed", +1, "B", "2009-01",
    "SEC company facts (new fetch; LongTermDebt, LongTermDebtNoncurrent)", "from the filing date", unit="%")
ind("cap_vs_equal", "tech", "Largest stocks against the typical stock",
    "Cap-weighted S&P 500 (SPY) minus equal-weighted S&P 500 (RSP), 12-month return, points", +1, "A", "2003-05",
    "Yahoo SPY, RSP", "none", unit="pts")
ind("tech_fwd_pe", "tech", "Tech's forward valuation against the market (LSEG)",
    "Information technology sector forward price/earnings over the S&P 500's (I/B/E/S 12-month forward earnings)", +1, "L",
    "1985 (expected)", "LSEG Datastream I/B/E/S (user's PC)", "none", note="licensed: shown only as a fifth 1-5")
# ---------------------------------------------------------------- global
ind("dollar_12m", "global", "Dollar vs a year ago", "Dollar index against 12 months earlier, %", +1, "A", "1973-01",
    "Yahoo DXY; Fed trade-weighted dollar before", "none", unit="%")
ind("em_fx", "global", "Emerging-market currencies vs a year ago",
    "Average 12-month change of the South African rand, Indian rupee, Korean won, Mexican peso and Brazilian real against the dollar (those quoted), %",
    -1, "A", "1971-01", "FRED EXSFUS, EXINUS, EXKOUS, EXMXUS, EXBZUS", "none", unit="%")
ind("copper_12m", "global", "Copper vs a year ago", "Copper (World Bank monthly average) against 12 months earlier, %", -1,
    "A", "1960-01", "World Bank commodity prices (pink sheet)", "1 month", unit="%")
ind("yields_abroad", "global", "German and UK 10-year yields, 12-month change",
    "Average 12-month change of the German and UK 10-year government bond yields, points", +1, "A", "1956-05",
    "FRED IRLTLT01DEM156N, IRLTLT01GBM156N (OECD)", "1 month", unit="pts")
ind("cli_major", "global", "Leading indicators, G7",
    "OECD composite leading indicators, average of the G7, change over 6 months", -1, "C", "1990-01", "OECD CLI",
    "1 month", note="revised: shown only")
ind("cli_china", "global", "Leading indicator, China", "OECD composite leading indicator for China, change over 6 months",
    -1, "C", "1990-01", "OECD CLI", "1 month", note="revised: shown only")
# ---------------------------------------------------------------- priced in (high score = little risk / much good news priced)
ind("fed_priced_1y", "priced", "Fed path priced, 1 year",
    "1-year Treasury yield minus the Fed funds rate, points (below zero: cuts are priced)", -1, "A", "1954-07",
    "FRED GS1, FEDFUNDS", "none", ref=0.0, unit="pts")
ind("fed_priced_2y", "priced", "Fed path priced, 2 years", "2-year Treasury yield minus the Fed funds rate, points", -1, "A",
    "1976-06", "FRED GS2, FEDFUNDS", "none", ref=0.0, unit="pts")
ind("infl_priced", "priced", "Inflation priced in bonds",
    "10-year breakeven inflation (from 2003); before that the 10-year yield minus core inflation over the past year, "
    "marked as a stand-in and ranked only against the stand-in's own history", -1, "A", "1958-01 (stand-in) / 2003-01",
    "FRED T10YIE; GS10 and CPILFENS for the stand-in", "none (stand-in: 1 month)", window="segments", unit="pts")
ind("erp", "priced", "Extra return offered by stocks",
    "Earnings yield (12 months' earnings counted 6 months late over price) minus the real 10-year yield (10-year minus CPI inflation), points",
    -1, "A", "1953-04", "Shiller / multpl earnings, S&P 500, GS10, CPIAUCNS", "earnings 6 months, CPI 1 month", unit="pts")
ind("credit_priced", "priced", "Credit's pay per unit of market risk",
    "Baa spread over the 10-year divided by stock market swings (the 'vol' indicator / 100)", -1, "A", "1953-04",
    "FRED BAA10YM, market returns", "none")
ind("vix", "priced", "Implied stock volatility (VIX)", "Cboe VIX index, month-end", -1, "A", "1990-01",
    "Cboe VIX history (FRED VIXCLS, Yahoo before the new fetch)", "none")
ind("vix_term", "priced", "Near against 3-month implied volatility",
    "VIX divided by VIX3M (below 1: calm is priced; above 1: stress now)", -1, "A", "2006-07", "Cboe VIX3M (Yahoo before the new fetch)",
    "none", ref=1.0)
ind("skew", "priced", "Price of crash protection (SKEW)", "Cboe SKEW index, month-end", -1, "A", "1990-01",
    "Cboe SKEW history", "none")
ind("vvix", "priced", "Volatility of the VIX (VVIX)", "Cboe VVIX index, month-end", -1, "A", "2007-01",
    "Cboe VVIX history (new fetch)", "none")
ind("spx_iv_1m", "priced", "S&P 500 1-month implied volatility (LSEG)",
    "S&P 500 options, 1-month at-the-money implied volatility", -1, "L", "unknown (probe)", "LSEG (user's PC)", "none",
    note="licensed: shown only as a fifth 1-5")
ind("spx_iv_slope", "priced", "S&P 500 implied volatility, 1 month minus 12 months (LSEG)",
    "1-month minus 12-month at-the-money implied volatility (above zero: stress now)", -1, "L", "unknown (probe)",
    "LSEG (user's PC)", "none", note="licensed: shown only as a fifth 1-5")
ind("spx_skew_25d", "priced", "S&P 500 put skew (LSEG)",
    "1-month 25-delta put minus 25-delta call implied volatility", -1, "L", "unknown (probe)", "LSEG (user's PC)", "none",
    note="licensed: shown only as a fifth 1-5")
ind("fwd_erp", "priced", "Forward earnings yield against the real yield (LSEG)",
    "S&P 500 12-month forward earnings (I/B/E/S) over price, minus the real 10-year yield (10-year minus CPI inflation)", -1,
    "L", "1985 (expected)", "LSEG Datastream I/B/E/S (user's PC), GS10, CPIAUCNS", "none", note="licensed: shown only as a fifth 1-5")
ind("rate_path_fut", "priced", "Rate path priced in futures (LSEG)",
    "3-month rate implied by the futures contract about a year out minus the nearest one, points (Eurodollar to 2018, SOFR from 2019)",
    -1, "L", "1981-12 (expected)", "LSEG Datastream Eurodollar and SOFR futures (user's PC)", "none",
    note="licensed: shown only as a fifth 1-5")
# ---------------------------------------------------------------- positioning and flows (high score = crowded / leveraged toward risk)
ind("spx_spec", "flows", "Speculators' net position in S&P 500 futures",
    "Large non-commercial traders' net long position in all S&P 500 futures contracts, % of open interest (CFTC)", +1, "A",
    "1995-01 (1986 after the new fetch)", "CFTC legacy futures-only reports", "3 days after the Tuesday report date", unit="%")
ind("margin", "flows", "Margin debt vs a year ago", "Margin debt (FINRA customer debit balances) against 12 months earlier, %",
    +1, "A", "1997-01", "FINRA margin statistics (new fetch)", "1 month", unit="%")
ind("hh_equity", "flows", "Households' share in stocks",
    "Share of household financial assets held in corporate equities (Fed financial accounts), as first published, % "
    "(units: 1.3 item 4b)", +1, "B",
    "2013-04", "ALFRED first release of HNOCEAQ027S, TFAABSHNO", "3 months after the quarter", window="two", unit="%")
ind("ipo", "flows", "New stock issues",
    "Number of US IPOs over the last 12 months against the monthly average of the previous 5 years, ratio", +1, "A",
    "1960-01 (expected)", "J. Ritter IPO statistics (new fetch)", "1 month")
ind("bill_share", "flows", "Treasury bills' share of debt, 12-month change",
    "Bills as a share of marketable Treasury debt, change over 12 months, points (falling: more long-dated supply)", -1,
    "A", "2001-01", "US Treasury monthly statement of the public debt (fiscaldata, new fetch)", "1 month", unit="pts")
ind("netliq", "flows", "Fed liquidity, 3-month change",
    "Fed balance sheet minus the Treasury's cash account minus reverse repos, change over 3 months, $bn", -1, "A", "2002-12",
    "FRED WALCL, WTREGEN, RRPONTSYD", "none", unit="$bn")
ind("putcall", "flows", "Equity put/call ratio",
    "Cboe equity put/call volume ratio, average of the last 21 trading days", -1, "A", "2006-11 (expected)",
    "Cboe put/call ratio files (new fetch)", "none")
ind("aaii", "flows", "Individual investors' mood",
    "AAII survey: bulls minus bears, average of the last 8 weeks, points", +1, "A", "1987-07", "AAII sentiment file",
    "none", unit="pts")
ind("gex", "flows", "Dealer gamma estimate (SqueezeMetrics)",
    "Estimated dealer gamma exposure in S&P 500 options, 21-day average (low or negative: dealers add to moves)", -1, "C",
    "2011-05 (expected)", "SqueezeMetrics public DIX/GEX file (new fetch)", "none", note="vendor model: shown only")
ind("calendar", "flows", "Calendar pressure",
    "Trading days to the next monthly option expiry (third Friday); quarter-end and year-end windows (last 5 trading days "
    "of March, June, September, December)", 0, "A", "any date", "calendar", "none", window="none",
    note="not ranked: shown as days and on/off windows")

IND = {i["id"]: i for i in I}
INDICATORS = I
GROUP_IDS = [g[0] for g in GROUPS]
# high score means: (all other groups: more pressure)
MEANING = {"priced": "the market prices little risk or much good news",
           "flows": "positioning is crowded, leveraged or one-sided toward risk"}
# months a monthly reading may be carried when the next one is late (quarterly sources: 3)
CARRY = 2
CARRY_Q = 3
