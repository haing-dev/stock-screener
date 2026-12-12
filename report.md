# Congress trades: committee-relevant trading

_Trade data: Bargo Congress Trades API (https://www.bargo.ai/free-apis/congress), from House and Senate STOCK Act filings._

Built 2026-12-12T06:44Z (congress-1.0.1, jurisdiction-1.0.0). 240 disclosed trades, transaction dates 2026-10-20 to 2026-12-09. Free tier = last ~3 months; the store grows with every run.

**Committee-relevant** = the company's SEC industry code falls inside what one of the member's current committees or Appropriations subcommittees oversees (congress/jurisdiction.py, a judgement map). Amounts are the disclosed ranges; net position = purchases minus sales at range midpoints over the stored trades, an estimate, not holdings. Committee seats are CURRENT (not as of the trade date).

## Members (most committee-relevant trades first)

| Member | Chamber | Party | Trades | Buys | Sells | Committee-relevant | Leadership seats | Oversight seats |
|---|---|---|---|---|---|---|---|---|
| Rohit Khanna | house | Democrat | 64 | 37 | 27 | 16 | House Select Committee on the Strategic Competition Between the United States and the Chinese Communist Party (Ranking Member); House Committee on Armed Services: Cyber, Information Technologies, and Innovation (Ranking Member) | House Armed Services; House Select Committee on the CCP |
| Michael Rulli | house | Republican | 6 | 1 | 5 | 4 | - | House Energy and Commerce |
| Shelley M Capito | senate | Republican | 4 | 0 | 4 | 4 | Senate Committee on Appropriations: Departments of Labor, Health and Human Services, and Education, and Related Agencies (Chairman); Senate Committee on Environment and Public Works (Chairman) | Senate Appropriations: Defense; Senate Appropriations: Homeland Security; Senate Appropriations: Labor, Health and Human Services; Senate Appropriations: Transportation and Housing; Senate Commerce, Science, and Transportation; Senate Environment and Public Works |
| Thomas H. Kean Jr | house | Republican | 3 | 0 | 3 | 3 | - | House Energy and Commerce |
| William R. Keating | house | Democrat | 35 | 0 | 35 | 2 | House Committee on Foreign Affairs: Europe (Ranking Member) | House Armed Services |
| Tony Wied | house | Republican | 5 | 2 | 3 | 2 | House Committee on Small Business: Contracting and Infrastructure (Chairman) | House Agriculture; House Transportation and Infrastructure |
| Jennifer McClellan | house | Democrat | 1 | 0 | 1 | 1 | - | House Energy and Commerce |
| Ed Case | house | Democrat | 1 | 1 | 0 | 1 | - | House Appropriations: Defense; House Appropriations: Homeland Security |
| James French Hill | house | Republican | 1 | 0 | 1 | 1 | House Committee on Financial Services (Chair) | House Financial Services; House Intelligence |
| Josh Gottheimer | house | Democrat | 1 | 1 | 0 | 1 | House Permanent Select Committee on Intelligence: National Security Agency and Cyber (Ranking Member) | House Financial Services; House Intelligence |
| Daniel Goldman | house | Democrat | 1 | 0 | 1 | 1 | - | House Homeland Security |
| David J. Taylor | house | Republican | 24 | 10 | 14 | 0 | - | House Agriculture; House Transportation and Infrastructure |
| Maria Elvira Salazar | house | Republican | 21 | 19 | 2 | 0 | House Committee on Foreign Affairs: Western Hemisphere (Chair) | House Financial Services |
| Gilbert Cisneros | house | Democrat | 20 | 10 | 10 | 0 | House Committee on Small Business: Contracting and Infrastructure (Ranking Member) | House Armed Services |
| Robert For Onder | house | Republican | 11 | 0 | 11 | 0 | - | House Transportation and Infrastructure |
| Harriet Hageman | house | Republican | 11 | 4 | 7 | 0 | House Committee on Natural Resources: Water, Wildlife and Fisheries (Chair) | House Natural Resources |
| Kevin Hern | house |  | 9 | 0 | 9 | 0 | - | - |
| Pete Sessions | house | Republican | 7 | 0 | 7 | 0 | House Committee on Oversight and Government Reform: Government Operations (Chairman) | House Financial Services |
| John J Mr McGuire III | house | Republican | 5 | 4 | 1 | 0 | - | House Armed Services |
| Carol Devine Miller | house | Republican | 3 | 1 | 2 | 0 | - | House Ways and Means (health and trade parts) |
| Daniel Meuser | house | Republican | 1 | 0 | 1 | 0 | House Committee on Financial Services: Oversight and Investigations (Chairman) | House Financial Services |
| Jonathan Jackson | house | Democrat | 1 | 1 | 0 | 0 | House Committee on Foreign Affairs: Oversight and Intelligence (Ranking Member) | House Agriculture |
| Debbie Dingell | house | Democrat | 1 | 0 | 1 | 0 | - | House Energy and Commerce; House Natural Resources |
| Lloyd Doggett | house | Democrat | 1 | 1 | 0 | 0 | House Committee on Ways and Means: Health (Ranking Member) | House Ways and Means (health and trade parts) |
| Mike Kelly | house | Republican | 1 | 0 | 1 | 0 | House Committee on Ways and Means: Tax (Chair) | House Ways and Means (health and trade parts) |
| Greg Steube | house | Republican | 1 | 0 | 1 | 0 | - | House Intelligence; House Ways and Means (health and trade parts) |
| Jake Auchincloss | house | Democrat | 1 | 0 | 1 | 0 | - | House Energy and Commerce |

## Stocks bought by 2+ committee-relevant members (last 30 days)

- none

## Committee-relevant trades (newest first)

| Traded | Disclosed (lag d) | Member | Ticker | Industry | Type | Amount | Since trade | Committee (title) |
|---|---|---|---|---|---|---|---|---|
| 2026-11-20 | 2026-12-10 (20) | Rohit Khanna | MU | Semiconductors & Related Devices | sale | $1,001 - $15,000 | +27.3% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-19 | 2026-11-20 (1) | Jennifer McClellan | VZ | Telephone Communications (No Radioteleph | sale | $50,001 - $100,000 | +3.9% | House Energy and Commerce |
| 2026-11-16 | 2026-11-21 (5) | Ed Case | AAPL | Electronic Computers | purchase | $1,001 - $15,000 | +1.6% | House Appropriations: Homeland Security |
| 2026-11-16 | 2026-12-07 (21) | Daniel Goldman | TBLA | Services-Computer Programming, Data Proc | sale | $1,001 - $15,000 | - | House Homeland Security |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | MRVL | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -3.6% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | AMAT | Semiconductors & Related Devices | sale | $1,001 - $15,000 | -16.8% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-11-13 (4) | James French Hill | JBGS | Real Estate Investment Trusts | sale | $1,001 - $15,000 | +1.4% | House Financial Services (Chair) |
| 2026-11-09 | 2026-12-04 (25) | Tony Wied | PEP | Beverages | purchase | $50,001 - $100,000 | -5.4% | House Agriculture |
| 2026-11-09 | 2026-12-04 (25) | Tony Wied | DY | Water, Sewer, Pipeline, Comm & Power Lin | purchase | $50,001 - $100,000 | -22.8% | House Transportation and Infrastructure |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | TXN | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -6.7% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | ON | Semiconductors & Related Devices | sale | $1,001 - $15,000 | -7.7% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | MRVL | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -3.7% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | MPWR | Semiconductors & Related Devices | sale | $1,001 - $15,000 | -1.9% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | MCHP | Semiconductors & Related Devices | sale | $1,000,001 - $5,000,000 | -3.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | IDXX | In Vitro & In Vivo Diagnostic Substances | purchase | $1,001 - $15,000 | +0.6% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | CDNS | Services-Prepackaged Software | sale | $1,001 - $15,000 | -10.8% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | AMD | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -17.4% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-09 | 2026-12-10 (31) | Rohit Khanna | AMAT | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -16.4% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-06 | 2026-12-01 (25) | William R. Keating | TDG | Aircraft Parts & Auxiliary Equipment, NE | sale | $1,001 - $15,000 | +0.5% | House Armed Services |
| 2026-11-06 | 2026-12-01 (25) | William R. Keating | NOC | Search, Detection, Navigation, Guidance, | sale | $1,001 - $15,000 | +7.7% | House Armed Services |
| 2026-11-04 | 2026-11-18 (14) | Michael Rulli | GOOG | Services-Computer Programming, Data Proc | sale | $1,001 - $15,000 | -5.2% | House Energy and Commerce |
| 2026-11-04 | 2026-11-18 (14) | Michael Rulli | MSFT | Services-Prepackaged Software | purchase | $1,001 - $15,000 | -11.3% | House Energy and Commerce |
| 2026-11-04 | 2026-11-18 (14) | Michael Rulli | LLY | Pharmaceutical Preparations | sale | $1,001 - $15,000 | -1.8% | House Energy and Commerce |
| 2026-10-28 | 2026-11-18 (21) | Michael Rulli | NVDA | Semiconductors & Related Devices | sale | $1,001 - $15,000 | -30.1% | House Energy and Commerce |
| 2026-10-27 | 2026-11-19 (23) | Thomas H. Kean Jr | SYK | Surgical & Medical Instruments & Apparat | sale | $1,001 - $15,000 | +10.9% | House Energy and Commerce |
| 2026-10-27 | 2026-11-19 (23) | Thomas H. Kean Jr | MSFT | Services-Prepackaged Software | sale | $15,001 - $50,000 | -7.2% | House Energy and Commerce |
| 2026-10-27 | 2026-11-19 (23) | Thomas H. Kean Jr | JNJ | Pharmaceutical Preparations | sale | $1,001 - $15,000 | +2.5% | House Energy and Commerce |
| 2026-10-26 | 2026-11-05 (10) | Josh Gottheimer | AMAT | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -16.9% | House Intelligence |
| 2026-10-21 | 2026-11-05 (15) | Rohit Khanna | MU | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -29.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-10-21 | 2026-11-05 (15) | Rohit Khanna | MU | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -29.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-10-21 | 2026-11-05 (15) | Rohit Khanna | MRVL | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -42.6% | House Select Committee on the CCP (Ranking Member) |
| 2026-10-21 | 2026-11-05 (15) | Rohit Khanna | MRVL | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -42.6% | House Select Committee on the CCP (Ranking Member) |
| 2026-10-21 | 2026-11-04 (14) | Shelley M Capito | ZTS | Pharmaceutical Preparations | sale | $1,001 - $15,000 | +3.5% | Senate Appropriations: Labor, Health and Human Services (Chairman) |
| 2026-10-21 | 2026-11-04 (14) | Shelley M Capito | MSFT | Services-Prepackaged Software | sale | $1,001 - $15,000 | -7.5% | Senate Appropriations: Homeland Security; Senate Commerce, Science, and Transportation |
| 2026-10-21 | 2026-11-04 (14) | Shelley M Capito | META | Services-Computer Programming, Data Proc | sale | $1,001 - $15,000 | -9.8% | Senate Appropriations: Homeland Security; Senate Commerce, Science, and Transportation |
| 2026-10-21 | 2026-11-04 (14) | Shelley M Capito | AAPL | Electronic Computers | sale | $1,001 - $15,000 | +4.2% | Senate Appropriations: Homeland Security; Senate Commerce, Science, and Transportation |

## Largest estimated net positions (stored trades)

| Member | Ticker | Est. net | Trades | Last trade |
|---|---|---|---|---|
| Rohit Khanna | TER | $-3,000,000 | 1 | 2026-11-09 |
| Rohit Khanna | MCHP | $-3,000,000 | 1 | 2026-11-09 |
| Kevin Hern | ROK | $-325,002 | 3 | 2026-11-17 |
| Jennifer McClellan | VZ | $-75,000 | 1 | 2026-11-19 |
| Tony Wied | PEP | $75,000 | 1 | 2026-11-09 |
| Tony Wied | HIMS | $-75,000 | 1 | 2026-11-09 |
| Tony Wied | DY | $75,000 | 1 | 2026-11-09 |
| Tony Wied | AMZN | $-75,000 | 1 | 2026-11-09 |
| Jake Auchincloss | STT | $-75,000 | 1 | 2026-11-17 |
| Kevin Hern | STX | $-65,001 | 2 | 2026-11-10 |
| Harriet Hageman | PEP | $40,501 | 2 | 2026-11-09 |
| Harriet Hageman | CVS | $-40,501 | 2 | 2026-11-09 |
| Maria Elvira Salazar | NVDA | $40,002 | 5 | 2026-11-30 |
| Kevin Hern | CMI | $-32,500 | 1 | 2026-11-16 |
| Kevin Hern | PSX | $-32,500 | 1 | 2026-11-10 |
| Kevin Hern | ETN | $-32,500 | 1 | 2026-11-10 |
| Kevin Hern | INTC | $-32,500 | 1 | 2026-11-09 |
| Robert For Onder | PG | $-32,500 | 1 | 2026-10-29 |
| Robert For Onder | PEP | $-32,500 | 1 | 2026-10-29 |
| Robert For Onder | MDLZ | $-32,500 | 1 | 2026-10-29 |
| Robert For Onder | DUK | $-32,500 | 1 | 2026-10-29 |
| Thomas H. Kean Jr | MSFT | $-32,500 | 1 | 2026-10-27 |
| Pete Sessions | AMZN | $-32,500 | 1 | 2026-10-27 |
| Pete Sessions | LOW | $-32,500 | 1 | 2026-10-22 |
| William R. Keating | MSFT | $-32,500 | 1 | 2026-11-06 |
| William R. Keating | KLAC | $-32,500 | 1 | 2026-11-06 |
| William R. Keating | AMZN | $-32,500 | 1 | 2026-11-06 |
| Debbie Dingell | KO | $-32,500 | 1 | 2026-11-23 |
| Carol Devine Miller | SPGI | $32,500 | 1 | 2026-11-02 |
| Carol Devine Miller | CVX | $-32,500 | 1 | 2026-11-02 |
| Greg Steube | PNFP | $-32,500 | 1 | 2026-10-29 |
| William R. Keating | GOOG | $-32,500 | 1 | 2026-11-06 |
| Tony Wied | UPST | $-32,500 | 1 | 2026-11-09 |
| Rohit Khanna | NFLX | $32,002 | 6 | 2026-11-23 |
| Rohit Khanna | MRVL | $32,002 | 4 | 2026-11-10 |
| Rohit Khanna | UNH | $-24,002 | 3 | 2026-11-23 |
| Rohit Khanna | BKNG | $-24,002 | 3 | 2026-11-23 |
| David J. Taylor | PG | $-16,001 | 2 | 2026-11-24 |
| David J. Taylor | LRCX | $16,001 | 2 | 2026-11-24 |
| David J. Taylor | HD | $-16,001 | 2 | 2026-11-24 |
| David J. Taylor | GOOG | $16,001 | 2 | 2026-11-03 |
| David J. Taylor | V | $-16,001 | 2 | 2026-11-03 |
| David J. Taylor | LLY | $-16,001 | 2 | 2026-11-03 |
| David J. Taylor | KR | $-16,001 | 2 | 2026-11-03 |
| David J. Taylor | ETN | $16,001 | 2 | 2026-11-03 |
| David J. Taylor | AMGN | $-16,001 | 2 | 2026-11-03 |
| Gilbert Cisneros | BBIO | $16,001 | 2 | 2026-11-02 |
| Gilbert Cisneros | TOELF | $-16,001 | 2 | 2026-10-30 |
| Maria Elvira Salazar | PG | $16,001 | 2 | 2026-10-23 |
| Rohit Khanna | NNN | $16,001 | 2 | 2026-10-21 |
| Maria Elvira Salazar | PFE | $16,001 | 2 | 2026-11-05 |
| Maria Elvira Salazar | MMM | $16,001 | 2 | 2026-11-05 |
| Maria Elvira Salazar | GEHC | $16,001 | 2 | 2026-11-05 |
| Maria Elvira Salazar | AMZN | $16,001 | 2 | 2026-11-05 |
| Maria Elvira Salazar | AAPL | $16,001 | 2 | 2026-11-05 |
| Rohit Khanna | KMB | $-16,001 | 2 | 2026-11-23 |
| Rohit Khanna | ODFL | $-16,001 | 2 | 2026-11-10 |
| Rohit Khanna | IBKR | $16,001 | 2 | 2026-11-10 |
| Rohit Khanna | FIX | $16,001 | 2 | 2026-11-10 |
| Rohit Khanna | COIN | $-16,001 | 2 | 2026-11-10 |

Not matched to a current member (former members or name differences): Kevin Hern
