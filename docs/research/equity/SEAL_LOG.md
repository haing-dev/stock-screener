# Equity pod shop: seal log

The seal (plan v0.3 section 8.2). Sealed until the freeze: US months from 2011-01 to the seal end, and months outside
the US from 1990-01 to the seal end. **Seal end: 2025-12** (the last CRSP stock month found by the WRDS table check
on 2026-11-17). Months after it are never holdout.

Mechanism: every equity job reads through `tools/equity/wrds/eq_reader.py`, whose date and region limits refuse
sealed months; `tools/equity/seal_check.py` checks each job before it is sent and refuses direct table reads; only
the two seal-exempt jobs (scorecard, holdings) pass, each with a registered code hash. The lock id is the hash of
the reader, the checker and the list of exempt jobs. Allowed on sealed months before the freeze: structure checks
(counts, coverage, date ranges, identifiers), correlations with published series, estimation inputs of the live
book. Never a mean, Sharpe ratio, drawdown, stress result or chart of any portfolio, signal, factor or pod.

Lock id: 66a9d9c66e431ec6e52ef263197c1e02d316513f0d274b60bd4b37847f11dba0 from Addendum A (before: e680ca33c77ec51ed50372ec66e5733001cd4867adf1e692f88a4e2645015099, 2026-11-18; reader a99b5c80853e, checker 7fbfc654946e, exempt list f7f6560bc43c)

