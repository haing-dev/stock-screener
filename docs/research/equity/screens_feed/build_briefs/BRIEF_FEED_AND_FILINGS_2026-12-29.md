# Builder's brief: the screens feed and the comparison with 13F filings

You are the BUILDER (Opus). Registered text you build to: `docs/research/equity/V04_REGISTRATION.md`, addendum A22
(items 7, 8, 9 above all). Read A22 first. Read CLAUDE.md only where this brief points to it: most of it is other work.

Your clone: `/tmp/feed_build/repo`, branch `agents/screens-feed-1.0.0`. Work only there. Never touch
`/home/claude/stock-screener`. Commit after every step (author `Claude <noreply@anthropic.com>`, message starts with
`[skip actions]`), and push the branch with `git push -q origin agents/screens-feed-1.0.0` after each commit (if a
push is refused, go on and say so in your report).

The work has TWO PARTS. Do PART 1, then STOP and report. Part 2 starts only when the lead tells you.

## What this is for

The user wants the investor screens (package `screens/`, six screens running on the site behind a password) as a
PRIVATE CLAUDE ARTIFACT. An artifact page cannot fetch anything from other hosts, so the runner must hand the
payload to a Claude session: sealed to a public key, pushed to a branch as ciphertext, opened by the session with the
private key, and published by the session. Part 1 builds that hand-over for the payload the site already has.
Part 2 adds the comparison with each investor's own 13F filings (A22 item 7).

## Hard rules (both parts)

1. THE REPOSITORY IS PUBLIC. Nothing that names a company together with one of our marks (a pass, a place, a list, a
   return) may appear in any committed file, branch, log line, workflow output, status file, test output, or in your
   report to the lead. Company names live only inside the sealed feed. Statuses and logs hold COUNTS only.
   The names of 13F filers (managers) are public and may be printed with counts of filings, quarters and positions,
   but not with a catch rate or any pass / fail figure.
2. Never print, echo, log or commit a secret (SEC user agent, passwords, API keys). Use them only through the
   workflow's `env`, as the existing workflows do.
3. Do NOT change: anything under `desks/` (hash-pinned; `python3 -m desks.engine_cli registry-check` must still print
   0 differences), `screens/ver.py`, `screens/kan.py`, `screens/base.py`, `screens/data/verified.json`,
   `screens/data/criteria.json`, `screens/data/history.json` (tests/screens_smoke.py pins their hashes), anything
   under `gm/`, `macro/`, `triage/`, `qs/`. You may IMPORT from them. `screens/run.py` may get small additions (a
   new sub-command, a helper); it must compute exactly the same picks, replay and record as before (prove it with a
   test), and its VERSION becomes `screens-1.3.0`.
4. The live workflow `.github/workflows/screens.yml` must keep doing exactly what it does today; you only ADD steps
   after its last step, and a failure of an added step must not fail the site or the record (use
   `continue-on-error: true` on the added steps and print the failure as a counts-only line).
5. No return of any list is to be read by you or printed anywhere in clear. Returns exist only inside the sealed
   feed. In tests use invented companies and invented returns only.
6. Tests: write the tests first where you can. Run `python3 tests/screens_smoke.py`, your new test, and the
   registry check. Do NOT run the full suite `tests/run_tests.py` (it takes more than an hour); the lead does that.
7. Keep your own output short. Never print a whole file or a long listing.

## PART 1: the sealed feed for the payload the site already has

### 1.1 `screens/feed.py` (new; version string `feed-1.0.0`)

- `build(outs, recs=None, filings=None, holds=None)` returns the feed's payload: exactly
  `screens.run.site_data(outs, recs)` plus two keys: `"feed": {"version", "made" (UTC), "holds": [...what was held
  back, as counts and reasons...]}` and `"filings": filings` (None in part 1).
- THE HOLD OF A22 ITEM 9, applied inside `build` before anything is sealed. Read it from
  `screens/data/feed_holds.json` (new file, committed):
  `{"rule": "desk registration 24.6", "screen": "v_zla", "after": "2026-12-31", "released": false}`.
  While `released` is false: (a) every return of the screen `v_zla` for a period that ENDS after `after` is removed
  from the payload (set to null and mark the entry `"held": true`): look at every place of the payload where a return
  of a list can sit (`live.replay.quarters`, any per-list or per-company return inside the replay, `record` and what
  it holds), not only the one you first find; (b) every single company's return after `after`, in ANY screen's
  blocks, is removed when the company is in v_zla's field (use the loaded v_zla screen object's own field test from
  `screens/ver.py`: do not re-type the SIC ranges). Returns of periods that end on or before `after` stay. Say in
  `feed.holds` how many values were held, per screen. If the payload's shape makes (b) impossible to decide for some
  block, hold that block's post-`after` returns for every company and say so.
