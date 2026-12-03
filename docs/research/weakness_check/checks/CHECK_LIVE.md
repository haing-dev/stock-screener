# CHECK_LIVE: independent check of the monthly paper portfolio (gm_live-1.1.0) before switch-on

Checker: separate agent, read-only on the repo (main 91dd802). Scratch: this folder (md copy, out1-out4, gitsim, repo copy, site_out).

## Verdict: APPROVED WITH CORRECTIONS

The gate, the ledger and the site merge do what item 5 and its addendum say. Two fixes are needed before the workflow goes live (one silent failure in the workflow, one wrong "latest decision" on the home page).

## MUST FIX
1. tools/gm_live/gm_live.yml.draft:91. The push retry loop hides a failed push: `for i in 1 2 3; do git push ... && break; sleep 5; done` ends with the exit status of `sleep` (0). I checked this with bash -e. A failed push to gm-live-record still marks the step green. The site dispatch then runs and gm-live-status says "PASS - new months recorded" even though nothing was recorded. A later run would then add the month as "first recorded" a month late, which weakens the live record. Fix:
   ```
   ok=0; for i in 1 2 3; do if git push -q origin HEAD:gm-live-record; then ok=1; break; fi; sleep 5; done
   [ "$ok" = 1 ] || { echo "push to gm-live-record failed"; exit 1; }
   [ "$(git ls-remote origin refs/heads/gm-live-record | cut -f1)" = "$(git rev-parse HEAD)" ] || { echo "remote head differs"; exit 1; }
   ```
   Also give the Record step `id: record`. In the Status step, when `steps.record.outcome` is `failure`, put a line at the top of st/status.md: "the ledger push failed; nothing recorded".
2. gm_site/web/pages.js:134 (renderNowHome). The home card reads the month from `latestSet().grp`, which is the last month of positions.csv (2026-09). Its type nets come from `D.positions.x`. Once live months exist, the home page will say "Decided at the end of September 2026" next to "Decisions from October 2026 on come from the monthly run". The stale-data sentence will show too. Meanwhile portfolio.html and the rule pages, which use heldNow() and DT, show the live month. This conflicts with item 1 ("the current portfolio in brief") and item 5 ("the site shows them as live months"). Fix: when DT exists and DT.months ends after positions.months, use DT's last month and sum DT.pos.book by market type for the four group chips. Otherwise keep the current code.

## SHOULD FIX
1. Lagging decision month is silent. Without the October TB3MS row the decision month stays at 2026-09. My dry run reproduced this. The run still PASSes with "months added: none". The cron runs once a month (4th, 22:17 UTC), so a late T-bill print, a blocked FRED, a stale ^GSPC daily file or a cut research-fetch budget costs a whole month. Two changes:
   - Add a second cron date. Runs are idempotent, which I confirmed byte for byte. Example: `"17 22 4,10 * *"`.
   - In live.py status_text/run, print "DATA BEHIND: decision month X, expected Y (data through Z)" when dm < run month - 1, and give the job a visible warning annotation.
   The research fetch makes this risk real. macro.yml is paused, so macro-data's research manifest is always older than 7 days and every run refetches all ~800 series under a 40-minute budget (macro/fetch_research.py BUDGET_S). The DAILY group, which holds ^GSPC and sets the decision month, comes after Yahoo 244, FRED 384, URLs, Dallas and the OECD revisions (about 7.5 minutes on its own).
2. A no-op or first run with dm <= 2026-09 still writes and pushes. It pushes a header-only ledger and a latest.json for 2026-09 (period 'holdout', computed on the ETF path, so it differs from the PC export for the 14 markets) to gm-live-record, and it dispatches the site. It also commits on every run, because status.md and latest.json carry the run time. Better: skip latest.json and the record push when no month > 2026-09 exists or nothing was added or restated, and dispatch only when the ledger changed.
3. Inputs are not locked. The refreshed raw store lives only on the runner. Nothing records which files or versions produced a live month, so a live month cannot be rebuilt or audited later. TESTING_PROTOCOL 7.10 item 1 defines a registered live source as one with a reader, a data check and a lock. Two options: write a sorted sha256 digest of every raw file read (or of the whole raw tree) into latest.json and status.md, or keep the raw store as a workflow artifact.
4. In tests/gm_live_smoke.py, check `LV.REPORTED_ONLY == frozenset(gm.panel.MSCI_NAME)`. It is equal today (I checked by script), but the smoke test only checks the size (14) and eq_de_dax. Alternatively, derive REPORTED_ONLY from P.MSCI_NAME at run time.
5. gm/CHANGES.md records only the 1.0.0 hashes (lines 52-54). Record the sha256 of live.py 1.1.0 (b8c77e8b...), the draft (75ad62bf...) and the smoke test (6bbe292f...) before switch-on. tests/run_tests.py:1124 still prints "gm_live 1.0.0".
6. page_portfolio.html:28-29 says the check "reproduces the recorded history". It does not do this for the 14 markets, so add "(except 14 foreign stock markets, compared but not gated)". Also say "licensed MSCI index data" in place of "data that only exists on a private computer".

