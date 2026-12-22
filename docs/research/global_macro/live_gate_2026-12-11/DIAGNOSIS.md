# The strategy record's positions gate failed on 2026-12-11: what happened and why

Written by the session lead on 2026-12-11. Evidence in this folder: status_run_48742124858.md (the failed run's own
status), diag_run_48746225542.md (read-only diagnostic on freshly fetched data, 40 minutes later),
gate_on_frozen_inputs.txt (the same code on the frozen inputs).

## What happened

- GitHub started this repository's scheduled jobs 12 to 17 hours late on 10 and 11 December, so the monthly run due
  2026-12-10 22:17 UTC had not started ten hours later. It was started by hand (run 48742124858, gm_live-2.3.0: the
  first run with the UK fallback code and the shadow line 'risk').
- Result: "FAIL - nothing written". Positions x volatility 2024-01..2026-09 against the frozen record: book and Trend
  18 of 1,551 market-months over the 0.002 tolerance (largest 0.0161); Carry, Value, Economic trend pass. The latest
  complete month fell back from 2026-11 to 2026-10. No decision was recorded. The returns ledger took rows that say so:
  2026-10 book, BASE and Trend restated as "held, not verified", the line 'risk' added for 2026-10 as "before the
  rules were written", and cash / S&P 500 for 2026-10 restated (Kenneth French's file now has October's Treasury-bill
  return, 0.36%, which replaces the stand-in 0.3375%). The site shows these flags; November's rows and the latest
  decision on file are unchanged.

## It is the data, not the code

- The same code (engine part of gm_live-2.3.0, UK fallback active, no risk line) on the frozen inputs (the cached store
  of tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt) matches the frozen record exactly: largest difference 0.0000 in every
  rule, correlation 1.00000 (gate_on_frozen_inputs.txt).
- The run of 2026-12-07 (gm_live-2.1.0) passed with no cell over the tolerance (largest difference 0.0016); the weekly
  estimate of 2026-12-09 still decided at the end of 2026-11.

## Which data

The diagnostic (diag_run_48746225542.md) fetched the free data again 40 minutes after the failed run and compared cell by
cell:

- 47 cells over the tolerance (the failed run: 18), all in three markets: live cattle 17, coffee 12, cotton 18. Every
  other gated market matches (0 of 45 differ in any monthly return from 2011).
- The differences sit in six pairs of months: 2023-01/02, 2023-10/11, 2024-09/10, 2024-12/2025-01, 2025-06/07,
  2026-02/03. In these months one download has the futures' monthly price bars and the other has none (the panel then
  reads a return of zero): the frozen record has no bars there for cattle and coffee and has them for cotton; the
  download of 2026-12-11 08:37 UTC has them for cattle and coffee and lacks them for cotton.
- Two downloads 40 minutes apart disagree with each other (18 cells against 47; latest complete month 2026-10 against
  2026-11). November's bar was missing for cattle, coffee, gasoline, heating oil, soybeans and sugar on 2026-12-07; for
  cotton, gasoline, heating oil, soybeans and sugar in the diagnostic.
- Source: the monthly bars of the continuous front-month futures on Yahoo (symbols LE=F, KC=F, CT=F and the other
  "=F" symbols), files Y_<symbol>.csv. This is the known "missing monthly bars" fault (weakness-check item R18;
  gm_repairs_v2: filling the gaps moves the Sharpe ratio by less than 0.01) in a new form: the gaps come and go from
  one download to the next, including inside the frozen years.

## Why it matters

Every run downloads the whole price history again and recomputes the book from 1975. The gate then asks that the
history still gives the frozen record's positions. When the source serves different old bars, the gate stops the
record, as it should; but then whether a month is recorded depends on which answer the source gives that day, and the
live months themselves (October, November) change from run to run.

## The pattern behind it (found later the same day)

