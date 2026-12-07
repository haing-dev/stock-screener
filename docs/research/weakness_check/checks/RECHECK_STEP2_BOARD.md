# RECHECK_STEP2_BOARD: independent re-check of the monitor-1.0.1 corrections (step 2 board + time machine)

2026-12-07. Re-checker: Opus (independent; did not build, did not write the first check). Commits checked: f6f2929
(monitor-1.0.1 registration), 9d64f8c (code, tests, board JSON), fb01627 (smoke test reads the part-1 table only).
c93244e (step 3 registration) only checked for not breaking part 1. Data: branch macro-data extracted to a private
scratch folder. No network to FRED / ALFRED / Philadelphia Fed from the sandbox (proxy refuses), so the new fetches
(A191RL1Q225SBEA first release, RTDSM workbooks) could not be pulled; M1 was checked on invented vintages plus the
committed board.

## Verdict: APPROVED WITH CORRECTIONS

M1, M2, M3 and M5 are fixed as claimed and as registered; the truncation test reproduces 0 changes; the committed JSON
rebuilds byte-for-byte from macro-data; tests pass; pages build and render without console errors. One must-fix remains
in the draft workflow (M4 follow-up): copied as is, its test step fails every week, so the board would never be
refreshed. Fix that one line, then switch-on may proceed. Nothing here blocks committing the first sealed LSEG report.

## Must-fix (before the weekly workflow is switched on)

**R-M1. The draft workflow does not install `cryptography`, which the test step needs.** macro/monitor_week.yml.draft:56
installs `pandas numpy requests openpyxl xlrd` only; tests/monitor_smoke.py:461 imports
`cryptography.hazmat.primitives.ciphers.aead.AESGCM` (the M5 cross-check of the PC cipher). Reproduced in a clean venv
with exactly the draft's packages: 44 checks ok, then `ModuleNotFoundError: No module named 'cryptography'`, exit 1. With
pipefail (correctly added) the "Check" step fails and the board commit and site dispatch never run: the failure is safe
(nothing broken is committed) but the board would stay frozen and every run would be red. Fix: add `cryptography` to the
Install line (or `pip install -r requirements.txt numpy xlrd`, which already lists it). Verified: the same clean venv plus
`cryptography` gives 56 ok, "MONITOR SMOKE OK", exit 0 (pandas 3.1.2).

## What was checked and passed

1. Registration before code. f6f2929 (02:17 UTC) holds the macro/CHANGES.md monitor-1.0.1 entry and the protocol text
   (1.2, 1.3 items 4b/6/9, 1.5, new 1.9, rows gdp / y10_ngdp / mcap_gdp / hh_equity); 9d64f8c (02:52) brings the code.
   The only text added with the code is one CHANGES line (RTDSM quarters at least 2 months old: code brought to the
   registered delay, no definition change): acceptable. My own script compared all 85 registry rows with the part-1
   table on all 8 columns (definition, direction, class, data start, source, delay, window): 0 differences. VERSION =
   monitor-1.0.1. c93244e (part 2) adds text after "# Part 2" only and did not change part 1; fb01627 correctly limits
   the smoke test's table read to part 1.
2. Not-done items and reasons (S1, S2, N3, N4, S8 recorded in 1.9 as known limits; no definition silently kept): sound.
   S1/S2 need a new version and new data (RTDSM / ALFRED all vintages); stating them is what the first check allowed.
