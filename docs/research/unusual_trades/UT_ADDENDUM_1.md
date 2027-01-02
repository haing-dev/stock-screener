# Unusual trades (trial T011): ADDENDUM 1 to registration v1

Part A written 2027-01-02, BEFORE any flag, outcome table or result of this test exists (no job of round 1 has run;
the only WRDS report on file is the metadata job `ut_meta_v1`). It fixes what section 11 of the registration left to
the sources' own layout, from facts about the sources only. Part B (the values of CRSP's delisting codes, the fields
of the company-number link) is added from the metadata job `ut_meta_v2` before the first job that builds outcomes is
queued. Nothing here changes a cut-off, a window, a label or the count of twelve.

## 1. Where things are computed (change to the table of section 9, with its reason)
- The SEC's quarterly form index and insider data sets are downloaded on a GitHub runner (workflow `ut_sec.yml`,
  by hand), not on the owner's PC. Reason: the SEC asks for a declared header, which is a private repository secret
  and must not be written into a job file on the PC. The runner packs the PUBLIC records as numbers (company number,
  owner number, dates, form kind, dollars, shares, role) onto branch `ut-sec-data`; the lead copies those files to
  the PC's runner folder and from there they reach WRDS. They hold source records only: no flag, no outcome, no name.
- Every flag, outcome and statistic is computed on WRDS as registered. Lists of flags never leave WRDS.

## 2. The SEC's form index (source: `edgar/full-index/<year>/QTR<n>/master`, fields company number, name, form
type, date filed, file name)
- Form types kept, spelled as the index spells them. Merger forms: `425`, `SC TO-T`, `SC TO-C`, `SC 14D9`,
  `SC14D9C`, `PREM14A`, `DEFM14A`, `PREM14C`, `DEFM14C`, `SC 13E3`; their amendments (`/A`) are not kept.
  Form 8-K: `8-K` and `8-K/A` (variants such as `8-K12B` are not kept). First Schedule 13D: `SC 13D` and, from the
  change of the form's name, `SCHEDULE 13D`; amendments `SC 13D/A`, `SCHEDULE 13D/A` are kept apart and are not
  first filings.
- The index lists one filing under EVERY company number named on it (the filer and the subject company) and does
  not say which is which. Consequences, accepted as limits: (i) rule 4.4 drops flags of both companies of a merger
  form; (ii) a takeover bid still needs the merger delisting of the company itself, so an acquirer is not counted as
  a target; a target that filed a merger form about ANOTHER deal in the 18 months before its last trading day gets
  its search window from that earlier form (the LSEG deal list, when on file, measures how often the announcement
  day differs); (iii) a listed company that files a Schedule 13D about another company also gets a 13D day
  (family F is a calibration without a label).
- The date used is the index's "date filed"; rule 4.1 makes the next trading day the public date.
- A "first Schedule 13D on a company" for family F = a first-form line of that company number with no first-form
  line of the same number in the 250 trading days before it.

## 3. The SEC's insider data sets (source: quarterly `form345` files; tables SUBMISSION, REPORTINGOWNER,
NONDERIV_TRANS)
- Used: documents of type `4` and `4/A`; non-derivative transactions with code `P` (open-market purchase) or `S`
  (open-market sale); company = `ISSUERCIK`; insider = `RPTOWNERCIK`; trade date = `TRANS_DATE`; filing date =
  `FILING_DATE`; dollars = `TRANS_SHARES` x `TRANS_PRICEPERSHARE` (a line without a price adds 0 dollars; a line
  without a share count, with a share count of zero, or with a negative number, is left out and counted).
- A row whose trade date lies after its filing date (an entry error of the filer; 261 of 1.9 million packed rows
  have a trade YEAR after the filing year) is left out and counted.
- Officer or director = the owner's `RPTOWNER_RELATIONSHIP` names Officer or Director. An owner who is only a
  ten-percent owner or "other" is not an insider for B1 to B3.
- One filing can list several reporting owners, and the files then show the same trade under each of them. Rows of
  one company with the same trade date, filing date, code, dollar amount and share count are ONE trade: B1 counts it
  once; for B2 its owners count as one buyer; for B3 it is one sale.
- Amendments. The files do not say which lines a Form 4/A changes. A 4/A row is used only when the same insider has
  no Form 4 row for the same company, trade date and code (the amendment is then the first public record of that
  trade, public from its own filing date); otherwise the 4/A row is left out.
