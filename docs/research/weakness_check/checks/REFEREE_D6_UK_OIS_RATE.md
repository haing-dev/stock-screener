# Referee: D6, UK 3-month rate from the Bank of England's 3-month OIS (SONIA swap) rate (fifth attempt for D2)

Date 2026-12-22. Referee: Opus agent that did not propose this and does not build it (TESTING_PROTOCOL 7.14 item 6 (b),
(c)). Proposal reviewed: docs/research/weakness_check/checks/PROPOSAL_D6_UK_OIS_RATE.md (commit c37b0b2).
Read: CLAUDE.md (block "(3) UK 3-MONTH RATE", the D2 lines, (11)); TESTING_PROTOCOL 7.10 item 2 and 7.14; gm/CHANGES.md
entries "data: UK and euro-area 3-month rates from the OECD's own data service" (E1, D2 attempt 2), "data: UK 3-month rate,
third attempt for D2, and the registered fallback" (with its RESULT), "fourth attempt" (with its STEP 1 RESULT), D4 and D5;
tools/gm_live/rates.py (check, ADOPTED, spliced, uk_stop_month, uk_fallback, LIVE_FROM, FILES), tools/gm_live/record.py
(engine_lines, the gb_rate flag), tools/gm_d2_check/ (d2_check.py 4.0.0, RUN.txt, mode.txt), .github/workflows/gm_d2_check.yml,
the gm_live / gm_week workflows and their copies, .github/workflows/gm_live_d4_dry.yml, tests/gm_d2_smoke.py; gm/panel.py
rate3m and its users, gm/signals.py rate users (read only). No value of the candidate was read or fetched by the referee
(the sandbox cannot reach the Bank of England) and no statistic of it was computed. Of the reference series
IR3TIB01GBM156N the referee counted rows only (see fact 7).

## 1. Facts verified

Correct as stated in the proposal:
1. The user's words of 2026-12-22, "sure, please pull what's needed,", in reply to the lead's question (CLAUDE.md (11)
   records the question as asked on 2026-12-21 and not answered then). That the question was asked "three times" is not
   in the repo; not material.
2. IR3TIB01GBM156N ends 2026-01 (branch macro-data-pin-264d0a2, file IR3TIB01GBM156N.csv: last row 2026-01-01) and gm/panel.py
   rate3m carries it at most 12 months (`r.ffill(limit=12).where(r.index <= last + 12)`, lines 368-370), so to 2027-01.
3. Attempts 1-4: IUMAJNB ended 2017-06; OECD SDMX GBR last observation 2026-02 ("not available"); Bank Rate mean absolute
   difference 0.315 > 0.25; DMO D2.2A error document, D2.2A-D / tender page "ShieldSquare Block". All as in gm/CHANGES.md.
4. Third attempt (c): run 48496324476, 132 months, last 2026-12, workbooks "OIS month end data_2016 to 2024.xlsx" and
   "..._2025 to present.xlsx" (sheet "3. spot, short end", maturity row 4, column D = 0.25 year) plus the latest daily file
   for 2026-12; the "2009 to 2015" workbook has no "spot, short end" sheet, so no month up to 2010-12: LISTED, not accepted.
   132 months ending 2026-12 = every month 2016-01..2026-12.
5. The fallback (third attempt item 4) is in force: from the 2027-02 decision fx_gbp, bd_gb_10y and st_gb_5y hold no
   position (record.py engine_lines: uk_stop_month inside spliced, then uk_fallback around the book, BASE, the four pods
   alone and the risk line).