3. M1 (growth inside one vintage). Code: board.py gdp_growth / alfred_growth / calc_rtdsm. Real growth = RTDSM inside
   one vintage, else the ALFRED first release of A191RL1Q225SBEA (BEA's own % change, one vintage), lag 2 after the
   quarter; nominal 4-quarter growth = RTDSM only, else missing; the GDPC1-level ratio is gone. Hand check on an invented
   RTDSM file with four monthly vintages, each revising the previous quarter (Q2 2024 105 -> 107, Q3 108 -> 110, Q4
   111 -> 109): real readings 2024-08 3.902, 2024-11 3.7911, 2025-02 3.6863, 2025-05 5.6193 = my hand values inside each
   vintage exactly (the old two-vintage method would give 11.93, 11.58, -1.79); nominal 4-quarter readings at the same
   four months equal my hand values; data months = quarter-end months; an ALFRED file with 9.9 everywhere is ignored
   where RTDSM covers the month. On the stored data neither the RTDSM workbooks nor A191RL1Q225SBEA_FR exist, so the
   committed board has gdp and y10_ngdp grey (no reading anywhere): missing, not wrong, as the first check allowed.
   The spot-check "from the raw files" is therefore by construction only; the first weekly fetch brings the real files.
4. M2 / M3 (units and the 3-month delay), by hand from macro-data: TFAABSHNO first releases switch at the 2025-07
   observation (134,589.795 -> 141,233,623.0) and are rescaled to billions; hh_equity Q4 2024 29.22, Q1 2025 29.41,
   Q2 2025 31.05, Q3 2025 32.57, Q4 2025 32.80, Q1 2026 31.75, Q2 2026 33.96 (HNOCEAQ027S / TFAABSHNO x 100, same unit)
   = the committed history exactly, each entering 3 months after the quarter's last month (Q4 2024 from 2025-03, Q2
   2026 from 2026-09), carried 3 months. mcap_gdp Q1 2026 218.2%, Q2 2026 255.7% by hand = committed. Both now shown in
   %. Today's tiles: hh_equity 33.96, rank 99 (was 33.96 at rank 7: the M2 error is gone); mcap_gdp 255.7, rank 99.
   check_jumps stops the build on a > x10 step in any of the 9 B level inputs after the unit rule (tested in the smoke
   test with a x100 PAYEMS step). credit_priced now = spread / (vol / 100) as registered (N1); em_fx and yields_abroad
   store the oldest input month (N2, partly: see R-S2).
5. Delay test (S11). It checks 67 of the 79 non-licensed indicators: those whose delay reads "none" or "N month(s)
   [after the quarter]". It SKIPS 12: claims, expect, realyield, lending, cape, ey_gap, erp, infl_priced, spx_spec,
   tech_capex, tech_debt, calendar (day-based or compound delays). So it does not check every indicator (R-S1). I
   checked those 12 by code reading and by the youngest data age on the real board: claims lag_days 5, realyield CPI
   lag 1, lending lag 2 from the survey quarter's first month, cape / ey_gap / erp earnings shifted 6 months (erp CPI 1),
   infl_priced stand-in CPI lag 1, spx_spec as-of with the report lag: consistent with the registry. On the real board
   every tested indicator's youngest age equals its registered delay (mcap_gdp and hh_equity 3).
6. Truncation, my own script and 12 cut dates (8 month-ends 1975-12-31 ... 2026-06-30, mid-month 2008-09-15,
   2022-06-15, 2025-07-15, and 2025-09-30 / 2026-01-31 around the unit change), complete months only, values, data
   months, ranks and group scores: 0 changed columns at every cut. The builder's truncation_real.txt reproduces.
7. Committed JSON = a rebuild from macro-data with the 1.0.1 code (all keys except "built" identical, both files).
8. M5 (licensed fifths). board_now.json / board_history.json hold placeholders only ([null, false] in every month, all
   six tiles fifth null); no lseg_buckets.csv / .enc / mon_lseg_v1.txt in any commit of any branch; no "BUCKET " line in
   the tree; lseg_buckets.csv and site_key.txt are git-ignored. PC job: mon_lseg 1.1.0 prints FILE / BLOCK / CHOICE /
   IND (counts, dates, formula texts), then SEALED + ENC (ciphertext) only, or "SITE KEY MISSING" and no fifths; no
   BUCKET line exists any more; exceptions print type and file:line only (S9). A stale 1.0.0 lib on the PC fails closed
   (ML.KEY_FILE / key_path do not exist -> "FAILED AttributeError/TypeError", no fifths). The report parser refuses any
   BUCKET line and checks ENC completeness, MONSEAL1 magic, size and sha256; it never decrypts. Scheme = the site
   payload's (qs.portal.Sealer): gzip JSON, AES-256-GCM, PBKDF2-SHA256 250,000 iterations; per-file random salt in the
   header, which is also the GCM associated data. My own test: sealed by the pure-Python PC code, opened independently
   with `cryptography` (equal); no plaintext in the blob; merge_lseg with the right password merges; with a wrong
   password, no password, a missing file, a flipped tag byte, a tampered header (iter) or garbage: monitor unchanged,
   build goes on, one log line with the exception type only, password never logged. merge_lseg runs before the payload
   is sealed, and the payload is the only place the fifths go (pages and keyinfo hold none; load_monitor reads *.json
   only). Encrypted test build (test password, invented sealed fifths): the five licensed rows show "fifth 1-5" after
   unlocking, no console error.
