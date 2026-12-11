# Referee review: data entry D4 (append-only store for the Yahoo monthly prices)

Referee: a separate agent that did not propose D4 (TESTING_PROTOCOL 7.14 item 6 (b), (c)). Written 2026-12-11. Read:
gm/CHANGES.md (D4 as proposed; strategy-record entry items 1-11 and A1-A9; risk entry; D2 entries),
TESTING_PROTOCOL 7.14, docs/research/global_macro/live_gate_2026-12-11/ (all four files), tools/gm_live/live.py,
record.py, week.py, tools/bbgq/lib/repairs2.py, gm/panel.py, macro/fetch.py yahoo(), macro/fetch_research.py,
.github/workflows/gm_live.yml, the frozen inputs (cache/macro/raw, manifest tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt),
and the coordinator's later note (futures miss the months that start on a Sunday). My own scripts and outputs are in
my scratch folder only; nothing in the repo was changed except this file.

## Verdict: APPROVED WITH CORRECTIONS

The idea is right and the frozen-input part is exact. But the entry as proposed would freeze the wrong thing for the
live months: Yahoo's monthly futures bars miss every month that starts on a Sunday, so November 2026 (a Sunday month)
would stay missing for most of the 16 futures and cost them their November AND December returns, and "first value
wins" without a timing rule could store a bar taken during the month's last trading session for good. The corrected
entry takes the month-end price of the 16 front futures from their daily files (identical to the monthly bar in
every one of 3,234 months where both exist), adds a "settled month" timing rule, an invariant that every price behind
an official row is stored, a push order, and makes the weekly estimate read the store. With that, register it. The
full text to register is at the end.

## 1. Facts checked (my own numbers)

(a) Where the failure is.
- The diagnostic (run 48746225542) shows 3 of 48 gated markets differing in any monthly return 2011-01..2026-09:
  cm_cattle, cm_coffee, cm_cotton, 54 months each; every over-tolerance cell (47) is in these three. Confirmed from
  the file. Carry, value, econ pass in both the failed run and the diagnostic (econ largest difference 0.0015).