6. The OECD monthly 3-month rate is a monthly average: the repo itself says so (gm/signals.py line 278 "OECD 3m rate:
   monthly average, published after t"; third attempt (c): "a month-end level, not a monthly average").
7. Overlap 2016-01..2026-01 = 121 months: the reference on branch macro-data-pin-264d0a2 holds a numeric value in each
   of these 121 months (count only, by the referee). The candidate's 132 months cover them if read as in run 48496324476.
8. Option B's effect (no official row changes) is correct in substance; see fact 12 for the exact months.

Wrong, incomplete or not verifiable:
9. "No value was printed" is true of status.md, but not the whole story: d2_check.py run_candidate writes the candidate's
   monthly file (cand_gb_ois3m.csv) whenever it read months, and the workflow commits everything in d2_out to branch
   gm-d2-check (`git add -A`). So run 48496324476 (07:31 UTC, 2026-12-10) pushed (c)'s 132 monthly values to that public
   branch; the probe run 48496799536 force-pushed over it about three minutes later (branch head f55dd22, 07:34 UTC). The
   repo records no reading of that file by any person or agent; the referee cannot prove it was unseen. Recorded in the
   entry; it does not block registration (no comparison with the reference was ever computed or printed), but the entry
   must say "registered BEFORE this data is read AGAIN", not "before any of it is read".
10. "So the three UK markets stay in the book": the splice moves a FOURTH market and several signals. rate3m("GB") is also
    eq_gb_ftse's local rate (gm/panel.py EQUITY "eq_gb_ftse": (..., "GB", ...), excess return lines 427-431; after
    2027-01 it would otherwise fall back to the US rate) and its dividend-yield carry (gm/signals.py line 424, G_EQ_RATE);
    it feeds GB bond carry (line 416, bd_gb_10y, st_gb_5y), GBP currency carry (line 419) and the UK monetary theme of
    Economic trend (line 278, 12-month change, z-scored). The entry names all of them.
11. Option A's description is wrong in one month. A rate month m is first used (a) by the excess returns of earning month
    m + 1 (panel.py `rate3m(cc).shift(1)`), (b) by the signals of decision m + 1 (signals.py lines 278, 416, 419, 424, all
    `.shift(1)`), and (c) at decision m only through whether it has a value (the fallback; attempt 3 item 4 timing). So
    with M = 2026-10 the earning-month 2026-10 rows would NOT change (they read the September rate, as the E1 recheck
    R-S3 already noted); what would change is the official earning-month 2026-11 rows of every engine line holding a GB-rate
    market and the published positions of decision 2026-11 (ledger rows, incl. the monetary column). Today's ledger
    (gm-live-record e67c6c9) holds decisions 2026-10 and 2026-11 and returns for earning months 2026-10 and 2026-11.
12. Option B, made exact: with M = 2026-12 the first changed objects are decision 2027-01 and earning month 2027-01, both
    published in February 2027. Decision 2026-12 (published from 4 January) does not change, because its signals read
    rate 2026-11 and its rate 2026-12 has a value either way (carried or spliced).
