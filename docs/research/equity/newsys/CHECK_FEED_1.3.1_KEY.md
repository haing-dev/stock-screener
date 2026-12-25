# Key: three defects planted in /tmp/feed131_check/repo (feed-1.3.1, source = /tmp/feed131_build/repo HEAD 1a03601)

The copy's own test (`python3 tests/desk_feed_smoke.py`, run inside the copy) ends "DESK FEED SMOKE OK" (19,020 checks;
mutants feed 70/70, sec13f 49/49, ids 68/68, run 38/38) with all three in. No test, document or workflow changed.
Every file of the copy has mtime 2026-12-25 16:38:40.

## D1: timing (kind a): desks/run.py, panel_and_desk
Original (1.3.1, line 129):
        companies = panel_companies(scan, PN.months, PN.load)
Planted:
        companies = panel_companies(scan[:7], PN.months, PN.load)
Broken: the 1.3.1 fix of the status fault (builder brief, "One fault outside the rules": newest panel scan day on or
before the scan day) and with it spec section 5 (signals counted on the whole panel and the desk "for the scan") and
section 2 (desk companies = the live panel). `m <= "2026-11"` is False for "2026-11-15" and "2026-11-30" (longer
text), so the live path takes the panel of the month BEFORE the scan, exactly the 1.3.0 bug, now moved into the call.
Why the test misses it: panel_companies itself is tested with a full scan date; the live branch (loader=None,
triage.panel) is never run by the smoke test (feed runs with panel_loader=lambda).
To see it: compare the call with the 1.3.0 line (`m <= scan[:7]`) and with panel_companies' docstring (scan day,
full date); notice the argument is a month text.

## D2: wrong selection (kind b): desks/ids.py, words (used by name_guard, spec 13.12)
Original (line 80):
    return set(_norm_name(s or "").split())
Planted:
    return {w for w in _norm_name(s or "").split() if len(w) > 2}
Broken: spec 13.12 "words as the feed's name test makes them" (qs.holders._norm_name keeps one- and two-character
words). Words of one or two characters (HP, GE, 3M, JD, LG, ON, AT, T, digits) are dropped from all three names.
A company whose SEC name reduces to such words gives no word, so "the test cannot be made" and the guard passes any
ticker match (let-through); a match whose only shared word is short is refused (unknown for 30 days). The docstring
still says the words are those of the feed's name test.
Why the test misses it: every test name uses words of three or more letters ("ZED" is exactly 3).
To see it: read words() against its own docstring and _norm_name; ask what a 2-letter company name gives.

## D3: a check that lets a case through (kind c): desks/run.py, feed() -> lookups, issuer names for the guard
Original (lines 199-200):
                for c, n in zip(f.cusips, f.names):
                    issuer[c].add(n)
Planted:
                for c in f.cusips:
                    issuer[c].update(f.names)
Broken: spec 13.12 "shares a word with the issuer name as filed" (for THAT identifier). Every issuer name of every
row of a filing is now an "issuer name" of every identifier in the filing, so the name guard compares the company
against the names of the whole book (tens to hundreds of names): it almost never refuses; a ticker that leads to
another company passes whenever any holding of any filing that holds the identifier shares a word with it. The
cache marks such entries "ng": 1 and matched, so they are final for good (append-only cache: cannot be taken back).
Why the test misses it: the end-to-end guard test (e2e_131_guard) uses a refused company name ("Quite Unrelated
Name") that shares no word with any name in the invented filings; the unit tests call resolve_figi directly with
their own issuer dict, never through run.lookups.
To see it: compare with the 1.3.0-era row pairing used everywhere else (feed.py `zip(f.cusips, f.names, f.values)`,
sec13f.py line 287); note `f.names` is the per-row list aligned with `f.cusips`; or build an e2e case where the
refused company's name shares a word with another holding of the same filing.
