# Handoff history: the 'Open now' section of CLAUDE.md as it stood on 2026-12-30 before the night work of A22 was done

Superseded on 2026-12-30 10:30 UTC by the section of the same name in CLAUDE.md (run record: V04_REGISTRATION A22 item 11, entries (a) to (k)). Kept word for word.

## Open now (A22 build: state of 2026-12-29 22:20 UTC; biotech part done 2026-12-30 01:15 UTC)
NIGHT WORK SCHEDULED: trig_01Sh2r3gv9DtBYvNsBAiE52s fires 2026-12-30 08:00 UTC into the session of 29 Dec (items 1, 3,
4 and, if time, 5 below: feed corrections + re-read + merge + artifact; eq_reva corrections; reading round 3). She was
told it would use about 2.5 to 3 million tokens while she is not working.
1. SCREENS FEED + 13F COMPARISON (branch `agents/screens-feed-1.0.0`, head 8ea0b303 since the holders step; NOT merged): built, rehearsed
   (run 52619980495), re-read by Sonnet (3 of 3 planted defects found; real findings in `docs/research/equity/
   screens_feed/CHECK_FEED_1.0.0_2026-12-29.md`). NEXT: correction round 1 by an Opus builder (brief
   `screens_feed/build_briefs/CORRECTIONS_1_2026-12-29.md`, 22 points (22 = the holders module): survivorship in list B, list O's portfolio
   rule, amendment look-ahead, the vacuous planted-fault run of the feed test, secrets scoped to one step, holdings
   list, hold for lists of desk-field companies, ...), then a Sonnet re-read with planted faults, the merge (a merge
   under screens/** starts a live run), a rehearsal, the artifact from the corrected feed.
2. THE ARTIFACT (private to her): "Investor screens", slug 68916118-fea4-4ec6-918d-695331e2f2c3
   (https://claude.ai/artifact/DuvcUTCYMybQ4s4Csyv1GN), version 1798616468-c701 (2026-12-30): REBUILT TO HER
   DASHBOARD HOUSE RULES (her message of 30 Dec; rules = private project doc `claude/dashboard_house_rules_2026-12-30.md`;
   how each is applied: `docs/research/equity/screens_feed/ARTIFACT_HOUSE_RULES_2026-12-30.md`). Tabs Overview, Picks,
   Criteria, Track Record, Filings, Held By; the screen picked from a list; every table total first with chevrons;
   no text on a tab (Basis and Notes tables at the end); red mark "Not Confirmed" on the filings and held-by tables.
   Page code is the artifact's own, in four parts: `screens/artifact/index.html` + `style.css`, the payload,
   `engine.js` (pure functions), `app.js` (the site's `screens/web` is no longer reused and was not changed). Data:
   rehearsal feed of run 52677689773 (`feed_private/payload_dry3.json`), built with `--no-lists` and both notices.
   Counts unchanged: 120 of 321 passers held by at least one of 17 investors (Gotham not read), 36 at 1% or more.
   HOW TO REFRESH: `git show origin/screens-feed-dry:feed.bin` (later `origin/screens-feed:feed.bin`) ->
   `screens/feed_open.py FEED.bin /home/claude/newsys/feed_keys/feed_private_key.pem OUT.json` (on the feed branch
   until the merge: `/tmp/feed_build/repo`) -> `python3 screens/artifact/build.py OUT.json DIR ["FILINGS NOTICE"]
   [--holders-notice "TEXT"] [--no-lists]` (a notice = the red mark; drop it once the block's code is checked) ->
   `node screens/artifact/check.js DIR` must end "failed 0" (also `node screens/artifact/check.js` on an invented
   payload) -> a look in the viewer -> list_files, then publish_files with slug and base_version (index.html, app.js,
   style.css, payload.json). Opened payloads stay in `/home/claude/newsys/feed_private`. Any page change keeps the
   house rules (the check enforces them) and the hand-over reply follows the rules' section 9; after her feedback,
   add the new rule to the project doc and save it again (its section 10). STILL TO BUILD: the holdings table
   (correction 17), lists B and O on the page (their tables exist in `app.js`, shown when the feed has them), the
   scheduled refresh (each quarter-end list, each 13F deadline, monthly; a fresh session has no private key: it
   passes its own public key to the rehearsal workflow as input `feed_key`). Awaiting her word on the choices listed
   in the hand-over of 30 Dec (input colours on the lists, Notes folded, one index.html or separate files).
3. WRDS STEP: `eq_reva` 1.0.0 merged on main (d727577a), re-read by Sonnet (3 of 3 planted defects found; note
   `purchases/CHECK_EQ_REVA_1.0.0.md`); on the PC `runner\lib\eq_reva.py` = sha256 67ad8ff3...; pull done 22:12 UTC
   (reva_s34 86,883 rows, 50 sets present); report job `eq_reva_v1` (Einhorn, Bloomstran, Greenblatt) queued 22:16
   UTC: read `runner\results\eq_reva_v1.txt` PRIVATELY into `/home/claude/rev_private/a22/`. Correction round 1
   (operational points and test gaps, no figure changes): brief `purchases/EQ_REVA_CORRECTIONS_1_2026-12-29.md`,
   not started; after it the lib file on the PC changes (new hash).
4. READING ROUND 3 (NOT started; run when she is not working): six blind Sonnet readers on `/home/claude/said_work/
   v3` (parts EIN, BLO1, BLO2, GRB1, GRB2, GRB3; launch text `v3/READER_PROMPT.md`, checker `v3/check_quotes.py`),
   then the Opus second reader (BRIEF_SECOND_v1), verdicts with `/home/claude/rev_private/reconcile.py`, specs
   through `make_spec.py`, code check, rehearsal, switch-on. Einhorn's material is thin (three documents).
5. Pilecki's screen needs a financials panel from public data (builder not started).
6. BIOTECH PART OF T009: DONE 2026-12-30 (code tm-1.1.2 on main since f7761753; its commits were rebased onto main). Result: NO PREDICTIVE POWER SHOWN; no label
   (both old readers fail the 5% rule). 201 companies, 153 reads, event set 72, 35 settled events; list P1 +7.7
   points at 12 months but -6.4 without its best two, ahead of 48.5% of random lists; a flat 83% beats every
   reader's chances; companies whose event succeeded: median 20.8 points BEHIND the group. About 4.1M tokens. Two
   independent Sonnet re-reads with planted defects BEFORE the scoring (3 of 3 and 2 of 2 found), two correction
   rounds, addendum section 13 registered before arm L. Public note `newsys/timemachine/
   TIME_MACHINE_BIOTECH_RESULT_2026-12-30.md`; names in project docs `claude/time_machine_biotech_names_2026-12-30.md`
   / `..._result_...` and in `G:\My Drive\Screener project\Time machine test`. Private work
   `/home/claude/newsys/tm_private/bio`. Still open for T009 as a whole: nothing registered; the chain part's own
   re-read (spec section 12) was never made for its scoring code (the biotech re-reads covered tm.py only where
   tmbio calls it).
7. Append the run record under A22 item 11 as steps finish; tell her usage in terms of her 5-hour window. Usage so
   far (agents, by their own running counters, 2026-12-30 01:15 UTC): about 2.3M tokens (Opus builders: feed
   0.41M, eq_reva 0.35M, biotech 0.56M; four Sonnet re-reads 0.95M), plus the lead's own turns (long: about four
   hours in one turn); the biotech runs 4.1M on the runner.



# The 'Open now' section as it stood on 2026-12-30 15:00 UTC (before her seven points of that day and addendum A23)

Kept word for word.

## Open now (state of 2026-12-30 10:30 UTC: the A22 night work is DONE; run record A22 item 11 (g) to (k))
1. FEED + 13F COMPARISON + HOLDERS: merged (200817a4: feed-1.0.2, filings-1.0.2, holders-0.1.2) and LIVE in
   `screens.yml` (branch `screens-feed`, sealed; steps soft-fail). Two correction rounds, two re-reads with planted
   defects (3 of 3 each); notes `screens_feed/CHECK_FEED_1.0.0_...md`, `CHECK_FEED_1.0.1_2026-12-30.md`. Left: one
   test gap (a replay quarter without members and without a period end); "Mangrove Partners" stays unresolved by
   name (the investor has a book through his other filer).
2. THE ARTIFACT (private to her): "Investor screens", slug 68916118-fea4-4ec6-918d-695331e2f2c3
   (https://claude.ai/artifact/DuvcUTCYMybQ4s4Csyv1GN), version 1798625962-236e (2026-12-30 10:19 UTC): EIGHT
   screens from the LIVE feed of run 52728072907 (`feed_private/payload_live2.json`), built to HER DASHBOARD HOUSE
   RULES (private project doc `claude/dashboard_house_rules_2026-12-30.md`; how each is applied:
   `docs/research/equity/screens_feed/ARTIFACT_HOUSE_RULES_2026-12-30.md`), no "Not Confirmed" marks left, with the
   holdings of each latest filing and the paper lists B and O. Page code in four parts: `screens/artifact/index.html`
   + `style.css`, the payload, `engine.js`, `app.js`. HOW TO REFRESH: `git show origin/screens-feed:feed.bin > F` ->
   `python3 screens/feed_open.py F /home/claude/newsys/feed_keys/feed_private_key.pem OUT.json` -> `python3
   screens/artifact/build.py OUT.json DIR ["FILINGS NOTICE"] [--holders-notice "TEXT"] [--no-lists]` (a notice = the
   red mark; none needed now) -> `node screens/artifact/check.js DIR` must end "failed 0" (also without DIR, on an
   invented payload) -> a look in the viewer -> list_files, then publish_files with slug and base_version
   (index.html, app.js, style.css, payload.json; the payload is about 16 MB). Any page change keeps the house rules
   (the check enforces them); the hand-over reply follows the rules' section 9; after her feedback add the new rule
   to the project doc and save it again. STILL TO BUILD: the scheduled refresh (each quarter-end list, each 13F
   deadline, monthly; a fresh session has no private key: it passes its own public key to `screens_feed_dry.yml` as
   input `feed_key`). Not seen by eye: the paper-lists tables; her screen size. Awaiting her word on the eight
   choices of the hand-over of 30 Dec (yellow inputs on the lists, Notes folded, separate files, ...).
3. WRDS MODULE: `eq_reva` 1.0.2 merged (144c4e04; sha256 205911c4...8f58). ON THE PC `runner\lib\eq_reva.py` IS
   STILL 1.0.0 (67ad8ff3...): when the bridge is back, copy the new file (fresh outputs name, stage back, compare
   sha256). No run is waiting; a run of 1.0.2 takes fresh job names (`eq_reva_pull_v2`, `eq_reva_v2`).
4. READING ROUND 3: done. Bloomstran -> `v_blo` (6 criteria), Greenblatt -> `v_grb` (7), Einhorn: no screen (one
   criterion). Private tables: project doc `claude/equity_verified_criteria_a22_2026-12-30.md`; THE DRIVE COPY IS
   STILL DUE (bridge was off): `/home/claude/rev_private/a22/equity_verified_criteria_a22_2026-12-30.md` ->
   `G:\My Drive\Screener project\Investor verified criteria`. Work: `/home/claude/said_work/v3`,
   `/home/claude/rev_private/a22` (`reconcile_a22.py` = the registered rule on round 3).
5. ON THE WAY TO TEN SCREENS (eight run): Pilecki's financials panel (A22 item 5; builder NOT started: the usage told
   to her for the night was used). NIGHT WORK 2 SCHEDULED: trig_015VbPxEibcWsh9MjhXq9ib3 fires 2026-12-31 08:00 UTC
   into the session of 29 Dec (Pilecki's panel, the two PC copies, the artifact); she was told about 0.6 to 0.9M
   tokens and that a "stop" from her cancels it. Then the reserves of A22 item 2 (Greenberg and Stahl need new documents; Davis, Spier,
   Begg a WRDS record check with her login; Russo, Baker). Tell her the usage before either starts.
6. FIRST LISTS: all eight screens form their first paper list on 2026-12-31 (the two new ones too: A22 item 6, first
   clause; she had been told 2027-03-31 and was told of the change on 30 Dec). When the panel of 2026-12-31 is in
   (first days of January): read `origin/screens-status:status.md` (formations 1 for each of the eight) and refresh
   the artifact. Rule 24.6 is then in force: do not open `v_zla`'s record or replay lines.
7. T009 (time-machine test): both parts done, no predictive power shown; the chain part's scoring code never had its
   own re-read (spec section 12). [`docs/handoff/CLAUDE_HISTORY_2026-12-30.md` item 6; notes under `newsys/timemachine/`]
8. Usage of the night of 30 Dec (agents, by their counters): about 2.9M tokens (six readers 1.04M, three second
   readers 0.35M, three Opus builders 0.73M, four Sonnet re-reads 0.80M), plus the lead's own long turn. Told
   beforehand: 2.5 to 3M.

