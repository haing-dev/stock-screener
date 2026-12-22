# Code check: says-and-does screens (screens/ver.py, run.py @ 7957970)

Smoke test: `SCREENS SMOKE OK`; `make_spec.py` and `make_text.py` both report their files match.

## MUST FIX
None unconditionally. One condition must be checked in the rehearsal before switch-on:
- **M1 (conditional): the "3,000 largest" text.** `universe()` (run.py 153-162) takes *up to* 3,000 eligible rows. kan.py 36-40 notes that the panel leaves out most banks, insurers and REITs. If the rehearsal's `n_eligible` is below 3,000, then UNIVERSE (make_text.py 129), the `size` text (make_text.py 47) and the registration's "3,000 largest" are false. In that case reword the text to "all N companies of the panel ..." before switching on. The `universe` text also leaves out "with a known industry code" (A20 item 9). Code treats SICs outside `BROAD` (e.g. 9995, 900-999, 7400-7499) as unknown.

## SHOULD FIX
1. **Hash check can be skipped.** ver.py 248: `if spec.get("sha") and ...`. If the `sha` field is missing or empty, the screen loads with no check. Require it to be present. Only the smoke test asserts it, and screens.yml does not run the smoke test.
2. **What spec_hash covers** (ver.py 354-360). It covers key, version, criteria (measure and side), sector mode and integer ranges, N_ELIGIBLE, PORTFOLIO_N and MIN_SECTOR (live constants). It does **not** cover the measure formulas (`account_measures`, `value_of`), `BROAD` (the sector map that sets every place), `pct_rank`, MIN_PRICE/MIN_ADV, kan.STALE_DAYS, or kan.measures/_opm (reused for s01, g02, c01, dopm). `"rule": "sector-middle-1"` is only a label. Any of these can change silently. Fix: add ENGINE and a sha of `BROAD` to the hash, or pin the five hashes and a source hash of ver.py in a test.
3. **The sealed formation does not record N.** run.py 337-339 seals *all* passers with ranks, and the replay holds `rank <= 20` (run.py 333-334). The held set can be recovered from the ranks, but N is only implied through `recipe_sha`. Add `"top_n": 20` (or a held flag) to each formation, so the live record cannot later be read as the whole list. Snapshot diffs (run.py 407-410) also count changes over all passers, not over the 20.
4. **Missing parts set to zero in roc** (ver.py 205): `den = ac - (cash or 0) - lc + (std or 0) + (ppe or 0)`. A missing `ppe_net` silently drops plant from the capital base and inflates roc. That contradicts "a missing figure fails" and the docstring's "+ net plant". A missing debt tag likewise makes `nd = -cash` (ver.py 197-199): the company looks debt-free, which raises `ey` and lowers `b01`. At least count these cases in `notes` and in the rehearsal.
5. **One bad spec stops kan.** `SCREENS = [kan] + ver.load()` (run.py 30) builds the Screen objects at import time. A hash mismatch or an unknown measure raises ValueError, and the frozen Kantesaria run fails with it. The kan list itself is unaffected, because formations are computed as of d. Consider loading each spec on its own and skipping (and logging) a bad one.
6. **s01 wording vs ties.** The text "Fewer loss-making years ... than the middle company" (make_text.py 37) does not match the tie handling. With midrank ties (base.py 67-79), companies with 0 loss years pass even when the middle company also has 0. If a whole sector (>= 10 firms) has 0 loss years, every firm gets 0.50 and **all fail**. The code follows spec section 7 (strict side of 0.50); the wording should say "lower place than the middle". s01 and s02 also need ten full fiscal years; the page does not say so.
7. **The rehearsal does not test the replay.** `SCREENS_NO_REPLAY` (screens_dry.yml) skips the run that seals the first formation. With four 3,000-company universes the facts union and the replay run longer than the kan-only run, inside a 60-minute limit (screens.yml 33). Check the run time once, for example from the job duration with the replay on and its return lines filtered from the log.

## NOTES (checked, correct)
- **Q1, screen rule.** Places are midranks inside each broad sector over the non-house stock set (ver.py 286-296). A sector needs MIN_SECTOR companies with a value (else no place, so a fail). The criterion is strict `d*(p-0.5) > 0` (ver.py 304), so the exact median fails both sides, as specified. A missing value fails. q = 0.5 + mean of d*(p-0.5), the same order as the spec score. Ties are broken by cik. Ranks are 1..n over passers; the replay holds the first 20, or all if fewer. `pct_rank` uses midrank/(n-1): lowest 0, highest 1. A lowest tie block is always <= 0.5, so there is no off-by-one.
- **Q2, measures.** Signs and denominators match the docstring:
  - ey = TTM op / (mc + nd), with nd = debt - cash; None if EV <= 0.
  - fcfy and fcfm use TTM OCF - |capex|.
  - bp uses the latest balance-sheet equity.
  - gr3 is the 3-year CAGR of annual revenue; dopm is the margin at L minus L-3 (same kind only).
  - s02 is the population SD over ten years (same kind).
  - c04q = r(L-2)*r(L-1)*r(L) with r = shares(y)/shares(y-1) inside one filing (extract.py 716-722), i.e. shares(L)/shares(L-3); below 1 means fewer shares.
  - b01 = nd / (TTM op + |D&A|), None if EBITDA <= 0.

  No look-ahead: facts are filed strictly before `asof` (pit.py 34), the balance sheet is the latest instant within that subset, the formation uses panel d with no mark closes, and stale accounts (>640 days) blank every account measure.
- **Q3, cache.** `_last` holds the `cd` object itself and compares by identity plus `asof`. The object cannot be collected, so its id cannot be reused. Results are returned as copies with a new `notes` list. It cannot cross companies.
- **Q4, dd adjustment.** high = px/(1+dd), so the new dd = px2/high - 1 = (1+dd)*px2/px - 1, capped at 0 when px2 sets a new high. This is right. Closes between the panel day and the mark day are not in the high, a small known approximation. The 0.5-2.0 guard does not catch a 2:1 split (ratio ~0.5). This was already true for mc before the commit.
- **Q5, kan unchanged.** kan has no PORTFOLIO_N, so `not top` keeps the full list. kan comes first in each company's `users` list, so errors from the ver screens cannot reach it. Its rows gain an unused `dd` key. Its output file gains `"diag": null`, which is not in LIVE_KEYS or the ledger. Its list, replay, record and site payload are byte-identical; only VERSION changes.
- **Q7, privacy.** `diag` holds counts and broad-sector names only. `status()` prints counts. The rehearsal sets NO_REPLAY, so it prints no return. The record's ticker diffs go only to the encrypted site and to cache/screens/out.
- **Panel coverage.** Financials in the panel are thin and include SIC 6770 shells. Places in that sector are relative to an unrepresentative set. This is relevant to roc and ey.
- v_zla: the focus ranges all lie inside the IT broad sector, so its places are taken against software companies as well. This is as specified.

**Verdict: APPROVED WITH CORRECTIONS** (SHOULD 1-4 before switch-on; M1 decided by the rehearsal counts).