## NOTES (no action needed for switch-on)
- Thin margin on econ: in the gated set, econ same-sign is 98.76% against a bar of 98% (18 cells). All 18 differences are 0.0000 against ±0.0001 on CA, AU, GB, MX, ZA and BR bonds and currencies. They come from the risk theme, which reads the 14 MSCI-path stock markets. So the source switch also reaches the econ positions of other markets. The data entry (addendum item 2) should say so. A future data refresh could push econ below 98% and stop the record. Nothing loosened: the rule is the registered one.
- Timing: the run on the 4th records a position "traded at the close of the first NYSE day" that is already past. Data revised or published between month-end and the run date (FRED latest values, Yahoo adjusted closes) enters the decision. This is inherent to item 5. Restatements are appended, so the record stays honest.
- 7.10 item 2: the GB and euro-area 3-month rates are carried forward until 2027-01. After that, fx_gbp, fx_eur and the GB/DE bonds drop out of live positions unless the registered replacement exists. live.py has no data-health flag for this.
- Pre-existing, outside this check: gm/site_data/rules_detail.csv.gz on PUBLIC main (a8ecb06) prints r1/r3/r12 for the 14 MSCI markets 2001-2026-09 without a flag. These values come from the licensed MSCI file, for example eq_de_dax 2005-06 0.0277/0.0531/0.1122. The vendor rule of export v3 masked only A1 cells. panel.py says the MSCI file is "not redistributed". Consider masking them to directions, as with corn and gold.

## Answers

### 1. Does live.py implement item 5 + addendum exactly?
Yes, with the exceptions listed above.
- Gate months: GATE 2024-01..2026-09 (live.py:67) and correlation months 2011-01..2026-09 (:68).
- Tolerances: per-cell tolerance 0.002 with EPS 1e-9, so exactly 0.0020 passes (:69, :77, :150). Same-sign share over cells that are non-zero in either set, at least 98% (:151-155). This is checked for each of book, trend, carry, value and econ separately (:141-158). A missing line counts as 0 (:146-147). At least one key is required (:140).
- REPORTED_ONLY (:72-73) equals set(gm.panel.MSCI_NAME) exactly (script check: True, empty symmetric difference). These markets are excluded from the gated compare and printed separately (:135, :181, :208-214).
- Correlation gate: all 189 months must be present and the correlation at least 0.99, over the whole book (:168-176). Config path problems and dm None also fail (:435-439).
- Decision-month rule (:299-322): month strictly before the run's month; ^GSPC max date at or after the last weekday; S&P return present; at least 90% of the previous month's markets have a return; a non-zero book position.
- Ledger (:240-259): takes only months 2026-09 < m <= dm. New months are 'live'. A month whose newest block differs beyond the tolerance over ALL markets (every=True) gets a 'live-restated' block. Old rows are never rewritten, and the file is re-read after writing for an append-only check (:452-454).
- A FAIL cannot write ledger rows. It returns at :442-447 before ledger_update (my planted FAIL left the ledger md5 unchanged and wrote only status.md, exit 1). An exception after the write gives exit 2, and the workflow skips the push. No run can write a ledger row for a month <= 2026-09 (the filter at :246 plus the unit tests below). The only 2026-09 output is latest.json, when dm=2026-09 (SHOULD 2).

### 2. Dry run reproduced, then a simulated October
Command: `python -m tools.gm_live.live out1 --raw <copy of md> --today 2026-12-03`. Exit 0 (51 s):
```
data through 2026-10-30 | decision month 2026-09
positions x volatility 2024-01..2026-09: 1551 market-months (only export 0, only run 0)
  book  non-zero 1548 | largest 0.0006 | over: 0 | same sign 99.94% | PASS
  trend non-zero 1530 | largest 0.0004 | over: 0 | same sign 100.00% | PASS
  carry non-zero  886 | largest 0.0002 | over: 0 | same sign 100.00% | PASS
  value non-zero  483 | largest 0.0003 | over: 0 | same sign 100.00% | PASS
  econ  non-zero 1452 | largest 0.0002 | over: 0 | same sign 98.76% | PASS
reported only (14 MSCI markets): 462 market-months; book/trend largest 0.0046, 56 over, same sign 96.10% / 93.72%
book correlation 0.99586 (189 months, 0 missing) | PASS
GATE CONTINUITY: PASS ; months added none ; ledger rows 0
```
The counts match CHANGES (2,013 = 1,551 + 462).

