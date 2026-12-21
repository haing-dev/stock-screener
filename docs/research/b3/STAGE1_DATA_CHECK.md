# B3 stage 1: data check of the 45 set-aside markets (design, written before the job)

Status: DESIGN, written 2026-12-21 before the job `tools/bbgq/jobs/b3_datacheck_v1.py` was written or run;
amended the same day after the independent check (version 2, section "Amendments after the check").
Approval: the user approved starting the data check (stage 1) on 2026-12-20. The power check (stage 2) and the one run
(stage 3) are NOT approved. Source of the plan: `docs/research/ROBUSTNESS_UPGRADE_DRAFT_2026-11-30.md` section B3.
Job to queue: `tools/bbgq/jobs/b3_datacheck_v2.py` (version 2 = version 1 with the corrections of the independent check
`docs/research/b3/CHECK_B3_DATACHECK_V1.md`; see "Amendments after the check"). Version 1 stays in the repo as the checked
original and is never queued. Sections below describe version 2.

Nothing in this stage computes, prints or saves a return, a price level, a yield, a correlation, a mean, a volatility or
any other number derived from the values of a set-aside series. The stage reads names, dates, counts and status words.

## 1. What the job reads, exactly

The job runs on the user's PC through the local runner (cwd `Documents\WRDS results\local`, `BBG_WORK` = `local\work`).
It reads these files and nothing else:

| file | what is used | values inside? |
|---|---|---|
| `work\bbg\manifest.json` | hashes, config hashes, catalog hash (to recompute the lock id) | no |
| `work\bbg\LOCK` | the lock id written by the build | no |
| `work\bbg\catalog.csv` | one row per file / sheet / ticker / field: label, status, first, last, count, n_design, n_sealed, copy_group, untouched flag, source | no (metadata written by `bbgdata.build`) |
| `work\lseg\manifest.json`, `work\lseg\LOCK`, `work\lseg\catalog.csv` | the same for LSEG (`lsegdata.build`): fn, code, field, per, status, first, last, n_design, n_sealed, copy_group, untouched, wrong_reason | no |
| `lib\untouched_markets.csv` | the registered list of held-back Bloomberg series (360 rows, 45 markets); its sha256 must equal the hash in the Bloomberg manifest | no |
| `lib\lseg_untouched.csv` (optional) | the LSEG held-back patterns, only to report whether RUB, EM-yield and Korea bond-future codes would be covered (S5) | no |
| `lib\bbgdata.py`, `lib\lsegdata.py` (read as text, before the guard) | the line `VERSION = "..."` only; the readers are NOT imported, and neither are numpy or pandas | no |

It never opens: the pulled workbooks, `work\bbg\design\*`, `work\bbg\sealed\*`, `work\lseg\design\*`, `work\lseg\sealed\*`,
`replaced_first.pkl`, `calendar*.pkl`, any live store. It never creates a `bbgdata.Panel` or `lsegdata.Panel` (the only
objects that load values). It writes no file: everything goes to standard output, which the runner saves as
`local\results\b3_datacheck_v2.txt`. A guard inside the job replaces `builtins.open` and `io.open` while it runs; it
accepts only the files listed above, read-only. Any other path (a `sealed` or `design` table, a workbook), any write mode
and any open of a file descriptor stop the job with one line `DATA CHECK NOT COMPLETE | guard | GuardError`. Libraries that
open files through these two functions (pandas, numpy, pathlib, zipfile, codecs) are covered. NOT covered: `os.open` +
`os.read`, `_io.open`, `mmap` on a descriptor, and writes without `open` (`os.replace`, `os.makedirs`); the job uses none
of them (the test checks its source).

Fail closed (M3): if `work\bbg` or `work\lseg` is missing, or a manifest, LOCK or catalog cannot be read, parsed or lacks
the columns the job uses, or the registered list is missing, the job prints exactly ONE line
`DATA CHECK NOT COMPLETE | <input> | <error type>` (the input name is a constant of the job, the error is the Python
exception type only) and nothing else: no table, no SELF-CHECK PASS, no text from any file, no traceback. Any other error
prints `JOB ERROR | <error type>` and exits with code 1.

