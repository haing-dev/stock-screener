# Site build (2026-12-01): descriptive export of the frozen books + the password site "macro-book"

Registered in gm/CHANGES.md "Site export (descriptive, after the spent holdout)" (commit 405d0f4) BEFORE any code. The
one-time holdout ran 2026-11-29 and is spent; this export carries no verdict and changes nothing (no rule, label,
expected Sharpe or trial row). NOT RUN: nothing after 2010-12 was computed in the cloud on any real data; every cloud
test used the mock loader set and invented card inputs of tests/holdout_smoke.py, or the invented series of
tests/gm_site_mock.py. gm/ engine code is unchanged (engine_ref.json unchanged, cebd4932...).

## What gets built

1. PC job `gm_site_export_v1` (lib `site_export.py` 1.0.0): reruns the holdout's own path through a NEW narrow unlock
   (`site_export.SiteUnlock`, a subclass of `holdout.Unlock` that needs the freeze record e0a9c597... AND the holdout
   marker present with the registered 101 report lines, sha256 4f6e71dc86d6ceb0...; it never writes a marker), and
   prints one `SERIES|yyyy-mm|period|book|base|trend|carry|econ|value|c2r1|c3r2|c4r1|c4r5|spx|cash` line per month
   1975-01..2026-09 (8 decimals), only after every gate passes:
   - pre-unlock: freeze record, marker present, holdout report block = registered sha, lib pins (holdout.py,
     site_export.py), gm code / data = engine_ref.json, freeze items, A2 / Core v1 / B2 report facts, free inputs,
     LOCK_v2, LOCK_CARD_v1;
   - sealed design part: A1 PANEL ID, A2-final book as run, B2 AS RUN (four cards), card4_r1 = b2_batch;
   - unlocked: holdout panel = A1 panel (design months); unsealed = sealed for book, BASE, four pods, four cards;
     window E = 2026-09; vendor gates (no A1 cell in eq_us_spx or a card rule's markets);
     REPRODUCTION = the holdout report recomputed equals the marker body and results\gm_holdout_v1.txt line by line;
   - export: parsed lines = source (5e-9, same missing pattern); the holdout report recomputed FROM THE PARSED EXPORT =
     the report (CRITERION, QUARTER, BASE, ERA, POD, CARD lines); A2 BOOK x3 / POD x4 / P4 and B2 card POD x4 from the
     parsed export = the A2 / B2 reports.
   Splice: design rows = the sealed design runs (so they reproduce A2 / B2), holdout rows = the holdout runs.
2. Cloud: `python3 tools/bbgq/site_series_from_report.py` turns the report into `gm/site_data/series.csv` (refuses a
   STOP, a missing gate line, a SHA mismatch, a gap, a wrong period label).
3. Site: `python -m gm_site` (NOT gm/site.py: a new .py in gm/ would change the hashed engine package and stop every PC
   job) builds `macro_book_site/` from series.csv + `gm/site_data/strategies.json` (20 entries: book, BASE, S&P, four
   pods, four watch-list rules, ten shelved items; 86 report lines copied verbatim with file:line, re-checked by the
   smoke test). Encrypted with qs.portal.Sealer (gzip + AES-256-GCM, PBKDF2-SHA256 250,000, own public salt
   data/gm_site_salt.json); refuses to write unencrypted data unless `--preview`.
4. Workflow `.github/workflows/gm_site.yml`: on push to gm/site_data/**, gm_site/** or itself, or by hand; prints
   "MACRO_BOOK_PASSWORD not set - nothing published" and exits 0 without the secret; else builds, checks the data is
   encrypted, force-pushes branch `gm-site`, and deploys Worker "macro-book" with `npx --yes wrangler@4 deploy` when
   CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID are set (else "skipped deploy").

## Independent check CHECK_SITE: APPROVED WITH CORRECTIONS (applied 2026-12-02, site side only)

The PC job runs as built (site_export.py and gm_site_export_v1.py unchanged; hashes below). Applied before the first
publish: P1 gm_site builds outside --preview only the PC job's real export (gm_site.build.verify_export: 1975-01 start,
432 design and 189 holdout rows to 2026-09, no live rows yet, and every row equal cell for cell to
site_series_from_report.parse() of the committed tools/bbgq/results/gm_site_export_v1.txt; else SeriesError, the CLI
prints "REFUSED: ... - nothing published" and exits 1, so the workflow fails and publishes nothing); smoke check that
the mock CSV is refused. P2 the register's expected-Sharpe line and the page caveats state that the one-off weakness
check (docs/research/weakness_check/SUMMARY_2026-12.md, R01-R05) judged 1.18 not credible and found the holdout ran
on a book none of whose parts had qualified; the 0.3-0.4 planning reading is attributed to gm/CHANGES.md (HOLDOUT RUN).
C1 `set -o pipefail` (bash) in the deploy step; C2 book description: 10-year and 2-5 year government bonds (no
short-rate futures); C3 register summary of gm_a2_v1.txt:41/42 split correctly, Value = cheap against its peers in the
asset class; C7 the payload hashes the series path actually passed; C8 Methods text: alpha regresses the one-day-delayed
strategy month on the close-to-close S&P month. Register now 88 verbatim lines (2 from the weakness summary).
Consequence for step 4 of the queue: commit tools/bbgq/results/gm_site_export_v1.txt TOGETHER with series.csv.

## Files (sha256) to copy to the PC (Documents\WRDS results\local\)

| PC path | repo source | sha256 |
|---|---|---|
| lib\site_export.py | tools/bbgq/lib/site_export.py | fa29e3fdca1cf89ffe369f99438b26439a10ae83de1739b7a23d978d747f6351 |
| jobs\gm_site_export_v1.py (then into local\jobs to queue) | tools/bbgq/jobs/gm_site_export_v1.py | 29c6ca41295271c5b68d4777e08b04190b9496b7ce810b6ea2a3bac7e68480e9 |

Already on the PC and checked by the job (unchanged since the holdout run): lib\holdout.py c5c9e6bc...,
lib\FREEZE_2026-11-28.json e0a9c597..., every lib file pinned by the freeze record, lib\gm\*.py = engine_ref.json
(gm-2.2.1), lib\engine_ref.json cebd4932..., work\bbg (LOCK_v2), work\free\gm_free_inputs.zip, work\free\gm_card_inputs.zip,
results\gm_a2_v1.txt, gm_core_v1.txt, gm_b2_v1.txt, gm_postb2_v1.txt, results\gm_holdout_v1.txt (its result block must
hash to 4f6e71dc...), and the marker work\holdout_done_e0a9c597....txt (must exist; the job only reads it).
The whole package is also in tools/bbgq/engine_pkg (build_engine.py; lib\gm no longer carries gm/site_data).

## Queue

1. Copy the two files; READ THEM BACK and compare the sha256 with the table.
2. Put gm_site_export_v1.py into local\jobs. Expected run time about 15-30 minutes (A1 rebuild, the holdout build, 6
   book runs, 8 pod runs, 4 delay runs, card views; no truncation rerun).
3. Read local\results\gm_site_export_v1.txt into tools/bbgq/results/; it must end with `PASS SITE EXPORT GATES | all`,
   the SERIES lines, `SERIES SHA ...` and `SITE EXPORT JOB DONE`. A STOP prints no SERIES line; fix and re-queue (the
   export is repeatable; it writes nothing).
4. `python3 tools/bbgq/site_series_from_report.py` -> gm/site_data/series.csv; commit it (with the report) and push:
   the push starts the workflow.

## One-time user steps

1. GitHub: Settings > Secrets and variables > Actions > New repository secret: name `MACRO_BOOK_PASSWORD`, value = the
   site password (choose a long one; it is never in the repo or the chat).
2. Cloudflare: the workflow reuses the secrets CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID that macro.yml already
   uses; if they are set, the first run creates the Worker "macro-book" (URL macro-book.<account>.workers.dev). If they
   are not set, either add them, or in Cloudflare create a Worker from the Git repository with branch `gm-site` (the
   branch carries wrangler.jsonc). The stock-screener and macro-compass Workers are not touched.

## Live record later

A registered live-record step appends one row per new month to gm/site_data/series.csv with period `live` (same
columns and definitions: k = 1 net excess returns, positions decided from data known at each month-end). The site
shows live months as a third period (headline column, tiles, period tables, quarter grid, green band on every chart)
with no code change; pushing the CSV rebuilds and redeploys the page.

## Gates in the cloud (2026-12-01)

- tests/site_export_smoke.py (in run_tests): SiteUnlock refusals (no marker, changed marker body / header sha, changed
  freeze record), never writes a marker, holdout.Unlock still refuses, data paths locked without the token, every
  other caller still sealed after a SiteUnlock, pods unsealed = sealed, splice, 8-decimal round trip, holdout-report and
  design gates pass and fail on planted changes, vendor gate, job STOP paths in a PC layout, LIB_SHA = repo files.
- tests/gm_site_smoke.py (in run_tests): encrypted build, decrypt in Python with the same algorithm, wrong password
  fails, payload = CSV, statistics by hand (exact-line alpha / beta, Newey-West t = gm.stats.nw_alpha_t, numpy on
  design and holdout months, rolling 36-month alpha / beta, quarters), refuse-unencrypted (function and CLI), preview
  plain, series validation, register lines = reports, report -> csv refusals.
- Playwright render of the encrypted mock site (Chromium, deviceScaleFactor 1, 1280 x 900 and 390 x 844, light and
  dark): decrypts with the password, wrong password refused, 8 charts drawn, no console errors or warnings, no
  horizontal page scroll.
- run_tests ALL TESTS PASSED (tools/bbgq/results/run_tests_gm_2026-12-01_site.txt; after the CHECK_SITE corrections
  run_tests_gm_2026-12-02_site_check.txt); build_engine rebuilt (engine_pkg ships
  lib/site_export.py and jobs/gm_site_export_v1.py).
