# Second independent re-read: screens feed 1.0.1, filings 1.0.1, holders 0.1.1 (2026-12-30)

Reader: Sonnet, on a private snapshot of branch `agents/screens-feed-1.0.0` at 90aaf969 with three defects planted by
the lead that the builder's tests did not catch and the reader was not told about. Found: 3 of 3 (the live flag of
list B decided by the period instead of the filing day; a list return without a period end not held; the live
workflow's holders step printing its raw log on failure). The reader planted 40 faults of its own: 27 caught, 9 not
caught (real gaps), 4 equivalent or harmless. The 22 points of correction round 1: 16 built as written, 6 built
partly (3, 5, 14, 16, 20, 22), none missing. Round 1 itself: the builder's three tests 86 + 110 + 36 checks, 41 + 55
+ 15 planted faults reported caught (one of the 55 is skipped on a changed line), rehearsal 52711352415.

## Real findings (the planted ones left out)

| id | where | severity | what |
|---|---|---|---|
| F2 | `feed.py` field test, `panel_sic` | A | "Cannot be decided" is coded as an industry code of None, but the panel stores a missing code as an empty text: such a company counts as decided OUTSIDE the held field, and its single or list return is not held (A22 item 9 b). |
| F4 | `feed.py` hold of the replay quarters | B | Without the marks file, or for a quarter whose scan is not in it, part (c) of the hold is silently off: no note, no status line; members that cannot be decided are unheld there. |
| F6 | `filings.py` run and coverage | C | A filing that cannot be read is in no count of `coverage`, `partial` or `dropped`; the latest book can then be an older quarter and a catch rate is still printed. `no_table` cannot fire. |
| F7 | `filings.py` run, `holders.py` run | C | The budget is checked before a cached filing is read: after the budget ends, later filers read nothing, cached or not. |
| F9 | `holders.py` newest book | C, unsure | The newest book is taken across the filers of one investor (fine while they are his own entities). |
| F10 | `holders.py` block | D | No limit lines for dropped filings; its `due` is counted differently from the filings block's. |
| F11 | `FEED_AS_BUILT.md` | D | Stale lines (versions in the header, the `latest` keys, the count of planted faults, item 16). |
| F12 | `filings.py` two filers of one name | D | Stricter than the brief (filing days differ AND periods differ AND the later filer has the later period): the safe side; to be said in the as-built note. |
| point 3 | `filings.py` | C | The count of amendments and the day of the last one are given for the newest period only. |
| F8 | `feed.py` hold of lists | lead's ruling | A list is held only when EVERY member is in the held field or undecided. This is A22 item 9 as written and the lead's ruling in run record (a): aggregates of other lists stay unheld. No change. |

Reader's faults the tests did not catch (each needs a check): `held_return` stop changed to skip; in `filings.run`
the first filer of a quarter overwritten by a later one; `book_asof` always adding (a restatement ignored); list B's
start day falling back to the filing day; "added" also asking for a weight; list O's members also asking for a
weight; the periods cut to the last six; a constant nonce in the seal; the holders' weight rounded to four places.

Not checked by the reader: real SEC data and a workflow run (the builder's rehearsal covers that), `screens/artifact/`,
`tests/screens_smoke.py`, the pinned files against a baseline.