Both catalogs exist on the PC today: Bloomberg lock v2 `d85a46cb2853646b24796f294f3ccab1d1507188c402e978fd59f5196ea41fc9`
(`docs/research/bbg/LOCK_v2.json`) and LSEG lock v5 `90322681b9f989cc24393ae7de4fe24bf5af2f32074ffa6400b1cbed09c4074c`
(`docs/research/lseg/LOCK_LSEG_v5.json`). The job recomputes each lock id from its manifest (same function as the
readers), compares it with the `LOCK` file and with the registered id above, checks the catalog's sha256 against the
manifest, and prints `LOCK ... AS REGISTERED` or `LOCK ... MISMATCH`. A mismatch does not stop the job (the report is
still metadata), but the table is then not the table of the registered data and cannot be locked as stage 1.

## 2. The 45 markets and the inputs looked at

Markets (fixed on 11 November in `tools/bbgq/untouched_markets.csv`; the job derives them from that file and checks there
are exactly 11 + 15 + 19):
- 11 commodities: cocoa, lean hogs, feeder cattle, KC wheat, soybean meal, soybean oil, aluminium, zinc, nickel, lead,
  gasoil;
- 15 emerging-market currencies: CNY, TWD, INR, IDR, MYR, THB, PHP, CLP, COP, PEN, TRY, PLN, HUF, CZK, RUB;
- 19 emerging-market government bonds: Korea, China, India, Indonesia, Thailand, Malaysia, Taiwan, Philippines, Brazil,
  Mexico, Colombia, Chile, Peru, South Africa, Poland, Hungary, Czech Republic, Turkey, Russia.

Input kinds. "Gating" kinds decide whether a rule can be served; "info" kinds are reported but decide nothing.

| class | gating kind (set-aside series) | Bloomberg candidates | LSEG candidates (already pulled, in lock v5) |
|---|---|---|---|
| commodity | `return_index` (excess-return index, monthly) | file 1 `Returns` (S&P GSCI / BCOM ER) | Datastream `GS<xx>EXR` (cocoa, hogs, feeder, KC wheat, aluminium, zinc, nickel, lead, gasoil) |
| commodity | `front` (1st generic) | file 1 `Curves` `<root>1`, file 5 `ComFront` `<root>1` | `HP:<root>c1` (CC LH FC KW SM BO LGO); LME `DS:L..CASH` |
| commodity | `far` (about 12 months out) | file 1 `Curves` `CC6 LH7 FC6 KW6 SM8 BO8 LA13 LX13 LN13 LL13 QS13` (the registered "~12m" generics of `docs/data_requests/build_bloomberg.py` ALT); file 5 `ComCurve` (generics 2-12 only, `build_bloomberg_v5.py` COM_CURVE) the same generic `CC6 LH7 FC6 KW6 SM8 BO8` for the roots with 5 or 8 deliveries a year and `LA12 LX12 LN12 LL12 QS12` for the monthly roots | `HP:CCc6 LHc6 FCc6 KWc6 SMc8 BOc8 LGOc12` (lean hogs: LSEG pulled c1-c6 only). LME `DS:L..3MTH` is a 3-month point: info kind `far_3m`, NOT counted. File 5 `CC12 LH12 FC12 KW12 SM12 BO12` (18-30 months out) are info kind `far_long`, NOT counted. The job prints one `FARPOINT` line per root with the generics used |
| currency | `spot` (monthly) | file 3 `FXSpot` `USD<ccy>` (CNY also CNH) | `RH:<ccy>=` (CNY also CNH=) |
| currency | `forward` (1M, 3M or 12M points / NDF outright) | file 3 `FXForwards` | `RH:<ccy>1M= / 3M= / 1MO= / 3MO= / 1MNDF= / 3MNDF=` where pulled |
| bond | `yield_long` (10-year yield) | file 3 `YieldsExtra` `... 10` | none pulled |

