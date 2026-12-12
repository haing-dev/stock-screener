# Check: views pin fix (3be1004, ab1e94f, 741e7e4)

Independent checker, 2026-12-11. I did not build the fix. I worked in my own clone of the public repo at main 8854bbd,
with the lead's refs fetched as `lead/*`, the git-ignored cache symlinked read-only (never written), private TMPDIRs per
run, and local worktrees for the experiments (nothing committed outside my clone, nothing pushed, no workflow started).
I did not read the builder's scratch folder.

## Verdict: APPROVED WITH CORRECTIONS

The resolver never hands a pinned step any board other than the pinned content. I could not get different content
through by any path I tried (moved file, missing file, a wrong file or a symlink planted at the temp path, an explicit
`board=`, a shallow clone, a pin no commit holds). On a simulated Saturday (only the build stamp changed) and on a real
weekly rebuild, the views smoke test ends "VIEWS SMOKE OK" and `--step site` writes the same views.json as the
unchanged base commit on the pinned board. The live step still reads the weekly board and records its hash. The full
suite ends "ALL TESTS PASSED". There are no MUST corrections. There are seven SHOULD items: one test that cannot
reach its SKIP line, one unguarded log line after the ledger append, temp-file hygiene, two wording points, a
pre-existing reachability risk for two pinned commits, and a pre-existing hash-seed digit.

## Evidence

### 1. What changed
`git show 3be1004 ab1e94f 741e7e4`; `git diff --stat 3be1004^ 741e7e4` = 7 files, +139 / -13:
- docs/research/monitor/MONITOR_PROTOCOL.md (+11: 3.13 (i) only)
- macro/views/inputs.py (new `pinned_from_git`, `check_pins` fallback, docstrings, `import tempfile`)
- macro/views/live.py (+4: one information line)
- tests/views_smoke.py (+71: sections (j) and (j-real))
- gm_site/rules.py (`build(..., live=LIVE)` passes `live` to `load_detail`)
- gm_site/web/strategy.js (one comment)
- tests/gm_site_smoke.py (`live=nolive` on four calls)

No stance, dial, score, registry, series, forecast, paper or ledger code changed. macro/views VERSION is still
"monitor-2.0.0". replay.json, views.json, the workflows and gm/ are untouched. 3be1004 (protocol, 08:06:29 UTC) comes
before ab1e94f (code, 08:12:27). Two other commits sit between the fix and the head (2c9cb7f adds
.github/workflows/gm_live_diag.yml + tools/gm_live_diag; 8854bbd adds the rehearsal note). They are not part of this fix
and do not touch these files.

### 2. Trying to break the resolver
Setup: a worktree at main, board_history.json loaded, only `built` changed to "2026-12-12 13:40 UTC", dumped with
`separators=(",",":")` (sha256 0aaca441866c…; putting the old stamp back gives 4f6fe7ca4b83… exactly), committed
locally.
- Base 3be1004 on this board: `STOP: PIN DIFFERS: … sha256 0aaca441…, pinned 4f6fe7ca…`. The fault the fix addresses
  is real.
- (a) Fixed code, no `board=`: passes. The returned path is a copy in TMPDIR, its content sha256 is the pin, and the
  log says "pinned board read from commit 9bb32f3". The hash is checked three times: on the `git show` bytes, on the
  written copy (also before an existing copy is reused), and again by `check_pins` (`p, got = q, sha256(q)`, then
  `got != want` -> stop).
- (b) The moved board written to the temp path first: the copy is rewritten and the run passes with the pin (copy sha
  afterwards 4f6fe7ca…). (b2) A symlink to the working board planted at the temp path: `os.replace` replaces the link
  (no longer a symlink afterwards), the working board is unchanged (0aaca441…), and the run passes with the pin.
- (c) `board=<moved working file>`: `STOP: PIN DIFFERS: … sha256 0aaca441…, pinned 4f6fe7ca…: no view is computed`.
  History is not read. `board=<pinned copy>`: passes.
