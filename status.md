run 53089829017, commit adfe4f08fd823a195ef336e38b675f4537efe6d5, 2027-01-01 04:44 UTC

# probe of the free sources for the unusual-trades track (reading aid, no result)

```
## 1 OCC batch downloads (free)
volume query, one large stock, daily, every account type, calls and puts (the page's own example form):
  date 20261215, by underlying                 status 200 | application/octet-stream | 3834 bytes | rows 112 | columns: quantity; underlying; symbol; actype; porc; exchange; actdate
  date 20261102, by underlying                 status 200 | application/octet-stream | 3633 bytes | rows 107
  date 20260915, by underlying                 status 200 | application/octet-stream | 3406 bytes | rows 99
  date 20260615, by underlying                 status 200 | application/octet-stream | 3771 bytes | rows 110
  date 20260115, by underlying                 status 200 | application/octet-stream | 2885 bytes | rows 84
  date 20250615, by underlying                 status 200 | application/octet-stream | 18 bytes | rows 0 | the source's message: No record s  found
  date 20241216, by underlying                 status 200 | application/octet-stream | 41 bytes | rows 0 | the source's message: Report date cannot be prior to    years
  date 20210914, by underlying                 status 200 | application/octet-stream | 41 bytes | rows 0 | the source's message: Report date cannot be prior to    years
  date 20190531, by underlying                 status 200 | application/octet-stream | 41 bytes | rows 0 | the source's message: Report date cannot be prior to    years
  date 20100115, by underlying                 status 200 | application/octet-stream | 41 bytes | rows 0 | the source's message: Report date cannot be prior to    years
variants on 2026-12-15:
  customer only, calls only                    status 200 | application/octet-stream | 773 bytes | rows 21 | columns: quantity; underlying; symbol; actype; porc; exchange; actdate
  option symbol, with contract date            status 200 | application/octet-stream | 947 bytes | rows 20 | columns: quantity; underlying; symbol; actype; porc; exchange; actdate; contractDate
  weekly report                                status 200 | application/octet-stream | 18415 bytes | rows 544 | columns: quantity; underlying; symbol; actype; porc; exchange; actdate
  monthly report                               status 200 | application/octet-stream | 70748 bytes | rows 2114 | columns: quantity; underlying; symbol; actype; porc; exchange; actdate
the other batch downloads, by the forms on OCC's pages, over the same ladder of dates:
  contract volume (every series,, 20261215     status 200 | application/octet-stream | 10041603 bytes | rows 185955 | columns: H12152026      12152026
    a line has 3 cells; first cells of the header:         H12152026      12152026
  contract volume (every series,, 20260615     status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  contract volume (every series,, 20250615     status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  contract volume (every series,, 20210914     status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  contract volume (every series,, 20160115     status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  contract volume (every series,, 20100115     status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  contract volume (every series,, 20050114     status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  trade volume (one day), 20261215             status 200 | application/octet-stream | 1949927 bytes | rows 42389 | columns: H12152026      12152026
    a line has 3 cells; first cells of the header:         H12152026      12152026
  trade volume (one day), 20260615             status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  trade volume (one day), 20250615             status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  trade volume (one day), 20210914             status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  trade volume (one day), 20160115             status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  trade volume (one day), 20100115             status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  trade volume (one day), 20050114             status 200 | application/octet-stream | 30 bytes | rows 0 | the source's message: File requested does not exist.
  volume by account type (one da, 20261215     status 200 | application/octet-stream | 1822159 bytes | rows 42375 | columns: H12152026      12152026
    a line has 1 cells; first cells of the header:         H12152026      12152026
  volume by account type (one da, 20260615     status 200 | application/octet-stream | 1891905 bytes | rows 43997
  volume by account type (one da, 20250615     status 200 | - | 0 bytes | rows 0
  volume by account type (one da, 20210914     status 200 | application/octet-stream | 41 bytes | rows 0 | the source's message: Report date cannot be prior to    years
  volume by account type (one da, 20160115     status 200 | application/octet-stream | 41 bytes | rows 0 | the source's message: Report date cannot be prior to    years
  volume by account type (one da, 20100115     status 200 | application/octet-stream | 41 bytes | rows 0 | the source's message: Report date cannot be prior to    years
  volume by account type (one da, 20050114     status 200 | application/octet-stream | 41 bytes | rows 0 | the source's message: Report date cannot be prior to    years

## 2 FINRA daily short-sale volume files (free)
  20261215 CNMS (all off-exchange venues in one file) status 200 | text/plain | 550995 bytes | rows 12394 | columns: Date; Symbol; ShortVolume; ShortExemptVolume; TotalVolume; Market
  20261215 FNSQ (Nasdaq facility)              status 200 | text/plain | 524224 bytes | rows 12392
  20261215 FNYX (NYSE facility)                status 200 | text/plain | 253498 bytes | rows 7548
  20210914 CNMS (all off-exchange venues in one file) status 200 | text/plain | 329469 bytes | rows 9857
  20210914 FNSQ (Nasdaq facility)              status 200 | text/plain | 301813 bytes | rows 9734
  20210914 FNYX (NYSE facility)                status 200 | text/plain | 234862 bytes | rows 8137
  20180815 CNMS (all off-exchange venues in one file) status 200 | text/plain | 251722 bytes | rows 7753
  20180815 FNSQ (Nasdaq facility)              status 200 | text/plain | 233376 bytes | rows 7599
  20180815 FNYX (NYSE facility)                status 200 | text/plain | 186905 bytes | rows 6444
  20150601 CNMS (all off-exchange venues in one file) status 403 | application/xml | 111 bytes | rows 0 | the source's message: xml version   .   encoding  UTF       Error  Code AccessDenied  Code
  20150601 FNSQ (Nasdaq facility)              status 200 | text/plain | 219007 bytes | rows 7285
  20150601 FNYX (NYSE facility)                status 200 | text/plain | 153258 bytes | rows 5494
  20120601 CNMS (all off-exchange venues in one file) status 403 | application/xml | 111 bytes | rows 0 | the source's message: xml version   .   encoding  UTF       Error  Code AccessDenied  Code
  20120601 FNSQ (Nasdaq facility)              status 200 | text/plain | 197433 bytes | rows 6472
  20120601 FNYX (NYSE facility)                status 200 | text/plain | 122997 bytes | rows 4280
  20100104 CNMS (all off-exchange venues in one file) status 403 | application/xml | 111 bytes | rows 0 | the source's message: xml version   .   encoding  UTF       Error  Code AccessDenied  Code
  20100104 FNSQ (Nasdaq facility)              status 200 | text/plain | 190397 bytes | rows 6755
  20100104 FNYX (NYSE facility)                status 200 | text/plain | 97155 bytes | rows 3625
  20090901 CNMS (all off-exchange venues in one file) status 403 | application/xml | 111 bytes | rows 0 | the source's message: xml version   .   encoding  UTF       Error  Code AccessDenied  Code
  20090901 FNSQ (Nasdaq facility)              status 200 | text/plain | 186012 bytes | rows 6569
  20090901 FNYX (NYSE facility)                status 200 | text/plain | 81324 bytes | rows 3102

## 3 SEC files (free; the agency's fair-access header is sent)
  insider transactions 2006q1: 17306804 bytes | DERIV_HOLDING.tsv 57663 rows, 26 columns | DERIV_TRANS.tsv 63043 rows, 42 columns | FOOTNOTES.tsv 148777 rows, 3 columns | NONDERIV_HOLDING.tsv 52595 rows, 14 columns | NONDERIV_TRANS.tsv 171549 rows, 28 columns | OWNER_SIGNATURE.tsv 86516 rows, 3 columns | REPORTINGOWNER.tsv 87790 rows, 13 columns | SUBMISSION.tsv 83657 rows, 13 columns
  insider transactions 2015q3: 8908570 bytes | DERIV_HOLDING.tsv 12489 rows, 26 columns | DERIV_TRANS.tsv 24906 rows, 42 columns | FOOTNOTES.tsv 87173 rows, 3 columns | NONDERIV_HOLDING.tsv 22555 rows, 14 columns | NONDERIV_TRANS.tsv 61134 rows, 28 columns | OWNER_SIGNATURE.tsv 45850 rows, 3 columns | REPORTINGOWNER.tsv 46767 rows, 13 columns | SUBMISSION.tsv 42553 rows, 13 columns
    columns of NONDERIV_TRANS.tsv: ACCESSION_NUMBER; NONDERIV_TRANS_SK; SECURITY_TITLE; SECURITY_TITLE_FN; TRANS_DATE; TRANS_DATE_FN; DEEMED_EXECUTION_DATE; DEEMED_EXECUTION_DATE_FN; TRANS_FORM_TYPE; TRANS_CODE; EQUITY_SWAP_INVOLVED; EQUITY_SWAP_TRANS_CD_FN; TRANS_TIMELINESS; TRANS_TIMELINESS_FN; TRANS_SHARES; TRANS_SHARES_FN; TRANS_PRICEPERSHARE; TRANS_PRICEPERSHARE_FN; TRANS_ACQUIRED_DISP_CD; TRANS_ACQUIRED_DISP_CD_FN; SHRS_OWND_FOLWNG_TRANS; SHRS_OWND_FOLWNG_TRANS_FN; VALU_OWND_FOLWNG_TRANS; VALU_OWND_FOLWNG_TRANS_FN; DIRECT_INDIRECT_OWNERSHIP; DIRECT_INDIRECT_OWNERSHIP_FN; NATURE_OF_OWNERSHIP; NATURE_OF_OWNERSHIP_FN
    columns of REPORTINGOWNER.tsv: ACCESSION_NUMBER; RPTOWNERCIK; RPTOWNERNAME; RPTOWNER_RELATIONSHIP; RPTOWNER_TITLE; RPTOWNER_TXT; RPTOWNER_STREET1; RPTOWNER_STREET2; RPTOWNER_CITY; RPTOWNER_STATE; RPTOWNER_ZIPCODE; RPTOWNER_STATE_DESC; FILE_NUMBER
    columns of SUBMISSION.tsv: ACCESSION_NUMBER; FILING_DATE; PERIOD_OF_REPORT; DATE_OF_ORIG_SUB; NO_SECURITIES_OWNED; NOT_SUBJECT_SEC16; FORM3_HOLDINGS_REPORTED; FORM4_TRANS_REPORTED; DOCUMENT_TYPE; ISSUERCIK; ISSUERNAME; ISSUERTRADINGSYMBOL; REMARKS
  insider transactions 2021q3: 10198876 bytes | DERIV_HOLDING.tsv 11841 rows, 26 columns | DERIV_TRANS.tsv 27685 rows, 42 columns | FOOTNOTES.tsv 111270 rows, 3 columns | NONDERIV_HOLDING.tsv 19324 rows, 14 columns | NONDERIV_TRANS.tsv 74002 rows, 28 columns | OWNER_SIGNATURE.tsv 49732 rows, 3 columns | REPORTINGOWNER.tsv 50774 rows, 13 columns | SUBMISSION.tsv 44057 rows, 13 columns
  insider transactions 2026q3: status 404
  form index 2010Q3: 31813385 bytes | filings by form: 425 1263, SC TO-T 52, SC 14D9 29, PREM14A 51, DEFM14A 56, SC 13D 908, SC 13D/A 2028, 4 80113, 144 126, 8-K 18686
  form index 2021Q3: 39350837 bytes | filings by form: 425 3036, SC TO-T 14, SC 14D9 9, PREM14A 54, DEFM14A 100, SC 13D 936, SC 13D/A 1671, 4 80058, 144 71, 8-K 17080
  form index 2026Q3: 47212301 bytes | filings by form: 425 1450, SC TO-T 12, SC 14D9 6, PREM14A 41, DEFM14A 64, SC 13D 0, SC 13D/A 4, 4 69799, 144 17948, 8-K 15273
  fails-to-deliver cnsfails202109a: status 200, 1134889 bytes
  fails-to-deliver cnsfails201006a: status 404, 53435 bytes
  fails-to-deliver cnsfails200412a: status 404, 53435 bytes

## 4 Published informed-trading series (free)
  page status 200 | data links found 3
    link: https://www.dropbox.com/s/0lz1556gqb0r2hv/HFOIV_data.zip
    link: https://www.dropbox.com/s/q6cccdk5vbbqg2a/auction_data.zip
    link: https://www.dropbox.com/scl/fi/hypqrf51w15v4jgrq4srk/ITIs_extended_1993_2024.zip
      download ok: 1162174378 bytes | files: ITIs_extended_1993_2024.csv (1795957602 bytes); ITIs_original_1993_2019.csv (1281019046 bytes); readme.txt (1375 bytes)
      ITIs_extended_1993_2024.csv: 22352200 rows | columns: date,permno,ITI(13D),ITI(impatient),ITI(patient),ITI(insider),ITI(short)
      ITIs_original_1993_2019.csv: 18062839 rows | columns: permno,date,ITI(13D),ITI(impatient),ITI(patient),ITI(insider),ITI(short)

## 5 Price vendor, option endpoints on the plan in use
  api.massive.com contracts of one large stock as of 2026-11-02: status 200 | contracts returned 60 | fields: cfi; contract_type; exercise_style; expiration_date; primary_exchange; shares_per_contract; strike_price; ticker; underlying_ticker
    daily bars of one of them over the next six weeks: status 200 | bars 4 | fields: c; h; l; n; o; t; v; vw
  api.massive.com contracts of one large stock as of 2025-06-02: status 200 | contracts returned 60 | fields: cfi; contract_type; exercise_style; expiration_date; primary_exchange; shares_per_contract; strike_price; ticker; underlying_ticker
    daily bars of one of them over the next six weeks: status 200 | bars 0 | fields: OK
  api.massive.com contracts of one large stock as of 2025-02-03: status 200 | contracts returned 60 | fields: cfi; contract_type; exercise_style; expiration_date; primary_exchange; shares_per_contract; strike_price; ticker; underlying_ticker
    daily bars of one of them over the next six weeks: status 200 | bars 4 | fields: c; h; l; n; o; t; v; vw
  api.massive.com contracts of one large stock as of 2021-09-01: status 200 | contracts returned 60 | fields: cfi; contract_type; exercise_style; expiration_date; primary_exchange; shares_per_contract; strike_price; ticker; underlying_ticker
    daily bars of one of them over the next six weeks: status 403 | bars 0 | fields: NOT_AUTHORIZED
```