Info kinds: commodity `second`, third and other curve points, LME cash / 3-month (file 5 `ComFundamentals`), daily
futures (file 6), daily ER indexes (file 1 `DailyCommodities`), LSEG daily `HP:<root>c1/c2`; currency daily spot (file 6
`DailyFX`, LSEG `D|HP:<ccy>=`), implied vols / risk reversals (file 3 `FXVol`, file 7 `DailyVol`); bond short yields
(2y / 3y in `YieldsExtra`), daily 10-year yields (file 7 `DailyRates`). Daily rows are informational because the book is
monthly and the catalog gives daily rows as days, not months (section 3).

Support inputs (not set-aside; the job reports them for the countries of the currencies and bonds):
- `local_cpi`: Bloomberg file 2 `EconIntl` CPI y/y for India (INFUTOTY), Indonesia (IDCPIY), Turkey (TUCPIY), Poland
  (POCPIYOY), Russia (RUCPIYOY, guessed ticker); LSEG Datastream `KOCONPRCF` (Korea), `CHCONPRCF` (China), `INCONPRCF`
  (India), `BRCONPRCF` (Brazil), `MXCONPRCF` (Mexico).
- `policy_rate` (info only): Bloomberg file 2 `PolicyMoney` for Brazil, India, Korea, China, Turkey, Indonesia, Poland.
  A policy rate is not the 3-month rate the engine subtracts, so it never counts as `local_rate_3m`.
- `local_rate_3m`: no licensed candidate exists for any of the 34 countries (Bloomberg `SpotRates3m` and LSEG `EC<ccy>3M`
  cover developed markets only). The engine takes local 3-month rates from free OECD data, which this stage does not
  check (section 6).

## 3. The rule "enough clean data"

A candidate series is CLEAN AND LONG ENOUGH ("enough = yes") when all of these hold:
1. it is a MONTHLY row of the catalog (`per` = M);
2. its status is `ok` (not `copy`, `requesting`, `invalid`, `empty`, `no-dates`, `wrong-series`);
3. its identity is confirmed (section 4);
4. it has at least 120 months with a monthly observation, counted over all its months (catalog `count` for Bloomberg,
   `n_design + n_sealed` for LSEG). The job prints the two parts: months up to 2010-12 and months from 2011-01.

The 120-month threshold is the one in the B3 plan. No other threshold is set here (no minimum start date, no minimum per
era, no overlap length): those belong to stage 2, which is not approved.

An input kind of a market is SERVED when at least one of its candidates is "enough = yes". The job does not choose
between several passing candidates (which source the run would use is a stage-3 registration matter).

Missing months and gaps, from the catalog alone: `missing` = months between the first and last observation (inclusive)
minus the months with an observation. This count is exact. The LONGEST gap is exact only when `missing` is 0 (then it is
0); otherwise the catalog cannot say how the missing months are spread, and the job prints the upper bound `<=missing`.
An exact longest gap needs the observation dates, which are only in the tables; section 8 says why this stage does
not measure it.

## 4. How identity is confirmed without values

Bloomberg row, identity `confirmed` when all hold:
- the catalog row's ticker equals the expected ticker exactly and the field is `PX_LAST`;
- the catalog row's label (row 2 of the workbook block, written by the request builder) equals the registered label in
  `untouched_markets.csv` (support rows: the label in `docs/data_requests/bloomberg_v5/bloomberg_v5_tickers.csv`),
  compared after trimming spaces and ignoring case. This catches shifted or mislabelled blocks. (Checked on the request
  templates before the run: the 360 registered labels equal the row-2 labels of the templates of files 1-7 and of the
  re-pull / visit templates R2-R7, R9, R10 that carry held-back tickers; 0 differences.);
- the registered label carries no `?` (a `?` marks a ticker the request builder guessed; Bloomberg returned data for that
  code, but nothing in the workbook says that the code is the instrument named). Such rows get identity `guess`;
- status is `ok` and `copy_group` is empty;
- for a set-aside row, the catalog's `untouched` flag is 1 (otherwise identity `flag missing`, and the job prints a
  SEAL WARNING: that series would be visible to ordinary jobs).

