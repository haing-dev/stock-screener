# CHECK_STEP2_BOARD: independent check of plan v1.1 step 2 (monitor board + time machine, monitor-1.0.0)

2026-12-06. Checker: Opus (independent; did not build). Commits checked: f08263a (registration), 019ce96 (code, data,
LSEG part, draft workflow, pages), c2c5673 (page integration). Read: plan v1.1 (1.1, 3.1, 3.4, 5, 9), GAP_TO_INVESTORS,
review_2026-12-04/, LICENCE_STATEMENT, CLAUDE.md LSEG size rule. Free data = branch macro-data (fetched 2026-11-01),
extracted to a private scratch folder. No network to the sources from the sandbox (proxy refuses FRED, Cboe, CFTC, Philly
Fed, FINRA, Ritter, multpl, SqueezeMetrics, fiscaldata): URLs were judged from known endpoints, not fetched.

## Verdict: APPROVED WITH CORRECTIONS

Registration came before the code, the registry equals the protocol table on all 85 rows, the truncation test passes
(also at mid-month cuts), hand-computed ranks match, no outcome statistic exists anywhere, and the LSEG side prints only
fifths, flags, counts, dates and formula texts. But three readings on today's board are wrong (two by data handling, one
by a release delay shorter than registered), the draft workflow would fail or hide failures, and the LSEG fifths are
routed into the public repo. M1-M4 block switching on the weekly refresh; M5 blocks committing the first LSEG report.

## What was checked and what passed

1. Registration before code. f08263a (18:38 UTC) holds MONITOR_PROTOCOL.md part 1 and the monitor-1.0.0 CHANGES entry;
   019ce96 (19:18) adds only section 1.8 "Build notes" (no rule changed; diff checked). A script compared every one of the
   85 registry rows with the protocol table on definition, direction, class, data start, source, delay, window and
   reference line: 0 differences. Classes 63 A / 11 B / 5 C / 6 L, 12 groups, as registered. Macro Compass 5.0.2 untouched.
2. Nothing chosen with sight of outcomes; no outcome anywhere. grep of macro/monitor, gm_site/web/monitor, the JSON keys:
   no return after a reading, hit rate, odds or forward field. The only market path is the S&P 500 month-end level
   (history "spx"), drawn as context; later months appear only when "Show what came next" is ticked (see S7).
3. Truncation test, re-run by me on macro-data with my own 12 cut dates (8 month-ends 1975-01-31 ... 2023-06-30 and 4
   mid-month dates 1987-10-19, 2001-09-14, 2020-03-16, 2025-04-09), full board built with the store's own as-of date:
   0 changed values, data months, scores or group scores in any complete month before each cut. The builder's
   truncation_real.txt reproduces. Limit: the test cuts raw data by observation date, so it cannot see a release delay
   that is too short (M3 passes it) nor a revised value (S1, S2).