Simulated October: I appended `2026-10-01,3.90` to TB3MS.csv and research/TB3MS.csv in the copy.
- Run 1: decision month 2026-10, 2026-10 added as 'live' (61 rows).
- Re-run: nothing added, ledger byte-identical.
- I planted +0.01 on bd_us_10y book in the stored 2026-10 rows. Re-run: 2026-10 restated, 61 'live-restated' rows appended, the planted old row kept, and the newest block holds the engine value 0.0059. A further re-run added nothing.
- I planted +0.005 on one gated reference cell (2025-06 bd_us_10y). Result: FAIL, exit 1, ledger untouched.

Unit tests of ledger_update:
- A restatement of 2026-10 after 2026-11 exists works, and newest_blocks picks the later block.
- When dm lags behind the ledger, the later months are only reported.
- A market that disappears causes a restatement.
- dm=2026-09 gives nothing.

Fragile: the T-bill lag and the fetch budget, which can silently hold the decision month back (SHOULD 1). The econ same-sign margin (NOTE).

### 3. Workflow draft
- `python -m macro.run fetch,research_fetch` is valid: macro/run.py:9 splits on commas. Only the fetch steps run. Neither macro/fetch.py nor macro/fetch_research.py contains git, subprocess or push, and neither builds or writes the macro-compass site. They write only cache/macro/raw (+research/) and the manifests. Nothing is pushed back to macro-data.
- Secrets: GITHUB_TOKEN, plus FRED_API_KEY in practice. Without the key, the main FRED 'fr' series switch to latest values and the ALFRED _FR files fail, so the econ inputs change. macro-data's manifest says fred_key true, so the secret exists.
- Key masking: FRED errors go only into manifest.json, which stays on the runner. Only summary lines are printed. Errors are cut to 120/150 characters before the key would appear. The sed (`api_key=` to `...`) covers the query-string form. GitHub masks the secret in console logs, but not in the fetch.log that is pushed, hence the sed. run.log (live.py) never sees the key. Acceptable.
- Git operations:
  - First run (no branch): the Previous-ledger clone fails, so this is the first run. Record: init gm-live-record, push creates it. I simulated this against a local bare remote: OK.
  - The append-only check against the freshly cloned record works (planted non-append: exit 1).
  - gm-live-record is never force-pushed. A transient clone failure followed by init gives an unrelated history, and the push is rejected (not forced). But the retry loop hides that rejection (MUST 1).
  - gm-live-status is force-pushed with `|| true`, always.
- Permissions: contents: write and actions: write. Both are needed for the workflow_dispatch POST. A dispatch made with GITHUB_TOKEN does start a run. The HTTP code is printed but not checked (fine).
- Timeouts: job 120 min, fetch 80 min; live.py takes about 1 minute.
- Yahoo or FRED blocked: each series keeps its old file. The gate still passes on old data, the decision month does not advance, and the run reports PASS with "months added: none" and no warning (SHOULD 1). If a broken history slipped in, the gate would FAIL and nothing would be written.
- Library pins: pip pins pandas 3.0.5 / numpy 2.5.3 on Python 3.12, while the reference is 3.13.18. The fallback installs unpinned versions. The gate covers any numeric drift.

### 4. Licensed or private data on public branches
- The ledger, latest.json, status.md, run.log and fetch.log contain only values computed from free public data. The cloud has no vendor cells (added = {}), so flags are empty.
- The MSCI file is never needed: the panel falls back to the country ETF when it is absent. It is never copied in any step, it is not in macro-data, not in git, and git-ignored.
- The live ledger is git-ignored in gm/site_data (.gitignore:17).
- The only 2011+ statistic printed is the correlation, which item 5 allows.
- Pre-existing problem on main: MSCI-derived readings in rules_detail.csv.gz (NOTE).

### 5. Site merge
- live_rows (rules.py:112-130) takes only months after the export's last month. Per month it keeps the newest contiguous block; a later block overwrites the earlier one.
- I tested load_detail with no file, a header-only ledger, an October ledger and a restated ledger:
  - no file and header-only: no crash, 0 live months, 621 months;
  - October and restated: 622 months, live_months 1, and the restated newest value is used.
- The contiguity check passes. check_against_positions skips the live months (worst 0.0009, as before).
- A full encrypted build (scratch repo copy, dummy password) with the restated ledger succeeded.
- gm_site.yml's "Live months" step handles a missing branch.
- Remaining problem: the home card (MUST 2).

### 6. Tests
- tests/gm_live_smoke.py: GM LIVE SMOKE OK.
- tests/gm_site_smoke.py: GM SITE SMOKE OK.

## Tokens used
About 130k (this checker; estimate).

## In plain words
- The monthly run does what was agreed: it only records new months when it can reproduce the old record, it never rewrites old rows, and on a failed check it writes nothing.
- Two things need fixing first: a failed upload to the record can currently look like a success, and the front page would keep showing September after the first live month.
- If the October T-bill rate or other data arrives late, the run quietly waits a whole month. A second run date and a clear "data behind" message would fix that.
