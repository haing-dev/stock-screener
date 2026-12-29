# Screens feed, as built (feed-1.0.0, screens-1.3.0; V04_REGISTRATION A22 items 8 and 9) - part 1

The runner hands the site's payload to a Claude session as ciphertext; the session opens it with the private key and
publishes the user's private Claude artifact. The public repository and its branches hold ciphertext and counts only.
Part 2 (the comparison with the investors' 13F filings, A22 item 7) is not built: `filings` is `null`.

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
5. Return keys and period-end keys are fixed lists (`RET_KEYS`, `END_KEYS`); part 2 must use them for every return it
   adds (a company return = dict with `c`, `ret` and `to`/`through`/`end`).
6. Undated returns in v_zla's blocks and undated company returns are held (conservative).
7. NOT held (read as levels at the scan, not returns): `px`, `mc`, and the figure `p03` (price against the 12-month
   high) with its cell text and sentence, in every screen, also for companies of v_zla's field. For the lead to judge.
8. NOT held (A22 item 9 as written covers only v_zla's lists and single companies): the list and universe returns of
   the OTHER screens after 2026-12-31, which are aggregates that can include companies of the desk's field. For the
   lead to judge against the desk's 24.6 ("an aggregate counts").
9. `SPY` of v_zla's later quarters is held with the rest of the quarter's entry.
10. Failed feed steps print exception types and code places only (no message text, which could carry a value).
11. The rehearsal sets `SCREENS_COUNTS_ONLY` (logs) but not `SCREENS_VER_ALL` (only the screens that run on the site).

## Not done
Part 2 (filings block, filers.json); no page of the artifact; the feed was not opened by the builder (no private key).