LSEG row, identity `confirmed` when the catalog's (fn, code, field, per) equal the expected ones (code compared without
`< >` and spaces, upper case), status is `ok`, the row is not in a copy group and not `wrong-series`, and the code is not
marked as a guess in the job's candidate table. LSEG catalogs hold no series name for these functions, so LSEG identity
rests on the instrument code. The codes used for the set-aside markets are standard RIC / Datastream constructions that
were pulled with labels in L1a, L8, L10, L14 and L16; the China CPI code `CHCONPRCF` is the one marked `guess` (Datastream
country code CH assumed to be China).

The copy check. Both readers flag pasted copies (one series pasted under many tickers, the first-pull cut-off problem of
files 1 and 3) at BUILD time: `bbgdata` hashes each block's full value array (values rounded to 9 significant digits) and
marks every block of a group of 5 or more different tickers with identical arrays as `copy`; `lsegdata` does the same with
3 or more instruments. That check DOES read values, inside the reader, when the lock was built (Bloomberg lock v2 on
2026-11-13, LSEG lock v5 on 2026-11-27). Its only output is the status word `copy` and the group size in the catalog.
This job reads that flag and nothing else; it does not repeat or extend the comparison.

What identity checking without values cannot catch: a ticker that returns a different instrument with its own history
(the LSEG `wrong-series` cases were found by Datastream names and by comparing values with Bloomberg; nothing like that is
done here). The `guess` rows are therefore not counted as confirmed. Confirming them needs either a Bloomberg name pull
(one `NAME` field per ticker; needs a campus visit) or an LSEG replacement with a standard code (section 7).

## 5. Which rule each market can serve

The four rules of the book and the inputs they read in the engine (`gm/panel.py`, `gm/signals.py`, `gm/bloomberg.py`):

| class | trend | carry | value | economic trend |
|---|---|---|---|---|
| commodity | `return_index` | `front` and `far` | `n/a`: the book's Value holds no commodities (`gm/book.py` keeps Value for `fx_`, `bd_`, `eq_` only; SPEC_Value item 4) | `return_index`; the themes are global (US, DE, JP, GB), already read by the book |
| currency | `spot` and (`forward` or `local_rate_3m`) | `forward` or `local_rate_3m` | `spot` and `local_cpi` | `spot`; themes need local CPI, NEER, rates, equity (free data) |
| bond | `yield_long` and `local_rate_3m` | `yield_long` and `local_rate_3m` | `yield_long` and `local_cpi` | `yield_long`; themes as for currencies |

Each cell gets one word; a rule takes the worst word of its inputs in this order:
- `no licensed`: a required input is not served by any licensed series and free data was not considered for it
  (commodity excess-return indexes, front and far curve points, bond 10-year yields). This is NOT "cannot be run": free
  sources that might exist were not checked (month-end EM 10-year yields on stooq; Yahoo front futures for cocoa, lean
  hogs, feeder cattle, KC wheat, soybean meal, soybean oil). The job prints them in a `NOTE` line;
- `guess`: the input would be served, but only by a ticker or code that the request builder guessed (`?`); identity is
  not confirmed, so it does not count (confirmation = a name field on the next Bloomberg visit or an LSEG name probe);
- `open`: every licensed-only input is served, but an input that free data might supply is not (local 3-month rates and
  local CPI from OECD; currency spot, which the book itself reads from Yahoo / stooq / FRED H10; the economic-trend themes).
  `open` means "not decided by this stage"; it is not a pass;
- `new code`: served only through currency forwards. The engine's FX return is spot plus the local 3-month rate
  differential and its carry is that differential (`gm/panel.py`, `gm/signals.py`); it never reads forwards. Using them
  is new code and a stage-3 decision;
- `yes`: every required input is served by a licensed series with confirmed identity (section 3);
- `n/a`: the rule holds no such market (commodity Value).

For currencies, `spot` failing gives `open`, not `no licensed`, because the book's own FX returns come from free daily
sources. Economic trend is `open` for every currency and bond whose set-aside series pass, because its themes come from
free data. The four LME metals' MARKET lines note that carry as cash vs 3-month is possible only if registered in stage 3.

## 6. What this stage does NOT do

