# Referee review: data entry D5 (a month counts only when its daily sources have reached it)

Referee: a separate agent that did not propose D5 and will not build it (TESTING_PROTOCOL 7.14 item 6 (b), (c)).
Written 2026-12-12. Read: CLAUDE.md block "(7) STRATEGY RECORD"; the proposal
docs/research/weakness_check/checks/PROPOSAL_D5_DAILY_SOURCES.md; docs/research/global_macro/live_gate_2026-12-11/
fx_run_48975093918.md, DIAGNOSIS.md and the D4 run folders; gm/panel.py (whole file), gm/daily.py, gm/execution.py,
gm/book.py (_finish), gm/signals.py (reader calls); tools/gm_live/record.py (month_checks, held_without_return,
compute_returns, returns_update, differs, d4_reasons, health, engine_lines, run_lines), live.py (setup, compute,
decision_month, COVER), store.py (docstring, settled, decide); gm/CHANGES.md data entry D4 with its results;
TESTING_PROTOCOL 7.14 item 6; REFEREE_D4_PRICE_STORE.md (form); .github/workflows/gm_live.yml (fetch steps);
branch gm-live-record (ledger.csv.gz, returns.csv) and branch macro-data (264d0a2) read-only. My scripts and outputs
are in my scratch folder only (listed in section 3); nothing in the repo was changed except this file. No workflow was
started; no data host was reached.

## 1. Verdict: APPROVED WITH CORRECTIONS

The aim is right and the fault is real (I re-derived it from the ledger, section 2). But the rule as proposed would
still write official numbers that change later, in three ways I reproduced:

1. The lines earn the NEXT-DAY trading form (k = 1, gm/execution.py k1_returns): month t's return also needs the daily
   price of the first NYSE day of month t+1 from the same daily files (Fed exchange rates, Treasury and central-bank
   yields, Yahoo daily index and futures files). When a market has no daily price that day, the engine silently falls
   back to the plain month-end return. On the frozen inputs, with the Fed's files complete to 31 August 2026 but
   without 1 September, August moves by Carry -0.70 point, Value +0.45, book -0.16 (run 4). The proposal's cutoff
   test passes this case.
2. The one-day tolerance (second-to-last NYSE day) passes a month that ends on a Monday one trading day early, because
   the Fed publishes H.10 once a week (data to the Friday). November 2026 is such a month (last NYSE day Monday 30th,
   second-to-last Friday 27th): between 27 and 30 November BRL moved +0.61%, EUR -0.65%, GBP -0.60%, MXN +0.42%
   (fx_run_48975093918.md). 26 of the 189 months 2011-01..2026-09 end on a Monday.
3. Clause 3 (i) ("no observation dated in t: complete") lets a stale file through. When a fetch fails, the workflow
   keeps the copy restored from branch macro-data (264d0a2, 2026-11-01), whose Fed files end 2026-10-23. Every later
   month then has no Fed observation, passes (i), and its currency return is taken from Yahoo, a different source
   from the one the frozen method uses, while the month before still ends on 23 October.

What the referee changed (details in section 4, text in section 6):
- ONE completeness test replaces the cutoff and clauses (i)-(iii): a daily series is complete for month t when it
  holds an observation dated on or after f(t+1), the first NYSE day of month t+1. No tolerance, no holiday calendar,
  no "winner" logic. Run with final data it holds no month of history (section 3.3).
