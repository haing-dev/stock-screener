# Brief: what each fund added in the quarter (holders step, next version)

Date 2026-12-31. For an Opus builder. The specification is REGISTERED: read `docs/research/equity/V04_REGISTRATION.md`
addendum A23 item 4, item 9 (iii), (v) and item 10 (iv) first, word for word. This brief adds only the build's shape.
Read also `CLAUDE.md` (hard rules: both repositories are PUBLIC), `screens/holders.py` (holders-0.1.2),
`screens/filings.py` (the books, `changes`, `is_split`), `screens/feed.py`, `docs/research/equity/screens_feed/
FEED_AS_BUILT.md`, the two earlier briefs and correction notes in this folder, `tests/screens_holders_smoke.py`.

## What to build
1. `screens/holders.py` -> `holders-0.2.0`. For every investor of `screens/data/top_filers.json`, beside the newest
   13F-HR book it reads now, read the book of the QUARTER BEFORE THAT BOOK'S OWN PERIOD (same filers of the investor,
   same amendment rule as `filings.books`). An investor whose newest book is older than the newest quarter due still
   gets the quarter before its own book.
2. Each holding of block `companies` becomes five figures: `[investor index, weight, value, shares, added]`.
   `added` is A23 item 4, as registered: weight times (shares now less shares in the earlier book) over shares now;
   a company that is not in the earlier book = its whole weight; a cut is negative; a share change that
   `filings.is_split` marks = 0 (and counted); no earlier book read for that investor = null for each of its
   holdings. Shares are compared company by company (the same joining of share classes and rows the weight uses
   today), never row by row. Rounded like the weight.
3. Each investor line gains `prev` (the earlier book's period end or null) and `prev_filed`. The block's `coverage`
   gains counts only: investors with an earlier book; holdings added, cut, unchanged, new, marked as split, without
   a figure. `limits` gains one plain sentence on what "added" is and that it is shares, not price.
4. `screens/feed.py` passes the block on (bump the feed's version if its form check names the shape) and
   `FEED_AS_BUILT.md` describes the fifth figure. The hold of desk rule 24.6 is untouched (no return is in this block).
5. The list will soon hold 25 other funds (A23 item 9): assume nothing about how many investors there are, their keys,
   or that an investor has a screen. A name that does not resolve stays an investor without a book, as now.
6. The page already reads the fifth figure (`screens/artifact/engine.js`, `fundsModel`, `heldText`, `summaryModel`):
   do NOT change anything under `screens/artifact/`.

## Must not change
`screens/ver.py`, `screens/verx.py`, `kan.py`, `base.py`, the pinned data files, `desks/*`; the filings block's
figures (a helper of `filings.py` may be reused; if one must change, `tests/screens_filings_smoke.py` and
`tests/screens_feed_smoke.py` stay green with the same figures). No company name with a figure, no fund's figure and
no private key in the repository, a log or a status: counts only.

## Tests
Extend `tests/screens_holders_smoke.py` with invented filings for two quarters that cover: a new position, an added
one, a cut one, an unchanged one, a 2-for-1 split, an investor without an earlier filing, a company held in two share
classes, an amendment of the earlier quarter, an investor whose newest book is one quarter behind, a position sold
out (not in the block). Add planted-fault runs in the form the file already uses (behaviour only, no hash): at least
the sign of a cut, new = whole weight, the split rule, the wrong earlier quarter, row-by-row instead of by company,
null against 0. Run `tests/screens_filings_smoke.py`, `tests/screens_feed_smoke.py`, `tests/screens_smoke.py` once.

## How to work
Own clone in `/tmp/holders_adds/repo`, branch `agents/holders-adds-1` from `origin/main`; commit after every step as
`Claude <noreply@anthropic.com>`, every message starting `[skip actions]`; push the branch. Then ONE rehearsal:
`gh workflow run screens_feed_dry.yml --ref agents/holders-adds-1`, wait for it, read its status lines (counts) and
say what the holders step printed. Do not merge. Do not touch `main`. Report: what changed (files, versions), the
tests' counts, the rehearsal's run id and its coverage counts, anything you could not do and why.