- It reads no value, prints no value and computes nothing from values: no return, level, yield, spread, correlation, mean,
  volatility, jump, stale-run or gap-by-date test on the set-aside series.
- It opens no table, no workbook, no `Panel`; the held-back flag (`allow_untouched=False`) and the 2011+ seal
  (`HOLDOUT_KEY_SHA256 = None`) stay as they are; no key is set, no reader is changed.
- It does not check free data (Yahoo, stooq, FRED, OECD, BIS). Inputs that only free data could supply stay `open`.
  Checking them is a separate, metadata-only step if the user wants it (it would read public files, not the set-aside
  licensed series, but the free FX spot files of the 15 currencies are set-aside markets too and would need the same
  dates-and-counts-only treatment).
- It sets no pass mark for stage 2 or 3, makes no power calculation, chooses no source among passing candidates, writes
  nothing about expected results, and changes nothing in `gm/`, the readers, the locks or any workflow.
- It builds no LSEG file. The user has no LSEG access now; the replacement list only waits (section 7).

## 7. LSEG replacements (waiting list)

The job prints one `REPLACE` line per market and gating input kind that no candidate serves, naming the Bloomberg
candidates and their status words, the LSEG candidates already in the catalog and their status words, and the LSEG codes
proposed for a later pull. The proposals written into the job before it runs:
- bond 10-year yields (no EM yield was ever pulled on LSEG): Workspace RICs `KR10YT=RR`, `CN10YT=RR`, `IN10YT=RR`,
  `ID10YT=RR`, `TH10YT=RR`, `MY10YT=RR`, `TW10YT=RR`, `PH10YT=RR`, `BR10YT=RR`, `MX10YT=RR`, `CO10YT=RR`, `CL10YT=RR`,
  `PE10YT=RR`, `ZA10YT=RR`, `PL10YT=RR`, `HU10YT=RR`, `CZ10YT=RR`, `TR10YT=RR`, `RU10YT=RR` (all GUESSES: they need a probe
  that returns their names before any use);
- rouble: `RUB=`, `RUB1M=`, `RUB3M=` (not pulled; guesses);
- every other gap: the LSEG candidates of the job's table that came back not `ok` are named, with no new proposal.

Two conditions before any such file is built, both outside this stage:
1. `tools/lseg/lseg_untouched.csv` has NO pattern for EM government yields or for RUB codes. A pull of those codes would
   land as ordinary, visible series. The patterns must be added first (this changes the LSEG lock's config hash, so it is
   a registered change with its own entry).
2. The user rule of 2026-11-26 applies: small files (at most about 360 monthly series per file, one sheet per market).

The exact list of series to refresh is the set of `REPLACE` lines of the job's report, after the lead has read it.

## 8. The seal (and the presence pass that was removed)

The job works on the catalogs only. No value array of any series is loaded into memory by this job, the 2011+ seal
(`HOLDOUT_KEY_SHA256 = None`) and the held-back flag (`allow_untouched=False`) are untouched, and no reader is imported.

The readers cannot give the DATES of individual observations of a held-back series without loading its column (in
`bbgdata` the dates are the non-empty cells of the design / sealed tables, which `Panel` hides for held-back columns; in
`lsegdata` they are rows of the long tables). The catalog already holds what the build counted (first, last, counts by
era); that is the metadata-only path. So gaps stay as upper bounds (`<=N`) unless no month is missing.

Version 1 contained an optional "presence pass" (an environment switch that would have loaded the design tables to take
their has-an-observation mask). After the check (M4) it is REMOVED from version 2: there is no code path, switch or
environment variable that can load a table. Exact gaps, if ever wanted, would be a separate job with its own approval.

## 9. Output format (what the report holds)

First line `=== b3_datacheck_v2 ===` (only when the check is complete; otherwise the single NOT COMPLETE / JOB ERROR line).

`META |` lines: job version and sha256, Python version, reader versions (read as text), the 120-month rule, lock ids
(recomputed, LOCK file, registered) and verdicts, catalog hash checks and row counts, sha256 of `untouched_markets.csv`
and whether it matches the manifest; later `seal_warning` lines (section 12), `sealed_access_log | unchanged` and the
guard counts (opens, distinct files, refused).

