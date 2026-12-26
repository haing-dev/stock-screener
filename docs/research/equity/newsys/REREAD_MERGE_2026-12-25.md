APPROVED WITH CORRECTIONS. Head read: 65ed0ebf557b522be7e5210117ba861495203002 (agents/desks-merge, own copy /tmp/reread_merge/repo). No MUST found. Eight SHOULD items; S1 should be closed before the first sealing run.

Invented data only (24.6 kept); no return, record, pilot score or status opened.

## A. Seams a to g
- a (f): closed. Engine counts a company as read when any of the four seats holds an output (engine_cli.py:~470-486); fails when the count of the store is "not given" (part1_checks, f). Judge gives round_companies (judge.py:662-710, `held`). Tests from both sides: judge smoke G_INUSE, engine t_checks, e2e (90 held, 90 read). My plants G01-G04 (no count passes, off-by-one, judge seat only, no desk intersection) and J1, J2 (held never filled, key renamed) all caught. Remark: `held` and `read` both come from the same `res`, so (f) catches only a drop in engine_shape or a desk mismatch, not a fault inside `in_use`.
- b store name and password: one name DESK_JUDGE_STORE in desk_scan.yml, desk_judge_dry.yml, desk_scan_dry.yml; one secret SCREENER_PASSWORD in all three (engine reads DESK_SITE_PASSWORD or DESK_PASSWORD). No PORTAL_PASSWORD. e2e tests it (W3, W5 caught). Sealing run without the store refuses (G24, K3 caught).
- c frozen: one test, judge.frozen (judge.py:210), used by run_round (:587), run_t008_calls (:1039) and the engine texts_frozen. Empty `frozen_texts` = not frozen. Not frozen: round and T008 refuse; the engine's scan goes on and J is "cannot be computed (texts not frozen)". G08-G10, J9 caught.
- d feed completeness and events: Inputs.feed (engine_cli.py:~172): files and manifest exist, both name t and one version, signal sha = manifest sha, last status not an incomplete run of the same day. feed_events reads events.json.gz only when the manifest lists its sha, else refuses when t > D. G05-G07, K4 caught. The feed writes no signal file unless complete (run.py:338-346), so a missing status file cannot let an incomplete output through.
- e, f, g: as the note says (merges, tests list, workflows). No workflow starts on push or schedule (e2e checks `on` of all four).

