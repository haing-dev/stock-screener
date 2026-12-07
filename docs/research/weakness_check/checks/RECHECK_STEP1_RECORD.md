# RECHECK_STEP1_RECORD: independent re-check of the strategy record corrections (plan v1.1 step 1)

Re-checker: a separate agent that did not build the record and did not write the first check. Read-only on the repo
(main 19b6f7b, plus the monitor track's f6f2929 and c93244e, which touch nothing in scope). Scratch was a private
folder. It held branch macro-data 264d0a2 (`git archive`), the real EA20 file from branch gm-d2-check
(cand_ez_EA20.csv), seven record runs, one weekly run, two site builds and Playwright screenshots. Nothing in scratch
was committed.

Scope: CHECK_STEP1_RECORD.md (M1-M4, S1-S13, the D3 ruling), then 648a70c (amendment A), a22851d, 13db576, 7ba44a7 /
ca8c03d (D2 run 1), and 21872fd / 82a9058 / 2939e68 / 19b6f7b (OECD SDMX entry, D2 run 2, E1 adopted).

## Verdict: APPROVED WITH CORRECTIONS

All four must-fix items and all thirteen should-fix items of the first check are fixed, or have a sound reason where
they are not. Amendment A and E1 were registered before their code and data. E1 was adopted as registered, and the
splice cannot change any month before 2026-10. In fact it changes nothing before 2026-11. D1 is not reinterpreted.
GATE R and GATE CONTINUITY reproduce to the last digit with and without the splice. tests/run_tests.py prints ALL
TESTS PASSED. The site builds, and the pages show no page error at 1280 px or 390 px.

One must-fix blocks the switch-on. It is a bookkeeping item and takes minutes to fix (R-M1). Once it is fixed, the
switch-on may proceed and needs no further check. D2 (the UK rate) does not block the switch-on. It is, however, the
largest open risk to the record. Its registration deadline is 2027-01 (section 7).

## MUST FIX (before the switch-on)

R-M1. The code that will run is not the code whose hash is recorded, and its version label did not change.
tools/gm_live/record.py:41 still reads `VERSION = "gm_live-2.0.0"`. This label is written into the `tool` column of
every returns.csv row and into status.md. Three different code states now carry it: 989c7d1 (sha256 9c3aa3bf...),
a22851d (bdfd49e9..., the hash recorded in gm/CHANGES.md:238) and 19b6f7b (now 810b82cb13fe5e4a..., changed by E1 and
not recorded). Three other files are in the same position:
- tools/gm_live/gm_live.yml.draft: recorded 17f4c9b6..., now 72ea5b4981697c38...
- tools/gm_live/gm_week.yml.draft: recorded 88ebadce..., now f3e14c11c8662b54...
- tests/gm_record_smoke.py: recorded 7f5956b4..., now 84cc4430c315a6da...

tools/gm_live/rates.py (90b9859ee875d945...) and the d2_check v2 (d0d012a80a7891aa...) are not recorded at all. The
first ledger rows the switch-on writes must name code that the record identifies.

Fix, in the switch-on commit or just before it:
1. Bump record.py:41 to a new label, for example gm_live-2.1.0 (gm_live-2.0.0 + amendment A + E1), and mention it in
   the draft's header comment.
2. Append one line to the E1 RESULT paragraph in gm/CHANGES.md (line 36 onward) with the sha256 of the files that will
   run: record.py, rates.py, week.py, the three drafts and the two smoke tests.

No number changes.

## SHOULD FIX (none blocks the switch-on)

R-S1. When E1 is in force, the health flag no longer mentions the German series. record.py:524-526 replaces the S7
text with an "info" line. bd_de_10y still reads IR3TIB01DEM156N directly through rate3m("DE"), with the 12-month carry
(panel.py:358-370). E1 does not cover that market, and 7.10 item 2 lists it. Fix: add "German series latest month %s
(bd_de_10y reads it directly)" to the info text, and raise the flag to "on" once the decision month passes the German
series' last month.

R-S2. S10(b) is closed for the book sentence but not for Trend. gm_site/web/strategy.js:9 still types "in all 61
markets". Take the number from the data, as bookOne() does, or drop the count.

R-S3. The E1 wording differs slightly from the code. Entry item 5 (gm/CHANGES.md:30) says "for earning months from
2026-10 on". rates.spliced replaces RATE months >= 2026-10. Because every use of the rate is lagged one month
(panel.py:427/478/504/511 `.shift(1)`, signals.py:278/416/419/424), the first affected values are the 2026-11 earning
month and the 2026-11 decision. This is the conservative reading, and it agrees with the entry's own sentence "months up
to 2026-09 keep the values of the frozen record". Add one sentence to the RESULT paragraph that says so.

R-S4. The weekly window's start date is labelled with a Saturday. week.json reports `week_from` = the day after the
previous Friday (for example 2026-10-24 for the week of 2026-10-26..30). The page prints "last week 2026-10-24 to
2026-10-30". Print the first trading day of the week instead. This is cosmetic.

R-S5. Stale comments in the drafts. gm_live.yml.draft lines 9-12 still say "run tools/gm_live/live.py: the continuity
gate decides". gm_week.yml.draft line 2 says "NOT switched on". Two options:
- Copy the drafts exactly as they are. The S13 test compares gm_live.yml with the draft byte for byte, so this is
  safe.
- Fix the comments in the draft FIRST and then copy. Editing the comment only in the copy breaks the S13 test.

## NOTES

N1. The first check's items, one by one, against the code at 19b6f7b:
- M1: fixed. build.py:59-61 MONITOR_ALT reads both spellings. The monitor track has since renamed its fragments to
  time-machine.html and track-record.html (c2c5673). The page key is the fragment stem. tests/gm_site_smoke.py:62-70
  checks the contract against the real folder. 13db576 hands monitor pages to renderMonitor (pages.js:141). In both of
  my builds, Time machine renders the monitor's content. Situations and Track record render the monitor's own "being
  built in step 3" text, which is that track's content and not the site fallback.
- M2: fixed. The smoke test builds the v5 checks against an empty monitor folder (gm_site_smoke.py:141-144). The full
  suite passes.
- M3: fixed. strategy.js:55-57 shows "covers N%" under each estimate, with a tooltip, and greys the estimate below 50%.
  The * note explains it.
- M4: fixed. write_lines (record.py:633-647) writes only on a positions PASS and otherwise carries the previous file.
  The draft copies the previous lines.json into live_out (draft :73). lines.json carries "positions_gate" and
  "decision".
- S1 (A1): fixed. unchanged_official (record.py:388-392) and compute_returns:419-421 keep an unchanged official row.
  A held row whose value is unchanged still gets the run-level checks. That is stricter than a literal reading of A1's
  first sentence, and it agrees with its second.
- S2 (A2): fixed in differs:359.
- S3 (A6): fixed on the PASS path (record.py:752-758). On a positions FAIL, live.py writes no such lines either, so
  this is unchanged.
- S4 and S5 (A3): fixed (record.py:120-127, 423-426, 790-800).
- S6: fixed. Flag text record.py:515-518, two D2 attempts (section 7).
- S7 (A7): fixed. Flag text :528-531.
- S8 (A8): fixed. Count 7, then 8 with A1. E1 is counted as unchanged at 8, which is correct: E1 is a new data entry
  registered before its data and judged by the 7.10 item 2 bar. It is not a pass-mark change.
- S9 (A4): fixed. week.py:153 uses live.decision_month. The cron is "41 13 * * 2". The window is the last complete
  week.
- S10(a): fixed. watchOne() builds the sentence from strategies.json statuses: c2r1 and c4r1 "watch list
  (Incubator)", c3r2 and c4r5 "watch list (undecided)". It renders correctly.
- S10(b): partly fixed (R-S2).
- S11: fixed. strategy.js:59-62 shows "†" and "n/a".
- S12: fixed. record.py:844-848 writes an error health.json. The draft's Status step copies health.json on always().
- S13: fixed. gm_record_smoke.py:216-222 accepts gm_live.yml == the draft.
- N3 (order of the CHANGES paragraphs): applied.
- N9 (mobile navigation shows "Situat" at 390 px): not changed. It is a note only, and still true.

N2. Order of work:
- 8827d19 (check) 19:35:33, then 648a70c (amendment A text only) 19:42:57, then a22851d (code) 19:58:29.
- 7ba44a7 (D2 run 1 trigger) 20:12:17, then ca8c03d (result) 20:12:55.
- 21872fd (OECD SDMX entry, text only, CHANGES.md) 20:19:32, then 82a9058 (check v2 + splice code, with
  ADOPTED = {"GB": False, "EZ": False}) 20:20:55, then 2939e68 (run 2 trigger) 20:21:02, then run 47697086958 at 20:21
  UTC, then 19b6f7b (result; ADOPTED EZ = True) 20:35:49.

Each registration precedes its code, and each code precedes its data. The candidate order in d2_check v2 (GBR, then
IUDBEDR; EA20, then EA19, then EA) is the registered order. The E1 adoption follows its item 5 exactly: in-process in
tools/gm_live, gm/ untouched, the file fetched by both live drafts with continue-on-error, and a missing file keeps
today's behaviour and raises the flag (verified in run C below). E1 passes 7.10 item 2 on definition: EA20 IR3TIB is
"a 3-month interbank rate of that currency", and it is the OECD series itself (identical on 204 overlap months).

N3. D1 is not reinterpreted. The D1 result paragraph and its failed verdict are unchanged. The info flag no longer
repeats "D1 failed", which is fine, because E1 now supplies the euro rate.

N4. The 2026-12-03 gm_d2_check.yml stays in .github/workflows. It runs only on a push to tools/gm_d2_check/** or by
hand, and only force-pushes branch gm-d2-check. A re-run would overwrite that branch, but the run ids are recorded in
gm/CHANGES.md. Keep it for the next D2 candidate, then remove it.

## Re-run of the gates on the free data (macro-data 264d0a2, --today 2026-12-06)

| Run | Store | Decision month | GATE CONTINUITY | GATE R | Returns rows |
|---|---|---|---|---|---|
| A | as is | 2026-09 | PASS, corr 0.99586 | 12 of 12 PASS | 0 |
| B | + real EA20 file (research/oecd_ir3tib_EA.csv = gm-d2-check cand_ez_EA20.csv, 395 rows to 2026-11) | 2026-09 | PASS, corr 0.99586 | 12 of 12 PASS, identical to A | 0 |
| C | + one invented TB3MS row 2026-10 (research/TB3MS.csv) | 2026-10 | PASS | identical | 12 for 2026-10 |
| CE | C + real EA20 file | 2026-10 | PASS | identical | 12 for 2026-10 |

GATE R per line (A, B, C and CE are all identical): book corr 0.99586 (largest 0.01136, mean 0.00135); base 0.99587;
trend 0.99570; carry 1.00000; econ 0.99780; value 0.99266; c2r1, c3r2, c4r1 and c4r5 identical (174, 110, 57 and 115
non-zero months); spx and cash identical. These match the builder's figures and the first check's N1 to the last
digit.

Run C against run CE:
- ledger.csv.gz, lines.json and returns.csv are identical.
- In both, the ten lines are "held, not verified" ("holding cut at the month-end"), and spx and cash are official.
- Health flag ez_rate is "on" in C (no file) and "info" in CE.

Adversarial splice test (scratch script: run_lines with no EA file, against an EA file that has 50.0 in EVERY month
1990-01..2027-06, on store C):
- No cell changes at or before 2026-09 in any of: panel returns R, book pos, vol and net, the pos and net of base,
  trend, carry, econ and value, the econ and carry signals, and the twelve lines.
- The first differing month is 2026-11 everywhere, because of the one-month rate lag.
- The value signal and the card lines never change.

So the splice cannot reach the frozen record, GATE R, GATE CONTINUITY or the 2026-10 earning month.

## The drafts (item 4)

The three drafts are safe to copy into .github/workflows as they are, after R-M1:
- gm_live.yml.draft:
  - Secrets: only FRED_API_KEY and GITHUB_TOKEN.
  - Runs record.py.
  - An error (exit 2 under pipefail) skips the Record step. The Status step still publishes the error status and
    health.json.
  - The Record step checks both ledgers append-only before it copies them, pushes with retry, and verifies with
    ls-remote.
  - A positions FAIL leaves latest.json untouched on the branch and carries lines.json.
  - The `[ -f x ] && cp` loops do not trip `bash -e`: I tested this. The loop is never the last command of a step.
- gm_week.yml.draft: Tuesdays 13:41 UTC, no push trigger, force-pushes only gm-live-week, dispatches gm_site.
- gm_site.yml.draft: copies returns.csv, lines.json, health.json and week.json if present. Each is optional, so a
  missing branch leaves the page saying what is not there yet. The rest is unchanged from today's gm_site.yml.

Nothing else is needed for the 2027-01-04 run:
- The live_* files are git-ignored (.gitignore:17-21).
- No new secret is needed.
- tests/run_tests.py passes after the copy (S13).
- The live branch gm-live-record exists and holds positions through the 2026-11 decision. record.py's positions part is
  live.py's, so it continues that ledger, and returns.csv starts fresh on the first run.

Expect the first run after the switch-on to record 2026-10 and 2026-11 (or through 2026-12 on 2027-01-04). Any month
missing a commodity bar from November (N5 of the first check) shows as "held, not verified".

## Site (item 5)

Two local preview builds (gm_site-5.0.0, monitor fragments and macro/site_data/monitor/*.json included):
- A: as today's workflow would build it (live ledger from gm-live-record only).
- B: with returns.csv, lines.json and health.json from run CE and week.json from a week.py run as of 2026-10-31.

I loaded index, time-machine, situations, track-record, book, watch, trend, carry, value and econ with Playwright
(Chrome) at 1280 and 390 px in both builds:
- No page error and no console error in either build, except one favicon 404 on the first load (the local server has
  no favicon; it is not a page error).
- No horizontal scroll: scrollWidth = viewport at both widths on every page.
- The navigation marks the current page on all ten.
- The monitor pages carry mon-root and render through renderMonitor.

Build B shows:
- the coverage under each estimate (book 34%; carry 2% and greyed);
- "†" on held months, with the reason in the tooltip;
- the watch sentence from the data.

## Tests (item 6)

`python3 tests/run_tests.py` on main 19b6f7b: ALL TESTS PASSED (exit 0).

## D2, the UK 3-month rate (item 7)

State: OPEN. No registered candidate has passed.
- Run 1: BoE IUMAJNB ended 2017-06, so it is "not available" (mean absolute difference 0.485 would also fail).
- Run 2 (a): OECD SDMX GBR IR3TIB is identical on 300 overlap months, but the OECD itself stopped it at 2026-02.
- Run 2 (b): Bank Rate IUDBEDR has a mean absolute difference of 0.315 > 0.25. It also departed from the definition.

7.10 item 2 requires a replacement to be registered before 2027-01, which is about 3.5 weeks away. Each further
candidate needs a new entry before its data is read. Candidates I have NOT verified that fit the definition ("a 3-month
interbank or bill rate of sterling"):
- the 3-month point of the Bank of England's OIS (SONIA) spot curve, monthly, from its yield-curve archive;
- the UK DMO's Treasury bill average tender yield, 3-month.
Both can be checked by the same one-off workflow.

What happens from the 2027-02 decision if nothing is done. I checked this by simulation: I cut IR3TIB01GBM156N at
2025-06, which moves the same cliff 19 months earlier, into the store's window.
- The 12-month carry ends after 2027-01. The 2027-02 decision is still made normally, using the January rate.
- The 2027-03 excess returns of fx_gbp, bd_gb_10y and st_gb_5y are missing (rate month 2027-02 is empty and every use
  is lagged one month). eq_gb_ftse falls back to the US rate and keeps a return.
- In the simulation the engine does NOT drop the three markets:
  - book, base, trend and econ keep non-zero positions in them every later month;
  - value keeps fx_gbp (about -0.44);
  - only carry sets them to zero, from the decision after the first missing rate.
- Each of those positions earns 0, but it still uses risk.
- So from earning month 2027-03 onward, every month of book, base, trend, econ and value is recorded "held, not
  verified" ("held without a return: bd_gb_10y, fx_gbp, st_gb_5y"; value: fx_gbp). The book loses its official record
  for good. Carry is held only for 2027-03. The four card rules are not affected.
- The first run that shows this is the one on 2027-04-04.

This contradicts 7.10 item 2's statement that the markets "leave live positions". If no candidate passes, the record
needs a registered fallback before 2027-01. For example: from the first decision whose next-month rate is missing, the
three markets are set to zero in every line, and the change is counted under 7.14 item 6. Otherwise it needs the user's
decision. Either way, the user should be told now.

## Tokens used

About 175k (one re-checker agent, Opus).

## In plain words

The fixes asked for in the first check are all in, and they work:
- the monitor pages show their own content;
- the test suite passes;
- the Saturday (now Tuesday) estimate shows how much of the portfolio it covers;
- a failed monthly check no longer puts unchecked holdings on the site.

The new euro interest-rate source is the OECD's own series, and it matches the old one exactly. It was registered
before anyone looked at it, and it cannot change anything up to September 2026. Re-running the checks with and
without it gives exactly the same results.

One small thing must be done before switching on: give the code a new version number and write down its fingerprints.
Three edits since the last record still carry the old label.

The UK interest rate is still unsolved, and the deadline is the end of December. If nothing is done, from March 2027
the main book still holds three UK positions it can no longer measure. Every month after that would be marked "not
verified".
