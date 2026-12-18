# Congress trades: committee-relevant trading

_Trade data: Bargo Congress Trades API (https://www.bargo.ai/free-apis/congress), from House and Senate STOCK Act filings._

Built 2026-12-18T18:20Z (congress-1.0.1, jurisdiction-1.0.0). 349 disclosed trades, transaction dates 2026-10-20 to 2026-12-09. Free tier = last ~3 months; the store grows with every run.

**Committee-relevant** = the company's SEC industry code falls inside what one of the member's current committees or Appropriations subcommittees oversees (congress/jurisdiction.py, a judgement map). Amounts are the disclosed ranges; net position = purchases minus sales at range midpoints over the stored trades, an estimate, not holdings. Committee seats are CURRENT (not as of the trade date).

## Members (most committee-relevant trades first)

| Member | Chamber | Party | Trades | Buys | Sells | Committee-relevant | Leadership seats | Oversight seats |
|---|---|---|---|---|---|---|---|---|
| Rohit Khanna | house | Democrat | 107 | 55 | 52 | 30 | House Select Committee on the Strategic Competition Between the United States and the Chinese Communist Party (Ranking Member); House Committee on Armed Services: Cyber, Information Technologies, and Innovation (Ranking Member) | House Armed Services; House Select Committee on the CCP |
| Michael Rulli | house | Republican | 6 | 1 | 5 | 4 | - | House Energy and Commerce |
| Shelley M Capito | senate | Republican | 4 | 0 | 4 | 4 | Senate Committee on Appropriations: Departments of Labor, Health and Human Services, and Education, and Related Agencies (Chairman); Senate Committee on Environment and Public Works (Chairman) | Senate Appropriations: Defense; Senate Appropriations: Homeland Security; Senate Appropriations: Labor, Health and Human Services; Senate Appropriations: Transportation and Housing; Senate Commerce, Science, and Transportation; Senate Environment and Public Works |
| Thomas H. Kean Jr | house | Republican | 3 | 0 | 3 | 3 | - | House Energy and Commerce |
| William R. Keating | house | Democrat | 35 | 0 | 35 | 2 | House Committee on Foreign Affairs: Europe (Ranking Member) | House Armed Services |
| Tony Wied | house | Republican | 5 | 2 | 3 | 2 | House Committee on Small Business: Contracting and Infrastructure (Chairman) | House Agriculture; House Transportation and Infrastructure |
| Gilbert Cisneros | house | Democrat | 69 | 37 | 32 | 1 | House Committee on Small Business: Contracting and Infrastructure (Ranking Member) | House Armed Services |
| Josh Gottheimer | house | Democrat | 2 | 1 | 1 | 1 | House Permanent Select Committee on Intelligence: National Security Agency and Cyber (Ranking Member) | House Financial Services; House Intelligence |
| Jennifer McClellan | house | Democrat | 1 | 0 | 1 | 1 | - | House Energy and Commerce |
| Ed Case | house | Democrat | 1 | 1 | 0 | 1 | - | House Appropriations: Defense; House Appropriations: Homeland Security |
| James French Hill | house | Republican | 1 | 0 | 1 | 1 | House Committee on Financial Services (Chair) | House Financial Services; House Intelligence |
| Daniel Goldman | house | Democrat | 1 | 0 | 1 | 1 | - | House Homeland Security |
| David J. Taylor | house | Republican | 26 | 12 | 14 | 0 | - | House Agriculture; House Transportation and Infrastructure |
| Maria Elvira Salazar | house | Republican | 23 | 21 | 2 | 0 | House Committee on Foreign Affairs: Western Hemisphere (Chair) | House Financial Services |
| Robert For Onder | house | Republican | 11 | 0 | 11 | 0 | - | House Transportation and Infrastructure |
| Harriet Hageman | house | Republican | 11 | 4 | 7 | 0 | House Committee on Natural Resources: Water, Wildlife and Fisheries (Chair) | House Natural Resources |
| Kevin Hern | house |  | 9 | 0 | 9 | 0 | - | - |
| Pete Sessions | house | Republican | 7 | 0 | 7 | 0 | House Committee on Oversight and Government Reform: Government Operations (Chairman) | House Financial Services |
| Jonathan Jackson | house | Democrat | 7 | 4 | 3 | 0 | House Committee on Foreign Affairs: Oversight and Intelligence (Ranking Member) | House Agriculture |
| John J Mr McGuire III | house | Republican | 5 | 4 | 1 | 0 | - | House Armed Services |
| Carol Devine Miller | house | Republican | 3 | 1 | 2 | 0 | - | House Ways and Means (health and trade parts) |
| Thomas H Tuberville | senate | Republican | 3 | 0 | 3 | 0 | Senate Committee on Armed Services: Personnel (Chairman); Senate Committee on Health, Education, Labor, and Pensions: Education and the American Family (Chairman) | Senate Agriculture; Senate Armed Services; Senate HELP |
| Daniel Meuser | house | Republican | 1 | 0 | 1 | 0 | House Committee on Financial Services: Oversight and Investigations (Chairman) | House Financial Services |
| Debbie Dingell | house | Democrat | 1 | 0 | 1 | 0 | - | House Energy and Commerce; House Natural Resources |
| Lloyd Doggett | house | Democrat | 1 | 1 | 0 | 0 | House Committee on Ways and Means: Health (Ranking Member) | House Ways and Means (health and trade parts) |
| Mike Kelly | house | Republican | 1 | 0 | 1 | 0 | House Committee on Ways and Means: Tax (Chair) | House Ways and Means (health and trade parts) |
| Greg Steube | house | Republican | 1 | 0 | 1 | 0 | - | House Intelligence; House Ways and Means (health and trade parts) |
| Jake Auchincloss | house | Democrat | 1 | 0 | 1 | 0 | - | House Energy and Commerce |
| Rafael E Cruz | senate | Republican | 1 | 0 | 1 | 0 | Senate Committee on Commerce, Science, and Transportation (Chairman); Senate Committee on Foreign Relations: Africa and Global Health Policy (Chairman); Senate Committee on the Judiciary: Federal Courts, Oversight, Agency Action, and Federal Rights (Chairman) | Senate Commerce, Science, and Transportation |
| A. Mitchell McConnell, Jr. | senate | Republican | 1 | 1 | 0 | 0 | Senate Committee on Agriculture, Nutrition, and Forestry: Food and Nutrition, Specialty Crops, Organics, and Research (Chairman); Senate Committee on Appropriations: Department of Defense (Chairman); Senate Committee on Rules and Administration (Chairman); Joint Committee on Printing (Chairman); Joint Committee of Congress on the Library (Vice Chairman) | Senate Agriculture; Senate Appropriations: Agriculture; Senate Appropriations: Defense; Senate Appropriations: Energy and Water |
| William R. Timmons IV | house | Republican | 1 | 0 | 1 | 0 | House Committee on Oversight and Government Reform: Military and Foreign Affairs (Chairman) | House Financial Services |

## Stocks bought by 2+ committee-relevant members (last 30 days)

- none

## Committee-relevant trades (newest first)

| Traded | Disclosed (lag d) | Member | Ticker | Industry | Type | Amount | Since trade | Committee (title) |
|---|---|---|---|---|---|---|---|---|
| 2026-11-23 | 2026-12-10 (17) | Rohit Khanna | IBM | Computer & office Equipment | sale | $1,001 - $15,000 | +16.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-23 | 2026-12-10 (17) | Rohit Khanna | IBM | Computer & office Equipment | sale | $1,001 - $15,000 | +16.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-23 | 2026-12-10 (17) | Rohit Khanna | INTC | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -13.1% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-23 | 2026-12-10 (17) | Rohit Khanna | INTC | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -13.1% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-23 | 2026-12-15 (22) | Gilbert Cisneros | TDY | Search, Detection, Navigation, Guidance, | sale | $15,001 - $50,000 | - | House Armed Services |
| 2026-11-20 | 2026-12-10 (20) | Rohit Khanna | MU | Semiconductors & Related Devices | sale | $1,001 - $15,000 | +27.3% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-20 | 2026-12-10 (20) | Rohit Khanna | MSFT | Services-Prepackaged Software | sale | $1,001 - $15,000 | -11.6% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-19 | 2026-11-20 (1) | Jennifer McClellan | VZ | Telephone Communications (No Radioteleph | sale | $50,001 - $100,000 | +3.9% | House Energy and Commerce |
| 2026-11-16 | 2026-11-21 (5) | Ed Case | AAPL | Electronic Computers | purchase | $1,001 - $15,000 | +1.6% | House Appropriations: Homeland Security |
| 2026-11-16 | 2026-12-07 (21) | Daniel Goldman | TBLA | Services-Computer Programming, Data Proc | sale | $1,001 - $15,000 | - | House Homeland Security |
| 2026-11-13 | 2026-12-10 (27) | Rohit Khanna | TAK | Pharmaceutical Preparations | sale | $1,001 - $15,000 | +4.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | MRVL | Semiconductors & Related Devices | purchase | $1,001 - $15,000 | -3.6% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | AMAT | Semiconductors & Related Devices | sale | $1,001 - $15,000 | -16.8% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | SNPS | Services-Prepackaged Software | sale | $1,001 - $15,000 | -1.4% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | VRT | Electronic Components, NEC | sale | $1,001 - $15,000 | -12.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | CSCO | Computer Communications Equipment | sale | $1,001 - $15,000 | +21.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | ORCL | Services-Prepackaged Software | sale | $1,001 - $15,000 | -16.4% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | INTC | Semiconductors & Related Devices | sale | $1,001 - $15,000 | -10.8% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | FFIV | Computer Communications Equipment | sale | $1,001 - $15,000 | +24.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | HUBB | Electronic Components & Accessories | sale | $1,001 - $15,000 | -3.2% | House Select Committee on the CCP (Ranking Member) |
| 2026-11-10 | 2026-12-10 (30) | Rohit Khanna | SNDK | Computer Storage Devices | purchase | $1,001 - $15,000 | -19.8% | House Select Committee on the CCP (Ranking Member) |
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
| Rafael E Cruz | GS | $-375,000 | 1 | 2026-11-11 |
| Kevin Hern | ROK | $-325,002 | 3 | 2026-11-17 |
| Jonathan Jackson | PANW | $107,501 | 2 | 2026-11-19 |
| Jennifer McClellan | VZ | $-75,000 | 1 | 2026-11-19 |
| Tony Wied | PEP | $75,000 | 1 | 2026-11-09 |
| Tony Wied | HIMS | $-75,000 | 1 | 2026-11-09 |
| Tony Wied | DY | $75,000 | 1 | 2026-11-09 |
| Tony Wied | AMZN | $-75,000 | 1 | 2026-11-09 |
| Jake Auchincloss | STT | $-75,000 | 1 | 2026-11-17 |
| Thomas H Tuberville | AAPL | $-75,000 | 1 | 2026-11-30 |
| William R. Timmons IV | SPCX | $-75,000 | 1 | 2026-11-17 |
| Rohit Khanna | NFLX | $72,004 | 11 | 2026-11-23 |
| Kevin Hern | STX | $-65,001 | 2 | 2026-11-10 |
| Gilbert Cisneros | NVDA | $-48,502 | 3 | 2026-11-20 |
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
| Thomas H Tuberville | GOOGL | $-32,500 | 1 | 2026-11-30 |
| A. Mitchell McConnell, Jr. | WFC | $32,500 | 1 | 2026-12-01 |
| Gilbert Cisneros | UTZ | $-32,500 | 1 | 2026-11-23 |
| Gilbert Cisneros | TDY | $-32,500 | 1 | 2026-11-23 |
| Gilbert Cisneros | VLTO | $-32,500 | 1 | 2026-11-17 |
| Gilbert Cisneros | COO | $32,500 | 1 | 2026-11-17 |
| Jonathan Jackson | GH | $-32,500 | 1 | 2026-11-17 |
| Rohit Khanna | MRVL | $32,002 | 4 | 2026-11-10 |
| Jonathan Jackson | DDOG | $-24,500 | 2 | 2026-11-17 |
| Rohit Khanna | UNH | $-24,002 | 3 | 2026-11-23 |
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

Not matched to a current member (former members or name differences): Kevin Hern
