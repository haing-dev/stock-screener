# Congress trades: committee-relevant trading

_Trade data: Bargo Congress Trades API (https://www.bargo.ai/free-apis/congress), from House and Senate STOCK Act filings._

Built 2026-12-04T21:36Z (congress-1.0.1, jurisdiction-1.0.0). 140 disclosed trades, transaction dates 2026-10-20 to 2026-11-24. Free tier = last ~3 months; the store grows with every run.

**Committee-relevant** = the company's SEC industry code falls inside what one of the member's current committees or Appropriations subcommittees oversees (congress/jurisdiction.py, a judgement map). Amounts are the disclosed ranges; net position = purchases minus sales at range midpoints over the stored trades, an estimate, not holdings. Committee seats are CURRENT (not as of the trade date).

## Members (most committee-relevant trades first)

| Member | Chamber | Party | Trades | Buys | Sells | Committee-relevant | Leadership seats | Oversight seats |
|---|---|---|---|---|---|---|---|---|
| Rohit Khanna | house | Democrat | 10 | 9 | 1 | 4 | House Select Committee on the Strategic Competition Between the United States and the Chinese Communist Party (Ranking Member); House Committee on Armed Services: Cyber, Information Technologies, and Innovation (Ranking Member) | House Armed Services; House Select Committee on the CCP |
| Michael Rulli | house | Republican | 6 | 1 | 5 | 4 | - | House Energy and Commerce |
| Shelley M Capito | senate | Republican | 4 | 0 | 4 | 4 | Senate Committee on Appropriations: Departments of Labor, Health and Human Services, and Education, and Related Agencies (Chairman); Senate Committee on Environment and Public Works (Chairman) | Senate Appropriations: Defense; Senate Appropriations: Homeland Security; Senate Appropriations: Labor, Health and Human Services; Senate Appropriations: Transportation and Housing; Senate Commerce, Science, and Transportation; Senate Environment and Public Works |
| Thomas H. Kean Jr | house | Republican | 3 | 0 | 3 | 3 | - | House Energy and Commerce |
| William R. Keating | house | Democrat | 34 | 0 | 34 | 2 | House Committee on Foreign Affairs: Europe (Ranking Member) | House Armed Services |
| Jennifer McClellan | house | Democrat | 1 | 0 | 1 | 1 | - | House Energy and Commerce |
| Ed Case | house | Democrat | 1 | 1 | 0 | 1 | - | House Appropriations: Defense; House Appropriations: Homeland Security |
| James French Hill | house | Republican | 1 | 0 | 1 | 1 | House Committee on Financial Services (Chair) | House Financial Services; House Intelligence |
| Josh Gottheimer | house | Democrat | 1 | 1 | 0 | 1 | House Permanent Select Committee on Intelligence: National Security Agency and Cyber (Ranking Member) | House Financial Services; House Intelligence |
| David J. Taylor | house | Republican | 22 | 10 | 12 | 0 | - | House Agriculture; House Transportation and Infrastructure |
| Gilbert Cisneros | house | Democrat | 20 | 10 | 10 | 0 | House Committee on Small Business: Contracting and Infrastructure (Ranking Member) | House Armed Services |
| Robert For Onder | house | Republican | 11 | 0 | 11 | 0 | - | House Transportation and Infrastructure |
| Kevin Hern | house |  | 9 | 0 | 9 | 0 | - | - |
| Pete Sessions | house | Republican | 7 | 0 | 7 | 0 | House Committee on Oversight and Government Reform: Government Operations (Chairman) | House Financial Services |
| Maria Elvira Salazar | house | Republican | 5 | 4 | 1 | 0 | House Committee on Foreign Affairs: Western Hemisphere (Chair) | House Financial Services |
| Harriet Hageman | house | Republican | 2 | 1 | 1 | 0 | House Committee on Natural Resources: Water, Wildlife and Fisheries (Chair) | House Natural Resources |
| Daniel Meuser | house | Republican | 1 | 0 | 1 | 0 | House Committee on Financial Services: Oversight and Investigations (Chairman) | House Financial Services |
| Jonathan Jackson | house | Democrat | 1 | 1 | 0 | 0 | House Committee on Foreign Affairs: Oversight and Intelligence (Ranking Member) | House Agriculture |
| Debbie Dingell | house | Democrat | 1 | 0 | 1 | 0 | - | House Energy and Commerce; House Natural Resources |

## Stocks bought by 2+ committee-relevant members (last 30 days)

- none

## Committee-relevant trades (newest first)

| Traded | Disclosed (lag d) | Member | Ticker | Industry | Type | Amount | Since trade | Committee (title) |
|---|---|---|---|---|---|---|---|---|
| 2026-11-19 | 2026-11-20 (1) | Jennifer McClellan | VZ | Telephone Communications (No Radioteleph | sale | $50,001 - $100,000 | +3.9% | House Energy and Commerce |
| 2026-11-16 | 2026-11-21 (5) | Ed Case | AAPL | Electronic Computers | purchase | $1,001 - $15,000 | +1.6% | House Appropriations: Homeland Security |
| 2026-11-09 | 2026-11-13 (4) | James French Hill | JBGS | Real Estate Investment Trusts | sale | $1,001 - $15,000 | +1.4% | House Financial Services (Chair) |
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
| Kevin Hern | ROK | $-325,002 | 3 | 2026-11-17 |
| Jennifer McClellan | VZ | $-75,000 | 1 | 2026-11-19 |
| Kevin Hern | STX | $-65,001 | 2 | 2026-11-10 |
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
| David J. Taylor | PG | $-16,001 | 2 | 2026-11-24 |
| David J. Taylor | LRCX | $16,001 | 2 | 2026-11-24 |
| David J. Taylor | HD | $-16,001 | 2 | 2026-11-24 |
| David J. Taylor | GOOG | $16,001 | 2 | 2026-11-03 |
| David J. Taylor | V | $-16,001 | 2 | 2026-11-03 |
| David J. Taylor | T | $16,001 | 2 | 2026-11-03 |
| David J. Taylor | LLY | $-16,001 | 2 | 2026-11-03 |
| David J. Taylor | KR | $-16,001 | 2 | 2026-11-03 |
| David J. Taylor | ETN | $16,001 | 2 | 2026-11-03 |
| David J. Taylor | AMGN | $-16,001 | 2 | 2026-11-03 |
| Gilbert Cisneros | BBIO | $16,001 | 2 | 2026-11-02 |
| Gilbert Cisneros | TOELF | $-16,001 | 2 | 2026-10-30 |
| Maria Elvira Salazar | PG | $16,001 | 2 | 2026-10-23 |
| Maria Elvira Salazar | NVDA | $16,001 | 2 | 2026-10-23 |
| Rohit Khanna | NNN | $16,001 | 2 | 2026-10-21 |
| Rohit Khanna | MU | $16,001 | 2 | 2026-10-21 |
| Rohit Khanna | MRVL | $16,001 | 2 | 2026-10-21 |
| Ed Case | AAPL | $8,000 | 1 | 2026-11-16 |
| Michael Rulli | COST | $-8,000 | 1 | 2026-11-12 |
| James French Hill | JBGS | $-8,000 | 1 | 2026-11-09 |
| David J. Taylor | AVGO | $8,000 | 1 | 2026-11-05 |
| Michael Rulli | GOOG | $-8,000 | 1 | 2026-11-04 |
| Michael Rulli | MSFT | $8,000 | 1 | 2026-11-04 |
| Michael Rulli | LLY | $-8,000 | 1 | 2026-11-04 |
| Michael Rulli | LITE | $-8,000 | 1 | 2026-11-04 |
| David J. Taylor | IBP | $8,000 | 1 | 2026-11-03 |
| Robert For Onder | VZ | $-8,000 | 1 | 2026-10-29 |
| Robert For Onder | MDT | $-8,000 | 1 | 2026-10-29 |
| Robert For Onder | HPQ | $-8,000 | 1 | 2026-10-29 |
| Robert For Onder | DIS | $-8,000 | 1 | 2026-10-29 |
| Robert For Onder | AMP | $-8,000 | 1 | 2026-10-29 |
| Michael Rulli | NVDA | $-8,000 | 1 | 2026-10-28 |
| Daniel Meuser | NVDA | $-8,000 | 1 | 2026-10-27 |
| Thomas H. Kean Jr | SYK | $-8,000 | 1 | 2026-10-27 |
| Thomas H. Kean Jr | JNJ | $-8,000 | 1 | 2026-10-27 |
| Gilbert Cisneros | RVTY | $-8,000 | 1 | 2026-10-27 |
| Gilbert Cisneros | MTSI | $8,000 | 1 | 2026-10-27 |
| Gilbert Cisneros | ILMN | $-8,000 | 1 | 2026-10-27 |
| Pete Sessions | MCD | $-8,000 | 1 | 2026-10-27 |
| Josh Gottheimer | AMAT | $8,000 | 1 | 2026-10-26 |
| Maria Elvira Salazar | CSCO | $-8,000 | 1 | 2026-10-23 |
| Jonathan Jackson | DDOG | $8,000 | 1 | 2026-10-22 |

Not matched to a current member (former members or name differences): Kevin Hern