13. "The existing hand-started workflow": .github/workflows/gm_d2_check.yml also runs on any push to tools/gm_d2_check/**
    (so every build commit there must carry "[skip actions]"), and it reads the reference from branch macro-data, which
    macro.yml force-pushes on a push under macro/** (CLAUDE.md (6)). Today macro-data = 264d0a2 = the pin, but it can move.
    The check must read the pin branch macro-data-pin-264d0a2 (never moved, CLAUDE.md 3.13 (j)).
14. The code as it stands cannot carry the proposal: spliced() starts every adopted rate at LIVE_FROM = 2026-10 and reads
    FILES["GB"] = "oecd_ir3tib_GBR.csv" (the OECD name); uk_stop_month() finds only a TRAILING gap (last valid month + 1),
    so a missing month followed by present months would not trigger the fallback "at any decision month whose rate is
    missing" (the proposal's item 3); gm_live_d4_dry.yml is not one of the "three copies" and has its own EZ fetch step.
15. What IR3TIB01GBM156N measures after sterling LIBOR's end in 2021 is NOT recorded anywhere in the repo (searched: gm/,
    tools/, docs/, CLAUDE.md, macro/registry.py). Unknown. It does not invalidate the check (the check asks how far (c)
    is from the series the engine has used, whatever it was), but it means a gap in one era cannot be explained from the
    repo; hence the two gates of item 4 below, one of which covers the post-2021 era alone.
16. The web-search findings of 2026-12-21 (IR3TTS01GBM156N stale since 2018, Eurostat / ECB without the UK) are recorded
    only in CLAUDE.md; not verifiable from the repo; not material to this ruling.

## 2. Rulings on the seven questions

Q1, may it be registered at all. Yes, as a NEW data entry that openly changes two clauses of 7.10 item 2 after a result,
not as a quiet re-try. Plainly: after the third attempt printed for (c) only "132 months, last 2026-12, no overlap", this
entry (i) moves (c)'s overlap window from "up to 2010-12" to 2016-01..2026-01 and (ii) proposes to accept a rate that
departs from 7.10 item 2's definition (an interbank or bill rate). Why it is legitimate: 7.10 item 2 gives its own reason
for the window ("no 2011+ statistic before the holdout") and the holdout was spent on 2026-11-29; the third attempt's "no
overlap" carried no information about how close (c) is (it came from a missing sheet, and no difference was computed);
the third attempt itself named the route for (c) (the 7.14 item 6 procedure and the user's yes) and said only that a
departing candidate WITHOUT an overlap check is not offered. Why it is still a moved goalpost and must be counted: the
third attempt was registered on 2026-12-10, after the holdout was spent, and still wrote "up to 2010-12"; changing that for
this one candidate after its "no overlap" result is a rule change made after a result. So it counts at registration, and
the adoption of a departing definition counts again on adoption (as the third attempt said). The 2027-01 deadline of 7.10
item 2 was met by the third attempt's fallback; this entry is a replacement under that entry's last sentence ("a later
replacement needs a new entry before its data is read"), so it is not late.

Q2, the check. Window 2016-01..2026-01, every month (121); a comparison of two interest-rate series only, allowed in the
spent years. Bar 0.25 kept, applied twice: to the whole window AND to 2022-01..2026-01 (49 months). Reason: 72 of the 121
months are 2016-2021, when rates were near zero and any two short rates sit close; the whole window alone would let those
easy months carry a gap of more than one policy step in the era most like the live years; and because the reference's
own definition after 2021 is unknown (fact 15), the whole window keeps the LIBOR years in the test while the second gate
judges the latest years alone. 2016-2019 and 2020-2021 are reported, not gating. Month-end level against the OECD monthly
average: kept as registered in the third attempt (no new source, no new parsing rule; it is also what the engine would
read live). The mechanical gap (about half of each month's move, largest in 2022-23 and in September-October 2022) can
push either way in a single month and partly offsets the interbank-over-OIS basis when rates rise; on absolute
differences it raises the mean in expectation, so it makes the bar harder, not easier, for the candidate. Fixed now so the
outcome cannot be argued afterwards: no averaging of the daily file, no month left out, no adjustment, no re-run in another
form; a FAIL caused by fast months is a FAIL. "Available" stays as registered (an observation after 2026-01 and the last
within 3 months of the run), plus every month 2016-01..2026-01 present (else "FAIL (overlap incomplete)").

Q3, the splice month. Neither option as worded. M is fixed by a rule that guarantees no published row changes:
M = the month after the latest decision month on branch gm-live-record (latest.json "decision_month") at the commit that
switches D6 on, and never earlier than 2026-12. Today that gives M = 2026-12 (option B in effect). By fact 11 no published
decision, return or held row depends on a rate month at or after that M. Consequences: no row on gm-live-record is
restated by D6 at any switch-on date; the months before M keep the carried value they were recorded with. Level jump at
the splice (carried 2026-01 value replaced by a current one): acceptable without a rule. It corrects a stale carry rather
than adding an artefact; a level adjustment fitted on the overlap would be a parameter chosen in sight of the data (not
allowed). Its effects are stated and printed: excess returns use the new level from earning month M + 1; the UK monetary
theme's 12-month change straddles two series for 12 months (by about the printed mean signed difference); carry signals
move by the same basis. D4 / D5: the Bank's daily OIS workbook is a daily series the engine reads once D6 is on, but D5's
scope is a FIXED list built from gm/panel.py and gm/daily.py tables, so it is not covered by itself: the entry adds it to
D5 item 1 as item (g), with D5 items 3-7 applied unchanged (COMPLETE for earning month t when an observation dated on or
after f(t + 1) is held) and markets fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse. A month-end value counts as SETTLED (stored)
only when it is in the month-end archive or the daily workbook also holds an observation dated on or after f(m + 1). D4's
78-file store is not changed. Fallback: it must apply by itself at EVERY decision month whose rate is missing, which needs
per-month masking (fact 14) and a store, so that a failed download or a reset "latest" file cannot remove a month already
used. The weekly estimate uses the same code (run_lines) and stays an estimate.

Q4, the user's yes. Her answer suffices to register, build and run the check ("pull what's needed"). It is NOT the yes
that 7.14 item 6 (b) needs for adoption: that rule puts the yes after "the result under the old rule is printed beside the
new", the third attempt said (c) is printed "so that the user can decide", and her question named neither the moved window
(into the spent years), the second gate, the fourth market (eq_gb_ftse) nor the count. On a PASS the lead asks her once
more, in plain words, with the printed numbers; switch-on only after an explicit yes. The referee does not grant approval.

Q5, the count. +1 at registration (the window clause of 7.10 item 2 changed for (c) after its "no overlap" result) and +1 at
switch-on (the definition clause, as the third attempt said). Today: 13 -> 14 at registration -> 15 at switch-on, if no
other counted entry is registered first; if the seal-gap entry (or another counted entry) is registered first, each step
adds one to the count it states. The record page sentence (gm_site/web/record.html, "13 so far ... Of the eight since
then, six ... and two ...") is updated in the registration commit and again at switch-on, with the composition corrected
(one item: "moved the comparison window of the UK 3-month rate check into 2016-2026"; at switch-on: "adopted a UK 3-month
rate that is a swap rate, not an interbank or bill rate").

Q6, outcomes: entry item 7 below (every outcome has a consequence written now).

Q7, order and deadlines: entry items 11-12 below. The date that matters is the monthly run of 2027-03-04 (22:17 UTC):
it publishes decision 2027-02, the first one under the fallback. Switch-on before the run of 2027-01-04 gives M = 2026-12;
later switch-on moves M by the rule of Q3 and restates nothing, and after 2027-03-04 the UK markets simply sit out the
months already published under the fallback.

## 3. Verdict: APPROVED WITH CORRECTIONS

MUST (all are written into the entry below):
M1. Register as a new entry that states both changes of 7.10 item 2 and counts the window change at registration, the
    definition change at switch-on (Q1, Q5). The record page is updated at each step.
M2. Two gates: whole window 2016-01..2026-01 AND 2022-01..2026-01, each mean absolute difference <= 0.25 (unrounded); all
    121 months required; month-end level as registered, no re-run in another form (Q2).
M3. Reference = IR3TIB01GBM156N from branch macro-data-pin-264d0a2, not macro-data (fact 13).
M4. M by the rule of Q3 (latest published decision month + 1, never before 2026-12); no published row restated.
M5. Per-month fallback: the three UK markets hold no position at every decision month from 2026-10 at which rate3m("GB") as
    read has no value, and only at those months (fact 14). Identical to today's behaviour for a trailing gap (tested).
M6. Append-only store of SETTLED month-end values with a layout guard, pushed before the ledgers (D4's rule); stored months
    win over a later fetch.
M7. D5 scope item (g) for the OIS workbook, markets fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse; eq_gb_ftse and the signals
    named in every report (fact 10).
M8. A switch `--d6` in record.py and week.py (as --d5 was), carried first by the dry-run workflow; switch-on = adding it,
    with the fetch step, to the three copies of gm_live.yml and of gm_week.yml; gm_live_d4_dry.yml gets both too.
M9. The user's yes to adoption is asked AFTER the check's numbers exist (Q4).
M10. The earlier push of (c)'s values to gm-d2-check is recorded; wording "BEFORE this data is read again" (fact 9).
M11. Every build commit carries "[skip actions]" in its first line (a push to tools/gm_d2_check/** starts the check);
    the one check run is started by hand only after the code check approves.

SHOULD:
S1. Leave rates.check(), OVERLAP_END and the third attempt's code paths unchanged; the D6 check is a new function and a
    new d2_check mode ("d6"), so tests/gm_d2_smoke.py keeps passing as is.
S2. The check prints, dates only, each workbook's first and last observation date in both zips (the live completeness rule
    depends on how the "latest" file and the month-end archive are refreshed, which is not known from the repo).
S3. status.md names the source ("Bank of England, yield curve data") beside the candidate's monthly file on gm-d2-check.
S4. CLAUDE.md's D2 lines are updated at registration, at the RESULT and at switch-on.

What would have made me reject: a window or bar chosen after looking at (c)'s values; M = 2026-10 (it restates official
rows to bring in a departing source); adoption on the answer of 2026-12-22 alone.

## 4. The entry (paste unchanged as the FIRST entry of gm/CHANGES.md)

```
## data: D6, UK 3-month rate from the Bank of England's 3-month OIS (SONIA swap) rate, fifth attempt for D2 (proposed 2026-12-22 by the session lead, docs/research/weakness_check/checks/PROPOSAL_D6_UK_OIS_RATE.md; reviewed and corrected by the referee, docs/research/weakness_check/checks/REFEREE_D6_UK_OIS_RATE.md; registered BEFORE this data is read again; NOT IN FORCE until item 11 is done)
Why. IR3TIB01GBM156N, the registered UK 3-month rate, ends 2026-01 and gm/panel.py carries it to 2027-01. Four attempts
found no replacement that meets TESTING_PROTOCOL 7.10 item 2's definition (a 3-month interbank or bill rate of sterling);
the third attempt's fallback (item 4 of that entry) is in force: from the 2027-02 decision fx_gbp, bd_gb_10y and st_gb_5y
hold no position. The third attempt read candidate (c), the Bank of England's OIS (SONIA) spot curve at 3 months, for
132 months 2016-01..2026-12 (run 48496324476) and LISTED it: it departs from the definition and its overlap window (months
up to 2010-12) held no month. This entry changes two clauses of 7.10 item 2 for (c) alone, after that result: (i) the
overlap window moves to 2016-01..2026-01 (the holdout years are spent since 2026-11-29; the comparison is of two interest
rate series only, no return, position or statistic of any strategy), and (ii) on a PASS and the user's yes, a rate that is
a swap on the overnight rate, not an interbank or bill rate, becomes the UK 3-month rate from month M on. "Again": run
48496324476 wrote (c)'s monthly values to branch gm-d2-check (file cand_gb_ois3m.csv), force-pushed over about three
minutes later by run 48496799536; no comparison with the reference was computed or printed then, and the repo records no
reading of that file. No rule, weight, threshold, verdict or number of the frozen record changes; gm/ is not edited.
1. Candidate: exactly the third attempt's (c) (its item 1 (c): same two URLs, workbook names, sheet rule, maturity rule
   0.25 year or 3 months, value = the last observation dated in the month, newest workbook wins). No new source, no new
   parsing rule.
2. Reference: IR3TIB01GBM156N.csv from branch macro-data-pin-264d0a2 (a pin branch no workflow writes; 121 values in
   2016-01..2026-01, counted by the referee, no value read).
3. Available: as registered (an observation after 2026-01 and the last observation within 3 months of the run month).
4. Check (a new function; rates.check() and the third attempt's code are left as they are). Overlap = the months
   2016-01..2026-01 in which both have a value. PASS needs all of: available; all 121 months in the overlap; mean absolute
   difference (candidate minus reference, % a year, unrounded) at most 0.25 over 2016-01..2026-01; and at most 0.25 over
   2022-01..2026-01 (49 months). Reported, not gating: the same for 2016-01..2019-12 (48) and 2020-01..2021-12 (24).
   Fixed now, whatever the result: (c) is the month-end level and the reference a monthly average; in fast months the two
   differ mechanically; no month is left out, nothing is averaged or adjusted, and no other form of the check is run.
   What IR3TIB01GBM156N measures after 2021 is not recorded in the repo; the two gates cover both eras without needing it.
5. Run: once, in GitHub Actions, .github/workflows/gm_d2_check.yml started by hand (workflow_dispatch), after the code
   check of item 11 (b); tools/gm_d2_check/d2_check.py in mode "d6"; result to branch gm-d2-check (status.md, result.json,
   the candidate's monthly file, source named). A second run only after a CODE FAULT: the run ends with an exception in
   the repo's code, or status.md is not written, or the printed counts contradict the parse report (a workbook read with
   days > 0 that yields no month). A source that cannot be reached or read (HTTP error, missing file, missing sheet or
   column) is not a code fault. Between the two runs nothing changes but the faulty code (fixed, code-checked again).
6. Printed (status.md and the RESULT paragraph): run id, commit, tool version; reference branch and commit, its last month;
   each workbook read (name, sheet, maturity row, column, first and last observation date), whether the latest file was
   read or its error; candidate rows, first and last month, last observation date; available yes or no; for the whole
   window and each of the three periods: months (n of expected), first and last, mean absolute difference, largest
   absolute difference and its month, mean signed difference; the verdict; OLD BESIDE NEW: under the third attempt's rule
   "no overlap up to 2010-12: LISTED, not offered; fallback in force" beside this entry's verdict; and the candidate's
   values for every month after 2026-01 beside the carried value the engine uses now (the level at the splice). Nothing
   of any strategy line.
7. Outcomes and consequences, fixed now:
   (a) PASS -> the user is asked once more, in plain words, with the printed numbers (item 8); switch-on (item 11 (d)-(f))
       only after her explicit yes. Until then nothing changes and the fallback stays in force.
   (b) FAIL (any gate, or fewer than 121 overlap months) -> nothing changes; the fallback stays; no other candidate, window,
       bar or form is tried under this entry; the user is told; a later candidate needs a new entry (and is counted).
   (c) Not available -> as (b).
   (d) Code fault -> item 5's second run; a second code fault -> "not judged", consequence as (b).
   (e) PASS and the user says no, or gives no yes -> as (b) for as long as there is no yes; a later yes switches on by
       item 9 (M follows the published decisions, nothing restated).
   (f) After switch-on, a month missing (download failed, file late, the Bank stops publishing): the stored months stay;
       a decision month whose rate has no value gets the fallback at that month only (item 9 (e)); D5 holds the lines that
       earn with the series while it is EARLY (item 9 (f)); health flag gb_rate names the months.
   (g) After switch-on, the Bank changes its file layout: the parser finds no sheet or column -> as (f); the parser reads
       a different column (layout guard, item 9 (c)) -> no fetched month is used or stored that run, flag on. Reading a
       new layout needs a new data entry with a referee before its data is read.
8. The user's yes. Her answer of 2026-12-22 ("sure, please pull what's needed,") covers registering, building and running
   the check. Adoption needs her yes after the printed numbers exist (TESTING_PROTOCOL 7.14 item 6 (b): old result beside
   the new, then the yes; the third attempt: (c) is printed "so that the user can decide"). Her answer is recorded below
   this entry word for word, with the date.
9. Use after switch-on (tools/gm_live only; gm/ untouched; switch `--d6` in record.py and week.py, needs --store and --d5):
   (a) Splice: gm.panel.rate3m("GB") takes the D6 value for every rate month m >= M that has one; months before M keep the
       engine's own values (the carried 2026-01 value up to 2027-01); a month >= M without a D6 value keeps the carried
       value while one exists, else has none. No level adjustment. GB's start M and file name are D6's own constants
       (not LIVE_FROM, not FILES["GB"] = oecd_ir3tib_GBR.csv); E1 (euro) unchanged.
   (b) M = the month after the latest decision month on branch gm-live-record (latest.json, decision_month) at the commit
       that switches D6 on, never earlier than 2026-12. A rate month m enters earning month m + 1's excess returns, the
       signals of decision m + 1 and, at decision m, only whether the fallback applies; so with this M no published
       decision, return or held row is restated. Today M = 2026-12 (first changed: decision 2027-01 and earning month
       2027-01, published in February 2027).
   (c) Store: the monthly values (month, observation date, value, workbook) of SETTLED months from 2026-02 on are appended
       to rates/boe_ois3m_GB.csv on branch gm-price-store, outside D4's 78-file manifest (if D4's store code refuses a
       file outside its manifest, on branch gm-live-record under the same path; the builder states which and the code
       check confirms), append-only, never force-pushed, pushed BEFORE the ledgers (a failed push = ERROR, nothing
       recorded, as D4). SETTLED = the month is in the month-end archive, or the daily workbook holds an observation dated
       in the month and one dated on or after f(m + 1) (D5 item 2's NYSE calendar). A stored month is never replaced; a
       fetched value that differs from it by more than 0.005 point is printed; if more than half of the stored months
       present in a fetch differ by more than 0.005 point, the fetch is treated as unreadable that run (no fetched month
       used or stored; flag on). An unsettled month is used in the run, not stored.
   (d) Fetch: every run of gm_live.yml, gm_week.yml and gm_live_d4_dry.yml downloads the two zips into the raw store
       (continue-on-error).
   (e) Fallback, per month: for every decision month m from 2026-10 at which rate3m("GB"), as the live run reads it, has
       no value, fx_gbp, bd_gb_10y and st_gb_5y hold no position at m (volatility masked at m only); other months as
       usual. This is the third attempt's item 4 as written; for a trailing gap it is identical to today's code (tested).
       eq_gb_ftse keeps the engine's own rule (US rate when the local rate is missing).
   (f) D5: item 1 gains (g), the Bank's daily OIS workbook with the store, in scope for earning months t with t - 1 >= M;
       items 3-7 apply unchanged (COMPLETE for t when an observation dated on or after f(t + 1) is held, in the store or
       the fetch); markets fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse; not on the dead list.
   (g) Affected inside the engine, stated: the excess returns of fx_gbp, bd_gb_10y, st_gb_5y and eq_gb_ftse; GB bond carry,
       GBP currency carry, eq_gb_ftse dividend-yield carry; the UK monetary theme of Economic trend (its 12-month change
       straddles the two series for 12 months after M). Every line that holds these markets (book, BASE, the four pods
       alone, risk).
   (h) Health flag gb_rate: source and M, latest settled month, months under the fallback, unreadable fetch.
10. Not changed: every file under gm/; the frozen record; every month before M; E1; D4's 78 files and rules; D5 except item
    9 (f); the pass mark 0.25; the fallback rule (item 9 (e) implements it as written); every verdict.
11. Order (each step's result appended below, this text unchanged): (a) build by an Opus agent that neither proposed nor
    refereed D6: d2_check mode "d6", the check function, the store, `--d6`, per-month fallback, D5 item (g), flags, tests
    (new tests in tests/run_tests.py; tests/gm_d2_smoke.py unchanged and passing; ALL TESTS PASSED), commits with
    "[skip actions]" first in the message; (b) independent code check by an agent that neither proposed, refereed nor
    built it; (c) the one check run (item 5) and its RESULT; (d) on a PASS, the user's answer (item 8); (e) on her yes, a
    dry run that writes nothing (`gh workflow run gm_live_d4_dry.yml --ref main`, carrying --d6; read
    origin/gm-live-dry:status.md): M, the settled months, the D5 table with (g), and no published row changed; (f)
    switch-on: --d6 and the fetch step in the three identical copies of gm_live.yml (.github/workflows/,
    tools/gm_live/gm_live.yml.draft, tools/gm_live/workflows/gm_live.yml.d4) and of gm_week.yml, commit with "[skip
    actions]", full suite ALL TESTS PASSED on that tree; first live run under D6 appended.
12. Deadlines: none binding for safety (the fallback is in force and M follows the published decisions). To avoid any
    fallback decision, switch-on before the monthly run of 2027-03-04 (it publishes decision 2027-02, the first under
    the fallback); switch-on before the run of 2027-01-04 gives M = 2026-12.
13. Running count of rule changes made after a result (7.14 item 6 (d)): this entry adds one at registration (the window
    clause of 7.10 item 2 changed for (c) after its "no overlap" result): 13 -> 14 if no other counted entry is
    registered before it, otherwise the count stated by the counted entry registered just before it plus one; and one
    more at switch-on (the definition clause). The registration commit and the switch-on commit each state the number and
    update the sentence in gm_site/web/record.html.
RESULT paragraphs, each appended below in this order, each printing: R1 build (commits, tool versions, sha256 of the
changed files, test counts) and code check (file, verdict, corrections applied); R2 the check run (everything of item 6,
the verdict, the count); R3 the user's answer word for word with the date (only after a PASS); R4 the dry run (M,
settled months, D5 table, published rows changed: must be none) and the switch-on (commit, M, the count, the first live
run's id and statuses).
```

## 5. For the user, in plain words

The lead wants to use the Bank of England's 3-month swap rate as the UK 3-month interest rate, so the British currency
and bond markets can keep trading after February. I checked the proposal. It may go ahead, with changes:
- Your "sure, please pull what's needed" lets them fetch the data and run the comparison. It is not yet your yes to use
  the rate. If the comparison passes, you will be asked again, with the numbers in front of you.
- The comparison is stricter than proposed: the new rate must stay within a quarter of a percentage point of the old
  one on average over 2016-2026 AND over 2022-2026 alone, because the years of near-zero rates would make it look
  closer than it is.
- Nothing already recorded will be changed; the new rate only applies to months that have not been decided yet.
- The UK stock market is affected too, not only the three UK currency and bond markets.
- This counts as a change made after seeing a result: the count goes from 13 to 14 now, and to 15 if the rate is used.
- If the comparison fails, nothing changes: the UK currency and bond markets stop trading from the February decision,
  as already planned.
