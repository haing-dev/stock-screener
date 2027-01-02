# Unusual trades (T011): build notes v1 (2027-01-02)

Technical notes for the code of round 1. They add nothing to the test: `UT_REGISTRATION_v1.md` decides every
definition. Where a note and the registration differ, the registration wins and the note is wrong.

## 1. Pieces and where each runs
| Piece | File | Runs on | Output |
|---|---|---|---|
| SEC records, packed | `tools/unusual/sec_pack.py`, workflow `ut_sec.yml` (by hand) | a GitHub runner (it holds the SEC header as a secret) | branch `ut-sec-data`: `lib/ut_in_forms.py`, `lib/ut_in_insider_<n>.py`, `status.md` (counts only) |
| Pulls | `tools/wrdsq/jobs/ut_pull_v1.json` | WRDS Cloud | stored sets `ut_dsf_<years>`, `ut_del`, `ut_link`, `ut_rdq` |
| Core module | `tools/unusual/wrds/ut_core.py` (copied to the PC's `runner\lib`) | WRDS Cloud | printed counts and pooled statistics only |
| Panel job, family A job | `tools/wrdsq/jobs/ut_panel_v1.json`, `ut_a_v1.json` | WRDS Cloud | reports |

The packed SEC records are public records (the SEC's form index and insider data sets), not flags: they may sit on a
branch. Flags, and anything that joins a company to a flag or to a return, exist only on WRDS. The lead copies the
`lib/ut_in_*.py` files from the branch to the PC's `runner\lib`; the runner carries them to WRDS.

## 2. Packed SEC records: the contract between `sec_pack.py` and `ut_core.py`
Every `ut_in_*.py` file is plain Python with no import but `base64, hashlib, io, zlib, numpy` (corrected 2027-01-02:
`hashlib` is needed for the SHA256 check) and holds:
`VERSION` (text), `MADE` (UTC text), `SPAN` (first and last quarter), `ROWS` (int), `SHA256` (of the raw bytes before
packing), the payload as a base64 text constant, and `load()` which returns a dict of numpy arrays of equal length
(packed with `numpy.savez` into bytes, then `zlib` level 9, then base64; `load()` checks `SHA256`).

`ut_in_forms.py`, one row a form-index line of a kept form type, quarters 2005Q1 to 2025Q4:
- `cik` uint32: the SEC number the index line stands under; `day` int32 yyyymmdd: the filing date of the index;
- `kind` uint8: 1 = merger form, 2 = Form 8-K or 8-K/A, 3 = first Schedule 13D (`SC 13D` or `SCHEDULE 13D`), 4 = an
  amendment of one (`SC 13D/A`, `SCHEDULE 13D/A`);
- `form` uint8: for kind 1 the 1-based place (1 to 10; 0 for the other kinds) of the form type in the list `MFORMS` = ["425", "SC TO-T", "SC TO-C", "SC 14D9",
  "SC14D9C", "PREM14A", "DEFM14A", "PREM14C", "DEFM14C", "SC 13E3"] (amendments of these, with `/A`, are NOT kept);
  0 for other kinds. The list is a constant of the file.
Duplicate (cik, day, kind, form) lines are kept once. Rows are sorted by (cik, day, kind, form).

`ut_in_insider_<n>.py` (n = 1..; each file under 40 MB; split by filing year), from the insider data sets 2006Q1 to
2025Q4, non-derivative transactions of Form 4 and 4/A with transaction code P or S, summed per
(issuer, owner, trade date, filing date, code, amendment):
- `issuer` uint32 (ISSUERCIK), `owner` uint32 (RPTOWNERCIK), `tday` int32 (TRANS_DATE), `fday` int32 (FILING_DATE);
- `code` uint8: 1 = P, 2 = S; `amend` uint8: 1 when DOCUMENT_TYPE is 4/A;
- `usd` float32: sum of TRANS_SHARES x TRANS_PRICEPERSHARE over the rows (a row without a price adds 0);
- `shares` float32: sum of TRANS_SHARES; `rows` uint16: number of rows summed;
- `officer`, `director` uint8: 1 when RPTOWNER_RELATIONSHIP of that owner on that filing names the role.
A filing with several reporting owners gives one row per owner. Rows with an unreadable date or number are counted in
`status.md` and left out. Rows are sorted by (issuer, fday, owner, tday, code).

`status.md` of the branch: per file its rows, bytes and sha256; per quarter the number of index lines kept by kind and
of insider rows read, kept and left out by reason. No company name, no SEC number, no person.

## 3. WRDS side
- Jobs whose name starts `ut_` (never `eq_`): the seal check leaves them alone as long as they name no scorecard data
  set and import no seal-exempt module. Run `python3 tools/equity/seal_check.py <job.json>` on each anyway.
- A python step is exactly `import ut_core\nut_core.<stage>(load, out, sql=sql, DATA=DATA)`. Helpers of a step:
  `sql(q)` (a DataFrame), `load(name)` / `save(name, df)` (stored sets, csv.gz), `out(...)`, `pd`, `np`, `DATA` (the
  folder of stored sets), `LIB`. Output is cut at 60,000 characters. A job is stopped after three hours. The home
  quota is 10 GB: the module keeps its working tables as `.npz` / `.pkl` files under `DATA/ut_work/` and prints their
  sizes; it never prints a row, a company, a stock number or a single stock-day.
- CRSP daily is `crsp.dsf_v2` (columns in `ut_meta_v1.txt`; ordinary common shares as `tools/equity/wrds/eq_rev.py`
  line 70 does it, plus `usincflg = 'Y'`). Delistings `crsp.stkdelists`. The SEC number comes from `comp.company.cik`
  through `crsp.ccmxpf_lnkhist` (link types and dates as the equity modules use them). Earnings days: `comp.fundq.rdq`.
- Market return: CRSP's value-weighted index with dividends when the daily index file of the subscription covers every
  trading day to 2025-12-31; else the value-weighted return of all ordinary common shares of `crsp.dsf_v2` (weights:
  the market value of the day before). The report says which was used.
- Stages (one job each, so that a failed stage can be repeated without reading results): `panel` (universe, returns,
  ratios, events: counts only), `cutoffs` (design years only), `flags_a` with COUNTS FIRST (registration 7), `test_a`.
  Every stage starts by checking that the stage before it finished (a marker file with the code's version and the
  hashes of its inputs) and refuses otherwise.
- Every stage prints `ut_core` version, the sha256 of the module file, the `VERSION` and `SHA256` of each packed SEC
  file it loaded, and the row counts of every input.

## 4. Rules for the code
- One function per registered rule, named after it (for example `rule_4_1_public_date`, `rule_4_4_not_a_reaction`,
  `controls_7`), each with the registration's sentence as its docstring. No tuning parameter outside a table
  `REGISTERED` at the top of the module whose every entry quotes its section.
- Hindsight guards as assertions where they can be checked by machine: a flag's inputs carry dates <= p; control
  variables are built from days <= p-1; the outcome window starts at p+1.
- A synthetic end-to-end test in `tests/ut_core_smoke.py` (no WRDS): a small made-up market with planted footprints
  and planted events, for which the right flags, controls, lifts and labels are known by construction; it also moves
  every future value of a stock and checks that no flag, control or cut-off dated before the change moves.
- No result of real data is looked at while building. The builder never sees WRDS.

## Corrections after the independent check of the packer (2027-01-02)
- Each packed file also holds `MISSING` = the quarters of its kind that the SEC did not serve or that could not be
  read; the program ends with code 3 when files were written with such gaps (0 without). A user of the files prints
  `MISSING` in its report.
- A quarter whose index holds no line, a zip with a damaged member, and a tab file with a byte-order mark are
  handled (the first two count as missing). A price of exactly 0 is a number (the row is kept and adds 0 dollars).
- Details the registration left to the sources' layout are in `UT_ADDENDUM_1.md` (joint filings, amendments, the
  index listing a filing under every company named on it).

## The WRDS core, part 1 (branch `agents/ut-core` at 6619ca59; UNCHECKED, not merged, never run on WRDS)
`tools/unusual/wrds/ut_core.py` (1,236 lines; stages panel, cutoffs, flags_a, test_a), `tests/ut_core_smoke.py`
(82 checks on a made-up market: planted effect found, no effect not found, hindsight test = every value after a day
changed and everything dated up to that day unchanged, no stock number in any output), jobs `ut_pull_v1` and the
four stage jobs. Time on about 19 million stock-days by the builder's scaling: each stage a few minutes, panel peak
about 3.7 GB of memory. A new metric = one `Metric(...)` entry (define, control_ok, pool, under_4_4, state,
cut_keys) plus two stages calling `run_flags` and `run_test`.

READINGS THE BUILDER TOOK where the registration did not settle a detail (each to be judged by the first independent
check, a Fable-high read on a copy WITHOUT git history with planted defects; a reading that changes is an addendum
BEFORE the stage runs):
1. Rule 4.3 (iv): only a kept flag blocks the next 20 trading days.
2. Lift and d: the controls' share = the mean over flags of each flag's own control mean.
3. A flag or a candidate control without a 60-day standard deviation or a 20-day return gets no controls.
4. A2: all five daily ratios must exist; the five-day return compounds the available returns.
5. Universe: the 60-day median dollar volume uses the days that hold a value, no minimum count; a trading day = a
   day of the market calendar, so a halt is a missing day.
6. A volume median of zero: no ratio, no flag.
7. Earnings day: `rdq` on a day without trading -> only the next trading day; quarters tied to stocks by the link
   valid on `rdq` (on `datadate` when `rdq` is missing).
8. First form's day = the first trading day on or after its filing date; "within 18 months" = filing date in
   [last day minus 18 calendar months, last day].
9. Last trading day = the stock's last ordinary row; rows with `dlydelflg = 'Y'` are set apart and the delisting
   return comes from `stkdelists.delret`.
10. A stock that ends before the data end without a delisting record: its value stands still (counted).
11. Paper position: missing without a close at p+1 or when it would pass the end of the data; missing daily returns
    inside the window count as 0.
12. Outcome windows near the end of the data or a delisting are truncated.
13. H = 1 and 5 reuse the controls matched on the H = 20 earnings answer.
14. Backward reading: controls at a-2 still pass rule 4.4 and the metric's other conditions; the event stock needs
    no universe membership.
15. A metric without a side: when the p-4..p return is missing the position is long.
16. A missing SIC code falls in Fama-French group 12.
17. Market-return fallback: the pulled set, weighted by the market value of the day before.
18. Whether "first Schedule 13D" also means the first such filing on a company: left to part 2 (now fixed in
    addendum 1, section 2).
TO CONFIRM ON WRDS FIRST (the panel prints them; `ut_meta_v2` counts them): the values of `delactiontype` (the code
assumes 'MER' = merger, 'LIQ' / 'DEL' = for cause: two `REGISTERED` entries), what a `dlydelflg = 'Y'` row is, the
direction of `dlycumfacshr`, `crsp.dsi` to 2025-12-31, `comp.company.cik`, the units of `dlyvol` and `shrout`.
NOTE for the check: reading 8 (the first form's day ON its filing date) differs from rule 4.1 (public the trading day
AFTER the filing date) and must be settled against section 3 of the registration.

## SEC records: run record (2027-01-02)
- Checks of `tools/unusual/sec_pack.py`: first check by a Sonnet reader on a copy with four planted defects (all
  four named, but the copy's last commit showed them, so that proves little; its own findings were real: a time of
  day after "OCT" was not read, one damaged zip stopped the run, byte-order mark, a web page read as an empty index,
  "done" with missing quarters); corrections by the builder (1.0.1, 21 planted faults all caught by the test);
  re-read by a second Sonnet reader on a copy WITHOUT history with two planted defects (both found; no defect of
  the corrections; two test gaps closed by the lead: request rate, a failing job when quarters are missing).
- First real run 53274263851 (2006Q1 to 2006Q2) showed relationship words written without a separator
  (three unknown word lengths): 1.0.2 reads them (lead's change, with tests, not re-read).
- FULL RUN 53274424307 (2005Q1 to 2025Q4, 3.5 minutes, 164 requests, none failed, no quarter missing), branch
  `ut-sec-data`: `lib/ut_in_forms.py` 1,985,773 rows, 5.2 MB, file sha256 10f2bbf7...8955 (merger forms 97,672;
  8-K 1,652,010; first Schedule 13D 62,925; amendments 173,166; days 2005-01-03 to 2025-12-31);
  `lib/ut_in_insider_1.py` 1,894,693 rows, 20.2 MB, file sha256 96ae630b...da8f (7.11M transaction rows read, 3.41M
  kept: 3.67M were not code P or S; purchases 691,261 rows, sales 1,203,432; amendments 45,247; officer or director
  1,336,809; filing days 2006-01-03 to 2025-12-31). Both load and pass their SHA256 check in the sandbox.
- To use: `git fetch origin ut-sec-data`, write both files to the PC's `runner\lib` (fresh output names, read back,
  compare sha256). The runner copies them to WRDS in every round that has a job (25 MB).

