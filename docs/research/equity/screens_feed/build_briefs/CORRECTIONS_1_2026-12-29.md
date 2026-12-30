# Correction round 1 for the screens feed and the 13F comparison (2026-12-29)

Builder: Opus. Branch `agents/screens-feed-1.0.0` (head bbe2a046), commit and push after every step
(`[skip actions]` messages, author `Claude <noreply@anthropic.com>`). Read first:
`docs/research/equity/screens_feed/CHECK_FEED_1.0.0_2026-12-29.md`, V04_REGISTRATION A22 items 7 to 10, and
`FEED_AS_BUILT.md`. Hard rules as in the build brief (no company, ticker, SEC number of a company, single return or
rate in any log, status or branch; the SEC user agent and every key from the environment only, never printed; do not
touch `screens/artifact/`, the pinned files, `desks/*`).

Versions after this round: `feed-1.0.1`, `filings-1.0.1`.

1. **List B without survivorship (F4).** A member is a new position of at least 1% whose company has a return at the
   list's START scan (it was in the panel then), whatever the latest panel holds; a member that leaves later keeps
   its return up to its last one, as `replay` does (stop, do not skip).
2. **List O by the replay's own portfolio rule (F5).** The same `top` the replay uses for S (`PORTFOLIO_N`, written
   by `run.py` as the screen's `held`), so that O is always a subset of S's paper portfolio.
3. **No look-ahead through amendments in B and O (F6).** The book a list uses = the original filing plus only the
   amendments filed on or before the list's start scan (B: the first scan on or after the filing day; O: S's day).
   The descriptive tables (latest book, changes, purchases and their marks, the catch counts) use the book with all
   amendments; the block says how many amendments a period has and when the last was filed.
4. **The feed test's planted-fault run (F7).** Point a copy's data paths at the real `screens/data` (or pass the
   paths in); assert that the UNCHANGED copy passes before any fault is tried; every fault of the list must then be
   caught, the two the reader found open included (the key-id check in `open_container`; the field test without the
   unknown-code guard).
5. **Test gaps (F8).** For each of the reader's uncaught faults add a check that catches it, or write one line on
   why it cannot change an output: filings (the day of `prev_period`; the survivorship filter; the last XML of a
   filing winning; chance as a maximum; the legal-form words; the values of `isAmendment`; negative rows in the
   book's value; rounding of large values; the cutoff of older submission pages; B's start falling back to the last
   scan) and feed (order of the end keys; booleans as numbers; AES-128 accepted; the industry code taken from the
   earliest scan; company ids in the hold's notes or in a status line; the ledger copy opened without the old
   password; NaN inside a tuple; the `alg` check; the refusal when there is no picks output; the field test without
   mode "focus").
6. **Secrets scoped (F10).** In both workflows `SEC_USER_AGENT` and `OPENFIGI_API_KEY` are set on the 13F step
   only, not for the job; the header comment says what the job downloads.
7. **Odd periods (F11).** A filing whose period is empty or not a quarter-end is skipped and counted in the status.
8. **Nothing dropped without a count (F12).** An amendment without a type; a notice whose restatement holds the
   book; a combination report: handle each by a stated rule or leave it out, and in both cases count it in the
   status and say it in the block's limits.
9. **Share splits (F13).** A row of "added" or "cut" whose share ratio is within 2% of 2, 3, 4, 5, 10 or 20, or of
   one over these, carries `split: true`; the limits get the line "Share counts are not adjusted for splits: a split
   can show as added or cut."
10. **Coverage (F14).** The block carries `coverage` (CUSIPs, matched, look-ups still due, whether the look-ups or
    the budget stopped early, whether the ticker map was reachable); when anything is due or stopped: `partial:
    true` and no catch rate (null, with the reason).
11. **`build` copies what it is given (F16).**
12. **The live run's public status (F17).** Set `SCREENS_COUNTS_ONLY` in `screens.yml` as `screens_dry.yml` has it,
    after checking that it changes log and status lines only (say which lines) and nothing the site, the record or
    the feed reads.
13. **The marks file can never stop the live run (F18).** Guard the write; on failure print the exception's type.
14. **The hold covers lists of desk-field companies (F19; A22 item 9 b).** A list return (S, B or O, any screen) for
    a period that ends after the hold's date is held when EVERY member of that list is in the held screen's field or
    cannot be decided; a list of one company is the plain case. Members: the list's own `members` (B, O), the
    replay list's picks (S). Tests with lists of one, two and three members.
15. **Keys and files (F21).** Refuse a public key under 3,072 bits (standing or extra); `feed_open.py` writes the
    opened payload with mode 600.
16. **Replay and live marked apart (F23).** Each B and O period carries `live`: true for a B list whose filing was
    filed after 2026-12-29 and for an O list whose S list is live; everything earlier is replay. (Registered tries:
    one B list per investor, one O list per screen, from their first live period.)
17. **Holdings (A22 item 7, missing).** `holdings`: every position of the latest book (company key, ticker, name,
    sector, weight, shares), each with its mark on the screen at the quarter-end scan of the filing's own period
    (`latest.scan`), heaviest first.
18. **Filers.** Remove the Robotti & Company Advisors entry (the search finds no company; Robert Robotti's own
    filer covers every period). Two companies of the listed name that both file 13F-HR: take the one whose latest
    13F-HR is the more recent by filing day; if both filed for the newest period, leave it unresolved; print both
    numbers and their latest filing days in the status.
19. **Status.** Per screen also the purchases inside the stock set (a count).
20. `FEED_AS_BUILT.md` brought in line (count of planted faults, every choice as built, the new rules).
21. Tests pass (`screens_filings_smoke`, `screens_feed_smoke`, `screens_smoke`, registry check 0 differences); at
    least 20 new planted faults of your own caught; one rehearsal run from the branch; report counts only: head,
    test counts, faults caught and missed, the status lines, anything not done.
22. **`screens/holders.py` (added 2026-12-30, after this brief was written).** The user asked which of the screens'
    companies the roster's investors hold today and at what weight. The lead wrote `holders-0.1.0` (branch head
    8ea0b303: `screens/holders.py`, `screens/data/top_filers.json`, a step in `screens_feed_dry.yml`, the block
    `holders` in the feed, `tests/screens_holders_smoke.py`) and showed its first result in the artifact as a first
    version. It is NEW, UNCHECKED code: bring it to the standard of the rest (every rule tested, at least 12 planted
    faults caught, the status without a company or a single weight, the coverage figures in the block, a budget stop
    said on the page), apply point 18's rule for two filers of one name to `top_filers.json` as well (Gotham is not
    read today), add the same soft-failing step to `screens.yml`, and say in `FEED_AS_BUILT.md` what the block holds.
    The second reader reads it as part of this round. Rehearsal 52677689773: 18 investors, 17 with a book, 572
    companies of the panel held by at least one; the lead's cross-check against the filings block's weights for the
    five investors with a screen: 376 pairs, no difference.
