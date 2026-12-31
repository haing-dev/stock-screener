# Brief: the ranking of funds by four-year return (WRDS report job `eq_top`)

Date 2026-12-31. For an Opus builder. The specification is REGISTERED: read `docs/research/equity/V04_REGISTRATION.md`
addendum A23 item 9 (i), (ii), (iv), (v) and item 10 (i) first, word for word. This brief adds only the build's
shape. Read also `CLAUDE.md` (hard rules; WRDS policy; seal-exempt modules), `tools/equity/wrds/eq_rec.py` (its
`pull`, the frames it saves, `scan`), `tools/equity/seal_exempt.json`, `tools/equity/seal_check.py`,
`tools/equity/SEAL_LOG.md`, `tools/wrdsq/jobs/eq_rec_scan_v1.json`, `tests/eq_rec_smoke.py` if it exists.

## What to build
1. A NEW module `tools/equity/wrds/eq_top.py` (`eq_top-1.0.0`) with one entry `top(load, out)`. It runs NO SQL: it
   loads the frames `eq_rec.pull` saved (the same ones `eq_rec.scan` loads; import `eq_rec` and reuse its loading and
   its constants; do NOT change `eq_rec.py`, whose hash is pinned).
2. The measure and the universe are A23 item 9 (i) and (ii), as registered. In the pull's terms: the 16 weight
   quarters 2021-12 to 2025-09 (returns 2022-01 to 2025-12), every one present for the filer with `ncrsp` and
   `vall` at or above `eq_rec`'s bars, `vall` at 2025-09 at or above $500m; the return of a quarter = `mw20`; the
   four-year figure = the 16 quarters chained, annualised.
3. The report (text through `out`, as `eq_rec.scan` prints): the counts (filers in the pull, with 16 unbroken
   quarters, with the size bar = the universe); the S&P 500 fund's figure on the same window from the series
   `eq_rec` uses; THE FIRST 50 of the universe by the measure, one line each: place, manager number, name, 13F value
   and holdings at 2025-09, the four-year figure, the same on the whole book (`mw`) for comparison, the calendar
   years 2022 to 2025 of `mw20`; then, for the investors `eq_rec` lists by name, their place in the universe (or
   why they are not in it). No holding, no stock.
4. Seal: a new entry in `tools/equity/seal_exempt.json` (registered job `top_funds`, module `eq_top`, its code
   hash, registration "V04_REGISTRATION A23 items 9 and 10", the name pattern `eq_top_v\d+[a-z]?` with
   `{"top": "load, out"}`), a dated line in `SEAL_LOG.md`, the job file `tools/wrdsq/jobs/eq_top_v1.json` in the
   form of `eq_rec_scan_v1.json`; `seal_check.py` must pass it and refuse a variant with SQL in it.
5. `tests/eq_top_smoke.py` on invented frames: the known answer of a small case, and planted-fault runs (behaviour
   only): the window one quarter off, a broken record let in, the size bar ignored, the whole book in place of the
   20 largest, a wrong annualisation, fewer or more than 50 lines.

## Must not change / must not commit
`eq_rec.py` and every other pinned module. The job's RESULT names filers with figures: it is private (the lead takes
it from the PC to the private folders); never commit a result, a filer's figure or an invented line that looks like
one. The module and the brief are public.

## How to work
Own clone in `/tmp/eq_top/repo`, branch `agents/eq-top-1` from `origin/main`; commit after every step as
`Claude <noreply@anthropic.com>`, every message starting `[skip actions]`; push the branch. Do not merge, do not
touch `main`, do not queue the job (the lead copies the lib file and the job to the PC). Report: files and hashes
(the module's sha256 and the seal entry), the tests' counts, what `eq_rec`'s saved frames are called and whether the
job needs anything on the PC beside `eq_top.py` and `eq_rec.py` in the runner's lib.