## A. Reads made before the seal existed
| When | What | Years | What was seen |
|---|---|---|---|
| 2026-10-30/31 | Triage screens on WRDS (`docs/research/triage_wrds/RESULTS.md`), train 2008-15, test 2016-24 | US 2008-24 | Returns of the three triage screens and their cells; factor loadings. No test passed; calls load on profitability |
| before 2026-10 | "Top performer" 13F pick test noted in crash-triage `pipeline/fit.py` | US 1998-2023 | Not in this repo; report to be found (biotech step B0.1) |
| 2026-11-15 | Biotech crash-triage re-run (`docs/research/equity/biotech_checks/2026-11-15`) | US biotech 2020-26 | Returns of triage calls against the biotech index |
| since 2026-10-22 | Live triage screens on free data (branch `triage-record`) | US 2024-26 | Live calls and marks |
| 2026-10-30/31 | Pulls kept on WRDS Cloud (`tri_*`, `bio_*` data sets: CRSP, Compustat, 13F, I/B/E/S extracts) | to 2026 | Data stay on WRDS; used only by the jobs above |
| 2026-11-17 | `eq_tables_v1`, `eq_tables_v2` | all | Metadata only: tables, columns, counts, date ranges |
| 2026-11-18 | `eq_precheck_v1` (counts only, through the reader's named checks; report `Screenerdata\runner\results\eq_precheck_v1.txt`) | design era 2001-10; 13F counts by year 2010-25 | Counts only: every delisting 2001-10 has a monthly return in its last month (5,402 of 5,402); manager-quarters without a first version: 20 in 2010, 1 in 2017, 0 otherwise; factors in decimals; 958 firm_ratio permno-dates with two book-to-market values |
| 2026-11-17 | `eq_match_v1` (phase A of the scorecard) | 13F from 2010-06 | Names and ids of filers and funds; per filer the number of quarters, positions and size. No return |

## B. Openings of the seal by the seal-exempt jobs
| When | Job | Code hash | Inputs | What came back |
|---|---|---|---|---|
| 2026-11-18 | `eq_sc_pull_v1` (pulls only; 3,177 s; base, CRSP and funds complete, 13F aggregates 2010-19 of 2010-25; report `scorecard_check/eq_sc_pull_v1_report.txt`), then `eq_sc_pull_v1b` | f7f542646da4... (input c77e38e77851...) | CRSP, 13F, firm_ratio, factors, CRSP funds, 2009-06 to 2025-12, stored on WRDS | Pull status lines only |
| 2026-11-18 | `eq_sc_pull_v1b` (first attempt stopped by the runner's 3-hour watchdog after its saves; retry printed ALL PULLS COMPLETE, 73 data sets, pull key 45671094f38c9a10, 6,542 candidate filers; report `scorecard_check/eq_sc_pull_v1b_report.txt`) | f7f542646da4... | as above | Pull status lines only |
| 2026-11-18 | `eq_scorecard_v1` (build + report: the opening of the seal; ran 243 s, 16:21 PC time, once) | f7f542646da4... printed at run time = registered (input c77e38e77851...; header input hash 1f58666e... is the module's own hash of the same table, reading 22; lock e680ca33...) | the stored `eq_sc_*` data sets | Section 8 only: 90 matched-investor rows, tiers, persistence, 25 filers and 10 funds without a document, counts. Report `scorecard_check/eq_scorecard_v1_report.txt`; results `SCORECARD_RESULTS_2026-11-18.md` |
| 2026-11-18 | `eq_scorecard_v2` CANCELLED BEFORE IT RAN at the user's request (the queued file was replaced by a metadata-only job `eq_scorecard_v2_cancelled`); no second opening. It was: (Addendum A, registered before the run; code check RUN) | 49adb08739090e36... (input c77e38e77851...; pull key 45671094f38c9a10; lock 66a9d9c6...) | the stored `eq_sc_*` data sets | Section 8 plus Addendum A lists only |
| 2026-11-19 | `eq_hf_pull_v1` (queued; hedge fund leaderboard, user request 2026-11-18, `HF_LEADERBOARD_REGISTRATION.md`; third seal-exempt job, entry `hf_leaderboard` in `seal_exempt.json`) then `eq_hf_v1` (report) | 04b59fd5b396... (lock cc6c2920...) | 13F first versions 2020-12..2026-03, CRSP msf_v2 2020-10..2025-12, s34names, stocknames_v2 (SQL aggregates per filer-quarter, stored on WRDS as `eq_hf_*`) | Per-filer statistics (top 250 of US + UK/Europe >= $1bn) and quarterly top-20 returns of 12 named validation funds |
| 2026-11-19 | `eq_hf_pull_v1` ran 3,153 s (ALL PULLS COMPLETE); `eq_hf_v1` report ran 08:27 PC (after a hung WRDS login, cleared by the watchdog); `eq_hf_v2` queued (report only, ranked on start-of-quarter weights = the website's method) | 04b59fd5... then 0f78ced5... | the stored `eq_hf_*` data sets | As registered |

## Plan v0.4 (2026-11-20): what the seal means from here
Registered in `V04_REGISTRATION.md` R3 (user decision of 20 Nov: tests on 2010-2025). US 2010-01 to 2025-12 is the
main test period, not a holdout. Returns of portfolios, signals and factors in those months are computed only by
the test desk's scripts in runs written to the trial log before they start; levels of company measures are open.
Still sealed until the freeze: every market outside the US 2010-2025, and US months from 2026-01. The WRDS reader
(`eq_reader.py`) and its lock are unchanged until the engine exists; the three seal-exempt jobs stay as logged; the
conviction holdings job (R2) will be the fourth, with its code hash entered before it runs.
- 2026-11-21: seal-exempt job 4 `universe_check` registered (V04_REGISTRATION.md A1): eq_univ_check_v1, CRSP listing
  levels 2009-2025 only (no returns); counts and at most 30 company names come back.
- 2026-11-21: `eq_univ_check_v1` ran (code 46e6bcdc...): rule not met, cause = matching key (V04_REGISTRATION.md A2).
  Logged bug-fix rerun `eq_univ_check_v2` queued (code 8c28d777..., same data, counts and at most 70 names).
- 2026-11-21: `eq_univ_check_v2` ran (rule not met: dead lists ended at S). `eq_univ_check_v3` queued: same code
  8c28d777..., input extended with DEADUS11-12 (V04_REGISTRATION.md A3).
- 2026-11-21: `eq_univ_check_v3` ran: rule met (A4). Seal-exempt job 5 `conviction_holdings` registered and queued:
  `eq_conv_v1` (code d9320b04...), 13F first versions + CRSP names / quarter-end prices 2009-12..2025-12, no returns.
- 2026-11-21: `eq_conv_v1` ran with a quarter-filter bug (counts void). Logged bug-fix rerun `eq_conv_v2` queued
  (code ad0dde91..., same data; ids added from v1's name search; V04_REGISTRATION.md A5).
- 2026-11-22: seal-exempt job 6 `reference_book` registered (V04_REGISTRATION.md A8; TRIAL_LOG.md T001): `eq_ref_pull_v1`
  (CRSP msf_v2 / dsf_v2 aggregates, CCM links, Compustat fundq, GICS history, I/B/E/S summary, CRSP names, FF
  factors, 2007-2025, stored on WRDS as `ref_*`) then `eq_ref_v1` (Batch 0: reference book v1 and the published-form
  checks of its measures, US 2010-2025; summary statistics only). Code c8705b6f... (1.0.1); lock ca2e3b04...
- 2026-11-22: `eq_ref_pull_v1` ran (215 s, all tables). `eq_ref_v1` stopped before any return (account join bug; counts and
  coverage only came back). Logged bug-fix rerun `eq_ref_v1b` queued: eq_ref 1.0.2 (code e5a7ee9c...), same stored data;
  lock 6243526a...
- 2026-11-22: `eq_ref_v1b` ran the stale 1.0.1 code (delivery error) and stopped before any return. `eq_ref_v1c` queued with
  1.0.2 (e5a7ee9c..., PC lib file checked byte for byte before queuing).
- 2026-11-22: `eq_ref_v1c` ran with 1.0.2 (52 s): Batch 0 = the first opening of 2010-2025 returns under plan v0.4 (reference
  book v1 and its 7 measures' published-form spreads; summary statistics only). Result note BATCH0_REFERENCE_BOOK_2026-11-22.md.
- 2026-11-22: `eq_saydo_v1` queued (eq_ref 1.1.0 c6021bb1..., V04_REGISTRATION A9): say-do tables from the stored `ref_*` data
  sets and `eq_conv_panel`; measure levels / ranks at the quarter before conviction purchases, aggregates of >= 20, masked
  ids; no return. Lock b7df559d...
- 2026-11-22: `eq_saydo_v1` ran (37 s): 4,573 conviction purchases, 3,405 in the universe the quarter before; aggregates of
  measure percentiles only (report `eq_saydo_v1_report.txt`, note `saydo/SAYDO_2026-11-22.md`). No return computed.
- 2026-11-22: plan v0.5 and V04_REGISTRATION A10 registered (scorecard W / R / C, investor form, fidelity gates), after
  T001 and the say-do tables, before any recipe, first flag or hit rate exists. Seal-exempt job 7 `construction_profile`
  registered: eq_prof 1.0.0 (code 10724979..., input 48b6a79f...), job `eq_prof_v1`; reads only `eq_conv_panel` (weights
  and flags; no price, no return). NOT queued yet (PC offline). Lock 2a48c8d1...
- 2026-11-22: `eq_prof_v1` ran (6 s): one line of 13F construction aggregates per investor (report `eq_prof_v1_report.txt`); no price or return read.
- 2026-11-22: roster rule v3 registered (V04_REGISTRATION A12). Seal-exempt job 8 `record_check` registered: eq_rec 1.0.0 (code d91c44c9..., input 47f32870...), jobs eq_rec_pull_v1 + eq_rec_v1; per-investor record lines only. Lock d55186bb...
- 2026-11-22: eq_rec_pull_v1 complete (60 quarters, 5,678 s); eq_rec_v1 ran (report eq_rec_v1_report.txt). eq_rec 1.0.1 (code be0e950e..., A12 item 7: own quarters need >= 1 holding; Mangrove 13534 listed) registered after seeing v1; eq_rec_v2 queued. Lock c05d02dd...
- 2026-11-23: eq_rec_v2 decisive (eq_rec_v2_report.txt). A12 item 8 (1-point margin; user picks Hohn, Sosin, Pilecki). eq_rec 1.1.0 (code 6681e2b8...) adds scan(); job eq_rec_scan_v1 queued (no new pull). Lock 97493cf7...
- 2026-11-27: A13: Kantesaria pilot reading; blind check v1 FAIL (pilot/verify/SCORE_v1.md); spec v1.1 after seeing the disagreements; re-extraction. No price, return or 13F read.
- 2026-11-27: blind check v1.1 FAIL (pilot/verify_v1.1/SCORE_v1.1.md); Kantesaria reading stopped per A13 item 4 pending the user. No price, return or 13F read.
- 2026-11-27: A13 item 6 (user): agreement bars reported, not stops; agreed rules + third reading of 41 disputes.
- 2026-11-27: Kantesaria card v1 + held-out test: 6/8 matched, 3 open buy-part contradictions -> FAIL (file not complete). No price, return or 13F read.
- 2026-11-27: A13 item 8 (user: don't stop): Kantesaria continues labelled held-out failed; batch 2 reading of 8 roster investors (22 documents), thin files labelled. No price, return or 13F read.
- 2026-11-27: A13 item 10: scorer reads number words (fixed after seeing Nygren 6/10; rescored all: Nygren 9/10). No price, return or 13F read.
- 2026-11-27: A13 item 11: compound number words (after seeing Druckenmiller 8/10); all files rescored, all pass planted. No price, return or 13F read.
- 2026-11-27: A13 item 13: recall spec v1 written before any recall number; job 9 'recall' to be registered with its code hash. No price, return or 13F read.
- 2026-11-27: A13 item 16: recall job 9 registered (eq_recall-1.0.0, code 20d8ca89..., lock 004bef34...). Jobs eq_recall_pull_v1 then eq_recall_v1. No result yet.
- 2026-11-27: A13 item 17: eq_recall 1.0.1 (code 710545c3..., lock 47b10112...) after the independent review; run job eq_recall_v1 uses 1.0.1.
- 2026-11-27: eq_recall_pull_v1: rc_funda, rc_fqx stored; rc_t10 failed (permission). A13 item 18: eq_recall 1.0.2 (pull fix); eq_recall_pull_v1b queued. No result yet.
- 2026-11-27: eq_recall_pull_v1b: rc_t10 failed again (no readable FRB table). A13 item 19: eq_recall 1.0.3 (code 146a05e7..., public H.15 DGS10 fallback); eq_recall_pull_v1c queued. No result yet.
- 2026-11-27: eq_recall_pull_v1c ALL PULLS COMPLETE (rc_t10 = public H.15 DGS10; frb.rates_daily also lists dgs10, the same series, not tried by 1.0.3's column rule). eq_recall_v1 queued (run, eq_recall 1.0.3).
- 2026-11-27: eq_recall_v1 RAN (A13 item 20): Kantesaria recipe v1 recall gate FAIL (recall 10.3%, lift 8.30, 90% [0.00, 17.57]). First recall number seen; revision round next.
- 2026-11-28: A13 item 21: eq_recall 1.1.0 registered (code db365158..., before any run): kantesaria_v2 + 7 batch-2 recipes (Sosin not measured), pulls rc_fqx2, rc_funda2, rc_ibes2, rc_idx; jobs eq_recall_pull_v2 then eq_recall_v2 (not queued). No result yet.
- 2026-11-28: A13 item 22: eq_recall 1.1.1 (code 46f9a1b8..., after the review of 1.1.0, before any 1.1.x result; 1.1.0 'reviewed, not run'): S1 unadjusted I/B/E/S (rc_ibes2u), S2 reference score on the recipe's own set, S3 Pilecki fallback, S4, N1 Li Lu own set, N5. Jobs eq_recall_pull_v2b then eq_recall_v2 (not queued). No result yet.
- 2026-11-28: eq_recall_pull_v2 (1.1.0 pull) ALL PULLS COMPLETE: rc_fqx2, rc_funda2, rc_ibes2, rc_idx stored (index-manager name match includes legacy State Street Research and BlackRock non-index entities; used only for within-sector ranks). eq_recall_pull_v2b (1.1.1, adds rc_ibes2u) queued.
- 2026-11-28: eq_recall_pull_v2b (1.1.1) ALL PULLS COMPLETE (rc_ibes2u 2,045,470 rows, unadjusted basis readable). eq_recall_v2 queued (run, 1.1.1).
- 2026-11-28: eq_recall_v2 RAN (1.1.1; A13 item 23): kantesaria_v1 reproduced; kantesaria_v2 PASS (not independent), nygren_v1 PASS (thin); druckenmiller, stahl, hohn, zlatev, pilecki FAIL; lilu_v1 output cut (not seen). eq_recall 1.1.2 (code c0d48367..., output split only); eq_recall_v2b queued. Pilot for the kill criterion registered: Kantesaria, Druckenmiller, Stahl.
- 2026-11-28: eq_recall_v2b RAN (1.1.2): all recipes identical to eq_recall_v2; lilu_v1 NOT MEASURABLE (14 purchases). Revision rounds (v2 recipes) written for Druckenmiller, Stahl, Hohn, Zlatev, Pilecki.
- 2026-11-28: A13 item 24: eq_recall 1.2.0 registered before the code (five v2 recipes; Stahl v2 on its own set; pulls rc_s34sec_<year>, rc_msf0; diagnostics). No v2-recipe number yet.
- 2026-11-28: eq_recall 1.2.0 code (9babac6e..., registered in A13 item 24 before it; 1.1.2 to code_history). Jobs eq_recall_pull_v3 then eq_recall_v3 (run_part part=3 only; not queued). No v2-recipe number yet.
- 2026-11-28: A13 item 25: eq_recall 1.2.1 (code eea7ef1b..., review fixes S1-S3; pull unchanged). eq_recall_pull_v3 queued; eq_recall_v3 after the pull.
- 2026-11-28: eq_recall_pull_v3 (1.2.0 pull, identical in 1.2.1) ALL PULLS COMPLETE: rc_msf0 193,675 rows; rc_s34sec 2009-2025 (2009 and 2025 partial years, as rc_idx). eq_recall_v3 queued (run_part part=3, 1.2.1).
- 2026-11-28: eq_recall_v3 RAN (1.2.1; A13 item 26): all five v2 recipes FAIL, every lift lower than v1. KILL CRITERION MET (1 of 3 pilot investors pass): no more recipes.
- 2026-11-28: A14: seal-exempt job 10 `history_scorecard` registered (eq_score 1.0.0, code 120556a7..., input 44f3d012..., lock 5bbb04bc...; TRIAL_LOG T002-T004). Job eq_score_v1 (4 steps; no pull; every input cut at 2025-12-31 on load). Not queued; no result yet.
- 2026-11-28: A14 item 13a: eq_score 1.0.1 (code 4dc86983..., review fixes S1, S3, S4; S2 printed as not run). eq_score_v1 queued (T002, T003, T004, summary).
- 2026-11-28: eq_score_v1 RAN (1.0.1; T002-T004 + summary; report scorecard_v1/eq_score_v1_report.txt). Era-rule bug found in the report -> A14 item 13b: eq_score 1.0.2 (code 3124cf2f...), rerun eq_score_v1b queued.
- 2026-11-28: eq_score_v1b RAN (1.0.2): only era verdicts differ from v1. T002 bar (R1 label); T003 Incubator; T004 Incubator (W2, early labels). scorecard_v1/SCORECARD_v1_2026-11-28.md.
| 2026-12-02 | `bhf_meta_v1` (metadata) then `eq_bhf_pull_v1` / `eq_bhf_v1` (biotech hedge fund leaderboard, user request 2026-12-02, `BIOTECH_HF_LEADERBOARD_REGISTRATION.md`; seal-exempt entry `biotech_hf_leaderboard`) | 85b28b482caa... (lock 4cf89030...) | 13F first versions 2020-12..2026-03, CRSP msf_v2 2020-10..2025-12 incl. siccd, s34names, stocknames_v2, stksecurityinfohist (ETF permnos) (SQL aggregates per filer-quarter, stored on WRDS as `eq_bhf_*`) | Per-filer statistics of US biotech filers, calendar-year returns, seed-list check, validation quarters of 5 named funds |
- 2026-12-02: A15: eq_score 1.1.0 (code ba97568f..., `recent` added; run_pod / summary unchanged). `eq_score_v2` queued (T003, T004: the last five years as a fresh start; reads the stored ref_*, rc_*, eq_conv_panel and hs_series data sets cut at 2025-12-31; stores nothing; descriptive, user request 2026-12-02).
- 2026-12-02: eq_score_v2 RAN 22:25 PC (1.1.0, 202 s): A15 five-year replay of T003 and T004; nothing stored; scorecard_v1/FIVE_YEAR_REPLAY_2026-12-02.md.
| 2026-12-03 | `eq_rhf_pull_v1` / `eq_rhf_v1` (natural-resources fund leaderboard, user request 2026-12-03, `RESOURCES_HF_LEADERBOARD_REGISTRATION.md`; seal-exempt entry `resources_hf_leaderboard`) | 539a3b1c6a03... | same tables as eq_bhf (13F first versions, CRSP msf_v2 incl. siccd, s34names, stocknames_v2, stksecurityinfohist) | Per-filer statistics of resource filers (any country), calendar-year returns, seed-list check, validation quarters of 5 named funds |
- 2026-12-03 eq_rhf 1.1.0 (0d2217b3...): resources sector widened to the energy and processing chain (registration addendum 1.1, user request after the 1.0.0 run); jobs eq_rhf_pull_v2, eq_rhf_v2.
- 2026-12-04 eq_shf 1.0.0 (e96c587e...): sector fund leaderboards (energy XLE, materials XME, financials XLF, tech XLK) for the Fund Tracker tabs (SECTOR_HF_LEADERBOARD_REGISTRATION.md); jobs eq_shf_pull_v1, eq_shf_v1.
- 2026-12-07 eq_shf 1.1.0: report part 10 generalists (no new pull; registration addendum 1.1); job eq_shf_v2.
- 2026-12-08: A16: eq_score 1.2.0 (code 3610d2ff..., `audit` + `ols_nw` added; run_pod / summary / recent unchanged). `eq_score_v3` queued (T003, T004: the whole 2010-2025 record re-read without a chosen window; reads the stored ref_*, rc_*, eq_conv_panel and hs_series data sets cut at 2025-12-31; stores nothing; descriptive, user request 2026-12-08).
- 2026-12-08: eq_score_v3 RAN 20:01 PC (1.2.0, 113 s): A16 whole-record re-reading of T003 and T004; nothing stored; CORRECTIONS_2026-12-08.md section 5.
- 2026-12-10: A19 purchase study (user request 2026-12-10; `purchases/PURCHASE_STUDY_SPEC_v1.md`, trial T005). Seal-exempt entry `purchase_study`: module eq_rev 1.0.0 (code b49d9d3bd32a..., input e1fa79cedd12...); jobs `eq_rev_pull_v<n>` (pull) and `eq_rev_v<n>` (report parts 1-5, positions, export of `eq_rev_positions` only). `seal_check.py` changed: an `export` step is allowed in a seal-exempt job for the data sets its entry lists under `export_names` (files for the user's own computer; never read by Claude). New lock id 7a5ecc09cebaa695... (eq_reader a99b5c80853e, seal_check bbbc56826cf9, seal_exempt d9e7f151479c). Reads: tfn.s34 first versions 2009-12 .. 2025-12 of 24 listed filer numbers (rev_s34), crsp.msf_v2 quarter-end price and share factor (rev_fac), crsp.stocknames_v2 names and tickers (rev_names), and the stored ref_* / rc_* sets, every one cut at 2025-12-31 on load. Output: statistics per investor and pooled; the named rows go to the user's PC only. `rev_meta_v1` (metadata only: filer names and filing counts, table columns, stored data sets) ran 2026-12-10 12:01 PC before the registration.
- 2026-12-15: A19 item 11: independent check of eq_rev 1.0.0 (`purchases/CHECK_EQ_REV_1.0.0.md`: APPROVED WITH CORRECTIONS) -> eq_rev 1.0.1 (code 436bb13779256284..., input unchanged e1fa79cedd12...; 1.0.0 was b49d9d3bd32a...), registered before any `report()` run. New lock id d87f18b3b5fcc6cf... (eq_reader a99b5c80853e, seal_check bbbc56826cf9, seal_exempt ca6e3a016456). `eq_rev_pull_v1` queued 2026-12-15 (pull() identical in 1.0.0 and 1.0.1); `eq_rev_v1` (report parts 1-5, positions, export of `eq_rev_positions`) queued behind it with the 1.0.1 file in the runner lib. No result yet.
- 2026-12-20: `eq_rev_pull_v1` ran on WRDS (2026-12-20 20:20 PC time, after the user's WRDS login; lib file = eq_rev 1.0.1, whose pull() is identical to 1.0.0): rev_s34 79,307 rows x 5, rev_fac 302,863 x 4, rev_names 87,839 x 5, ALL PULLS COMPLETE (52 s). Counts only; no holding printed. `eq_rev_v1` started 20:21 PC time.
- 2026-12-22: `eq_rev_v1` RAN on WRDS (finished 2026-12-21 19:07 PC time at the fourth attempt; attempts 1-3 broken off by PC sleep; eq_rev 1.0.1, lock d87f18b3b5fcc6cf...; 7 steps, 520 s): report parts 1-5 (statistics only), positions stored as `eq_rev_positions` (9,639 rows, 106 columns) and exported to the user's own computer (never read by Claude). Every input cut at 2025-12-31 on load (0 rows dated later). The report names investors and stays on the user's PC (sha256 fe891ef264fd43c8...ce36e23e1); this public repo holds pooled figures only (`purchases/PURCHASE_STUDY_RESULT_2026-12-22.md`, A19 item 12, T005 result). Local PC job `rev_workbook_v1` builds the user's named workbook from the exported file (counts only come back).
- 2026-12-22: A20 item 4 (verified criteria, trial T006): eq_rev 1.1.0 (code dcee55a9cf8c62f7..., input unchanged e1fa79cedd12...; 1.0.1 was 436bb13779256284...): function `industries` added (shares of purchases by GICS sector, industry group and industry, quartiles of the purchases' raw values and places; pooled and per roster investor; no return, no company, no row; cells of fewer than 3 purchases not printed); `pull()`, `report()`, `positions()` unchanged (smoke-test report output identical apart from the version in the part headers). Seal entry `purchase_study`: new job-name pattern `eq_ind_v<n>` -> `industries(load, save, out, part=1..9)`, no export. New lock id b39d650578591a70... (eq_reader a99b5c80853e, seal_check bbbc56826cf9, seal_exempt 7a6d910df49b). Reads only the stored sets of the purchase study (rev_*, ref_*, rc_*), every one cut at 2025-12-31 on load; stores nothing. Registered before the job ran; no result yet.
- 2026-12-22: `eq_ind_v1` RAN on WRDS (2026-12-22 12:09-12:16 PC time; eq_rev 1.1.0, lock b39d650578591a70...; 5 steps, 423 s): `industries` parts 1-5, statistics only (shares of purchases by GICS sector, industry group and industry; quartiles of the purchases' figures and places), every input cut at 2025-12-31 on load, nothing stored. The report names investors and stays private (sha256 98dcf0dc16c3167e...ed59c0f6); the public repository holds pooled counts only (`verified/VERIFIED_CRITERIA_RESULT_2026-12-22.md`, A20 items 9-10, T006 result).
- 2026-12-24: A21 forward purchase study (user's go 2026-12-24 for NEW_SYSTEM_PLAN_v0.1; `newsys/FORWARD_PURCHASE_STUDY_SPEC_v1.md` with amendments 1-3; trial T007). Seal-exempt entry `forward_purchase_study`: module eq_wf 1.0.3 (code 6f974c7907300b51..., no frozen input block); jobs `eq_wf_pull_v<n>` (pull: `wf_m_YYYYMM` 61 sets, `wf_h_YYYYMM` 60 sets, resumable) and `eq_wf_v<n>` (report: counts and pooled statistics only; no filer, no company, no single purchase). SEAL CHECK AMENDED the same day, before any run: (i) `imports_exempt`: an exempt module may import another exempt module when its entry pins that module's code hash and input hash (eq_wf imports eq_rev 1.1.0: code dcee55a9cf8c62f7..., input e1fa79cedd12...); the imported module needs its own entry, its input block is checked, no chains; (ii) Z5: an exempt module or its pinned import is refused when a second copy, a directory or a compiled file of the same name lies in a lib folder. Every earlier job keeps its PASS / REFUSED line (75 / 5 before and after); the two eq_wf jobs PASS. New lock id 1a2b8ff8ea59fc41... (eq_reader a99b5c80853e, seal_check c4cf6c551bc6, seal_exempt 903b4a6fdaf8; was b39d650578591a70...). Independent check on a copy with three planted defects: 3 of 3 found; four passes; pull and report approved on 1.0.3 (`newsys/CHECK_EQ_WF_2026-12-24.md`). The runner's `lib\eq_rev.py` was read back: sha256 8dcf46f3e187..., identical to the repository's. NOT QUEUED: the PC was off the bridge; no pull, no outcome.
- 2026-12-25: A21 RAN on WRDS. `eq_wf_pull_v1` (2026-12-24 06:46-07:01 UTC, 783 s: 61 sets wf_m, 60 sets wf_h; `v1b`, `v1c` confirmed "ALL PULLS COMPLETE"); `eq_wf_v1` (2026-12-25 02:01-02:03 UTC, 66 s; eq_wf 1.0.3 code 6f974c7907300b51..., lock 1a2b8ff8ea59fc41...): the registered report, counts and pooled statistics only, every input cut at 2025-12-31 on load (0 later rows). Report kept in the repository (newsys/study_run/eq_wf_v1_report.txt, sha256 e3f45ec9e900...): it names no filer and no company. Result: V04_REGISTRATION A21 item 7.

