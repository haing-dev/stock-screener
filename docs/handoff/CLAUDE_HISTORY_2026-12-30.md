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



## "Open now" as it stood on 2026-12-30 17:00 UTC (superseded 2026-12-31 05:15 UTC, when the top 25 funds and the additions went onto the page)

1. FEED + 13F COMPARISON + HOLDERS: merged (200817a4: feed-1.0.2, filings-1.0.2, holders-0.1.2) and LIVE in
   `screens.yml` (branch `screens-feed`, sealed; steps soft-fail). Left: one test gap (a replay quarter without
   members and without a period end); "Mangrove Partners" stays unresolved by name. The page no longer shows the
   filings block (A23 item 5); it stays in the feed.
2. THE ARTIFACT (private to her): "Investor screens", slug 68916118-fea4-4ec6-918d-695331e2f2c3
   (https://claude.ai/artifact/DuvcUTCYMybQ4s4Csyv1GN), version 1798651450-4c35 (2026-12-30 17:24 UTC), built to HER
   DASHBOARD HOUSE RULES (private project doc, saved again after this round; how each is applied:
   `docs/research/equity/screens_feed/ARTIFACT_HOUSE_RULES_2026-12-30.md`, "Round 3" to "Round 6"). The screens carry ONE-WORD SHORT NAMES on the page (`SHORT` in
   `screens/artifact/engine.js`; a new screen needs an entry). FOUR TABS:
   Summary (first; one row a company that passes at least one screen, ranked by the funds that hold it with HIGH
   CONVICTION = 2% of a book or more, then by the funds adding; each stock carries a tag a screen and the top strip's tags filter by screen; her
   rounds 5 and 6), Picks (every company that misses at most two rules, grouped; two column groups that fold: Criteria, and Top
   Funds = the investors of `top_filers.json` IN ORDER OF THEIR OWN PERFORMANCE, the rows of each group ranked by
   who holds them, NO share on total or group rows: her round 4), Criteria, Track Record (one table: each
   screen's replay by calendar year; 2024 is empty because the price history starts 2024-12-31). No Match column.
   HOW TO REFRESH: `git show origin/screens-feed:feed.bin > F` -> `python3 screens/feed_open.py F
   /home/claude/newsys/feed_keys/feed_private_key.pem OUT.json` -> `python3 screens/artifact/build.py OUT.json DIR --funds
   /home/claude/newsys/feed_private/funds_perf_interim.json` (the PRIVATE ranking of the funds: key, rank, r4, and `out` = the investors left out by her rule with the
   reason; every investor of the feed must be in one of the two; after the job of A23 item 9 a new file for the 25) -> `node screens/artifact/check.js DIR` must end "failed 0" (also without DIR, on an invented payload) -> a look
   in the viewer (for the track record use a look-only build with `v_zla`'s replay figures replaced: the lead does
   not read them) -> list_files, then publish_files with slug and base_version (index.html, app.js, style.css;
   payload.json when it changed: the ranking is merged into it, about 16 MB). The hand-over reply follows the rules' section 9. STILL TO
   BUILD: the scheduled refresh (a fresh session has no private key: it passes its own public key to
   `screens_feed_dry.yml` as input `feed_key`). Awaiting her word on the eight choices of the first hand-over and
   those of rounds 3 and 4 (no market line on the track record; both column groups open at first; shares-based
   "added"; `nyg` as the tenth strategy; rows ranked inside each group; the universe bars of the top 25; the
   summary holds passers only; high conviction at 2%; the summary is the opening tab).
3. WRDS MODULE: `eq_reva` 1.0.2 merged (144c4e04) and ON THE PC since 2026-12-30 16:33 UTC (`runner\lib\eq_reva.py`
   read back, sha256 205911c4...8f58). A run of 1.0.2 takes fresh job names (`eq_reva_pull_v2`, `eq_reva_v2`).
4. READING ROUND 3: done (Bloomstran -> `v_blo`, Greenblatt -> `v_grb`, Einhorn no screen); the private tables are in
   the project doc and, since 2026-12-30 16:33 UTC, in `G:\My Drive\Screener project\Investor verified criteria`.
5. A23 = TWELVE STRATEGIES (eight run). She was told on 30 Dec: night 1 about 2 to 2.5M tokens, night 2 about 1.2
   to 1.8M, a "stop" cancels either. NIGHT 1 = trig_015VbPxEibcWsh9MjhXq9ib3, 2026-12-31 08:00 UTC, in this
   order (its own text names Pilecki only; THIS LIST IS THE SCOPE): (a0) THE TOP 25 FUNDS (A23 items 9 and 10 i: a report over
   `eq_rec`'s saved pull, `mw20` chained 2022-01..2025-12, bars as registered, THE FIRST 50 listed; its own
   seal-exempt job name; Opus builder, Sonnet re-read; needs her WRDS login; the report is private); each of the 50
   classed from the firm's own description and QUANT FUNDS, PRIVATE EQUITY / VENTURE AND SYSTEMATIC MACRO LEFT OUT
   (one line of reason each in the private note; doubtful ones kept and named to her); the first 25 left, their SEC filer names word for word into
   `top_filers.json` in rank order, a new private ranking file for the build, the red mark "Top 25 Funds: Not
   Available Yet" goes; a preview from the November scan was shown to her (`rev_private/a23/scan_4y_preview.json`);
   (a) holders next version with what each fund
   added in the quarter (A23 item 4: weight x share change / shares now, as a FIFTH FIGURE of each holding: A23
   item 10 iv; the page and its check already read it; Opus builder, Sonnet re-read with planted
   defects, rehearsal `screens_feed_dry.yml`, merge), then the page's fund cells read `20% (+5% Q3/26)` and the red
   mark "Added in the Quarter: Not Available Yet" goes; (b) Pilecki's financials panel (A22 item 5); (c) the LSEG
   request file for `nyg` (A23 item 3: about 350 companies, four fields, dated 2026-12-31; proven formula forms in
   `LSEG_equity_probe2_2026-11-20.md`; identifiers live on the PC only; C1 before it goes to her) into
   `G:\My Drive\Screener project\LSEG\12_large_and_discounted` with a README; (d) with the bridge and her WRDS
   login: a count of the library by investor (A23 item 2 e), ONE record job under
   rule v4 (Spier, Begg, the new names) and the purchase profiles of Baker and Davis (`eq_reva_pull_v2`). NIGHT 2 =
   trig_01Ck89FNeuMrzoL9pNBa7Cko, 2027-01-01 08:00 UTC: reading round 4 (Baker, Davis; Spier, Begg and others only if the record
   job admits them), verdicts, screens through `verx.py`, private tables to the project doc and her drive. The PC
   side of `nyg` (reader job, marks sealed to the feed's key, the engine's hook) follows her first refresh.
6. FIRST LISTS: all eight screens form their first paper list on 2026-12-31; a strategy switched on before those
   lists are sealed (first days of January) joins them, else 2027-03-31 (A22 item 6). When the panel of 2026-12-31
   is in: read `origin/screens-status:status.md` (formations 1 for each) and refresh the artifact. Rule 24.6 is then
   in force: do not open `v_zla`'s record or replay lines.
7. T009 (time-machine test): both parts done, no predictive power shown; the chain part's scoring code never had its
   own re-read (spec section 12). [`docs/handoff/CLAUDE_HISTORY_2026-12-30.md` item 6; notes under `newsys/timemachine/`]
8. Usage: night of 30 Dec about 2.9M tokens by the agents' counters (told 2.5 to 3M). Round 3 of the page on 30 Dec
   was the lead's own turn (no agents).
9. LSEG: she asked on 30 Dec to be pointed to the LSEG file needed (read as the one for `nyg`; it does not exist
   yet, see 5 c). Also waiting on her LSEG access since 20 Dec: the monitor's four workbooks in
   `G:\My Drive\Screener project\LSEG\11_monitor` (MON1-3 once, MONW weekly).


## "Open now" as it stood on 2026-12-31 05:15 UTC (superseded 2026-12-31 10:45 UTC, when Pilecki's screen went live)

1. FEED + 13F COMPARISON + HOLDERS: live in `screens.yml` (branch `screens-feed`, sealed; steps soft-fail). Main
   carries feed-1.0.3, holders-0.2.0 (each holding's FIFTH FIGURE = the part of the book added in the quarter, A23
   item 4) and filings-1.0.3 (a filer whose SEC name holds "&" now resolves), merged 31 Dec WITH `[skip actions]`
   (52aed351, 98f45947): the LIVE feed takes them up at its next scheduled run; until then the page's payload is the
   one of rehearsal run 52904630729 (branch `screens-feed-dry`). Both re-read on snapshots with planted defects (all
   found, no fault in the code). Test gaps left: a replay quarter without members and without a period end; other
   HTML entities on a list page of the SEC's search; nothing checks the version step that makes the filer cache
   resolve again. The full test suite was not run on 31 Dec (single smoke tests only). The page does not show the
   filings block (A23 item 5); it stays in the feed.
2. THE ARTIFACT (private to her): "Investor screens", slug 68916118-fea4-4ec6-918d-695331e2f2c3
   (https://claude.ai/artifact/DuvcUTCYMybQ4s4Csyv1GN), version 1798693410-349e (2026-12-31 05:03 UTC), built to HER
   DASHBOARD HOUSE RULES (private project doc, saved again 31 Dec; how each is applied:
   `docs/research/equity/screens_feed/ARTIFACT_HOUSE_RULES_2026-12-30.md`, "Round 3" to "Round 7"). FOUR TABS:
   Summary (first; one row a company that passes at least one screen, ranked by the funds that hold it with HIGH
   CONVICTION = 2% of a book or more, then by the funds adding; screen tags on each stock, filter tags in the strip),
   Picks (every company that misses at most two rules, grouped; column groups Criteria and Top Funds fold; fund cells
   read `20.0% (+5.0% Q3/26)`; no share on total or group rows), Criteria, Track Record (one table by calendar year;
   2024 is empty: prices start 2024-12-31). The screens carry DESCRIPTIVE SHORT NAMES (her correction of 31 Dec: say
   what the screen looks for, never the investor; `SHORT` in `screens/artifact/engine.js`: Compounders, Cash Cows,
   Small Value, Quality Tech, Quality Growth, Moats, Deep Value, Good and Cheap, and for those not running Big
   Discounts, Cheap Financials; a new screen needs an entry). TOP FUNDS = the 25 of `screens/data/top_filers.json`
   IN RANK ORDER (A23 items 9 and 10 i): job `eq_top_v1` (module `tools/equity/wrds/eq_top.py` 1.0.0, seal-exempt
   `top_funds`) ranked 2,525 filers by the four-year return of their 20 largest holdings; the first 50 were classed;
   left out among the first 28: one venture firm, one private-equity firm, one index-fund house (a judgement call,
   named to her); two crossover biotech investors kept though doubtful; one of the 25 has an empty 13F since August
   2026 and so no column. Only part of the classing rests on a firm's own words (marked in the note): the sub-agent's
   web search gave titles only. PRIVATE NOTE with every figure and reason: project doc
   `claude/top_funds_ranking_2026-12-31.md` (sandbox copy `/home/claude/rev_private/a23/`); its DRIVE COPY IS DUE
   (the bridge was down at 05:05 UTC): `G:\My Drive\Screener project\Top funds ranking\`.
   HOW TO REFRESH: `git show origin/screens-feed:feed.bin > F` -> `python3 screens/feed_open.py F
   /home/claude/newsys/feed_keys/feed_private_key.pem OUT.json` -> `python3 screens/artifact/build.py OUT.json DIR --funds
   /home/claude/newsys/feed_private/funds_perf_top25.json` (PRIVATE: key, rank, r4 of the 25; every investor of the
   feed must be in it; if the sandbox is wiped rebuild it from the private note: the 25 in order with the column "20
   largest") -> `node screens/artifact/check.js DIR` must end "failed 0" (also without DIR) -> a look in the viewer (for
   the track record a look-only build with `v_zla`'s replay figures replaced: the lead does not read them) ->
   list_files, then publish_files with slug and base_version (payload.json; index.html, app.js, style.css when the
   page code changed). The hand-over reply follows the rules' section 9. STILL TO BUILD: the scheduled refresh (a
   fresh session has no private key: it passes its own public key to `screens_feed_dry.yml` as input `feed_key`).
   Awaiting her word on the choices of the earlier hand-overs and of 31 Dec (the index-fund house left out; the two
   crossover biotech investors kept; the fund with the empty 13F kept in the list; the screens' names).
3. WRDS MODULES: `eq_top.py` 1.0.0 is ON THE PC since 2026-12-31 04:07 UTC (`runner\lib`, read back, sha256
   6680bb98...3673); job `eq_top_v1` ran 04:12 UTC (`runner\results\eq_top_v1.txt`; private). Also: `eq_reva` 1.0.2 merged (144c4e04) and ON THE PC since 2026-12-30 16:33 UTC (`runner\lib\eq_reva.py`
   read back, sha256 205911c4...8f58). A run of 1.0.2 takes fresh job names (`eq_reva_pull_v2`, `eq_reva_v2`).
4. READING ROUND 3: done (Bloomstran -> `v_blo`, Greenblatt -> `v_grb`, Einhorn no screen); the private tables are in
   the project doc and, since 2026-12-30 16:33 UTC, in `G:\My Drive\Screener project\Investor verified criteria`.
5. A23 = TWELVE STRATEGIES (eight run). DONE EARLY on 31 Dec at her word: the top 25 funds (a0) and what each fund
   added (a). NIGHT 1 = trig_015VbPxEibcWsh9MjhXq9ib3, 2026-12-31 08:00 UTC (its own text names Pilecki only; THIS
   LIST IS THE SCOPE): (b) Pilecki's financials panel (A22 item 5); (c) the LSEG request file for `nyg` (A23 item
   3: about 350 companies, four fields, dated 2026-12-31; proven formula forms in `LSEG_equity_probe2_2026-11-20.md`;
   identifiers live on the PC only; C1 before it goes to her) into `G:\My Drive\Screener project\LSEG\
   12_large_and_discounted` with a README; (d) with the bridge and her WRDS login: the Drive copy of item 2, a count
   of the library by investor (A23 item 2 e), ONE record job under rule v4 (Spier, Begg, the new names) and the
   purchase profiles of Baker and Davis (`eq_reva_pull_v2`). She was told on 30 Dec: night 1 about 2 to 2.5M tokens
   (less now: about 1.2 to 1.6M), night 2 about 1.2 to 1.8M; a "stop" cancels either. NIGHT 2 =
   trig_01Ck89FNeuMrzoL9pNBa7Cko, 2027-01-01 08:00 UTC: reading round 4 (Baker, Davis; Spier, Begg and others only if
   the record job admits them), verdicts, screens through `verx.py`, private tables to the project doc and her drive.
   The PC side of `nyg` (reader job, marks sealed to the feed's key, the engine's hook) follows her first refresh.
6. FIRST LISTS: all eight screens form their first paper list on 2026-12-31; a strategy switched on before those
   lists are sealed (first days of January) joins them, else 2027-03-31 (A22 item 6). When the panel of 2026-12-31
   is in: read `origin/screens-status:status.md` (formations 1 for each) and refresh the artifact. Rule 24.6 is then
   in force: do not open `v_zla`'s record or replay lines.
7. T009 (time-machine test): both parts done, no predictive power shown; the chain part's scoring code never had its
   own re-read (spec section 12). [`docs/handoff/CLAUDE_HISTORY_2026-12-30.md` item 6; notes under `newsys/timemachine/`]
8. Usage: night of 30 Dec about 2.9M tokens by the agents' counters (told 2.5 to 3M). Run of 31 Dec (top funds and
   additions; two Opus builders, four Sonnet readers): about 0.9 to 1.5M by the agents' counters, depending on how a
   resumed agent is counted (told 1 to 1.4M).
9. LSEG: she asked on 30 Dec to be pointed to the LSEG file needed (read as the one for `nyg`; it does not exist
   yet, see 5 c). Also waiting on her LSEG access since 20 Dec: the monitor's four workbooks in
   `G:\My Drive\Screener project\LSEG\11_monitor` (MON1-3 once, MONW weekly).

## "Open now" items 5 and 9 as they stood on 2026-12-31 10:45 UTC (superseded 16:35 UTC the same day: the PC work was done)

5. A23 = TWELVE STRATEGIES (NINE run). NIGHT 1 ran on 31 Dec 08:00 to 10:45 UTC: (b) PILECKI'S SCREEN IS LIVE
   (A22 run record (l): `v_pil` version 3, `screens/fin.py`, try 33 under P1, first list 2026-12-31). NOT DONE,
   because the PC was offline the whole night (the bridge and her WRDS login are needed): (c) the LSEG request file
   for `nyg` (A23 item 3: about 350 companies, four fields, dated 2026-12-31; proven formula forms in
   `LSEG_equity_probe2_2026-11-20.md`; identifiers live on the PC only; C1 before it goes to her) into
   `G:\My Drive\Screener project\LSEG\12_large_and_discounted` with a README; (d) a count of the library by investor
   (A23 item 2 e), ONE record job under rule v4 (Spier, Begg, the new names) and the purchase profiles of Baker and
   Davis (`eq_reva_pull_v2`). She was told on 31 Dec: these run in a night when the PC stays on with WRDS logged in.
   NIGHT 2 = trig_01Ck89FNeuMrzoL9pNBa7Cko, 2027-01-01 08:00 UTC: reading round 4 (Baker, Davis; Spier, Begg and
   others only if the record job admits them), verdicts, screens through `verx.py`, private tables to the project
   doc and her drive; it takes (c) and (d) first if the bridge is there (the purchase profiles are part of the
   method, so without them only the reading can run). She was told night 2 about 1.2 to 1.8M tokens; a "stop"
   cancels it. The PC side of `nyg` (reader job, marks sealed to the feed's key, the engine's hook) follows her
   first refresh.
9. LSEG: she asked on 30 Dec to be pointed to the LSEG file needed (read as the one for `nyg`; it does not exist
   yet, see 5 c). Also waiting on her LSEG access since 20 Dec: the monitor's four workbooks in
   `G:\My Drive\Screener project\LSEG\11_monitor` (MON1-3 once, MONW weekly).


## Superseded on 2027-01-01 16:00 UTC (from CLAUDE.md "Open now" item 5: the preparation of reading round 4)

   READING ROUND 4 = DAVIS, THEN BEGG (A23 run record (j) of 2027-01-01). BAKER IS NOT READ: the registration's
   "four documents" was a miscount; the library holds ONE document in his own words (entry bar: three), so he moves
   to item 2 (f) (her word, or two more long documents of his own, bring him in; told to her 1 Jan). NIGHT 2 (1 Jan
   08:00 UTC) READ NOTHING: the PC was off and the documents are on it. Ready in `/home/claude/said_work/v4`:
   the two briefs unchanged, `READER_PROMPT.md`, `check_quotes.py`, `second/` scripts, `prep_v4.py` (its list of
   13 library files is fixed from the manifest: Davis ten = six own + four panels or clips, Begg three; five
   reader parts DAV1-3, BEG1-2), `stage_list.txt` (11 files to stage by name, 2 already in the sandbox);
   `/home/claude/rev_private/a23/parse_a23.py` (done: `did.json`) and `reconcile_a23.py` (the verdict rule).
   STAGING = trig_01RfMYWpw1WJkQXdfMBFx4bB, 1 Jan 17:00 UTC (light; tries again 21:00 and 2 Jan 01:00 UTC if the PC
   is off; also copies the corrected private note to her Drive). THE READING = the trigger of NIGHT 3,
   trig_013nm24WjyvSzuUPkpiHg4eT, 2027-01-02 08:00 UTC: its saved prompt says Begg only; THIS ITEM OVERRIDES IT:
   read DAVIS AND BEGG that night by the text of night 2's prompt (five blind Sonnet readers, two blind Opus second
   readers, verdicts, screens through `verx.py`, code check with planted defects, rehearsal, merge, artifact,
   records; told to her 1 Jan: about 1.4 to 2.1M tokens; a "stop" cancels it). If the documents are not staged by
   then: try the bridge once, else report and read nothing. Twelve strategies now need a screen from both.