- Scope widened to every daily series the engine reads, through gm/panel.py AND gm/daily.py: the 17 Fed series, DGS2/5/
  10/30, DFII10, T10YIE, ten central-bank series counted as gm/daily.py unions them (Japan's history and current-month
  files, Australia's two files), the 16 EIA files (dead since 2024-04-05: a registered dead list) and the 30 Yahoo
  daily D_ files. The monthly companions (cb_de_*_m.csv, cb_ca_yields_legacy.csv) are out. Stooq files are read by
  the panel but none exist (stooq is switched off; none on macro-data).
- Markets per series from the panel's and gm/daily.py's own tables (a fixed superset), not from the source that "won"
  a past month: the deciding source changes over time (MSCI ends 2026-09; from 2026-10 the 15 non-US stock markets
  take their currency from the Fed's file). A test checks the table against cuts on the frozen inputs.
- The four card lines are covered through the markets they hold (they earn panel and next-day returns of US bonds and
  the S&P 500). S&P 500 and cash keep their own rules.
- A positions clause: a series that was already incomplete for t-1 holds every engine line for t.
- Collisions settled: D5 is a month-level reason, but under amendment A1 an official row whose value has not moved
  stays official; the reason text carries no dates (no A2 churn); rows keep the "-d4" tool suffix (D4 item 8 reads it);
  D4's store waits to append a futures month until its daily file is complete (else an early close is stored for good).
- Health flag with two levels: "waiting" for normal publication lag, "on" for a series older than 14 days (stale or
  dead).

## 2. Facts checked (A)

| Proposal fact | Check | Result |
|---|---|---|
| `_csv()` takes the last observation dated in the month | gm/panel.py lines 36-49 (`groupby(level=0).last()`); `_month_end()` lines 90-97 does the same for central-bank and EIA files | right; applies to `_month_end` too |
| `fx_usd_value()` takes the Fed's H.10 daily first, then Yahoo, stooq | lines 387-413: `first(DEX, Y, [CNY/INR Y], S)`; level splice, return = v(t)/v(t-1) | right; note: LEVELS are spliced, so a month whose Fed value is missing mixes sources across t-1 and t |
| 17 Fed series | gm.panel.DEX: EUR JPY GBP CHF AUD NZD CAD SEK NOK MXN BRL KRW ZAR + INR CNY TWD HKD | right; the last four feed only stock markets (eq_in, eq_cn, eq_tw, eq_hk_hsi), and only in months without MSCI |
| Downloads of 3 and 7 December ended 2026-11-23 | ledger rows of 7 December re-derived from the Fed values in fx_run (carry term taken from the restated row): BRL -8.54%, MXN -1.65%, KRW -0.75%, CAD -2.99%, JPY -1.37%, recorded -0.0854 / -0.0165 / -0.0075 / -0.0299 / -0.0137 | right, within the ledger's 4-decimal rounding |
| Carry -0.65% -> -0.08%, Value +0.10% -> +0.59% "with the full month" | returns.csv: -0.00648806 -> -0.00079733; +0.00097493 -> +0.00591978 | numbers right; EXPLANATION INCOMPLETE: the 12 December values also contain the next-day term (the 7 December run had no Fed price on 1 December, so all 13 currency market-months fell back to the month-end form). In my August test the next-day term alone was most of Carry's move (-0.70 of -1.00 point) |
| bd_au_10y +2.31% -> +2.08% | ledger r1; st_au_2y also moved (+0.52% -> +0.46%) by a different amount | right; AU bonds and notes moved by different amounts, so not only the AU 3-month rate: most likely the RBA F2 yield file was also early on 7 December (a central-bank file, in scope either way) |
| Point 1 list (DEX, DGS, cb_yield files, stooq S files) | inventory, run 1 | INCOMPLETE: misses the 16 EIA files (first source of the four energy markets), the 30 Yahoo daily files and the Fed/Treasury/central-bank files as read by gm/daily.py (next-day term, volatility), DFII10/T10YIE. Includes files that are NOT daily: cb_de_10y_m.csv, cb_de_2y_m.csv, cb_ca_yields_legacy.csv (monthly). Stooq: 55 S_ names are asked for, none exists (macro/fetch_research.py STOOQ_ON = False; none on macro-data) |
| Point 3 (iii) "observation dated after t => final" | holds for files that continue; FALSE for Japan's history file cb_jp_jgb_all.csv, which never holds a date after the last complete month (the current month is in cb_jp_jgb_recent.csv) | per-file test would hold Japan every month: count the two files as one series (as gm/daily.py cb_daily does) |
| Point 4 "winner" from the panel's order | run 2: with MSCI present (months to 2026-09) cutting DEXCHUS/HKUS/INUS/TAUS changes no return; with MSCI absent (as in every live month) it changes eq_cn, eq_hk_hsi, eq_in, eq_tw | a winner read from history is wrong for live months; a winner computed on the live month is possible but fiddly; superseded by a fixed map (M5) |
| "Nothing in a run of the 4th says that a month was closed early" | record.py: no check; k = 1 fallbacks (`k1_flags`) are computed by gm/execution.py and never reported by record.py | right, and the next-day fallback is silent too |
| COVER (90% of markets with a return) does not catch it | live.decision_month: an early file gives a value, not a gap | right |

Seen on the way (not D5, not checked further): (1) the frozen record contains an early close of the same kind: the
EIA files end on 2024-04-05 and are the first source of cm_wti, cm_natgas, cm_heatoil, cm_gasoline, so April 2024 is
the return to 5 April (cm_wti +5.45% against the ETF's -0.44% for the full month; cm_natgas -10.62% against -0.89%).
These are locked, spent holdout months: report only, never refit. The live downloads carry the same stale EIA files
(macro-data's eia_cl1.xls ends 2024-04-05; Carry's GATE R correlation 1.00000 shows the live energy returns equal the
frozen ones). (2) The official 2026-11 rows of gm-live-record show cm_gasoline -26.5% and cm_heatoil -23.9% from
front-futures closes (unadjusted front contract, roll gaps flagged in gm/panel.py); worth one look by the lead.

## 3. Runs (B)

Scratch folder /tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/scratchpad/d5_referee/ (own clone
`repo/` at cf191c5 with the frozen inputs copied to repo/cache; nothing pushed from there).

### 3.1 Inventory (inv.py, inv_stats.py, obs.py)

inv.py wraps, in-process, gm.panel._csv, gm.panel._lines, gm.daily._daily_csv, pandas.read_csv, pandas.read_excel and
zipfile.ZipFile, then runs `tools.gm_live.record.engine_lines` (book, BASE, the four pods; risk off) on the frozen
inputs: 106.8 s, 301 file names asked for, 239 present, 62 absent (55 stooq S_ names, plus CPALTT01AUM659N,
CPALTT01NZM659N, INTGSTINM193N, IR3TIB01BRM156N, IR3TIB01INM156N, NBDEBIS, NBFRBIS). The 239 present:

| Group | Files | Kind (median obs/month 2024-01..2026-09) | Last date (frozen) | Read by |
|---|---|---|---|---|
| Fed H.10 DEX* | 17 | daily (21) | 2026-10-23 | panel F (fx_usd_value), gm/daily.py fred_daily (13 currencies), signals (value) |
| H.15 DGS2/5/10/30 | 4 | daily (21) | 2026-10-28 | panel F (bonds, sp_us_2s10s), daily, signals |
| DFII10, T10YIE | 2 | daily (21) | 2026-10-28 / 29 | panel F (sp_us_breakeven10 only) |
| central bank daily: cb_de_2y, cb_de_10y, cb_jp_jgb_all, cb_jp_jgb_recent, cb_gb_yields, cb_ca_yields, cb_au_f2.csv, cb_au_f2_hist.xls | 8 | daily (20-21; jgb_recent holds only the current month; au_f2_hist ends 2013-05-17) | 2026-09-30 (jgb_all) to 2026-10-30 | panel cb_yield (`_month_end`), gm/daily.py cb_daily (unions), signals |
| central bank monthly companions: cb_de_10y_m, cb_de_2y_m, cb_ca_yields_legacy | 3 | monthly (1) | 2026-09 / 2026-10 | panel cb_yield (second in its order) |
| EIA eia_{cl,ng,ho,rb}{1-4}.xls | 16 | daily, but ENDED | 2024-04-05 | panel eia_curve; gm/daily.py (contract 2) |
| Yahoo daily D_<symbol>.csv | 30 | daily (20-21) | 2026-10-30 | gm/daily.py yahoo_daily (next-day term, volatility, calendar ^GSPC) |
| Yahoo monthly Y_<symbol>.csv | 78 | monthly (D4 store) | | panel Y |
| other monthly (FRED/OECD/BIS monthly, TB3MS, BAA10YM, French zips, AQR, World Bank, MSCI manual, OECD SDMX) | 81 | monthly (0-1) | | panel F, signals |

Daily month-end sources (the panel takes the last observation dated in a month) and the markets that read them, in the
panel's order of sources per market type:
- Currencies (13): level splice Fed DEX > Yahoo =X monthly (store) > stooq (absent); return v(t)/v(t-1) + monthly rate
  differential. Next-day term: Fed DEX via gm/daily.py.
- Stock markets (17 + S&P): return splice MSCI gross local (monthly, manual, ends 2026-09) > country ETF monthly
  converted with fx_usd_value (Fed first) > Ken French country (monthly, with fx) > index (Yahoo monthly / stooq). The
  Fed enters through the currency conversion, for the 15 non-US markets, in every month without MSCI (all live
  months). eq_us_spx: SPY monthly, French. Next-day term: Yahoo daily index files.
- US bonds (4): DGS par bond > stooq (absent). Next-day: DGS daily.
- Non-US bonds (5) and notes (5): central-bank file month-end (DE daily then monthly companion; JP current-month file
  then history file; CA daily then legacy monthly; AU history (to 2013) then current; GB one file) > stooq (absent).
  Next-day: gm/daily.py cb_daily (DE daily file; JP history + current; GB; CA daily; AU history + current).
- Commodities (16): Bloomberg (off) > EIA contract 2 -> 1 roll (4 energy markets; ended 2024-04-05) > ETF monthly >
  front future (D4: daily close) > stooq (absent). Next-day: EIA contract 2 (energy; ended) and Yahoo daily futures (12).
- Spreads (3, held by no line, 2024-01..2026-09 positions all zero): DGS2/DGS10; T10YIE > DGS10 - DFII10; DE cb.
Signals (decisions only) also read DGS, cb_yield and fx_usd_value. The card lines' inputs (card_inputs.FILES, e.g.
DTWEXBGS, VIXCLS daily) enter their decisions only and keep their own staleness rule (strategy record item 9); the
card lines' returns are panel / next-day returns of US bonds and the S&P 500.

### 3.2 Perturbation (pert.py; outputs pert_*.json)

Each scenario copies the raw folder, removes every row dated after the cut from the named files (an EARLY file), runs
gm.panel.build, gm.daily.build and gm.execution.k1_returns (seal off), and lists the markets whose panel return R or
next-day return R1 differs from the baseline. Month 2026-08 (complete in the frozen inputs); 2026-07 changed in no
scenario.

| Scenario (cut after) | R changed in 2026-08 | Only R1 changed |
|---|---|---|
| all 17 DEX (08-24), MSCI present | fx_* 13 + eq_eu_stoxx50 | - |
| all 17 DEX (08-24), MSCI file removed (live state) | fx_* 13 + all 15 non-US stock markets (28) | - |
| DEXUSEU only (08-24) | fx_eur, eq_eu_stoxx50 | - |
| DEXJPUS only, MSCI removed | fx_jpy, eq_jp_nikkei | - |
| DEXCHUS/HKUS/INUS/TAUS, MSCI present / removed | none / eq_cn, eq_hk_hsi, eq_in, eq_tw | - |
| all 17 DEX complete to 08-31, nothing on 09-01 | none | the 13 fx_* markets (next-day term) |
| DGS2/5/10/30 (08-24) | bd_us_2y/5y/10y/30y, sp_us_2s10s | - |
| DFII10 + T10YIE (08-24) | sp_us_breakeven10 | - |
| all central-bank csv files (08-24) | bd_de/gb/jp/ca/au_10y, st_de/gb/jp/ca/au, sp_de_2s10s (11) | - |
| cb_jp_jgb_all + recent (08-24) | bd_jp_10y, st_jp_2y | - |
| monthly companions only: cb_de_10y_m + cb_de_2y_m; cb_ca_yields_legacy | none | none (fallback not used: changes nothing) |
| all 30 Yahoo daily files (08-24) | none | 54 markets (cutting ^GSPC moves the calendar itself) |
| stooq S_10usy_b, S_usdjpy | files absent: nothing to cut | |
| EIA | not cut: files end 2024-04-05 (a cut in 2026 removes nothing; .xls not rewritable here) | |

Reading: the table-derived map of M5 contains every changed set; the monthly companions and stale/absent fallbacks
change nothing; the Fed's equity currencies matter only without MSCI, i.e. in live months.

### 3.3 Calibration (calib.py; output calib.csv)

NYSE days = dates of D__GSPC.csv (weekdays). For each daily series and month 2011-01..2026-09: is the last
observation dated in the month on or after the last NYSE day L(t), on or after the second-to-last c(t), and is there
an observation on f(t+1)?

| Series | last obs < L(t) | last obs < c(t) | no obs on f(t+1) (final data) |
|---|---|---|---|
| each of the 17 DEX | 1 (2021-12: Fed closed 31 Dec 2021) | 0 | 0 |
| DGS2/5/10/30, DFII10, T10YIE | 0 | 0 | 0 |
| cb_daily DE 2 / 10 | 11 (31 Dec, 30 Oct 2017) | 0 | 17 |
| cb_daily JP 2 / 10 | 16 (year end, Golden Week) | 1 (2019-04: 26 Apr < 29 Apr) | 17 |
| cb_daily CA 2 / 10 | 5 (30 Sep since 2021) | 0 | 25 |
| cb_daily GB 5 / 10 | 4 (bank holidays, e.g. 2026-08-31) | 0 | 10 |
| cb_daily AU 10 / 2 | 0 / 1 (2013-05 gap) | 0 / 1 | 14 / 15 |
| Yahoo daily stock indexes (16 non-US) | 0-41 | 0-6 (TWII 6, 000001.SS 5) | 10-49 |
| Yahoo daily futures, EZA, US indexes | 0-2 | 0 | 0 |
| EIA (to 2024-03) | 0-2 | 0 | 0-1 |

Decisions from these numbers: a cutoff rule needs clause (iii) or it holds historical months for ever (Japan April
2019 even at the second-to-last day; Canada every September since 2021, Germany and Japan most year ends at the last
day). The test "observation dated on or after f(t+1)" needs no tolerance: it is (iii) extended by the one day the
next-day term reads, and run with final data it holds NO month of 2011-01..2026-09 for any live series (every series
continues past 2026-10-01; the only exception is a series that ended, i.e. the EIA files, hence the dead list).
Missing f(t+1) observations in final data (local holidays) are the same in history and live: the engine's fallback
then is the frozen method's own, and the rule waits only until the source has moved past that day.

### 3.4 Size (size.py; outputs size_*.pkl)

`engine_lines` on the frozen inputs, Fed files cut, August 2026 (July unchanged, largest difference 0.0):

| World | book | base | Trend | Carry | Econ trend | Value |
|---|---|---|---|---|---|---|
| MSCI present, Fed to 08-21 (cut after 08-23) | +3.767% -> +3.389% (-0.378) | -0.281 | -0.197 | +0.375% -> -0.622% (-0.997) | 0.000 | +0.047 |
| MSCI removed (live state), Fed to 08-21 | +3.731% -> +3.252% (-0.479) | -0.359 | -0.348 | -0.997 | -0.026 | +0.034 |
| MSCI removed, Fed complete to 08-31, nothing on 09-01 | -0.155 | -0.135 | -0.153 | -0.698 | +0.030 | +0.453 |

The first two rows are the November fault in size (Carry about one point). The third row is what the proposal's
rule would let through as official.

### 3.5 Collisions (read in the code)

- month_checks builds the status from run-level checks (the two gates) and month-level ones (held without a return,
  holding cut). Amendment A1 (compute_returns): when the newest row is official and its value has not moved, the run-
  level checks are switched off for that row. Amendment A2 (differs): a held row is restated when its reason text
  changes. So: (a) the D5 reason must be stable for a given month (no dates of the day), else every run with a new
  last date appends a row; (b) D5 should be dropped in A1's re-check, like the gates: an official value that has not
  moved was verified on complete data; (c) path of a month held on the 4th: on the 10th the series are complete, the
  value has moved (the month-end and next-day prices are new), status official -> `differs` -> one "-restated" row,
  reason empty. If the value has not moved beyond 0.00005, the status change alone restates it (one row). No double
  restatement: D4's reason ("data entry D4") is attached only to rows whose newest row was written before D4 and whose
  value differs between the two methods (d4_reasons); after the first D4 run every changed live row is a "-d4" row,
  so the D4 text cannot attach to a D5 change. Keep the "-d4" suffix on D5 tool strings or d4_reasons would treat
  D5 rows as pre-D4.
- D4 invariant (item 5, prices behind official rows are in the store): D5 only removes "official", so it cannot break
  it. But D4 item 4 (c) stores a futures month from the daily file when its last close is on one of the month's last
  three NYSE days, as soon as the month is settled. A daily file one or two days early would be stored for good, and
  the store then wins in every later run: the row would turn official on the 10th with the early price. Correction
  M10: append a kind F month only when its daily file is complete under D5.
- A held row that can never become official: only when a series stops for good (not on the dead list). Then every
  later month stays held until an entry deals with it. That is the right outcome: the frozen method would change
  source, which needs a decision. The health flag says "stale" after 14 days.
- decision_month, D4 `decide` (unsettled months) and COVER are untouched; the decision is published and flagged
  (M8). The returns of month t never use the positions published on the 4th: every run recomputes the positions of
  t-1 from its own data, so holding the decision would protect nothing.

## 4. Decisions a-f as corrections to the proposal (C)

M1 (a, scope). All daily series the engine reads, through gm/panel.py and gm/daily.py, listed by code from their own
tables (DEX, BONDS, SHORT, the spreads block, cb_daily's units, EIA_ROOT, EQ_DAILY, CM_DAILY, stooq names when the
file exists). Not the Fed only: DGS, central-bank, EIA and Yahoo daily files are read the same way and fail the same
way (the stale macro-data copies of DGS10 end 2026-10-28, of the Yahoo daily files 2026-10-30). Monthly files are out
(test: at most 3 observations dated in any calendar month).

M2 (b, cutoff). Strike the second-to-last-NYSE-day cutoff and clauses 3 (i)-(iii). COMPLETE for t = the series holds
an observation dated on or after f(t+1). Reasons: the next-day term (run 4: Carry -0.70 point), the weekly H.10 with a
Monday month-end (November 2026), the stale macro-data copy (clause (i)). Never holds history (3.3).

M3 (units). A series = what gm/daily.py reads as one daily series: fred_daily(file) for DEX/DGS/DFII10/T10YIE,
cb_daily(cc, n) for DE 2/10, JP 2/10 (history + current-month files), GB 5/10, CA 2/10, AU 2/10 (history + current
files), each EIA file, yahoo_daily(symbol), and each stooq file. Per file, Japan's history file would be held in every
month.

M4 (dead list). The 16 EIA files, registered last observation 2024-04-05: ignored while their last observation is that
date. If one shows a later observation, the markets it feeds are held with the reason "dead source revived" and a
health flag: the engine would switch cm_wti/natgas/heatoil/gasoline back to the EIA roll from 2024-05, a change of
the frozen method's inputs that needs its own entry.

M5 (c, winner). No winner. Markets per series = a fixed superset from the tables (item 5 of the entry); for the
Fed's currencies every stock market quoted in that currency is included although MSCI decided them up to 2026-09.
An early fallback that does not decide (e.g. a stooq file, if stooq is switched back on) can only cause an extra
hold, never a missed one; with today's files no such case exists (3.2). The stale-fallback trap the brief names is
handled by M2 (a stale file is EARLY in every month, not ignored) and M4 (the only stale files today are dead).

M6 (lines). A line is held for t when it held into t (position decided at t-1 not zero, the held_without_return
test, card positions included) a market of an EARLY series. Positions clause: an EARLY series without an
observation dated on or after f(t) (incomplete for t-1 too) holds every engine line (book, base, trend, carry, econ,
value, risk) for t. S&P 500 and cash keep their rules. When f(t+1) is not in the ^GSPC dates the existing
"holding cut" reason applies and D5 adds nothing.

M7 (f, ledger). D5 is evaluated in month_checks as a month-level reason; amendment A1's re-check drops it like the
gates. Reason text fixed (item 6 of the entry), names sorted, no dates of the day. Tool strings keep the "-d4" suffix.

M8 (d). Hold the returns, publish and flag the decision; the decision month rule is unchanged (3.5, last point).

M9 (e). Held until complete. No fall-through to Yahoo's stored bar: that changes the deciding source away from the
frozen method, and the Fed and Yahoo month-end values differ by up to 0.6% (fx_run), so the row would be restated
anyway.

M10 (f, D4). D4 item 5: a kind F month whose value comes from the daily file is appended only when that daily file is
complete for the month under D5; until then the month stays open for that symbol (used in the run, not stored, named
in the status). No stored value changes (the 2026-10 and 2026-11 closes were stored from files reaching December).

M11 (report). Each run prints a D5 table and, per line and live month, status with and without D5. D5 changes no
number, only statuses (and the timing of a store append), so old beside new is a status table.

M12 (count, consent). Running count 12 (11 + D5; M10 is part of the same rule, written before any affected result, so
not counted apart). No deciding verdict, pass mark or locked data changes: the user's yes is not required (the
lead's reading is right); the user is told.

Expected pattern, to say in plain words: on the run of the 4th the Fed's weekly file almost never holds the first
trading day of the new month, so book, BASE, the four pods and risk will usually be "held, not verified" on the 4th
and official on the 10th. Exception known now: December 2026 has f(t+1) = 2027-01-04 (1 January is a Friday holiday);
the H.10 week of 4-8 January appears on Monday 2027-01-11, so the runs of 4 and 10 January cannot verify December; a
monthly run started by hand on or after 2027-01-12 can (same in 2016-01 and 2021-01 in history; 24 of 189 months
have f(t+1) on a Monday the 3rd, which the run of the 10th reaches only if FRED posts that Monday's release before
22:17 UTC or the run starts late).

## 5. Tests the build must pass (D)

All in a new tests/gm_sources_smoke.py (in tests/run_tests.py), frozen inputs plus invented later months as in
tests/gm_store_smoke.py T11/T12; no network. "Engine lines" = book, base, trend, carry, econ, value, risk.

- T1 Early Fed: all 17 DEX files end on the 23rd of the newest live month t (other files complete). Engine lines held
  for t with reason exactly as item 6 of the entry, naming the series that map to markets each line held; c2r1, c3r2,
  c4r1, c4r5, spx, cash official; health flag early_source, level "waiting"; every value, position, ledger row value
  and lines.json number identical to D5 off.
- T2 Fed complete to the last NYSE day of t, nothing on f(t+1): same holds as T1 (the proposal's rule would pass).
- T3 Fed reaches f(t+1) (every series complete): no row held for D5; ledger, returns.csv, lines.json, latest.json,
  health.json byte-identical to the code before D5 with the run time masked, except the new D5 report section.
- T4 Fallbacks: cb_de_10y_m.csv, cb_de_2y_m.csv, cb_ca_yields_legacy.csv cut before t: nothing held, files not in the
  series list. cb_jp_jgb_all.csv ending on the last NYSE day of t while cb_jp_jgb_recent.csv holds f(t+1): complete.
- T5 Stale copy: DEXUSEU replaced by a copy ending two months before t (the macro-data case): every live month from
  the one containing its last observation is held for the lines holding fx_eur or a euro-area stock market, and all
  engine lines for months whose t-1 it did not complete (positions clause); flag level "on" ("stale", > 14 days).
- T6 Local holidays: cb_de_10y.csv without 31 December but with 4 January: complete for December; without any January
  observation: held. Same for Canada without 30 September. The Fed missing 31 December 2021: complete once January
  data exist.
- T7 Dead list: EIA files ending 2024-04-05: ignored. One EIA file with an observation after 2024-04-05: reason "dead
  source revived", markets cm_wti/cm_natgas/cm_heatoil/cm_gasoline held, flag dead_source level "on".
- T8 Inventory: an engine run (record.engine_lines, risk on) with the readers wrapped lists every file read; each
  existing file is in the D5 series list, or on the monthly list and holds at most 3 observations in every calendar
  month, or the run fails. Planted: an extra currency added to gm.panel.DEX in the test (module attribute, restored)
  with a daily file -> the test must FAIL; a monthly file planted with 10 rows in one month -> FAIL.
- T9 Map: on the frozen inputs, month 2026-08, cutting each group after 2026-08-24 (with the MSCI file and without
  it): the markets whose R or R1 change are a subset of the map, and equal it for DEX without MSCI (28 markets), DGS
  (bd_us_* and sp_us_2s10s), central-bank files (11), DFII10 + T10YIE (sp_us_breakeven10); the monthly companions
  change nothing (section 3.2 of the referee's review gives every expected set).
- T10 D5 on/off when nothing is early (frozen inputs, live months invented complete): identical ledger, returns,
  lines, health apart from the D5 section; run time masked.
- T11 A1/A2: held on the 4th, complete on the 10th: one "-restated" row, official, reason empty. The same early state
  in two runs: no second row. An official row whose value has not moved stays official when a later run finds a
  series EARLY. A held row whose EARLY set changes (different series) is restated once with the new reason.
- T12 D4: with --store, gm_store_smoke T1-T12 and gm_record_smoke still pass; --dry-run wording unchanged (DRY_WORDS);
  a kind F daily file ending on the NYSE day before the last one, with ^GSPC through f(t+1), is used in the run but
  NOT appended and the month is named open; the next run with the complete file appends it; D5 rows' tool string ends
  "-d4".
- T13 Positions clause: DEXJPUS ending before f(t) -> all engine lines held for t, Value included (Value holds no
  fx_jpy).
- T14 Holding cut first: f(t+1) not in the ^GSPC dates -> the existing holding-cut reason only, no D5 text.
- T15 Calendar: f(t+1) read from the ^GSPC dates (invented 2027 dates with 1 January closed -> 2027-01-04).

## 6. ENTRY TEXT TO REGISTER (paste as the first entry of gm/CHANGES.md)

## data: D5, a month counts as verified only when every daily source it reads has passed it (proposed 2026-12-12 by the session lead; reviewed and corrected by the referee, docs/research/weakness_check/checks/REFEREE_D5_DAILY_SOURCES.md; registered BEFORE any code; NOT IN FORCE until the checks of its last item pass)
Why. The first run under D4 (48972661428) found that in the downloads of 3 and 7 December 2026 the Fed's daily
exchange-rate files (H.10, gm.panel.DEX, the first source of gm/panel.py fx_usd_value) ended on 2026-11-23. gm/panel.py
takes a month's value as the last observation dated in that month that a file holds on the day of the run, so
November's currency returns, and those of the currency-hedged stock markets, were the returns to 23 November, and
were recorded "official" for Carry (-0.65%, full month -0.08%) and Value (+0.10%, full month +0.59%) with no flag
(read-only run 48975093918: BRL, MXN, KRW, CAD, JPY recorded returns equal the returns to the 23 November values
within the ledger's rounding). The referee found the same class of fault in two more places: (1) the lines earn the
next-day form (gm/execution.py k1_returns): a month's return also uses each market's daily price on the first NYSE
day of the next month, and without it the engine falls back silently to the month-end form (frozen inputs, August
2026, Fed files complete to 31 August but nothing on 1 September: Carry -0.70 point, Value +0.45, book -0.16); (2) when
a fetch fails, the workflow keeps the copy restored from branch macro-data (264d0a2, 2026-11-01): Fed files to
2026-10-23, DGS10 to 2026-10-28, Yahoo daily files to 2026-10-30. Rows recorded so far are not affected: 2026-10 and
2026-11 were restated on 2026-12-12 from files that reach December. No rule, weight, threshold, market, label,
verdict or number of the frozen record changes; gm/ files are not edited (everything runs in tools/gm_live).
1. Scope = the DAILY SERIES the engine reads, listed by code from gm/panel.py's and gm/daily.py's own tables:
   (a) the 17 Fed H.10 files of gm.panel.DEX; (b) DGS2, DGS5, DGS10, DGS30, DFII10, T10YIE; (c) ten central-bank
   series as gm.daily.cb_daily(cc, n) reads them: DE 2 and 10 (cb_de_2y.csv, cb_de_10y.csv), JP 2 and 10
   (cb_jp_jgb_all.csv and cb_jp_jgb_recent.csv together), GB 5 and 10 (cb_gb_yields.csv), CA 2 and 10
   (cb_ca_yields.csv), AU 2 and 10 (cb_au_f2_hist.xls and cb_au_f2.csv together); (d) the 16 EIA files
   eia_{cl,ng,ho,rb}{1,2,3,4}.xls; (e) the 30 Yahoo daily files D_<symbol>.csv of gm.daily EQ_DAILY and CM_DAILY;
   (f) every stooq file S_<name>.csv that gm/panel.py asks for, when it exists (none today: stooq is switched off).
   Not in scope: monthly files (at most 3 observations dated in any calendar month), among them the 78 Yahoo monthly
   files (data entry D4), cb_de_10y_m.csv, cb_de_2y_m.csv, cb_ca_yields_legacy.csv, the FRED/OECD/BIS monthly files,
   French, AQR, World Bank, the manual MSCI file and the OECD SDMX files; and the card rule input files
   (card_inputs.FILES), which enter decisions only and keep their own staleness flag (strategy record item 9).
2. Calendar: NYSE days = the ^GSPC daily dates, as now. f(m) = the first NYSE day of month m.
3. A series is COMPLETE for earning month t when it holds an observation dated on or after f(t+1); otherwise it is
   EARLY for t. (This covers the month-end value of t and the next-day price on f(t+1); a local holiday at month end
   resolves when the source has passed it; no cutoff and no tolerance.) An EARLY series is STALE when its last
   observation is more than 14 calendar days before the run date.
4. Dead list: the 16 EIA files, last observation 2024-04-05 (they also end there on branch macro-data, and the live
   energy returns equal the frozen ones). A dead series is ignored while its last observation is that date. If it
   shows a later one, the markets it feeds (item 5) are held with the reason "dead source revived: <file>" and a
   health flag (id dead_source, level on); taking it back into the engine needs its own entry. A series not on this
   list that stops is EARLY in every later month until an entry deals with it.
5. Markets per series (a fixed table built by code; a superset, no "winning source" logic): Fed currency c -> the
   currency market of c (gm.panel.FXM) and every stock market quoted in c (gm.panel.EQUITY); DGSn -> bd_us_<n>y, DGS2
   and DGS10 also sp_us_2s10s, DGS10 also sp_us_breakeven10; DFII10, T10YIE -> sp_us_breakeven10; central-bank series
   (cc, n) -> the BONDS market (cc, 10) for n = 10 and the SHORT market (cc, n), DE also sp_de_2s10s; EIA root -> its
   gm.panel.EIA_ROOT market; Yahoo daily symbol -> its EQ_DAILY / CM_DAILY market; stooq file -> the markets of
   gm.panel's tables that read it (STQ_Y, STQ_FX by currency as for the Fed, EQUITY index fallbacks, COMMOD).
6. Effect, in tools/gm_live/record.py only, for every line that earns engine returns (book, base, trend, carry, econ,
   value, risk, c2r1, c3r2, c4r1, c4r5) and every live earning month t of the run:
   (a) the line is "held, not verified" when it held into t (position decided at t-1 not zero, the test of
       held_without_return, card positions included) a market of an EARLY series;
   (b) every engine line (book, base, trend, carry, econ, value, risk) is held when an EARLY series has no observation
       dated on or after f(t) (the positions of t-1 that earn t were set without it);
   (c) reason text, added to the line's other reasons: "daily source not complete for <t> (needs data dated <f(t+1)>
       or later): <series names, sorted, comma-separated>" and for (b) "; the decision of <t-1> was made before
       <series names> reached <f(t)>". No date of the day in the text, so the same early state gives the same text;
   (d) it is a month-level reason, but under amendment A1 an official row whose value has not moved beyond the
       restatement tolerance stays official whatever D5 says (as with the two gates);
   (e) when f(t+1) is not in the ^GSPC dates the existing reason "holding cut at the month-end" applies alone;
   (f) S&P 500 and cash keep their rules. Later runs restate by the existing rules (A1, A2); old rows are kept.
7. Decision and positions: unchanged (decision month rule, D4's settled-month rule, COVER, the positions gate). When
   any series is EARLY for the decision month, the health flag early_source (line all; level "waiting" when no
   EARLY series is STALE, "on" otherwise) names each EARLY series with its last observation date, the lines and
   months held, and says that the decision just published used these series and is restated when they are complete.
8. Data entry D4, item 5, changed in one point: a kind F month whose value comes from the daily file D_<symbol>.csv
   is appended to the store only when that daily file is COMPLETE for the month (item 3); until then the month is used
   in the run, not stored, and named open in the status. Nothing else in D4 changes; no stored value changes. Rows
   written with D5 keep a tool string ending in "-d4" (D4 item 8 reads that suffix).
9. Reported every run (status.md and the run's d4/ report folder): the D5 table (series, file(s), last observation,
   f(t+1) of each live month, COMPLETE / EARLY / STALE / dead, markets) and, per line and live month, the status with
   and without D5 (old beside new; D5 changes statuses, never a value).
10. Not changed: every file under gm/; the frozen record and its inputs (the frozen record's April 2024 energy returns,
    which end on 5 April because the EIA files stop there, stay as they are: locked, spent months); both gates and
    their thresholds; D3; D4 except item 8 here; the weekly estimate (its figures are estimates); the card lines'
    decisions; every verdict, pass mark and locked data set.
11. Known effects, accepted: on the run of the 4th the Fed's weekly file rarely reaches the new month's first trading
    day, so the engine lines will usually be held on the 4th and official on the 10th. December 2026: f(2027-01) =
    2027-01-04 and the Fed's week of 4-8 January appears on 2027-01-11, so the scheduled runs of 4 and 10 January
    cannot verify December; a monthly run started by hand on or after 2027-01-12 can, otherwise the run of 2027-02-04.
12. Old beside new at registration: (a) the months on record (2026-10, 2026-11) are complete under D5 with today's
    files: no status changes, to be shown by the dry run of item 14 (c); (b) test world with the Fed files cut at
    2026-11-23 (as on 7 December): the engine lines held for 2026-11, Carry and Value included; the card lines, S&P
    500 and cash official; (c) test world with the Fed files complete to 2026-11-30 but nothing on 2026-12-01: the
    same holds (the proposed cutoff would have passed it). The downloads of 7 December were not kept, so that run
    itself cannot be repeated.
13. Running count of rule changes after a result (7.14 item 6 (d)): 12 (11 + this entry; item 8 is part of the same
    rule and was written before any affected result). No deciding verdict, pass mark or locked data changes (only
    statuses and the timing of a store append), so the user's yes is not required; the user is told in plain words.
14. Before switch-on, in this order: (a) code by an Opus builder that neither proposed nor refereed D5, in tools/gm_live
    only, with tests T1-T15 of the referee's review section 5 (tests/run_tests.py ALL TESTS PASSED, including
    tests/gm_store_smoke.py and tests/gm_record_smoke.py); (b) an independent code check by an agent that neither
    proposed, refereed nor built it; (c) a dry run on the runner that writes nothing (`gh workflow run
    gm_live_d4_dry.yml --ref main`, read origin/gm-live-dry:status.md), result appended below this entry; (d) switch on
    before the scheduled run of 2027-01-04 (if the workflows need no change, switching on = merging the code after (a)-
    (c); any workflow change goes to all three copies of each workflow, with "[skip actions]").

## 7. In plain words

The proposal is right that the system was closing months on exchange rates that stopped a week early, and that such
months must not be called "official". But its test had three holes I could show with real numbers: it ignored the
extra day of prices the system uses after each month ends, it accepted a month that is one trading day short (which
is exactly what the Fed's weekly file looks like when a month ends on a Monday, as November did), and it treated a
file left over from an old download as fine. The corrected rule is simpler: a month only counts once every daily
price file the system uses has moved into the next month's first trading day. Checked against sixteen years of
history it would never have held back a single month, so it costs nothing there. In live use it means most months
will show "held, not verified" on the 4th and become official on the 10th, and December 2026 will need a run after
11 January because of the New Year holiday. It changes no number in the record, only the labels, so the user does
not need to approve it, only to be told.