- "Three years of filings" (B1's routine test) is counted from the insider's first Form 4 row in these files for
  that company; the files begin in 2006, so an insider is judged routine or not from 2009 on and is "not routine"
  before (as registered: less than three years of filings).

## 4. From a company number to a stock
- SEC company number -> Compustat (`comp.company.cik` -> `gvkey`) -> CRSP by the CRSP-Compustat link
  (`crsp.ccmxpf_lnkhist`) dated on the day of use; where several stocks answer, the primary link, then the larger
  market value. A number without a stock on the day is left out and counted. (`comp.company.cik` is the company's
  current number: a company whose number changed is lost; counted under "no stock".)

## 5. FINRA's daily short-sale volume files (C1; source: FINRA's file layout and its page of daily files)
- Files summed for a day: the Nasdaq facility (Carteret, prefix `FNSQ`), the Nasdaq facility in Chicago (`FNQC`,
  served from 2018-09-10), the NYSE facility (`FNYX`) and the alternative display facility (`FNRA`), each where it is
  served for the day. Not used: the over-the-counter file (`FORF`: not exchange-listed stocks) and the consolidated
  file (starts 2018-08-01). (The prefixes `FNSQ` and `FNYX` were seen by the probe of 2027-01-01 for days
  from 2009-09 on; the other three prefixes are checked by a probe before round 2's code is written.)
- Fields: `ShortVolume` (it includes short-exempt volume) and `TotalVolume`, summed over the files per symbol and day
  before the ratio is taken. From 2011-02-28 the files carry one more column (short-exempt volume), which is not
  used. Volumes are those of regular trading hours reported off-exchange; exchange trades are not in these files
  (a limit of the source, the same in every year).
- A symbol is tied to a stock by CRSP's ticker of that day; a symbol that answers to no stock, or to more than one,
  is left out and counted. FINRA posts the file of day t by the evening of t: p = t+1 as registered.

## 6. TRACE (D1, D2; source: `trace.trace_enhanced` on WRDS, its 42 fields as listed by `ut_meta_v1`)
- Table: `trace.trace_enhanced` only (corporate bonds shown to the public). The 144A tables are not used (a
  market of its own, whose trades were not shown to the public in the earlier years).
- Day of a trade = `trd_exctn_dt`; it is used only when it was reported on the same day (`trd_rpt_dt` equal to it)
  and is not marked as entered late (`asof_cd` empty) and was shown to the public (`dissem_fl`).
- Left out: records that cancel, correct or reverse another (by `trc_st` and the record they point to through
  `orig_msg_seq_nb`, with the record they cancel); when-issued trades (`wis_fl`); trades at a special price
  (`spcl_trd_fl`); primary-market trades (`trdg_mkt_cd`); of a trade between two dealers, which both report, the
  buyer's report (`rpt_side_cd`), so that it counts once. The code values of these fields are read from a count
  table of a metadata job in round 2 by a reader who has seen no outcome of this test, and written into Part B.
- Price = `rptd_pr` (per 100 of par; that it is without accrued interest is confirmed from the source's manual
  in round 2, as the code values are); par traded = `entrd_vol_qt`. "$1m par or more" (D2)
  = `entrd_vol_qt` of 1,000,000 or more: the public tape showed such a trade as at least "1MM+" for every kind of
  bond at the time.
- A bond is tied to its issuer's stock by the first six characters of the bond's `cusip_id` = the first six of the
  stock's CRSP `cusip` of that day; where several stocks answer, the one in the universe with the larger market
  value; none: the bond is left out and counted. Bonds of a subsidiary with an issuer code of its own are lost (a
  limit). Only bonds with `scrty_type_cd` of a corporate bond are used (value read as above).

## 7. CRSP fields (names of the version-2 daily file, from `ut_meta_v1`)
- `crsp.dsf_v2`: `permno`, `dlycaldt`, `dlyprc`, `dlyret`, `dlyvol`, `dlycap`, `shrout`, `dlycumfacshr`, `siccd`,
  `cusip`, `ticker`, `securitytype`, `securitysubtype`, `sharetype`, `usincflg`, `primaryexch`.
- Ordinary common shares of US companies on the three exchanges = `securitytype` 'EQTY', `securitysubtype` 'COM',
  `sharetype` 'NS', `usincflg` 'Y', `primaryexch` in ('N', 'A', 'Q') (the filter the project's other WRDS modules
  use, plus the US flag).
- Market return = CRSP's value-weighted index return where the daily index file on WRDS covers to 2025-12-31;
  otherwise the value-weighted return of all ordinary common shares (weights = market value of the day before).
  The report says which was used.
- Industry = Fama-French 12 from `siccd` of the day. Delistings = `crsp.stkdelists` (values: Part B).

## Part B (to be added from `ut_meta_v2`, before the first job that builds outcomes is queued)
- Which values of `delactiontype` / `delreasontype` mean a merger delisting and which a delisting for cause (the
  registration names the old codes 400 to 599).
- The fields and link types of `crsp.ccmxpf_lnkhist` used in section 4.
- The name of the daily index file, if it is on WRDS.
