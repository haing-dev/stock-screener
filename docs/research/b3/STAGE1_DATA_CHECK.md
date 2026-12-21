# B3 stage 1: data check of the 45 set-aside markets (design, written before the job)

Status: DESIGN, written 2026-12-21 before the job `tools/bbgq/jobs/b3_datacheck_v1.py` was written or run.
Approval: the user approved starting the data check (stage 1) on 2026-12-20. The power check (stage 2) and the one run
(stage 3) are NOT approved. Source of the plan: `docs/research/ROBUSTNESS_UPGRADE_DRAFT_2026-11-30.md` section B3.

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

It never opens: the pulled workbooks, `work\bbg\design\*`, `work\bbg\sealed\*`, `work\lseg\design\*`, `work\lseg\sealed\*`,
`replaced_first.pkl`, `calendar*.pkl`, any live store. It never creates a `bbgdata.Panel` or `lsegdata.Panel` (the only
objects that load values). It writes no file: everything goes to standard output, which the runner saves as
`local\results\b3_datacheck_v1.txt`. A guard inside the job replaces `open` and `pandas.read_pickle` while it runs:
any attempt to open a path inside a `sealed` folder, a `design` folder or a workbook, or to open anything for writing,
stops the job (section 8).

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
| commodity | `far` (about 12 months out) | file 1 `Curves` `CC6 LH7 FC6 KW6 SM8 BO8 LA13 LX13 LN13 LL13 QS13`, file 5 `ComCurve` `<root>12` | `HP:CCc6 LHc6 FCc6 KWc6 SMc8 BOc8 LGOc12` (LME `DS:L..3MTH` is a 3-month point: reported as info kind `far_3m`, NOT counted as `far`) |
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
An exact longest gap needs the observation dates, which are only in the tables; section 8 describes the optional path.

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
| commodity | `return_index` | `front` and `far` | `return_index` (5-year reversal) | `return_index`; the themes are global (US, DE, JP, GB), already read by the book |
| currency | `spot` and (`forward` or `local_rate_3m`) | `forward` or `local_rate_3m` | `spot` and `local_cpi` | `spot`; themes need local CPI, NEER, rates, equity (free data) |
| bond | `yield_long` and `local_rate_3m` | `yield_long` and `local_rate_3m` | `yield_long` and `local_cpi` | `yield_long`; themes as for currencies |

Each cell gets one word:
- `yes`: every required input is served by a licensed candidate (section 3);
- `no`: a required input that only licensed data can supply is not served (commodity excess-return indexes, front and
  far curve points, bond 10-year yields; a missing currency forward alone never gives `no`, because a local 3-month rate
  from free data could replace it);
- `open`: every licensed-only input is served, but an input that free data might supply is not (local 3-month rates and
  local CPI from OECD; currency spot, which the book itself reads from Yahoo / stooq / FRED H.10; the economic-trend themes).
  `open` means "not decided by this stage"; it is not a pass.

For currencies, `spot` failing gives `open`, not `no`, because the book's own FX returns come from free daily sources.
Economic trend is `open` for every currency and bond whose set-aside series pass, because its themes come from free data.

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

## 8. The seal and the optional presence pass

Default (`B3_PRESENCE` unset or `off`): catalog only, as above. No value array is loaded into memory by this job.

The readers cannot give the DATES of individual observations of a held-back series without loading its column: in
`bbgdata` the dates of a series are its non-empty cells in the design / sealed tables, and `Panel` hides held-back columns
unless `allow_untouched=True`; in `lsegdata` they are rows of the long tables. The catalog already holds what the build
counted (first, last, counts by era). That is the smallest metadata-only path, and it is the default.

Optional presence pass (`B3_PRESENCE=design`, NOT used unless the independent checker and the lead decide so in writing):
the job would load `work\bbg\design\monthly.pkl`, `work\bbg\design\daily.pkl` and `work\lseg\design\long.pkl` with
`pandas.read_pickle` (bypassing `Panel`), keep for the needed columns only the boolean "has an observation" mask (LSEG:
the `sid` and `key` columns; the `value` column is dropped at once), delete the frame, and print per row the exact months
with an observation up to 2010-12 and the exact longest gap up to 2010-12. Sealed tables stay closed in both modes, so gaps
after 2010-12 are never measured exactly. Because the pass loads held-back value arrays into memory (even if only to take
their non-empty mask), it is off by default.

## 9. Output format (what the report holds)

Header lines (`META |`): job version and sha256, Python version, reader versions, mode, lock ids (recomputed, file,
registered) and verdicts, catalog hash checks, row counts of each catalog, sha256 of `untouched_markets.csv` and whether it
matches the manifest, the 120-month rule, sealed_access.log size before and after (unchanged expected).

`ROW |` lines, one per market x input kind x candidate, columns:
`market | class | kind | role | source | where | code | field | per | status | first | last | months | to_2010 |
from_2011 | missing | longest_gap | design_months_exact | design_gap_exact | identity | enough | note`
(`where` = `<file digit>/<sheet>` for Bloomberg, `<L file>/<function>` for LSEG; `first`, `last` as YYYY-MM; counts as
integers; the two `design_..._exact` columns are `-` unless the optional presence pass ran; daily rows show days in the
note and `-` in the month columns and in `enough`).

`MARKET |` lines, one per market: `market | class | trend | carry | value | econ | served kinds | open or missing kinds`.

`REPLACE |` lines (section 7: each tried candidate as `code status/identity/months`) and `SUPPORT |` lines (support
inputs per country).

`EXTRA |` lines: catalog rows flagged held back that are not in the expected list (names and counts only).

`TOTAL |` lines: rows by status and identity; markets by class and rule word (`yes` / `open` / `no`).

`META | guard` (opens, distinct files, refused) and `META | sealed_access_log` close the header part.

Last lines: `SELF-CHECK PASS` (or `SELF-CHECK FAIL`, in which case NO table is printed) and `=== END ===`.

## 10. Self-check

The report is assembled in memory before anything is printed. Every cell must be a Python `int` (not `bool`, not a
float, numpy integers converted) or a `str`; a `float`, a numpy float, a `Decimal` or any other type stops the
printing. Every `str` cell is scanned: text that looks like a decimal number (`\d\.\d`) or scientific notation is refused.
Header lines take only values from a fixed list of keys (version strings, hex hashes, paths, counts). If any cell is
refused, the job prints only `SELF-CHECK FAIL` with the line kind and position of the first refused cell (never the
cell), and no table. The test `tests/b3_datacheck_smoke.py` plants such attempts and checks they are refused.

## 11. After the run

The lead reads the report (names, dates, counts, words only), commits it as `docs/research/b3/STAGE1_REPORT_v1.txt`, and
records its sha256 under "Record" below; that locks the stage-1 table. The table then goes to the user with a plain
summary. Stage 2 waits for her yes.

## Amendments made while building the job (2026-12-21, before any run)

- LME 3-month points (`DS:L..3MTH`) are info kind `far_3m`, not `far` (a 3-month point is not the about-12-month point
  the engine's commodity carry uses; counting it would decide a stage-3 question here).
- Two presence columns were added to the `ROW` line (always `-` in the default catalog mode); `where` names the file;
  `REPLACE` shows the months of each tried candidate; the guard line shows opens and distinct files.
- The registered list has 360 rows (the first draft said 361, counting the header).

## Record

(empty until the job has run)