- The missing months are exactly the months that START ON A SUNDAY. In the frozen inputs 15 of the 16 front-futures
  files lack every such month (28 per file in 2011-01..2026-09; cotton lacks none); funds, currencies and stock indexes
  lack none after 2010 (referee's count, checks/REFEREE_D4_PRICE_STORE.md section 1). The file simply has no row for
  the month, so the month's return and the next month's are both booked as zero and the price move between the
  neighbouring months lands in no return (cattle, 2022-12 to 2023-02: +8.2%).
- The source's own answer was read directly (raw_run_48752230964.md, 09:15 UTC): no bar at all for those months, for
  cattle, coffee and cotton alike, three times in a row. At 08:37 UTC the same morning cattle and coffee had the bars
  and cotton did not. So the source's answer changes over hours; our download code drops nothing.
- November 2026 starts on a Sunday. That is why its price was missing for six commodities on 7 December and for a
  different five on 11 December, and why, without a fix, December's return of those markets would be lost as well.
- The daily price files of the same futures have every trading day; where both exist, the daily file's last close of a
  month equals the monthly bar exactly (3,234 of 3,234 months, referee's check).

## What was registered (gm/CHANGES.md, data entry D4; proposed by the session lead, corrected and approved by a referee; not in force until built, checked and dry-run)

Keep the monthly prices in an append-only store: the frozen inputs for every month up to 2026-09 (gaps included, so
the frozen record still holds exactly), and for each later month one value, stored once the month is settled: for the
16 front futures the last daily close of the month (the monthly bar only if the daily file cannot be used), for the
other 62 files the monthly bar. A run reads the store first and the fresh download only for months the store does
not yet have. Old months can then no longer change under the record, and the Sunday months no longer lose returns
from October 2026 on. The October and November 2026 figures will be restated once when the store first runs.
Filling the old gaps as well was tested by the referee and rejected: it breaks the match with the frozen record (52
cells) and would re-base a test that has been spent.

## What was built, checked and switched on (2026-12-12)

- Built by an Opus builder (f9f90fd, corrections 645a9c3): tools/gm_live/store.py, the `--store` switch in record.py and
  week.py, tests/gm_store_smoke.py (T1-T12), the store branch gm-price-store (seed 0c0cfe8: 78 files, 24,182 rows).
- Two dry runs on GitHub that write nothing (48948650148 and, on the corrected code, 48963177049): the same 156 prices
  both times although the downloads differed; the continuity check passed with no cell over the limit, while the old
  method failed it on the same downloads (18 cells).
- Independent code check and recheck (docs/research/weakness_check/checks/CHECK_D4_CODE.md): approved; one required
  fix (a failed check must record nothing instead of ending in an error) and one workflow line, both applied.
- Switched on in commit 1f78322 after the full test suite passed on that exact commit. First real run 48972661428:
  PASS; 156 prices stored (store 0c0cfe8 -> 624f2ac, nothing changed or removed); record appended (returns 31 -> 42
  rows, positions of November restated, old rows kept); site rebuilt. Files: d4_first_run_48972661428/.
- On the record, book: October -2.35% (7 December), -2.44% held (the failed run of 11 December), now -2.36% official.
  November -0.03% held (7 December, six commodities without a price), now +1.08% official.

## A second fault, seen in the first run (not the price store; fixed by data entry D5, in force since 2026-12-13)

November moved by more than the commodity prices explain: on the same downloads the price store changes November by
+0.29 point (+0.79% -> +1.08%); the other +0.8 point is the difference between the downloads of 7 and 12 December.
Main cause, shown by the read-only run 48975093918 (fx_run_48975093918.md; Carry and Value, which hold no commodity,
moved by +0.57 and +0.49 point): the Fed's daily exchange-rate file is the first source for currencies, and in
the downloads of 3 and 7 December it ended on 23 November. The reader takes the last observation dated in a month as
the month's end, so November's currency returns (and those of the currency-hedged stock markets) were closed a week
early and written down as official, with no flag. For five currencies the return recorded on 7 December equals the
return to the 23 November rate within 0.01 point (Brazilian real -8.54% on 7 December, -1.75% to 30 November). The run
of the 10th is there to catch late data; it failed this month for the first reason.

## What was registered, built, checked and switched on for it (data entry D5, 2026-12-12 and 13)

- Registered before any code (gm/CHANGES.md first entry, 004a471; proposed by the session lead, corrected and approved
  by a referee, docs/research/weakness_check/checks/REFEREE_D5_DAILY_SOURCES.md): a month counts as verified only when
  every daily series the engine reads holds a date on or after the next month's first NYSE day (the lines are paid
  from the day after the month-end, so the month-end price and the next day's price are both needed). Until then each
  line that held a market of a late series is "held, not verified", with the series named. Labels only: no return,
  position or stored price changes; a futures month taken from a daily file enters the price store only when that
  file is complete. The referee added two cases of the same fault: the next-day price missing (the engine then used
  the month-end price without saying so) and a failed download that leaves an older saved copy in place.
- Built 5977709 (tools/gm_live/sources.py; switch `--d5` in record.py; tests/gm_sources_smoke.py). Independent code
  check 6e23bf1: approved with corrections (the report printed the old count of rule changes; the health note said
  "recorded as held" when nothing was held; two tests missing) -> 15cdc93. Recheck b1b7954: two small points (the
  note's wording after a failed positions check; one more missing test) -> 3ca4f80. Second recheck 511969f: approved,
  nothing left to fix. Report: docs/research/weakness_check/checks/CHECK_D5_CODE.md.
- Rehearsal on GitHub, run 49045493862 (d5_dry_run_49045493862/; it writes nothing): PASS. All 63 live daily series
  are complete for October 2026 (needs data dated 2 November or later) and November 2026 (needs 1 December); the 16
  energy-agency files are registered as ended (5 April 2024). No label and no number changes; nothing to store. An
  earlier rehearsal on the first build (d5_dry_run_49008003255_preview/) gave the same report.
- Switched on f92b9a4 (2026-12-13): the monthly workflow runs with `--store --d5` (three identical copies of
  gm_live.yml; the weekly estimate is unchanged; the schedule is unchanged). Full test suite on that tree: all
  passed, 1,270 checks. Count of rule changes after a result: 12.
- First real run under the rule, 49047378061 (started by hand, 2026-12-13 01:00 UTC; d5_first_run_49047378061/):
  PASS. Every live series complete for October and November 2026; no result added, restated or relabelled; the
  price store unchanged (624f2ac); the record branch gained only the run's report folder (e67c6c9). December 2026
  is the first month the rule can hold.
- What it means for the calendar (fed_calendar_count.py, a count on the Fed's usual Monday release, not a test): the
  run of the 4th will usually leave the month "held, not verified" and the run of the 10th will usually make it
  official (the 10th is enough in 48 to 59 of the next 60 months; a run on the 13th in all 60). December 2026 cannot
  be verified by the runs of 4 and 10 January: the first NYSE day of January is the 4th and the Fed's rates for that
  week appear on 11 January. A run on or after 12 January verifies it, otherwise the run of 4 February.

## In plain terms

The check that protects the record did its job: it noticed that the free price source had changed three commodities'
old monthly prices and refused to record anything. Nothing is wrong with the rules or the new code. The weak point is
that the system re-reads all price history from a free source that does not always give the same answer twice. The
fix is to keep our own copy of the prices we have already used and only add new months to it. That copy is now in
use and the record is running again. Its first run also showed a second, separate weak point: the exchange rates
arrive a few days late, and the system had been closing the month on the last rate it happened to have. That is
fixed as well: a month's result now stays marked "held, not verified" until every daily source has passed the
first trading day of the next month, and only then becomes official. The rule changes labels, never numbers.

## The gate's thin margin (0.0016 against 0.002): cause found 2026-12-21, no change made

Read-only run 50724744869 (workflow gm_live_diag.yml, mode `econ`; tools/gm_live_diag/econ.py; output
econ_run_50724744869.md and its fetch log in this folder). Facts:
- The whole gap between today's downloads and the saved inputs comes from ONE source: the 15 BIS effective exchange
  rate files (NB..BIS). Their 2026-08 and 2026-09 months were not published when the record was exported and are now.
  The trade reading of Economic trend uses them with a one-month lag, so only the positions of 2026-09, the last month
  of the gate window, move: book largest 0.0016 (yen, Norwegian krone), ten cells over 0.0005, nine of them in 2026-09;
  three sign changes (Australian 10-year and 2-year, krone). Putting the 15 files back removes the gap; no other file
  moves a cell, including the ones whose history was revised (OECD leading indicators: not read by any switched-on
  theme; French factors; World Bank prices; EIA; daily files).
- Revisions of old months contribute nothing today. BIS revised three countries' 2026-06/07 values by about 1 part in
  10,000.
- The gate window ends at 2026-09, so months that arrive from now on cannot widen the gap. Only a revision of months
  up to about 2026-08 in a series a theme reads could.
- Correction of an earlier line of this file and of CLAUDE.md: in the cloud the saved inputs do not give 0.0000 but
  0.0006 for the book (trend 0.0004, carry 0.0002, value 0.0003, econ 0.0002 with 18 sign differences in its risk
  reading). The cloud has no licensed MSCI file, so 14 stock markets come from country funds; the 0.0000 was measured
  where that file was present. This floor stays whatever is pinned.

Decision (lead, 2026-12-22): NO new data entry now. An append-only copy of the BIS files that keeps the months
already published would freeze the gap where it is (0.0016), not remove it, and it would add one more rule change
after a result; the gap cannot grow from new months, and revisions have moved nothing. Trigger for registering a store
for these 15 files (0.1 MB; referee first): a monthly run or dry run whose gate shows a largest difference above
0.0018, or a FAIL traced to these files. The monthly status prints the largest difference each run.

In plain terms: the small mismatch in the monthly check comes from one free source whose August and September figures
came out after the record was made. It touches one month only and cannot get bigger as new months arrive. Nothing was
changed; if that source ever rewrites its old figures enough to matter, we keep our own copy of it, as we do for prices.