- `seal(payload, pub_pems)` -> bytes. One container per public key, the scheme of
  `tools/equity/timemachine/tm.py: sealed_for_lead` (RSA-OAEP with SHA-256 wrapping an AES-256-GCM key), with the JSON
  gzip-compressed before encryption, and a `kid` = first 16 hex digits of the sha256 of the public key's DER bytes.
  Container = one JSON object `{"v": 1, "alg": "RSA-OAEP-256+A256GCM+gzip", "kid", "key", "nonce", "body"}` (base64).
- A command for the runner: `python -m screens.run feed --out DIR` (or `python -m screens.feed`), to run AFTER the
  picks exist in `cache/screens/out/`. It writes `DIR/feed.bin` sealed to the standing key
  `screens/data/feed_pub.pem` (copy it from `/tmp/feed_build/feed_pub.pem` and commit it), and, when the environment
  variable `SCREENS_FEED_KEY_B64` holds a base64 PEM public key, also `DIR/feed_<kid>.bin` sealed to that key. It
  also writes `DIR/status.md`: counts only (screens in the feed, companies per screen, passers per screen, quarters in
  each replay, values held back, bytes of the payload raw / gzip / sealed, the kids). It must REFUSE to write the
  payload unsealed, except in the demo of 1.3.
- The record summaries (`recs`): the live workflow has them in memory when it builds the site. Give the feed the same
  summaries the site gets. In the rehearsal workflow read the ledger from branch `screens-record` READ-ONLY with the
  same password variables the live workflow uses; never write to that branch from the rehearsal.

### 1.2 `screens/feed_open.py`

`python3 screens/feed_open.py FEED.bin PRIVATE_KEY.pem OUT.json` for the Claude session: opens a container, checks
the kid against the key, writes the JSON. Standard library + `cryptography` only.

### 1.3 Tests: `tests/screens_feed_smoke.py` (add one line for it in `tests/run_tests.py`)

- Seal and open round trip with a key pair made inside the test; a wrong key fails; two keys give two containers;
  the kid rule; the command refuses to write an unsealed payload.
- The hold: invented payloads where v_zla has replay quarters that end before, on and after 2026-12-31, a record
  with returns after it, and other screens that hold a company of v_zla's field: the right values are held and
  nothing else changes; with `"released": true` nothing is held.
- `site_data` is unchanged by your work: the payload minus the keys `feed` and `filings` equals
  `screens.run.site_data(...)` on the same inputs when nothing is held.
- `python3 tests/screens_feed_smoke.py --demo DIR` writes an UNSEALED demo payload `DIR/payload.json` built from the
  invented companies that `tests/screens_smoke.py --demo` already uses (every running screen, a replay, a record),
  for the lead to build the artifact page against. Invented names only.
- At least 15 planted faults of your own in `screens/feed.py` (each a one-line change that breaks a rule above) must
  make the test fail; say how many of how many were caught.

### 1.4 Workflows

- `.github/workflows/screens_feed_dry.yml` (a placeholder is on main; replace it on your branch): by hand only;
  input `feed_key` (optional base64 PEM). It restores the Triage work cache read-only as `screens_dry.yml` does, runs
  the screens as the LIVE workflow does (the screens that run on the site, with the replay; not the switched-off
  ones), builds no site, seals no record, deploys nothing, builds the feed and force-pushes ONLY `feed.bin`,
  `feed_<kid>.bin` (if a key was given) and `status.md` to branch `screens-feed-dry`. Mind which environment
  switches `screens_dry.yml` sets (`SCREENS_COUNTS_ONLY`, `SCREENS_VER_ALL`) and what they do in `screens/run.py`:
  the feed needs the full rows in memory, the logs still hold counts only.
- `.github/workflows/screens.yml`: after its last step add the feed step(s): build the feed from the same `outs` and
  record summaries, force-push `feed.bin` and `status.md` to branch `screens-feed`. Rule 4 above applies.
- Start the rehearsal yourself once the tests pass:
  `gh workflow run screens_feed_dry.yml --ref agents/screens-feed-1.0.0`, wait for it (`gh run list --workflow
  screens_feed_dry.yml --limit 3`, `gh run view <id>`), then read `git fetch -q origin screens-feed-dry && git show
  origin/screens-feed-dry:status.md`. If `gh workflow run` answers 404 right after a push, look at `gh run list`
  before trying again. Fix what fails. Do NOT open the feed yourself: you do not have the private key.

