# Correction round 2 for the screens feed, the 13F comparison and the holders block (2026-12-30)

Builder: Opus. Branch `agents/screens-feed-1.0.0` (head 90aaf969), commit and push after every step (`[skip
actions]`). Read first `docs/research/equity/screens_feed/CHECK_FEED_1.0.1_2026-12-30.md` (on main). Hard rules as in
round 1 (no company, ticker, SEC number of a company, single return or rate in any log, status or branch; keys from
the environment only; do not merge main; do not touch `screens/artifact/`, the pinned files, `desks/*`).
Versions after this round: `feed-1.0.2`, `filings-1.0.2`, `holders-0.1.2`.

1. **F2, the hold (A).** A company whose industry code is missing in ANY form (None, empty text, 0, "0000", text
   that is not a number) cannot be decided: its single return and every list that holds it are treated as "cannot be
   decided" = held, exactly like a code of None today. Test each form, for a single company and for lists of one and
   of two members; count such companies in `undecided_companies`.
2. **F4, the hold of the replay quarters (B).** When the members of a replay quarter cannot be read (no marks file,
   or the quarter's scan is not in it) and the quarter ends after the hold's date, the quarter's list return is HELD
   (its members cannot be decided), the hold entry's notes say how many quarters were held for that reason, and the
   status prints that count. Tests for both cases, and for a quarter that ends on or before the date (never held).
3. **F6.** A listed filing that cannot be read now is counted (`coverage.unread`), makes the block `partial` (no catch
   rate, with the reason) and adds a limit line; the same in the holders block for the investor's newest two
   quarters. Remove or reach `no_table`.
4. **F7.** The budget stops network reads only: a filing already in the cache is read after the budget has ended.
5. **Point 3 of round 1, completed.** Every period of the block's `filers` / books carries its count of amendments and
   the day of the last one (`periods` rows or a map), not only the newest.
6. **F10.** The holders block gets the limit lines for dropped filings that the filings block has, and its `due` is
   counted the same way as the filings block's (say which way in the as-built note).
7. **Names and screens (`screens/data/filers.json`).** The `investor` names equal those of `top_filers.json` for the
   same key (one person, one name on the page). Add `"screens": ["v_blo"]` to bloomstran and `["v_grb"]` to
   greenblatt: these two screens are being merged tonight from another branch; a screen named in the file that does
   not run (yet) is skipped with a count in the status, never an error. Test that.
8. **Tests.** A check that catches each of the nine faults listed at the end of the check note; the skipped mutant of
   the filings test (its pattern must be found exactly once: a mutant that is not found is a FAILURE of the test run,
   in all three tests). At least 12 new planted faults of your own caught.
9. `FEED_AS_BUILT.md` brought in line (F11; F12 said as built; F9 said as a limit; this round's rules).
10. Tests pass (`screens_filings_smoke`, `screens_feed_smoke`, `screens_holders_smoke`, `screens_smoke`, registry
    check 0 differences); one rehearsal from the branch. Report counts only: head, test counts, faults caught and
    missed, the rehearsal's run id and status lines, anything not done or done differently.

Not to change: the rule that a list is held only when every member is in the held field or cannot be decided (F8:
A22 item 9 as written and the ruling in the run record).