## B. The lead's answers 1-7 and the addendum
1 Sales line: built. SALES_FALLBACK and the 2% rule are gone (secfacts.py:234 sales_table; no `0.02` left). 
2 One reader: built (secfacts.py:166 line_from filed last; :203 at; :209 qval; nearest then filed last; drivers call the same). G17, G18, H3 caught. NOT tested: the 6-day window itself (S3).
3 One membership: desks/members.py rows, used by packs.py:73 and engine_cli.py:356. H5 caught. Second count remains in desks/run.py panel_and_desk (status only, builder's note 1; no signal).
4 registry-check: built (engine_cli.py:103, :985), desk_scan.yml runs it after ledger-check and before the seal; dry run prints and goes on. G11, G12, K6, R1, W1 caught. Order in desk_scan.yml: ledger-check, snapshot, registry-check, seal, verify, ledger-check, in-time, then ONE step: store push (rebase, no force), then part 1 push; then part 2. The lead's list had store push after part 1; the merge pushes it before (re-read SHOULD 8). That is the safer order (a refused ledger push leaves the close recorded). I accept it; tests pin it (J4 caught).
5 M3, M4: as confirmed. 6 Hashes: H below. 
7 Dry workflow reads the store with close=False: built (desk_scan_dry.yml clone + DESK_SITE_PASSWORD; Inputs.judge). G16, J6 caught.
Addendum: judge_score.py:32 LATE_DAY = "2027-01-31"; t008_allowed refuses before it unless part 1 of 2026-12-31 is sealed; J10, G20 caught. 24.19's limit untouched (ledger.py).
Note: a "no scan" manifest cannot be written for the first scan (no_scan_cmd refuses when no earlier scan was made), so t008's "sealed = manifest exists" cannot be fooled by it.

## C. Re-read of engine-1.0.2
SHOULD 1-2 closed (G05-G07, G01). 3: closed; 4: closed (t_reread, clock moves). 5: closed (desk_scan.yml mode=no-scan, engine_cli.py:918; N1 caught; next scan not refused, test in t_reread). 6: closed (engine_cli.py:~960-985; K1, K2 caught). 8: closed (failed-try step uses `git diff --cached --quiet`, store pushed before part 1). 7 is the lead's.
Uncaught faults put back by hand, all now CAUGHT (my own variants of the anchors): F4 (C1), F5 (C2), F7 (C3), F8 (G21), F9 (C4), F12 (C11), F13 (C5), F14 (C6), F15 (C7), F22 (C8), S3-returns (C9), S12-tool (C10): 12 of 12.

## D. Scan days
One function, desks/days.py. Engine: engine_cli.py:329, Inputs.grid; judge: judge.py:116-152 (month_end_days, is_month_end); judge_score uses J.month_end. No second implementation left (ledger.next_month_end and feed.month_end are calendar functions for 24.19 and 24.20, correct). By hand from triage/panel.py scan_grid (nominal 15th and month-end; last trading day on or before): 2026-08-31, 2026-10-30 (31st is Saturday), 2026-11-30, 2026-12-31, 2027-01-29 (31st is Sunday). Run on a grid made by the real scan_grid: days.py, engine and judge all returned exactly these; 2027-01-31, 2026-10-31, 2026-11-13, 2026-08-14 are scan days for none. G13, J7, J8 caught.

## E. Workflows
- Only desk_scan.yml contains `HEAD:desk-record` (and no other workflow file in the repo names the branch with a push; judge dry and scan dry only clone it/store read-only). None starts on push or schedule.
- Failure behaviour: registry-check or ledger-check fails before any write: nothing pushed. Seal fails: failure step pushes the store if dirty (round close kept, 22.11) and a try line only if tries/<scan> exists and no folder for the scan; no part 1. Store push fails: nothing on the ledger. Part 1 push refused after store push: close kept, later try reads the same outputs.
- Secrets: SCREENER_PASSWORD only in the seal, no-scan and part 2 steps; SEC_USER_AGENT only in seal; judge dry: CLAUDE_CODE_OAUTH_TOKEN, SEC_USER_AGENT, password only in the run step; the model tool gets only PATH, HOME, token (ai.py:61).
- SHOULD S1, S5, S6, S7 below.

## F. Feed's last diff (cc0b1b5..513f9a8)
ids.py guard_old: `if c in run.old: continue` before the check and the `pop` removed: an old match that failed is never checked again in the run ("decided once", 15 (d)): true. "same" count compares company numbers by _cik. sec13f.py: retries collected in `retry` and done after the loop of first-time reads; same `tried` set, same counts (done, retried, retry_table), same record replaced only on a table. Nothing counted or stored differently except order. J3 (decided-once removed) caught by the feed smoke. Feed smoke OK: 51,625 checks, faults 70/70, 79/79, 99/99, 56/56.

## G. Own planted faults (about 64, one at a time; restored after each, git status clean)
CAUGHT 60; NOT CAUGHT 4 (3 real, 1 workflow):
- G19 at(): window 6 -> 7 days (secfacts.py): not caught by engine or judge smoke.
- H1 qval(): window 6 -> 7 days: not caught.
- H2 year_before() tolerance 10 -> 12 days (pack's growth reading): not caught.
- W7 desk_scan.yml: ledger-check always with --empty-ok (a wrong or empty checkout would pass for a later scan): not caught by e2e or engine smoke.
(H4 "sales_table fallback revived" was a bad plant on my side, not counted; K7 is equivalent with today's registry, not counted.)
Seam faults caught: G01-G12, G14-G16, G20-G24, J1-J10, K1-K6, W1-W5, R1, N1, C1-C11 (list in the scratch folder: /tmp/reread_merge/scratch/battery*.out).

## H. Registry
118 entries; code hashes pinned for four files only: desks/feed.py, engine_cli.py, figures.py, drivers.py. All equal sha256 of the files in my copy (script). `registry-check` exit 0. Tests: engine smoke line 47 REG_PIN (entries append-only), the registry-mismatch tests (G11, G12, K6, R1 caught), e2e "4 the registry's code hashes are those of the merged files". frozen_texts = {} (e2e checks that).

## I. e2e smoke (45 checks, 17 s)
Really run through the command lines in a temporary copy: judge_cli round, engine scan --dry, seal scan --first, second scan, returns, ledger-check, registry hashes, sealing without store, incomplete feed day, scan days from a grid made by triage/panel.py scan_grid. Faked: the feed output (layout written by hand, not made by a feed run; the real feed output is read in the feed smoke e2e_engine_reads), the model (stub tool), SEC (fixtures, SCREENER_FIXTURES), the Triage cache (invented), the clock (wrapper), texts frozen in the copy's registry, the store and ledger as plain folders (no git, no push, no rebase). Workflows only as text (parsed with yaml and grepped); order of steps is tested as text in the engine smoke.

## J. Findings
SHOULD S1 .github/workflows/desk_scan.yml, step "Part 2 and restatements": `engine_cli returns ... || echo "no part 2 written"` swallows every failure of `returns` (all exit 1: first scan, gap, look-ahead, a failed part 2 check), then restate and push run. And no input re-runs part 2 alone: mode=scan stops at "part 1 exists already"; mode=no-scan refuses for a made scan. 24.21 says a failed part 2 "tries again at the next run"; the next run writes part 2 of the NEXT month, and the gap check (no2) then refuses every later part 2 because the missing month has a later part 2. Evidence: engine_cli.py returns_cmd gaps (:814), main exit codes (:1042). Fix: skip part 2 explicitly only for the first scan (a distinct exit code or the workflow tests for an empty ledger before), fail otherwise; add mode=part2 (no registry check, no seal).
SHOULD S2 desks/engine_cli.py:213-215 (Inputs.judge) and :98 (texts_frozen): `except ImportError: return None`. In a sealing run an unimportable judge module silently drops the whole J family ("no judgment outputs"), against 24.21 (an input that exists and was not read is a failed try). Fix: raise Refused when close=True.
SHOULD S3 Tests miss the 6-day windows of 21.2 (G19, H1) and the pack's 10-day year tolerance (H2). Fix: boundary cases at 6 and 7 days for at(), qval() (three-month and cumulative paths), year_before().
SHOULD S4 W7: no test pins `--empty-ok` to first=yes in desk_scan.yml. Fix: one text check.
SHOULD S5 desks/judge_cli.py `close` command (and the judge dry workflow accepts any `step`): closes a round by hand at any time; 22.11 allows closing only by the part-1 run or the tenth day. Fix: drop the command or refuse it unless now is past the deadline.
SHOULD S6 registry-check covers four files. combine.py, book.py, ledger.py, secfacts.py, packs.py, judge.py, members.py, days.py (everything that gives a number) are only in the manifest's code list, not checked before sealing. Fix: pin every file of the manifest CODE list in registry (append-only entry) or have registry-check print and compare them.
SHOULD S7 desk_scan.yml: the token URL (REPO_URL) is in the job env, so pip and every python step see it; also SCREENER_FIXTURES is honoured by a sealing run (engine_cli.py:159, secfacts.py:46) and not recorded in the manifest. Fix: REPO_URL only in the push steps; refuse or record SCREENER_FIXTURES in non-dry seal.
SHOULD S8 Small: dry workflow always applies the first-scan minimum 82 for check (a) (no ledger, no password: prev None); the failed-try step's `pull --rebase || true` may leave a half rebase before the push; a third pending run in group desk-judge-store drops the older pending run (a pending sealing run near the 2027-01-29 limit could be dropped by two judge dispatches); the judge's `round_companies`/(f) pair is not independent (see A).

## What I ran
Engine smoke without mutants (290 checks, 6 s) as baseline and after each plant; e2e (45 checks); judge smoke --no-mutants (337 checks, 34 s); feed smoke in full (51,625 checks, 264 s, OK); a script for the scan days; a script for the registry hashes; battery of single plants (scripts battery.py, plants1-5.json in /tmp/reread_merge/scratch). Not run: engine and judge planted-fault runs, tests/run_tests.py.

## Could not check
Workflows on GitHub (never run; text only); real data (24.6); the real feed's EDGAR path; whether `git pull --rebase` on the store behaves as intended with two writers; the model tool; that SIC/members rows match the 164 of the cover check; CHANGES.md rows for the builders' choices (SHOULD 7, the lead's).
