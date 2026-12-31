# Screens feed, as built (feed-1.0.3, filings-1.0.3, holders-0.2.0, screens-1.3.0; V04_REGISTRATION A22 items 7, 8 and 9; A23 items 4 and 10 iv)

Correction rounds 1 and 2 (briefs `build_briefs/CORRECTIONS_1_2026-12-29.md`, `CORRECTIONS_2_2026-12-30.md`; checks
`CHECK_FEED_1.0.0_2026-12-29.md`, `CHECK_FEED_1.0.1_2026-12-30.md`) are built in; the sections "Correction round 1" and
"Correction round 2" at the end give the rule of each point. Where an earlier section differs, the later one holds.

The runner hands the site's payload to a Claude session as ciphertext; the session opens it with the private key and
publishes the user's private Claude artifact. The public repository and its branches hold ciphertext and counts only.
Part 2 adds the comparison with the investors' own 13F filings (A22 item 7): the block `filings`.

## Files
- `screens/feed.py` (feed-1.0.0): `build`, `apply_hold`, `seal`, `open_container`, `kid_of`, the command `main`.
- `screens/feed_open.py`: the session's opener (standard library + `cryptography`).
- `screens/data/feed_holds.json`: the hold's switch (`{"rule": "desk registration 24.6", "screen": "v_zla", "after":
  "2026-12-31", "released": false}`).
- `screens/data/feed_pub.pem`: the standing public key (the private key is not in the repository).
- `screens/run.py` 1.3.0: only the sub-command `feed` (dispatches to `screens.feed.main`); picks, replay, record and
  `site_data` are unchanged (tests/screens_smoke.py passes as before; tests/screens_feed_smoke.py checks that the
  payload minus `feed` and `filings` equals `site_data`).
- `tests/screens_feed_smoke.py` (+ one line in tests/run_tests.py); `--demo DIR` writes an UNSEALED invented payload
  `DIR/payload.json` (every running screen, 1,500 invented companies, an invented replay, record and filings block);
  `--mutants` runs the checks against 48 planted one-line faults of feed.py (all caught), after first checking that the
  UNCHANGED copy passes (its data paths point at the real screens/data); a fault whose line is not found exactly once
  is a failure of the run.
- `.github/workflows/screens_feed_dry.yml` (by hand, input `feed_key`) -> branch `screens-feed-dry`;
  `.github/workflows/screens.yml`: two steps added after its last step -> branch `screens-feed`.

## The payload (what the artifact page draws)
Top level: `version` (screens-1.3.0), `updated`, `order` (screen keys in page order; keys without a `live` block did
not run, e.g. `nyg`, `v_pil`), `about` (wording), `screens` {key: block}, `filings` (null in part 1), `feed`
{`version`, `made` (UTC), `holds`: [{`rule`, `screen`, `after`, `released`, `values` {screen key: number held},
`undecided_companies`, `notes`}]}.

`screens[key]` = the screen's entry of screens/data/criteria.json (wording: `label`, `sub`, `from`, `one_line`,
`universe`, `form`, `rules` [{`id`, `title`, `col`, `col_sub`, `group`, `phone`, ...}], `ranking`, `labels`,
`picks_note`, `frozen`, `first_formation`, ...) plus:
- `history`: back-test statistics of screens/data/history.json (only kan and nyg have them; else null).
- `live` (only for screens that ran): `engine`, `scan`, `price_day`, `asof`, `y10`, `y10_day`, `n_universe`,
  `n_eligible`, `n_pass`, `rule_pass` {rule id: count}, `medians`, `rules` (rule ids in column order), `cols`
  [{`id`, `h`, `s`, `grp`, `phone`}] (the table's column heads), `first_formation`, `top_n`, `top_note`, `score`
  {`h`, `s`, `order`, `tip`}, `orders`, `universe_note`, `companies` [rows], `replay` {`quarters`, `note`}.
- company row: `c` (SEC number), `t` (ticker), `n` (name), `sec` (sector label), `mc`, `px`, `fy`, the screen's own
  figures (kan: `yrs`, `loss`, `g_rev`, `g_eps`, `d_opm`, `capex`, `fcfy`, `gap`, `acq`, `acq_prev`; says-and-does
  screens: one key per criterion code), `q` (match score), `rank` (null = not on the list; the paper portfolio is
  `rank <= top_n` when `top_n` is set), `ex` (exclusion text), `house` (outside the stock set), `f` (one 0/1 per rule,
  in `rules` order), `v` (cell texts, same order), `d` (one sentence per rule), `notes`.
- replay quarter: `from`, `to`, `through`, `complete`, `live` (a list of the live record), `n`, `n_elig`, `picks`
  (the list's return), `univ` (eligible universe), `spy`; `held: true` with nulls where the hold applies.
- `record` (the summaries the site gets; no company names except tickers in `changes`): `changes` {`since`, `new`,
  `dropped`}, `snapshots` [{`scan`, `n`}], `earlier`, `formations` [{`scan`, `sealed`, `n`}]; null when no ledger.

## The hold (A22 item 9), applied in `build` before sealing
While `released` is false: (a) in the blocks of `v_zla` (its screen block and, from part 2, `filings.v_zla`) every
number under a return key (`picks`, `univ`, `spy`, `ret`) of a dict whose period ends after 2026-12-31 is set to null
and the dict marked `"held": true`; the period end is the first of `through`, `to`, `end`; a return there WITHOUT a
period end is held too. (b) anywhere in `screens` and `filings`, a dict with `c` (a company) and a return whose period
ends after 2026-12-31 (or has no end) is held when the company is in v_zla's field by v_zla's own test
(`ver.Screen.exclusion` + `sector_fail`, the screen loaded from verified.json with its hash checked) or when that
cannot be decided (no SIC code for the company, no field test): counted as `undecided_companies`. SIC codes come from
the triage panel of the picks' scan. Periods ending on 2026-12-31 or earlier stay. A missing or malformed hold file
stops the feed. `released: true` holds nothing.

## Container and commands
One container per public key: JSON `{"v": 1, "alg": "RSA-OAEP-256+A256GCM+gzip", "kid", "key", "nonce", "body"}`
(base64): payload JSON (compact, UTF-8) -> gzip (mtime 0) -> AES-256-GCM under a fresh key, 12-byte nonce, the kid as
associated data -> key wrapped by RSA-OAEP (MGF1/SHA-256). kid = first 16 hex digits of sha256 of the public key's DER
(SubjectPublicKeyInfo) bytes.
- runner: `python -m screens.run feed --out DIR [--ledger DIR]` (after the picks exist in cache/screens/out). Writes
  `DIR/feed.bin` (standing key), `DIR/feed_<kid>.bin` (key in `SCREENS_FEED_KEY_B64`, base64 PEM), `DIR/status.md`.
  Refuses `--plain` / `--unsealed` / `--no-seal`, a missing standing key and an empty output folder of picks.
- session: `git fetch origin screens-feed && git show origin/screens-feed:feed.bin > f.bin` (rehearsal:
  `screens-feed-dry`), then `python3 screens/feed_open.py f.bin PRIVATE_KEY.pem out.json`.

## Code-level choices
1. `seal(payload, pub_pems)`: one PEM -> bytes; a list -> a list of containers (each its own AES key).
2. The kid is the GCM associated data (a relabelled container does not open).
3. gzip with mtime 0; compact JSON separators.
4. Record summaries: live = cache/screens/out/record.json (written by `run all`, the same object the site gets);
   rehearsal = `run.record` on a temporary copy of the ledger (`--ledger`), so the rehearsal shows what the live run
   would carry; the copy is deleted, the clone is never pushed.
5. Return keys and period-end keys are fixed lists (`RET_KEYS`, `END_KEYS`); every return part 2 adds uses them (lists
   S, B, O: `ret` with `through` / `to`; a company return would be a dict with `c`, `ret` and `to`/`through`/`end`).
6. Undated returns in v_zla's blocks and undated company returns are held (conservative).
7. NOT held, ruled by the lead to stay (read as levels at the scan, not returns): `px`, `mc`, and the figure `p03` (price against the 12-month
   high) with its cell text and sentence, in every screen, also for companies of v_zla's field. For the lead to judge.
8. NOT held, ruled by the lead to stay (A22 item 9 as written covers only v_zla's lists and single companies): the list and universe returns of
   the OTHER screens after 2026-12-31, which are aggregates that can include companies of the desk's field. For the
   lead to judge against the desk's 24.6 ("an aggregate counts").
9. `SPY` of v_zla's later quarters is held with the rest of the quarter's entry.
10. Failed feed steps print exception types and code places only (no message text, which could carry a value).
11. The rehearsal sets `SCREENS_COUNTS_ONLY` (logs) but not `SCREENS_VER_ALL` (only the screens that run on the site).

## Part 2: the 13F comparison (screens/filings.py, filings-1.0.0)
Files: `screens/filings.py`, `screens/data/filers.json` (names only, never a CIK), `tests/screens_filings_smoke.py`
(126 checks; `--mutants`: 69 planted faults, all caught, the unchanged copy checked first). `screens/run.py` replay() also writes the engine's own marks per
quarter-end scan to cache/screens/out/marks.json.gz ({screen: {scan: {cik: [house 0/1, failed rule ids, rank]}}});
picks, replay and record are unchanged (tests/screens_smoke.py). Runner: `python -m screens.filings --budget 15` after
the picks -> cache/screens/out/filings.json.gz (read by `screens.run feed`) + filings_status.md (counts only). Small
cache cache/screens/filings/ (filers.json of the day, acc/<accession>.json.gz one per filing read, figi.jsonl =
desks/ids.py's CUSIP cache) saved with the Actions cache key `screens-filings-v1-`. Env: SEC_USER_AGENT (required),
OPENFIGI_API_KEY (optional).

`filings` = {screen key: block}; kan and v_kan get blocks from one set of books (Valley Forge read once), each marked
on its own screen. Block:
- `investor`; `filers` [{`name`, `sec_name`, `cik`, `status` resolved/unresolved, `why`, `periods`, `books` {period:
  {`filed`, `amendments`, `last_amended`, `kind`}}, `listed`, `read`, `unread`}]
- `latest` {`period`, `filed` (filing day of the original), `amendments`, `last_amended`, `kind`, `scan` (the quarter-end
  scan of the filing's own period)}
- `book` {`positions`, `value` ($), `matched_share` (value share matched to a company), `panel_share` (value share in
  the panel's companies)}
- `changes` {`period`, `against`, `scan` (the mark's scan = quarter-end scan of `against`), `new`, `added`, `cut`,
  `sold`}: lists of company rows, largest weight first
- company row: `c` (SEC number or null when outside), `t`, `n`, `sector`, `weight` (of the book; for `sold` the weight
  in the period before), `shares_change` (shares now / before; null for new, 0 for sold), `inside` (in the screen's
  stock set at the mark's scan), `pass` (1/0, null when outside), `fails` (failed rule ids, null when outside)
- `purchases`: company rows plus `q` (period), `filed`, `scan` (the quarter-end scan BEFORE q, at which it is marked)
- `catch` {`quarters` (periods judged), `purchases`, `inside`, `passed`, `outside`, `no_scan` (purchases whose scan
  before is not in the panel), `min` (20), `rate` (null under 20 inside), `chance` (mean pass share of the stock set at
  each inside purchase's scan; null under 20)}
- `held_today` {c: weight in the latest filing, 0 when not held} for today's passers (rank set)
- `lists`: `S` [{`from`, `to`, `through`, `n`, `ret`}] (the replay's list return); `B` [{`filing`, `filed`, `from`, `to`,
  `through`, `n`, `members`, `ret`}]; `O` [{`from`, `to`, `through`, `filing` (the filing used), `n`, `members`,
  `ret`}]; every return under the fixed key `ret` with its period end in `through` / `to` (choice 3; the hold reads them)
- `limits`: short sentences (45 days late; US long positions only; options left out; firm-wide filer; big book;
  no filing read)
The demo payload (`--demo`) carries an invented block for every running screen.

### Choices of part 2
12. Filer = exactly one company of the EDGAR company search whose SEC name equals the listed name word for word, with
    legal-form words (llc, lp, inc, ltd, co, ...) left out, and whose submissions file lists 13F-HR filings. Anything
    else = unresolved with its counts. Resolved again once a day.
13. Within one investor, a period comes from the first filer of the list that filed for it (Robotti: Robert Robotti
    before Robotti & Company Advisors; Einhorn: Greenlight before DME).
14. Book of a period = first original 13F-HR by filing day; later 13F-HR/A RESTATEMENT replaces it, NEW HOLDINGS adds
    to it; amendments are applied even when filed after a list date (descriptive); the filing day used for lists B
    and O is the original's.
15. Share rows only (SH, no put/call); value x 1,000 when that filing was filed before 2023-01-03.
16. CUSIP -> company = desks/ids.py's match under its name guard with security type Common Stock or REIT; positions
    added up by SEC number, so a changed CUSIP of the same company is not a purchase; others keyed by CUSIP and
    'outside'.
17. Purchases = new positions with weight >= 1% at q; the first period read has no purchases (nothing before it).
18. Purchases marked with the engine's marks of screens.run.replay at the quarter-end scan of the period before;
    "inside" = in the screen's rows and not outside its stock set (house); chance averaged over inside purchases.
19. O uses the latest filing whose original was filed on or before S's day; members = S's paper portfolio (rank <=
    top_n, or the whole list); returns over S's dates.
20. B ends at the first scan on or after the next filing's day, else runs to the newest return.
21. Returns: the triage period files, replay's arithmetic (a company without a return stops at its last one, as replay).
22. Ready-for-later filers are only resolved (counts in the status); their filings are read once their screen runs.
23. Non-finite numbers (NaN, +-Infinity) become null before sealing (as qs.portal._clean); the encoder refuses any
    left (history.json holds NaN for nyg).

## Not done
No page of the artifact (the lead's screens/artifact/); the feed was not opened by the builder (no private key).


## Correction round 1 (feed-1.0.1, filings-1.0.1, holders-0.1.1)
Tests now: tests/screens_feed_smoke.py 86 checks, 41 of 41 planted faults; tests/screens_filings_smoke.py 110 checks, 55
of 55; tests/screens_holders_smoke.py 36 checks, 15 of 15 (each run first checks that the unchanged copy passes).
1. List B: a member = a new 1%+ position whose company has a return at the list's start scan (it was in the panel
   then), whatever the latest panel holds; a member that leaves later keeps its return up to its last one (replay's
   arithmetic: stop, do not skip). With no start scan (filed after the newest scan): matched members, no return.
2. List O: S's paper portfolio by the replay's own rule (`held` = PORTFOLIO_N written by run.py; None = the whole
   list), so O is always a subset of S's portfolio. S entries now carry `members` (from the engine's marks) and `live`.
3. Books keep `orig`, `amends` [[filed, type, rows]], `last_amended`, `kind`; `book_asof(book, day)` = the original
   plus the amendments filed on or before `day`. B uses both books (q-1 and q) as known on its start scan (or its
   filing day when it has none); O uses the book as known on S's day. Latest book, holdings, changes, purchases and the
   catch counts use the book with every amendment. `latest` says `amendments`, `last_amended`, `kind`, `scan`.
4. Feed planted-fault run repaired (data paths; unchanged copy first). The two faults the reader found open are caught
   (the key-id check: a wrong key is named by its kid; the field test's unknown-code guard: see 5).
5. Reader's uncaught faults: each has a check now, except the field test without its unknown-code guard, which cannot
   change an output for v_zla: every code in its ranges lies in a broad sector, so the guard never decides (left as
   written, no planted fault for it).
6. SEC_USER_AGENT and OPENFIGI_API_KEY are set on the 13F and holders steps only (both workflows); the header comments
   say what the job downloads.
7. A filing whose period is empty or not a quarter-end is read, left out and counted (`odd_period`).
8. Rules by kind (each counted in the block's `dropped` and in the status; the limits say so): notice = no book
   (`notice`); amendment without a type = left out (`amend_untyped`); RESTATEMENT of a period without an original =
   the book (`restatement_as_book`); NEW HOLDINGS without an original = left out (`new_holdings_alone`); a second
   original = left out (`second_original`); combination report = kept as the book of the filer's own part
   (`combination`, limit line LIMIT_COMB); no table = left out (`no_table`).
9. Added / cut rows carry `split` (ratio within 2% of 2, 3, 4, 5, 10, 20 or one over these); limit line LIMIT_SPLIT.
10. `coverage` {cusips, matched, due, stop, budget_ended, tickers (ticker map reached), partial}; partial = anything
    due, stopped, budget ended or ticker map unreachable -> `catch.rate` and `chance` null with `catch.why_none`, and
    the limit line LIMIT_PARTIAL.
11. `build` deep-copies outs, recs and filings.
12. `SCREENS_COUNTS_ONLY: "1"` in screens.yml. It changes two text lines of screens/run.py only: the replay's log line
    (run.py, replay: counts instead of the list, universe and SPY returns) and the replay line of `status()` (the
    screens-status branch); the site, the sealed record and the feed read nothing of it.
13. The marks file write is guarded; a failure prints its exception type and the run goes on.
14. Hold part (c): any list return (`picks` of a replay quarter, `ret` of S, B, O) of a period ending after the hold's
    date is held when EVERY member is in the held screen's field or cannot be decided; only the list's own return
    (LIST_KEYS = picks, ret), not the universe's or SPY. Members: `members` of S / B / O; for the screen blocks'
    replay quarters, the engine's marks (cache/screens/out/marks.json.gz, read by the command) by the replay's
    portfolio rule. Tests with lists of one, two and three members.
15. Public keys under 3,072 bits are refused (standing and extra); a container whose wrapped key is not 32 bytes is
    refused; `feed_open.py` writes the opened payload with mode 600.
16. `live` on S, B and O: B when its filing was filed after 2026-12-29 (LIVE_AFTER, by the FILING day, not the period);
    S and O when the replay's quarter is live; else replay. (Registered tries: one B list per investor, one O list per
    screen, from their first live period.)
17. `holdings` {period, scan (the quarter-end scan of the filing's own period), positions, weight_sum, rows}: every
    position of the latest book (c, t, n, sector, weight, shares, inside, pass, fails), heaviest first; `positions`
    and `weight_sum` are given so the page adds nothing up.
18. Robotti & Company Advisors removed from filers.json. Two companies of the listed name that both file 13F-HR: the
    one whose latest 13F-HR (originals only) was filed more recently, unless both filed for the newest period (then
    unresolved); `why` prints both CIKs and their latest filing days. resolve_filer is shared, so holders.py and
    top_filers.json follow the same rule.
19. Status per screen: purchases inside the stock set (`inside`) and PARTIAL when the coverage is partial.
22. holders-0.1.1 (screens/holders.py): block `holders` = {version, made, quarter (the newest quarter due, 45 days),
    investors [{key, investor, fund, firm_wide, big_book, filers, period, filed, positions, value, matched_share,
    panel_share, in_panel}], companies {SEC number: [[investor index, weight, value, shares], ...] heaviest first},
    coverage {cusips, matched, due, stop, budget_ended, tickers, partial}, dropped {investor key: counts}, limits
    (+ LIMIT_PARTIAL when partial)}. It reads the newest quarter due and the one before; a quarter comes from the first
    filer of the list that filed for it; books and dropped filings as filings.py. It holds no return (the hold has
    nothing to act on). The soft-failing step runs in both workflows (in screens.yml before the cache is saved).
    Status: public filer names, counts and aggregate shares only.


## Correction round 2 (feed-1.0.2, filings-1.0.2, holders-0.1.2)
Tests now: tests/screens_feed_smoke.py 104 checks, 48 of 48 planted faults; tests/screens_filings_smoke.py 126 checks,
69 of 69; tests/screens_holders_smoke.py 42 checks, 22 of 22. In all three a planted fault whose line is not found
exactly once fails the run, and the unchanged copy must pass first.
1. F2: an industry code that is not a whole number above zero (None, empty text, blanks, 0, "0000", other text) cannot
   be decided (`feed.sic_known`): a single return and every list that holds such a company are held, as for a code of
   None; such companies count in `undecided_companies`.
2. F4: a replay quarter whose members cannot be read (no marks file, or its scan is not in it) and that ends after the
   hold's date has its list return (`picks`) held; the hold entry carries `no_members` and a note with the count, and
   the status prints the note. Quarters ending on or before the date are never held.
3. F6: a listed filing that cannot be read now counts in `filers[].unread` and `coverage.unread`; the block is then
   partial (no catch rate, `why_none` "not every listed filing could be read in this run") and gets the limit line
   LIMIT_UNREAD. The holders block counts the same for the investor's newest two quarters. `no_table` is removed
   (read_filing never returns a filing without its table).
4. F7: the time budget stops network reads only: `read_filing(..., allow_net=False)` still answers from the cache;
   an uncached filing after the budget is unread and sets `budget_ended`.
5. Every period of a filer carries its count of amendments and the day of the last (`filers[].books`).
6. F10: the holders block gets LIMIT_DROP / LIMIT_COMB as the filings block; `due` is counted the same way in both =
   the CUSIPs of the books read that are still due in desks/ids.py's cache after the run's look-ups.
7. filers.json: the `investor` names equal top_filers.json's for the same key (Davis has no entry there and keeps
   his); bloomstran names `v_blo`, greenblatt `v_grb`. A screen named there that does not run is skipped and counted
   ("screens named in filers.json that do not run: n (skipped)").
8. Tests for the reader's nine uncaught faults (stop not skip; the first filer of a quarter; a restatement in
   book_asof; B on the book of its start scan; "added" without a weight; O members without a weight; every period
   kept; a fresh nonce and key per seal; holders' weights to five places).
F12 (as built, the safe side): of two filers of one name, one is taken only when their last 13F-HR filing days differ,
   their newest periods differ, and the one filed later also has the newer period; anything else is unresolved.
F9 (a limit, not changed): the holders block takes the newest book across the filers of one investor's list; this is
   right while they are his own entities (as listed today).
F8 (not changed, the lead's ruling): a list is held only when EVERY member is in the held field or cannot be decided.


## What each fund added in the quarter (feed-1.0.3, holders-0.2.0; A23 item 4, item 10 (iv); brief BRIEF_HOLDERS_ADDS_2026-12-31)
1. For every investor of `top_filers.json`, beside its newest book the holders step reads the book of the quarter
   before THAT BOOK'S OWN PERIOD (`filings.prev_period`), from the same merged books (same filers, same amendment
   rule of `filings.books`; a quarter comes from the first filer of the list that filed for it). The step now lists
   filings of the newest quarter due and the two quarters before it, so an investor whose newest book is one quarter
   behind still gets its earlier quarter. The CUSIPs of the earlier book are looked up with those of the newest, so a
   share class held only before joins its company.
2. Each holding of `companies` has FIVE figures: `[investor index, weight, value, shares, added]`. `added` = weight x
   (shares now - shares in the earlier book) / shares now, both books joined by company as `filings.holdings` joins
   them (share classes and rows added up; never row by row); rounded to five places like the weight (never -0.0).
   A company not in the earlier book (or held there with no shares) = its whole weight; a cut is negative; equal
   shares = 0; a share ratio that `filings.is_split` marks = 0 and counted as split; no earlier book read for the
   investor = null for each of its holdings (also null when the newest book shows no shares). A position sold out is
   not in the block (only companies of the newest book are). Shares, not price: a figure says nothing of returns, so
   the hold of rule 24.6 has nothing to act on here either.
3. Each investor line gains `prev` (the earlier book's period end, or null) and `prev_filed` (its original's filing
   day). `coverage.added` = {investors_with_prev, added, cut, unchanged, new, split, no_figure} (counts of holdings
   of the block; `partial` is not affected). `limits` gains one sentence on what "added" is (shares, not price).
4. Status (holders_status.md): per investor "earlier book P filed D" or "no earlier book"; one line "added in the
   quarter: ..." with the counts. The feed passes the block on unchanged; its status gains the line "holders added
   in the quarter: ..." (counts only) when the block carries `coverage.added`.
5. The list of investors is read as it is (any number, any keys, with or without a screen); a name that does not
   resolve stays an investor without a book. The page (`screens/artifact/engine.js`) already reads the fifth figure;
   nothing under `screens/artifact/` changed.
Tests: tests/screens_holders_smoke.py 86 checks, 52 of 52 planted faults (after the re-read of 2026-12-31, 11 more: ratios near a split, the weight rounded first, a new position to fewer places, reverse splits, a cut floored, the kind from the rounded figure, a deep cut as minus the weight, a filer change between the two quarters; earlier 19 new: the sign of a cut, new = whole
weight, no shares before = new, the split rule, split = 0 not null, the wrong earlier quarter twice, row by row,
null against 0, times the weight, over shares now, -0.0, the counts three times, `prev` without a book, the reading
range of a late book, the earlier CUSIPs not looked up, books not joined by company); tests/screens_feed_smoke.py
110 checks, 50 of 50.

## filings-1.0.3 (2026-12-31): HTML entities in the names of EDGAR's company search
`search_candidates` unescapes HTML entities (`html.unescape`) in the names of both page forms, so "&amp;" is "&" and a
filer such as one named "X & Co" resolves; the resolver's rule is unchanged (tests: 133 checks, 71 of 71 planted faults).