`MARKETS |` lines: the number of markets per class and whether the list equals the design list.

`FARPOINT |` lines (M2): per commodity root, the far generic of file 1 `Curves`, of file 5 `ComCurve` and of LSEG.

`ROW |` lines, one per market x input kind x candidate, columns:
`market | class | kind | role | source | where | code | field | per | status | first | last | months | to_2010 |
from_2011 | missing | longest_gap | identity | enough | note`
(`where` = `<file digit>/<sheet>` for Bloomberg, `<L file>/<function>` for LSEG; `first`, `last` as YYYY-MM; counts as
integers; daily rows show days in the note and `-` in the month columns and in `enough`; a row whose counts do not fit
its own dates (months beyond first-last, design months beyond the design span, later months beyond the later span,
negative missing) shows `-` for every count and the note `counts inconsistent: not printed`, enough = no).

`MARKET |` lines, one per market: `market | class | trend | carry | value | econ | served / not served gating kinds`.

`NOTE |` lines: the meaning of the words, and the free sources not checked.

`REPLACE |` lines (section 7: each tried candidate as `code status/identity/months`) and `SUPPORT |` lines (support
inputs per country).

`EXTRA |` lines: Bloomberg rows flagged held back outside the registered tickers (names only if they have the shape of a
ticker / field / sheet, else `[withheld]`), and two LSEG lists: codes of the 45 markets that are not candidates, and
held-back codes of other markets.

`TOTAL |` lines: rows by status and identity; markets by class, rule and word.

Last lines: `SELF-CHECK PASS` (or `SELF-CHECK FAIL`, in which case NO table is printed) and `=== END ===`.

## 10. Self-check

The report is assembled in memory before anything is printed. Every cell must be a Python `int` (not `bool`, not a
float, numpy integers converted) or a `str`; a `float`, a numpy float, a `Decimal` or any other type stops the
printing. Every `str` cell is scanned and refused when it looks like a number: `1.5`, `1,5`, `.5`, `-.75`, `5.`,
`1 234`, `1e5`, `1e+16`, `nan`, `inf`, `Infinity`, and decimals written with a middle dot or an Arabic decimal sign;
`YYYY-MM` dates pass. META lines take only fixed keys; each token of a META value must be a 64-hex hash, a version string
(version keys only) or text that passes the same scan. Strings that come from a catalog (Bloomberg `source`, LSEG `file`,
the names in EXTRA lines) are printed only if they have the expected shape (`first` / `R<n>`, `L<n>[a-z]`, a ticker with
a letter before its market key, a field name, a sheet name, an LSEG code with a letter), else as `[withheld]`. If any cell is
refused, the job prints only `SELF-CHECK FAIL` with the line kind and position of the first refused cell (never the
cell), and no table. The test `tests/b3_datacheck_smoke.py` plants such attempts and checks they are refused.

## 11. After the run

The FULL report stays on the PC (`local\results\b3_datacheck_v2.txt`) and in private notes (the lead's decision of
2026-12-21, check item S6). The public repo gets only a summary written by the lead: market names, rule words, counts of
months per input kind, and the replacement list by market and input, plus the sha256 of the full report under "Record"
below; that locks the stage-1 table. The summary then goes to the user with plain words. Stage 2 waits for her yes.

## 12. Seal gaps found by the check (reported, not changed)