- (d) Depth-1 clone of the moved-board commit: `STOP: PIN DIFFERS: … and no commit in the git history of that path
  holds the pinned content (fetch main's full history, e.g. git fetch --unshallow origin main): no view is computed`.
  No crash. After `git fetch --unshallow`, the board resolves from 9bb32f3 and the run then stops at the pinned commits
  (not fetched there), which is the pre-existing behaviour.
- (e) Path with 5 commits of history and a pin that no commit holds: `STOP: PIN DIFFERS …`.
- (f) Working file deleted: passes with the pinned content from 9bb32f3. That is allowed by 3.13 (i), but the log line
  still says "the working file has moved on (weekly rebuild)" (SHOULD 5).
No path lets other content through. Two residual weaknesses, neither reachable by the weekly workflow (SHOULD 3):
- The copy has a predictable name in the shared temp folder, and `IN.readings` opens it later by path without
  re-hashing (time-of-check to time-of-use).
- The `.tmp` file is opened with `open(…, "wb")`, which follows a planted symlink.
Behind the hash checks, the full-grid equality check in `IN.readings` still guards the scores.

### 3. Simulated Saturday
(i) views smoke:
- Built-stamp worktree: 102 PASS, 0 FAIL, "PASS (j-real) …", "VIEWS SMOKE OK", exit 0, 1m43s.
- Real rebuild: raw store restored as the workflow does (`git archive` of lead/macro-data 264d0a2 and lead/monitor-data
  d28d93a into the worktree's own cache/). `MONITOR_REFRESH=weekly python3 -m macro.run monitor_build` printed
  "85 indicators, 623 months 1975-01..2026-11 … 72 scored now" in 25 s. New sha256 117e2732948e…; parsed against the
  committed board, the only difference is `/built`. Committed locally. The views smoke test there: 102 PASS, 0 FAIL,
  "VIEWS SMOKE OK", exit 0.

(ii) `--step site` (real-rebuild worktree, fixed code) against base 3be1004 (pinned board), parsed JSON:
- same PYTHONHASHSEED=0 on both: 0 differing paths
- same PYTHONHASHSEED=1 on both: 1 (`/built`)
- base seed 0 against base seed 1 (no fix involved): `/built`, `/paper/tilts/mean_points` 1.0018182726850464 vs …462
- fixed, seed 0 against an unset seed: `/built`, `/paper/tilts/mean_points_on` 1.5334957834957834 vs …832
- committed views.json against fixed with seed 1: `/built` only; against an unset seed: `/built`, `mean_points`,
  `mean_points_on`

The builder's explanation is confirmed: macro/views/site.py:463 `keys = set(w) | set(base)` sums in hash-seed order.
The base commit shows the same noise, and with equal seeds the fix changes nothing. The builder named only
`mean_points`; `mean_points_on` moves the same way. Nothing a reader sees changes: the page shows only `mean_points`,
with `toFixed(0)` (gm_site/web/views.js:164), and never shows `mean_points_on`.

(iii) Live step on the moved board (real-rebuild worktree, clean tree). Situations-data restored from
lead/situations-data. `python3 -m macro.monitor.situations.runner --raw cache/macro/raw --out …/sit_live` ran in 16 s
("STOPPED before any outcome"). Then `python3 -m macro.views.runner --step live … --ledger <header-only copy>
--appended 2026-12-11` (23 s) printed:
"live states: 0 recomputed cells differ from the pinned states inside the pinned months (pinned kept)" /
"views live: 0 of 21 menu items lack month 2026-11's return on the rebuilt menu (information only)" /
"views live: 378 rows appended for 2026-11 (board 117e2732948e...)". It printed no "pinned board read" line.
Against `git show origin/monitor-record:views_ledger.csv` from the lead's copy (378 rows): same keys in the same order,
0 stances differ (369 non-empty), version monitor-2.0.0 in both. The board hash is 117e2732948e (the working board) in
the new rows and 4f6fe7ca4b83 in the recorded ones. So the live step reads the weekly board and records its hash, as 3.10
asks.

### 4. Are the new tests real?
Mutations to macro/views/inputs.py, each run with `VIEWS_SMOKE_REAL=0`, file restored afterwards (git status clean):
- M1: no sha256 check on `git show` -> exit 1, 5 (j) FAIL
- M2: write the working file's bytes -> exit 1, 3 (j) FAIL
- M3: reuse an existing copy without checking it -> exit 1, 2 (j) FAIL
- M4: explicit `board=` no longer strict -> exit 1, 1 (j) FAIL
- M5: return the working path -> exit 1, 3 (j) FAIL
- M7: no resolver (old behaviour) -> exit 1, 1 (j) FAIL
- M6: only the post-write re-check removed -> survives (exit 0). That check is redundant, because `check_pins`
  re-hashes the copy anyway.

Shallow clones:
- sh1, depth 1 of main, no pinned branches: all six (j) PASS. The real block is skipped with
  "SKIP (a) real-data truncation: pinned commits not reachable here". No "SKIP (j-real)" line is printed. j-real is
  skipped silently inside that block. VIEWS SMOKE OK, exit 0.
- sh2, depth 1 of the moved-board commit, with the three pinned commits fetched: (j) all PASS. Then
  "FAIL (j-real) …" and the run stops with the PIN DIFFERS message plus the unshallow hint, exit 1.

So (j) does not depend on the real history, and (j-real) behaves correctly: it stops rather than passes. But its SKIP
line can only print when the path has no commit at all. In a shallow clone the grafted commit always "touches" the path
(SHOULD 1).

### 5. Other callers
grep over macro/, gm_site/, tools/, tests/, .github/workflows/:
- Callers of `check_pins`: only `macro/views/runner.py:51` (`Build` when `pins` is not given). `Build` is reached by the
  census, site, replay and ledger steps, by `truncation`, and by tests/views_smoke.py.
- `--step live` passes its own `pins` (live.py `live_build`), so it never reaches the resolver.
- No workflow runs views_smoke or run_tests. monitor_week.yml (fetch-depth 1) runs only `--step live` and the
  situations runner. The situations runner reads the working board, which suits the weekly raw store. gm_site.yml,
  gm_live.yml and gm_week.yml do not import macro.views.inputs or runner.
- gm_site reads the committed views.json, replay.json (hash-checked against views.json), views_live.json and the ledger
  through macro.views.site. It never needs the pinned board.

### 6. gm_site/rules.py
- Old `build(pos, detail, markets, log)` called `load_detail(detail, markets)`, whose default is `live=LIVE`. New
  `build(…, live=LIVE)` calls `load_detail(detail, markets, live)`. Only the default call site changed in signature:
  gm_site/build.py:414 `RULES.build(positions, log=…)`.
- Measured: `RULES.build` on the real positions in a worktree at 741e7e4^ and at main gives a sha of the JSON of
  1b3be0b0277e6bb6 for both without live files, and 4e0d0a1002696e8c for both with the gm-live-record ledger in place.
  The default behaviour is unchanged, and the default still picks up the live ledger.
- tests/gm_site_smoke.py: main without live files -> "GM SITE SMOKE OK" exit 0. Main with the real gm-live-record files
  copied in -> "GM SITE SMOKE OK" exit 0. Old commit with live files -> exit 1, `RulesError: rules_markets.csv has no row
  for: bd_au_10y, bd_ca_10y, bd_gb_10y, bd_jp_10y, bd_us_2y, bd_us_30y` (the old failure, reproduced).

### 7. macro/views/live.py
- The diff is 4 added lines, placed after a successful `LG.append`: one `log(...)`. The returned dicts, the rows
  appended, the READY wait rule of 3.13 (h), code_clean and the allowed hashes are unchanged.
- Section (i) of views_smoke passes: "PASS (i) 3.13 (h): a board whose month-t fed_gate has age 1 writes no row and
  returns 'waiting'", plus the two other (i) lines.
- The new line is not guarded. If the `reindex` ever raised (for example on duplicate month labels in the returns),
  the step would stop after the ledger file was written but before views_live.json is written, and the workflow
  (pipefail) would end without pushing (SHOULD 2).

### 8. Full suite
Clean clone at main 8854bbd, cache symlinked, no live files: `python3 tests/run_tests.py` ends
"VIEWS SMOKE OK" … "ALL TESTS PASSED", real 19m36.9s, exit 0.

### 9. What could bite after the first rebuild or the first unattended append
- (a) Pre-existing, not caused by this fix. The pinned commits macro-data 264d0a2 and situations-inputs 8a941ade are
  each held by ONE branch, and a workflow force-pushes that branch:
  - macro.yml runs on any push to main under macro/** without [skip actions], and does `git push -f … macro-data`;
  - situations_inputs.yml runs on a push to tools/situations_trigger/** or by dispatch.
  
  `git branch -r --contains`: 264d0a2 is held only by lead/macro-data, and 8a941ade only by lead/situations-inputs.
  3.12 item 12 says "macro-data 264d0a2 (branch monitor-data-2026-12-07)", but that branch holds only d28d93a.
  monitor-data is force-pushed this Saturday; d28d93a stays on monitor-data-2026-12-07, so a fresh clone must fetch that
  branch, not monitor-data. If either force-push happens, every pinned step in a fresh clone stops with "commit … not
  found" (SHOULD 6).
- (b) After this Saturday, anyone running views_smoke or `--step site` from a shallow clone gets PIN DIFFERS plus the
  unshallow hint. That is correct behaviour, but views_smoke then ends with "FAIL (j-real)" rather than a skip (SHOULD 1).
- (c) January: the live step is unchanged and rehearsed above. Its only new risk is the unguarded information line
  (SHOULD 2).

## Corrections

MUST: none.

SHOULD:
1. tests/views_smoke.py:880-889. The "SKIP (j-real)" branch is effectively unreachable, and a shallow clone with the
   pinned commits fetched gives "FAIL (j-real)" and then a SystemExit from `RU.Build`. Change: when `pinned_from_git`
   returns None AND `git rev-parse --is-shallow-repository` prints "true", print
   `SKIP (j-real) and (a) real data: shallow clone, the pinned board is not in history (git fetch --unshallow origin main)`
   and skip the real block. Otherwise keep the check as it is (a full clone without the pin must still FAIL).
2. macro/views/live.py:169-172. Wrap the information line in `try: … except Exception as e: log("views live:
   menu count not available (%s)" % e)`, or move it before `LG.append`, so a log line can never stop the step between
   the ledger append and views_live.json.
3. macro/views/inputs.py:56-67. Write the copy into a private folder: `out_dir or tempfile.mkdtemp(prefix="views_pin_")`,
   or pass the Build's work folder from `check_pins`. Alternatively open the `.tmp` with `os.O_CREAT | os.O_EXCL`. That
   removes the predictable shared name and the symlink-follow on the `.tmp`. Optionally re-hash the board path in
   `IN.readings` before reading it.
4. macro/views/inputs.py:51 docstring (and 3.13 (i) wording at the next protocol edit). The code reads the history of
   HEAD (`git log -- rel`), not of "main". The content is hash-checked either way, so add "(the history of HEAD)" to the
   docstring.
5. macro/views/inputs.py:71. When the working file is missing, the log says "has moved on (weekly rebuild)". Change it
   to "the working file is missing or has moved on".
6. Pre-existing (point 9a). Pin the two commits on branches that no workflow pushes, the way monitor-data-2026-12-07
   pins d28d93a, for example `macro-data-2026-11-01` at 264d0a2 and `situations-inputs-2026-12-07` at 8a941ade. Then
   correct 3.12 item 12's branch note as a logged clarification (it currently puts 264d0a2 on monitor-data-2026-12-07,
   which does not hold it).
7. Pre-existing. macro/views/site.py:463: `keys = sorted(set(w) | set(base))`. This makes `mean_points` and
   `mean_points_on` independent of the hash seed. Nothing visible changes, but views.json becomes byte-stable.

## Plain summary
The fix does what it says. Pinned steps always use the frozen board, even after the Saturday rebuild changes the file.
The live record keeps using the new weekly board. All tests pass. The corrections are small hygiene items, plus one
older risk: two of the frozen data snapshots are kept only on branches that a workflow can overwrite.

## RECHECK (2026-12-12)

Verdict: **APPROVED.** Every SHOULD item is in place as written: 1-5 and 7 in a786252, the rebuilt views.json in
2368f5b, and item 6 on GitHub. None of my attacks got other content through or made the resolver follow a link. All
tests pass. Nothing is open that blocks the weekly rebuild or the first unattended live append.

Setup: my own clone, pulled to main accc581, with the lead's refs fetched. The simulated-Saturday worktrees were rebased
onto it:
- built stamp only: board sha256 0aaca441…
- real `MONITOR_REFRESH=weekly monitor_build` rebuild: 117e2732…, with `/built` the only parsed difference

I used private TMPDIRs, wrote nothing to the cache, and made no commit, push or workflow run. I did not read the
builder's scratch.

R1. Diffs (`git show a786252 2368f5b`)
- a786252 changes only macro/views/inputs.py (+76/-19), live.py (+12/-4), site.py (+1/-1) and tests/views_smoke.py (+110/-18).
  - live.py: the count moved into `menu_missing_line(b, month)` and is called before `LG.append` inside
    `try/except Exception` ("information line not available: …"). The rows, the returned dicts, the READY wait,
    code_clean and the allowed hashes are untouched.
  - site.py: `keys = sorted(set(w) | set(base))` only.
  - inputs.py: the private folder, exclusive create, no-follow reads, the in-process cache, the `reason` text and the
    docstrings ("reachable from HEAD").
- No change to stances, scores, the registry, VERSION (monitor-2.0.0) or the workflows. Since 741e7e4 the only other
  code change in the repo is tools/gm_live_diag (a read-only diagnostic); gm/CHANGES.md changed text only.
- 2368f5b, parsed against its parent: `/built`, and `/paper/tilts/mean_points` 1.0018182726850462 -> …464. Nothing else.
- Item 6: `git ls-remote origin` shows macro-data-pin-264d0a2 = 264d0a2…, situations-inputs-pin-8a941ad = 8a941ade…
  and monitor-data-2026-12-07 = d28d93a…. No workflow names those branches (grep for `pin-` and `monitor-data-2026`
  in .github/workflows: none). MONITOR_PROTOCOL 3.13 (j) records this.

R2. Attacks on the new resolver (built-stamp worktree, moved board, `check_pins` with no `board=`)
- (a) The moved board was planted under the old shared name in TMPDIR. It was not used. The copy went to
  `<TMPDIR>/views_pinned_m77360z6/views_pinned_board_history_4f6fe7ca4b83_<random>.json`, folder mode 0700, file mode
  0600, content = pin, log "pinned board read from commit 9bb32f3".
- (b) A second resolution in the same process reused the same path after re-checking it.
- (c) The cached copy overwritten with the moved board: not used; a new random copy was made.
- (d) The cached path replaced by a symlink to the correct bytes: not used; a new copy was made.
- (e) The cached path replaced by a symlink to the moved working file: not used. The working file was unchanged.
- (f) `out_dir` filled with symlinks to a victim file: the copy took a new random name, is not a link, holds the pin,
  and the victim was untouched.
- (g) An `out_dir` that is itself a symlink to a folder is followed. That is the caller's folder; no code outside
  tests passes `out_dir` (grep).
- The private folder is deleted when the process exits (none left in any TMPDIR after the runs).
- The smoke test also forces a fixed name with a link and a file planted there; the resolver stops with PIN DIFFERS
  and the victim is untouched.
- Limits:
  - I ran as root, so I could not test an attack by another user. The modes were checked instead.
  - Between the check and `IN.readings` opening the path, only the same user could swap the file (0700 folder).
  - The comment on `_PIN_CACHE` names the key as (repo, rel, sha256) but it also holds `out_dir` (cosmetic).

R3. Live step (real-rebuild worktree; situations runner inputs-only in 18 s; header-only ledger copy, `--appended
2026-12-11`)
- CLI run: "0 of 21 menu items lack month 2026-11's return …", "378 rows appended for 2026-11 (board
  117e2732948e...)", exit 0. The ledger is byte-identical to the one the pre-recheck code wrote. views_live.json differs
  from that run only in `/built`.
- Through `live.run`, once normally and once with `menu_missing_line` made to raise KeyError:
  - both return `{'appended': 378, 'month': '2026-11'}`;
  - both write views_live.json;
  - the raising run logs "views live: information line not available: 'planted failure'";
  - the three ledgers are byte-identical;
  - the two views_live.json files differ only in `/built`.
- Against monitor-record's views_ledger.csv (unchanged since the first check): 378 rows, same keys and order, 0 stances
  differ. The rows carry the working board's hash 117e2732948e.

R4. tests/views_smoke.py

| copy | result |
|---|---|
| full clone, built-stamp board | 106 PASS, 0 FAIL, "PASS (j-real) …", VIEWS SMOKE OK, exit 0 |
| depth 1 of main, no pinned commits | 102 PASS, "SKIP (a) real-data truncation: pinned commits not reachable here", OK, exit 0 |
| depth 1 of the moved-board commit + pin branches | 102 PASS, "SKIP (j-real) and (a) real data: shallow clone, the pinned board is not in its history (git fetch --unshallow origin main)", OK, exit 0 |
| depth 1 of the moved-board commit, no pinned commits | 102 PASS, "SKIP (a) …", OK, exit 0 |
| depth 1 of main + pin branches | 106 PASS, "PASS (j-real) … (shallow clone that holds it)", OK, exit 0 |

Mutations (file restored afterwards; git status clean). Each one ends with exit 1:
- no sha check on `git show`: 6 (j) FAIL
- the working file's bytes written: 4 (j) FAIL, then a crash
- the cache reused without a re-check: 1 (j) FAIL
- links followed / no exclusive create: crash (ELOOP) in (j)
- resolver always None: (j) FAIL, then a crash
- the real board never found, in a FULL clone with the moved board: "FAIL (j-real)", the real block not run, exit 1 with
  no traceback

So a full clone fails loudly; only a shallow clone skips.

R5. views.json
- `--step site` on the real-rebuild worktree (moved board; one "pinned board read" line each) under PYTHONHASHSEED 0,
  1 and 12345: 0, 0 and 1 (`/built`) parsed differences between the seeds.
- Against the committed macro/site_data/views/views.json: `/built` only, for all three seeds.
- `python3 tests/gm_site_smoke.py` in a clean worktree at main: GM SITE SMOKE OK (0 FAIL), both without live files and
  with the gm-live-record files copied in. Its views checks (every score, label and p-value equals replay.json) pass.

R6. Full suite: `python3 tests/run_tests.py` in my clean clone at main accc581 (cache symlinked, no live files) ends
"VIEWS SMOKE OK" … "ALL TESTS PASSED", exit 0, in 25m08s (real time, with other runs alongside).

Still open (none blocking):
- the `_PIN_CACHE` comment;
- a shallow clone that holds the pin commits but not the pinned board now skips the real truncation check, by design,
  with one SKIP line;
- the attack by another user (R2 limits).

Plain summary: the corrections are in and work. The frozen board can only come from the frozen content. The weekly
live record is unchanged, and a failure in its information line can no longer stop it. The dashboard file no longer
depends on chance ordering. All tests pass.