- The frozen files: 15 of the 16 front-futures files miss EXACTLY the months that start on a Sunday, and only those
  (my count over each file's range up to 2026-09): CL, NG, HO, GC, SI, HG, ZC, ZW, ZS, SB, KC 46 of 46 Sunday months;
  LE, RB 45 of 45; BZ 33 of 33; PL 50 of 50 Sunday months plus 13 other months, all before 2010. CT=F misses none and
  holds all 46 Sunday months. 28 Sunday months per file fall in 2011-01..2026-09. The coordinator's note is right.
- No row of any day exists in those months (the futures files hold only rows dated the 1st, plus one last row): the
  day >= 20 rule in gm.panel._csv moves no bar; nothing is duplicated (0 duplicate months in all 78 files).
- Funds and stock indexes miss no month in their range. Currencies: BRL 18, CNY 7, NOK 6, SEK 6 missing months, all
  before 2011.
- Why a missing bar gives zero: gm.panel.ret is pct_change(fill_method=None), so a missing month m gives no return in
  m and in m+1; the commodity splice first(Bloomberg, EIA, ETF, front future, stooq) has nothing else for cattle,
  coffee, soybeans, sugar and cotton (Bloomberg is switched off, there are no stooq files, no ETF, no EIA file), and the
  engine books a market without a return as 0 (record.py item 4: "a market held without a return contributes 0").
  Example: Y_LE_F.csv 2022-12 154.825, 2023-01 missing, 2023-02 167.5: the +8.2% move is in no month.
- Something else odd, important for D4: the frozen download was made DURING 2026-10-30. Each frozen file ends with a
  bar dated 2026-10-01 that holds the 2026-10-29 close (GC=F 4031.40 = daily close of 10-29) and a last row dated
  2026-10-30 holding an intraday quote (GC=F 3908.30; daily file 3898.90), which the day >= 20 rule files under
  2026-11. So a monthly bar of an unfinished month lags a day, and a run on a month's last trading day reads intraday
  prices. The seed must stop at 2026-09 (it does), and appending needs a timing rule (correction M3).

(b) Size of the problem: 28 missing bars per front-futures file in the frozen holdout years, i.e. up to 56 lost
return months of 189 for each market that reads its front future in those years (cattle, coffee, soybeans, sugar;
cotton in another download). This is weakness R18; gm_repairs_v2 measured filling it: design / holdout Sharpe 1.439 /
0.3734 as run, 1.446 / 0.3781 filled. Next Sunday months: 2026-11, 2027-08, 2028-10, 2029-04, 2029-07.

(c) "The same code on the frozen inputs is exact": confirmed by my own run (engine part of record.engine_lines,
risk=False, gate of live.py): book, trend, carry, value, econ largest difference 0.0000, 0 cells over, correlation
1.00000, PASS.

(d) Monthly bar against the daily file: for the 12 front futures that have a daily file in the frozen inputs (BZ, GC,
SI, HG, PL, ZC, ZW, ZS, SB, KC, CT, LE), the monthly bar equals the last daily close of the same month EXACTLY in 3,234
of 3,234 months where both exist (largest relative difference 0.0). The frozen inputs have no daily file for CL, NG,
HO, RB; the live fetch does (macro/fetch_research.py DAILY lists all 16). For stock indexes the match is not exact
(^AXJO 84% within 0.5%, ^N225 98.8%): a daily cross-check is only safe for the futures.

(e) Round trip, all 78 files: a store built from the frozen files (months up to 2026-09), written back with dates on
the 1st and values as Python repr, read by gm.panel._csv(yahoo=True) gives the same value or the same gap in every
month up to 2026-09 in all 78 files; adding the later months from the same files through rule 4 (c) gives identical
series in all months, k = 1 for all 78.

(f) Gate through the store: on the frozen inputs with the 78 files replaced by store-only files (no month after
2026-09 at all), the positions gate gives largest difference 0.0000 in every rule, correlation 1.00000, PASS. So the
gate window depends only on months up to 2026-09: prices of new months can never move either gate.

(g) Filling the Sunday gaps of history from the daily files (alternative D): the gate FAILS (52 cells; section 8).

## 2. The alternatives and my choice

- (A) Do nothing, re-run until the source answers as before: rejected. The fault is systematic (every Sunday month),
  which futures are hit changes between downloads, and history flips with it; the record would depend on the day.
- (B) The proposal: right in its core (history up to 2026-09 = the frozen files; the store for later months). Two
  faults: for the futures it stores Yahoo's monthly bar, which is missing in every Sunday month (November 2026 now);
  it has no rule against storing an unfinished month's bar.
- (C) Only the 16 futures: the proven fault is futures only, but covering all 78 costs nothing for history (no
  re-scaling up to 2026-09) and makes the gate immune to any revision of Yahoo history in the other 62 (index,
  currency and fund histories do get revised). Keep 78.
- (D) Rebuild all history from the daily files and re-base the frozen record: rejected. It changes positions inside
  the gate window, so the gate against the frozen record fails by construction (my run on the frozen inputs with the
  12 futures' Sunday gaps filled from their daily files: FAIL, book and trend 52 cells over 0.002, section 8), it changes the
  spent holdout's numbers (1.446 / 0.3781 is already printed as a reported line), and under 7.14 it would be a change
  to locked data after its result exists: referee, old beside new and the user's yes, for a change that only
  re-describes a test already spent. Keep it as the reported R18 line.
- (E) Freeze every input: not now. The other inputs passed the gate in both runs (econ's 0.0015 is the tightest).
  If a later gate fails on another input, a new entry extends the store to it.
- (F) My choice = B corrected: all 78 files; history = frozen files; new months of the 16 front futures from the daily
  file's month-end close (bar as fallback); new months of the other 62 from the monthly bar re-scaled by k; a month is
  stored only once settled; every price behind an official row is stored; store pushed before the ledgers; the weekly
  estimate reads the store.

## 3. Attacks and results

1. Re-scaling 4 (c) for dividend-adjusted funds. Rebuilt(n) = fresh(n) x store(a) / fresh(a). The return from a to n
   is then fresh's own a-to-n total return, whatever dividends or splits went ex between the two download dates,
   because only ratios within one download are used and the store is on one scale (the frozen download's). Correct.
   If the anchor a is not the store's latest month L (fresh lacks L), the L-to-L+1 return is store(a->L) taken from
   the store and fresh(a->L+1) from fresh: fine as long as both agree on a->L; print the spread of store/fresh over
   the common months of the window (correction S2). If fresh(a) itself is a bad bar, the first new month's return is
   wrong: for the 62 non-futures no instability has been seen, and the settled-month rule keeps the anchor a past,
   finished month. For futures, currencies and indexes (not adjusted) k must be 1: futures no longer use k
   (correction M1); for currencies and indexes print |k - 1| > 1e-6 as a warning. Do NOT make a k mismatch block a
   symbol: the window only moves when months are appended, so a block could never clear.
2. Month mapping. Shown exact for all 78 files (fact e). Requires dates written as YYYY-MM-01 and values written so
   they read back to the same float (correction M5). The rebuilt file must be written where gm.panel.Y reads it:
   research/ first, then raw/ (Y_SPY.csv lives in raw/ in the frozen store, may be in research/ in a fresh one).
3. Unfinished month and the day >= 20 rule. A month's own bar lags a day during its last session, and a live row
   dated on or after the 20th is filed under the NEXT month (fact a). Neither may be stored: a month is stored only
   when settled = complete in the trading days, the first NYSE day after it is in the ^GSPC dates, and the run's UTC
   date is at least two calendar days after its last NYSE day (correction M3). The spurious next-month value is used
   in-process only (decision_month already skips the current month).
4. "First value wins" and a bad first bar. With the timing rule and the daily-close source for futures, the first
   value is a finished month-end price. The proposer's guard (bar more than 0.5% from the daily close -> not stored,
   month left open) is struck: it is superseded by taking the daily close for futures, and as written it could leave
   a month open for good if the bar stays stale. Months that can never close: for a future, only if both the daily
   close (under D3's conditions) and the bar are missing; it is then exactly today's case ("held without a return"),
   printed every run, and closes on the first later run that has a value.
5. Interplay with D3. As registered, D3 fills from 2026-12 only; November 2026 is a Sunday month, so a future missing
   November loses November and December (December's return needs November's price). The daily-close source for the
   futures covers 2026-10 and 2026-11 too. That moves D3's first month for these 16 symbols after the November rows
   were recorded: a rule change in sight of a result, counted (section 5). D3 stays as registered for every other
   symbol; a value D3 fills into a settled month of a PASS run is stored (otherwise an official row would rest on an
   unstored price).
6. Recorded months 2026-10 and 2026-11 (item 8). They get restated once by the first D4 run; old beside new must be
   printed per line for both months (correction M7).
7. Weekly estimate. week.py builds its own decision from the refreshed data; without the store it can decide from a
   different month or different positions than the monthly run (on 2026-12-09 it decided at 2026-11 while the
   2026-12-11 run fell back to 2026-10). It must read the store, rebuild the same way, never append (answer iv).
8. Append-only and a gate FAIL. On FAIL nothing is appended; the returns ledger still records "held, not verified"
   rows from unstored prices, which a later run may restate. That is acceptable because no row is official; the rule
   that protects the record is "every price of a settled month behind an OFFICIAL row is in the store after that run"
   (correction M4). The store must be pushed before the ledgers, and a failed store push stops the ledger push.
9. A symbol whose fresh file is missing: store months only; for a future the daily path still gives new months;
   named. A new symbol (a Y file not among the 78): read as fetched and named (adding a market is a separate rule
   change anyway).
10. The source later serves different values for stored months: ignored by design; item 7's per-symbol count makes
   it visible.
11. The 4th / 10th double run, and two runs at once: the second run reads what the first stored. gm_live.yml has a
   concurrency group; the store push must also check that the branch head is the one read at the start (else ERROR,
   nothing pushed).
12. Reproducibility. With the store commit read and written, the sha256 of every rebuilt file and every fresh Y and
   D file printed, every official row's Yahoo prices can be rebuilt from the frozen inputs plus the store. The other
   inputs are not kept (known limit, item 13 of the corrected text).
13. Is the fault in our fetch code? Partly unanswerable offline (the sandbox cannot reach Yahoo). What can be said:
   (i) the date code cannot cause it: macro/fetch.py yahoo() writes each bar's UTC date and the panel's day >= 20 rule
   would still file a Sunday-month bar dated 31 of the month before under the right month; no such row exists in any
   file; (ii) one download has all Sunday months for CT=F and none for the 15 others, and the set flips between
   downloads, which a deterministic parser cannot do by itself; (iii) BUT yahoo() takes the whole adjclose list when
   it exists and falls back to the quote close list only when the adjclose list is absent, then drops any bar whose
   value is null. If Yahoo returns a Sunday-month bar with a close but a null adjclose, our code throws away a usable
   price. A read-only diagnostic must settle this before switch-on (correction M9). Either way the corrected D4 no
   longer depends on the monthly futures bar.

## 4. The six questions

(i) Keep the frozen gaps up to 2026-09: YES. The Sunday finding makes the gaps systematic, not random, but does not
change the answer: the frozen record (and the spent holdout) was computed with them, the gate compares with that
record, and filling them re-bases a spent test (alternative D). Known consequence, to be written in the entry: the
live decisions keep reading the 2026-02 and 2026-03 gaps (no return in 2026-02, 03, 04 for the affected futures)
until they leave the 12-month signal window (decision 2027-03) and the volatility windows, exactly as the frozen book
would.

(ii) "First value wins": ACCEPTED, with the settled-month rule (M3) and the daily close as the source for the 16
futures (M1). The guard is STRUCK as written (superseded by M1).

(iii) Re-scaling 4 (c): ACCEPTED for the 62 non-futures, with the anchor defined as written and the prints of S2;
futures take no k.

(iv) Weekly estimate reads the store: YES, read-only, same rebuild; never appends.

(v) What could let the store differ from what a run used: unsettled months (M3), unstored D3 fills or daily closes
behind official rows (M4), store pushed after the ledgers or not at all (M4), rebuilt file written where the panel
does not read it or reformatted (M5), the weekly run deciding from different data (iv), a concurrent push (M4). All
closed by the corrections.

(vi) Scope: ALL 78 (history from the frozen files for all; new months: 16 futures from the daily close, 62 others
from the bar x k). The Sunday finding confirms the fault is in the futures, which the daily-close source fixes; the
other 62 are frozen for history at no cost.

Coordinator's four points: (1) no change to (i); (vi) stays all 78 with the futures handled differently; (2) yes,
the daily fill should cover the live months 2026-10 and 2026-11 for the 16 front futures, under D3's conditions
(match rate >= 95% within 0.5%, measured against the store's months up to 2026-09; last close on the month's last NYSE
day or one of the two before), and it IS a further rule change in sight of a result (the recorded 2026-11 rows):
counted, 11; (3) yes, the store takes the futures' month-end price from the daily file, as the primary source (not
only when the bar is absent), because the two are identical wherever both exist and the daily file has no Sunday
fault; "first value wins" then applies to that value, once the month is settled; (4) see attack 13: the date code is
not the cause; the list-level adjclose fallback might be; a diagnostic decides.

## 5. TESTING_PROTOCOL 7.14 item 6

- Deciding verdict, pass mark or locked data changed? NO. No verdict, label, threshold or gate tolerance changes; the
  frozen record and series.csv are untouched; the frozen inputs are used as they are (D4 makes them the only source
  of history, the opposite of changing them). The live rows of 2026-10 and 2026-11 are restated by the registered
  restatement rule (strategy record item 4), which is what it is for. So the user's yes is not required by the letter.
  Because recorded live figures move (2026-11 in particular), the user must be TOLD in the report, in plain words.
- Old beside new: item 7 meets it for the gate; it must also print, per line, the 2026-10 and 2026-11 returns under
  the old method (fresh downloads, D3 as registered) and under D4, and the same for every later month in which a
  future's price came from the daily close because its bar was missing (M7).
- Running count: the history is 5 at 7.14; +1 the 2026-12-03 addendum to "Site v4" item 5; +1 D3; +1 A1 (count 8,
  A8); +1 the risk entry's consequence 7b (count 9, risk entry). The D2 entries added none. So 9 before D4 is right;
  D4 makes 10 (made in sight of run 48742124858). The daily-close source for 2026-10 and 2026-11 moves D3's registered
  first month after the November rows were recorded: 11. Counting it separately is the cautious reading (A8 counted
  A1 although no live result existed).

## 6. Before switch-on and the first real run

Tests the builder must show (tests/run_tests.py ALL TESTS PASSED):
T1 seed round trip: all 78 files, every month up to 2026-09 equal value or equal gap (as fact e).
T2 gate on the frozen inputs read through the store: largest difference 0.0000 in every rule (as fact f).
T3 truncation: a store and rebuilt files made from inputs cut at a date leave every earlier stored value unchanged.
T4 append-only: invented fresh files with revised old values, extra old months, missing months, a dividend re-scale
   (k = 0.98), a split (k = 8), a missing file and a new symbol: no stored row changes or disappears; k printed.
T5 settled-month rule: runs dated on a month's last NYSE day, +1 and +2 calendar days: stored only at +2 with the
   next month's first NYSE day present; a monthly run does not decide from an unsettled month.
T6 Sunday month: future whose bar is missing and daily close present -> daily close stored, source "daily close";
   daily file failing D3's conditions -> bar; both missing -> open, printed, closes on a later run.
T7 invariant: after a PASS run every settled month's price behind an official row is in the store.
T8 push order: a failed store push leaves both ledgers unpushed (ERROR); a moved branch head stops the push.
T9 weekly: reads the store, writes nothing to it; its decision month and positions equal the monthly run's on the
   same inputs.
T10 reproduction: with D4 on and fresh files = frozen files, every panel cell and every line up to 2026-09 equals D4
   off.
Then: (1) the read-only diagnostic of M9 on the runner, result appended to the entry; (2) a dry run of the monthly
workflow on the runner that writes nothing (no ledger, no store push), printing everything listed below; (3) an
independent code check by an agent that neither proposed nor built it; only then the switch-on.
The first real run must print: store commit read and written; per symbol the months stored with their source
(daily close / monthly bar / daily close (D3)) and k where it is not 1; the positions gate on the fresh downloads
alone (reported) and on the rebuilt files (deciding); per symbol the count of months up to 2026-09 that the fresh
download reads differently from the store; per line the 2026-10 and 2026-11 returns old and new; months left open;
the running count 11.

## 7. Corrections

MUST
- M1 (item 4 (c), item 5, guard). The 16 front futures (kind F) take a new month's price from their daily file's last
  close of the month under D3's conditions, measured against the store; the monthly bar only when that fails; k = 1.
  The proposer's guard is struck.
- M2 (scope wording). Name the two kinds: F = the 16 front-futures files of gm.panel.COMMOD; B = the other 62.
- M3 (item 5). Settled month: complete (record.month_complete), the first NYSE day after its last NYSE day is in the
  ^GSPC dates, and the run's UTC date is at least two calendar days after its last NYSE day. Only settled months are
  stored. A monthly run does not take an unsettled month as its decision month.
- M4 (item 5, new). Invariant: every price of a settled month behind a row recorded "official" in the run is in the
  store after the run (including D3 fills). Push order: store first, after checking the branch head read at the
  start; a failed store push stops the ledger pushes (ERROR).
- M5 (item 4). Rebuilt file format and place: "date,value", dates YYYY-MM-01, values written so they read back to the
  same float; written over every copy of that file name under research/ and raw/ (research/ if none); the fresh files
  moved out of the raw folder and their sha256 printed.
- M6 (item 6). D3 for kind F months 2026-10 and 2026-11 = this entry's daily-close source; D3 otherwise unchanged.
- M7 (item 7). Old beside new also per line for 2026-10, 2026-11 and every later month where a future's daily close
  replaced a missing bar.
- M8 (item 12). Count 10 with D4 and 11 with M6; the user is told (no yes required).
- M9 (new). Before switch-on, one read-only diagnostic run (gm_live_diag) prints, for LE=F, KC=F and CT=F, Yahoo's raw
  monthly response for 2026-02, 2026-03 and 2026-11: each bar's UTC timestamp, whether close and adjclose are null.
  Result appended to the entry. Any change to macro/fetch.py is a separate entry.
- M10 (new). Weekly estimate reads the store (answer iv).
SHOULD
- S1 Write in the entry that the frozen gaps are systematic (Sunday months) and what they still do to live signals.
- S2 Print for kind B the spread of store/fresh over the common months of the six-month window, and warn when a
  currency or index has |k - 1| > 1e-6.
- S3 Name the next Sunday months (2027-08, 2028-10) in the health text so a missing bar there is expected.
- S4 If a later gate fails on an input outside the 78 files, extend the store by a new entry rather than re-running.

## 8. Evidence of my runs (scratch only)

- GATE on the frozen inputs as they are: PASS, largest difference 0.0000 in every rule, correlation 1.00000.
- GATE on the frozen inputs with the 78 Yahoo files replaced by the store alone (no month after 2026-09): identical,
  PASS, 0.0000.
- GATE on the frozen inputs with the Sunday-month gaps of the 12 front futures that have a daily file filled from
  their daily month-end closes (494 market-months, up to 2026-09; alternative D): FAIL, book and trend 52 cells over
  0.002 (largest 0.0143), carry / value / econ pass, book correlation 0.99498. So re-basing history breaks the
  continuity gate by construction, as stated in section 2.

## 9. The entry as it should be registered (replaces the proposed text in full)

```
## data: D4, an append-only store for the monthly prices of the 78 Yahoo files; month-end prices of the 16 front futures from their daily files from 2026-10 (proposed 2026-12-11 by the session lead; reviewed and corrected by the referee, docs/research/weakness_check/checks/REFEREE_D4_PRICE_STORE.md; registered BEFORE any code; NOT IN FORCE until the checks of item 14 pass)
Why. Run 48742124858 (2026-12-11, gm_live-2.3.0, started by hand because GitHub's schedule ran 12-17 hours late)
ended "FAIL - nothing written": book and Trend 18 of 1,551 market-months over the 0.002 tolerance. The read-only
diagnostic 40 minutes later (run 48746225542) found 47 cells, all in cm_cattle, cm_coffee and cm_cotton, and two
downloads 40 minutes apart that disagree. Cause: Yahoo's monthly bars of the front futures ("=F") miss the months that
start on a Sunday, for a set of symbols that changes from one download to the next. In the frozen inputs 15 of the 16
front-futures files miss exactly those months (28 per file in 2011-01..2026-09; CT=F misses none); the funds and stock
indexes miss none, the currencies only before 2011. A missing bar gives no return in that month and the next (the
engine books 0). November 2026 starts on a Sunday. The same code on the frozen inputs matches the frozen record
exactly (largest difference 0.0000; confirmed by the referee). Every run re-downloads the whole history, so whether a
month is recorded depends on which answer the source gives that day. Record:
docs/research/global_macro/live_gate_2026-12-11/DIAGNOSIS.md. No rule, weight, threshold, market, label or verdict
changes; the frozen record (series.csv, rules_detail, 1975-01..2026-09) and both gates' thresholds are not touched;
gm/ files are not edited (everything runs in tools/gm_live, in-process or on the fetch folder).
1. Scope: the 78 files Y_<symbol>.csv of tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt (77 in research/, Y_SPY.csv in
   the raw folder). Kind F = the 16 front-futures files of gm.panel.COMMOD (CL=F, BZ=F, NG=F, HO=F, RB=F, GC=F, SI=F,
   HG=F, PL=F, ZC=F, ZW=F, ZS=F, SB=F, KC=F, CT=F, LE=F); kind B = the other 62 (funds, currencies, stock indexes).
   Every other input (FRED, OECD, central-bank, French, AQR, World Bank and stooq files, the daily D_ files, the
   ^GSPC days) is read as fetched. A Y file not among the 78 is read as fetched and named in the status.
2. Store: branch gm-price-store, append-only, never force-pushed. One file per symbol (its Y file name), rows
   "month,value,source,added" in month order (month YYYY-MM; value written so that it reads back to the same float;
   source "frozen inputs", "daily close", "monthly bar", "daily close (D3)"; added = run date and run id). A manifest
   holds each file's sha256, row count and last month.
3. Seed, made once before the first D4 run from the frozen inputs' 78 files: every month up to 2026-09 that has a value
   as gm.panel.Y reads it (gm.panel._csv with yahoo=True), source "frozen inputs". A month the frozen file lacks stays
   missing for good (the frozen record was computed without it): the Sunday months of 15 front futures and the
   pre-2011 gaps of BRL, CNY, NOK, SEK and PL. Consequence, accepted: live decisions keep reading the 2026-02 and
   2026-03 gaps (no return in 2026-02, 2026-03, 2026-04 for the futures-only markets) until they leave the 12-month
   signal window (decision 2027-03) and the volatility windows, as the frozen book would. Seed checks (must hold
   before switch-on): read through the store alone, gm.panel.Y of every one of the 78 symbols equals gm.panel.Y on the
   frozen file in every month up to 2026-09 (value or gap); the positions gate on the frozen inputs read through the
   store is exact (largest difference 0.0000). (Both shown by the referee on 2026-12-11.)
4. Each run (monthly gm_live.yml and weekly gm_week.yml), after the fetch and before anything is computed: for each of
   the 78 symbols the file the panel reads is rebuilt as
   (a) months up to 2026-09: the store's value or nothing; the fresh download is not used there;
   (b) months from 2026-10 that the store holds: the store's value;
   (c) months from 2026-10 that the store does not hold:
       kind F: the last close of the month in the daily file D_<symbol>.csv (as gm.daily.yahoo_daily reads it), when
       (1) the daily file matches the store in at least 95% of the months up to 2026-09 where both have a value
       (|daily - store| <= 0.5% of store), and (2) that close is dated on the month's last NYSE day (the ^GSPC dates)
       or one of the two NYSE days before it; otherwise the fresh monthly bar as gm.panel reads it, if any; otherwise
       nothing. No re-scaling. Where both the daily close and a bar exist and differ by more than 0.5%, printed.
       kind B: the fresh value x k, k = store / fresh at a = the latest month, among the store's last six months with
       a value, at which the fresh file also has a value. No such month: the symbol takes no fresh month in this run
       and is named. Printed: k when |k - 1| > 1e-6 (a fund's dividend or split re-scaling), the range of store /
       fresh over the common months of that six-month window, and a warning when a currency (=X) or index (^) symbol
       has |k - 1| > 1e-6 (these are not adjusted). A k mismatch never blocks a symbol.
   The rebuilt file ("date,value", dates YYYY-MM-01, values as stored) is written over every copy of that file name
   under research/ and the raw folder (research/ if there is none), so gm.panel and everything after it (engine, both
   gates, E1, the UK fallback, D3, every line) run unchanged. The fresh Y files are moved out of the raw folder first
   and their sha256 printed.
5. Appending, only in a monthly run whose positions gate passes. A month m is SETTLED when (1) record.month_complete
   gives its last NYSE day, (2) the ^GSPC dates include the first NYSE day after it, and (3) the run's UTC date is at
   least two calendar days after m's last NYSE day. Every settled month from 2026-10 with a value from 4 (c) is
   appended with its value and source; a value D3 fills into a settled month (item 6) is appended with source "daily
   close (D3)". A month not settled is used in the run but not stored, and a monthly run does not take an unsettled
   month as its decision month (it decides from the month before; the status says "month too fresh to store"). A
   stored value is never changed or removed. A settled month with no value stays open, is printed every run, and is
   appended by the first later run that has one. INVARIANT: after a run, every price of a settled month behind a row
   recorded "official" in that run is in the store. Push order: the store first, after checking that the branch head
   is the one read at the start of the run and the append-only check (as for the ledgers); if the store push fails,
   the ledgers are not pushed and the run ends "ERROR". (The proposer's 0.5% guard is struck: replaced by the daily
   close of kind F.)
6. D3 (strategy record item 7, A3) stays as registered for every symbol and month it covers, with one change: for the
   16 kind F symbols the daily close of item 4 (c) also applies to 2026-10 and 2026-11 (D3's first month was 2026-12).
   Reason: November 2026 starts on a Sunday; a future missing November's bar would otherwise lose its November and
   December returns. Made after the 2026-11 rows were recorded: counted (item 15).
7. Old beside new (7.14 item 6 (b)): every monthly run prints the positions gate twice, on the fresh downloads alone
   (the method before D4, with D3 as registered; reported, never deciding) and on the rebuilt files (deciding;
   thresholds as registered); per symbol, how many months up to 2026-09 the fresh download reads differently from the
   store (a value where the store has none, none where the store has one, a value more than 0.5% away); and per line
   the return under the old method and under D4 for 2026-10, 2026-11 and every later month in which a kind F price
   came from the daily close because the bar was missing. Information only.
8. Months already recorded: 2026-10 and 2026-11 were recorded from downloads that were not kept. Their prices enter the
   store at the first D4 run, so their rows may be restated once by this entry (reason text "data entry D4"); after
   that a month's stored prices no longer change, and a later restatement of a month can come only from another input.
9. Weekly estimate (gm_week.yml, week.py): reads the store and rebuilds the files as in item 4, never appends; its
   decision month and positions then equal the monthly run's on the same store and other inputs.
10. Failure cases: the store branch cannot be read, its manifest sha256 does not match its files, or the append-only
   check fails: the run stops before computing ("ERROR", nothing written). A kind B symbol's fresh file missing or
   unreadable: the store's months only, named. A kind F symbol: the daily path of item 4 (c) still applies; if both
   files are missing, store months only, named; its market then has no return for new months and is named among the
   markets held without a return.
11. Outcomes of the first D4 run and their consequences, written now: (a) gate on the rebuilt files PASS: months are
   recorded as registered, the store is appended, 2026-10 and 2026-11 are restated with old beside new; (b) FAIL:
   nothing recorded, nothing appended; the cause is in an input other than the 78 files, the diagnostic names it, and
   nothing further changes without a new entry; (c) ERROR: nothing written.
12. Reproducibility: each run prints the store commit read and the one written, the sha256 of every rebuilt file and
   of every fresh Y and D file, and the inputs digest as now. Every official row's Yahoo monthly prices can then be
   rebuilt from the frozen inputs and the store.
13. Not covered (known limits): the daily D_ files (volatility estimates and next-day trading returns) and the other
   sources are still read as fetched; if the source later serves full history for the months the frozen inputs lack,
   the record keeps the frozen history (adopting it would be a separate entry, seen after results, with the user's yes:
   it changes locked data and a spent test). Next Sunday months: 2027-08, 2028-10, 2029-04, 2029-07.
14. Before switch-on, in this order: (a) code by a builder that is not the session lead: tools/gm_live/store.py, steps
   in gm_live.yml and gm_week.yml, tests T1-T10 of the referee's review section 6 (tests/run_tests.py ALL TESTS PASSED),
   the seed pushed to the new branch; (b) one read-only diagnostic run (gm_live_diag) that prints, for LE=F, KC=F and
   CT=F, Yahoo's raw monthly response for 2026-02, 2026-03 and 2026-11: each bar's UTC timestamp and whether its close
   and adjclose are null; the result is appended below this entry (if a close exists where adjclose is null, our
   fetch code's list-level fallback in macro/fetch.py drops usable bars; fixing it is a separate entry); (c) a dry run of
   gm_live.yml on the runner that writes nothing (no ledger, no store push) and prints everything item 7 and item 12
   name and the values it would store; (d) an independent code check by an agent that neither proposed nor built it.
15. Running count of rule changes made after a result (7.14 item 6 (d)): 9 before this entry; 10 with D4 (made in
   sight of run 48742124858); 11 with item 6 (D3's first month moved to 2026-10 for the 16 front futures after the
   2026-11 rows were recorded). No deciding verdict, pass mark or locked data changes (the frozen inputs are used as
   they are; live rows move only by the registered restatement rule), so the user's yes is not required; the user is
   told, in plain words, that the recorded 2026-10 and 2026-11 figures will be restated once.
```
