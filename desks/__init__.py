"""Desks of the new equity system (docs/research/equity/newsys/SYSTEM_REGISTRATION_v1.md).

desks.feed    the registered rules of the live purchase feed (PURCHASE_FEED_SPEC_v1.md section 3 and 4), pure
desks.sec13f  SEC Form 13F data sets and EDGAR filings -> the compact store of books
desks.ids     CUSIP -> company (OpenFIGI, SEC ticker file, SEC profiles), append-only cache
desks.run     python -m desks.run feed --scan YYYY-MM-DD | status
"""