### 1.5 Note

`docs/research/equity/screens_feed/FEED_AS_BUILT.md`: the payload's keys (what the lead needs to draw the page: for
each screen where the wording, the rule columns, the company rows, the replay quarters and the record sit), the hold,
the container, the commands, your code-level choices (numbered), what you did not do.

### Report for part 1 (short)

Branch and last commit; test counts; planted faults caught; the rehearsal's run id and the counts-only status (paste
its lines); payload size raw / gzip / sealed; choices the lead must know; anything that did not work. No company name.

## PART 2 (only when the lead says go): the comparison with the 13F filings, A22 item 7

### 2.1 `screens/filings.py` (new) and `screens/data/filers.json` (new)

- `filers.json`: screen key -> `{"investor", "filers": [{"name", "cik"}]}` for the screens that run: `kan` and
  `v_kan` (Valley Forge Capital Management), `v_nyg` (Harris Associates), `v_rob` (Robotti: the 13F filer is filed
  under Robert Robotti / Robotti & Company Advisors), `v_zla` (Analog Century Management), `v_hoh` (TCI Fund
  Management), and, ready for later screens: Gator Capital Management (Pilecki), Greenlight Capital / DME Capital
  Management (Einhorn), Semper Augustus Investments Group (Bloomstran), Gotham Asset Management (Greenblatt), Brave
  Warrior Advisors (Greenberg), Davis Selected Advisers (Davis), Horizon Kinetics Asset Management (Stahl). RESOLVE
  EVERY CIK ON THE RUNNER from the SEC itself (EDGAR company search or the 13F data sets' cover pages) and print the
  filer name the SEC holds beside each (public): never type a CIK from memory. A filer that changed its filing
  entity gets both, with the quarters each covers.
- Reading filings: import the readers of `desks/sec13f.py` (data sets and single filings on EDGAR) and the
  identifier look-up of `desks/ids.py`; do not edit them; keep your own small cache under `cache/screens/filings/`
  (the workflow caches it with the Actions cache; a cold cache must rebuild in a few minutes). Per filer and
  quarter-end: the 13F-HR for that period, a later RESTATEMENT replaces it, a NEW HOLDINGS amendment adds to it; rows
  with a put / call mark are left out; values in dollars at every date (mind the SEC's change of unit).
- Companies: CUSIP -> company through `desks/ids.py`, then to the panel's company by SEC number. A position that is
  not a company of the screens' universe is counted as "outside".
- Per filer and quarter q that the panel can serve (the replay's quarter-end scans): holdings and weights; against
  q-1: new (not held at q-1, by company), added (shares up at least 20%), cut, sold out; purchases = new positions
  of at least 1% of the book at q.
- Each purchase of quarter q: pass or fail on the investor's screen as it stood at the quarter-end scan BEFORE q,
  with the ids of the rules it failed. Use the engine's own computation at that scan (accounts as filed), the way
  `replay` does: no second implementation of a rule.
- Catch rate and chance as A22 item 7 says, with counts; no rate under 20 purchases (counts only).
- Each company that passes today: held or not held in the latest filing, and its weight there.
- The three paper lists S, B, O of A22 item 7 with their returns from the panel's period returns (the files `replay`
  reads), and the hold of item 9 applied to Zlatev's lists and to single companies of his field.
- The payload block `filings`: per screen key: investor, filers, latest filing (period, filing day), book summary
  (positions, value, matched share), the latest quarter's new / added / cut / sold lists with weights and marks, the
  purchases table over the quarters, the catch rate block, the held marks for today's passers, lists S / B / O, and
  the limits to print (A22 item 7's last sentence, plus what you find: unmatched share, firm-wide filer).
- Status lines (counts only): filers resolved, quarters read, positions, matched share, purchases counted.

### 2.2 Tests

Invented filings and companies: new / added / cut / sold; a changed CUSIP of the same company is not a purchase; the
1% rule at the first quarter-end; options rows left out; restatement and new-holdings amendments; the unit change;
pass at the scan BEFORE the quarter (not the scan of the quarter); catch rate arithmetic and the 20-purchase floor;
lists B and O and their dates; the hold; nothing printed in clear. At least 25 planted faults caught.

### 2.3 Rehearsal and report

Run the rehearsal workflow again; report as in part 1, plus per filer the public name and counts.