4. Hand-computed ranks (own code from the raw CSVs, not the board's functions): baa, cpi, fed_gate, oil_12m, y10_12m at
   1987-09 / 2000-02 / 2008-08; vix at 1999-12 / 2008-08 / 2015-08; sahm and payrolls (class B, first release, lag 1) at
   1990-11 / 2001-06 / 2020-05. Values identical; ranks identical except cpi 1987-09 (62 vs 61) and oil_12m 2008-08
   (96 vs 95), explained: the board's grid starts 1950-01, so 12-month changes start 1951-01 (12 fewer readings). As
   registered ("month-end grid from 1950-01"); see N4.
5. Coverage reproduces exactly (both scripts on macro-data): before 19 / 24 / 27 of 43 by 1975 / 1990 / 2000; after
   43 / 48 / 54 of 73 A+B (57 by 2010, 62 by 2020). But see S8 (per-group target of the plan not met).
6. Rank rule = Macro Compass expanding percentile, ties half, 120-reading minimum, windows two / segments, group score
   from A and B only, >= 2 scored: code and smoke test agree. Greying in the time machine = score null (fewer than 120
   own readings) - correct on the pages (June 1992: flows "not yet ranked", jobless claims "no data yet").
7. Time machine JSON: 622 months 1975-01..2026-10 (complete months only), 715 KB raw (fine; ~0.9 MB encrypted site
   payload in total). Board readings per month = the code's output with the data cut at that month (point 3).
8. LSEG templates: MON1 13, MON2 17, MON3 6, MONW 23 formulas, one code and one field per formula, one sheet per market,
   a Check sheet, no stray sheets: within the user's size rule. PC lib computes ranks in the real-time past (same rule,
   tested equal to the board's), prints BUCKET lines that the parser refuses unless they hold only a fifth and a flag.
9. Pages: built the site with `python -m gm_site --preview` into scratch, served locally, Playwright (Chromium) at 1280
   and 390 px for index (monitor home), time-machine (stop "European currency crisis", two groups opened) and
   situations: no console error or page error, no sideways page scroll (scrollWidth = viewport). Plain words, readable.
10. tests/run_tests.py on main at c2c5673: exit 0, "ALL TESTS PASSED" (monitor smoke ok; tests/monitor_smoke.py alone
    prints "MONITOR SMOKE OK"). The smoke test's registry check compares direction, class, window and delay only; my
    script covered all 8 columns (point 1).

## Must-fix (blocks switch-on)

**M1. Real GDP growth (and nominal growth in y10_ngdp) mixes vintages on the ALFRED path - wrong numbers on today's
board.** macro/monitor/board.py:326-358 (quarterly_fr_growth, gdp_growth). Growth = first-release level of quarter q
over the first-release level of q-1, i.e. two different vintages; the 0.05 base-change test misses annual revisions.
From the stored GDPC1_FR: Q2 2024 = 22,918.7 (published Jul 2024), Q3 2024 = 23,386.2 (published Oct 2024, after the
Sep 2024 annual revision) -> board reading 8.41% for Q3 2024 (history 2024-11 .. 2025-01); the published advance growth
was about 2.8%. Today's tile: gdp 5.73% for Q3 2026, score 12 ("economy strong"), likely the same artefact after the
Sep 2026 annual update. y10_ngdp's 4-quarter nominal change has the same flaw (smaller, up to 1-2 points). The RTDSM path
(computed inside one vintage) is right but is a new fetch and is absent from the stored data, so the committed JSON uses
the ALFRED path everywhere. The registered definition is "growth ... as first published", which this is not.
Fix: log monitor-1.0.1 in macro/CHANGES.md first; make the fallback compute inside one vintage: real growth from the
ALFRED first release of A191RL1Q225SBEA (the published % change at an annual rate) and nominal 4-quarter growth from
RTDSM only (else grey), or fetch ALFRED all vintages (output_type 2) and compute within each. Rebuild the JSON. Add a
test: for a quarter whose previous level was revised between releases, the reading equals the within-vintage growth.

**M2. hh_equity reads a unit change in the source as a collapse - wrong tile and wrong flows group today.**
board.py:946-949. TFAABSHNO first releases change units at the 2025-07 observation (128,816 -> 141,233,623: billions to
millions) while HNOCEAQ027S stays in millions. Board value 31,050 (2025-09) -> 32.57 (2025-10); score 99 -> 0. Today's
tile: 33.96, score 7, fifth 1 ("very low": households lightly in stocks) where the true share is near a record high; it
pulls "Positioning and flows" to 27 (low). Fix: put both series on one unit before dividing (detect a x1000 step
between consecutive first releases against the latest series, as the base-change rule does, and rescale), show the
share in % (it is shown as 26,926 for 26.9%), and add a build check that refuses any B level series with a one-step
jump of more than x10 (see also S4). Rebuild.

**M3. mcap_gdp and hh_equity enter 1 month after the quarter; registered "3 months after the quarter".**
board.py:753 and :948 use `lag=1, quarterly=True`. The Fed financial accounts (Z.1) appear about 10-11 weeks after the
quarter, so the board and the time machine show each quarter about two months before it was public (example from the
committed history: the Q2 2026 reading appears from 2026-07, published in September). The truncation test cannot see
this. Fix: lag=3 for NCBEILQ027S_FR, GDP_FR (inside mcap_gdp), HNOCEAQ027S_FR, TFAABSHNO_FR, as registered (no version
change needed: code to the registration). Add the delay test of S11. Also show mcap_gdp in % (value 2,516 = 251.6%:
millions over billions).

**M4. Draft weekly workflow would fail at the raw-store commit and hides failed steps.** macro/monitor_week.yml.draft.
(a) Lines 66-68: `git config user.name/email` is set in the outer checkout, then `git init` creates a new repository in
cache/macro/raw/monitor and commits there with no identity -> "Author identity unknown" (reproduced), the job stops and
the board is never committed. Use `git -c user.name=monitor-bot -c user.email=... commit` as the status step does.
(b) Lines 59, 61, 63 pipe into `tee` / `tail` under the default `bash -e` (no pipefail): a failed fetch, build or smoke
test does not stop the job, so a broken board can be committed and dispatched. Add `shell: bash` (GitHub then uses
`-eo pipefail`) or `set -o pipefail`, and make the commit step depend on the build and the test (it does once (b) is
fixed). Everything else in the draft is sound: secrets FRED_API_KEY and SEC_USER_AGENT only through env, never echoed;
permissions contents+actions write (needed to dispatch gm_site.yml); concurrency group; pushes by GITHUB_TOKEN never
start other workflows, so macro.yml (push on macro/**) is not triggered, and "[skip actions]" covers a manual re-push;
gm_site.yml does not start this workflow (no loop); only derived JSON goes to main, raw files to monitor-data.

**M5. LSEG fifths are routed into the public repository.** board.py:24 and tools/bbgq/mon_lseg_from_report.py:239 write
macro/site_data/monitor/lseg_buckets.csv on main; board.py:1132 and :1159 copy the fifths into board_history.json and
board_now.json on main; the PC report (tools/bbgq/results/mon_lseg_v1.txt, normally committed) carries one BUCKET line
per indicator and month. The repo is public. LICENCE_STATEMENT: "not published (results only on the password-protected
site)"; plan 5.5: licensed readings "shipped encrypted"; plan 9: fifths "may reach the password site". A public,
month-by-month fifth series since 1985 is a publication outside the password site. Nothing has leaked yet (no report or
buckets file exists). Fix before the first mon_lseg_v1 report is committed: keep the BUCKET lines out of the committed
report copy (counts and dates only) and ship the fifths only inside the encrypted site payload (e.g. the PC job writes
the buckets file encrypted with the site key and gm_site decrypts at build, or the buckets stay off git and the site is
built from the PC), or record a new written statement from the user that public fifths are covered. Does not block the
free-data weekly board.

## Should-fix

S1. Monthly averages with registered delay "none" (GS10, TB3MS, GS1, GS2, FEDFUNDS, BAA10YM, AAA10YM, EX**US, TWEXMMTH;
registry.py rows curve, y10_*, fed_*, baa*, quality, em_fx, dollar_*) are published 1-3 business days after the month
ends. The time machine therefore uses October's average at the end of October, while the live board built on 1 Nov
shows September's (committed board_now: credit_priced data month 2026-09); the last time-machine row changes at the next
rebuild. The replay is slightly better informed than the live board was. Fix in a new version: month-end values of the
daily series (DGS10, DTB3, DGS1, DGS2, DFF, DBAA, DAAA, DEX..US) or delay "1 month" for the averages; meanwhile state it
in MONITOR_PROTOCOL 1.8.

S2. Other class B changes also mix vintages (payrolls, housing, m2, indpro; board.py:499-517, 597-600). Annual benchmark
and seasonal revisions (payrolls ~0.3-0.5% level each February; IP 1-2%) fall inside "now against k months earlier"
because each level is its own first release; the 0.05 break test catches only re-basings. m2 is registered "as known at
the time", which this is not. Fix in a new version: compute inside one vintage from RTDSM (EMPLOY, HSTARTS, IPT, M2,
RUC are in the real-time data set) or ALFRED all vintages.

S3. Put/call across the archive gap. board.py:982: a 21-reading rolling mean by count spans the 2019-10 -> first-live-
fetch gap, so the first live month averages 2019 and 2026 days. fetch.py:256-282 fetches only the last 10 days per run, so
a missed week leaves a permanent hole. Fix: time window ('30D', at least 15 days) and backfill from the last stored date
(cap 90 days) each run.

S4. Fetch overwrites without a sanity guard. fetch.py:55-68 (_save/_csv_rows) replace monitor/ files on any successful
download, and monitor/ shadows research/ and the Macro Compass layer (store.py:43). A truncated, re-based or re-unitised
download silently replaces history (M2 would have been caught). Fix: refuse (keep the old file, mark the manifest) when
the new file has fewer rows, starts later, ends earlier, or overlapping values differ by more than x10 / a set tolerance.

S5. SEC debt concepts mixed. board.py:190 de-duplicates on (cik, start, end) across LongTermDebt and
LongTermDebtNoncurrent (and across the two capex concepts), so a company's year-on-year change can compare different
concepts. Fix: per company pick one concept for the whole span (LongTermDebt if filed throughout, else Noncurrent; same for
capex) before de-duplicating. Not yet visible (SEC data not fetched).

S6. Page text vs reality. monitor.js:114 says "Data sources are refreshed every Saturday" while the workflow is a draft
and the board is as of 1 November 2026. Until switch-on: "Not refreshed automatically yet; data as of ...". Rebuild the
JSON after M1-M3 (today's board shows the M1/M2 errors in "The most stretched readings" and two group colours).

S7. Time machine hints at the future before the box is ticked. monitor.js:155 shades all 14 episode bands across the full
1975-2026 axis (the 2007, 2020 bands show at a 1992 date), and the stop list names later crises. Fix: draw bands only up
to the chosen month unless "Show what came next" is ticked; keep the stop buttons (navigation) but the shaded future is
not needed.

S8. Plan 3.1 target ("every group at least four real-time indicators from 1975") is not met: scored by 1975 inflation 3
(4 once core_cpi is fetched), global 2, priced 3, flows 0; flows has 1 by 2000 (coverage_step2.txt). Record this in
MONITOR_PROTOCOL 1.8 and say on the time-machine page that "Positioning and flows" is grey before about 2000.

S9. tools/bbgq/jobs/mon_lseg_v1.py:223-225 prints the exception message (300 chars) and the last traceback lines; a
conversion or index error can echo a cell value. Print the exception type and the failing line number only.

S10. MONW_weekly fixed dates: build_lseg_monitor.py hp() writes START:01-Sep-2026 END:31-Dec-2026 into the SOFR
HistoricalPricing blocks, so those roles stop in 2027. Use relative dates (as the DSGRID blocks do) or a rebuild note.
mon_lseg.role_series takes the first working block per role, which may splice different fields in history and weekly
(e.g. call vs put ATM volatility) until choices.csv is applied: build MONW with --choices before its first weekly use.

S11. Test gap: no test checks release delays. Add to tests/monitor_smoke.py: for each indicator, one invented observation
at a known month; assert the first grid month it appears in = that month + the registered delay (would have caught M3).

## Notes

N1. credit_priced value is 100x the registered scale (board.py:916 divides by vol in %, registered "vol / 100"); ranks
unaffected; fix the display.
N2. Data month: em_fx and yields_abroad store the newest input month (board.py:857, :869), protocol 1.3.3 says the
oldest; cape, ey_gap and erp store the price month, not the earnings month 6+ months back. Only "age"/"stale" are affected.
N3. calendar counts weekdays, not exchange trading days (holidays ignored); registered "trading days".
N4. 12-month changes start 1951-01 (in-grid data only); the "Data from" column describes the source, not the first board
reading. Harmless; could be said in 1.8.
N5. Some class A inputs are revised a little later (ICNSA advance -> revised next week; Ritter counts; Shiller E; French
industry returns). Acceptable; mention in 1.2's "never revised in practice".
N6. monitor-data (public branch) will hold raw third-party files (Cboe, SqueezeMetrics, AAII, FINRA, Ritter, Shiller).
macro-data already holds some; check the providers' redistribution terms or keep the store private-by-encryption.
N7. FRED key exposure: macro/fetch._get keeps 120 characters of a connection error; the observations URL puts series_id
before api_key, so the key falls just beyond the cut (manifest.json goes to a public branch). Safe today but fragile:
strip query strings from stored errors.
N8. MSPD request page[size]=10000 without a sort; ~22 rows a month fits until the late 2030s. Add sort=-record_date.
N9. Pages at 390 px: the "Data from" column of the opened indicator table is clipped inside its scroll box, the legend
wraps to "low / to high pressure", and the shared top navigation shows "Situat" cut off (base.html, step-1 owner).
N10. Fetch URLs could not be opened from the sandbox (proxy). Endpoints look right (Cboe daily_prices VIX/VIX3M/SKEW/VVIX,
equitypc archive 2006-2019, Cboe daily options JSON, CFTC deacot1986_2016.zip + yearly, Philly Fed routputMvQd /
noutputMvQd, fiscaldata mspd_table_1, SEC companyfacts, SqueezeMetrics DIX.csv). Ritter's monthly table link and the FINRA
xlsx link are scraped by pattern and may not match: the first dispatch's manifest will show; each source fails on its own
and keeps the old file.

## Plain summary

The board is built the right way: the list of indicators was fixed before the code, each reading uses only what was
public at the time, and replaying any past month gives the same answer however much later data is added. No results or
hit rates are shown. But three of today's readings are wrong: economic growth is overstated because two different
releases are mixed, the households-in-stocks figure broke when the source changed its units, and two quarterly Fed
figures are shown about two months before they came out. The weekly update script would stop at its first save, and the
licensed (LSEG) rankings are set up to land in the public code store instead of only behind the password. Fix those five
things, rebuild, and the board can be switched on.