9. Draft workflow, apart from R-M1: defaults `shell: bash` (-eo pipefail) plus explicit pipefail on the piped steps; the
   raw-store commit (fresh `git init`) and the status commit carry `-c user.name/-c user.email`, the outer checkout uses
   git config; secrets FRED_API_KEY and SEC_USER_AGENT only in env, never echoed (stored errors drop query strings,
   N7; SEC errors carry the URL only); permissions contents + actions write (dispatch needs actions); concurrency group;
   the board push uses GITHUB_TOKEN (never starts macro.yml) and "[skip actions]"; only board_now.json and
   board_history.json are added on main; gm_site.yml has no path on macro/ and dispatches nothing back (no loop); the
   smoke test writes only to temp folders (cannot overwrite the board JSON before the commit step).
10. Pages: preview and encrypted builds into scratch, served locally, Playwright Chromium at 1280 and 390 px, unlocked:
    index (monitor home) and time-machine: 0 console errors, 0 page errors, scrollWidth = viewport. Home says "The data
    is not refreshed automatically yet" (S6; "weekly" only via MONITOR_REFRESH from the workflow); time machine has the
    flows-grey sentence (S8) and episode bands only up to the chosen month unless "Show what came next" (S7).
11. tests/run_tests.py on main at fb01627 (sandbox, cryptography installed): exit 0, "ALL TESTS PASSED" (monitor smoke ok).

## Should-fix (not blocking)

R-S1. Extend the S11 delay test to the 12 skipped indicators (day-based delays via a daily invented observation; compound
delays per input), so "every indicator" is literally true. tests/monitor_smoke.py delay block (the regex skip).

R-S2. N2 done only for em_fx and yields_abroad: cape, ey_gap and erp still store the price month as data month, not the
oldest input (earnings, 6+ months back) that 1.3 item 3 asks for; it is neither fixed nor listed in 1.9. Add it to 1.9
(affects "age"/"stale" only) or fix it in the next version.

R-S3. Fixed delays versus real release dates. Delays are fixed month counts; in a year with a delayed release they can be
shorter than reality (from memory, not checked from the sandbox: the Q3 2025 advance GDP estimate came out in late
December 2025 after the autumn shutdown; the ALFRED path would show it at end-November). The RTDSM path is immune (it
reads the vintage itself); the ALFRED fallback and the Z.1 series are not. Record in 1.9, or later read ALFRED's
realtime_start.

R-S4. calc_rtdsm keeps using the last vintage for every later month without a carry limit, so if the RTDSM download stops
updating, the ALFRED fallback never takes over and the reading only ages (the stale flag shows it). Consider a carry
limit (e.g. 3 months past the newest vintage) so the fallback is used.

## Notes

N1. Committing lseg_buckets.enc touches macro/**, which starts macro.yml unless the commit says "[skip actions]", and
does not start gm_site.yml (no path on macro/): commit it with "[skip actions]" and dispatch gm_site.yml by hand. Worth
one line in the mon_lseg_v1 procedure.
N2. Until the first weekly fetch, gdp and y10_ngdp are grey; the growth group counts 5 of 7 and rates 6 of 7 (shown on
the page). Expected.
N3. site_key.txt (the site password) sits in a Google-Drive-synced folder of the user's; acceptable (her own storage),
but the password then lives in two places.
N4. merge_lseg sets history "lseg" to the indicators present in the sealed file only; mon_lseg always writes all six, so
nothing is lost today.

## Plain summary

The five problems found last time are fixed the way the written rules say: growth is now taken from one release at a
time, the households-in-stocks figure is back on one unit (it reads near a record high, as it should), the two Fed
figures appear three months after the quarter, the licensed rankings only ever travel locked with the site password,
and the weekly script now stops on any error and can save its files. Replaying old months still gives the same answers.
One small gap is left: the weekly script forgets to install one library that its own test needs, so as written it would
stop every Saturday before saving the board. Add that library and the weekly update can be switched on.