Korea's government bond futures are in both locks WITHOUT the held-back flag (Bloomberg `KE1 Comdty`, `KAA1 Comdty` in
file 3 `RatesFutExtra`; LSEG `HP:KTBc1`, `HP:10TBc1`), and `tools/lseg/lseg_untouched.csv` has no pattern for RUB codes
or EM 10-year yield RICs. This stage changes no list, lock or reader (that changes locked data and needs a referee and
the user's yes). Version 2 prints them as `seal_warning` lines by code (names and words only) and, when
`lib\lseg_untouched.csv` is present, says for each probe code (`RUB=`, `RUB3M=`, `KR10YT=RR`, `ZA10YT=RR`, `KTBC1`,
`10TBC1`) whether a pattern covers it. Facts and the exact lines a registered change would add:
`docs/research/b3/SEAL_GAP_KOREA_2026-12-21.md`.

## Amendments made while building the job (2026-12-21, before any run)

- LME 3-month points (`DS:L..3MTH`) are info kind `far_3m`, not `far` (a 3-month point is not the about-12-month point
  the engine's commodity carry uses; counting it would decide a stage-3 question here).
- Two presence columns were added to the `ROW` line (always `-` in the default catalog mode); `where` names the file;
  `REPLACE` shows the months of each tried candidate; the guard line shows opens and distinct files.
- The registered list has 360 rows (the first draft said 361, counting the header).

## Amendments after the check (2026-12-21, version 2, before any run)

Check: `docs/research/b3/CHECK_B3_DATACHECK_V1.md` (APPROVED WITH CORRECTIONS). Job `b3_datacheck_v2.py`
(VERSION `b3_datacheck-2.0.0`); test `tests/b3_datacheck_smoke.py` now tests version 2 with one case per item.

| item | what changed | where | test |
|---|---|---|---|
| M1 commodity Value | `RULES["commodity"]["value"] = None` -> word `n/a`, counted apart in TOTAL | s5 | M1a, M1b |
| M2 far point | `far` only for the registered ~12m generic per root (`FAR_CURVES`, `FAR_COMCURVE`); ComCurve generic 12 of the six non-monthly roots = `far_long` (info); `FARPOINT` line per root. Checked by the builder against `build_bloomberg.py` ALT (file 1 "~12m") and `build_bloomberg_v5.py` COM_CURVE (file 5 = generics 2-12): CC6 LH7 FC6 KW6 SM8 BO8 LA13 LX13 LN13 LL13 QS13 in file 1; the same six and LA12 LX12 LN12 LL12 QS12 in file 5 | s2 | M2a-M2f (planted cocoa case) |
| M3 fail closed | `load_side` / `_check` raise `Incomplete(<constant name>, <exception type>)`; `produce` prints ONE line `DATA CHECK NOT COMPLETE \| <input> \| <type>`; guard stop the same with `guard`; any other error `JOB ERROR \| <type>`, exit 1; nothing from file contents | s1 | M3 (7 cases in process, 1 in runner form, 1 JOB ERROR) |
| M4 presence pass | removed: no `presence`, no `read_pickle`, no table path, no `B3_PRESENCE`; an inherited `B3_PRESENCE` changes nothing | s8 | M4a, M4b |
| S1 free text | `source`, LSEG `file`, EXTRA names printed only with the expected shape, else `[withheld]`; wider decimal scan; META tokens scanned | s10 | S1a, S1b, T3a (17 cell variants), T3b-T3d |
| S2 count bounds | months beyond the first-last span, design / later counts beyond their spans, negative or non-digit counts -> `counts inconsistent: not printed`, enough = no (monthly and daily rows) | s9 | S2 |
| S3 forwards | forward-only route = `new code` (the engine reads local 3-month rates) | s5 | S3a, S3b |
| S4 words | `no licensed` instead of `no`; `guess` for inputs served only by a guessed ticker; NOTE lines with the meaning of the words and the free sources not checked | s5 | S4a-S4d |
| S5 seal gaps | `seal_warning` lines by code for KE1, KAA1, KTBc1, 10TBc1 (and LKTBc1), RUB / EM-yield LSEG codes without the flag, and the pattern check; note `SEAL_GAP_KOREA_2026-12-21.md`; no list, lock or reader changed | s12 | S5a-S5c |
| S6 report location | full report private (PC + private notes), public summary + sha256 only (lead's decision) | s11 | - |
| S7 versions | reader versions read as text from `lib\*.py`; no import of pandas, numpy, bbgdata or lsegdata | s1 | T6a (pandas / numpy blocked), S7a, S7b |
| S8 guard wording | the guard replaces `builtins.open` and `io.open`; what is and is not covered | s1 | T4f, T4g |
| S9 EXTRA LSEG | two lines: codes of the 45 markets that are not candidates; held-back codes of other markets | s9 | S9 |

## Record

(empty until the job has run)
