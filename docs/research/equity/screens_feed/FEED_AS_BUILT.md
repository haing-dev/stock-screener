# Screens feed, as built (feed-1.0.0, filings-1.0.0, screens-1.3.0; V04_REGISTRATION A22 items 7, 8 and 9)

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
  `DIR/payload.json` (every running screen, 1,500 invented companies, an invented replay and record); `--mutants` runs
  the checks against 26 planted one-line faults of feed.py.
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
(70 checks; `--mutants`: 32 planted faults). `screens/run.py` replay() also writes the engine's own marks per
quarter-end scan to cache/screens/out/marks.json.gz ({screen: {scan: {cik: [house 0/1, failed rule ids, rank]}}});
picks, replay and record are unchanged (tests/screens_smoke.py). Runner: `python -m screens.filings --budget 15` after
the picks -> cache/screens/out/filings.json.gz (read by `screens.run feed`) + filings_status.md (counts only). Small
cache cache/screens/filings/ (filers.json of the day, acc/<accession>.json.gz one per filing read, figi.jsonl =
desks/ids.py's CUSIP cache) saved with the Actions cache key `screens-filings-v1-`. Env: SEC_USER_AGENT (required),
OPENFIGI_API_KEY (optional).

`filings` = {screen key: block}; kan and v_kan get blocks from one set of books (Valley Forge read once), each marked
on its own screen. Block:
- `investor`; `filers` [{`name`, `sec_name`, `cik`, `status` resolved/unresolved, `why`, `periods`, `listed`, `read`}]
- `latest` {`period`, `filed` (filing day of the original), `amendments`}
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
